"""The look of the film, as functions: type that arrives, soft edges, flashes, cards, flickers, motion blur, grain.

Pictures are numpy arrays, 1080 x 1920 x 3, blue-green-red, float32, 0 to 255. Times are frames at 30 a second.
Fonts, text colours and letter spacing come ONLY from style.json: fill it with what the project has already planned.
Needs: Python 3.9 or later, numpy, "opencv-python<5", pillow, and ffmpeg on the PATH."""
import hashlib, json, os, shutil, subprocess
from dataclasses import dataclass
from functools import lru_cache
from typing import Optional
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
W, H, FPS = 1920, 1080, 30
STYLE = json.load(open(os.path.join(HERE, "style.json"), encoding="utf-8"))
MOVES = json.load(open(os.path.join(PACK, "data", "motion-tables.json"), encoding="utf-8"))["moves"]
asset = lambda *p: os.path.join(PACK, "assets", *p)

clamp = lambda x, a=0., b=1.: min(max(x, a), b)
luma = lambda x: x @ np.float32([.114, .587, .299])
smooth = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))


def move(name, column, frame):
    """The value of a measured move at a frame (fractions are fine)."""
    keys = MOVES[name][column + "_keys"]
    return float(np.interp(frame, [k for k, _ in keys], [v for _, v in keys]))


# ------------------------------------------------------------------ type
def color(name):
    v = STYLE.get(name) or STYLE.get("light") or "#FFFFFF"
    return np.float32([int(v[i:i + 2], 16) for i in (5, 3, 1)])


@lru_cache(None)
def font(face, size):
    path = STYLE.get("font_" + face) or STYLE.get("font_regular")
    if not path: return ImageFont.load_default(size)                                    # only so that the demo runs before style.json is filled in
    return ImageFont.truetype(path if os.path.isabs(path) else os.path.join(HERE, path), size)


@lru_cache(None)
def capital(face):
    """Height of a capital letter, as a share of the font size: positions are given by the height the letters have on screen, whatever the font."""
    a = font(face, 1000).getbbox("H", anchor="ls")
    return (a[3] - a[1]) / 1000


