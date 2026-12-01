#!/usr/bin/env python3
"""Bake the Palmer Luckey / Anduril film's backgrounds, scene by scene, frame-exact to the reference.

Each shot in shots.py is read (video at 30 fps, or a photo with its push), graded to the reference's black and white
(levels, gamma, S-curve), given its one- and two-frame devices (negative, stipple, silhouette, whip, LED grid, wire,
flare...), then tinted to the reference's cool navy (measured per brightness band: blacks 3/5/10, mids 118/122/133,
whites neutral), with fine grain and a light vignette. A scene's frames become one clip, assets/bg/<scene>.mp4.
The HUD, the words and the lines are not baked: they are HTML in the compositions (tools/build.py).

The colour version (--color) bakes the same shots, cuts and devices from the sources' colour: the same levels and curve
per shot on every channel, the negatives as colour negatives, the silhouettes and the print plates as duotones, the
halftone as a three-screen colour halftone, the light leaks and flashes warm, the wire overlay cyan; then a filmic grade
(saturation 0.86, cool navy shadows, warm highlights) with the same grain, dust and vignette. It writes into
../palmer-anduril-color/assets/bg.

usage: python3 -I tools/prep.py <scratch dir> [scene ids...] [--audio] [--stills] [--color]
  the scratch dir holds pl/src/<key>.mp4 (the sources in shots.SOURCES, downloaded from the user's Drive folder),
  pl/img/*.jpg (the photos) and pl/ref/ref.mp4 (the reference, for its soundtrack)
"""
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
if "--color" in sys.argv:          # the colour film keeps v1's shot table
    from shots_color import SCENES, SHOTS, TOTAL, WSJ_CROP, check  # noqa: E402
else:
    from shots import SCENES, SHOTS, TOTAL, WSJ_CROP, check  # noqa: E402

SP = sys.argv[1]
SRC, IMG, REF = f"{SP}/pl/src", f"{SP}/pl/img", f"{SP}/pl/ref/ref.mp4"
REPO = os.path.abspath(os.path.join(ROOT, ".."))
COLOR = "--color" in sys.argv
OUT = os.path.join(REPO, "palmer-anduril-color") if COLOR else ROOT
W, H = 1920, 1080
LUMA = np.array([0.299, 0.587, 0.114], np.float32)


def lum(a):
    """luminance of an RGB frame or stack; a grey one is returned as it is"""
    return a @ LUMA if a.ndim >= 3 and a.shape[-1] == 3 else a
FONT = {
    "narrow": "/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-Bold.otf",
    "sans": "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
    "sansr": "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
    "mono": "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf",
    "monor": "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Regular.otf",
    "serif": "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "serifb": "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
}


def font(k, size):
    return ImageFont.truetype(FONT[k], size)


# ------------------------------------------------------------------ the look
# the reference's colour per brightness band (mean RGB of its pixels in each band, all 391 frames)
TINT_PTS = [(0, (1, 3, 8)), (6.3, (3.2, 5.2, 10.4)), (19.2, (13.6, 17.4, 26.6)), (42.9, (36.6, 40.6, 51.4)),
            (78.7, (72.1, 76.2, 87.8)), (124.1, (117.6, 121.6, 133.2)), (174.0, (169.0, 172.3, 180.8)),
            (220.8, (218.7, 220.0, 223.6)), (245.6, (245.1, 245.4, 246.4)), (255, (251, 251, 252))]
