#!/usr/bin/env python3
"""L11-L29 footage (v3): "At 21, Zuckerberg buys the whole thing..." to "...military headsets with him."

Section frame k (0..1392) = program frame 970 + k (30 fps), program 32.3333-78.7667 s. Writes assets/video/l11-l29.mp4.
Program time is VO time up to 66.60 s ("He goes toe to toe with"). There Palmer says it himself, from his interview
clip (orgn.media): "Northrop Grumman, Lockheed Martin, and Boeing" then a jump cut to "We beat all of them", 113 frames
(66.60-70.3667). The VO resumes at its 71.40 s, so every VO time from 71.40 on plays 31 frames (1.0333 s) earlier.
The tables below are in VO seconds; fr() maps them to program frames.

The user's rules for this pass (notes/REFERENCE-ANALYSIS.md):
  - the B-roll and everything behind the words follow the XLIDES reel (https://www.instagram.com/reel/DgaMJS5TfRB/);
    the MuhammadAli reel is only the typography (compositions/l11-l29.html, scripts/l11_captions.py);
  - videos only; the one picture is the user's own Zuckerberg image, in the XLIDES opening animation;
  - no money B-roll; no zoom/pan pushes and no zoom-blur whips on footage; no equal-length montages;
  - no vignette or dark oval anywhere;
  - textures and overlays from the user's drives: the halftone screen ("halftone textures"), light leaks and the
    line-art overlay ("Overlays repo"), grain.

Usage (from palmer-luckey/edit):
  python3 scripts/build_l11_l29.py --raw <Palmer footage dir> --cine <cinematic clips dir> --halftone <halftone dir>
      --extra <dir with the user's clips: lotr_anduril.mp4, lotr_fotr.mkv, primes.mp4, thiel.mp4> --work <scratch dir>
"""
import argparse
import math
import os
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS, W, H = 30, 1920, 1080
VO0 = 970
INSERT_AT, INSERT_F = 66.60, 113       # Palmer's own words replace the VO's from here (program = VO before this)
RESUME_VO = 71.40                      # ... and the VO resumes at this VO time ("Peter Thiel's")
SHIFT_F = round(RESUME_VO * FPS) - (round(INSERT_AT * FPS) + INSERT_F)   # 31 frames earlier from there on
N = round(79.8 * FPS) - SHIFT_F - VO0  # 1393
CLI = ["node", "/root/.claude/skills/hyperframes/scripts/plugin-cli.mjs"]
FONT = "assets/fonts/Inter-Variable.ttf"


def fr(t):
    """VO seconds (program seconds inside the insert) -> section frame."""
    k = int(round(t * FPS)) - VO0
    return k - SHIFT_F if t >= RESUME_VO - 1e-6 else k


CINE = {  # the cinematic clips from the user's Jamie Dimon / Larry Fink drives
    "blackhole": "c_618__0-8s_.mp4",
    "eye": "b_eye.mp4",
    "inkcity": "c_Pinterest_video__1000291767256049165__0-13.7s_.mp4",
    "luxe": "c_Pinterest_video__886012926708127009__0-10s_.mp4",
    "leak": "b_Pinterest_video__890094313847377302__0-1.267s_.mp4",
    "lineart": "b_Pinterest_video__1063764374498517465__0-4s_.mp4",
    "supercar": "c____Create_Opportunities__Not_Excuses__Online_Income___Success_Mindset__0-13.7s_..mp4",
}
EXTRA = {  # the clips the user sent for v3 (in --extra)
    "lotr_anduril": "lotr_anduril.mp4",   # "Aragorn receives Anduril, forged from the shards of Narsil" (720p, 2.39:1)
    "lotr_fotr": "lotr_fotr.mkv",         # The Fellowship of the Ring 4K trailer (HDR10, 2.39:1)
    "primes": "primes.mp4",               # Palmer at Vigilance Elite, edited by orgn.media (its own logos and words)
    "thiel": "thiel.mp4",                 # Peter Thiel asked about the Antichrist (4:3, burned subtitles)
}
HDR = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"

