"""The look of reel DhOLgC5NHF6 ("This lawyer gives millions of Americans legal advice for free") at 1920x1080, 30 fps: type, soft edges, split flash, card, shutter, flickers.
Used by edit-hated (the film's opening) and edit-polo. All values are read off the reel's frames; wherever a move is described by `n`, n counts the reel's frames (24 a second),
so it runs .8 for each of ours. The reel is 1440x1080: heights are kept 1:1; what lies across the whole frame is stretched by 4/3, a layout around the middle keeps its own size."""
import os
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H = 1920, 1080
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../edit-gone/assets/fonts/"); REG, BOLD = "NimbusSans-Regular.otf", "NimbusSans-Bold.otf"
WHITE = np.float32([250, 248, 242]); DARK = np.float32([14, 11, 8]); YELLOW = np.float32([112, 208, 222])            # BGR
clamp = lambda x, a=0., b=1.: min(max(x, a), b)
tab = lambda x, t: float(np.interp(x, list(t), list(t.values())))
luma = lambda x: x @ np.float32([.114, .587, .299])


# ---------------------------------------------------------------- type
@lru_cache(None)
def font(name, s): return ImageFont.truetype(FONT + name, s)


@lru_cache(None)
def word(text, face, size, track=0., grow=0.):
    """One line of type: coverage 0-1, where its left end and base line sit in that picture, its width. `track` and `grow` (a fatter outline) are shares of the size."""
    k = 8 if size < 80 else 4 if size < 200 else 2; f = font(face, round(size * k)); x, at = 0., []
    for i, c in enumerate(text):
        p = text[i:i + 2]; at.append(x); x += (f.getlength(p) - f.getlength(p[1]) if len(p) == 2 else f.getlength(c)) + track * size * k
    w = x - track * size * k; m = int(.4 * size) * k; im = Image.new("L", (int(np.ceil((w + 2 * m) / k)) * k, int(np.ceil(1.45 * size + 2 * m / k)) * k), 0); d = ImageDraw.Draw(im); base = m + int(1.0 * size) * k
    for c, x in zip(text, at): d.text((m + x, base), c, font=f, fill=255, anchor="ls", stroke_width=round(grow * size * k), stroke_fill=255)
    return cv2.resize(np.asarray(im, np.float32) / 255, (im.width // k, im.height // k), interpolation=cv2.INTER_AREA), m / k, base / k, w / k


def ink(wd, x, y, s=1., anchor="l"):
    """The whole-frame coverage of a word: base line at y, its left end (or middle, or right end) at x, scaled by s about that point. Sub-pixel, so slow moves do not step."""
    a, ox, oy, w = wd; ax = ox + {"l": 0, "c": w / 2, "r": w}[anchor]; M = np.float32([[s, 0, x - s * ax], [0, s, y - s * oy]])
    if s < .6: a = cv2.GaussianBlur(a, (0, 0), .35 / s)
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)


def put(d, a, color=WHITE, op=1.):
    """Lay coverage a in one colour over picture d (in place)."""
    t = (a * op)[..., None]; d *= 1 - t; d += color * t


def bar(d, wd, x, y, color, anchor="l", s=1., text="A"):
    """The solid bar a word blinks in from: its own box, a little wider at the right and below."""
    a, ox, oy, w = wd; x0 = x - {"l": 0, "c": w / 2, "r": w}[anchor] * s; r = np.where(a.max(1) > .5)[0]; t, b = y + (r[0] - oy) * s - 3, y + (r[-1] + 1 - oy) * s + 5; m = np.zeros((H, W), np.float32)
    cv2.rectangle(m, (round((x0 - 1) * 16), round(t * 16)), (round((x0 + w * s + 8) * 16), round(b * 16)), 1., -1, cv2.LINE_AA, 4); put(d, m, color); return m


# ---------------------------------------------------------------- the whole-frame looks
_y, _x = np.mgrid[:H, :W].astype(np.float32); DX, DY = _x - (W - 1) / 2, _y - (H - 1) / 2


_u, _v = (np.abs(DX) / 960) ** 3, (np.abs(DY) / 540) ** 3; SHADE = ((1 - .2 * _u - .1 * _v - .1 * _u * _v) ** (1 / 2.2))[..., None]    # the reel goes far darker at the sides; kept light: no dark oval
_X, _Y = DX / 960, DY / 540; PAGE = np.stack([sum(c * t for c, t in zip(C, (1, _X ** 2, _Y ** 2, _X ** 2 * _Y ** 2, _X ** 4, _Y ** 4, _X ** 4 * _Y ** 2, _X ** 2 * _Y ** 4, _X ** 6, _Y ** 6))) for C in (
    (243.828, 10.325, 11.733, -63.018, -12.175, -17.861, 25.421, 29.457, -5.216, -.967), (242.415, 18.83, 15.845, -90.9, -35.155, -37.603, 44.571, 44.3, 5.096, 10.884),
    (228.535, 18.655, 18.621, -101.271, -40.371, -50.742, 49.136, 51.57, 6.718, 17.55))], -1).astype(np.float32) / SHADE           # the pale page, fitted to the reel's


def blur(x, s):
    if s < 3: return cv2.GaussianBlur(x, (0, 0), s)
    k = 2 if s < 8 else 4; t = cv2.resize(x, (W // k, H // k), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(t, (0, 0), s / k, borderType=cv2.BORDER_REPLICATE), (W, H), interpolation=cv2.INTER_CUBIC)


@lru_cache(None)
def near_middle(low=1., wide=1.):
    """The reel's own lens, where our picture has the reel's own size around the middle: the card scenes and the wall of thumbnails. Measured on "LAWYER", "GIVES", "advice" and "MILLIONS": sharp to 330 px from the middle,
    fully out of focus from 780 on. low: how much wider than the reel's the big word under the card is; the curve is stretched by it down there, so that its ends are as soft as the reel's.
    wide: 4 / 3 where a picture or a layout fills our wider frame (WIDE)."""
    k = np.interp(_y, [835, 860], [1., 1 / low]).astype(np.float32) / wide; q = np.clip((np.sqrt((DX * k) ** 2 + (.94 * DY) ** 2) - 330) / 450, 0, 1); return (q * q * (3 - 2 * q))[..., None]


WIDE = (1., 4 / 3)


def lens(x, rx=WIDE, s=8., shade=True):
    """rx: (low, wide), see near_middle; blurred in linear light, which is what makes the outer letters glow. None, no lens: the reel's walls of pictures are sharp to the edge."""
    if isinstance(rx, tuple): l = (np.clip(x, 0, 255) / 255) ** 2.2; x = np.clip(l + (blur(l, s) - l) * near_middle(*rx), 0, 1) ** (1 / 2.2) * 255
    return x * SHADE if shade else x


negative = lambda x: (255 - x) * .97


def flash1(x, s=10.):
    """First frame of the split flash: the old picture out of focus, its left two thirds as a negative."""
    x = blur(x, s); c = 1269; x[:, :c] = negative(x[:, :c]); return x


OVER = np.interp(np.arange(256), [0, 12, 44, 76, 108, 140, 255], [0, 28, 123, 190, 238, 246, 252]).astype(np.float32); GLARE = np.float32([250, 248, 237])


def flash2(x, a=None, s=18.):
    """Second frame: the new picture, further out of focus, all but its left third blown out. Where nothing lies on the black ground (a = 0) that part is plain white."""
    x = np.clip(blur(x, s), 0, 255); c = 646; y = OVER[x[:, c:].astype(np.uint8)]
    if a is not None: t = np.clip(blur(a.astype(np.float32), s), 0, 1)[:, c:, None]; y = y * t + GLARE * (1 - t)
    x[:, c:] = y; return x


# ---------------------------------------------------------------- moving things
def over(d, t, M, m=None):
    """Texture t (premultiplied, with alpha) through a 3x3 matrix into d, only where it lands. m: a coverage picture that is kept up to date with it."""
    h, w = t.shape[:2]; c = M @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1.]]); c = c[:2] / c[2]; x0, y0 = (max(int(np.floor(v)) - 1, 0) for v in c.min(1)); x1, y1 = (min(int(np.ceil(v)) + 2, n) for v, n in zip(c.max(1), (W, H)))
    if x1 <= x0 or y1 <= y0: return
    M = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]]) @ M; t = cv2.warpPerspective(t, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)); s = d[y0:y1, x0:x1]; s *= 1 - t[..., 3:]; s += t[..., :3]
    if m is not None: v = m[y0:y1, x0:x1]; v += (1 - v) * t[..., 3]


