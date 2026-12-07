#!/usr/bin/env python3
"""Bake the Warren Buffett film's pictures and sound.

Pictures: each scene of tools/edl.py becomes one clip, assets/bg/<scene>.mp4 (1920x1080, 60 fps, x264 CRF 18), as the
BlackRock film's backgrounds were, so the one slow push moves on every one of the 60 frames a second.

  frames     every film frame is read at its own time: a 24, 25 or 29.97 fps source is blended between the two source
             frames either side of that time (as the Ashton edit's clips were), never repeated, so its motion stays
             even; a 60 fps source lands on its own frames
  cleaning   burned-in captions out (byint's words and the Charlie reel's yellow name: their box refilled column by
             column from the curtain above and below it); logos, channel bugs and subtitles are cropped off
  framing    the crop, then one slow push at the same speed in every shot (1.2 % a second), sub-pixel (Lanczos)
  levels     black and white points from the shot's own frames
  devices    a white bloom at each section change (r1 / r2's flash frames), the 3x3 squares into Munger (preset
             founder-squares), dim, the counters (preset counter-roll) and the name mosaic (preset name-mosaic); no
             zoom-throughs, whips or negatives: the film is one continuous drift
  the look   of the reference reels r1 / r2: warm faded grade, mist and bloom, soft sides, a little lens fringe and
             vignette, then paper fibre, dust (15 Hz) and fine grain (30 Hz)

Sound: assets/audio/dialogue.wav (every spoken piece, levelled), assets/audio/music.wav (Leanin (Slowed) to the Yahoo
clip, then My Way to the end, ducked under speech) and assets/audio/mix.wav (the two, at -14 LUFS).

usage: python3 -I tools/prep.py <scratch>/wb [scene ...] [--audio] [--sheet] [--jobs N]
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from edl import (COUNTERS, DIALOGUE, FPS, H, LEANIN_IN, LEANIN_OUT, MOSAIC_FLIP, MOSAIC_RECTS,  # noqa: E402
                 MOSAIC_TILES, MW_CODA, MW_CODA_FILM, MW_END, MW_FACED, MW_FACED_FILM, MW_P2_END, MW_SHIFT,
                 MW_WAY_END, SCENES, SOURCES, TOTAL, W, film_words)
import edl as E  # noqa: E402

V3 = getattr(E, "V3", None)                 # "A" / "B" for version 3 (tools/edl3.py), None for version 2
# version 3's scenes: B's in bg3 (A's too until its third round); A's third round in its own folder
AUDIO_DIR = os.environ.get("BUFFETT_AUDIO_DIR") or f"{ROOT}/assets/audio"   # A r7: a hook version's mix in RAM
HOOK = getattr(E, "HOOK", "")              # A r7's second hook ("test"): its own cold open, its own mix name
BG = ({"A": "bg3a8" + (f"_{HOOK}" if HOOK else ""), "M": "bg3m"}.get(V3, "bg3")) if V3 else "bg"   # M: the montage;
# A r8 (7 Dec): its own folder (in RAM: assets/bg3a8 -> /dev/shm/bg3a8), the scenes r8 leaves alone copied from bg3a
TEX_V = getattr(E, "TEX", 1.0)              # the paper, dust and grain, against version B's (edl3.TEX)

args = [a for a in sys.argv[1:] if not a.startswith("--")]
JOBS = 3
if "--jobs" in sys.argv:
    JOBS = int(sys.argv[sys.argv.index("--jobs") + 1])
    args.remove(sys.argv[sys.argv.index("--jobs") + 1])
SCR = os.path.abspath(args[0]) if args else ""
ONLY = args[1:]
CRF = 18
cv2.setNumThreads(2)
ISF = f"{ROOT}/assets/fonts/InstrumentSerif-Regular.woff2"
TERMES = f"{ROOT}/assets/fonts/TeXGyre-termes-regular.woff2"   # A r8: the captions' serif (the "Cherry Coke" type)


def f_of(t):
    return int(round(t * FPS))


def ease_s(v, p=3.0):
    """mirrored power ease in-out, 0..1"""
    v = min(1.0, max(0.0, v))
    return 0.5 * (2 * v) ** p if v < 0.5 else 1 - 0.5 * (2 * (1 - v)) ** p


# ------------------------------------------------------------------------------------------------------ sources
_PROBE = {}


def probe(path):
    if path not in _PROBE:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=width,height,r_frame_rate", "-of", "csv=p=0", path],
                             capture_output=True, text=True, check=True).stdout.strip().split(",")
        n, d = out[2].split("/")
        _PROBE[path] = (int(out[0]), int(out[1]), float(n) / float(d))
    return _PROBE[path]


def src_path(key):
    return f"{SCR}/{SOURCES[key][0]}"


class Reader:
    """a source's frames from `at`, decoded once and in order. frame(q) is the picture at source position q (in source
    frames from the first decoded one): the two frames either side of q blended by their distance to it"""

    def __init__(self, key, at, dur, clean=None):
        self.path = src_path(key)
        self.sw, self.sh, self.r = probe(self.path)
        self.proc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0.0, at):.4f}", "-i", self.path,
                                      "-t", f"{dur + 4.0 / self.r:.4f}", "-map", "0:v:0", "-f", "rawvideo",
                                      "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.size = self.sw * self.sh * 3
        self.buf, self.n, self.eof, self.clean, self.t0 = {}, 0, False, clean, max(0.0, at)

    def _get(self, j):
        while self.n <= j and not self.eof:
            b = self.proc.stdout.read(self.size)
            if len(b) < self.size:
                self.eof = True
                break
            fr = np.frombuffer(b, np.uint8).reshape(self.sh, self.sw, 3)
            if self.clean:
                fr = self.clean(fr, self.t0 + self.n / self.r)
            self.buf[self.n] = fr
            self.n += 1
            for old in [k for k in self.buf if k < self.n - 3]:
                del self.buf[old]
        if not self.buf:
            raise RuntimeError(f"no frames from {self.path}")
        j = max(min(j, self.n - 1), min(self.buf))
        return self.buf[j]

    def frame(self, q):
        q = max(0.0, q)
        j = int(np.floor(q))
        w = q - j
        a = self._get(j).astype(np.float32)
        if w < 0.02:
            return a
        b = self._get(j + 1).astype(np.float32)
        if w > 0.98:
            return b
        return a * (1 - w) + b * w

    def close(self):
        self.proc.stdout.close()
        self.proc.kill()
        self.proc.wait()


def grab_one(key, t, clean=None):
    """one source frame (uint8 RGB) at source time t"""
    path = src_path(key)
    sw, sh, _ = probe(path)
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.4f}", "-i", path, "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw[:sw * sh * 3], np.uint8).reshape(sh, sw, 3)
    return clean(fr, t) if clean else fr


# ------------------------------------------------------------------------------------------------------ cleaning
def colfill(fr, box, seed):
    """the rectangle box = (x0, y0, x1, y1) refilled from the rows just above and below it, column by column (the
    curtains behind these captions fold vertically, so each column keeps its own fold), with the cloth's fine noise
    and a 5 px feathered edge"""
    x0, y0, x1, y1 = box
    a = 6
    top = np.median(fr[y0 - a:y0, x0:x1].astype(np.float32), axis=0)
    bot = np.median(fr[y1:y1 + a, x0:x1].astype(np.float32), axis=0)
    h, w = y1 - y0, x1 - x0
    u = ((np.arange(h, dtype=np.float32) + 0.5) / h)[:, None, None]
    fill = top[None] * (1 - u) + bot[None] * u
    ref = fr[max(0, y0 - 30):y0, x0:x1].astype(np.float32)
    sd = float(np.std(ref - cv2.GaussianBlur(ref, (0, 0), 2.0)))
    n = np.random.default_rng(seed).normal(0, sd, (h, w)).astype(np.float32)
    fill = fill + cv2.GaussianBlur(n, (0, 0), 0.8)[..., None] * 1.6
    ry = np.minimum(np.arange(h) + 0.5, h - np.arange(h) - 0.5)[:, None] / 5.0
    rx = np.minimum(np.arange(w) + 0.5, w - np.arange(w) - 0.5)[None, :] / 5.0
    m = np.clip(np.minimum(ry, rx), 0, 1)[..., None]
    out = fr.copy()
    out[y0:y1, x0:x1] = np.clip(fr[y0:y1, x0:x1] * (1 - m) + fill * m, 0, 255).astype(np.uint8)
    return out


BYINT_BOX = (1056, 492, 1624, 602)      # every caption of the two byint windows (x 1073-1601, y 504-583) and its edge


def clean_byint(fr, t):
    """byint's white words, right of Buffett's head over the plain curtain: that rectangle refilled (the camera is
    locked off and nothing else ever enters it in the windows the film uses, 0-1.6 s and 15.9-18.2 s)"""
    return colfill(fr, BYINT_BOX, int(round(t * 30)))


_CBOX = {}


def charlie_boxes():
    """the Charlie reel's pale yellow name, per source frame (30 fps): the box of its letters (the row band with the
    most letter pixels, so the See's boxes on the table don't count), joined over +-2 frames so the frames where it
    jumps to its second place are covered, plus its dark halo"""
    if not _CBOX:
        ry0, ry1, rx0, rx1 = 600, 790, 200, 520
        raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{SCR}/src/charlie.mp4", "-t", "9.0", "-vf",
                              f"crop={rx1 - rx0}:{ry1 - ry0}:{rx0}:{ry0}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True, check=True).stdout
        zs = np.frombuffer(raw, np.uint8).reshape(-1, ry1 - ry0, rx1 - rx0, 3)
        found = {}
        for k, z in enumerate(zs):
            r, g, b = [z[..., i].astype(np.int16) for i in range(3)]
            let = ((r > 180) & (g > 170) & (b > 100) & (b < r - 35) & (np.abs(r - g) < 25)).astype(np.uint8)
            n, lab, st, cen = cv2.connectedComponentsWithStats(let, 8)
            ok = (st[:, cv2.CC_STAT_AREA] >= 6) & (st[:, cv2.CC_STAT_HEIGHT] <= 34) & (st[:, cv2.CC_STAT_WIDTH] <= 40)
            ok[0] = False
            if st[ok, cv2.CC_STAT_AREA].sum() < 60:
                continue
            cy = cen[:, 1]
            best = max(range(0, ry1 - ry0 - 36), key=lambda y: st[ok & (cy >= y) & (cy < y + 36), cv2.CC_STAT_AREA].sum())
            ok &= (cy >= best) & (cy < best + 36)
            ys, xs = np.nonzero(ok[lab])
            found[k] = (xs.min() + rx0, ys.min() + ry0, xs.max() + rx0 + 1, ys.max() + ry0 + 1)
        for k in range(len(zs)):
            cand = [j for j in range(k - 2, k + 3) if j in found]
            if not cand:
                continue
            # joined only with the frames where the name sits in the same place: the union of its two places (where it
            # jumps, at the reel's cuts) made a box over the table and the wall, refilled as a streak or a pale block
            ref = found[k] if k in found else found[min(cand, key=lambda j: abs(j - k))]
            near = [found[j] for j in cand if abs(found[j][1] - ref[1]) < 20]
            _CBOX[k] = (min(n[0] for n in near) - 14, min(n[1] for n in near) - 13,
                        max(n[2] for n in near) + 14, max(n[3] for n in near) + 13)
    return _CBOX


def clean_charlie(fr, t):
    k = int(round(t * 30))
    box = charlie_boxes().get(k)
    return colfill(fr, box, k) if box else fr


BEST_BUG = (950, 20, 1280, 108)        # the 2022 meeting's "2022 Berkshire Hathaway" logo (x 958-1279, y 26-101)


def clean_best(fr, t):
    """the meeting's logo, top right over the plain curtain, refilled (version A's first shot: its crop takes the
    logo's left third)"""
    return colfill(fr, BEST_BUG, int(round(t * 30)))


CLEAN = {"byint": clean_byint, "charlie": clean_charlie, "best": clean_best}


# ------------------------------------------------------------------------------------------------------ framing
PUSH, PUSH_MAX = 0.012, 0.06     # every shot's one slow push: 1.2 % a second (6 % at most), linear and the same in every
                                 # shot, so the drift runs on through the cuts and never starts, stops or zooms


def frame_geometry(shot, sw, sh, u):
    """the source rectangle shown at shot progress u (0..1): the crop (zoom[0] its starting scale), pushed in about the
    focus point at the film's one push speed"""
    x, y, w, h = shot.get("crop") or SOURCES[shot["src"]][1] or (0, 0, sw, sh)
    if w / h > W / H + 1e-3:                         # make it 16:9 (trim the sides) if a crop is not
        nw = h * W / H
        x, w = x + (w - nw) / 2, nw
    elif w / h < W / H - 1e-3:
        nh = w * H / W
        y, h = y + (h - nh) / 2, nh
    z0 = shot.get("zoom", (1.0, 1.0))[0]
    z = z0 * (1.0 + min(PUSH_MAX, PUSH * (shot["t1"] - shot["t0"])) * u)
    fx, fy = shot.get("focus", (0.5, 0.5))
    cx, cy = x + fx * w, y + fy * h
    nw, nh = w / z, h / z
    return cx - fx * nw, cy - fy * nh, nw, nh