# crops (x, y, w, h) in source pixels, all 16:9
CIRC = (0, 0, 1760, 990)              # The Circuit: the Bloomberg bug sits at x 1780-1812
WSJ = (40, 160, 1600, 900)            # WSJ: bug top right, "ANDURIL" credit top left
KICK = (280, 165, 1100, 619)          # WSJ's 2012 Kickstarter interview: no title, no lower third
M60_LOW = (0, 200, 1560, 878)         # 60 Minutes wide shot: keep the left edge, lose the bug by height
SOCIAL = (242, 136, 1436, 808)        # The Social Network clip: inside the letterbox, clear of its logo
CAVE = (493, 277, 2855, 1606)         # Iron Man cave (4K, 2.39:1): inside the letterbox
LAB = (100, 40, 1600, 900)            # Jake Paul vlog: clear of its burned subtitles and corner mark
THIEL = (760, 290, 980, 551)          # Thiel on stage: his face only (the raised hand is out of frame)
SQ_LOW = (0, 100, 1080, 608)          # the square phone video, framed on Palmer
SQ_SKY = (0, 280, 1080, 608)          # ... on the eVTOL in the sky
BENCH = (370, 0, 1330, 748)           # WSJ, young Palmer at the workbench: clear of KICKSTARTER, WSJ and his lower third
ANDR = (167, 94, 946, 532)            # the Anduril scene: inside its 2.39:1 letterbox
FOTR = (492, 277, 2855, 1606)         # the 4K trailer: inside its 2.39:1 letterbox
THIEL_POD = (40, 45, 900, 506)        # Thiel's podcast (4:3): above its burned subtitles, clear of a corner mark

