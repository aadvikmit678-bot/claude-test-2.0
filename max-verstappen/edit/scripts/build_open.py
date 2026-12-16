#!/usr/bin/env python3
"""Max Verstappen reel, the opening: L01 "For seven years, nobody had won more in Abu Dhabi than Lewis Hamilton."
and L02 "Then, Max Verstappen happened." Vertical 1080x1920, 30 fps, frames 0-216 (0-7.2333 s, ending just before
"Last Sunday" at 7.24 s). The words are HTML (compositions/open.html); this script bakes the pictures under them.

L01 copies the opening of https://www.instagram.com/reel/Dgb8iHsxqPG/ (measured frame by frame, notes/OPENING.md):
an inset card on a blurred copy of itself, growing slowly; a two-frame white haze with an RGB split; the 3x3 glow-tile
reveal into the full frame (the picture pixelated under the tiles, then sharp, the tile seams lingering); a haze back
to the card; a hard cut to black and white with only the subject in colour; a whip with horizontal motion blur.
Bloom, TV scanlines and grain over all of it.
  a  the mix, on the user's notes (no inset card, no hazes: fast flashes). "For seven years" is the opening second
     of the Palmer Luckey reel https://www.instagram.com/reel/DZnY8TWSZer/ with our Hamilton clips instead of
     photos, in black and white: out of white, the 2019 podium (v5 #1) as the background, rectangles of the 2014
     and 2016 podiums punching in and swapping (three in the top one), glitch blocks, one negative, one blow-out,
     then the 2016 close-up full frame. "nobody had won more in" is the user's group photo in the Yas Marina
     paddock with the Palmer edit's Zuckerberg opening on Hamilton (see HamCut): tight on him, pulling back while
     he flashes solid white, a paper border drawing on around him, a hard punch-in with the room blurred, a slide,
     a negative frame. "Abu Dhabi" is Yas Marina from the air at dusk (B08, v5 #4), flashed in, with one rectangle
     of the hotel by day; then Hamilton in the Abu Dhabi paddock (B44), black and white with him in colour,
     whipping in.
  b  the user's photos only: the group photo on the card, the full frame and the second card; then the same photo
     in black and white with only Hamilton in colour (paddock-bw.png), framed closer on him, whipping in.
L02 (both): "Then, Max Verstappen" on the v5 cut's own clips (#6-8: onboard at night, Max in the cockpit with the
visor up, Max pointing up at night), slowed with motion-compensated in-betweens where v5 slowed them; then on
"happened" the style of https://www.instagram.com/reel/DPbJ6ANjaDW/: Max cut out at the centre on black (the
three-peat film's neon tunnel, slowed to 0.6x), and three broad frames (the flag, the helmet, the trophy) entering
behind him, left to right, each arriving on one smeared frame and each showing his face. No year text.

Usage (from max-verstappen/edit):
  python3 scripts/build_open.py --src DIR --version a|b|both          # writes assets/video/open-a.mp4 / open-b.mp4
  python3 scripts/build_open.py --src DIR --version b --png OUT --frames 0,30,110   # stills for review
DIR holds the clips under the names in SRC (Drive B-roll in broll/, the cut-outs in cut/, the user's clips in new/,
the v5 cut's clips from the user's Verstappen-AbuDhabi_v5_clips.zip in v5/).
"""
import argparse
import math
import os
import subprocess

import cv2
import numpy as np
from PIL import Image

W, H, FPS = 1080, 1920, 30
N = 217                                   # frames 0..216

CARD1 = (0, 38)        # "For seven years": a fast montage of Hamilton in Abu Dhabi in the card (a), the photo (b)
HAZE1 = (38, 40)
TILES = (40, 54)       # the glow tiles flash the group photo in on "nobody" (1.32 s)
FULL = (54, 75)        # "had won more in": the group photo, full frame
HAZE2 = (75, 79)
CARD2 = (79, 103)      # "Abu Dhabi" / "than"
HAM = (103, 145)       # "Lewis Hamilton"
L02V5 = (145, 184)     # "Then, Max Verstappen": the v5 cut's own clips (SHOT_LIST #6-8)
MAX = (184, 217)       # "happened": Max cut out at the centre, the three broad frames behind him
STRIPS = [188, 197, 205]   # on the music's half-beat, beat, half-beat (bgm at +0.15 s)

