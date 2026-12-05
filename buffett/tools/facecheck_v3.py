#!/usr/bin/env python3
"""QA for version 3's type: which caption blocks sit on a face, and how bright the picture is under them.

    python3 tools/facecheck_v3.py . A|B [scene ...]          (FACECHECK_ALL=1 lists every block)

Builds the captions in memory (nothing is written), detects faces in the baked scenes (assets/bg3, 5 frames a
second, OpenCV Haar frontal + profile), and prints every type block that covers part of a face:
  core  the share of the detected face box itself (eyes, nose, mouth) the block covers, the worst frame
  head  the same for the box grown by 15% each side, 35% above (hair) and 30% below (chin)
  lum   the 90th percentile of the picture's brightness under the block (0-255), the worst frame
For each flagged block it ranks the other positions it could take."""
import os
import subprocess
import sys

import cv2
import numpy as np

ROOT, V = os.path.abspath(sys.argv[1]), sys.argv[2].upper()
ONLY = set(sys.argv[3:])
ALL = os.environ.get("FACECHECK_ALL") == "1"
os.environ["BUFFETT_V3"] = V
sys.argv = [sys.argv[0], V]
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_v3 as W  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

W.B.Comp.write = lambda self: None            # build in memory only
g, pal = W.captions()
E = W.E

# ------------------------------------------------------------------------------------------------- type boxes
font = TTFont(os.path.join(ROOT, "assets/fonts/TeXGyre-heros-bold.woff2"))
cmap, hmtx = font.getBestCmap(), font["hmtx"]


def heros_width(text, size=125, track=-0.07, sx=1.067):
    adv = sum(hmtx[cmap.get(ord(ch), cmap[ord("n")])][0] for ch in text) * size / 1000
    return (adv + track * size * len(text)) * sx


blocks = []
PAL_YS = (300, 385, 470, 560, 660, 760)


def pal_box(lines, side, y_c):
    w = max(heros_width(t) for t in lines)
    n = len(lines)
    top = y_c - n * W.PAL_PITCH / 2
    y0, y1 = top + 101.6 - 90, top + (n - 1) * W.PAL_PITCH + 101.6 + 25
    x0, x1 = (W.PAL_RIGHT - w, W.PAL_RIGHT) if side == "r" else (W.PAL_LEFT, W.PAL_LEFT + w)
    return x0, x1, y0, y1


for x in pal:
    lines = [" ".join(w for w, *_ in ln) for ln in x["lines"]]
    alts = {f"{sd}{y}": pal_box(lines, sd, y) for sd in "rl" for y in PAL_YS}
    blocks.append(("PAL " + " / ".join(lines) + f'  [{x["side"]}{x["y"]}]', x["a"], x["b"],
                   x.get("box") or pal_box(lines, x["side"], x["y"]), alts))


def grp_box(x, cx, cy):
    keep = x.get("x", 960), x["y"]
    x["x"], x["y"] = cx, cy
    bx = W.T.box(x)
    x["x"], x["y"] = keep
    return bx


for x in g.gs:
    bx = W.T.box(x)
    alts = {}
    for cx in (960, 480, 1440, 600, 1320):
        for cy in (540, 760, 330, 860, 230, 950):
            b = grp_box(x, cx, cy)
            if b[0] >= 96 and b[1] <= 1824:           # inside the action-safe box
                alts[f"x{cx}y{cy}"] = b
    blocks.append((" / ".join(" ".join(w for w, *_ in ln) for ln in x["lines"]) + f'  [y{x["y"]} x{x.get("x", 960)}]',
                   x["a"], x["b"], bx, alts))
CY = getattr(W, "CHARLIE_Y", 540)
for i, t in enumerate(W.CHARLIE_CALLS):
    a = W.at("c_charlie", t)
    b = W.at("c_charlie", W.CHARLIE_CALLS[i + 1] if i + 1 < len(W.CHARLIE_CALLS) else W.CHARLIE_CUT)
    cy = getattr(W, "CHARLIE_Y_LAST", CY) if i == len(W.CHARLIE_CALLS) - 1 else CY
    blocks.append((f"CHARLIE {i + 1}", a, b, (960 - 290, 960 + 290, cy - 50, cy + 50),
                   {f"y{y}": (960 - 290, 960 + 290, y - 50, y + 50) for y in (540, 760, 860, 960, 300, 200)}))