# (VO start, VO end, kind, source, in-point, options). Kinds: intro | intro_neg | black | clip | burst | card_exit.
# Options: crop, transpose, bw (black-and-white), dim, sil (white-silhouette flash on the first two frames),
# grow (opens as a small card on black and grows to full frame).
SHOTS = [
    # L11 "At 21, Zuckerberg buys the whole thing for $2 billion"
    (32.3333, 34.6667, "intro", None, 0, {}),            # the XLIDES opening with the user's Zuckerberg image
    (34.6667, 34.7333, "intro_neg", None, 0, {}),        # its negative, then the negative zoom into the head
    (34.7333, 35.0000, "black", None, 0, {}),            # "for"
    (35.0000, 35.8000, "clip", "socialnet", 45.25, dict(crop=SOCIAL)),   # The Social Network: Zuckerberg
    (35.8000, 36.8333, "clip", "zuck_fired", 326.60, {}),                # "dollars": Palmer laughing, clapping (5:27)
    # L12 "That's where the story was supposed to end."
    (36.8333, 37.3000, "clip", "wsj", 91.73, dict(crop=KICK)),           # young Palmer, Oculus founder, 2012
    (37.3000, 37.4333, "card_exit", "wsj", 92.20, dict(crop=KICK)),      # shrinks into a card, leaves upward
    (37.4333, 39.0000, "black", None, 0, {}),            # "was supposed to" ... "end"
    # L13 "Twenty-four, rich, a couple of Lambos, never work again." (cuts on the spoken words)
    (39.0000, 39.9000, "clip", "wsj", 92.95, dict(crop=BENCH)),          # "24": young Palmer at his workbench
    (39.9000, 40.5000, "clip", "circuit", 398.0, dict(crop=CIRC, dim=0.62)),       # "rich": his house, the aquarium wall
    (40.5000, 41.7667, "clip", "cine:supercar", 259 / 30 - 0.001, {}),   # "a couple of Lambos": a dark supercar, the
    #   clip's own black frame on "Lambos" (its frame 273 = section 259), a Bugatti turning, black, a Bugatti head on
    (41.7667, 42.2333, "clip", "circuit", 218.20, dict(crop=CIRC, dim=0.85)),      # "never work": Palmer waving, red car
    (42.2333, 42.9667, "clip", "circuit", 1445.0, dict(crop=CIRC, dim=0.9)),       # "again": his patrol boat, the harbour
    # L14 "But instead of retiring to a beach,"
    (42.9667, 43.5333, "black", None, 0, {}),            # "But instead of"
    (43.5333, 43.9333, "clip", "circuit", 303.0, dict(crop=CIRC)),       # palms at sunset
    (43.9333, 44.8667, "clip", "circuit", 371.0, dict(crop=CIRC, dim=0.7)),       # his beach house
    # L15 "Palmer takes his flip-flops into the Pentagon and starts building weapons."
    (44.8667, 45.6333, "clip", "bluechip", 5.0, dict(sil=True)),         # Palmer (label: Palmer Luckey)
    (45.6333, 46.1000, "clip", "bluechip", 25.0, {}),                    # Palmer on the factory floor
    (46.1000, 46.9667, "clip", "anduril_16", 8.6, {}),                   # hangar doors open: Fury under the flag
    (46.9667, 47.4333, "clip", "bluechip", 60.0, {}),                    # building
    (47.4333, 47.9333, "clip", "fight_unfair", 16.70, {}),               # rocket motor static fire
    (47.9333, 48.8667, "burst", None, 0, dict(items=[                   # "weapons." (varied lengths)
        ("fight_unfair", 2.40, 5, None), ("secretlab", 101.6, 4, (200, 40, 1440, 810)), ("montage2", 28.6, 6, None),
        ("montage2", 29.95, 3, None), ("fight_unfair", 20.8, 7, None), ("montage2", 30.25, 3, None)])),
    # L16 "He names the company Anduril," (the user's Lord of the Rings clips from "Anduril")
    (48.8667, 49.8667, "clip", "jakepaul", 374.5, dict(grow=True)),      # Palmer tells Jake Paul the name
    (49.8667, 50.6000, "clip", "x:lotr_anduril", 142.90, dict(crop=ANDR)),         # "Anduril": Elrond unveils the sword
    # L17 "after the sword from Lord of the Rings that was broken and forged again."
    (50.6000, 51.3667, "clip", "ironman_cave", 2.0, dict(crop=CAVE)),    # "after the sword": Tony Stark (kept)
    (51.3667, 52.2667, "clip", "x:lotr_fotr", 29.15, dict(crop=FOTR, hdr=True)),  # "from Lord of the Rings": the Ring
    (52.2667, 52.9000, "clip", "x:lotr_fotr", 74.40, dict(crop=FOTR, hdr=True)),  # "that was broken": Gandalf strikes
    (52.9000, 53.5333, "clip", "x:lotr_anduril", 160.60, dict(crop=ANDR)),         # "and forged": the reforged blade
    (53.5333, 53.9667, "clip", "x:lotr_anduril", 164.55, dict(crop=ANDR)),         # "again": Aragorn draws Anduril
    # L18 "Built drones that hunt on their own."
    (53.9667, 54.6333, "clip", "bolt", 50.4, {}),                        # Bolt hovering
    (54.6333, 55.3000, "clip", "bolt", 54.8, {}),                        # low over the hills
    (55.3000, 55.8667, "clip", "bolt", 112.1, dict(dim=0.75)),                       # autonomous strike, close
    (55.8667, 56.3000, "clip", "montage2", 8.0, {}),                     # the swarm over the valley
    # L19 "Towers that never sleep."
    (56.3000, 56.9667, "clip", "montage2", 1.3, {}),                     # Sentry on its peak at sunset
    (56.9667, 57.4000, "clip", "cine:eye", 17.6, {}),                    # an eye, wide open
    (57.4000, 57.9333, "clip", "wsj", 128.55, dict(crop=WSJ, dim=0.55)),           # Sentry against the sun
    # L20 "Fighter jets with no pilots."
    (57.9333, 58.4667, "clip", "ooffaxis", 20.0, dict(transpose=2)),     # vapour cone
    (58.4667, 58.9333, "clip", "ooffaxis", 11.0, dict(transpose=2)),     # a silhouette on red
    (58.9333, 60.0667, "clip", "jakepaul", 25.6, {}),                    # Fury, no pilot, in flight
    # L21 "And one brain running all of it."
    (60.0667, 60.5667, "black", None, 0, {}),            # "And one"
    (60.5667, 61.3000, "clip", "furyssv", 4.0, {}),                      # a network of points
    (61.3000, 62.3333, "clip", "jakepaul", 66.0, {}),                    # Palmer explains Lattice ("one brain")
    # L22 "Silicon Valley hated it,"
    (62.3333, 63.0333, "clip", "cine:inkcity", 4.6, dict(dim=0.75)),     # the city in ink
    (63.0333, 63.9333, "clip", "circuit", 339.45, dict(crop=(0, 90, 1760, 990))),  # Palmer
    # L23 "but Palmer didn't care."
    (63.9333, 64.4667, "clip", "zuck_fired", 215.0, {}),
    (64.4667, 65.4000, "clip", "min60_putin", 639.0, dict(crop=(130, 0, 1580, 889))),  # the shrug
    # L24 "He goes toe to toe with" (VO) ...
    (65.4000, 66.6000, "clip", "circuit", 1369.0, dict(crop=CIRC)),
    # ... then Palmer himself (program seconds, his audio is in index.html): "Northrop Grumman, Lockheed Martin, and
    # Boeing" (the clip's own logos come in as he names them), a jump cut to "We beat all of them" (its own words build
    # on screen, then its negative flash and black). In-points are on its media clock (its video starts at 0.1 s), the
    # same clock as its sound in index.html. Its "we were competing against" is still fading on the first 5 frames:
    # patched from the 7th. Its letterbox grows to 34 px, then 75 px: held out by static crops (no moves).
    (66.6000, 69.3000, "clip", "x:primes", 34 / 30 - 0.001, dict(crop=(60, 34, 1796, 1010), patch=(1040, 250, 790, 520, 5, 6))),
    (69.3000, 70.3667, "clip", "x:primes", 218 / 30 - 0.001, dict(crop=(133, 75, 1650, 928))),
    # L26 "Peter Thiel's Founders Fund backed the company" (VO from 71.40)
    (71.4000, 72.2000, "clip", "x:thiel", 33.60, dict(crop=THIEL_POD, sil=True)),  # label: Peter Thiel
    (72.2000, 72.9000, "clip", "edit2", 17.62, {}),                       # the campus from the air
    (72.9000, 73.5667, "clip", "wsj", 22.3, dict(crop=WSJ)),             # Anduril HQ
    # L27 "and military contracts started rolling in."
    (73.5667, 74.2333, "clip", "fight_unfair", 17.90, {}),               # a marine on the rope
    (74.2333, 74.8667, "clip", "fight_unfair", 18.50, dict(dim=0.75)),               # CH-53K sling load
    (74.8667, 75.5333, "clip", "fact", 0.5, {}),                         # Arsenal-1
    (75.5333, 76.3333, "clip", "fight_unfair", 19.85, dict(dim=0.75)),               # an armoured vehicle rolling
    # L28 "And Zuckerberg?"
    (76.3333, 77.4667, "clip", "socialnet", 113.6, dict(crop=SOCIAL)),
    # L29 "He came back to build military headsets with him."
    (77.4667, 78.3000, "clip", "jakepaul", 498.6, dict(dim=0.85)),
    (78.3000, 78.7667, "clip", "ted", 328.4, {}),                        # EagleEye on a helmet
    (78.7667, 79.3333, "clip", "ted", 329.1, {}),                        # the soldier wearing it
    (79.3333, 79.8000, "clip", "nightvision", 27.3, {}),                 # its thermal view
]