def framed(src, rect, f=1):
    """src (float32 RGB 0..255) through the rectangle onto the frame (1/f size), sub-pixel, Lanczos"""
    x, y, w, h = rect
    s = (W / f) / w
    m = np.float32([[s, 0, -x * s], [0, s, -y * s]])
    return cv2.warpAffine(src, m, (W // f, H // f), flags=cv2.INTER_LANCZOS4 if f == 1 else cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_REFLECT)


# ------------------------------------------------------------------------------------------------------ the look
LUMA = np.float32([0.2126, 0.7152, 0.0722])
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
DX, DY = (XX + 0.5) / W - 0.5, (YY + 0.5) / H - 0.5
R_EDGE = np.sqrt((DX / 0.5) ** 2 + 0.30 * (DY / 0.5) ** 2)               # mostly the sides
SIDE = np.clip((R_EDGE - 0.40) / (1.00 - 0.40), 0, 1)
SIDE = (SIDE * SIDE * (3 - 2 * SIDE))[..., None].astype(np.float32)
R_VIG = np.sqrt((DX / 0.5) ** 2 + (DY / 0.5) ** 2) / np.sqrt(2)
VIG = (1.0 - 0.20 * np.clip(R_VIG, 0, 1) ** 2.4)[..., None].astype(np.float32)
del YY, XX, DX, DY, R_EDGE, R_VIG
CA = 0.0030                                                              # lateral colour: R out, B in, at the edges


def _tex(name, shape=(H, W)):
    im = cv2.imread(f"{ROOT}/assets/tex/{name}.jpg", cv2.IMREAD_COLOR)
    im = cv2.resize(im, (shape[1], shape[0]), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0


TEX = {}


def textures():
    if not TEX:
        TEX["dust"] = _tex("dust")
        p = _tex("paper") @ LUMA
        TEX["paper_hp"] = (p - cv2.GaussianBlur(p, (0, 0), 25))[..., None]        # the paper's fibre, mean zero
        rng = np.random.default_rng(1930)
        TEX["grain"] = []
        for _ in range(12):
            g = rng.standard_normal((H, W)).astype(np.float32)
            TEX["grain"].append(cv2.GaussianBlur(g, (0, 0), 0.65)[..., None])
    return TEX


def blur_small(img, f, sigma):
    """a wide Gaussian blur done at 1/f size"""
    s = cv2.resize(img, (W // f, H // f), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), sigma)
    return cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR)


def lateral_ca(img):
    out = img.copy()
    for ch, s in ((0, 1 + CA), (2, 1 - CA)):
        m = np.float32([[s, 0, (1 - s) * W / 2], [0, s, (1 - s) * H / 2]])
        out[..., ch] = cv2.warpAffine(img[..., ch], m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out


def grain_at(k):
    """the grain for film frame k: a new pattern 30 times a second (every 2nd frame), never a short loop"""
    g = k // 2
    t = textures()["grain"][g % 12]
    return np.roll(np.roll(t, (g * 389) % H, axis=0), (g * 1201) % W, axis=1)


def look(x, k, bw=False, side=1.0, tex=1.0, full=False):
    """x: float32 RGB 0..1 (levelled). k: film frame number (grain and dust). tex: the paper, dust and grain against
    version B's; full: the footage at full quality (no texture, no soft sides or lens fringe, a little mist)"""
    t = textures()
    y = x @ LUMA
    if bw:
        x = np.repeat(y[..., None], 3, axis=2)
    # warm faded grade
    x = y[..., None] + (x - y[..., None]) * (0.86 if not bw else 1.0)
    x = x + 0.22 * (x * x * (3 - 2 * x) - x)                                   # a gentle S
    y = x @ LUMA
    warm = np.stack([0.030 * y, 0.008 * y, -0.040 * y], axis=-1)              # cream highlights
    cool = np.stack([-0.010 * (1 - y), 0.006 * (1 - y), 0.016 * (1 - y)], axis=-1)   # a little teal in the shadows
    x = np.clip(x + warm + cool, 0, 1)
    x = 0.055 + x * (0.945 - 0.055)                                            # lifted blacks, soft whites
    # diffusion: mist and bloom
    mist = blur_small(x, 4, 5.0)
    x = x + (0.10 if full else 0.30) * np.clip(mist - x, 0, None)
    hl = np.clip((x @ LUMA - 0.60) / 0.40, 0, 1)[..., None] ** 1.6 * x
    x = x + (0.15 if full else 0.38) * blur_small(hl, 4, 9.0) * np.float32([1.0, 0.86, 0.66])
    # soft sides and the lens
    if not full:
        soft = blur_small(x, 2, 4.5)
        sd = SIDE * side
        x = x * (1 - sd) + soft * sd
        x = lateral_ca(x)
    x = x * VIG
    if full or tex <= 0:
        return np.clip(x, 0, 1)
    # texture: paper fibre, dust flicker (15 Hz), grain (30 Hz)
    x = x + 0.035 * tex * t["paper_hp"]
    j = (k // 4) * 7919
    dx, dy = (j % 997) - 498, ((j // 997) % 563) - 281
    d = np.roll(np.roll(t["dust"], dy, axis=0), dx, axis=1)
    if (k // 4) % 2:
        d = d[::-1]
    x = 1 - (1 - x) * (1 - 0.07 * tex * d)                                     # screen, 7%
    x = x + grain_at(k) * tex * (0.016 + 0.018 * (1 - np.abs(x @ LUMA - 0.5)[..., None] * 2) * 0.5)
    return np.clip(x, 0, 1)


def shot_levels(shot):
    """black and white points from the shot's own luminance (8 frames a second, small), kept gentle"""
    path = src_path(shot["src"])
    sw, sh, _ = probe(path)
    dur = max(0.2, (shot["t1"] - shot["t0"]) * shot.get("speed", 1.0))
    h2 = int(round(sh * 480 / sw / 2)) * 2
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{shot['at']:.4f}", "-i", path, "-t", f"{dur:.4f}",
                          "-vf", f"fps=8,scale=480:{h2}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h2, 480, 3)
    x, y, w, h = frame_geometry(shot, sw, sh, 0.5)
    s = 480 / sw
    x0, y0 = max(0, int(x * s)), max(0, int(y * s))
    crop = fr[:, y0:int((y + h) * s), x0:int((x + w) * s)].astype(np.float32) / 255.0
    ys = (crop @ LUMA).ravel()
    lo, hi = np.percentile(ys, [0.5, 99.6])
    return min(lo, 0.10) * 0.8, float(np.clip(hi, 0.78, 1.0))


def levelled(fr, shot, lv):
    """float32 0..255 picture -> levelled 0..1 (the shot's black and white points, its own lift / gain / gamma, dim)"""
    black, white = lv
    x = (fr / 255.0 - black) / (white - black)
    x = np.clip(x * shot.get("gain", 1.0) + shot.get("lift", 0.0), 0, 1) ** shot.get("gamma", 1.0)
    k = shot.get("dim")
    if k:                                        # under a counter or a card: darker, a little less colour
        y = (x @ LUMA)[..., None]
        x = (y + (x - y) * (1 - 0.7 * (1 - k))) * k
    g = shot.get("grad")
    if g:                                        # a graduated filter: the lower frame darker under the words, the
        x = x * _grad(x.shape[0], g)             # faces above it as they were
    return x.astype(np.float32)


_GRADS = {}


def _grad(h, k):
    """1 down to 42% of the height, easing to k at 92% and below (smoothstep)"""
    if (h, k) not in _GRADS:
        u = np.clip((np.linspace(0, 1, h, dtype=np.float32) - 0.42) / 0.50, 0, 1)
        u = u * u * (3 - 2 * u)
        _GRADS[(h, k)] = (1 - (1 - k) * u)[:, None, None].astype(np.float32)
    return _GRADS[(h, k)]


# ------------------------------------------------------------------------------------------------------ type (counters)
def text_mask(text, path, size, track=-0.045):
    f = ImageFont.truetype(path, size)
    widths = [f.getlength(ch) for ch in text]
    tw = int(sum(widths) + track * size * (len(text) - 1)) + 40
    im = Image.new("L", (tw, int(size * 1.35)), 0)
    d = ImageDraw.Draw(im)
    x = 20
    for ch, w in zip(text, widths):
        d.text((x, int(size * 0.08)), ch, fill=255, font=f)
        x += w + track * size
    a = np.asarray(im).astype(np.float32) / 255.0
    cols = np.where(a.max(axis=0) > 0.02)[0]
    return a[:, cols.min():cols.max() + 1]


def glow_white(base, a, k_glow=1.0, bloom=0.0):
    """white type with a white halo (a soft one, wider and brighter when it blooms); base 0..255"""
    g1 = cv2.GaussianBlur(a, (0, 0), 6 + 10 * bloom)
    g2 = cv2.GaussianBlur(a, (0, 0), 22 + 40 * bloom)
    halo = np.clip(0.55 * g1 + 0.35 * g2, 0, 1) * (k_glow + 1.4 * bloom)
    out = base * (1 - np.clip(halo, 0, 0.9)[..., None]) + 255 * np.clip(halo, 0, 0.9)[..., None]
    return out * (1 - a[..., None]) + np.float32([248, 244, 236]) * a[..., None]


STEP = 5                                  # a counter state holds 5 frames (12 fps)


def kicker(c, font, landed, cy, size):
    """A r8 (notes 7, 9 on A r6: "too much gap between the two lines", "make this as rick rubin video font"): the words
    before a figure as the Rick Rubin reel's kicker ("won • / nine Grammys"), small, centred and tight over the landed
    figure: its letters' foot a tenth of the figure's size over the figure's top. -> (mask, top y, onset)"""
    km = text_mask(c["kicker"], font, int(round(size * 0.30)), 0.0)
    rows = np.where(landed.max(axis=1) > 0.05)[0]
    ink_top = cy - landed.shape[0] / 2 + rows.min()
    krows = np.where(km.max(axis=1) > 0.05)[0]
    return km, int(round(ink_top - 0.10 * size - krows.max())), c["t_kick"]


def paste_kicker(canvas, kick, tc):
    """the kicker on its onset with the captions' serif entrance (build_v3.RUBIN_IN: from 0.45 and a little blurred,
    settled 0.32 s later)"""
    km, ky, t_on = kick
    if tc < t_on:
        return
    u = min(1.0, (tc - t_on) / 0.32)
    u = u * u * (3 - 2 * u)
    m = km if u >= 1.0 else cv2.GaussianBlur(km, (0, 0), 0.3 + 3.5 * (1 - u))
    a = 0.45 + 0.55 * u
    kh, kw = m.shape
    x0 = (W - kw) // 2
    y0 = ky + int(round(4 * (1 - u)))
    ys0, ys1 = max(0, y0), min(H, y0 + kh)
    if ys1 > ys0:
        canvas[ys0:ys1, x0:x0 + kw] = np.maximum(canvas[ys0:ys1, x0:x0 + kw], a * m[ys0 - y0:ys1 - y0])


class YearRoll:
    """A r8 (note 4 on A r6: "typography is too simple, no animation, no highlight / emphasis on 1965"): the user's
    preset crisis-date-grid's year over the picture (its frame by frame at 60 fps): from the year's onset the frame is a
    negative, blurred, for 4 frames; then a later year lifted grey, two more counting down, and the year held, its glow
    flaring as it lands; the kicker ("in") over it on its own onset, as the counters' (edl3 YEARS)"""

    def __init__(self, key):
        c = E.YEARS[key]
        self.seq, self.size, self.cy, self.t_on = c["seq"], c["size"], c["cy"], c["t_on"]
        self.masks = {v: text_mask(v, TERMES, self.size, -0.012) for _, v, _ in self.seq}
        self.kick = kicker(c, TERMES, self.masks[self.seq[-1][1]], self.cy, self.size)
        self.hold = sum(n for n, _, _ in self.seq[:-1])          # frames from the onset to the held year

    def apply(self, img, k):
        tc = (k + 0.5) / FPS
        base = img * 255.0
        canvas = np.zeros((H, W), np.float32)
        paste_kicker(canvas, self.kick, tc)
        neg, bloom = False, 0.0
        if tc >= self.t_on:
            j, acc = int((tc - self.t_on) * FPS), 0
            val, style = self.seq[-1][1], "hold"
            for n, v, sty in self.seq:
                if n == 0 or j < acc + n:
                    val, style = v, sty
                    break
                acc += n
            m = self.masks[val] * (0.55 if style == "grey" else 1.0)
            mh, mw = m.shape
            x0, y0 = (W - mw) // 2, int(self.cy - mh / 2)
            canvas[y0:y0 + mh, x0:x0 + mw] = np.maximum(canvas[y0:y0 + mh, x0:x0 + mw], m)
            neg = style == "neg"
            if style == "hold":
                bloom = 0.7 * max(0.0, 1.0 - (j - self.hold) / 14.0)
        out = glow_white(base, canvas, k_glow=0.95, bloom=bloom)
        if neg:
            out = 255.0 - cv2.GaussianBlur(out, (0, 0), 2.5)
        return np.clip(out / 255.0, 0, 1)


class Counter:
    """preset counter-roll: a soft white frame, the first value sharp, then the figure rolls up on 12 fps steps (an
    ease-out cubic, smeared along the roll) and lands on its word; the last two steps slide off to the left"""

    def __init__(self, key, t0, t1):
        c = COUNTERS[key]
        t0, t1 = c.get("t0", t0), c.get("t1", t1)            # a run over several shots
        self.t0, self.n = t0, f_of(t1) - f_of(t0)
        self.t_land = c["t_land"]
        self.size = c.get("size", 250)                       # version 3 sets a smaller one, in the lower third
        font, track = (TERMES, -0.012) if c.get("font") == "termes" else (ISF, -0.045)
        self.masks = [text_mask(f"{v}{c['suffix']}", font, self.size, track) for v in c["values"]]
        self.step = c.get("step", STEP)                      # A r8: a new figure every 3 frames
        self.tick = c.get("tick", False)                     # A r8: each figure sharp in place (a counter, no roll)
        self.L = int(self.size * 1.08)
        self.cy = c.get("cy", 470)
        self.kick = kicker(c, font, self.masks[-1], self.cy, self.size) if c.get("kicker") else None
        self.band = (self.cy - int(0.62 * self.L), self.cy + int(0.62 * self.L))
        self.N = len(self.masks) - 1
        self.t_roll = t0 + 2 * self.step / FPS
        yy = np.arange(H, dtype=np.float32)[:, None]
        self.bm = np.clip(np.minimum(yy - self.band[0], self.band[1] - yy) / 18.0, 0, 1)

    def pos(self, ts):
        u = min(1.0, max(0.0, (ts - self.t_roll) / max(0.1, self.t_land - self.t_roll)))
        return self.N * (1 - (1 - u) ** 3)

    def apply(self, img, i):
        """img: the looked frame, 0..1; i: frame within the shot"""
        st = i // self.step
        base = img * 255.0
        if st == 0:                                              # the reel's soft white frame
            return np.clip((cv2.GaussianBlur(base, (0, 0), 20) * 0.25 + 205) / 255.0, 0, 1)
        ts = self.t0 + st * self.step / FPS
        pos = self.pos(ts)
        speed = 0.0 if self.tick else abs(self.pos(ts + self.step / FPS) - pos)   # values per step
        k0 = int(np.floor(pos))
        frac = pos - k0
        if self.tick:                                            # A r8: the nearest figure, sharp, in its place
            k0, frac = min(self.N, int(round(pos))), 0.0
        canvas = np.zeros((H, W), np.float32)
        if self.kick is not None:
            paste_kicker(canvas, self.kick, self.t0 + (i + 0.5) / FPS)
        rows = ((k0, 0.0),) if self.tick else ((k0, -frac * self.L), (min(self.N, k0 + 1), (1 - frac) * self.L))
        for k, off in rows:
            if k0 >= self.N and k != k0:
                continue
            m = self.masks[k]
            mh, mw = m.shape
            x0 = (W - mw) // 2
            y0 = int(self.cy - mh / 2 + off)
            ys0, ys1 = max(0, y0), min(H, y0 + mh)
            if ys1 > ys0:
                canvas[ys0:ys1, x0:x0 + mw] = np.maximum(canvas[ys0:ys1, x0:x0 + mw], m[ys0 - y0:ys1 - y0])
        blur = int(min(140, speed * self.L * 0.9))              # the roll's vertical smear
        if blur > 2:
            canvas = cv2.filter2D(canvas, -1, np.full((blur, 1), 1.0 / blur, np.float32))
        if self.kick is None:
            canvas *= self.bm
        steps_left = (self.n - 1) // self.step - st               # the exit: the last two steps slide to the left
        if steps_left <= 1:
            dx = -340 if steps_left == 1 else -980
            canvas = cv2.warpAffine(canvas, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H))
            canvas = cv2.filter2D(canvas, -1, np.full((1, 60), 1 / 60, np.float32))
        out = glow_white(base, canvas, k_glow=0.9)
        out = out + grain_at(2 * st) * 4.0                         # the preset's grain on the type, per step
        return np.clip(out / 255.0, 0, 1)


# ------------------------------------------------------------------------------------------------------ devices
TILE_SEQ = ["CWCCBCCWC", "WCBNCWBCN", "NWNBNNWNB", "NNWNNBNNN"]     # preset founder-squares, 3 frames each


def tiles2(cur, nxt, pat, gap=6):
    out = np.full((H, W, 3), 10 / 255.0, np.float32)
    tw, th = W // 3, H // 3
    for k, c in enumerate(pat):
        r, q = divmod(k, 3)
        x, y = q * tw + gap // 2, r * th + gap // 2
        src = {"C": cur, "N": nxt}.get(c)
        if src is None:
            out[y:y + th - gap, x:x + tw - gap] = (246 if c == "W" else 6) / 255.0
        else:
            out[y:y + th - gap, x:x + tw - gap] = src[y:y + th - gap, x:x + tw - gap]
    return out


def is_neg(shot, i, t_frame):
    """preset founder-squares' negatives: neg=N inverts the even 24 fps frames 2..N after the shot's cut"""
    n = shot.get("neg", 0)
    if not n:
        return False
    f24 = int((t_frame - shot["t0"]) * 24 + 1e-6)
    return 2 <= f24 <= n and f24 % 2 == 0


FLASH_D = 0.15          # version 3's soft flash: the incoming shot clears out of it over this long


def zoom_through(shot, tc):
    """A r8 (note 6 on A r6, "it'd be good if there was a transition here"): zout=seconds pushes the outgoing shot in
    fast with a zoom blur into its white bloom; zin=seconds brings the incoming one back out of it. -> (scale, spread)"""
    d = shot.get("zout")
    if d:
        u = (tc - (shot["t1"] - d)) / d
        if u > 0:
            u = min(1.0, u)
            return 1.0 + 0.45 * u * u, 0.30 * u * u
    d = shot.get("zin")
    if d:
        u = 1.0 - (tc - shot["t0"]) / d
        if u > 0:
            u = min(1.0, u)
            return 1.0 + 0.35 * u * u, 0.25 * u * u
    return None


def zoom_blur(x, s, k, n=8):
    """x scaled by s about the centre, smeared outward over s .. s(1+k) (a zoom blur)"""
    acc = np.zeros_like(x)
    for j in range(n):
        z = s * (1.0 + k * j / (n - 1))
        m = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
        acc += cv2.warpAffine(x, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return acc / n


def bloom_w(shot, tc, nxt=None):
    """r1 / r2's white flash at a section change: the outgoing shot blooms to white into the cut (bloom_out seconds) and
    the incoming one clears out of it (bloom_in seconds); 0..1 at film time tc. flash=peak: version 3's soft flash
    (the user's note 13), a shot in on a softer white; the shot before it lifts over its last two frames"""
    w = 0.0
    f = shot.get("flash")
    if f:
        u = (tc - shot["t0"]) / FLASH_D
        if u < 1:
            w = max(w, f * (1.0 - max(0.0, u)) ** 1.5)
    if nxt is not None and nxt.get("flash"):
        fr = (shot["t1"] - tc) * FPS                    # frames to the cut: 0.5, 1.5, ...
        if fr < 2:
            w = max(w, nxt["flash"] * (0.72 if fr < 1 else 0.36))
    d = shot.get("bloom_out")
    if d:
        u = (tc - (shot["t1"] - d)) / d
        if u > 0:
            w = max(w, min(1.0, u) ** 2)
    d = shot.get("bloom_in")
    if d:
        u = (tc - shot["t0"]) / d
        if u < 1:
            w = max(w, (1.0 - max(0.0, u)) ** 1.5)
    return w


def bloomed(x, w):
    """x (0..1) blown out toward white by w: softened first, then screened up, so the highlights go before the shadows"""
    if w <= 0.0:
        return x
    soft = cv2.GaussianBlur(x, (0, 0), 1.0 + 24.0 * w)
    x = x + (soft - x) * min(1.0, 1.6 * w)
    return 1.0 - (1.0 - x) * (1.0 - 0.94 * w)


def scene_shots():
    """every shot in film order, with its scene"""
    out = []
    for name, t0, t1, shots in SCENES:
        if isinstance(shots, str):
            out.append(dict(t0=t0, t1=t1, src=None, at=0, scene=name, special=shots))
            continue
        for s in shots:
            out.append(dict(s, scene=name))
    return out


def neighbour(shot, d):
    """the shot before (d=-1) or after (d=+1) this one in the film"""
    allx = scene_shots()
    i = next((k for k, s in enumerate(allx) if abs(s["t0"] - shot["t0"]) < 1e-6 and s["src"] == shot["src"]), None)
    if i is None:                                   # A r8: a shot made up for a device (the strips' way out)
        return None
    j = i + d
    return allx[j] if 0 <= j < len(allx) else None


def still_of(shot, last=False):
    """a shot's first (or last) film frame, framed and levelled (0..1): the other side of a whip or the squares"""
    sw, sh, r = probe(src_path(shot["src"]))
    speed = shot.get("speed", 1.0)
    t = shot["at"] + ((shot["t1"] - shot["t0"]) * speed - 1.0 / r if last else 0.0)
    fr = grab_one(shot["src"], max(0.0, t), CLEAN.get(shot.get("clean"))).astype(np.float32)
    rect = frame_geometry(shot, sw, sh, 1.0 if last else 0.0)
    return levelled(framed(fr, rect), shot, shot_levels(shot))


# ------------------------------------------------------------------------------------------------------ scenes
def encoder(name):
    out = f"{ROOT}/assets/{BG}/{name}.mp4"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    return subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(CRF),
                             "-pix_fmt", "yuv420p", "-g", "60", "-threads", "2", "-movflags", "+faststart", out],
                            stdin=subprocess.PIPE)


def shot_frames(shot):
    """the shot's film frames, framed and levelled (0..1), with its devices that act before the look"""
    a, b = f_of(shot["t0"]), f_of(shot["t1"])
    n = b - a
    speed = shot.get("speed", 1.0)
    rd = Reader(shot["src"], shot["at"], (n / FPS) * speed, CLEAN.get(shot.get("clean")))
    sw, sh, r = rd.sw, rd.sh, rd.r
    lv = shot_levels(shot)
    after = neighbour(shot, +1)
    nxt = after if shot.get("squares") else None
    nxt_still = still_of(nxt) if nxt is not None else None
    for i in range(n):
        tc = (a + i + 0.5) / FPS                                   # the frame's centre on the film clock
        src = rd.frame((tc - shot["t0"]) * speed * r - 0.5)
        u = (i + 0.5) / n
        x = levelled(framed(src, frame_geometry(shot, sw, sh, u)), shot, lv)
        zt = zoom_through(shot, tc)
        if zt:
            x = zoom_blur(x, *zt)
        if shot.get("sharp"):                                      # an SD source blown up (A r7's mic check)
            x = np.clip(x + shot["sharp"] * (x - cv2.GaussianBlur(x, (0, 0), 2.6)), 0, 1)
        x = bloomed(x, bloom_w(shot, tc, after))
        if shot.get("squares"):
            k0 = n - 3 * len(TILE_SEQ)
            if i >= k0:
                x = tiles2(x, nxt_still, TILE_SEQ[min(len(TILE_SEQ) - 1, (i - k0) // 3)])
        if is_neg(shot, i, tc):
            x = 1.0 - x
        yield i, a + i, x
    rd.close()


ORACLE_ERASE = (9.05, 9.82, (655, 722, 1265, 808))   # A r7: film window and box of the clip's line under "greatest"


def bake_clip(scene):
    """version A's c_oracle: the user's own clip (edl3.ORACLE_SRC) as it is, its picture re-encoded like the baked
    scenes but YUV to YUV with its BT.709 tags (no colour conversion, no look, no grain); its sound goes in the mix as
    our voiceover cut the same way (edl3.ORACLE_VO). A r4 (note 2): its frames ORACLE_DROP left out (the grey dip
    after "Omaha"), so the warp-out cuts straight to "A man"; the frames after them close up"""
    name, t0, t1, _ = scene
    n = f_of(t1) - f_of(t0)
    src = f"{SCR}/{E.ORACLE_SRC}"
    assert probe(src)[:2] == (W, H), probe(src)
    out = f"{ROOT}/assets/{BG}/{name}.mp4"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    d0, d1 = getattr(E, "ORACLE_DROP", (-2, -1))
    vf = ["-vf", f"select='not(between(n\\,{d0}\\,{d1}))',setpts=N/FRAME_RATE/TB"] if d0 >= 0 else []
    enc = ["-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", "-g", "60",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-threads",
           "2", "-movflags", "+faststart", out]
    if name != "c_oracle" or not ORACLE_ERASE:
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-an"] + vf + enc, check=True)
    else:
        # A r7 (the user on r6: "'Investor of All Time' is written below 'Greatest' ... just remove this"): the clip's
        # small line under "greatest" is painted out frame by frame (the words come typed a moment later). YUV in, YUV
        # out, as above: only the line's own pixels (lighter than the blurred picture under them) are touched
        e0, e1, (x0, y0, x1, y1) = ORACLE_ERASE
        f0, f1 = round((e0 - t0) * FPS), round((e1 - t0) * FPS)
        dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-an"] + vf +
                               ["-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], stdout=subprocess.PIPE)
        wr = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s",
                               f"{W}x{H}", "-r", str(FPS), "-i", "-"] + enc, stdin=subprocess.PIPE)
        size, k, erased = W * H * 3 // 2, 0, 0
        while True:
            buf = dec.stdout.read(size)
            if len(buf) < size:
                break
            if f0 <= k <= f1:
                fr = np.frombuffer(buf, np.uint8).copy()
                y = fr[: W * H].reshape(H, W)
                u = fr[W * H: W * H * 5 // 4].reshape(H // 2, W // 2)
                v = fr[W * H * 5 // 4:].reshape(H // 2, W // 2)
                roi = y[y0:y1, x0:x1]
                bg = cv2.medianBlur(roi, 31)
                mask = ((roi.astype(np.int16) - bg.astype(np.int16) > 16) & (roi > 110)).astype(np.uint8) * 255
                if mask.sum() > 255 * 40:                    # the line is there (not under the white flash)
                    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8), iterations=2)
                    y[y0:y1, x0:x1] = cv2.inpaint(roi, mask, 6, cv2.INPAINT_TELEA)
                    m2 = (cv2.resize(mask, ((x1 - x0) // 2, (y1 - y0) // 2), interpolation=cv2.INTER_AREA) > 0)
                    m2 = m2.astype(np.uint8) * 255              # the mask at the chroma planes' half size, kept whole
                    for p in (u, v):
                        r2 = p[y0 // 2:y1 // 2, x0 // 2:x1 // 2]
                        p[y0 // 2:y1 // 2, x0 // 2:x1 // 2] = cv2.inpaint(r2, m2, 4, cv2.INPAINT_TELEA)
                    erased += 1
                buf = fr.tobytes()
            wr.stdin.write(buf)
            k += 1
        wr.stdin.close()
        assert wr.wait() == 0 and dec.wait() == 0
        print(f"  {name}: the line under \"greatest\" painted out on {erased} frames", flush=True)
    got = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                              "stream=nb_read_frames", "-of", "csv=p=0", out], capture_output=True, text=True,
                             check=True).stdout.strip())
    assert got == n, (name, got, n)
    print(f"  {name}: the user's clip, {n} frames", flush=True)
    return name, n


def bake_scene(scene):
    name, t0, t1, shots = scene
    if shots == "mosaic":
        return bake_mosaic(scene)
    if shots == "clip":
        return bake_clip(scene)
    enc = encoder(name)
    written = 0
    counters = {}
    for shot in shots:
        counter = None
        if shot.get("counter"):
            if shot["counter"] not in counters:
                counters[shot["counter"]] = Counter(shot["counter"], shot["t0"], shot["t1"])
            counter = counters[shot["counter"]]
        n = 0
        year = YearRoll(shot["year"]) if shot.get("year") else None
        wall = E.WALLS[shot["wall"]] if shot.get("wall") else None
        frames_of = (wall_rise_frames if "cutout" in wall else wall_frames) if wall else shot_frames
        if shot.get("strips"):
            frames_of = strips_frames
        for i, k, x in frames_of(shot):
            img = look(x, k, shot.get("bw", False), side=0.45 if wall else 1.0, tex=shot.get("tex", TEX_V),
                       full=shot.get("full", False))
            if counter:
                img = counter.apply(img, k - f_of(counter.t0))
            if year:
                img = year.apply(img, k)
            if shot.get("fade_in"):
                u = min(1.0, (k / FPS - shot["t0"]) / shot["fade_in"])
                img = img * (u * u * (3 - 2 * u))
            if shot.get("dots"):                         # A r4: the mill graphic's white dots, in from the top right
                d0, d1 = shot["dots"]
                u = ((k + 0.5) / FPS - d0) / (d1 - d0)
                if 0.0 <= u < 1.0:
                    a = dots_alpha(k - f_of(d0), 0.15 + 0.70 * u)[..., None]
                    img = img * (1 - a) + 0.88 * a
            enc.stdin.write((img * 255.0 + 0.5).astype(np.uint8).tobytes())
            written += 1
            n += 1
        print(f"  {name}: {shot['src']} {shot['at']:.2f} -> film {shot['t0']:.2f}-{shot['t1']:.2f} ({n} frames)", flush=True)
    enc.stdin.close()
    enc.wait()
    assert written == f_of(t1) - f_of(t0), (name, written, f_of(t1) - f_of(t0))
    return name, written


# ------------------------------------------------------------------------------------------------------ the wall
class TileStream:
    """a tile's clip read frame by frame (60 fps, blended), cut to the tile and graded as the mosaic's tiles are"""

    def __init__(self, key, sec, crop, tw, th, dur):
        cx, cy, span = crop
        self.rd = Reader(key, sec, dur + 0.2)
        sw, sh, self.r = self.rd.sw, self.rd.sh, self.rd.r
        ch = span * th / tw
        self.x0 = int(round(min(max(cx - span / 2, 0), max(0, sw - span))))
        self.y0 = int(round(min(max(cy - ch / 2, 0), max(0, sh - ch))))
        self.x1, self.y1 = min(sw, self.x0 + int(round(span))), min(sh, self.y0 + int(round(ch)))
        self.tw, self.th = tw, th
        self.interp = cv2.INTER_AREA if (self.x1 - self.x0) > tw else cv2.INTER_LANCZOS4

    def frame(self, i):
        fr = self.rd.frame((i + 0.5) / FPS * self.r - 0.5)
        im = cv2.resize(np.ascontiguousarray(fr[self.y0:self.y1, self.x0:self.x1]), (self.tw, self.th),
                        interpolation=self.interp)
        g = im.mean(axis=2, keepdims=True)
        im = (g + (im - g) * 0.92 - 128) * 1.08 + 128
        return np.clip(im / 255.0, 0, 1).astype(np.float32)

    def close(self):
        self.rd.close()


def wall_frames(shot):
    """the Rick Rubin reel's built picture ("and countless others"), for "a trillion-dollar empire": out of a white
    flash, Buffett in the centre cell of a 3x3 wall on near-black, then the eight cells round him arrive one every
    WALL_EVERY frames in reading order (each white for its first frame), and the finished wall holds"""
    wall = E.WALLS[shot["wall"]]
    a, b = f_of(shot["t0"]), f_of(shot["t1"])
    n = b - a
    tw, th = W // 3 - MG, H // 3 - MG
    key, sec, crop = wall["center"]
    centre = TileStream(key, sec, crop, tw, th, n / FPS)
    cells = [(q, r) for r in range(3) for q in range(3) if (q, r) != (1, 1)]
    streams = []
    for j, ((q, r), (key, sec, crop)) in enumerate(zip(cells, wall["tiles"])):
        f0 = 3 + j * E.WALL_EVERY
        streams.append((q, r, f0, TileStream(key, sec, crop, tw, th, max(0.1, (n - f0) / FPS))))
    for i in range(n):
        tc = (a + i + 0.5) / FPS
        x = np.full((H, W, 3), 10 / 255.0, np.float32)
        for q, r, f0, st in [(1, 1, 0, centre)] + streams:
            if i < f0:
                continue
            img = np.full((th, tw, 3), 246 / 255.0, np.float32) if (i == f0 and f0 > 0) else st.frame(i - f0)
            x[r * (H // 3) + MG // 2:r * (H // 3) + MG // 2 + th, q * (W // 3) + MG // 2:q * (W // 3) + MG // 2 + tw] = img
        x = bloomed(x, bloom_w(dict(shot, bloom_in=shot.get("bloom_in", 0.15)), tc))
        yield i, a + i, x
    centre.close()
    for *_, st in streams:
        st.close()


STRIP_IN = [1.0, 0.62, 0.34, 0.16, 0.06]      # a strip's white as it lands, frame by frame
STRIP_OUT = [0.85, 0.55, 0.25]                 # a strip's white as it goes (its last frame, then the next shot's)


def strips_frames(shot):
    """A r8 (note 1 on A r6, "can increase by making visuals faster"): the Hemant Taneja reel's "He finds a founder
    building AI" (reel 25.08-26.67 s, measured frame by frame): on black, seven upright strips of video (his youth to
    the meetings: edl3.STRIPS), each the full height of its clip, land from the left one every STRIP_EVERY frames,
    each white as it lands; from out_from they go from the left one every STRIP_OUT_EVERY frames, each white as the
    next shot (exit_to, from its own framing and grade) takes its place"""
    a, b = f_of(shot["t0"]), f_of(shot["t1"])
    n = b - a
    o = f_of(shot["out_from"]) - a
    sel = shot["strips"]                     # A r9: True (the cold open's) or a set's name (edl3.STRIP_SETS)
    strips = E.STRIPS if sel is True or not E.STRIP_SETS.get(sel) else E.STRIP_SETS[sel]
    k = len(strips)
    edges = [int(round(j * W / k)) for j in range(k + 1)]
    streams = []
    for j, (key, sec, cx) in enumerate(strips):
        f0 = j * E.STRIP_EVERY
        tw = edges[j + 1] - edges[j]
        sw, sh, _ = probe(src_path(key))
        streams.append((j, f0, TileStream(key, sec, (cx, sh / 2, sh * tw / H), tw, H, (n - f0) / FPS + 0.1)))
    nx = shot["exit_to"]
    virt = dict(nx, t0=shot["out_from"], t1=shot["t1"],
                at=nx["at"] - (shot["t1"] - shot["out_from"]) * nx.get("speed", 1.0))
    for key_ in ("flash", "bloom_in", "bloom_out"):
        virt.pop(key_, None)
    nxt = {i: x for i, _, x in shot_frames(virt)}
    for i in range(n):
        x = np.full((H, W, 3), 8 / 255.0, np.float32)
        for j, f0, st in streams:
            if i < f0:
                continue
            img = st.frame(i - f0)
            if i - f0 < len(STRIP_IN):
                img = bloomed(img, STRIP_IN[i - f0])
            x[:, edges[j]:edges[j + 1]] = img
        if i >= o:
            e = nxt[i - o]
            for j in range(k):
                f = i - o - j * E.STRIP_OUT_EVERY
                if f < 0:
                    continue
                col = slice(edges[j], edges[j + 1])
                if f == 0:
                    x[:, col] = bloomed(x[:, col], STRIP_OUT[0])
                elif f < len(STRIP_OUT):
                    x[:, col] = bloomed(e[:, col], STRIP_OUT[f])
                else:
                    x[:, col] = e[:, col]
        yield i, a + i, x
    for *_, st in streams:
        st.close()


# the Rick Rubin reel's "countless others", measured frame by frame (REFERENCES_v3.md; the reel runs at 29.97 fps, its
# frame W is the white one). RISE: the cut-out's height below its rest place (px at 1080) n reel frames after W;
# DECAY: the white flash over the picture after W; tiles from W + 10 reel frames, one every 3, in reading order
RISE = [(0, 825), (2, 541), (5, 247), (8, 140), (11, 75), (14, 40), (20, 21), (24, 9), (28, 3), (32, 1.5), (36, 0)]
DECAY = [1.0, 0.877, 0.48, 0.313, 0.218, 0.171, 0.119, 0.091, 0.063, 0.048, 0.036, 0.032, 0.024, 0.0]
PRE = [(1, 0.92, 1.6), (2, 0.80, 1.25), (3, 0.62, 0.95), (4, 0.45, 0.70), (5, 0.28, 0.50), (6, 0.14, 0.35)]  # frames
# before W (60 fps): the bloom's strength and reach (half-diagonals), the centre first
TILE_FIRST, TILE_EVERY = 20, 6          # 60 fps frames: W + 10 reel frames, then one every 3
TILE_SPLIT = 2.25                       # the tiles' red / blue split, px either way (the reel's 4.5 px at 1080)


def rise_off(n):
    """the cut-out's height below rest, n reel frames after W (log-linear between the measured points)"""
    if n <= 0:
        return float(RISE[0][1])
    for (n0, o0), (n1, o1) in zip(RISE[:-1], RISE[1:]):
        if n <= n1:
            u = (n - n0) / (n1 - n0)
            return float(np.exp(np.log(o0 + 1) * (1 - u) + np.log(o1 + 1) * u) - 1)
    return 0.0


R_C = (np.sqrt(((np.mgrid[0:H, 0:W][1] + 0.5) / W - 0.5) ** 2 * (W / H) ** 2 + ((np.mgrid[0:H, 0:W][0] + 0.5) / H - 0.5) ** 2)
       / np.sqrt(0.25 * (W / H) ** 2 + 0.25)).astype(np.float32)          # distance from the centre, 1 at a corner


def bloomed_map(x, wm):
    """bloomed() with a strength per pixel (the bloom that opens from the centre)"""
    soft = cv2.GaussianBlur(x, (0, 0), 1.0 + 24.0 * float(wm.max()))
    x = x + (soft - x) * np.minimum(1.0, 1.6 * wm)[..., None]
    return 1.0 - (1.0 - x) * (1.0 - 0.94 * wm[..., None])


def split_rgb(img, d):
    """red d px left, blue d px right (sub-pixel)"""
    out = img.copy()
    for ch, s in ((0, -d), (2, d)):
        m = np.float32([[1, 0, s], [0, 1, 0]])
        out[..., ch] = cv2.warpAffine(img[..., ch], m, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR,
                                      borderMode=cv2.BORDER_REPLICATE)
    return out


def wall_rise_frames(shot):
    """version A's "a trillion-dollar empire" (the user's request on A r2): the Rick Rubin reel's "countless others"
    over the shot that runs on (no black ground). The bloom opens from the centre 6 frames before W, W is white for two
    frames and fades on the reel's curve; behind it the shot darkens and Buffett's black-and-white cut-out rises into
    the centre cell on the reel's measured curve (motion-blurred, no scale, no sideways move); from W + 20 frames the
    eight clips land round him one every 6 frames in reading order, each pale for its first two frames, flush, with a
    red / blue split, drawn over him; the centre cell stays open"""
    wall = E.WALLS[shot["wall"]]
    co = wall["cutout"]
    a, b = f_of(shot["t0"]), f_of(shot["t1"])
    n = b - a
    iw = f_of(shot["wall_at"]) - a                          # W's frame in the shot
    im = cv2.imread(f"{SCR}/{co['path']}", cv2.IMREAD_UNCHANGED)
    im = cv2.resize(im, None, fx=co["scale"], fy=co["scale"], interpolation=cv2.INTER_AREA)
    al = im[..., 3:4].astype(np.float32) / 255.0
    rgb = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    layer = np.dstack([rgb * al, al])                       # premultiplied
    x0 = W / 2 - co["face_x"] * co["scale"]
    y_rest = co["rest_top"] - co["hair_y"] * co["scale"]
    tw, th = W // 3, H // 3
    cells = [(q, r) for r in range(3) for q in range(3) if (q, r) != (1, 1)]
    streams = []
    for j, ((q, r), (key, sec, crop)) in enumerate(zip(cells, wall["tiles"])):
        f0 = iw + TILE_FIRST + j * TILE_EVERY
        if f0 < n:
            streams.append((q, r, f0, TileStream(key, sec, crop, tw, th, max(0.1, (n - f0) / FPS))))
    for i, k, x in shot_frames(dict(shot, wall=None)):
        if i >= iw:
            y = x @ LUMA
            x = (y[..., None] + (x - y[..., None]) * 0.75) * co["dim"]          # the shot darker behind him
            nr = (i - iw + 0.5) / 2.0                                           # reel frames after W
            off = rise_off(nr)
            if off < H:
                m = np.float32([[1, 0, x0], [0, 1, y_rest + off]])
                lay = cv2.warpAffine(layer, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                                     borderValue=(0, 0, 0, 0))
                blur = abs(rise_off(nr - 0.125) - rise_off(nr + 0.125))         # a 180-degree shutter at 60 fps
                if blur > 1.5:
                    L = int(round(blur)) | 1
                    lay = cv2.filter2D(lay, -1, np.full((L, 1), 1.0 / L, np.float32))
                x = x * (1 - lay[..., 3:4]) + lay[..., :3]
            for q, r, f0, st in streams:
                if i < f0:
                    continue
                tile = st.frame(i - f0)
                if i - f0 < 2:                                                  # pale for its first reel frame
                    tile = 0.28 * tile + 185 / 255.0
                x[r * th:(r + 1) * th, q * tw:(q + 1) * tw] = split_rgb(tile, TILE_SPLIT)
            w = float(np.interp((i - iw) / 2.0, np.arange(len(DECAY)), DECAY))
            x = bloomed(x, w)
        elif iw - i <= len(PRE):
            _, amt, reach = PRE[iw - i - 1]
            x = bloomed_map(x, (amt * np.exp(-(R_C / reach) ** 2)).astype(np.float32))
        yield i, k, x
    for *_, st in streams:
        st.close()


# ------------------------------------------------------------------------------------------------------ the mosaic
MG = 6


def word_at(text, after=0.0):
    return next(a for t, a, b, p in film_words() if t.strip(".,?!\"").lower() == text.lower() and a >= after)


def tile_clip(key, sec, crop, k_from, k_to, tw, th):
    """a tile's clip: source frames at 60 fps (blended), cut to the tile (crop centre x, y and width in source px),
    graded as the preset does (saturation 0.92, contrast 1.08)"""
    cx, cy, span = crop
    rd = Reader(key, sec, (k_to - k_from) / FPS + 0.2)
    sw, sh, r = rd.sw, rd.sh, rd.r
    ch = span * th / tw
    x0 = int(round(min(max(cx - span / 2, 0), max(0, sw - span))))
    y0 = int(round(min(max(cy - ch / 2, 0), max(0, sh - ch))))
    x1, y1 = min(sw, x0 + int(round(span))), min(sh, y0 + int(round(ch)))
    interp = cv2.INTER_AREA if (x1 - x0) > tw else cv2.INTER_LANCZOS4
    out = []
    for i in range(k_to - k_from):
        fr = rd.frame((i + 0.5) / FPS * r - 0.5)
        im = cv2.resize(np.ascontiguousarray(fr[y0:y1, x0:x1]), (tw, th), interpolation=interp)
        g = im.mean(axis=2, keepdims=True)
        im = (g + (im - g) * 0.92 - 128) * 1.08 + 128
        out.append(np.clip(im / 255.0, 0, 1).astype(np.float32))
    rd.close()
    return out


def bake_mosaic(scene):
    """preset name-mosaic: a big tile in the middle and three small ones down each side arrive one every 4 frames,
    each a white card for 3 frames then a different Buffett clip; the frame washes white as "Warren" lands (the name
    itself is type in the composition); on "all time" every tile flips to another clip, one after another"""
    name, t0, t1, _ = scene
    k0 = f_of(t0)
    n = f_of(t1) - k0
    k_name = f_of(word_at("Warren") - 0.03) - k0
    k_flip = f_of(word_at("all", after=t0) - 0.03) - k0
    segs = {}
    for tile, lst in MOSAIC_TILES.items():
        x, y, w, h = MOSAIC_RECTS[tile]
        tw, th = w - MG, h - MG
        out = []
        for j, (f0, key, sec, crop) in enumerate(lst):
            f1 = lst[j + 1][0] if j + 1 < len(lst) else k_flip + MOSAIC_FLIP[tile][0]
            out.append((f0, f1, tile_clip(key, sec, crop, f0 + 3, f1, tw, th)))
        d, key, sec, crop = MOSAIC_FLIP[tile]
        out.append((k_flip + d, n, tile_clip(key, sec, crop, k_flip + d + 3, n, tw, th)))
        segs[tile] = out
    wash = {k_name - 2: 0.55, k_name - 1: 0.85, k_name: 0.35}
    enc = encoder(name)
    for i in range(n):
        fr = np.full((H, W, 3), 10 / 255.0, np.float32)
        for tile, (x, y, w, h) in MOSAIC_RECTS.items():
            tw, th = w - MG, h - MG
            cur = [sg for sg in segs[tile] if sg[0] <= i < sg[1]]
            if not cur:
                continue
            f0, _, clip = cur[-1]
            img = np.full((th, tw, 3), 246 / 255.0, np.float32) if i - f0 < 3 else clip[min(i - f0 - 3, len(clip) - 1)]
            fr[y + MG // 2:y + MG // 2 + th, x + MG // 2:x + MG // 2 + tw] = img
        img = look(fr, k0 + i, side=0.45, tex=TEX_V)
        k = wash.get(i, 0.0)
        if k:
            img = img * (1 - k) + k
        enc.stdin.write((img * 255.0 + 0.5).astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    print(f"  {name}: mosaic, {n} frames; the name at frame {k_name}, the flip at {k_flip}", flush=True)
    return name, n


# ------------------------------------------------------------------------------------------------------ the sheet
def sheet():
    """one frame from the middle of every shot and every mosaic tile, framed and levelled, no look: to check content
    and burned-in marks before baking"""
    tiles = []

    def label(im, text):
        im = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
        cv2.putText(im, text, (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
        return im

    for shot in scene_shots():
        if shot.get("special") == "clip":                # the user's clip: used as it is
            continue
        if shot["src"] is None:
            for tile, lst in MOSAIC_TILES.items():
                for spec in lst + [MOSAIC_FLIP[tile]]:
                    _, key, sec, crop = spec
                    _, _, w, h = MOSAIC_RECTS[tile]
                    clip = tile_clip(key, sec + 0.5, crop, 0, 1, w - MG, h - MG)[0] * 255
                    im = np.zeros((270, 480, 3), np.float32)
                    sc = min(470 / clip.shape[1], 240 / clip.shape[0])
                    c = cv2.resize(clip, (int(clip.shape[1] * sc), int(clip.shape[0] * sc)), interpolation=cv2.INTER_AREA)
                    im[28:28 + c.shape[0], (480 - c.shape[1]) // 2:(480 - c.shape[1]) // 2 + c.shape[1]] = c
                    tiles.append(label(im, f"mosaic {tile} {key} {sec:.1f}"))
            continue
        if shot.get("wall"):
            wall = E.WALLS[shot["wall"]]
            for key, sec, crop in ([wall["center"]] if "center" in wall else []) + wall["tiles"]:
                clip = tile_clip(key, sec + 0.4, crop, 0, 1, W // 3 - MG, H // 3 - MG)[0] * 255
                tiles.append(label(cv2.resize(clip, (480, 270), interpolation=cv2.INTER_AREA), f"wall {key} {sec:.1f}"))
            continue
        sw, sh, _ = probe(src_path(shot["src"]))
        mid = shot["at"] + 0.5 * (shot["t1"] - shot["t0"]) * shot.get("speed", 1.0)
        fr = grab_one(shot["src"], mid, CLEAN.get(shot.get("clean"))).astype(np.float32)
        im = levelled(framed(fr, frame_geometry(shot, sw, sh, 0.5)), shot, shot_levels(shot)) * 255
        im = cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA)
        tiles.append(label(im, f"{shot['t0']:.2f} {shot['src']} {shot['at']:.1f}"))
    cols = 6
    while len(tiles) % cols:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
    os.makedirs(f"{SCR}/meas", exist_ok=True)
    for part in range(0, len(rows), 8):
        path = f"{SCR}/meas/shots_sheet_{part // 8}.jpg"
        cv2.imwrite(path, np.vstack(rows[part:part + 8]), [cv2.IMWRITE_JPEG_QUALITY, 85])
        print("wrote", path)


# ------------------------------------------------------------------------------------------------------ the mill graphic
# version A r4 (the user's request with reel DgiKYN7IpUS): "The same man took Berkshire Hathaway, a failing textile
# mill" as the reel's motion graphic, laid out over c_mill 0-3.60 by tools/build_v3.millmg. Its moving pictures are baked
# here into assets/mg/ (their times: edl3.MG_T):
#   paper.mp4    the user's paper, a little dust and grain on it, the reel's dots on it in black, fading off
#   frame.mp4    the stepped frame's pictures (1000 x 1000): his close-up for its first shape, then the BERKSHIRE HATHAWAY
#                sign on the mill under the flash cards (one every 4 frames, the last held)
#   cutout.mp4   the roll of cloth for the vertical cut-out (720 x 1280), in time with the full-frame shot after it
# The white dots over the first shot are baked into c_mill itself (its shot's dots=, bake_scene)
DOTS = "dots/dots.mp4"                  # the user's dot-matrix overlay (720 x 1280, 60 fps), turned to 16:9
PAPER = "user/paper_ref4.webp"          # the user's paper background (1672 x 941)
MG_DIR = f"{ROOT}/assets/mg"
MG_SIDE = 1000                          # the stepped frame's canvas; build_v3.millmg cuts it to the reel's shapes
MG_BOX0, MG_BOXW = 75, 850              # the reel's octagon's box in the canvas: (u, v) fractions of it -> px


def mg_px(u):
    return MG_BOX0 + MG_BOXW * u


# The stepped frame, as reel DgiKYN7IpUS's MATHEMATICS (its frames 40-63, measured; ours are 60 fps, two per reel
# frame): 0-3 the tall panel, his glitched head; 4-7 the cross, the side pictures as dash lines; 8 on the octagon:
# the two side pictures (the reel's two hands) with a line of text under each (its two equations); 12-15 a line-art
# card in the middle; from 16 a photo card every 4 frames, each laid over the last at the reel's sizes; 63-70 its red
# flashes. Everything inside the shape is baked here, on black.
MG_HEAD = "cut/buffett12_cut_bw.png"
MG_SIDES = [  # (photo under wb, crop centre x, y, crop height (fractions of the photo), box u0 v0 u1 v1)
    ("photos1/03_berkshire_hathaway_mills_new_bedford_side.jpg", 0.40, 0.68, 0.35, (0.063, 0.354, 0.474, 0.539)),
    ("photos1/03_berkshire_hathaway_mills_new_bedford_clock_tower.jpg", 0.45, 0.68, 0.30,
     (0.579, 0.433, 0.961, 0.591)),
]
MG_LABELS = [  # (text, box u0 v0 u1 v1, on a dark box as the reel's left equation): the 1955 merger
    ("Berkshire Fine Spinning", (0.063, 0.556, 0.486, 0.660), True),
    ("+ Hathaway Mfg. Co.", (0.606, 0.640, 0.908, 0.730), False),
]
MG_CARD = (0.40, 0.508, 0.508)          # the reel's photo card: width (of the box), centre u, v; full height = w / 0.667
MG_CARDS = [  # (photo under wb, crop centre x, y, crop height, black-and-white, size (of the full card's width),
              # aspect, drop (of the box)); the user's photo packs; none of them is in the film anywhere else.
              # Sizes, aspects and drops follow the reel's six (1, 1, .5, .75, .94, .81). The last is held.
    ("photos4/01_annual_report_bh1955-01.jpg", 0.52, 0.50, 1.00, False, 1.00, 0.667, 0.000),
    ("photos1/03_berkshire_hathaway_mill_sign_historic_photo.jpg", 0.50, 0.40, 0.80, True, 1.00, 0.667, 0.000),
    ("photos4/01_annual_report_bh1962-01.jpg", 0.50, 0.50, 0.95, False, 0.50, 0.800, 0.010),
    ("photos4/01_annual_report_bh1965-01.jpg", 0.50, 0.50, 1.00, False, 0.75, 0.680, 0.025),
    ("photos3/01_buffett_portrait_1970s_office_phone_feet_on_desk.jpg", 0.55, 0.42, 0.85, True, 0.94, 0.667, 0.000),
    ("photos3/01_buffett_portrait_holding_dollar_safe_deposit_boxes.jpg", 0.50, 0.50, 1.00, True, 0.81, 0.640, 0.025),
    ("photos3/01_buffett_portrait_1980s_90s_formal_looking_at_camera.jpg", 0.50, 0.45, 0.90, False, 1.00, 0.667, 0.0),
    ("photos1/03_berkshire_kiewit_plaza_omaha_headquarters.jpg", 0.50, 0.45, 0.80, False, 0.55, 0.750, 0.010),
    ("photos3/01_buffett_portrait_office_suspenders_at_desk.jpg", 0.45, 0.72, 0.62, False, 0.80, 0.660, 0.020),
    ("photos1/03_berkshire_annual_meeting_2025_crowd.jpg", 0.74, 0.50, 1.00, True, 0.94, 0.667, 0.000),
    # held through the red flashes (the user's note on the r4 draft: not the logos): Buffett with a Berkshire
    # Hathaway share certificate
    ("photos1/03_berkshire_stock_certificate_buffett_holding.jpg", 0.50, 0.50, 1.00, False, 0.85, 0.660, 0.020),
]
MG_CARD_AT, MG_CARD_EVERY = 16, 4       # the first card's frame (in the frame's own count) and the step
MG_RED, MG_RED2, MG_RED3 = (0.851, 0.176, 0.294), (0.722, 0.141, 0.235), (0.420, 0.067, 0.129)
_DOTS, _DOT_R = [], []


def dots_frames():
    """the user's dots, turned a quarter (720 x 1280 -> 1920 x 1080), as grey frames from their start"""
    if not _DOTS:
        raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{SCR}/{DOTS}", "-frames:v", "40", "-vf",
                              f"transpose=1,scale={W}:{H}:flags=bicubic,format=gray", "-f", "rawvideo", "-"],
                             capture_output=True, check=True).stdout
        _DOTS[:] = list(np.frombuffer(raw, np.uint8).reshape(-1, H, W))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        _DOT_R.append(np.sqrt((W - xx) ** 2 + yy ** 2) / np.hypot(W, H))     # 0 at the top right, 1 at the bottom left
    return _DOTS


def dots_alpha(j, grow=1.0):
    """the dots' cover (0..1) on dots frame j: the faint ones dropped (levels), under a mask that opens from the top
    right corner as grow goes 0 -> 1 (the reel's dots come in from there)"""
    fr = dots_frames()
    a = np.clip((fr[min(j, len(fr) - 1)].astype(np.float32) / 255.0 - 0.30) / 0.45, 0, 1)
    if grow < 1.0:
        a *= np.clip((0.12 + 1.05 * grow - _DOT_R[0]) / 0.12, 0, 1)
    return a


def mg_encoder(path, w, h, crf=14):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
                             "-pix_fmt", "yuv420p", "-g", "60", "-threads", "2", "-movflags", "+faststart", path],
                            stdin=subprocess.PIPE)


def mg_crop(fr, fx, fy, fh, w, h):
    """the w:h part of a source frame (float32) centred at (fx, fy) of it, fh of its height tall, at w x h"""
    sh, sw = fr.shape[:2]
    ch = min(sh, fh * sh)
    cw = min(sw, ch * w / h)
    x0 = int(round(min(max(fx * sw - cw / 2, 0), sw - cw)))
    y0 = int(round(min(max(fy * sh - ch / 2, 0), sh - ch)))
    crop = fr[y0:y0 + int(round(ch)), x0:x0 + int(round(cw))]
    return cv2.resize(crop, (w, h), interpolation=cv2.INTER_AREA if cw > w else cv2.INTER_CUBIC)


def mg_grade(x, k, bw=True, lv=None, s=0.30, gain=1.0, sat=0.82):
    """the graphic's pictures (x 0..1): black and white points (lv, or their own 1st / 99.3th percentiles), black and
    white or a little less colour, a firm S, the film's fine grain (frame k)"""
    y = x @ LUMA
    lo, hi = lv if lv else np.percentile(y, [1.0, 99.3])
    x = np.clip((x - lo) / max(1e-3, hi - lo), 0, 1)
    y = x @ LUMA
    x = np.repeat(y[..., None], 3, axis=2) if bw else y[..., None] + (x - y[..., None]) * sat
    x = x + s * (x * x * (3 - 2 * x) - x)
    g = grain_at(k)
    if x.shape[0] > g.shape[0]:
        g = g.transpose(1, 0, 2)
    return np.clip(x * gain + g[:x.shape[0], :x.shape[1]] * 0.016, 0, 1)


def mg_levels(key, at, fx, fy, fh, w, h):
    fr = grab_one(key, at).astype(np.float32) / 255.0
    y = mg_crop(fr, fx, fy, fh, w, h) @ LUMA
    return tuple(np.percentile(y, [1.0, 99.3]))


def mg_paper():
    a, b = E.MG_T["paper"]
    n = f_of(b) - f_of(a)
    k0 = f_of(E.START["c_mill"] + a)
    im = Image.open(f"{SCR}/{PAPER}").convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((int(np.ceil(im.width * s)), int(np.ceil(im.height * s))), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    p = np.asarray(im, np.float32)[y0:y0 + H, x0:x0 + W] / 255.0
    dust = textures()["dust"] @ LUMA
    d_from = f_of(a) - f_of(E.MG_T["dots"][0])           # the dots run on from the white ones
    enc = mg_encoder(f"{MG_DIR}/paper.mp4", W, H)
    for i in range(n):
        k = k0 + i
        j = (k // 4) * 7919                                  # dust specks, a new place 15 times a second
        d = np.roll(np.roll(dust, ((j // 997) % 563) - 281, axis=0), (j % 997) - 498, axis=1)
        x = p * (1 - 0.10 * d[..., None]) + grain_at(k) * 0.010
        if i < 15:                                           # the reel's dots, black on the paper, gone by 1.0333
            x = x * (1 - 0.88 * (1 - i / 15) ** 0.8 * dots_alpha(d_from + i)[..., None])
        enc.stdin.write((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    return "paper", n


def mg_photo(path):
    """a photo of the user's packs (under wb) as RGB float 0..1, turned upright"""
    return np.asarray(ImageOps.exif_transpose(Image.open(f"{SCR}/{path}")).convert("RGB"), np.float32) / 255.0


def mg_text(canvas, text, box, size=30, boxed=False):
    """a line of the reel's equation type (Termes italic, white) centred in box (u0 v0 u1 v1), on a dark box if asked"""
    x0, y0, x1, y1 = (int(round(mg_px(t))) for t in box)
    if boxed:
        canvas[y0:y1, x0:x1] = 0.085
    font = ImageFont.truetype(f"{ROOT}/assets/fonts/TeXGyre-termes-italic.woff2", size)
    w, h = x1 - x0, y1 - y0
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    d.text(((w - (r - l)) / 2 - l, (h - (b - t)) / 2 - t), text, font=font, fill=255)
    a = np.asarray(im, np.float32)[..., None] / 255.0
    canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1 - a) + 0.96 * a


def mg_sides():
    """the two side pictures (graded, their edges feathered into the black) as (rgb, alpha, x0, y0)"""
    out = []
    for path, fx, fy, fh, box in MG_SIDES:
        x0, y0, x1, y1 = (int(round(mg_px(t))) for t in box)
        w, h = x1 - x0, y1 - y0
        x = mg_grade(mg_crop(mg_photo(path), fx, fy, fh, w, h), 0, bw=False, s=0.35, gain=0.92)
        f = 22.0
        ax = np.clip(np.minimum(np.arange(w) + 0.5, w - np.arange(w) - 0.5) / f, 0, 1)
        ay = np.clip(np.minimum(np.arange(h) + 0.5, h - np.arange(h) - 0.5) / f, 0, 1)
        al = (ay[:, None] * ax[None, :]) ** 1.3
        out.append((x * al[..., None], al, x0, y0))
    return out


def mg_cards():
    """the photo cards, graded, as (rgb, x0, y0) on the canvas"""
    cw0 = MG_CARD[0] * MG_BOXW
    out = []
    for k, (path, fx, fy, fh, bw, size, aspect, drop) in enumerate(MG_CARDS):
        w = int(round(cw0 * size))
        h = int(round(w / aspect))
        x = mg_crop(mg_photo(path), fx, fy, fh, w, h)
        lv = tuple(np.percentile(x @ LUMA, [1.0, 99.3]))
        x = mg_grade(x, 17 * k, bw=bw, lv=lv, s=0.25)
        cx, cy = mg_px(MG_CARD[1]), mg_px(MG_CARD[2] + drop)
        out.append((x, int(round(cx - w / 2)), int(round(cy - h / 2))))
    return out


def mg_head(variant):
    """the panel's picture (the reel's glitched digital head): his black-and-white cut-out on black, bands slid,
    blocks pixelated on its left, thin white guide lines to small figures at the panel's edges, two blue dots"""
    S = MG_SIDE
    c = np.zeros((S, S, 3), np.float32)
    im = cv2.imread(f"{SCR}/{MG_HEAD}", cv2.IMREAD_UNCHANGED)[60:720, 150:750]   # head (y 91-420) and shoulders
    k = 0.88                                                                   # the face ~290 px, 0.6 of the panel
    im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    al = im[..., 3:4].astype(np.float32) / 255.0
    g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    lo, hi = np.percentile(g[al[..., 0] > 0.5], [2, 98])
    g = np.clip((g - lo) / max(1e-3, hi - lo), 0, 1) ** 1.15
    x0, y0 = int(round(500 - (430 - 150) * k)), 207                         # the face's centre on the canvas's
    h, w = min(im.shape[0], S - y0), im.shape[1]
    c[y0:y0 + h, x0:x0 + w] = (g[:h, :, None] * al[:h])
    rng = np.random.default_rng(1965 + variant)
    for _ in range(5):                                       # bands slid sideways
        yb, hb = int(rng.integers(y0 + 20, y0 + h - 60)), int(rng.integers(8, 40))
        c[yb:yb + hb] = np.roll(c[yb:yb + hb], int(rng.choice([-1, 1]) * rng.integers(12, 55)), axis=1)
    for _ in range(4):                                       # pixel blocks on the left of the head
        bs = int(rng.integers(26, 64))
        bx, by = int(rng.integers(x0 + 10, x0 + w // 2)), int(rng.integers(y0 + 40, y0 + h // 2 + 120))
        blk = c[by:by + bs, bx:bx + bs]
        if blk.size:
            q = 13
            small = cv2.resize(blk, (max(1, bs // q), max(1, bs // q)), interpolation=cv2.INTER_AREA)
            c[by:by + bs, bx:bx + bs] = cv2.resize(small, (blk.shape[1], blk.shape[0]),
                                                   interpolation=cv2.INTER_NEAREST)
    font = ImageFont.truetype(f"{ROOT}/assets/fonts/TeXGyre-heros-regular.woff2", 15)
    hud = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(hud)
    for (px, py), (lx, ly), txt in (((470, 360), (285, 268), "1962"), ((545, 372), (700, 300), "1965"),
                                    ((520, 430), (702, 640), "BRK"), ((470, 470), (285, 735), "1956")):
        d.line([(px, py), (lx, ly)], fill=210, width=1)
        d.text((lx + (4 if lx > 500 else -40), ly - 8), txt, font=font, fill=230)
    for yy in range(150, 210, 9):                            # the reel's tick column at the panel's top
        d.line([(297, yy), (318, yy)], fill=140, width=1)
    a = np.asarray(hud, np.float32)[..., None] / 255.0
    c = c * (1 - a) + a
    for bx, by in ((482 + 6 * variant, 300), (468, 405)):
        cv2.circle(c, (bx, by), 6, (0.22, 0.42, 1.0), -1, cv2.LINE_AA)
    return c


def mg_dashes(base, variant):
    """the cross's picture (the reel's hands as dash lines): the side pictures as short white dashes on black"""
    y = base @ LUMA
    c = np.zeros_like(base)
    for yy in range(2 + variant, base.shape[0] - 1, 5):
        row = y[yy]
        for xx in range(0, base.shape[1], 6):
            v = float(row[xx:xx + 6].mean())
            if v > 0.08:
                ln = int(round(2 + 3 * min(1.0, v * 1.6)))
                c[yy:yy + 2, xx:xx + ln] = min(1.0, 0.72 + 0.6 * v)
    return c


def mg_linecard(c):
    """the reel's line-art card (its orbits) as a compounding curve: a black card, thin white axes, the curve, dots"""
    w = int(round(MG_CARD[0] * MG_BOXW))
    h = int(round(w / 0.667))
    x0, y0 = int(mg_px(MG_CARD[1]) - w / 2), int(mg_px(MG_CARD[2]) - h / 2)
    c[y0:y0 + h, x0:x0 + w] = 0
    ax, ay, bx, by = x0 + 34, y0 + h - 60, x0 + w - 30, y0 + 70
    cv2.line(c, (ax, ay), (bx, ay), (0.55, 0.55, 0.55), 1, cv2.LINE_AA)
    cv2.line(c, (ax, ay), (ax, by), (0.55, 0.55, 0.55), 1, cv2.LINE_AA)
    xs = np.linspace(0, 1, 60)
    pts = np.stack([ax + xs * (bx - ax), ay - (np.expm1(4.2 * xs) / np.expm1(4.2)) * (ay - by)], 1)
    cv2.polylines(c, [np.round(pts).astype(np.int32)], False, (0.95, 0.95, 0.95), 2, cv2.LINE_AA)
    for t in (0.2, 0.45, 0.7, 0.88, 1.0):
        p = pts[int(round(t * 59))]
        cv2.circle(c, (int(p[0]), int(p[1])), 4, (0.95, 0.95, 0.95), -1, cv2.LINE_AA)
    for r in (70, 115):                                       # two faint orbits behind it
        cv2.circle(c, (x0 + w // 2, y0 + h // 2), r, (0.35, 0.35, 0.35), 1, cv2.LINE_AA)


def mg_frame():
    a, b = E.MG_T["frame"]
    n = f_of(b) - f_of(a)
    k0 = f_of(E.START["c_mill"] + a)
    S = MG_SIDE
    enc = mg_encoder(f"{MG_DIR}/frame.mp4", S, S)
    sides, cards = mg_sides(), mg_cards()
    base = np.zeros((S, S, 3), np.float32)                   # the octagon's ground: the side pictures and their text
    for rgb, al, x0, y0 in sides:
        h, w = al.shape
        base[y0:y0 + h, x0:x0 + w] = base[y0:y0 + h, x0:x0 + w] * (1 - al[..., None]) + rgb
    dash_src = base.copy()
    for text, box, boxed in MG_LABELS:
        mg_text(base, text, box, boxed=boxed)
    heads = [mg_head(0), mg_head(1)]
    dashes = [mg_dashes(dash_src, 0), mg_dashes(dash_src, 1)]

    def rect(c, u0, v0, u1, v1, col, alpha=1.0):
        x0, y0, x1, y1 = (int(round(mg_px(t))) for t in (u0, v0, u1, v1))
        c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - alpha) + np.array(col, np.float32) * alpha

    for i in range(n):
        if i < 4:
            c = heads[i // 2].copy()
        elif i < 8:
            c = dashes[(i - 4) // 2].copy()
        else:
            c = base.copy()
            if i < 12:                                       # the reel's little ring between the fingertips
                for j in range(8):
                    t = j / 8 * 2 * np.pi
                    cv2.circle(c, (int(500 + 11 * np.cos(t)), int(462 + 11 * np.sin(t))), 2, (0.8, 0.8, 0.8), -1,
                               cv2.LINE_AA)
            if 12 <= i < MG_CARD_AT:
                mg_linecard(c)
            if 67 <= i < 69:                                 # f62: the upper-left quarter, under the cards
                rect(c, 0.0, 0.113, 0.444, 0.382, MG_RED)
            for k, (rgb, x0, y0) in enumerate(cards):
                if i >= MG_CARD_AT + MG_CARD_EVERY * k:
                    h, w = rgb.shape[:2]
                    c[y0:y0 + h, x0:x0 + w] = rgb
            if 63 <= i < 65:                                 # f60: the top band's left part
                rect(c, 0.05, -0.01, 0.462, 0.093, MG_RED)
            elif 65 <= i < 67:                               # f61: the whole top band, two reds
                rect(c, 0.05, -0.01, 0.484, 0.093, MG_RED2)
                rect(c, 0.488, -0.01, 0.95, 0.093, MG_RED)
            elif 67 <= i < 69:                               # f62: the held card washed, a dark band over the top
                rgb, x0, y0 = cards[-1]
                h, w = rgb.shape[:2]
                c[y0:y0 + h, x0:x0 + w] = c[y0:y0 + h, x0:x0 + w] * 0.75 + 0.25
                rect(c, 0.0, -0.01, 1.0, 0.093, MG_RED3)
            elif i >= 69:                                    # f63: all red, the picture through it, a black cross
                c = c * 0.16 + np.array(MG_RED, np.float32) * 0.84 + c * 0.12
                c[:, 497:503] = 0
                c[497:503, :] = 0
        c = np.clip(c + grain_at(k0 + i)[:S, :S] * 0.012, 0, 1)
        enc.stdin.write((c * 255 + 0.5).astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    return "frame", n


def mg_cutout():
    a, b = E.MG_T["cut"]
    n = f_of(b) - f_of(a)
    k0 = f_of(E.START["c_mill"] + a)
    w, h = 720, 1280
    rd = Reader("e_mill", E.MILL_AT, n / FPS * E.MILL_SPEED + 0.2)
    fx = 631 / rd.sw                                          # the roll of cloth, between the machine's posts
    lv = mg_levels("e_mill", E.MILL_AT, fx, 0.5, 1.0, w, h)
    enc = mg_encoder(f"{MG_DIR}/cutout.mp4", w, h)
    for i in range(n):
        fr = rd.frame((i + 0.5) / FPS * E.MILL_SPEED * rd.r - 0.5) / 255.0
        x = mg_grade(mg_crop(fr, fx, 0.5, 1.0, w, h), k0 + i, lv=lv, s=0.45)
        enc.stdin.write((x * 255 + 0.5).astype(np.uint8).tobytes())
    rd.close()
    enc.stdin.close()
    enc.wait()
    return "cutout", n


def mg_assets():
    with ProcessPoolExecutor(3) as ex:
        for job in [ex.submit(f) for f in (mg_paper, mg_frame, mg_cutout)]:
            name, k = job.result()
            print(f"mg: {name}.mp4, {k} frames", flush=True)


# ------------------------------------------------------------------------------------------------------ sound
SR = 48000


def read_audio(path, t0=None, t1=None, tempo=1.0, stretch="atempo"):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if t0 is not None:
        cmd += ["-ss", f"{max(0.0, t0):.4f}"]
    if t1 is not None:                  # an input option: the source span t0..t1, whatever the tempo makes of it
        cmd += ["-t", f"{t1 - max(0.0, t0 or 0.0):.4f}"]
    cmd += ["-i", path]
    af = [] if abs(tempo - 1.0) < 1e-6 else [f"atempo={tempo:.6f}" if stretch == "atempo" else
                                             f"rubberband=tempo={tempo:.6f}:pitchq=quality:formant=preserved"
                                             ":transients=mixed:window=standard"]
    cmd += (["-af", ",".join(af)] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


AUDIO_SRC = {   # key -> file under the scratch folder, and the source time the file starts at
    "bestthing": ("src/bestthing.mp4", 0.0), "funniest": ("src/funniest.mp4", 0.0), "favs": ("src/favs.mp4", 0.0),
    "vo": ("vo/vo.mp3", 0.0),
    "consider_voc": ("sep/out/htdemucs/consider_mix/vocals.wav", 0.0),     # the consider clip 0-14.2
    "funny_voc": ("sep/out/htdemucs/funny_mix/vocals.wav", 277.50),       # funniest 277.5-292.0 (GCC-PHAT, ratio 97)
    "test_voc": ("sep/out/htdemucs/test_mix/vocals.wav", 254.0),          # testing 254-264
    "q_test": ("sep/out/htdemucs/test_mix/vocals.wav", 254.0),            # M r2: the same mic check as a quote
    "q_wonder": ("sep/out/htdemucs/q_wonder/vocals.wav", 605.5),          # M r2: Lasting Lessons 605.5-612.5
    "job_voc": ("sep/out/htdemucs/job_mix/vocals.wav", 0.0),              # the job clip
    "charlie_voc": ("sep/out/htdemucs/charlie_mix/vocals.wav", 0.0),      # charlie 0-10
    # version M (the montage): Demucs's voice stem of each quote's excerpt (its source time at the file's start), and
    # of the song question (favs 14.75-21.5): the beds under three of the quotes were music and applause
    "q_lucky": ("sep/out/htdemucs/q_lucky/vocals.wav", 0.0), "q_love": ("sep/out/htdemucs/q_love/vocals.wav", 43.2),
    "q_rich": ("sep/out/htdemucs/q_rich/vocals.wav", 542.5), "q_kind": ("sep/out/htdemucs/q_kind/vocals.wav", 146.3),
    "q_vlucky": ("sep/out/htdemucs/q_vlucky/vocals.wav", 252.4),
    "q_uncond": ("sep/out/htdemucs/q_uncond/vocals.wav", 92.8),
    "favs_voc": ("sep/out/htdemucs/favs_mix/vocals.wav", 14.75),
}
MW = "music/myway.mp3"
MW_STEMS = ("sep/out/htdemucs/mw_mix/no_vocals.wav", 88.0)               # My Way 88-148 without its vocal


def rms_db(x):
    v = x[np.abs(x).max(axis=1) > 1e-4]
    return 20 * np.log10(np.sqrt(np.mean(v ** 2)) + 1e-9)


def fade(x, a=0.012, b=0.03):
    n = len(x)
    na, nb = min(n, int(a * SR)), min(n, int(b * SR))
    if na:
        x[:na] *= np.linspace(0, 1, na)[:, None]
    if nb:
        x[n - nb:] *= np.linspace(1, 0, nb)[:, None]
    return x


def speech_level(x):
    """loudness of the voiced part (frames within 20 dB of the loudest), dB"""
    hop = SR // 50
    e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)]) + 1e-9
    d = 20 * np.log10(e)
    return float(np.mean(d[d > d.max() - 20]))


def place(buf, start, x):
    i = int(round(start * SR))
    j = min(len(buf), i + len(x))
    if j > i:
        buf[i:j] += x[:j - i]


def build_audio():
    n = int(TOTAL * SR) + SR
    dia = np.zeros((n, 2), np.float32)
    speech = np.zeros(n, np.float32)                   # where someone speaks (for ducking)
    target = -20.0                                       # voiced level, dB
    for start, key, s0, s1, gain, tempo in DIALOGUE:
        path, off = AUDIO_SRC[key]
        # A r8 (note 1 on A r6): the cold open's 1.2x through rubberband, the pitch and the formants kept
        x = fade(read_audio(f"{SCR}/{path}", s0 - off, s1 - off, tempo,
                            "rubberband" if key == "bestthing" and tempo > 1.1 else "atempo"))
        x *= 10 ** ((target - speech_level(x) + gain) / 20)
        if key == "favs_voc" and getattr(E, "WARREN", None):  # A r8: the interviewer's "Warren?" lifted
            w0, w1, db = E.WARREN
            env = np.ones(len(x), np.float32)
            i0, i1, r = int((w0 - s0) * SR), int((w1 - s0) * SR), int(0.025 * SR)
            g = 10 ** (db / 20)
            env[i0:i1] = g
            env[i0 - r:i0] = np.linspace(1, g, r)
            env[i1:i1 + r] = np.linspace(g, 1, r)
            x = x * env[:, None]
        place(dia, start, x)
        i = int(round(start * SR))
        voiced = (np.abs(x).max(axis=1) > 0.003).astype(np.float32)
        speech[i:i + len(x)] = np.maximum(speech[i:i + len(x)], voiced[:max(0, min(len(x), n - i))])
    mus = np.zeros((n, 2), np.float32)
    # Leanin (Slowed): film 0 = track LEANIN_IN, out under the Yahoo question
    le = read_audio(f"{SCR}/music/leanin.mp3", LEANIN_IN, LEANIN_IN + LEANIN_OUT[1] + 0.5)
    le *= 10 ** ((-21.0 - rms_db(le[int(30 * SR):int(60 * SR)])) / 20)
    env = np.ones(len(le), np.float32)
    a, b = int(LEANIN_OUT[0] * SR), int(LEANIN_OUT[1] * SR)
    env[a:b] = np.linspace(1, 0, b - a) ** 1.5
    env[b:] = 0
    place(mus, 0.0, le * env[:, None])
    # My Way, song time -> film time:
    #   p1  the instrumental (its vocal taken out) under the Yahoo answer, from song 93.4
    #   p2  the song itself for "I did it my way" (song 99.22 = film 84.10), to the end of "way" (104.9)
    #   p3  the instrumental under the voiceover, 104.9 -> 130.5, slowed a little to land "I faced it all" on 118.11
    #   p4  the song: "I faced it all, and I stood tall, and did it my way" (130.5 -> 143.5)
    #   p5  the last chord (266.1 ->) to the end
    stem, s_off = MW_STEMS
    mw_full = f"{SCR}/{MW}"
    lvl = 10 ** ((-19.0 - rms_db(read_audio(mw_full, 98.0, 106.0))) / 20)
    p1_in, p2_in = 93.4, 99.05
    p4_in = MW_FACED - (MW_FACED_FILM - MW_P2_END)                     # 130.50: song time at film MW_P2_END
    tempo3 = (p4_in - MW_WAY_END) / (MW_P2_END - (MW_WAY_END + MW_SHIFT))
    xf = 0.06
    parts = [
        (p1_in + MW_SHIFT, read_audio(f"{SCR}/{stem}", p1_in - s_off, p2_in + xf - s_off), 0.25, xf),
        (p2_in + MW_SHIFT, read_audio(mw_full, p2_in, MW_WAY_END + xf), xf, xf),
        (MW_WAY_END + MW_SHIFT, read_audio(f"{SCR}/{stem}", MW_WAY_END - s_off, p4_in + xf - s_off, tempo3), xf, xf),
        (MW_P2_END, read_audio(mw_full, p4_in, MW_END + 0.35), xf, 0.35),
        (MW_CODA_FILM, read_audio(mw_full, MW_CODA, 274.0), 0.30, 1.2),
    ]
    mw = np.zeros((n, 2), np.float32)
    for st, x, fa, fb in parts:
        place(mw, st, fade(x * lvl, fa, fb))
    # the song comes up under the Yahoo answer: low until Buffett says "My Way", full on "I did it my way"
    a, c = int((p1_in + MW_SHIFT) * SR), int((p2_in + MW_SHIFT) * SR)
    b = min(int(word_at("My", after=78.0) * SR), c - int(0.3 * SR))
    env = np.ones(n, np.float32)
    env[a:b] = 0.18
    env[b:c] = np.linspace(0.18, 1.0, c - b)
    mus += mw * env[:, None]
    print(f"  My Way: p1 from film {p1_in + MW_SHIFT:.2f}, 'I did it my way' {p2_in + MW_SHIFT:.2f}, the middle slowed "
          f"x{tempo3:.4f} to {MW_P2_END:.2f}, 'I faced it all' at {MW_FACED_FILM:.2f}, the chord at {MW_CODA_FILM:.2f}")
    # ducking under speech (attack 60 ms, release 350 ms); the cold open a little higher; the Yahoo clip sets its own
    hop = SR // 100
    d = speech[::hop]
    sm = np.zeros_like(d)
    for i in range(1, len(d)):
        coef = 0.30 if d[i] > sm[i - 1] else 0.045
        sm[i] = sm[i - 1] + coef * (d[i] - sm[i - 1])
    sm = np.repeat(sm, hop)[:n]
    depth = np.full(n, 10 ** (-11 / 20), np.float32)
    depth[: int(24.2 * SR)] = 10 ** (-7 / 20)
    depth[int(78.2 * SR): int(84.0 * SR)] = 1.0
    mus *= (1 - sm * (1 - depth))[:, None]
    end = int(TOTAL * SR)
    dia, mus = dia[:end], mus[:end]
    tail = int(0.6 * SR)                                  # the last chord to silence with the picture
    mus[-tail:] *= np.linspace(1, 0, tail)[:, None] ** 2
    os.makedirs(f"{ROOT}/assets/audio", exist_ok=True)

    def write(name, x):
        tmp = f"{ROOT}/assets/audio/{name}.f32"
        x.astype(np.float32).tofile(tmp)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp,
                        "-c:a", "pcm_s16le", f"{ROOT}/assets/audio/{name}.wav"], check=True)
        os.remove(tmp)

    # the mix to -14 LUFS (integrated), the two stems scaled by the same gain so they sum to it
    write("mix_raw", dia + mus)
    meas = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f"{ROOT}/assets/audio/mix_raw.wav", "-af",
                           "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    js = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    g = 10 ** ((-14.0 - float(js["input_i"])) / 20)
    os.remove(f"{ROOT}/assets/audio/mix_raw.wav")
    dia, mus = dia * g, mus * g
    mix = dia + mus
    pk = np.abs(mix).max()
    lim = 10 ** (-1.5 / 20)
    if pk > lim:                                          # a soft knee on the few peaks above -1.5 dBFS
        a_ = np.abs(mix)
        over = a_ > 0.7 * lim
        mix[over] = np.sign(mix[over]) * (0.7 * lim + (lim - 0.7 * lim) * np.tanh((a_[over] - 0.7 * lim) / (lim - 0.7 * lim)))
    write("dialogue", dia)
    write("music", mus)
    write("mix", mix)
    print(f"audio: gain {20 * np.log10(g):+.1f} dB to -14 LUFS (was {float(js['input_i']):.1f}); "
          f"dialogue peak {np.abs(dia).max():.2f}, music peak {np.abs(mus).max():.2f}, mix peak {np.abs(mix).max():.2f}")


# ------------------------------------------------------------------------------------------------------ version 3
FOURRAWS = "music/fourraws.mp3"
SUCCESSION = "music_in/succession.mp3"                         # the user's Succession theme (A r4)
MW_NOVOX = "sep/out/htdemucs/mw_full/no_vocals.wav"           # the whole of My Way without its vocal, from song 0
MW_VOX = "sep/out/htdemucs/mw_full/vocals.wav"               # its vocal alone, from song 0 (M r2: the sung lines, no band)


def shutter():
    """a camera shutter for the soft flashes (the user's note 13): two short clicks 55 ms apart, noise band-passed to
    1.4-7 kHz with fast decays, over a small low thump; seeded, so every build is the same"""
    rng = np.random.default_rng(13)
    n = int(0.16 * SR)
    out = np.zeros(n, np.float32)
    for t0, amp, dec in ((0.0, 1.0, 0.0055), (0.055, 0.62, 0.008)):
        i0 = int(t0 * SR)
        m = n - i0
        spec = np.fft.rfft(rng.standard_normal(m))
        fq = np.fft.rfftfreq(m, 1 / SR)
        spec[(fq < 1400) | (fq > 7000)] = 0
        burst = np.fft.irfft(spec, m).astype(np.float32)
        burst /= np.abs(burst).max() + 1e-9
        out[i0:] += amp * burst * np.exp(-np.arange(m) / (dec * SR)).astype(np.float32)
    t = np.arange(n) / SR
    out += (0.22 * np.sin(2 * np.pi * 95 * t) * np.exp(-t / 0.018)).astype(np.float32)
    out = 0.32 * out / np.abs(out).max()
    return np.stack([out, out * 0.94], axis=1)


SFX_DIR = f"{ROOT}/assets/sfx"          # A r6's sound effects: eleven from the user's SFX Drive folder (its packs
                                        # "Botanica v4" and "PRISFX"), copied here by hand under these names; not in git
# role: (file, what lands on the frame: "on" its transient, "crest" its loudest moment; its peak, dBFS, before the
# mix's loudness gain). The voice sits near -20 dB (voiced RMS) with peaks near -6: every effect stays well under it
SFX_KIT = {
    "click": ("click.wav", "on", -25.0),         # Botanica Button: "Magnetic, Button (5)" - one dry tick: words, cards
    "tick": ("tick.wav", "on", -31.0),           # Botanica Countdown & List: "Mini list (one shot)" - counter steps
    "keys": ("keys.wav", "on", -30.0),           # Botanica Typing: "v2) Typing (normal)" - the oracle clip's typed line
    "shutter": ("shutter.mp3", "on", -26.0),     # PRISFX Camera Shutter: "Shutter 5Dm4" - the job scene's flash cuts
    "whoosh": ("whoosh.wav", "crest", -24.0),    # Botanica Transition/Whoosh: "Deep, Mini, Whoosh (6)" - blooms, joins
    "air": ("whoosh_air.wav", "crest", -24.0),   # "Deep, Mini, Whoosh (10)" - the white flashes
    "deep": ("whoosh_deep.wav", "crest", -23.0),  # "Deep, Mini, Whoosh (13)" - the hard cuts in the user's mill clip
    "glitch": ("glitch.wav", "on", -28.0),       # Botanica Glitch & Flicker: "Glitch, Flicker, Text (19)"
    "hit": ("hit.mp3", "on", -18.0),             # PRISFX Hits: "Hit 1" - a low hit for the few big reveals
    "riser": ("riser.wav", "crest", -28.0),      # Botanica Transition/Risers: "Riser Granular (1)" - into a title, a song
    "count": ("countup.wav", "crest", -29.0),    # Botanica Countdown & List: "Count-up (2)" - the oracle clip's roll
}
SONG_AT = 56.9833                                 # the song comes in (r7 film): every effect after it 4 dB lower again
SONG_DB = -4.0
F = 1 / 60                                        # one frame: every time below is a frame of the r6 cut (k / 60)
# the two counters' steps (12 a second) and how much each step moves on screen (the band's mean change, measured on
# the baked c_stake and c_give): a tick per step, as loud as the step is big
C600_STEPS = [(48.4833, 30), (48.5667, 15), (48.65, 15), (48.7333, 19), (48.8167, 22), (48.9, 24), (48.9833, 31),
              (49.0667, 29), (49.15, 26), (49.2333, 27), (49.3167, 27), (49.4, 29), (49.4833, 34), (49.5667, 36),
              (49.65, 31), (49.7333, 35), (49.8167, 32), (49.9, 30), (49.9833, 26), (50.0667, 18), (50.15, 14),
              (50.2333, 14), (50.3167, 13), (50.4, 7), (50.4833, 5)]
C99_STEPS = [(77.5, 10), (77.5833, 13), (77.6667, 12), (77.75, 11), (77.8333, 12), (77.9167, 11), (78.0, 16),
             (78.0833, 14), (78.1667, 10)]
# the user's mill clip (film 33.3167-37.1) carries its own effects (a click on each of BERKSHIRE HATHAWAY's photo
# cards, every 4 frames from 34.58, and the rest): lifted out by tools/user_clip_sfx.py into this file, played as it is
USER_MILL_SFX = f"{ROOT}/assets/user/bh_mill_sfx.wav"
USER_MILL_AT = 33.316667
WALL_TILES = [38.3833 + k * 0.1 for k in range(8)]        # the trillion-dollar wall's eight tiles, 6 frames apart


R7_CUT = (41.60, 42.016667, 25 / 60)      # r7: the second "Charlie" out (r6 film 41.60-42.017, 25 frames)


def r7_time(t):
    """an r6 film time on the r7 cut: before the second "Charlie" as it was, inside it gone (None), after it 25 frames
    sooner (the events below were measured on the r6 render)"""
    a, b, d = R7_CUT
    return t if t < a else (None if t < b else round(t - d, 4))


def sfx_events():
    """(film time, role, dB against the role's level, seconds to keep or None): each on the frame it belongs to, on
    the r7 cut (the times written below are r6's, mapped by r7_time)"""
    ev = [
        # the cold open (Buffett on camera, no music)
        (2.0333, "click", 0, None),         # "exceptionally", the big word
        (2.6333, "whoosh", -2, None),       # the cut from him to the B-roll ("good at something")
        (7.95, "riser", 0, None),           # "...that develops yourself" lifts into the title
        (7.9667, "hit", -3, 1.8),           # the oracle clip: "Warren Buffett"
        # the user's oracle clip (7.9667-15.7333)
        (9.0667, "click", -2, None),        # cut to "greatest"
        (9.3667, "air", -2, None),          # its white flash
        (9.90, "keys", 0, 1.08),            # "investor of all time|" typed, 9.90-10.95
        (11.4333, "glitch", 0, None),       # "The" breaks out of the black in blocks
        (11.60, "glitch", -3, None),        # "The Oracle" flashes negative
        (11.80, "glitch", -5, None),        # and again
        (13.0, "glitch", -3, None),         # "A man": the negative flash
        (13.70, "air", -2, None),           # the white flash into "$1 billion"
        (14.90, "count", 0, None),          # the number rolls and lands on "$150 billion"
        (15.7333, "whoosh", -4, None),      # out to "who still counted"
        # c_who
        (16.9667, "click", -2, None),       # "change"
        (20.6333, "click", 0, None),        # "$20"
        (22.25, "whoosh", 0, None),         # the bloom into the job scene
        # c_job (Buffett speaking): the four soft flash cuts
        (22.95, "shutter", 0, None), (23.1167, "shutter", -2, None), (23.3333, "shutter", -2, None),
        (23.60, "shutter", -1, None),
        # the user's mill clip (33.3167-37.1): its OWN effects, lifted out of the clip (the user on r6: "the Berkshire
        # Hathaway click, click, click ... as in the original video that I gave you ... I want that SFX to be the same"):
        # the clicks on every photo card and on the stepped frame, the "Same" glitch, "took", the red flash, the paper,
        # "textile mill" - tools/user_clip_sfx.py, at the level they had against the voice in the clip
        (USER_MILL_AT, "userclip", 0, None),
        # the trillion-dollar wall
        (38.05, "whoosh", -2, None),        # the white frame
        (38.05, "hit", -8, 1.8),            # "trillion-dollar empire" (real-sfx r3: within 1 dB of the voice at -4)
        *[(t, "click", -8, None) for t in WALL_TILES],
        # c_charlie: each spoken "Charlie", the squares, the name
        (40.90, "click", -3, None), (41.70, "click", -3, None), (42.1167, "click", -3, None),
        (42.60, "click", -3, None), (43.1167, "click", -3, None),
        (43.3833, "glitch", -3, None),      # the squares open on Munger's close-up
        (43.65, "click", 0, None),          # "Charlie Munger"
        # c_stake
        (44.9667, "click", 0, None),        # "$10,000"
        (47.0667, "click", 0, None),        # "1965"
        (48.40, "air", -2, None),           # the counter's white flash
        *[(t, "tick", 20 * np.log10(max(m, 6) / 30), None) for t, m in C600_STEPS],
        (50.60, "hit", -3, 1.8),            # lands: "$600 million"
        (52.1167, "click", 0, None),        # "60 years"
        (53.7833, "whoosh", 0, None),       # the bloom into the song question
        (57.5333, "riser", 0, None),        # into "I did it my way": its crest on the bloom's burst (song at 57.4)
        # under the song (SONG_DB lower again)
        (59.6333, "click", 0, None),        # "my"
        (60.3167, "click", 0, None),        # "way"
        (61.85, "whoosh", -2, None),        # out to "Through all of it"
        (65.9333, "click", 0, None),        # "1958"
        (67.20, "click", 0, None),          # "$31,500"
        (72.0833, "click", -2, None),       # "shareholders"
        (73.4667, "click", -2, None),       # "Cadillac"
        (77.3333, "air", 0, None),          # the white flash into "he pledged"
        *[(t, "tick", 20 * np.log10(max(m, 6) / 16), None) for t, m in C99_STEPS],
        (78.2167, "hit", -4, 1.8),          # lands: "99%"
        (80.05, "click", 0, None),          # "charity"
        (83.4333, "click", -2, None),       # "Kindness is costless"
        (86.9667, "whoosh", -4, None),      # the cut into the last section ("I faced it all")
        (94.70, "click", -2, None),         # the last "my"
        (97.80, "click", -2, None),         # the last "way"
        (100.2667, "hit", -3, 2.4),         # the end card: "Warren Buffett 1930 - 2026" (earshot r1: the end sat too low)
    ]
    return [(r7_time(t), role, db, keep) for t, role, db, keep in ev if r7_time(t) is not None]


def sfx_v3a(n, mix_gain=1.0):
    """A r6's sound-effect track (the user: a version with SFX, "clean, intentional, cohesive", on captions, text
    animations, transitions and visual moments, each on its visual): clicks for words and cards, deep mini whooshes for
    the blooms and flashes, the shutter for the job scene's flash cuts, a short glitch for the glitches, ticks for the
    counters, typing for the typed line, a granular riser into the title and the song, one low hit for the big
    reveals; and the user's mill clip's own effects, as they are (its level is set against the mixed voice, so it
    goes in under the mix's loudness gain). Returns the track and the number of effects"""
    kit = {}
    for role, (name, anchor, peak_db) in SFX_KIT.items():
        x = read_audio(f"{SFX_DIR}/{name}")
        env = np.convolve(np.abs(x).max(axis=1), np.ones(240) / 240, mode="same")      # 5 ms
        a = int(np.argmax(env)) if anchor == "crest" else int(np.argmax(env > 0.2 * env.max()))
        x = x * (10 ** (peak_db / 20) / (np.abs(x).max() + 1e-9))
        kit[role] = (x, a)
    kit["userclip"] = (fade(read_audio(USER_MILL_SFX), 0.002, 0.03) / mix_gain, 0)   # its own level, from 0
    fx = np.zeros((n, 2), np.float32)
    count = 0
    for t, role, db, keep in sfx_events():
        x, a = kit[role]
        x = x.copy()
        if keep:                                          # trimmed, with a fade into the cut
            x = fade(x[: a + int(keep * SR)], 0.0, min(0.25, keep / 3))
        g = 10 ** ((db + (SONG_DB if t >= SONG_AT else 0.0)) / 20)
        start = t - a / SR
        if start < 0:
            x, start = x[int(-start * SR):], 0.0
        place(fx, start, x * g)
        count += 1
    return fx, count


def build_audio_v3(plain=True, sfx=True):
    """version 3's mix (assets/audio/mix_v3a.wav or mix_v3b.wav): the dialogue, the clicks, and the music plan of the
    version (tools/edl3.py, MUSIC3):
      B  4 Raws (Rebel Phonk / the user's link) from film 0 at track 3.85, so its drop (12.20) lands on the name mosaic;
         out under the song question. Then My Way as version 2: the instrumental under the answer, "I did it my way",
         the instrumental under the voiceover (fitted to land "I faced it all"), the song, the last chord
      A  (fourth round, the user's request and notes 12, 13 on A r3) Succession's opening from its track 15.10, where
         the tune starts, at film 0; out on "flip" of "flip phone in the other", where My Way's instrumental fades in
         slowly (2.4 s) and runs on, steady and ducked under speech as everywhere else, into "I did it my way" (no drop
         and no dip under the song question). Then My Way as B. The music 3 dB down against B's, the ending ("I faced
         it all ...", the last chord) as it was"""
    M = E.MUSIC3
    n = int(TOTAL * SR) + SR
    END_K = 10 ** (-3.5 / 20)                               # the ending's level against the film
    dia = np.zeros((n, 2), np.float32)
    speech = np.zeros(n, np.float32)
    target = -20.0
    for start, key, s0, s1, gain, tempo in DIALOGUE:
        path, off = AUDIO_SRC[key]
        # A r8 (note 1 on A r6): the cold open's 1.2x through rubberband, the pitch and the formants kept
        x = fade(read_audio(f"{SCR}/{path}", s0 - off, s1 - off, tempo,
                            "rubberband" if key == "bestthing" and tempo > 1.1 else "atempo"))
        x *= 10 ** ((target - speech_level(x) + gain) / 20)
        if key == "favs_voc" and getattr(E, "WARREN", None):  # A r8: the interviewer's "Warren?" lifted
            w0, w1, db = E.WARREN
            env = np.ones(len(x), np.float32)
            i0, i1, r = int((w0 - s0) * SR), int((w1 - s0) * SR), int(0.025 * SR)
            g = 10 ** (db / 20)
            env[i0:i1] = g
            env[i0 - r:i0] = np.linspace(1, g, r)
            env[i1:i1 + r] = np.linspace(g, 1, r)
            x = x * env[:, None]
        place(dia, start, x)
        i = int(round(start * SR))
        voiced = (np.abs(x).max(axis=1) > 0.003).astype(np.float32)
        speech[i:i + len(x)] = np.maximum(speech[i:i + len(x)], voiced[:max(0, min(len(x), n - i))])
    flashes = [s["t0"] for _, _, _, shots in SCENES if isinstance(shots, list) for s in shots if s.get("flash")]
    A = M["version"] == "A"
    MV = M["version"] == "M"                                # the montage: A's My Way, Leanin before the song question
    if not A and not MV:    # A r6 (the user: a version without sound effects and one with): its clicks are in sfx_v3a()
        for t in flashes:                                   # the click with each soft flash
            place(dia, t - 0.01, shutter())
    mus = np.zeros((n, 2), np.float32)
    K = 10 ** (-3.0 / 20) if A or MV else 1.0              # A: the music 3 dB down against B's, the ending as it was
    flip = M["flip_film"]
    if MV:
        pass                # M r2 (the user on r1: "remove bgm completely"): no Leanin; My Way's band out below
    elif False:
        # Leanin (Slowed): film 0 = track leanin_at, so its second drop lands on the hook's last cut; levelled on its
        # body after that drop as B levels 4 Raws; out under the song question, which the voices then have alone
        lr = read_audio(f"{SCR}/music/leanin.mp3", 73.0, 100.0)
        le = read_audio(f"{SCR}/music/leanin.mp3", M["leanin_at"], M["leanin_at"] + M["leanin_out"][1] + 0.5)
        le *= 10 ** ((-21.0 - rms_db(lr)) / 20)
        env = np.ones(len(le), np.float32)
        a, b = int(M["leanin_out"][0] * SR), int(M["leanin_out"][1] * SR)
        env[a:b] = np.linspace(1, 0, b - a) ** 1.5
        env[b:] = 0
        place(mus, 0.0, fade(le * env[:, None], 0.0, 0.05))
    elif A:
        pass                # A r6 (the user on the r5 render): no music before the sung "I did it my way", Succession
        # and My Way's instrumental both out (r4 had Succession from film 0 to "flip", then the instrumental)
    else:
        # 4 Raws: levelled on its body after the drop, so the drumless opening keeps its own quiet
        fr_ref = read_audio(f"{SCR}/{FOURRAWS}", 12.2, 40.0)
        fr = read_audio(f"{SCR}/{FOURRAWS}", M["fourraws_at"], M["fourraws_at"] + M["fourraws_out"][1] + 0.5)
        fr *= 10 ** ((-21.0 - rms_db(fr_ref)) / 20)
        env = np.ones(len(fr), np.float32)
        a, b = int(M["fourraws_out"][0] * SR), int(M["fourraws_out"][1] * SR)
        env[a:b] = np.linspace(1, 0, b - a) ** 1.5
        env[b:] = 0
        place(mus, 0.0, fade(fr * env[:, None], 0.0, 0.05))
    # My Way
    stem, s_off = MW_STEMS
    mw_full = f"{SCR}/{MW}"
    lvl = 10 ** ((-19.0 - rms_db(read_audio(mw_full, 98.0, 106.0))) / 20)
    sh, p2_end, faced = M["mw_shift"], M["p2_end"], M["faced_film"]
    p2_in = 99.05
    p1_in = flip - sh if A else 93.4                          # A: the instrumental from "flip" (song 62.85)
    p4_in = MW_FACED - (faced - p2_end)                       # 130.50
    xf = 0.06
    tempo3 = (p4_in - MW_WAY_END) / (p2_end - (MW_WAY_END + sh))
    p1 = [] if A or MV else [(p1_in + sh, read_audio(f"{SCR}/{stem}", p1_in - s_off, p2_in + xf - s_off), 0.25, xf, K)]
    if MV:                  # the montage: the job clip holds 9.5 s between the sung line and "I faced it all", not A's
        # 26; so the bars after "way" run on as they are (no fit) and ease out over 1.2 s as the job clip ends, a quarter
        # second short of "I faced it all", which enters on its own pickup: the stop before the song's last lines
        room = p2_end - (MW_WAY_END + sh) - 0.25
        mid = (MW_WAY_END + sh, read_audio(f"{SCR}/{stem}", MW_WAY_END - s_off, MW_WAY_END + room - s_off), xf, 1.2, K)
        note = f"the bars after 'way' for {room:.2f} s, out over 1.2 s"
    else:
        mid = (MW_WAY_END + sh, read_audio(f"{SCR}/{stem}", MW_WAY_END - s_off, p4_in + xf - s_off, tempo3), xf, xf, K)
        note = f"the middle fitted x{tempo3:.4f}"
    parts = p1 + [         # A r6: the song comes in on "I did it my way" itself (song 99.05, its "I" 99.22)
        (p2_in + sh, read_audio(mw_full, p2_in, MW_WAY_END + xf), xf, xf, K),
        mid,
        (p2_end, read_audio(mw_full, p4_in, MW_END + 0.35), xf, 0.35, END_K),
    ]
    parts.append((M["coda_film"], read_audio(mw_full, MW_CODA, 274.0), 0.30, 1.2, END_K))
    if MV:                  # M r2: no band at all: the sung lines in the singer's voice alone (Demucs's vocal stem),
        vox = f"{SCR}/{MW_VOX}"             # "I did it my way" and "I faced it all ... and did it my way", no chord
        lvl = 10 ** ((-21.0 - rms_db(read_audio(vox, 99.0, 105.0))) / 20)
        parts = [(p2_in + sh, read_audio(vox, p2_in, MW_WAY_END + 0.30), xf, 0.30, 1.0),
                 (p2_end, read_audio(vox, p4_in, MW_END + 0.35), xf, 0.35, 1.0)]
        note = "no band: the sung lines alone"
    mw = np.zeros((n, 2), np.float32)
    for st, x, fa, fb, k in parts:
        place(mw, st, fade(x * lvl * k, fa, fb))
    if A or MV:
        mus += mw                                           # steady from "flip" into "I did it my way" (note 13)
    else:
        # the song comes up under the Yahoo answer: low until Buffett says "My Way", full on "I did it my way"
        a, c = int((p1_in + sh) * SR), int((p2_in + sh) * SR)
        b = min(int(word_at("My", after=E.START["c_favs"]) * SR), c - int(0.3 * SR))
        env = np.ones(n, np.float32)
        env[a:b] = 0.18
        env[b:c] = np.linspace(0.18, 1.0, c - b)
        mus += mw * env[:, None]
    print(f"  v3{M['version']}: " + ("no music; " if MV else "no music before the song; " if A
          else f"4 Raws from track {M['fourraws_at']}, out {M['fourraws_out'][0]:.2f}-{M['fourraws_out'][1]:.2f}; "
               f"My Way from {p1_in + sh:.2f}, ") +
          f"'I did it my way' at {p2_in + sh:.2f}, {note}, 'I faced it all' at {faced:.2f}, "
          f"the chord at {M['coda_film']:.2f}; " + ("clicks in the SFX mix" if A else "no clicks" if MV
                                                     else f"{len(flashes)} clicks"))
    # ducking under speech; the cold open a little higher; none under the Yahoo clip; A's drop less ducked
    hop = SR // 100
    d = speech[::hop]
    sm = np.zeros_like(d)
    for i in range(1, len(d)):
        coef = 0.30 if d[i] > sm[i - 1] else 0.045
        sm[i] = sm[i - 1] + coef * (d[i] - sm[i - 1])
    sm = np.repeat(sm, hop)[:n]
    depth = np.full(n, 10 ** (-11 / 20), np.float32)
    if A or MV:                                             # the cold open; then ducked as everywhere, but never
        depth[: int(E.START[E.ORDER[1]] * SR)] = 10 ** (-7 / 20)       # under the sung "I did it my way"
        depth[int((p2_in + sh - 0.1) * SR): int((E.START["c_myway"] + 4.30 - 0.30) * SR)] = 1.0
    else:
        depth[: int(E.START["c_open"] * SR + 8.35 * SR)] = 10 ** (-7 / 20)
        depth[int((E.START["c_favs"] - 0.1) * SR): int((E.START["c_myway"] + 4.30 - 0.30) * SR)] = 1.0
    mus *= (1 - sm * (1 - depth))[:, None]
    end = int(TOTAL * SR)
    dia, mus = dia[:end], mus[:end]
    tail = int(0.6 * SR)
    mus[-tail:] *= np.linspace(1, 0, tail)[:, None] ** 2
    os.makedirs(f"{AUDIO_DIR}", exist_ok=True)
    name = f"mix_v3{M['version'].lower()}" + (f"_{HOOK}" if HOOK else "")
    tmp = f"{AUDIO_DIR}/{name}_raw.f32"

    def write(path, x):
        x.astype(np.float32).tofile(tmp)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp,
                        "-c:a", "pcm_s16le", path], check=True)
        os.remove(tmp)

    raw = f"{AUDIO_DIR}/{name}_raw.wav"
    write(raw, dia + mus)
    meas = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", raw, "-af",
                           "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    js = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    g = 10 ** ((-14.0 - float(js["input_i"])) / 20)
    os.remove(raw)
    # A r6: peaks held under -3 dBFS (r4 and r5 peaked near -1.5 and the renderer lowered the whole film 1.8 dB);
    # the SFX mix takes the plain mix's gain, so the voice and the music sit exactly as in the plain one
    lim = 10 ** ((-3.0 if A or MV else -1.5) / 20)

    def soft(mix):
        a_ = np.abs(mix)
        over = a_ > 0.7 * lim
        mix[over] = np.sign(mix[over]) * (0.7 * lim + (lim - 0.7 * lim) *
                                          np.tanh((a_[over] - 0.7 * lim) / (lim - 0.7 * lim)))
        return mix

    mix = soft((dia + mus) * g)
    stems = os.environ.get("BUFFETT_STEMS")             # A r6: the voice and music stems at the mix's gain, for the
    if stems:                                           # real-sfx skill's voice-safe ducking (a folder, e.g. in RAM)
        os.makedirs(stems, exist_ok=True)
        write(f"{stems}/{name}_voice.wav", dia * g)
        write(f"{stems}/{name}_music.wav", mus * g)
        if A:                                           # the film's own sound with the user's mill clip's effects in
            ul = np.zeros_like(dia)                     # it: the base of the real-sfx mix (they play as the clip has
            place(ul, E.START["c_mill"], fade(read_audio(USER_MILL_SFX), 0.002, 0.03))     # them; nothing ducks them)
            write(f"{stems}/{name}_base_clipsfx.wav", soft((dia + mus) * g + ul))
    if plain:
        write(f"{AUDIO_DIR}/{name}.wav", mix)
    print(f"audio: {name}.wav{'' if plain else ' (not written)'}, gain {20 * np.log10(g):+.1f} dB to -14 LUFS (was "
          f"{float(js['input_i']):.1f}); mix peak {np.abs(mix).max():.2f}")
    if A and sfx and not HOOK and False:    # A r8: the effects are tools/sfx8.py's sheet through the real-sfx skill
        fx, k = sfx_v3a(end, g)
        mix = soft((dia + mus + fx) * g)
        write(f"{AUDIO_DIR}/{name}_sfx.wav", mix)
        print(f"audio: {name}_sfx.wav, {k} sound effects; mix peak {np.abs(mix).max():.2f}")


if __name__ == "__main__":
    assert SCR and os.path.isdir(SCR), "usage: prep.py <scratch>/wb [scene ...] [--audio] [--mg] [--sheet] [--jobs N]"
    if "--sheet" in sys.argv:
        sheet()
    if "--audio" in sys.argv:
        build_audio_v3() if V3 else build_audio()
    elif "--sfx" in sys.argv:               # A r6: only the SFX mix (the plain one untouched, e.g. while it renders)
        build_audio_v3(plain=False)
    if "--mg" in sys.argv:
        mg_assets()
    todo = [s for s in SCENES if (not ONLY or s[0] in ONLY)] if (ONLY or not ({"--sheet", "--audio", "--mg", "--sfx"} & set(sys.argv))) else []
    if todo:
        todo.sort(key=lambda s: -(s[2] - s[1]))            # the longest first
        with ProcessPoolExecutor(min(JOBS, len(todo))) as ex:
            for name, k in ex.map(bake_scene, todo):
                print(f"baked {name}: {k} frames", flush=True)