SRC = {
    "b10": "broll/B10.mp4",                     # Hamilton's 2014 Abu Dhabi title, the Union Jack from the cockpit
    "b08": "broll/B08.mp4",                     # the Yas hotel and marina from the air
    "b43": "broll/B43.mp4",                     # 2014 Abu Dhabi race and podium
    "b44": "broll/B44.mp4",                     # 2016 Abu Dhabi: podium, paddock
    "b46": "broll/B46.mp4",                     # 2019 Abu Dhabi race and podium (50 fps)
    "v5_06": "v5/06_IG3_17.56.mp4",             # the v5 cut's clips (user's zip): onboard at night, the Red Bull's side
    "v5_07": "v5/07_IG3_12.56.mp4",             # Max in the cockpit, helmet on, visor up (its last frame is a cut)
    "v5_08": "v5/08_IG3_0.61.mp4",              # Max at night, pointing up
    "ham": "cut/ham_b44_src.mp4",               # B44 5.68-7.12 s: Hamilton in the paddock (2016), 25 fps
    "ham_cut": "cut/ham_cut.webm",              # its cut-out (hyperframes remove-background)
    "max_cut": "cut/max_center_cut.webm",       # three-peat film 13.72-15.16 s, Max in the neon tunnel, cut out
    "ad21": "new/max2021_podium.mp4",           # 2021 Abu Dhabi: Max with the Dutch flag on the podium
    "jp22": "new/max2022_japan.mp4",            # 2022 Suzuka: helmet on, fists up
    "tp": "new/max_threepeat.mp4",              # three-peat film: 2023 podium, trophy
}
IMG = "assets/img/"
# the three broad frames (the user's picks): Max with the Dutch flag (2021 Abu Dhabi podium), Max in his helmet just
# out of the car (2022 Suzuka), Max lifting the trophy (2022 Suzuka podium). Each follows him frame to frame
# (template tracking on his face or helmet): key, in-point s, the tracked point and its box in the source at the
# in-point, scale, where that point sits in the strip (fy; None keeps the picture's top on the strip's top), and a
# sideways offset of the window from the tracked point. They sit behind the cut-out, so each subject sits where the
# strip shows: the middle strip is covered below y ~925, the side ones beside his shoulders to y ~1550-1650.
STRIP_SRC = [
    dict(key="ad21", t0=7.20, c=(880, 280), box=(110, 140), s=2.40, fy=520, dx=0),     # the flag over his head
    dict(key="jp22", t0=19.00, c=(980, 330), box=(240, 220), s=1.10, fy=340, dx=0),    # helmet on, fists up
    dict(key="jp22", t0=43.60, c=(1150, 578), box=(130, 100), s=1.42, fy=None, dx=-70, dim=0.86),  # the trophy up
]
CUT_K = 1.25            # the cut-out Max: scale, his face (x 955 in its source) on the centre line

# version a's L01, on the user's notes: no inset card and no hazes, fast flashes instead. "For seven years" copies
# the opening second of the Palmer Luckey reel https://www.instagram.com/reel/DZnY8TWSZer/ (measured frame by frame):
# in black and white, the first picture comes up out of white, then holds as the background while a rectangle of
# another picture punches in over it and swaps every 4-7 frames, with small glitch blocks (black, white, or a piece of
# another picture) for a frame or two; one rectangle flips to a negative; one blows out white; then a hard cut to a
# full-frame picture. Ours plays our Hamilton clips instead of photos.
OPEN = (0, 40)          # "For seven years"
NOBODY = (40, 79)       # "nobody had won more in": the user's group photo, the Zuckerberg cut-out on Hamilton
ABU = (79, 103)         # "Abu Dhabi than": Yas Marina at dusk, full frame, one rectangle of the hotel by day
OPEN_BG = ("b46", 403.80, 520, 0.5)     # 2019: Hamilton sprays the champagne (v5 #1), the background, at half
                                        # speed (the shot dissolves away at 404.5 s)
# rectangles: (first frame, last frame + 1, key, in-point, crop centre x, zoom, from the top, rect x0, y0, x1, y1).
# The top one stays up top (it match-cuts into the full-frame close-up on "years"); on the user's note a second one
# sits lower right, diagonal to it, swapping on its own beat.
OPEN_INSETS = [
    (5, 15, "b43", 163.36, 880, 1.3, True, 50, 110, 880, 1190),     # 2014 podium (v5 #2), a negative at 9-11
    (15, 24, "b44", 214.20, 1180, 1.0, False, 30, 120, 860, 1180),  # 2016, the white cap (v5 #3)
    (24, 33, "b44", 212.25, 900, 1.0, False, 40, 110, 870, 1190),   # 2016 close-up (v5 #5), blows out at 31-32;
]                                                                   # it runs on into the full frame at 212.55
# (on the user's note the 2014 title car with the Union Jack is out of the top square; the other three run longer)
OPEN_INSETS_B = [
    (7, 14, "b43", 153.0, 500, 1.4, True, 470, 1235, 1050, 1835),   # 2014: in the cockpit with the Union Jack
    (14, 20, "b46", 356.0, 1000, 1.15, True, 450, 1250, 1040, 1830),  # 2019: fireworks over the finish line (from
                                                                      # the top, clear of the TV name strip)
    (20, 27, "b46", 394.70, 700, 1.3, False, 480, 1240, 1060, 1840),  # 2019: the donuts in the smoke
    (27, 33, "b44", 214.60, 1180, 1.0, False, 460, 1230, 1050, 1830),  # 2016: the white cap, a moment later
]
OPEN_FULL = (33, "b44", 212.55, 900)    # then full frame: the 2016 close-up, carrying on
OPEN_NEG = (9, 12)                      # the negative frames (the words turn black with it, in the HTML)
# glitch squares, as in the reel, kept light on the user's note ("I don't want this much"): a block or two flick in
# for one frame - black, white, or a piece of the shot before or after - on the opening's cuts, then one on each of
# the later cuts. None over the Hamilton cut-out.
GLITCH_FRAMES = [5, 15, 24, 33] + [79, 103, 145, 179]
ABU_BG = ("b08", 125.56, 600)           # Yas Marina from the air at dusk (v5 #4)
ABU_INSET = (86, 92, "b08", 4.0, 800, 1.0, False, 90, 150, 950, 1180)   # the hotel and the marina by day, on "Dhabi"

# "Then, Max Verstappen" (both versions): (first frame, key, speed, crop centre x, how it comes in)
L02_CLIPS = [
    (145, "v5_06", 0.53, 1050, "flash"),    # "Then,": onboard at night, slowed (9 source frames)
    (162, "v5_07", 0.88, 880, "whip"),      # "Max": in the cockpit, visor up (its 15 frames before the cut)
    (179, "v5_08", 1.0, 980, "flash"),      # "Verstappen": pointing up at night
]


# ---------------------------------------------------------------- reading
def probe(path):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip()
    w, h = o.split(",")[:2]
    return int(w), int(h)