# XLIDES devices, at VO seconds
NEGATIVE = [(41.7667, 1), (52.2667, 2), (57.9333, 1), (63.0333, 1), (76.3333, 1)]
GLITCH = [40.5000, 50.6000, 73.5667]                # one frame: an inverted cyan box over a patch (MuhammadAli f29)
RACK_IN = [36.8333, 62.3333, 77.4667]               # rack focus: the shot opens defocused and pulls in over 3 frames
RACK_OUT = [62.3333]                                # ... and the shot before it defocuses over its last 3 frames
LEAK = [35.8000, 50.6000, 73.5667]                  # light leak (screen)
LINEART = (60.5667, 62.3333)                        # line-art overlay (screen) over "one brain running all of it"


# ---------------------------------------------------------------- reading
EXTRA_DIR = None


def src_path(raw, cine, key):
    if key.startswith("cine:"):
        return os.path.join(cine, CINE[key[5:]])
    if key.startswith("x:"):
        return os.path.join(EXTRA_DIR, EXTRA[key[2:]])
    return os.path.join(raw, key + ".mp4")


def read_frames(path, t0, n, crop=None, size=(W, H), transpose=None, hdr=False):
    vf = ([HDR] if hdr else []) + ["fps=30"]
    if transpose is not None:
        vf.append(f"transpose={transpose}")
    if crop:
        x, y, w, h = crop
        vf.append(f"crop={w}:{h}:{x}:{y}")
    vf.append(f"scale={size[0]}:{size[1]}:flags=lanczos,setsar=1")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", path, "-an", "-vf", ",".join(vf),
                          "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    fs = np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0], 3)
    if len(fs) < n:  # the source ran out: hold its last frame
        fs = np.concatenate([fs, np.repeat(fs[-1:], n - len(fs), axis=0)]) if len(fs) else np.zeros((n, size[1], size[0], 3), np.uint8)
    return fs[:n]


# ---------------------------------------------------------------- the look
def grade(f, bw=False, dim=1.0):
    """A touch desaturated (black-and-white when asked), a gentle S-curve. No vignette."""
    x = f.astype(np.float32) / 255.0
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    x = np.repeat(lum, 3, axis=2) if bw else lum + 0.88 * (x - lum)
    x = x + 0.10 * (x - 0.5) * (1 - np.abs(2 * x - 1))
    return np.clip(x * dim * 255, 0, 255).astype(np.uint8)


def black_frame():
    return np.full((H, W, 3), 4, np.uint8)


def negative(f):
    x = 255 - f.astype(np.float32)
    return np.clip(x * np.array([0.86, 1.0, 1.06]) + np.array([0, 6, 10]), 0, 255).astype(np.uint8)


def blur(f, s):
    return cv2.GaussianBlur(f, (0, 0), s) if s > 0.3 else f