def card(d, pic, w, h, cx=960., cy=540., edge=1.3, m=None):
    """A picture w by h pixels, its middle at (cx, cy), with the reel's slightly soft rim."""
    k = min(max(w / pic.shape[1], h / pic.shape[0]), 1.); t = cv2.resize(pic, (max(round(pic.shape[1] * k), 2), max(round(pic.shape[0] * k), 2)), interpolation=cv2.INTER_AREA) if k < .8 else pic
    b = 6; a = cv2.copyMakeBorder(np.ones(t.shape[:2], np.float32), b, b, b, b, cv2.BORDER_CONSTANT, value=0); t = cv2.copyMakeBorder(t, b, b, b, b, cv2.BORDER_REPLICATE)
    if edge: a = cv2.GaussianBlur(a, (0, 0), edge)
    t = np.dstack([t * a[..., None], a]); th, tw = t.shape[:2]; over(d, t, np.array([[1, 0, cx], [0, 1, cy], [0, 0, 1.]]) @ np.diag([w / (tw - 2 * b), h / (th - 2 * b), 1.]) @ np.array([[1, 0, -tw / 2], [0, 1, -th / 2], [0, 0, 1.]]), m)


def shutter(draw, n, open_=1., k=15):
    """The average of draw() over the time the shutter is open, in the reel's frames."""
    s = None
    for i in range(k): x = draw(n + open_ * ((i + .5) / k - .5)); s = x if s is None else s + x
    return s / k