# ------------------------------------------------------------------------------------------------- faces
fr_cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
pr_cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
STEP = 0.2


def faces(img):
    out = []
    for cas, flip in ((fr_cas, False), (pr_cas, False), (pr_cas, True)):
        im = cv2.flip(img, 1) if flip else img
        for (x, y, w, h) in cas.detectMultiScale(im, scaleFactor=1.08, minNeighbors=6, minSize=(40, 40)):
            if flip:
                x = im.shape[1] - x - w
            s = 1920 / img.shape[1]
            x, y, w, h = x * s, y * s, w * s, h * s
            out.append(((x, x + w, y, y + h), (x - 0.15 * w, x + 1.15 * w, y - 0.35 * h, y + 1.30 * h)))
    return out


FACES, LUM = {}, {}
for name, a, b, _ in E.SCENES:
    if ONLY and name not in ONLY:
        continue
    p = f"{ROOT}/assets/bg3/{name}.mp4"
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"fps={1 / STEP},scale=960:540,format=gray", "-f",
                        "rawvideo", "-"], capture_output=True)
    if r.returncode or not r.stdout:
        print(f"  !! {name}: not baked")
        continue
    frs = np.frombuffer(r.stdout, np.uint8).reshape(-1, 540, 960)
    for k, f in enumerate(frs):
        t = round(a + k * STEP, 3)
        FACES[t] = faces(cv2.equalizeHist(f))
        LUM[t] = f


def overlap(bx, fb):
    x0, x1, y0, y1 = bx
    fx0, fx1, fy0, fy1 = fb
    w, h = min(x1, fx1) - max(x0, fx0), min(y1, fy1) - max(y0, fy0)
    return max(0, w) * max(0, h) / max(1.0, (fx1 - fx0) * (fy1 - fy0))


def cover(bx, a, b):
    """(core share, head share, p90 brightness, time of the worst core frame) over [a, b]"""
    core, head, lum, at = 0.0, 0.0, 0.0, None
    for t, fbs in FACES.items():
        if a + 0.05 <= t <= b - 0.05:
            for raw, grown in fbs:
                c_ = overlap(bx, raw)
                if c_ > core:
                    core, at = c_, t
                head = max(head, overlap(bx, grown))
            x0, x1, y0, y1 = (max(0, int(v / 2)) for v in bx)
            patch = LUM[t][min(y0, 539):min(max(y1, y0 + 1), 540), min(x0, 959):min(max(x1, x0 + 1), 960)]
            if patch.size:
                lum = max(lum, float(np.percentile(patch, 90)))
    return core, head, lum, at


def score(c):
    return (round(c[0], 2), round(c[1], 1), c[2] > 200)


print(f"version {V}: {len(blocks)} type blocks, faces in {len(FACES)} frames")
for label, a, b, bx, alts in sorted(blocks, key=lambda x: x[1]):
    if ONLY and not any(s <= a < e for n, s, e, _ in E.SCENES if n in ONLY):
        continue
    c = cover(bx, a, b)
    if ALL or c[0] > 0.02 or c[1] > 0.10 or c[2] > 200:
        sc = next(((n, (c[3] or a) - s) for n, s, e, _ in E.SCENES if s <= (c[3] or a) < e), ("?", 0))
        print(f"{a:7.2f}-{b:7.2f} core {c[0]:4.0%} head {c[1]:4.0%} lum {c[2]:3.0f}  worst {sc[0]} {sc[1]:5.2f}  "
              f"box x{bx[0]:.0f}-{bx[1]:.0f} y{bx[2]:.0f}-{bx[3]:.0f}  {label}")
        ranked = sorted((score(v), k, v) for k, v in ((k, cover(v, a, b)) for k, v in alts.items()))
        print("        best: " + "  ".join(f"{k} {v[0]:.0%}/{v[1]:.0%}/{v[2]:.0f}" for _, k, v in ranked[:6]))