class Finish:
    """The halftone screen from the user's "halftone textures" folder, in overlay, and fine grain, on every frame."""

    def __init__(self, halftone_dir, strength=0.16):
        im = Image.open(os.path.join(halftone_dir, "Copy of Halftone 6.jpg")).convert("L")
        im = im.crop((0, 0, int(W * 3.1), int(H * 3.1))).resize((W, H), Image.LANCZOS)  # ~3.4 px dot pitch
        t = np.asarray(im).astype(np.float32) / 255.0
        self.tex = (0.5 + (t - t.mean()) * strength * 2)[..., None]

    def __call__(self, f, i):
        x = f.astype(np.float32) / 255.0
        t = self.tex
        x = np.where(x < 0.5, 2 * x * t, 1 - 2 * (1 - x) * (1 - t))
        g = np.random.default_rng(10000 + i).normal(0, 0.014, (H // 2, W // 2)).astype(np.float32)
        x = x + cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        return np.clip(x * 255, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the opening
class Intro:
    """The XLIDES opening (its 0-2.33 s, measured frame by frame) with the user's Zuckerberg image.

    At the reference's 18 fps cadence: j = floor(t * 18).
      j0        the picture, framed tight
      j1-5      it pulls back; the man and his chair flash solid white on j1, j2, j4, j5; the name label types in
      j0-24     the pull-back: scale(t) = base * (1 + 0.709 exp(-t / 0.28 s)) about the frame centre
      j17-23    the rough white paper border draws on, from the chair's lower right, over the head, to the left
      j25       hard punch-in (x1.645): the man large and right of centre, the room blurred, the cut-out sharp
      j25-40    the picture slides 470 px left, easing out (tau 0.3 s), the label with it
      j41       the negative of the pulled-back picture; j42 a negative zoom-blur into the head
    """

    def __init__(self, src_png, matte_png):
        self.img = np.asarray(Image.open(src_png).convert("RGB")).astype(np.float32)
        self.ih, self.iw = self.img.shape[:2]
        a = np.asarray(Image.open(matte_png).convert("RGBA"))[..., 3].astype(np.float32) / 255.0
        # the chair back joins the man in the cut-out, as the reference's throne shape
        chair = np.zeros_like(a)
        cv2.rectangle(chair, (362, 440), (1112, self.ih), 1.0, -1)
        cv2.rectangle(chair, (382, 420), (1092, 460), 1.0, -1)
        cv2.circle(chair, (382, 440), 20, 1.0, -1)
        cv2.circle(chair, (1092, 440), 20, 1.0, -1)
        self.matte = np.clip(np.maximum(a, cv2.GaussianBlur(chair, (0, 0), 2)), 0, 1)
        # the paper border: the outline, simplified into a hand-cut polygon, grown ~18 px, its vertices jittered
        bin_ = (self.matte > 0.5).astype(np.uint8)
        grown = cv2.dilate(bin_, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (37, 37)))
        cs, _ = cv2.findContours(grown, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)
        poly = cv2.approxPolyDP(c, 11.0, True)[:, 0, :].astype(np.float32)  # scissor-cut straight runs
        rng = np.random.default_rng(7)
        poly += rng.uniform(-5.0, 5.0, poly.shape).astype(np.float32)
        outer = np.zeros_like(bin_)
        cv2.fillPoly(outer, [poly.astype(np.int32)], 1)
        self.outer = cv2.GaussianBlur(outer.astype(np.float32), (0, 0), 0.8)
        self.ring = np.clip(self.outer - self.matte, 0, 1)
        ys, xs = np.nonzero(bin_)
        self.cx, self.cy = xs.mean(), ys.mean()
        yy, xx = np.mgrid[0:self.ih, 0:self.iw].astype(np.float32)
        ang = np.degrees(np.arctan2(-(yy - self.cy), xx - self.cx))  # 0 = east, counter-clockwise
        self.sweep = (ang - (-60.0)) % 360.0                        # starts at the lower right
        self.bg_blur = cv2.GaussianBlur(self.img, (0, 0), 6.0)
        self.base = max(W / self.iw, H / self.ih)                   # cover the frame
        self.paper = np.array([238, 234, 226], np.float32)
        n = np.random.default_rng(3).random((H // 8, W // 4)).astype(np.float32)
        n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 9), (W * 2, H), interpolation=cv2.INTER_CUBIC)
        self.fog = (n - n.min()) / (n.max() - n.min())

    def xf(self, j):
        """image -> frame (out = s * p + T)"""
        t = j / 18.0
        if j <= 24:
            s = self.base * (1 + 0.709 * math.exp(-t / 0.28))
            return s, (W / 2 - s * self.iw / 2, H / 2 - s * self.ih / 2), False
        s = self.base * 1.655
        tx = 1265 - s * 690.0 - 470 * (1 - math.exp(-(t - 25 / 18) / 0.3))
        return s, (tx, 332 - s * 300.0), True

    def warp(self, arr, s, T, border=cv2.BORDER_REFLECT):
        M = np.float32([[s, 0, T[0]], [0, s, T[1]]])
        return cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=border)

    def frame(self, j):
        if j >= 41:  # the negative of the pulled-back picture (j41) and the negative zoom into the head (j42)
            s0, T0, _ = self.xf(24)
            base = self.compose(24, s0, T0, False, border_p=1.0)
            if j == 41:
                return negative(base)
            acc = np.zeros((H, W, 3), np.float32)
            hx, hy = s0 * 690 + T0[0], s0 * 280 + T0[1]
            for q in range(8):
                z = 2.0 + 0.16 * q
                M = np.float32([[z, 0, hx * (1 - z)], [0, z, hy * (1 - z)]])
                acc += cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            return negative(np.clip(acc / 8, 0, 255).astype(np.uint8))
        s, T, punched = self.xf(j)
        p = 0.0 if j < 17 else min(1.0, (j - 16) / 7.0)
        return self.compose(j, s, T, punched, border_p=p, white=j in (1, 2, 4, 5))

    def compose(self, j, s, T, punched, border_p=0.0, white=False):
        img = self.warp(self.img, s, T)
        mat = self.warp(self.matte, s, T, cv2.BORDER_CONSTANT)[..., None]
        if punched:  # the room goes soft; the cut-out stays sharp
            img = self.warp(self.bg_blur, s, T) * (1 - mat) + img * mat
        out = self.smoke(img, j, mat)
        if border_p > 0:
            reveal = (self.sweep <= border_p * 360.0).astype(np.float32)
            ring = self.warp(self.ring * reveal, s, T, cv2.BORDER_CONSTANT)[..., None]
            out = out * (1 - ring) + self.paper * ring
        if white:  # the white-silhouette flash, glowing into the room
            glow = cv2.GaussianBlur(mat[..., 0], (0, 0), 28)[..., None]
            out = out + (255 - out) * np.clip(glow * 0.75, 0, 1)
            out = out * (1 - mat) + np.array([246, 246, 244], np.float32) * mat
        out = self.label(out, j, s, T, punched)
        return np.clip(out, 0, 255).astype(np.uint8)

    def smoke(self, out, j, mat):
        """Low smoke drifting along the floor of the room, as in the reference's portrait (behind the cut-out)."""
        x0 = int(j * 6) % W
        fog = self.fog[:, x0:x0 + W]
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        xx = np.abs(np.linspace(-1, 1, W, dtype=np.float32))[None, :]
        band = np.clip((yy - 0.55) / 0.45, 0, 1) * np.clip((xx - 0.15) / 0.6, 0, 1)
        a = (np.clip((fog - 0.45) * 2.2, 0, 1) * band * 0.55)[..., None] * (1 - mat)
        return out * (1 - a) + 205 * a

    def label(self, out, j, s, T, punched):
        """'Mark Zuckerberg' on a pale box, 'CEO, Facebook' on a second box under it, typing in from j1."""
        if j < 1:
            return out
        name, role = "Mark Zuckerberg", "CEO of Facebook"
        typed = {1: 4, 2: 7, 3: 10, 4: 12, 5: 14}.get(j, len(name))
        typed2 = {1: 4, 2: 6, 3: 8, 4: 10, 5: 12}.get(j, len(role))
        if not punched:  # rides with the picture
            k = s / 1.407
            x0, y0 = s * 260 + T[0], s * 470 + T[1]
        else:            # re-laid at the lower left after the punch-in, sliding with the pan (kept at its
            k = 1.0      # pulled-back size so it clears the words on the right)
            x0, y0 = 260 - 470 * (1 - math.exp(-(j / 18.0 - 25 / 18) / 0.3)), 705
        return draw_label(out, x0, y0, k, name[:typed], role[:typed2])


def draw_label(out, x0, y0, k, name, role):
    """The XLIDES label: black tight grotesk on pale boxes, a name box over a smaller role box."""
    f1 = ImageFont.truetype(FONT, max(8, int(70 * k)))
    f2 = ImageFont.truetype(FONT, max(6, int(36 * k)))
    for f, w in ((f1, 500), (f2, 450)):
        try:
            f.set_variation_by_axes([32, w])
        except Exception:
            pass
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    track = -0.045

    def text_w(f, txt):
        return sum(f.getlength(c) for c in txt) + track * f.size * max(0, len(txt) - 1)

    def draw(f, txt, x, y):
        for c in txt:
            d.text((x, y), c, font=f, fill=(18, 18, 18, 255))
            x += f.getlength(c) + track * f.size

    pad = 10 * k
    h1, h2 = 88 * k, 42 * k
    if name:
        d.rectangle([x0, y0, x0 + text_w(f1, name) + 2 * pad, y0 + h1], fill=(226, 226, 224, 255))
        draw(f1, name, x0 + pad, y0 + h1 * 0.5 - f1.size * 0.62)
    if role:
        d.rectangle([x0, y0 + h1, x0 + text_w(f2, role) + 1.2 * pad, y0 + h1 + h2], fill=(226, 226, 224, 255))
        draw(f2, role, x0 + pad * 0.6, y0 + h1 + h2 * 0.5 - f2.size * 0.62)
    a = np.asarray(lay).astype(np.float32)
    al = a[..., 3:4] / 255.0
    return out * (1 - al) + a[..., :3] * al


# ---------------------------------------------------------------- white-silhouette flash on a video shot
def silhouette_frames(frames, key, work):
    """The XLIDES flash: the person solid white, glowing into the room, on the shot's first two frames."""
    out = []
    for i, f in enumerate(frames[:2]):
        p = os.path.join(work, f"sil_{key}_{i}.png")
        q = os.path.join(work, f"sil_{key}_{i}_cut.png")
        Image.fromarray(f).save(p)
        if not os.path.exists(q):
            subprocess.run(CLI + ["remove-background", p, "-o", q, "--quality", "best"], check=True,
                           capture_output=True)
        m = np.asarray(Image.open(q).convert("RGBA"))[..., 3].astype(np.float32)[..., None] / 255.0
        x = f.astype(np.float32)
        glow = cv2.GaussianBlur(m[..., 0], (0, 0), 28)[..., None]
        x = x + (255 - x) * np.clip(glow * 0.75, 0, 1)
        x = x * (1 - m) + np.array([246, 246, 244], np.float32) * m
        out.append(np.clip(x, 0, 255).astype(np.uint8))
    return out


def zuck_cutout(work):
    zcut = os.path.join(work, "zuck_cut.png")
    if not os.path.exists(zcut):
        subprocess.run(CLI + ["remove-background", "assets/img/l11-zuck-source.png", "-o", zcut, "--quality", "best"],
                       check=True, capture_output=True)
    return zcut


# ---------------------------------------------------------------- build
def build(raw, cine, halftone, work, out, only=None):
    """Build every shot, or (only = shot start times) re-render just those shots into the cached frames."""
    os.makedirs(work, exist_ok=True)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if only:
        frames = np.load(os.path.join(work, "l11_frames.npy"), mmap_mode="r+")
        assert frames.shape == (N, H, W, 3), frames.shape
    else:
        frames = np.lib.format.open_memmap(os.path.join(work, "l11_frames.npy"), mode="w+", dtype=np.uint8,
                                           shape=(N, H, W, 3))
    filled = np.zeros(N, bool)
    intro = Intro("assets/img/l11-zuck-source.png", zuck_cutout(work))
    for (t0, t1, kind, key, sin, opt) in SHOTS:
        if only and not any(abs(t0 - o) < 1e-3 for o in only):
            continue
        a, b = fr(t0), fr(t1)
        n = b - a
        if kind == "intro":
            cache = {}
            for k in range(a, b):
                j = int(math.floor((k - a) * 18 / 30 + 1e-6))
                if j not in cache:
                    cache[j] = intro.frame(j)
                frames[k] = cache[j]
        elif kind == "intro_neg":
            for k, j in zip(range(a, b), (41, 42)):
                frames[k] = intro.frame(j)
        elif kind == "black":
            for k in range(a, b):
                frames[k] = black_frame()
        elif kind == "burst":
            k = a
            for (bk, bt, bn, bc) in opt["items"]:
                seg = read_frames(src_path(raw, cine, bk), bt, bn, crop=bc)
                for q in range(bn):
                    if k < b:
                        frames[k] = grade(seg[q])
                        k += 1
            while k < b:  # pad with the last item
                frames[k] = frames[k - 1]
                k += 1
        else:
            seg = read_frames(src_path(raw, cine, key), sin, n, crop=opt.get("crop"), transpose=opt.get("transpose"),
                              hdr=opt.get("hdr", False))
            if opt.get("patch"):  # cover a fading caption on the first frames with the same area of a clean frame
                px, py, pw, ph, pn, pc = opt["patch"]
                m = np.zeros((H, W), np.float32)
                m[py:py + ph, px:px + pw] = 1.0
                m = cv2.GaussianBlur(m, (0, 0), 14)[..., None]
                clean = seg[pc].astype(np.float32)
                seg = seg.copy()
                for q in range(pn):
                    seg[q] = np.clip(seg[q] * (1 - m) + clean * m, 0, 255).astype(np.uint8)
            seg = np.stack([grade(q, bw=opt.get("bw", False), dim=opt.get("dim", 1.0)) for q in seg])
            if opt.get("sil"):
                seg[:2] = np.stack(silhouette_frames(seg, key, work))
            if kind == "card_exit":  # XLIDES: the shot shrinks into a card on black and leaves upward
                for q in range(n):
                    u = (q + 1) / n
                    s = 1 - 0.62 * min(1.0, u * 1.6)
                    dy = -1300 * max(0.0, u - 0.55) ** 1.6
                    M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s) + dy]])
                    frames[a + q] = cv2.warpAffine(seg[q], M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(4, 4, 4))
            else:
                for q in range(n):
                    frames[a + q] = seg[q]
                if opt.get("grow"):  # XLIDES: a small card on black grows to full frame over 5 frames
                    for q in range(5):
                        s = 0.42 + 0.58 * (1 - (1 - (q + 1) / 5) ** 2.2)
                        M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s)]])
                        frames[a + q] = cv2.warpAffine(seg[q], M, (W, H), flags=cv2.INTER_LINEAR,
                                                       borderValue=(4, 4, 4))
        filled[a:b] = True
        print(f"{t0:7.3f}-{t1:7.3f} {kind:9s} {key or '':16s} frames {a}-{b - 1}", flush=True)
    assert only or filled.all(), np.nonzero(~filled)[0][:10]
    redo = filled if only else np.ones(N, bool)  # the devices go on the frames rendered in this run

    # --- XLIDES devices
    for t, k in NEGATIVE:
        a = fr(t)
        for j in range(a, min(a + k, N)):
            if redo[j]:
                frames[j] = negative(frames[j])
    rng = np.random.default_rng(77)
    for t in GLITCH:  # MuhammadAli's one-frame box: a displaced patch of a later frame, inverted cyan
        j = fr(t)
        src = frames[min(j + 3, N - 1)]
        w, h = int(rng.uniform(0.30, 0.46) * W), int(rng.uniform(0.22, 0.36) * H)
        x0, y0 = int(rng.uniform(0.2, 0.8) * W - w / 2), int(rng.uniform(0.3, 0.7) * H - h / 2)
        x0, y0 = max(0, min(W - w, x0)), max(0, min(H - h, y0))
        dx, dy = int(rng.uniform(-60, 60)), int(rng.uniform(-30, 30))
        sx0, sy0 = max(0, min(W - w, x0 + dx)), max(0, min(H - h, y0 + dy))
        if redo[j]:
            frames[j][y0:y0 + h, x0:x0 + w] = negative(np.ascontiguousarray(src[sy0:sy0 + h, sx0:sx0 + w]))
    for t in RACK_IN:
        a = fr(t)
        for q, s in enumerate((22, 10, 4)):
            if redo[a + q]:
                frames[a + q] = blur(frames[a + q], s)
    for t in RACK_OUT:
        a = fr(t)
        for q, s in enumerate((4, 10, 22)):
            if redo[a - 3 + q]:
                frames[a - 3 + q] = blur(frames[a - 3 + q], s)
    leak = read_frames(os.path.join(cine, CINE["leak"]), 0.0, 30)
    for t in LEAK:  # light leak, screen, fading out over a second
        a = fr(t)
        for q in range(30):
            if a + q >= N:
                break
            if not redo[a + q]:
                continue
            kk = 0.8 * (1 - q / 30) ** 1.6
            L = leak[q].astype(np.float32) / 255 * kk
            x = frames[a + q].astype(np.float32) / 255
            frames[a + q] = np.clip((1 - (1 - x) * (1 - L)) * 255, 0, 255).astype(np.uint8)
    a, b = fr(LINEART[0]), fr(LINEART[1])
    art = read_frames(os.path.join(cine, CINE["lineart"]), 0.0, b - a)
    for q in range(b - a):
        if not redo[a + q]:
            continue
        L = art[q].astype(np.float32) / 255 * 0.7
        x = frames[a + q].astype(np.float32) / 255
        frames[a + q] = np.clip((1 - (1 - x) * (1 - L)) * 255, 0, 255).astype(np.uint8)

    encode(frames, halftone, out)