def cover(x, w, h, fx=.5, fy=.5, zoom=1.):
    """The part of picture x that fills a w by h window around the point (fx, fy) of it: a view, not a copy."""
    a = w / h; ph, pw = x.shape[:2]; rh = min(ph / zoom, pw / a); rw = rh * a; x0 = clamp(fx * pw - rw / 2, 0, pw - rw); y0 = clamp(fy * ph - rh / 2, 0, ph - rh); return x[int(y0):int(y0 + rh), int(x0):int(x0 + rw)]


# ---------------------------------------------------------------- how a picture on the wall flickers when it comes, changes or goes
def thr(x):
    """Black and white, cut at the middle grey."""
    l = luma(cv2.GaussianBlur(x, (0, 0), 1.4)); t = (np.percentile(l, 35) + np.percentile(l, 75)) / 2; return np.clip((l - t) / 16 + .5, 0, 1)[..., None] * np.float32([252, 250, 246])


def hot(x):
    """Far over-exposed: the darks fall to black, the rest burns out, what is left turns bright orange or blue."""
    l = luma(x); a, b = np.percentile(l, 42), np.percentile(l, 78); return np.clip((cv2.GaussianBlur(x, (0, 0), .8) - a) / max(b - a, 14) * 255, 0, 255)


def light(x):
    """The pale negative."""
    y = 255 - x; return 255 - (255 - y) * np.float32([.42, .5, .72])


def broken(x, other, seed):
    """One picture falling apart into the other: bands and blocks of both, slid sideways and darkened, a few single squares left bright."""
    h, w = x.shape[:2]; r = np.random.default_rng(seed); other = cv2.resize(other, (w, h), interpolation=cv2.INTER_AREA); q = max(w // 90, 4); gh, gw = h // q + 1, w // q + 1
    up = lambda g: cv2.resize(g.astype(np.float32), (gw * q, gh * q), interpolation=cv2.INTER_NEAREST)[:h, :w]
    big = cv2.resize(r.random((gh // 7 + 2, gw // 8 + 2)).astype(np.float32), (gw, gh), interpolation=cv2.INTER_LINEAR); fine = r.random((gh, gw)).astype(np.float32); fine = np.where(r.random((gh, gw)) < .55, np.roll(fine, 1, 1), fine); fine = np.where(r.random((gh, gw)) < .35, np.roll(fine, 2, 1), fine)
    p = up(big * .72 + fine * .28)[..., None]; dx = up(np.rint(cv2.resize(r.normal(0, 7, (gh, gw // 9 + 2)).astype(np.float32), (gw, gh), interpolation=cv2.INTER_NEAREST)) * q); my, mx = np.mgrid[:h, :w].astype(np.float32)
    s = cv2.remap(x, mx + dx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT); o = cv2.remap(other, mx - dx * .5, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT); m = cv2.resize(cv2.resize(s, (gw, gh), interpolation=cv2.INTER_AREA), (gw * q, gh * q), interpolation=cv2.INTER_NEAREST)[:h, :w]
    y = np.where(p > .54, o * .60, np.where(p > .44, m * .75, np.where(p > .33, s * .42, x * .78))); return np.where((up(r.random((gh, gw)))[..., None] > .978) & (p > .36), np.clip(m * 1.5, 0, 235), y).astype(np.float32)


def grain(d, seed, amount=.8): r = np.random.default_rng(seed); return d + r.normal(0, amount, (H, W, 1)).astype(np.float32)


# ---------------------------------------------------------------- small captions
CAP = lambda s: word(s, REG, 53, -.03, .012)


def caption(d, text, flash=False, y=545., tone=None):
    """White, as in the reel; letters that stand on something nearly white turn dark. Through the flashes they stay white. tone: 0 white, 1 dark, for a whole shot, where the ground under the word changes."""
    if not text: return
    a, ox, oy, w = CAP(text); x, y = 960 - w / 2 - ox, y - oy; x0, y0 = int(x), int(y); t = cv2.warpAffine(a, np.float32([[1, 0, x - x0], [0, 1, y - y0]]), (a.shape[1] + 1, a.shape[0] + 1), flags=cv2.INTER_LINEAR)[..., None]
    r = d[y0:y0 + t.shape[0], x0:x0 + t.shape[1]]; l = luma(r); q = np.clip((cv2.GaussianBlur(l, (0, 0), 9) - 172) / 26, 0, 1)[..., None]; m = (l * t[..., 0]).sum() / t.sum(); q = (q if m < 168 else 1.) if tone is None else q * 0 + tone; q = q * (not flash); r[:] = r * (1 - t) + (WHITE * (1 - q) + np.float32([20, 16, 12]) * q) * t