_xs = np.array([p[0] for p in TINT_PTS])
LUT = np.stack([np.interp(np.arange(256), _xs, np.array([p[1][c] for p in TINT_PTS])) for c in range(3)], 1).astype(np.uint8)
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIGNETTE = 1.0 - 0.16 * (((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2) / 2

# the colour version's look: a little less saturation, cool navy shadows, warm highlights
SAT = 0.86
SHADOW = np.array([-5.0, 1.0, 9.0], np.float32)
HIGHLIGHT = np.array([9.0, 3.0, -7.0], np.float32)
WARM = np.array([1.0, 0.8, 0.55], np.float32)       # light leaks and flares
FLASH = np.array([1.0, 0.92, 0.78], np.float32)     # the white bursts, a touch warm
EDGE = np.array([0.55, 0.92, 1.0], np.float32)      # the wire overlay
# the plates' colours (gradient maps from their grey): paper, sepia map, navy seal, amber flare, cyan X-ray...
PALETTE = {
    "black": [(0, (5, 7, 12)), (255, (240, 236, 228))],
    "white": [(0, (40, 34, 30)), (255, (250, 243, 230))],
    "paper": [(0, (40, 34, 30)), (255, (250, 243, 230))],
    "dust": [(0, (6, 8, 12)), (255, (246, 236, 214))],
    "map": [(0, (24, 18, 12)), (130, (128, 98, 64)), (255, (244, 230, 200))],
    "logo1": [(0, (4, 8, 16)), (110, (38, 64, 104)), (255, (236, 242, 250))],
    "logo2": [(0, (6, 10, 20)), (255, (238, 228, 206))],
    "flare": [(0, (10, 9, 14)), (110, (150, 70, 30)), (190, (255, 176, 90)), (255, (255, 246, 232))],
    "phone": [(0, (22, 18, 16)), (255, (238, 228, 210))],
    "dossier": [(0, (22, 18, 16)), (255, (240, 232, 214))],
    "fprint": [(0, (16, 24, 50)), (255, (242, 236, 222))],
    "xray1": [(0, (6, 18, 28)), (128, (56, 140, 160)), (255, (226, 248, 250))],
    "xray2": [(0, (6, 18, 28)), (128, (56, 140, 160)), (255, (226, 248, 250))],
    "ink": [(0, (10, 14, 28)), (255, (238, 232, 218))],
}


def tint(gray, stops):
    """a grey picture through a gradient map, to RGB"""
    xs = [p[0] for p in stops]
    return np.stack([np.interp(gray, xs, [p[1][c] for p in stops]) for c in range(3)], -1).astype(np.float32)


def finish(g, k):
    """grain, vignette and the tint: a graded grey frame (float 0-255) to the reference's RGB"""
    rng = np.random.default_rng(1000 + k)
    if g.ndim == 3:
        return finish_color(g, rng)
    g = g * VIGNETTE + rng.normal(0, 5.0, g.shape).astype(np.float32)
    for _ in range(int(rng.integers(2, 7))):          # dust on the film
        cv2.circle(g, (int(rng.integers(W)), int(rng.integers(H))), int(rng.integers(1, 3)), float(rng.choice([12.0, 235.0])), -1)
    if rng.random() < 0.18:                           # now and then a thin scratch
        x = int(rng.integers(W))
        cv2.line(g, (x, 0), (x + int(rng.integers(-30, 30)), H), float(rng.choice([30.0, 210.0])), 1)
    return LUT[np.clip(np.nan_to_num(g), 0, 255).astype(np.uint8)]


def finish_color(g, rng):
    """the colour version: saturation, split tone, vignette, the same mono grain, dust and scratches"""
    y = lum(g)
    t = np.clip(y / 255.0, 0, 1)[..., None]
    g = y[..., None] + (g - y[..., None]) * SAT
    g = g + (1 - t) ** 2 * SHADOW + t ** 2 * HIGHLIGHT
    g = np.ascontiguousarray(g * VIGNETTE[..., None] + rng.normal(0, 5.0, (H, W)).astype(np.float32)[..., None], np.float32)
    for _ in range(int(rng.integers(2, 7))):
        cx, cy, r, v = int(rng.integers(W)), int(rng.integers(H)), int(rng.integers(1, 3)), float(rng.choice([12.0, 235.0]))
        cv2.circle(g, (cx, cy), r, (v, v, v), -1)
    if rng.random() < 0.18:
        x = int(rng.integers(W))
        x1, v = x + int(rng.integers(-30, 30)), float(rng.choice([30.0, 210.0]))
        cv2.line(g, (x, 0), (x1, H), (v, v, v), 1)
    return np.clip(np.nan_to_num(g), 0, 255).astype(np.uint8)


def grade(fr, spec):
    """levels from the middle frame's luminance percentiles, gamma, S-curve; on every channel in colour"""
    lo, hi, gamma, s = spec
    mid = lum(fr[len(fr) // 2])[::4, ::4]
    plo, phi = np.percentile(mid, [lo, hi])
    out = np.empty(fr.shape, np.float32)
    for i in range(len(fr)):
        x = np.clip((fr[i] - plo) / max(phi - plo, 1.0), 0, 1) ** gamma
        if s:
            x = (1 - s) * x + s * (0.5 - 0.5 * np.cos(np.pi * x))
        out[i] = x * 255.0
    return out


# ------------------------------------------------------------------ reading pictures
def read_video(key, t, n, crop=None):
    vf = "fps=30"
    if crop:
        x, y, w, h = crop
        vf += f",crop={w}:{h}:{x}:{y}"
    fmt = "rgb24" if COLOR else "gray"
    vf += f",scale={W}:{H}:flags=lanczos,format={fmt}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", f"{SRC}/{key}.mp4", "-vf", vf, "-frames:v", str(n),
                          "-f", "rawvideo", "-pix_fmt", fmt, "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape((-1, H, W, 3) if COLOR else (-1, H, W))
    if len(a) < n:
        a = np.concatenate([a, np.repeat(a[-1:], n - len(a), 0)])
    return a.astype(np.float32)


def load_gray(path):
    im = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    assert im is not None, path
    return im.astype(np.float32)


def load_color(path):
    im = cv2.imread(path, cv2.IMREAD_COLOR)
    assert im is not None, path
    return im[..., ::-1].astype(np.float32)


def zoom_frame(img, z, fx=0.5, fy=0.5):
    """img (any size, 16:9) seen at zoom z around the point (fx, fy), as a W x H frame"""
    h, w = img.shape[:2]
    cw, ch = w / z, h / z
    x0 = min(max(fx * w - cw / 2, 0), w - cw)
    y0 = min(max(fy * h - ch / 2, 0), h - ch)
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def read_img(shot, n):
    g = (load_color if COLOR else load_gray)(f"{IMG}/{shot['path']}")
    x, y, w, h = shot["crop"]
    g = g[y:y + h, x:x + w]
    z0, z1 = shot.get("zoom", (1.0, 1.0))
    fx, fy = shot.get("focus", (0.5, 0.5))
    return np.stack([zoom_frame(g, z0 + (z1 - z0) * (i / max(1, n - 1)), fx, fy) for i in range(n)])


# ------------------------------------------------------------------ the reference's frame devices
_dot_yy, _dot_xx = np.mgrid[0:H, 0:W]
DOTS = ((((_dot_xx % 8) - 3.5) ** 2 + ((_dot_yy % 8) - 3.5) ** 2) < 2.7 ** 2).astype(np.float32)


def stipple(g, k):
    """the reference's dark embossed stipple (112, 192, 252, 317): the picture's relief as sparse grey dots on black"""
    rng = np.random.default_rng(5000 + k)
    relief = np.clip(g * 0.55 + (g - np.roll(np.roll(g, 3, 0), 3, 1)) * 1.6 + 30, 0, 255)
    p = (relief / 255.0) ** 1.6 * 0.62
    dots = (rng.random(g.shape) < p).astype(np.float32) * rng.uniform(120, 215, g.shape).astype(np.float32)
    return dots * 0.72


def halftone(g, pitch=11, angle=45):
    """an AM halftone screen at 45 degrees (the seal at 47-61, the portrait at 157)"""
    a = math.radians(angle)
    u = _dot_xx * math.cos(a) + _dot_yy * math.sin(a)
    v = -_dot_xx * math.sin(a) + _dot_yy * math.cos(a)
    du = (u % pitch) - pitch / 2
    dv = (v % pitch) - pitch / 2
    d = np.sqrt(du * du + dv * dv)
    r = (pitch * 0.62) * np.sqrt(np.clip(g, 0, 255) / 255.0)
    return np.clip((r - d) * 120 + 128, 0, 255) * (r > 0.3)


def beam(k, strength=1.0, y0=330, y1=760, spread=110):
    """a bright diagonal light beam across the frame (the leak at 7-8, the streak at 105-109)"""
    x = _xx / W
    yc = y0 + (y1 - y0) * x + 18 * math.sin(k * 1.7)
    d = (_yy - yc) / spread
    core = np.exp(-(d * 4) ** 2)
    glow = np.exp(-d ** 2)
    return (core * 0.9 + glow * 0.55) * 255 * strength * (0.75 + 0.25 * x)


def burst(k, cx=620, cy=560):
    """a white flash with rays (250-251, 305-306)"""
    dx, dy = _xx - cx, _yy - cy
    r = np.sqrt(dx * dx + dy * dy) + 1
    ang = np.arctan2(dy, dx)
    rays = 0.55 + 0.45 * np.cos(ang * 9 + k * 0.6) ** 8
    return np.clip(255 * (np.exp(-r / 520) * 1.25 + np.exp(-r / 160) * 0.9) * rays + 255 * np.exp(-r / 1400) * 0.35, 0, 255)


def FX(name, g, k):
    if name == "norm":
        return g
    if name == "inv":
        return 255 - g
    if name in ("thr", "thrinv"):
        y = lum(g)
        t = np.median(y)
        s = cv2.GaussianBlur(((y > t) * 255.0).astype(np.float32), (0, 0), 1.2)
        s = s if name == "thr" else 255 - s
        return tint(s, PALETTE["ink"]) if g.ndim == 3 else s
    if name == "crush":
        return (g / 255.0) ** 3.2 * 200
    if name == "bright":
        return np.clip(255 * (g / 255.0) ** 0.55 + 18, 0, 255)
    if name == "dim":
        return g * 0.5
    if name == "dark":
        return g * 0.16
    if name == "blurh":
        return cv2.blur(g, (241, 1))
    if name == "blurdark":
        return cv2.blur(g, (241, 1)) * 0.42
    if name == "blurbright":
        return np.clip(255 * (np.clip(cv2.blur(g, (241, 1)), 0, 255) / 255.0) ** 0.45 + 25, 0, 255)
    if name == "smear":
        return cv2.addWeighted(cv2.blur(g, (71, 1)), 0.75, g, 0.25, 0)
    if name == "smearv":
        return cv2.addWeighted(cv2.blur(g, (1, 91)), 0.85, g, 0.15, 0)
    if name == "invsmear":
        return 255 - cv2.addWeighted(cv2.blur(g, (71, 1)), 0.75, g, 0.25, 0)
    if name == "invwhip":
        return np.clip(255 - cv2.blur(g, (241, 1)) * 0.8, 0, 255)
    if name == "defocus":
        return cv2.GaussianBlur(g, (0, 0), 16)
    if name == "invblur":
        return 255 - cv2.GaussianBlur(g, (0, 0), 16)
    if name == "stip":
        d = stipple(lum(g), k)
        if g.ndim == 2:
            return d
        cs = cv2.GaussianBlur(g, (0, 0), 6)            # the dots take the picture's own colour
        return d[..., None] * np.clip(cs / np.maximum(lum(cs), 20)[..., None], 0.3, 1.8)
    if name == "noisy":
        rng = np.random.default_rng(7000 + k)
        keep = rng.random(g.shape[:2]) < 0.55
        noise = rng.normal(0, 9, g.shape[:2])
        if g.ndim == 3:
            keep, noise = keep[..., None], noise[..., None]
        return np.clip(g * 0.3 * keep + noise, 0, 255)
    if name == "dots":
        return (60 + g * 0.6) * (DOTS[..., None] if g.ndim == 3 else DOTS) * 1.15 + 18
    if name == "wire":
        e = cv2.Canny(np.clip(lum(g), 0, 255).astype(np.uint8), 40, 110)
        e = cv2.dilate(e, np.ones((2, 2), np.uint8)).astype(np.float32)
        return np.clip(g * 0.75 + (e[..., None] * EDGE if g.ndim == 3 else e) * 0.85, 0, 255)
    if name == "halftone":
        if g.ndim == 3:                                 # three screens, one per channel, at 15, 75 and 45 degrees
            return np.stack([halftone(g[..., c], 11, a) for c, a in zip(range(3), (15, 75, 45))], -1)
        return halftone(g)
    if name == "leak":
        b = beam(k, 0.9, 120, 520, 140)
        return np.clip(g + (b[..., None] * WARM if g.ndim == 3 else b), 0, 255)
    if name == "burst":
        b = burst(k)
        b = b[..., None] * FLASH if g.ndim == 3 else b
        return np.clip(255 - (255 - g) * (255 - b) / 255, 0, 255)
    if name == "edgenoise":
        rng = np.random.default_rng(8000 + k)
        out = g.copy()
        strip = rng.random((H, 100)) < np.linspace(0.65, 0.05, 100)[None, :]
        if g.ndim == 3:
            strip = strip[..., None]
        out[:, :100] = np.where(strip, 235.0, out[:, :100] * 0.6)
        return out
    if name.startswith("invfade"):
        return (255 - g) * int(name[7:]) / 100.0
    if name.startswith("fade"):
        return g * int(name[4:]) / 100.0
    raise ValueError(name)


# ------------------------------------------------------------------ the made pictures
def logo_mark(height):
    """Anduril's mark, white on black, cut from the end card of the user's 'Anduril Fight Unfair' video"""
    card = load_gray(f"{IMG}/logo_card.png")
    m = card[407:602, 440:648]
    s = height / m.shape[0]
    return cv2.resize(m, (int(m.shape[1] * s), height), interpolation=cv2.INTER_CUBIC)


def paste_max(dst, src, cx, cy):
    h, w = src.shape
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    if xa >= xb or ya >= yb:
        return dst
    dst[ya:yb, xa:xb] = np.maximum(dst[ya:yb, xa:xb], src[ya - y0:yb - y0, xa - x0:xb - x0])
    return dst


def paper_bg(seed=1, base=236):
    rng = np.random.default_rng(seed)
    p = load_gray(f"{REPO}/pattinson/assets/tex/paper.png")
    p = cv2.resize(p, (W, H))
    p = (p - p.mean()) * 1.8 + base
    fib = cv2.GaussianBlur(rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 1.5)
    p += cv2.resize(fib, (W, H)) * 9
    return np.clip(p, 0, 255)


def fingerprint(w, h, seed):
    """an inked print: ridges about 9 px apart, a whorl or a loop round a core, white on black (the card's look)"""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * (0.42 + 0.16 * rng.random()), h * (0.40 + 0.14 * rng.random())
    dx, dy = x - cx, (y - cy) / 1.25
    warp = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (9, 7)).astype(np.float32), (0, 0), 1.0), (w, h)) * 14
    r = np.sqrt(dx * dx + dy * dy) + warp
    ang = np.arctan2(dy, dx)
    kind = seed % 3
    phase = r + (np.sin(ang) * 22 if kind == 0 else ang * 9 if kind == 1 else np.cos(ang * 2) * 12)
    v = np.sin(2 * np.pi * phase / 9.5)
    ridges = np.clip((v + 0.15) * 3, 0, 1)
    oval = np.clip(1.6 - (((x - w / 2) / (w * 0.44)) ** 2 + ((y - h * 0.52) / (h * 0.48)) ** 2) - 0.12 * warp / 14, 0, 1)
    voids = cv2.resize(rng.random((26, 20)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) > 0.16
    ink = ridges * np.minimum(oval * 1.6, 1) * voids
    return cv2.GaussianBlur(ink * 238, (0, 0), 0.7)


def text_lines(d, x, y, w, n, fnt, fill, seed, lh=22):
    rng = np.random.default_rng(seed)
    words = ("the defense lattice autonomous sensor tower border drone program pentagon contract founder oculus "
             "facebook garage virtual reality arsenal costa mesa intercept fury roadrunner ghost altius").split()
    for i in range(n):
        s, line = "", []
        while True:
            wd = words[rng.integers(len(words))]
            if d.textlength(s + " " + wd, font=fnt) > w:
                break
            s = (s + " " + wd).strip()
        d.text((x, y + i * lh), s, font=fnt, fill=fill)


def plate_phone():
    """the phone on the newspapers, "TOP SECRET" on its screen (reference 110-116), Palmer on the screen"""
    im = Image.new("L", (W, H), 46)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(11)
    heads = ["DEFENSE STARTUP WINS", "THE NEW ARSENAL", "OCULUS FOUNDER", "AUTONOMY AT THE BORDER", "INSIDE THE FACTORY",
             "DRONES OVER THE DESERT", "THE GARAGE INVENTOR"]
    for i, (cx, cy, ang) in enumerate([(300, 260, -14), (1500, 210, 11), (1650, 820, -8), (230, 860, 9), (980, 120, 3),
                                       (1160, 960, -4), (720, 650, 21)]):
        sh = Image.new("L", (820, 1040), 0)
        sd = ImageDraw.Draw(sh)
        sd.rectangle([0, 0, 819, 1039], fill=int(226 + rng.integers(0, 18)))
        sd.text((40, 30), "THE DAILY LEDGER", font=font("serifb", 54), fill=30)
        sd.line([40, 100, 780, 100], fill=40, width=3)
        sd.text((40, 120), heads[i % len(heads)], font=font("narrow", 66), fill=20)
        for c in range(3):
            text_lines(sd, 40 + c * 250, 220, 225, 32, font("serif", 15), 70, 100 + i * 7 + c, 22)
        if i % 2 == 0:
            ph = load_gray(f"{IMG}/{['pr64.jpg', 'g15.jpg', 'pr69.jpg', 'o25.jpg'][i // 2 % 4]}")
            ph = cv2.resize(ph, (480, int(480 * ph.shape[0] / ph.shape[1])))[:300]
            sh.paste(Image.fromarray(np.clip(ph, 0, 255).astype(np.uint8)), (300, 420))
        sh = sh.rotate(ang, expand=True, fillcolor=0)
        mask = sh.point(lambda v: 255 if v > 0 else 0)
        im.paste(sh, (int(cx - sh.width / 2), int(cy - sh.height / 2)), mask)
    # a QR code beside the phone
    q = rng.random((25, 25)) > 0.5
    for (fx, fy) in ((0, 0), (18, 0), (0, 18)):
        q[fy:fy + 7, fx:fx + 7] = False
        q[fy:fy + 7, fx] = q[fy:fy + 7, fx + 6] = q[fy, fx:fx + 7] = q[fy + 6, fx:fx + 7] = True
        q[fy + 2:fy + 5, fx + 2:fx + 5] = True
    qr = Image.new("L", (25 * 9 + 36, 25 * 9 + 36), 240)
    qd = ImageDraw.Draw(qr)
    for yy in range(25):
        for xx in range(25):
            if q[yy, xx]:
                qd.rectangle([18 + xx * 9, 18 + yy * 9, 26 + xx * 9, 26 + yy * 9], fill=15)
    qr = qr.rotate(-17, expand=True, fillcolor=0)
    im.paste(qr, (1080, 300), qr.point(lambda v: 255 if v > 0 else 0))
    # the phone
    ph = Image.new("L", (440, 880), 0)
    pd = ImageDraw.Draw(ph)
    pd.rounded_rectangle([0, 0, 439, 879], 64, fill=12)
    pd.rounded_rectangle([18, 18, 421, 861], 50, fill=236)
    face = load_gray(f"{IMG}/p01.jpg")
    face = face[150:1350, 160:1380]
    face = cv2.resize(face, (404, 404 * face.shape[0] // face.shape[1]))
    face = np.clip((face - 30) * 1.15, 0, 255)
    fy0 = 190
    ph.paste(Image.fromarray(face[:620].astype(np.uint8)), (18, fy0))
    pd.text((52, 108), "TOP SECRET", font=font("sans", 50), fill=10)
    pd.rectangle([18, fy0 + 160, 421, fy0 + 196], fill=230)               # the glitch bar over the eyes
    ph_np = np.array(ph).astype(np.float32)
    ph_np[fy0 + 160:fy0 + 196, 18:422] = np.roll(ph_np[fy0 + 160:fy0 + 196, 18:422], 46, 1)
    ph = Image.fromarray(ph_np.astype(np.uint8))
    ph = ph.rotate(24, expand=True, fillcolor=0, resample=Image.BICUBIC)
    shadow = Image.new("L", ph.size, 0)
    shadow.paste(0, (0, 0), ph.point(lambda v: 255 if v > 0 else 0))
    base = np.array(im).astype(np.float32)
    m = cv2.GaussianBlur(np.array(ph.point(lambda v: 255 if v > 0 else 0)).astype(np.float32), (0, 0), 22) / 255.0
    x0, y0 = 520, 130
    hh, ww = m.shape
    base[y0 + 30:y0 + 30 + hh, x0 + 40:x0 + 40 + ww] *= 1 - 0.55 * m[:H - y0 - 30, :W - x0 - 40]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    im.paste(ph, (x0, y0), ph.point(lambda v: 255 if v > 0 else 0))
    # a signature scribble under the phone
    d = ImageDraw.Draw(im)
    pts = [(760 + i * 9, 1000 + 14 * math.sin(i * 0.9) + 6 * math.sin(i * 2.3)) for i in range(40)]
    d.line(pts, fill=30, width=3)
    return np.array(im).astype(np.float32)


def plate_dossier():
    """the dossier with the title, the photo and the hand notes (reference 307-308): ANDURIL / Palmer Luckey"""
    p = paper_bg(3, 238)
    im = Image.fromarray(p.astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.text((660, -18), "ANDURIL", font=font("narrow", 210), fill=12)
    d.line([1240, 40, 1340, 40], fill=20, width=4)
    d.polygon([(1240, 40), (1262, 28), (1262, 52)], fill=20)
    ph = load_gray(f"{IMG}/p01.jpg")[120:1500, 150:1390]
    ph = cv2.resize(ph, (560, int(560 * ph.shape[0] / ph.shape[1])))[:640]
    ph = np.clip((ph - 25) * 1.2, 0, 255)
    d.rectangle([666, 286, 1242, 1050], fill=210)
    im.paste(Image.fromarray(ph.astype(np.uint8)), (674, 294))
    d.rectangle([674, 940, 1234, 1040], fill=232)
    d.text((694, 952), "PALMER LUCKEY", font=font("sans", 30), fill=15)
    d.text((694, 992), "THE FOUNDER", font=font("sans", 26), fill=15)
    for c, (x0, y0) in enumerate([(40, 340), (1300, 300), (1300, 680)]):
        text_lines(d, x0, y0, 560, 15, font("serif", 19), 70, 300 + c, 25)
    hand = font("mono", 40)
    for txt, x, y, ang in [("OCULUS", 60, 70, -4), ("FACEBOOK", 70, 160, 3), ("$2 BILLION", 330, 140, -6),
                           ("FIRED", 90, 250, 2), ("FOUNDER", 1290, 120, -3), ("ARSENAL", 1500, 180, 4),
                           ("THE FOUNDER OF ANDURIL", 120, 990, -2), ("LATTICE", 1450, 1000, -5)]:
        t = Image.new("L", (int(d.textlength(txt, font=hand)) + 30, 60), 0)
        ImageDraw.Draw(t).text((15, 5), txt, font=hand, fill=255)
        t = t.rotate(ang, expand=True, resample=Image.BICUBIC)
        im.paste(20, (x, y), t)
    for (x0, y0, x1, y1) in [(310, 128, 620, 205), (60, 240, 250, 305), (1430, 990, 1680, 1060)]:
        d.ellipse([x0, y0, x1, y1], outline=25, width=4)
    for (x0, y0, x1, y1) in [(250, 280, 650, 420), (1280, 150, 1240, 300), (1600, 990, 1260, 860)]:
        d.line([x0, y0, x1, y1], fill=25, width=4)
    return np.array(im).astype(np.float32)


def plate_fprint():
    """the fingerprint card (reference 327-328), in English"""
    im = Image.new("L", (W, H), 10)
    d = ImageDraw.Draw(im)
    cw = (W - 100) // 4
    for col in range(4):
        for row in range(2):
            x0, y0 = 60 + col * cw, 40 + row * 520
            fp = fingerprint(cw - 70, 430, 31 + col * 2 + row * 11)
            im.paste(Image.fromarray(fp.astype(np.uint8)), (x0 + 30, y0 + 10), Image.fromarray((fp > 30).astype(np.uint8) * 255))
            d.line([x0, y0, x0, y0 + 500], fill=150, width=2)
    lab = font("serifb", 40)
    for col, t in enumerate(["THUMBS", "INDEX", "MIDDLE", "RING"]):
        tw = d.textlength(t, font=lab)
        d.text((60 + col * cw + (cw - tw) / 2, 482), t, font=lab, fill=225)
    d.line([40, 470, W - 40, 470], fill=170, width=2)
    d.line([40, 540, W - 40, 540], fill=170, width=2)
    d.text((W / 2 - 80, 548), "SERIES", font=font("serif", 46), fill=215)
    for txt, y in (("RIGHT HAND", 80), ("LEFT HAND", 600)):
        t = Image.new("L", (360, 40), 0)
        ImageDraw.Draw(t).text((0, 0), txt, font=font("serif", 28), fill=200)
        im.paste(200, (8, y), t.rotate(90, expand=True))
    return np.array(im).astype(np.float32)


def xray(path, crop, rot, seed):
    g = load_gray(f"{IMG}/{path}")
    x, y, w, h = crop
    g = g[y:y + h, x:x + w]
    g = cv2.resize(g, (W, H))
    if rot:
        M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, 1.18)
        g = cv2.warpAffine(g, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    cl = cv2.createCLAHE(3.0, (8, 8)).apply(np.clip(g, 0, 255).astype(np.uint8)).astype(np.float32)
    edges = np.abs(cv2.Laplacian(cv2.GaussianBlur(cl, (0, 0), 2), cv2.CV_32F, ksize=5))
    edges = np.clip(edges / np.percentile(edges, 99) * 255, 0, 255)
    film = 255 - np.clip(0.55 * (255 - cl) + 0.6 * edges, 0, 255)       # dark structure on a light film
    rng = np.random.default_rng(seed)
    blot = cv2.resize(cv2.GaussianBlur(rng.random((18, 32)).astype(np.float32), (0, 0), 1.5), (W, H))
    return np.clip(film * (0.82 + 0.25 * blot) + 20, 0, 255)


def plate(name, k, n, i):
    if name == "black":
        return np.zeros((H, W), np.float32)
    if name == "white":
        return paper_bg(9, 244)
    if name == "paper":
        g = paper_bg(5 + i, 246)
        rng = np.random.default_rng(60 + i)
        for _ in range(140):
            cv2.circle(g, (int(rng.integers(W)), int(rng.integers(H))), int(rng.integers(1, 3)), float(rng.uniform(60, 180)), -1)
        g[:, W - 60:] *= np.linspace(1, 0.35, 60)[None, :]          # the page's edge, as the reference's
        return g
    if name == "dust":
        rng = np.random.default_rng(80 + i)
        g = np.zeros((H, W), np.float32)
        for _ in range(260):
            cv2.circle(g, (int(rng.integers(W)), int(rng.integers(H))), int(rng.integers(1, 3)), float(rng.uniform(80, 230)), -1)
        for _ in range(3):
            x = int(rng.integers(W))
            cv2.line(g, (x, 0), (x + int(rng.integers(-40, 40)), H), 120.0, 1)
        return g
    if name == "map":
        m = load_gray(f"{REPO}/dimon-src/_heath/h_map_usa.png")
        m = cv2.resize(m[300:552, 600:1048], (W, H), interpolation=cv2.INTER_CUBIC)      # close on the lettering
        return np.clip((m - m.mean()) * 2.2 + 215, 0, 255)
    if name == "logo1":
        bg = lum(read_video("wsj", 180.0, 1, WSJ_CROP)[0])  # cropped clear of the WSJ bug in the top right
        bg = cv2.GaussianBlur(bg, (0, 0), 5) * 0.55
        bg += 255 * np.exp(-(((_xx - 420) / 520) ** 2 + ((_yy - 170) / 300) ** 2)) * 0.7
        mark = logo_mark(560)
        return np.clip(paste_max(bg, mark, 965, 545), 0, 255)  # centred, as the reference's seal
    if name == "logo2":
        g = np.zeros((H, W), np.float32)
        mark = logo_mark(1500)
        M = cv2.getRotationMatrix2D((mark.shape[1] / 2, mark.shape[0] / 2), 13, 1.0)
        mark = cv2.warpAffine(mark, M, (mark.shape[1], mark.shape[0]))
        g = paste_max(g, mark, 1330, 700)
        g = cv2.GaussianBlur(g, (0, 0), 2) * 0.92 + 255 * np.exp(-(((_xx - 640) / 300) ** 2 + ((_yy - 160) / 120) ** 2)) * 0.5
        return halftone(np.clip(g, 0, 255), pitch=9, angle=45)
    if name == "flare":
        base = 26 + 30 * (_xx / W) + 20 * (_yy / H)
        return np.clip(base + beam(k, 1.15, 210, 600, 270) + beam(k + 3, 0.5, 140, 520, 55), 0, 255)
    if name == "phone":
        return PLATES.setdefault("phone", plate_phone())
    if name == "dossier":
        return PLATES.setdefault("dossier", plate_dossier())
    if name == "fprint":
        return PLATES.setdefault("fprint", plate_fprint())
    if name == "xray1":
        return PLATES.setdefault("xray1", xray("pr64.jpg", (0, 0, 1920, 1080), 0, 1))
    if name == "xray2":
        return PLATES.setdefault("xray2", xray("pr67.jpg", (0, 0, 1920, 1080), -28, 2))
    raise ValueError(name)


PLATES = {}


def shot_frames(s):
    n = s["b"] - s["a"] + 1
    if s["kind"] == "vid":
        fr = grade(read_video(s["src"], s["t"], n, s.get("crop")), s["grade"])
    elif s["kind"] == "img":
        fr = grade(read_img(s, n), s["grade"])
    else:
        fr = np.stack([plate(s["name"], s["a"] + i, n, i) for i in range(n)])
        if COLOR:
            fr = np.stack([tint(f, PALETTE[s["name"]]) for f in fr])
        if s.get("zoom"):
            z0, z1 = s["zoom"]
            fr = np.stack([zoom_frame(f, z0 + (z1 - z0) * i / max(1, n - 1)) for i, f in enumerate(fr)])
    if COLOR and s.get("csat") is not None:          # the colour version tames the teal night-vision shots
        y = lum(fr)[..., None]
        fr = y + (fr - y) * s["csat"]
    fx = s.get("fx", {})
    return [FX(fx.get(s["a"] + i, "norm"), fr[i], s["a"] + i) for i in range(n)]


def encoder(name):
    out = f"{OUT}/assets/bg/{name}.mp4"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                             "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                            stdin=subprocess.PIPE)


def scenes(only=()):
    """each scene's frames, finished and streamed to its clip; only the current shot's frames are held"""
    check()
    by_frame = {}
    for s in SHOTS:
        for k in range(s["a"], s["b"] + 1):
            by_frame[k] = s
    for cid, f0, f1 in SCENES:
        if only and cid not in only:
            continue
        p, cur, frames = encoder(cid), None, None
        for k in range(f0, f1):
            s = by_frame[k]
            if s["id"] != cur:
                cur, frames = s["id"], shot_frames(s)
            p.stdin.write(finish(frames[k - s["a"]], k).tobytes())
        p.stdin.close()
        p.wait()
        print(f"  {os.path.relpath(OUT, REPO)}/assets/bg/{cid}.mp4  {f1 - f0} frames")


def audio():
    """the reference's own score (music and sound only, no voice), so every cut lands where its sound does"""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", REF, "-vn", "-ar", "48000", "-ac", "2", f"{ROOT}/assets/audio/score.wav"], check=True)
    print("  audio/score.wav")


def stills():
    """the logo for the compositions (white on transparent), from the user's 'Anduril Fight Unfair' end card"""
    card = load_gray(f"{IMG}/logo_card.png")
    for name, (x, y, w, h) in {"anduril_mark": (440, 407, 208, 195), "anduril_word": (657, 431, 757, 145)}.items():
        a = np.clip(card[y:y + h, x:x + w], 0, 255).astype(np.uint8)
        rgba = np.dstack([np.full_like(a, 255)] * 3 + [a])
        Image.fromarray(rgba, "RGBA").save(f"{ROOT}/assets/img/{name}.png")
        print(f"  img/{name}.png")
    # the glowing print in the ID bracket (reference 335-338 and 360-373): white ridges on transparent, a soft halo
    fp = fingerprint(200, 260, 7) / 238.0
    a = np.clip(fp + cv2.GaussianBlur(fp, (0, 0), 7) * 0.55, 0, 1)
    rgba = np.dstack([np.full(a.shape, 255, np.uint8)] * 3 + [(a * 255).astype(np.uint8)])
    Image.fromarray(rgba, "RGBA").save(f"{ROOT}/assets/img/fp_small.png")
    print("  img/fp_small.png")


if __name__ == "__main__":
    args = [a for a in sys.argv[2:]]
    if "--audio" in args:
        audio()
    if "--stills" in args:
        stills()
    ids = [a for a in args if not a.startswith("--")]
    if ids or not [a for a in args if a != "--color"]:
        scenes(tuple(ids))