def encode(frames, halftone, out, crf=24):
    """The finish (halftone screen and grain over everything), then H.264. CRF 24 keeps the file under 100 MB."""
    finish = Finish(halftone)
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", "30",
         "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264",
         "-preset", "slow", "-crf", str(crf), "-tune", "film", "-g", "30", "-colorspace", "bt709",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(N):
        enc.stdin.write(finish(frames[i], i).tobytes())
    enc.stdin.close()
    enc.wait()
    print(f"wrote {out} {N} frames")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--cine", required=True)
    ap.add_argument("--halftone", required=True)
    ap.add_argument("--extra", default=None, help="the user's v3 clips (see EXTRA)")
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", default="assets/video/l11-l29.mp4")
    ap.add_argument("--intro-only", action="store_true", help="write the opening's frames as PNGs, for a look")
    ap.add_argument("--encode-only", action="store_true", help="re-encode from the cached frames in --work")
    ap.add_argument("--only", default=None,
                    help="comma-separated shot start times (VO s): re-render just those shots into the cached frames")
    args = ap.parse_args()
    EXTRA_DIR = args.extra
    if args.encode_only:
        encode(np.load(os.path.join(args.work, "l11_frames.npy"), mmap_mode="r"), args.halftone, args.out)
    elif args.intro_only:
        os.makedirs(args.work, exist_ok=True)
        it = Intro("assets/img/l11-zuck-source.png", zuck_cutout(args.work))
        fin = Finish(args.halftone)
        for j in range(43):
            Image.fromarray(fin(it.frame(j), j)).save(os.path.join(args.work, f"intro_{j:02d}.png"))
        print("intro frames written")
    else:
        build(args.raw, args.cine, args.halftone, args.work, args.out,
              only=[float(x) for x in args.only.split(",")] if args.only else None)
