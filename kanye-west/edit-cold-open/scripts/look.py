"""The look and the lettering shared by the cold open and edit-fill, measured on the user's own 21 s clip (kanye-west-v6): the dot mesh, the soft coloured edges, the grain, and words set in
thin Helvetica, Helvetica bold italic, Inter and a heavy serif. Import it; it draws nothing by itself."""
import os
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H = 1920, 1080
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/fonts/")
THIN, ITAL, HEAVY, SERIF, GLOW, BIG, PLAIN, MONO = "NimbusSans-Regular.otf", "NimbusSans-BoldItalic.otf", "Wittgenstein-Black.ttf", "Wittgenstein-Medium.ttf", "InterDisplay-SemiBold.otf", "InterDisplay-Bold.otf", "InterDisplay-Regular.otf", "RedHatMono-Bold.ttf"
WARM, PURE, INK = np.float32([241, 246, 249]), np.float32([246, 251, 252]), np.float32([14, 13, 13])
clamp = lambda x, a=0., b=1.: min(max(x, a), b)
ease = lambda x: 1 - (1 - clamp(x)) ** 3
smooth = lambda x: clamp(x) ** 2 * (3 - 2 * clamp(x))



@lru_cache(None)
def edge():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x - 960) / 960, (y - 540) / 540); t = np.clip((r - .60) / .62, 0, 1); return (t * t * (3 - 2 * t))[..., None]


def lens(p):
    """Sharp in the middle; towards the edges soft, with red and blue pulled apart."""
    q = p.copy()
    for c, s in ((2, 1.0062), (0, .9938)): q[..., c] = cv2.warpAffine(p[..., c], np.float32([[s, 0, 960 * (1 - s)], [0, s, 540 * (1 - s)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return p + (cv2.GaussianBlur(q, (0, 0), 4.2) - p) * edge()


@lru_cache(None)
def dots(pitch, deg, amp):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); t = np.radians(deg); u, v = x * np.cos(t) + y * np.sin(t), y * np.cos(t) - x * np.sin(t); k = 2 * np.pi / pitch; return (1 + amp * (np.cos(k * u) + np.cos(k * v)))[..., None].astype(np.float32)


@lru_cache(None)
def specks(): g = np.random.default_rng(7).normal(0, 1, (H + 128, W + 128)).astype(np.float32); return cv2.GaussianBlur(g, (0, 0), .7) * 2.1


def film(p, f, second=False, grain=4.2):
    """The mesh and the grain over a finished picture, before its letters."""
    j = f // 2; y, x = (j * 53) % 128, (j * 89) % 128; return p * (dots(5.06, 30, .038) if second else dots(6.03, 45, .035)) + specks()[y:y + H, x:x + W, None] * grain


# ---------------------------------------------------------------- letters
@lru_cache(200)
def run(text, font, size, tr):
    """A word at twice its size: mask, padding, baseline, width (in film pixels)."""
    f = ImageFont.truetype(FD + font, int(round(size * 2))); P = int(size * .5); xs, x = [], 0.
    for i, c in enumerate(text): xs.append(x); x += (f.getlength(text[i:i + 2]) - f.getlength(text[i + 1:i + 2])) + tr * size * 2
    a, d = f.getmetrics(); im = Image.new("L", (int(x) + 2 * P, a + d + 2 * P), 0); g = ImageDraw.Draw(im)
    for c, q in zip(text, xs): one = Image.new("L", im.size, 0); ImageDraw.Draw(one).text((P + q, P), c, font=f, fill=255); im.paste(255, (0, 0), one)
    return np.asarray(im, np.float32) / 255, P, P + a, (x - tr * size * 2) / 2


width = lambda text, font, size, tr=-.05: run(text, font, size, tr)[3]
fit = lambda text, font, w, tr=-.05: w / width(text, font, 100, tr) * 100


@lru_cache(None)
def tall(font): m = run("x", font, 200, 0)[0]; return np.where(m.max(1) > .5)[0].size / 400        # the height of a small x, in ems, to set two faces equally tall


def word(text, font, size, x, y, tr=-.05, at="l", sc=1., w=W, h=H):
    """A word on its baseline y, from x (at: l, c, r), scaled about its own middle."""
    m, p, base, wd = run(text, font, size, tr); x -= {"l": 0, "c": wd / 2, "r": wd}[at]; cx, cy, s = x + wd / 2, y - size * .34, sc / 2
    return cv2.warpAffine(m, np.float32([[s, 0, cx + (x - cx) * sc - p * s], [0, s, cy + (y - cy) * sc - base * s]]), (w, h), flags=cv2.INTER_AREA if sc < 1.6 else cv2.INTER_LINEAR)


def soft(m, s):
    if s < 5: return cv2.GaussianBlur(m, (0, 0), s)
    q = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / 4), (W, H), interpolation=cv2.INTER_LINEAR)


over = lambda p, m, col=WARM, a=1.: p + (col - p) * (m * a)[..., None]
light = lambda p, g: 255 - (255 - p) * (1 - np.clip(g, 0, 1))[..., None]
shade = lambda p, m, a=.45, s=11: p * (1 - a * np.roll(soft(m, s), 4, 0))[..., None]
fat = lambda m, d, s, g: np.clip(soft(cv2.dilate(m, cv2.getStructuringElement(2, (2 * d + 1, 2 * d + 1))), s) * g, 0, 1)
drag = lambda m, v: m if abs(v) < 2 else cv2.blur(m, (int(abs(v)) | 1, 1))


def plain(p, m, t, col=WARM):
    """The small words: half there on their first frame, then there."""
    return over(shade(p, m), m, col, .55 if t < 1 else 1.)


def bloom(p, m, t, col=WARM):
    """The stressed words of the first half: they come in swollen with light and are sharp after five frames."""
    if t < 2: return over(light(p, soft(m, 26) * 1.0 + soft(m, 9) * .55), fat(m, 3, 3.2, 1.35), col)
    if t < 4: return over(light(shade(p, m, .3), soft(m, 20) * .55), np.maximum(m, soft(m, 3) * .8), col)
    return over(light(shade(p, m), soft(m, 16) * .30 * clamp((7 - t) / 3)), m, col)


def glow(p, m, t, a=1., col=PURE):
    """The words of the second half: one frame of pure white shape, then the word with its glow."""
    if t < 1: return over(light(p, soft(m, 42) * 1.5 + soft(m, 18) * 1.0), fat(m, 15, 8, 1.9), PURE)
    b = 1.0 if t < 2 else .62; return over(light(shade(p, m, .25 * a), (soft(m, 34) * .8 + soft(m, 10) * .42) * b * a), soft(m, 1.8) * 1.05 if t < 2 else m, col, a)


settle = lambda t: 1 + .085 * np.exp(-max(t - 1, 0) / 2.4)


def row(p, items, f, size, x, y, at="l", tr=-.055, font=THIN):
    """A line whose words come in one by one, each in its final place."""
    full = " ".join(w for w, _ in items); X = x - {"l": 0, "c": width(full, font, size, tr) / 2, "r": width(full, font, size, tr)}[at]; done = ""
    for w, s in items:
        if f >= s: p = plain(p, word(w, font, size, X + (width(done, font, size, tr) + (tr * size if done else 0)), y, tr), f - s)
        done += w + " "
    return p


def flash(p, t, a=(.72, .42, .2, .07)): return p if t >= len(a) else 255 - (255 - np.clip(p * (1 + a[t]), 0, 255)) * (1 - a[t] * .75)