def read(path, t0, n):
    """n frames from t0 resampled to 30 fps, RGB uint8 at the source's size."""
    w, h = probe(path)
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", path, "-an", "-vf", f"fps={FPS}",
                        "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True, check=True)
    fs = np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3)
    if len(fs) < n:
        fs = np.concatenate([fs, np.repeat(fs[-1:], n - len(fs), axis=0)])
    return fs[:n]


def read_slow(path, n, speed, t0=0.0):
    """n frames of a clip from t0 at 30 fps, slowed to `speed` with motion-compensated in-betweens."""
    w, h = probe(path)
    vf = f"fps={FPS}" if speed >= 0.999 else \
        f"setpts=PTS/{speed},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
    seek = ["-ss", f"{t0:.3f}"] if t0 > 0 else []
    p = subprocess.run(["ffmpeg", "-v", "error"] + seek + ["-i", path, "-an", "-vf", vf, "-frames:v", str(n), "-f",
                        "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    fs = np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3)
    if len(fs) < n:
        fs = np.concatenate([fs, np.repeat(fs[-1:], n - len(fs), axis=0)])
    return fs[:n]


def read_alpha(path):
    """All frames of a transparent WebM, RGBA uint8."""
    w, h = probe(path)
    p = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", path, "-f", "rawvideo",
                        "-pix_fmt", "rgba", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 4)


def f32(a):
    return a.astype(np.float32) / 255.0


def u8(x):
    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


def still(name):
    return f32(np.asarray(Image.open(IMG + name).convert("RGB")))


# ---------------------------------------------------------------- framing
def vcover(img, cx):
    """The vertical frame cut from a landscape picture: its full height, a 9:16 slice centred on x = cx."""
    h, w = img.shape[:2]
    rw = h * W / H
    x0 = int(round(min(max(cx - rw / 2, 0), w - rw)))
    return cv2.resize(img[:, x0:x0 + int(round(rw))], (W, H), interpolation=cv2.INTER_LANCZOS4)


def vcrop(img, cx, zoom=1.0, top=False):
    """The vertical frame from a landscape picture, zoomed in: a 9:16 window of height h/zoom centred on x = cx,
    vertically centred or taken from the top."""
    h, w = img.shape[:2]
    ch = h / zoom
    cw = ch * W / H
    x0 = min(max(cx - cw / 2, 0), w - cw)
    y0 = 0.0 if top else (h - ch) / 2
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def bw(img):
    """The Palmer reel's black and white: neutral, a touch of contrast."""
    l = lum(img)[..., None]
    l = l + 0.16 * (l - 0.5) * (1 - np.abs(2 * l - 1))
    return np.repeat(np.clip(l, 0, 1), 3, axis=2) * np.array([1.0, 1.0, 0.985], np.float32)


def inset(base, pic, x0, y0, x1, y1):
    """A rectangle of another picture over the frame (the Palmer reel's photo-in-photo)."""
    out = base.copy()
    out[y0:y1, x0:x1] = cv2.resize(pic, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    return out


def flash(img, a):
    """v5's cut flash: the frame lifted toward warm white."""
    return img * (1 - a) + a * np.array([0.97, 0.96, 0.93], np.float32)


def pcover(img, cx):
    """The vertical frame cut from a portrait picture: scaled to cover 1080x1920, centred on x = cx."""
    h, w = img.shape[:2]
    k = max(W / w, H / h)
    rw, rh = W / k, H / k
    x0 = min(max(cx - rw / 2, 0), w - rw)
    y0 = (h - rh) / 2
    M = np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def place(img, s, sx, sy, ox, oy):
    """The vertical frame from a picture scaled by s, with the picture's point (sx, sy) landing on (ox, oy)."""
    M = np.float32([[s, 0, ox - sx * s], [0, s, oy - sy * s]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def blur(img, s):
    if s < 0.4:
        return img
    if s > 12:  # big blurs on a quarter-size copy
        h, w = img.shape[:2]
        small = cv2.resize(img, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
        small = cv2.GaussianBlur(small, (0, 0), s / 4)
        return cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(img, (0, 0), s)


def scale_about(img, k, cx=W / 2, cy=H / 2, dx=0.0):
    M = np.float32([[k, 0, cx * (1 - k) + dx], [0, k, cy * (1 - k)]])
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def lum(x):
    return 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]


# ---------------------------------------------------------------- the reference's devices
def card(fv, k, cy=930):
    """The inset card: the vertical frame at scale k on a blurred, darkened, warmer copy of itself."""
    bg = blur(scale_about(fv, 1.12), 34) * 0.42
    bg = bg * np.array([1.06, 0.98, 0.90], np.float32)
    cw, ch = int(round(W * k)), int(round(H * k))
    x0, y0 = (W - cw) // 2, int(round(cy - ch / 2))
    sh = np.zeros((H, W), np.float32)
    sh[max(0, y0 + 14):y0 + ch + 14, x0:x0 + cw] = 1.0
    sh = blur(sh, 26)[..., None]
    out = bg * (1 - 0.5 * sh)
    out[y0:y0 + ch, x0:x0 + cw] = cv2.resize(fv, (cw, ch), interpolation=cv2.INTER_AREA)
    return out


def haze(img, a, s, split):
    """The reference's white haze: defocus, a pale veil and a slight RGB split."""
    x = blur(img, s)
    x = x * (1 - a) + 0.80 * a
    if split:
        x = x.copy()
        x[..., 0] = np.roll(x[..., 0], split, axis=1)
        x[..., 2] = np.roll(x[..., 2], -split, axis=1)
    return x


def mosaic(img, b):
    if b < 2:
        return img
    small = cv2.resize(img, (W // b, H // b), interpolation=cv2.INTER_AREA)
    return cv2.resize(small, (W, H), interpolation=cv2.INTER_NEAREST)


TILE_START = {(0, 0): 0, (0, 1): 2, (0, 2): 3, (1, 0): 5, (1, 1): 6, (1, 2): 7, (2, 0): 8, (2, 1): 10, (2, 2): 10}
TILE_ALPHA = [0.93, 0.88, 0.70, 0.50, 0.32, 0.18, 0.08]


def tiles(img, q):
    """q = frames since the tiles began: pale glowing tiles flash on a 3x3 grid and fade (timed on the reel)."""
    m = np.zeros((H, W), np.float32)
    tw, th = W // 3, H // 3
    for (r, c), s in TILE_START.items():
        i = q - s
        if 0 <= i < len(TILE_ALPHA):
            m[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = TILE_ALPHA[i]
    if m.max() > 0:
        a = np.clip(m + 0.35 * blur(m, 14), 0, 1)[..., None]
        img = img * (1 - a) + np.array([0.94, 0.94, 0.93], np.float32) * a
    return img


def seams(img, s):
    """The thin dark grid lines that the tiles leave behind for a while."""
    if s <= 0:
        return img
    img = img.copy()
    for x in (W // 3, 2 * W // 3):
        img[:, x - 1:x + 1] *= (1 - s)
    for y in (H // 3, 2 * H // 3):
        img[y - 1:y + 1, :] *= (1 - s)
    return img


WHIP_L = (150, 96, 54, 24, 8)        # horizontal blur length per frame of the whip (px)
WHIP_DX = (90, 50, 22, 8, 0)         # how far the picture still has to travel (px)
WHIP_LIFT = (0.16, 0.10, 0.05, 0.02, 0)   # the reel brightens the smeared frames


def whip(img, q):
    """The reel's motion-blur cut (Microsoft, 3.33 s): a horizontal smear settling over five frames."""
    if q >= len(WHIP_L):
        return img
    x = scale_about(img, 1.0, dx=WHIP_DX[q])
    L = WHIP_L[q]
    if L > 1:
        x = cv2.filter2D(x, -1, np.ones((1, L), np.float32) / L, borderType=cv2.BORDER_REFLECT)
    return x * (1 - WHIP_LIFT[q]) + WHIP_LIFT[q] * 0.85


def grade_warm(x):
    l = lum(x)[..., None]
    x = l + 0.86 * (x - l)
    x = x * np.array([1.05, 1.0, 0.90], np.float32)
    x = x + 0.12 * (x - 0.5) * (1 - np.abs(2 * x - 1))
    return np.clip(x * 0.94, 0, 1)


def bw_select(fv, m):
    """Black and white with the subject (matte m) kept in colour, like the reel's Jensen and Satya frames."""
    l = lum(fv)[..., None]
    bw = np.repeat(l, 3, axis=2)
    bw = bw + 0.14 * (bw - 0.5) * (1 - np.abs(2 * bw - 1))
    col = l + 0.92 * (fv - l)
    m = m[..., None]
    return bw * (1 - m) + col * m


def finish(x, i, scan):
    """Bloom, TV scanlines (scene 1) and fine grain, as in the reels. No vignette."""
    hi = np.clip((x - 0.70) / 0.30, 0, 1)
    x = x + 0.22 * blur(hi, 16)
    if scan:
        x = x.copy()
        x[0::3] *= 0.86
    g = np.random.default_rng(5000 + i).normal(0, 0.022 if scan else 0.016, (H // 2, W // 2)).astype(np.float32)
    x = x + cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.clip(x, 0, 1)


# ---------------------------------------------------------------- "nobody had won more in": the cut-out on Hamilton
# On the user's note, the Palmer edit's Zuckerberg opening (the XLIDES cut-out: palmer-luckey/edit/scripts/
# build_l11_l29.py, class Intro) on Lewis Hamilton in the user's group photo, at its 18 fps cadence
# (j = floor(q * 18 / 30), q = frames into the beat), fitted to the words:
#   j0       "nobody" (f40): a hard cut to the photo framed tight on Hamilton (x1.709)
#   j0-10    it pulls back about his face, scale = 1 + 0.709 exp(-t / 0.28 s); he and his helmet flash solid white,
#            glowing into the room, on j1, j2, j4, j5 (f42-44, f47-49)
#   j6-10    "had" (f50): the rough white paper border draws on, from his right elbow, over his head, to the hand on
#            the armrest (only over the top of him, on the user's note: HAM_BORDER_ENDS)
#   j11      "won" (f59): the hard punch-in (HAM_PUNCH_S), him large and right of centre, the room blurred and the
#            cut-out sharp; then the picture slides 264 px left (the reference's 470 of 1920), easing out (tau 0.3 s)
#   f77-78   the negative of the pulled-back picture; then "Abu Dhabi"
# The cut-out (Hamilton and his helmet) is assets/img/paddock-ham-matte.png, from scripts/ham_cutout.py. The paper
# border is the Palmer one scaled to this photo: 14 px of paper (23 px on screen, 34 px punched in; 21 and 35 there).
HAM_HEAD = (452, 640)        # Hamilton's face in the photo
# the pulled-back picture: the photo at this scale with his face here - framed a little tighter than covering the
# frame so his face and his hand on his chin stay above the words' line (baseline y 989, every caption on it, on
# the user's note) through the tight start, the pull-back and the punch-in; its bottom edge is the photo's
HAM_WIDE = (1.62, (540, 612))
HAM_PUNCH_S = 2.4            # the punch-in's scale (x1.35 on the pulled-back picture)
HAM_PUNCH = (712, 595)       # where his face lands on the punch-in: right of centre, in the upper third
HAM_SLIDE = 264              # then it slides this far left
# on the user's note (a blue line drawn on the punch-in) the paper border runs only over the top of him: from the
# hand on the armrest, up the arm, over his head, down to his right elbow - not round his body, legs or helmet.
# It is cut along the line between these two points in the photo (the hand's foot, the elbow), and draws on from
# the elbow, over his head, to the hand (the reference's direction).
HAM_BORDER_ENDS = ((110, 935), (600, 805))


class HamCut:
    def __init__(self):
        self.img = grade_warm(still("paddock-color.png"))
        self.ih, self.iw = self.img.shape[:2]
        a = np.asarray(Image.open(IMG + "paddock-ham-matte.png").convert("L")).astype(np.float32) / 255.0
        self.matte = a
        # the paper border: the outline grown ~16 px, simplified into a hand-cut polygon, its corners jittered
        bin_ = (a > 0.5).astype(np.uint8)
        grown = cv2.dilate(bin_, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29)))
        cs, _ = cv2.findContours(grown, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        poly = cv2.approxPolyDP(max(cs, key=cv2.contourArea), 9.0, True)[:, 0, :].astype(np.float32)
        poly += np.random.default_rng(7).uniform(-4.0, 4.0, poly.shape).astype(np.float32)
        outer = np.zeros_like(bin_)
        cv2.fillPoly(outer, [poly.astype(np.int32)], 1)
        ring = np.clip(cv2.GaussianBlur(outer.astype(np.float32), (0, 0), 0.8) - a, 0, 1)
        ys, xs = np.nonzero(bin_)
        yy, xx = np.mgrid[0:self.ih, 0:self.iw].astype(np.float32)
        (lx, ly), (rx, ry) = HAM_BORDER_ENDS
        above = ((yy - ly) * (rx - lx) < (ry - ly) * (xx - lx)).astype(np.float32)   # above the line hand-elbow
        self.ring = ring * cv2.GaussianBlur(above, (0, 0), 0.8)
        cx_, cy_ = xs.mean(), ys.mean()
        ang = np.degrees(np.arctan2(-(yy - cy_), xx - cx_))              # 0 = east, counter-clockwise
        a_r = math.degrees(math.atan2(-(ry - cy_), rx - cx_)) - 8.0      # from just past the elbow ...
        a_l = math.degrees(math.atan2(-(ly - cy_), lx - cx_)) + 8.0      # ... over the head to the hand
        self.sweep = (ang - a_r) % 360.0
        self.sweep_span = (a_l - a_r) % 360.0
        self.bg_blur = cv2.GaussianBlur(self.img, (0, 0), 4.6)           # 11 px on screen, punched in
        self.k0, face = HAM_WIDE                                         # the pulled-back picture
        self.A = np.array(face, np.float32)                              # his face in it (the pull-back's centre)
        self.T0 = self.A - self.k0 * np.array(HAM_HEAD, np.float32)
        self.paper = np.array([238, 234, 226], np.float32) / 255.0
        self.white = np.array([246, 246, 244], np.float32) / 255.0

    def xf(self, j):
        """photo -> frame: out = s * p + T"""
        t = j / 18.0
        if j <= 10:
            g = 1 + 0.709 * math.exp(-t / 0.28)
            return self.k0 * g, self.A + g * (self.T0 - self.A), False
        s = HAM_PUNCH_S
        hx = HAM_PUNCH[0] - HAM_SLIDE * (1 - math.exp(-(t - 11 / 18) / 0.3))
        return s, np.array([hx - s * HAM_HEAD[0], HAM_PUNCH[1] - s * HAM_HEAD[1]], np.float32), True

    def warp(self, arr, s, T, border=cv2.BORDER_REFLECT, interp=cv2.INTER_LINEAR):
        M = np.float32([[s, 0, T[0]], [0, s, T[1]]])
        return cv2.warpAffine(arr, M, (W, H), flags=interp, borderMode=border)

    def compose(self, s, T, punched, border_p=0.0, white=False):
        img = self.warp(self.img, s, T, interp=cv2.INTER_CUBIC)
        mat = self.warp(self.matte, s, T, cv2.BORDER_CONSTANT)[..., None]
        if punched:  # the room goes soft; the cut-out stays sharp
            img = self.warp(self.bg_blur, s, T) * (1 - mat) + img * mat
        out = img
        if border_p > 0:
            reveal = (self.sweep <= border_p * self.sweep_span).astype(np.float32)
            ring = self.warp(self.ring * reveal, s, T, cv2.BORDER_CONSTANT)[..., None]
            out = out * (1 - ring) + self.paper * ring
        if white:  # the white-silhouette flash, glowing into the room
            glow = cv2.GaussianBlur(mat[..., 0], (0, 0), 30)[..., None]
            out = out + (1 - out) * np.clip(glow * 0.75, 0, 1)
            out = out * (1 - mat) + self.white * mat
        return np.clip(out, 0, 1)

    def frame(self, q):
        if q >= NOBODY[1] - NOBODY[0] - 2:   # the last two frames: the negative of the pulled-back picture
            return 1.0 - self.compose(self.k0, self.T0, False, border_p=1.0)
        j = (q * 18) // 30
        s, T, punched = self.xf(j)
        p = 0.0 if j < 6 else min(1.0, (j - 5) / 5.0)
        return self.compose(s, T, punched, border_p=p, white=j in (1, 2, 4, 5))


# ---------------------------------------------------------------- scene 1
HAM_FACE_B = (540, 900)     # where Hamilton's face sits in version b's black-and-white frame (the name goes above)


class Scene1:
    def __init__(self, version, src):
        self.v, self.src = version, src
        self.cache = {}

    def get(self, key):
        if key not in self.cache:
            self.cache[key] = getattr(self, "load_" + key)()
        return self.cache[key]

    # -- sources as vertical frames, kept as uint8 to save memory
    def load_fv1(self):
        # the user's group photo in the Yas Marina paddock: from the glow tiles on (a), and the card too (b)
        return [u8(grade_warm(pcover(still("paddock-color.png"), 600)))]

    def load_fv2(self):
        return self.get("fv1")

    def load_hamcut(self):
        return HamCut()

    # -- version a's L01 (the Palmer reel's opening, the photo flashed in, Yas Marina at dusk)
    def rect_pic(self, key, t0, n, cx, z, top, x0, y0, x1, y1, look):
        """n frames of a clip cut to a rectangle's shape (its height / zoom, centred on cx), in a look."""
        out = []
        aspect = (x1 - x0) / (y1 - y0)
        for f in read(self.src(key), t0, n):
            img = f32(f)
            h, w = img.shape[:2]
            ch = h / z
            cw = ch * aspect
            sx0 = int(round(min(max(cx - cw / 2, 0), w - cw)))
            sy0 = 0 if top else int(round((h - ch) / 2))
            crop = img[sy0:sy0 + int(round(ch)), sx0:sx0 + int(round(cw))]
            out.append(u8(look(cv2.resize(crop, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA))))
        return out

    def load_open_bg(self):
        key, t0, cx, speed = OPEN_BG
        return [u8(bw(vcover(f32(f), cx))) for f in read_slow(self.src(key), OPEN[1], speed, t0)]

    def load_open_in(self):
        return [self.rect_pic(key, t0, a1 - a0, cx, z, top, x0, y0, x1, y1, bw)
                for a0, a1, key, t0, cx, z, top, x0, y0, x1, y1 in OPEN_INSETS]

    def load_open_in_b(self):
        return [self.rect_pic(key, t0, a1 - a0, cx, z, top, x0, y0, x1, y1, bw)
                for a0, a1, key, t0, cx, z, top, x0, y0, x1, y1 in OPEN_INSETS_B]

    def load_open_full(self):
        f0, key, t0, cx = OPEN_FULL
        return [u8(bw(vcover(f32(f), cx))) for f in read(self.src(key), t0, OPEN[1] - f0)]

    def load_abu(self):
        key, t0, cx = ABU_BG
        return [u8(grade_warm(vcover(f32(f), cx))) for f in read(self.src(key), t0, ABU[1] - ABU[0])]

    def load_abu_in(self):
        a0, a1, key, t0, cx, z, top, x0, y0, x1, y1 = ABU_INSET
        return self.rect_pic(key, t0, a1 - a0, cx, z, top, x0, y0, x1, y1, grade_warm)

    def open_base(self, f):
        if f >= OPEN_FULL[0]:
            return f32(self.get("open_full")[f - OPEN_FULL[0]])
        img = f32(self.get("open_bg")[f])
        if f < 4:                               # the first picture comes up out of white
            img = flash(img, (0.92, 0.7, 0.45, 0.2)[f])
        for k, (a0, a1, key, t0, cx, z, top, x0, y0, x1, y1) in enumerate(OPEN_INSETS):
            if a0 <= f < a1:
                pic = f32(self.get("open_in")[k][f - a0])
                if k == 0 and OPEN_NEG[0] <= f < OPEN_NEG[1]:
                    pic = 1.0 - pic             # the negative
                if k == len(OPEN_INSETS) - 1 and f >= a1 - 2:
                    pic = flash(pic, (0.85, 0.5)[f - (a1 - 2)])   # blows out white before the cut
                img = inset(img, pic, x0, y0, x1, y1)
        for k, (a0, a1, key, t0, cx, z, top, x0, y0, x1, y1) in enumerate(OPEN_INSETS_B):
            if a0 <= f < a1:
                pic = f32(self.get("open_in_b")[k][f - a0])
                if k == len(OPEN_INSETS_B) - 1 and f >= a1 - 2:
                    pic = flash(pic, (0.85, 0.5)[f - (a1 - 2)])
                img = inset(img, pic, x0, y0, x1, y1)
        return img

    def a_base(self, f):
        """Version a's picture at frame f, before the glitch blocks."""
        if f < OPEN[1]:
            return self.open_base(f)
        if f < NOBODY[1]:
            return self.get("hamcut").frame(f - NOBODY[0])         # the Zuckerberg cut-out on Hamilton
        if f < ABU[1]:
            q = f - ABU[0]
            img = f32(self.get("abu")[q])
            a0, a1, key, t0, cx, z, top, x0, y0, x1, y1 = ABU_INSET
            if a0 <= f < a1:
                img = inset(img, f32(self.get("abu_in")[f - a0]), x0, y0, x1, y1)
            if q < 2:
                img = flash(img, (0.7, 0.3)[q])
            img = {92: flash(img, 0.45), 93: flash(img, 0.15)}.get(f, img)
            return img
        if f < HAM[1]:
            return self.ham_frame(f - HAM[0])
        return self.l02_frame(f)

    CUTS_A = [5, 7, 14, 15, 20, 24, 27, 33, 40, 79, 103, 145, 162, 179, 184]

    def a_frame(self, f):
        img = self.a_base(f)
        if f not in GLITCH_FRAMES:
            return img
        rng = np.random.default_rng(1000 + f)
        n = int(rng.integers(1, 3)) if f < OPEN[1] else 1
        img = img.copy()
        for _ in range(n):
            w = int(rng.integers(140, 560))
            h = int(rng.integers(50, 180))
            x0 = int(rng.choice([0, int(rng.integers(0, W - w)), W - w]))
            y0 = int(rng.integers(60, H - 60 - h))
            x1, y1 = x0 + w, y0 + h
            fill = rng.choice(["other", "other", "k", "w"])
            if fill == "k":
                img[y0:y1, x0:x1] = 0.02
            elif fill == "w":
                img[y0:y1, x0:x1] = 0.95
            else:
                prev_ = max([0] + [c for c in self.CUTS_A if c <= f]) - 1
                next_ = min([c for c in self.CUTS_A if f < c < MAX[0]] + [MAX[0] - 1])   # within scene 1
                cands = [max(0, prev_), next_]
                if f < OPEN[1]:                 # in the opening, pieces of the other clips too
                    cands += [min(OPEN[1] - 1, f + 9), max(0, f - 9)]
                src = self.a_base(int(rng.choice(cands)))
                img[y0:y1, x0:x1] = src[y0:y1, x0:x1]
        return img

    def load_l02(self):
        out = []
        ends = [c[0] for c in L02_CLIPS[1:]] + [L02V5[1]]
        for (f0, key, speed, cx, how), f1 in zip(L02_CLIPS, ends):
            out += [u8(grade_warm(vcover(f32(f), cx))) for f in read_slow(self.src(key), f1 - f0, speed)]
        return out

    def l02_frame(self, f):
        img = f32(self.get("l02")[f - L02V5[0]])
        for f0, key, speed, cx, how in L02_CLIPS:
            q = f - f0
            if how == "flash" and 0 <= q < 2:
                img = flash(img, (0.5, 0.16)[q])
            if how == "whip" and 0 <= q < len(WHIP_L):
                img = whip(img, q)
        return img

    def load_ham(self):
        if self.v == "a":
            src = read(self.src("ham"), 0.0, HAM[1] - HAM[0])
            cut = read_alpha(self.src("ham_cut"))
            ys = np.arange(1080, dtype=np.float32)[:, None]
            xs = np.arange(1920, dtype=np.float32)[None, :]
            # Hamilton only: the men behind him on the left stay grey (at head height the edge sits further right)
            x_edge = np.interp(ys, [0, 330, 470, 1080], [1000, 1000, 930, 930])
            keep = np.clip((xs - x_edge) / 45, 0, 1)
            out = []
            for q, f in enumerate(src):
                a = f32(cut[min(len(cut) - 1, int(q * 25 / 30))][..., 3]) * keep
                a = cv2.GaussianBlur(a, (0, 0), 1.2)
                out.append(u8(bw_select(vcover(f32(f), 1220), vcover(a, 1220))))
            return out
        # b: the same photo in black and white (Hamilton already in colour), framed closer on him
        return [u8(place(still("paddock-bw.png"), 1.75, 462, 655, *HAM_FACE_B))]

    def ham_frame(self, q):
        hs = self.get("ham")
        if self.v == "a":
            img = scale_about(f32(hs[q]), 1.0 + 0.025 * q / (HAM[1] - HAM[0]))
            return whip(img, q)
        fx, fy = HAM_FACE_B
        img = scale_about(f32(hs[0]), 1.0 + 0.03 * q / (HAM[1] - HAM[0]), cx=fx, cy=fy)
        return whip(img, q)

    def frame(self, f):
        if self.v == "a":
            return self.a_frame(f)
        fv1 = self.get("fv1")

        def g1(i):
            return f32(fv1[min(i, len(fv1) - 1)])

        if f < CARD1[1]:
            u = (f - CARD1[0]) / (CARD1[1] - CARD1[0])
            return card(g1(f), 0.745 + 0.045 * (1 - (1 - u) ** 1.6))
        if f < HAZE1[1]:
            a, s, sp = ((0.30, 6, 3), (0.42, 12, 5))[f - HAZE1[0]]
            return haze(card(g1(f), 0.79), a, s, sp)
        if f < FULL[1]:
            q = f - TILES[0]
            img = g1(f)
            img = scale_about(img, 1.0 + 0.03 * q / (FULL[1] - TILES[0]))   # the photo drifts in slowly
            if q < 2:
                img = haze(img, 0.32, 14 - 4 * q, 4)
            elif q < 9:
                img = mosaic(img, [18, 14, 11, 8, 6, 4, 2][q - 2])
            img = tiles(img, q)
            s = 0.45 if q < 14 else max(0.0, 0.18 * (1 - (q - 14) / 28))
            return seams(img, s)
        if f < HAZE2[1]:
            a, s, sp = ((0.25, 4, 0), (0.40, 9, 3), (0.45, 14, 5), (0.36, 18, 4))[f - HAZE2[0]]
            return haze(scale_about(g1(f), 1.03), a, s, sp)
        if f < CARD2[1]:
            q = f - CARD2[0]
            fv2 = self.get("fv2")
            u = q / (CARD2[1] - CARD2[0])
            img = card(f32(fv2[min(q, len(fv2) - 1)]), 0.76 + 0.04 * (1 - (1 - u) ** 1.6))
            if q < 3:
                img = blur(img, (6, 3, 1.5)[q])
            return img
        if f < HAM[1]:
            return self.ham_frame(f - HAM[0])
        return self.l02_frame(f)


# ---------------------------------------------------------------- scene 2
SW = W // 3                 # the three broad frames, 360 px each


def track(frames, c0, box):
    """Max's face through a run of frames: template matching on half-size grey frames, the template refreshed as
    it goes so a slow zoom or turn does not lose it. Returns smoothed face centres in source pixels."""
    g = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in frames]
    g = [cv2.resize(x, (x.shape[1] // 2, x.shape[0] // 2), interpolation=cv2.INTER_AREA) for x in g]
    cx, cy = c0[0] / 2, c0[1] / 2
    bw, bh = box[0] // 2, box[1] // 2
    tpl = g[0][int(cy - bh / 2):int(cy + bh / 2), int(cx - bw / 2):int(cx + bw / 2)].astype(np.float32)
    out = [(cx, cy)]
    R = 40
    for x in g[1:]:
        x0, y0 = int(max(0, cx - bw / 2 - R)), int(max(0, cy - bh / 2 - R))
        win = x[y0:int(cy + bh / 2 + R), x0:int(cx + bw / 2 + R)].astype(np.float32)
        r = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED)
        _, _, _, (mx, my) = cv2.minMaxLoc(r)
        cx, cy = x0 + mx + bw / 2, y0 + my + bh / 2
        new = x[int(cy - bh / 2):int(cy + bh / 2), int(cx - bw / 2):int(cx + bw / 2)].astype(np.float32)
        if new.shape == tpl.shape:
            tpl = 0.7 * tpl + 0.3 * new
        out.append((cx, cy))
    c = np.array(out, np.float32) * 2
    k = np.ones(5, np.float32) / 5                       # smooth the path, keep its ends
    pad = np.pad(c, ((2, 2), (0, 0)), mode="edge")
    return np.stack([np.convolve(pad[:, j], k, "valid") for j in range(2)], axis=1)


class Scene2:
    def __init__(self, src):
        self.src = src
        self.cut = None
        self.strips = None

    def load(self):
        self.cut = read_alpha(self.src("max_cut"))                  # 36 frames at 25 fps
        self.strips = []
        for k, sp in enumerate(STRIP_SRC):
            fs = read(self.src(sp["key"]), sp["t0"], MAX[1] - STRIPS[k])
            path = track(fs, sp["c"], sp["box"])
            sc = sp["s"]
            st = []
            for f, (cx, cy) in zip(fs, path):
                ty = 0.0 if sp["fy"] is None else sp["fy"] - cy * sc
                M = np.float32([[sc, 0, SW / 2 - (cx + sp["dx"]) * sc], [0, sc, ty]])
                img = cv2.warpAffine(f32(f), M, (SW, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
                # where the picture runs out (low, beside his shoulders), fade it into the dark instead of smearing
                ok = cv2.warpAffine(np.ones(f.shape[:2], np.float32), M, (SW, H), flags=cv2.INTER_LINEAR,
                                    borderMode=cv2.BORDER_CONSTANT)
                ok = ok * cv2.GaussianBlur(ok, (0, 0), sigmaX=0.5, sigmaY=60)
                st.append(u8(img * ok[..., None] * sp.get("dim", 1.0)))
            self.strips.append(st)

    def frame(self, f):
        if self.cut is None:
            self.load()
        img = np.empty((H, W, 3), np.float32)
        img[:] = np.array([0.02, 0.02, 0.028], np.float32)
        for k, a in enumerate(STRIPS):
            if f < a:
                continue
            q = f - a
            s = f32(self.strips[k][q])
            l = lum(s)[..., None]
            s = np.clip((l + 0.9 * (s - l)) * 0.92, 0, 1)
            if q == 0:  # the arrival: one smeared frame (vertical motion blur, shifted up, brighter)
                s = np.roll(cv2.GaussianBlur(s, (1, 0), sigmaX=0.1, sigmaY=34), -48, axis=0) * 1.2
            img[:, k * SW:(k + 1) * SW] = np.clip(s, 0, 1)
        # Max, slowed to 0.6x (neighbouring frames blended: he barely moves), standing on the bottom edge
        t = (f - MAX[0]) * 0.6 * 25 / FPS
        i0 = min(len(self.cut) - 1, int(t))
        i1 = min(len(self.cut) - 1, i0 + 1)
        fr = t - int(t)
        c0, c1 = f32(self.cut[i0]), f32(self.cut[i1])
        a0, a1 = c0[..., 3:4], c1[..., 3:4]
        al = a0 * (1 - fr) + a1 * fr
        rgb = (c0[..., :3] * a0 * (1 - fr) + c1[..., :3] * a1 * fr) / np.maximum(al, 1e-4)
        k = CUT_K
        M = np.float32([[k, 0, 540 - 955 * k], [0, k, 1920 - 1080 * k]])
        prem = np.concatenate([rgb * al, al], axis=2)
        prem = cv2.warpAffine(prem, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        al = prem[..., 3:4]
        return img * (1 - al) + prem[..., :3] * 0.95


# ---------------------------------------------------------------- output
def frames(version, src, which):
    s1, s2 = Scene1(version, src), Scene2(src)
    for i in which:
        img = s1.frame(i) if i < MAX[0] else s2.frame(i)
        yield i, u8(finish(img, i, scan=i < MAX[0]))


def encode(version, src, out_path):
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", str(FPS),
         "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264",
         "-preset", "slow", "-crf", "17", "-tune", "film", "-g", "30", "-colorspace", "bt709",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out_path],
        stdin=subprocess.PIPE)
    for i, x in frames(version, src, range(N)):
        enc.stdin.write(x.tobytes())
        if i % 30 == 0:
            print(version, "frame", i, flush=True)
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit("ffmpeg failed")
    print("wrote", out_path, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--version", default="both", choices=["a", "b", "both"])
    ap.add_argument("--png", help="write stills of --frames here instead of encoding")
    ap.add_argument("--frames", default="")
    args = ap.parse_args()

    def src(key):
        return os.path.join(args.src, SRC[key])

    for v in (["a", "b"] if args.version == "both" else [args.version]):
        if args.png:
            os.makedirs(args.png, exist_ok=True)
            which = [int(x) for x in args.frames.split(",") if x.strip()]
            for i, x in frames(v, src, which):
                Image.fromarray(x).save(os.path.join(args.png, f"{v}_{i:03d}.png"))
            print("stills", v, which, flush=True)
        else:
            encode(v, src, f"assets/video/open-{v}.mp4")


if __name__ == "__main__":
    main()