@lru_cache(None)
def line(text, face, cap, track, grow):
    """One line of type: coverage 0-1, where its left end and its base line sit in that picture, its width."""
    size = cap / capital(face); k = 8 if size < 80 else 4 if size < 200 else 2; f = font(face, round(size * k)); x, at = 0., []
    for i, c in enumerate(text):
        pair = text[i:i + 2]; at.append(x)
        x += (f.getlength(pair) - f.getlength(pair[1]) if len(pair) == 2 else f.getlength(c)) + track * size * k
    w = x - track * size * k; m = int(.4 * size) * k
    im = Image.new("L", (int(np.ceil((w + 2 * m) / k)) * k, int(np.ceil(1.45 * size + 2 * m / k)) * k), 0); d = ImageDraw.Draw(im); base = m + int(1.0 * size) * k
    for c, x in zip(text, at): d.text((m + x, base), c, font=f, fill=255, anchor="ls", stroke_width=round(grow * size * k), stroke_fill=255)
    return cv2.resize(np.asarray(im, np.float32) / 255, (im.width // k, im.height // k), interpolation=cv2.INTER_AREA), m / k, base / k, w / k


def ink(ln, x, y, scale=1., anchor="l"):
    """The whole-frame coverage of a line: base line at y, its left end (l), middle (c) or right end (r) at x. Sub-pixel, so slow moves do not step."""
    a, ox, oy, w = ln; ax = ox + {"l": 0, "c": w / 2, "r": w}[anchor]
    if scale < .6: a = cv2.GaussianBlur(a, (0, 0), .35 / scale)
    return cv2.warpAffine(a, np.float32([[scale, 0, x - scale * ax], [0, scale, y - scale * oy]]), (W, H), flags=cv2.INTER_LINEAR)


def lay(d, cover, col, opacity=1.):
    t = (cover * opacity)[..., None]; d *= 1 - t; d += col * t


@dataclass(frozen=True)
class Text:
    """A word or line and the way it arrives. cap: height of a capital in pixels. x, y: its anchor point on the base line.
    bar: frames on which only a solid bar of the word's own size shows; gone: frames on which it is missing again; slide: (pixels it starts to the right, frames in which that falls to a third);
    fade: frames it takes to come up, in equal steps; rise: it comes up from below under the shutter."""
    text: str
    cap: float
    x: float
    y: float
    anchor: str = "l"
    face: str = "regular"
    color: str = "light"
    on: int = 0
    off: int = 10 ** 6
    bar: tuple = ()
    gone: tuple = ()
    slide: tuple = (0., 1.)
    fade: int = 0
    rise: bool = False
    opacity: float = 1.
    track: Optional[float] = None
    grow: Optional[float] = None

    @property
    def line(self):
        t = self.track if self.track is not None else STYLE.get("tracking", {}).get(self.face, 0.); g = self.grow if self.grow is not None else STYLE.get("thicken", {}).get(self.face, 0.)
        return line(self.text, self.face, self.cap, t, g)

    width = property(lambda self: self.line[3])

    def cover(self, g, scale=1., cx=None, cy=None, extra=0.):
        """Its coverage on frame g; scale about (cx, cy) when it rides on something that grows."""
        a, tau = self.slide; since = g - min((self.on, *self.bar)); x = self.x + a * np.exp(-max(since, 0) / tau) + extra; y = self.y
        if cx is not None: x, y = cx + (x - cx) * scale, cy + (y - cy) * scale
        if self.rise:
            k = g - self.on; n = 9 if k < 8 else 3; return sum(ink(self.line, x, y + move("side_word_rise", "under", k + 1.25 * ((i + .5) / n - .5)), scale, self.anchor) for i in range(n)) / n
        return ink(self.line, x, y, scale, self.anchor)

    def draw(self, d, g, **ride):
        if g in self.bar: return self.block(d, g)
        if not (self.on <= g <= self.off) or g in self.gone: return
        o = self.opacity * (min((g - self.on + 1) / self.fade, 1.) if self.fade else 1.) * ({0: .24, 1: .72, 2: .93}.get(g - self.on, 1.) if self.rise else 1.)
        lay(d, self.cover(g, **ride), color(self.color), o)

    def block(self, d, g):
        """The solid bar it blinks in from: the word's own box, 8 px longer at the right, 3 px above and 5 below."""
        a, ox, oy, w = self.line; s, tau = self.slide; x = self.x + s * np.exp(-max(g - min((self.on, *self.bar)), 0) / tau) - {"l": 0, "c": w / 2, "r": w}[self.anchor]; r = np.where(a.max(1) > .5)[0]; m = np.zeros((H, W), np.float32)
        cv2.rectangle(m, (round((x - 1) * 16), round((self.y + r[0] - oy - 3) * 16)), (round((x + w + 8) * 16), round((self.y + r[-1] + 1 - oy + 5) * 16)), 1., -1, cv2.LINE_AA, 4); lay(d, m, color(self.color))


# ------------------------------------------------------------------ the whole frame
_y, _x = np.mgrid[:H, :W].astype(np.float32)
DX, DY = _x - (W - 1) / 2, _y - (H - 1) / 2
_u, _v = (np.abs(DX) / 960) ** 3, (np.abs(DY) / 540) ** 3
SHADE = ((1 - .2 * _u - .1 * _v - .1 * _u * _v) ** (1 / 2.2))[..., None]                 # a fifth less light at the very sides, a tenth at top and bottom: felt, not seen. Never a dark oval
WIDE, ROUND, SHARP = "wide", "round", None                                              # where the lens is soft: a picture that fills the frame; a layout around the middle; nowhere


def blur(x, s):
    if s < 3: return cv2.GaussianBlur(x, (0, 0), s)
    k = 2 if s < 8 else 4; t = cv2.resize(x, (W // k, H // k), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(t, (0, 0), s / k, borderType=cv2.BORDER_REPLICATE), (W, H), interpolation=cv2.INTER_CUBIC)


@lru_cache(None)
def softness(kind, low=1.):
    """0 in the sharp middle, 1 where the lens is fully out of focus: sharp to 330 px from the middle, soft from 780 px on, a smooth step between. wide: the same, 4/3 as far to the sides."""
    k = np.interp(_y, [835, 860], [1., 1 / low]).astype(np.float32) / (4 / 3 if kind == WIDE else 1.)
    return smooth((np.sqrt((DX * k) ** 2 + (.94 * DY) ** 2) - 330) / 450)[..., None]


def lens(x, kind=WIDE, strength=8., low=1.):
    """The soft edges. The blur is worked out in linear light: that is what makes bright letters and lamps near the edge glow instead of going grey."""
    if kind is not None:
        a = (np.clip(x, 0, 255) / 255) ** 2.2; x = np.clip(a + (blur(a, strength) - a) * softness(kind, low), 0, 1) ** (1 / 2.2) * 255
    return x * SHADE


negative = lambda x: (255 - x) * .97


def flash_out(x):
    """First frame of the split flash, on the LAST frame of the old scene: out of focus (10 px), its left two thirds as a negative."""
    x = blur(x, 10.); x[:, :1269] = negative(x[:, :1269]); return x


_OVER = np.interp(np.arange(256), [0, 12, 44, 76, 108, 140, 255], [0, 28, 123, 190, 238, 246, 252]).astype(np.float32)


def flash_in(x, covered=None):
    """Second frame, on the FIRST frame of the new scene: further out of focus (18 px), all but its left third blown out. covered: 0 where nothing lies on the black ground; there it is plain light."""
    x = np.clip(blur(x, 18.), 0, 255); c = 646; y = _OVER[x[:, c:].astype(np.uint8)]
    if covered is not None: t = np.clip(blur(covered.astype(np.float32), 18.), 0, 1)[:, c:, None]; y = y * t + np.float32([250, 248, 237]) * (1 - t)
    x[:, c:] = y; return x


def grain(x, seed, amount=.8): return x + np.random.default_rng(seed).normal(0, amount, (H, W, 1)).astype(np.float32)


# ------------------------------------------------------------------ moving things
def over(d, t, M, covered=None):
    """A texture (premultiplied, with its coverage as fourth channel) through a 3x3 matrix into d, only where it lands."""
    h, w = t.shape[:2]; c = M @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1.]]); c = c[:2] / c[2]
    x0, y0 = (max(int(np.floor(v)) - 1, 0) for v in c.min(1)); x1, y1 = (min(int(np.ceil(v)) + 2, n) for v, n in zip(c.max(1), (W, H)))
    if x1 <= x0 or y1 <= y0: return
    M = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]]) @ M; t = cv2.warpPerspective(t, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    s = d[y0:y1, x0:x1]; s *= 1 - t[..., 3:]; s += t[..., :3]
    if covered is not None: v = covered[y0:y1, x0:x1]; v += (1 - v) * t[..., 3]


def card(d, picture, w, h, cx=960., cy=540., rim=1.3, turn=0.):
    """A picture w by h pixels with its middle at (cx, cy); its rim is slightly soft (1.3 px), so that it never looks pasted."""
    k = min(max(w / picture.shape[1], h / picture.shape[0]), 1.)
    t = cv2.resize(picture, (max(round(picture.shape[1] * k), 2), max(round(picture.shape[0] * k), 2)), interpolation=cv2.INTER_AREA) if k < .8 else picture
    b = 6; a = cv2.copyMakeBorder(np.ones(t.shape[:2], np.float32), b, b, b, b, cv2.BORDER_CONSTANT, value=0); t = cv2.copyMakeBorder(t, b, b, b, b, cv2.BORDER_REPLICATE)
    if rim: a = cv2.GaussianBlur(a, (0, 0), rim)
    t = np.dstack([t * a[..., None], a]); th, tw = t.shape[:2]; c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    over(d, t, np.array([[c, -s, cx], [s, c, cy], [0, 0, 1.]]) @ np.diag([w / (tw - 2 * b), h / (th - 2 * b), 1.]) @ np.array([[1, 0, -tw / 2], [0, 1, -th / 2], [0, 0, 1.]]))


def shutter(draw, g, samples=15, open_=1.25):
    """True motion blur: the average of draw() over the time the shutter is open (1.25 frames, a full frame of the 24 a second reel)."""
    s = None
    for i in range(samples): x = draw(g + open_ * ((i + .5) / samples - .5)); s = x if s is None else s + x
    return s / samples


def window(x, w, h, fx=.5, fy=.5, zoom=1.):
    """The part of picture x that fills a w by h window around the point (fx, fy) of it."""
    a = w / h; ph, pw = x.shape[:2]; rh = min(ph / zoom, pw / a); rw = rh * a; x0 = clamp(fx * pw - rw / 2, 0, pw - rw); y0 = clamp(fy * ph - rh / 2, 0, ph - rh)
    return x[int(y0):int(y0 + rh), int(x0):int(x0 + rw)]


# ------------------------------------------------------------------ how a picture flickers when it comes, changes or goes (two or three frames each)
def threshold(x):
    """Black and white, cut at the middle grey."""
    l = luma(cv2.GaussianBlur(x, (0, 0), 1.4)); t = (np.percentile(l, 35) + np.percentile(l, 75)) / 2; return np.clip((l - t) / 16 + .5, 0, 1)[..., None] * np.float32([252, 250, 246])


def burnt(x):
    """Far over-exposed: the darks fall to black, the rest burns out, what is left turns bright orange or blue."""
    l = luma(x); a, b = np.percentile(l, 42), np.percentile(l, 78); return np.clip((cv2.GaussianBlur(x, (0, 0), .8) - a) / max(b - a, 14) * 255, 0, 255)


def pale_negative(x): y = 255 - x; return 255 - (255 - y) * np.float32([.42, .5, .72])


def broken(x, other, seed):
    """One picture falling apart into the other for a frame or two: bands and blocks of both, slid sideways and darkened, a few single squares left bright."""
    h, w = x.shape[:2]; r = np.random.default_rng(seed); other = cv2.resize(other, (w, h), interpolation=cv2.INTER_AREA); q = max(w // 90, 4); gh, gw = h // q + 1, w // q + 1
    up = lambda g: cv2.resize(g.astype(np.float32), (gw * q, gh * q), interpolation=cv2.INTER_NEAREST)[:h, :w]
    big = cv2.resize(r.random((gh // 7 + 2, gw // 8 + 2)).astype(np.float32), (gw, gh), interpolation=cv2.INTER_LINEAR); fine = r.random((gh, gw)).astype(np.float32)
    fine = np.where(r.random((gh, gw)) < .55, np.roll(fine, 1, 1), fine); fine = np.where(r.random((gh, gw)) < .35, np.roll(fine, 2, 1), fine); p = up(big * .72 + fine * .28)[..., None]
    dx = up(np.rint(cv2.resize(r.normal(0, 7, (gh, gw // 9 + 2)).astype(np.float32), (gw, gh), interpolation=cv2.INTER_NEAREST)) * q); my, mx = np.mgrid[:h, :w].astype(np.float32)
    s = cv2.remap(x, mx + dx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT); o = cv2.remap(other, mx - dx * .5, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT)
    m = cv2.resize(cv2.resize(s, (gw, gh), interpolation=cv2.INTER_AREA), (gw * q, gh * q), interpolation=cv2.INTER_NEAREST)[:h, :w]
    y = np.where(p > .54, o * .60, np.where(p > .44, m * .75, np.where(p > .33, s * .42, x * .78)))
    return np.where((up(r.random((gh, gw)))[..., None] > .978) & (p > .36), np.clip(m * 1.5, 0, 235), y).astype(np.float32)


# ------------------------------------------------------------------ pictures and clips
def measure(x, top=250.):
    """What one grade for pictures from many sources needs: black at the darkest 1.2 %, white at the brightest .6 %."""
    l = luma(x); a, b = min(np.percentile(l, 1.2), 34), np.percentile(l, 99.4); return a - 3, min(max(top / max(b - a, 60), .9) if b > 90 else min(top / max(b - a, 60), 2.2), 1.9)


def grade(x, v, saturation=.95):
    a, k = v; x = np.clip((x - a) * k, 0, 255); l = luma(x)[..., None]; return np.clip(l + (x - l) * saturation, 0, 255)


@lru_cache(60)
def _read(path):
    x = cv2.imread(path)
    if x is None: raise FileNotFoundError(path)
    return x


def picture(path, graded=True):
    x = _read(path).astype(np.float32); return x if graded else grade(x, measure(x))


class Clip:
    """A video (or a still) by frame number, 30 a second; the last frame holds. The first use takes its frames out into kit/cache.
    graded=False for raw footage: the whole clip then gets one grade, measured on its middle frame, so that it cannot flicker. The pack's clips are graded already."""

    def __init__(self, path, start=0., graded=True):
        self.path = os.path.abspath(path); self.still = path.lower().endswith((".jpg", ".jpeg", ".png", ".webp")); self.n = 1; self.v = None
        if not os.path.exists(path): raise FileNotFoundError(path)
        if not self.still:
            self.dir = os.path.join(HERE, "cache", os.path.basename(path).rsplit(".", 1)[0] + "-" + hashlib.md5(("%s %s %s" % (self.path, start, os.path.getmtime(path))).encode()).hexdigest()[:8])
            if not os.path.exists(self.dir + "/done"):
                shutil.rmtree(self.dir, ignore_errors=True); os.makedirs(self.dir)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", path, "-t", "12", "-vf", "fps=30:start_time=0,scale=in_color_matrix=bt709:out_color_matrix=bt601:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuvj444p", "-q:v", "1", "-start_number", "0", self.dir + "/%04d.jpg"], check=True); open(self.dir + "/done", "w").close()
            self.n = len([f for f in os.listdir(self.dir) if f.endswith(".jpg")])
        if not graded: self.v = measure(self(self.n // 2))

    def __call__(self, i):
        x = _read(self.path if self.still else "%s/%04d.jpg" % (self.dir, int(clamp(i, 0, self.n - 1)))).astype(np.float32); return x if self.v is None else grade(x, self.v)

    def between(self, t):
        """A moment between two frames, simply mixed: enough for slow, soft pictures."""
        i = int(np.floor(t)); u = t - i; return self(i) if u < .02 else self(i) * (1 - u) + self(i + 1) * u
