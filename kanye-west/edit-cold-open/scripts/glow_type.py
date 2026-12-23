"""The lettering of reel DhQRUnbK9u_ ("ten clippers"), measured frame by frame (24 a second), for a 1920x1080 frame.
Type: Coolvetica Regular, letters packed at -.032 em; for some words a lighter cut (here: the same outlines, .017 em thinner on each side). Small lines 86-95 px, big words 150-334 px.
How a word comes: it never moves or grows. Its first light is the word blurred so far that no letter shows, the next is tighter, on the third the letters are there, on the fourth they are sharp.
In the reel most words flash red while they land (pure red to white in three steps, the glow turned up 4.6, then 3.2 times). The user had it taken out: "remove this red glow completely", "the text is coming fine".
So here every word lands white, at a third of the reel's brightness, with the same blur and the same timing. One key word ("win") turns red after it has landed, letters only, without any glow.
How it stays: white, with a soft glow of the same light that is a third as strong at the letters' edge and gone 200 px out, whatever the size of the word (After Effects' outer glow), and a faint unrest in the light (letters 235-255), like a neon tube. No shadow anywhere.
The font is free for rendered video (Typodermic Desktop License) but may not be passed on, so it is not in the repository: get it from https://www.dafont.com/coolvetica.font and set COOLVETICA to the file."""
import os
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
FILE = os.environ.get("COOLVETICA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/fonts/Coolvetica Rg.otf")); W, H, Q = 1920, 1080, 4
WHITE, RED = np.float32([255, 252, 253]), np.float32([10, 6, 253])                                         # BGR, as measured
lerp = lambda u, k, v: float(np.interp(u, k, v))


@lru_cache(None)
def face(s): return ImageFont.truetype(FILE, s)


def width(text, size, tr=-.032): f = face(400); return ((sum(f.getlength(c) for c in text) + sum(f.getlength(a + b) - f.getlength(a) - f.getlength(b) for a, b in zip(text, text[1:]))) / 400 + tr * (len(text) - 1)) * size


@lru_cache(None)
def shape(text, size, x, y, tr=-.032, wt=0.):
    """The word as a mask on the whole frame: left edge x, baseline y; wt makes the strokes thicker or thinner (em)."""
    k = 2; s = int(round(size * k)); f = face(s); w = int(width(text, size, tr) * k + s); h = int(1.5 * s); b = int(1.05 * s); m = np.zeros((h, w), np.float32); p = .25 * s; prev = ""
    for c in text:
        if prev: p += f.getlength(prev + c) - f.getlength(prev) - f.getlength(c)
        g = Image.new("L", (w, h)); ImageDraw.Draw(g).text((p, b), c, font=f, fill=255, anchor="ls"); m = np.maximum(m, np.asarray(g, np.float32) / 255); p += f.getlength(c) + tr * s; prev = c
    if wt: o = (m > .5).astype(np.uint8); d = cv2.distanceTransform(1 - o, cv2.DIST_L2, 5) - cv2.distanceTransform(o, cv2.DIST_L2, 5); m = np.clip(.5 + wt * s - d, 0, 1).astype(np.float32)
    return cv2.warpAffine(m, np.float32([[1 / k, 0, x - .25 * s / k], [0, 1 / k, y - b / k]]), (W, H), flags=cv2.INTER_AREA)


@lru_cache(64)
def spread(key, s):
    """The word blurred by s pixels, worked out on a small copy."""
    m = shape(*key); q = Q if s > 6 else 1
    if q == 1: return cv2.GaussianBlur(m, (0, 0), s)
    return cv2.GaussianBlur(cv2.resize(m, (W // q, H // q), interpolation=cv2.INTER_AREA), (0, 0), s / q, borderType=cv2.BORDER_CONSTANT)


up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC) if a.shape[0] != H else a


GAIN = (2.1, 1.7, 1.1, 1.)                                                                                 # how bright the blurred word is on its first frames
GLOW = ((0, 3, 10, 22, 37, 52, 70, 95, 130, 175, 230), (.38, .36, .295, .235, .175, .14, .10, .065, .03, .01, 0))   # how much of its light a word throws on what lies d pixels from its letters: the same for every size of word


@lru_cache(64)
def halo(key):
    """The glow: it only depends on the distance from the letters (measured on five words, on the black back and on the grey wall)."""
    m = cv2.resize(shape(*key), (W // 2, H // 2), interpolation=cv2.INTER_AREA); d = cv2.distanceTransform((m < .5).astype(np.uint8), cv2.DIST_L2, 5) * 2; return cv2.GaussianBlur(np.interp(d, *GLOW).astype(np.float32), (0, 0), 2.5)


def light(key, u, kind="white"):
    """The word u reel frames after its first light: how much of its own light lies on every pixel, its colour, and how much of its white glow. kind: white | key (comes white like the others; once it is sharp its letters turn red and its glow goes)"""
    size = key[1]; near, far = 18 + .135 * size, 10 + .11 * size                                              # the blur of the first two frames, pixels
    if u < 2.5: s = lerp(u, (0, 1, 2, 2.5), (near, far, 1.9, .7)); core = np.clip(lerp(u, (0, 1, 2, 2.5), GAIN) * up(spread(key, round(s, 1))), 0, 1)
    else: core = shape(*key)
    t = clamp((u - 2.5) / 3.5) if kind == "key" else 0.; return core, WHITE + (RED - WHITE) * t, up(halo(key)) * (1 - t)


clamp = lambda x, a=0., b=1.: min(max(x, a), b)
_r = np.random.default_rng(11); _k = np.interp(np.arange(0, 900), np.arange(0, 900, 4), _r.random(225))        # the unrest: a new value every four frames, eased between


def unrest(f, seed=0):
    """How bright the letters are at frame f: they stay solid, only their light goes down to .92 and back."""
    t = (f + 37 * seed) % 880; v = float(np.interp(t, np.arange(900), cv2.GaussianBlur(_k.astype(np.float32)[None], (0, 0), 1.3)[0])); return 1 - .08 * clamp((.52 - v) / .34)


def lay(d, key, u, kind="white", p=1.):
    """Lay the word's light on picture d (float BGR); p: how bright it is just now. The only glow there is, is white."""
    core, c, h = light(key, u, kind); g = d + (WHITE * p - d) * (h * p)[..., None]; return g + (c * p - g) * core[..., None]
