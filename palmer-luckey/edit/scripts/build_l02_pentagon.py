#!/usr/bin/env python3
"""L02 of the Palmer Luckey edit, in the style of the v1_forge reel (https://www.instagram.com/reel/Dgw_pwbzHzD/,
1.6-4.85 s there): "and he walks into the Pentagon dressed like he's headed to the beach."

Scene time = VO time, 30 fps. The scene runs from VO frame 90 (3.0 s, just before "and") to 6.64 s (L03).
Bakes the footage layer (VO frames 90-199) in two casts: assets/video/l02-scene.mp4 (three different Palmer walks)
and assets/video/l02-scene-same.mp4 (the same TED walk three times):
  90-126   the collage card: TED Palmer in front of the Pentagon aerial, palm shadow, on its own blurred copy
  113-127  the reference's "rectangle flash" (measured frame by frame): a bright top-centre cell flashes in and out,
           the old scene darkens, then the grid scene pops in one 3x3 cell per frame (top centre, top left+right,
           middle row left to right, bottom row left to right), its edge vignette relaxing over ~10 frames
  120-199  the grid scene: warm paper, a 3x3 grid of rough lines (gone from the dark-flicker frame on), the Pentagon
           (the user's image, cut out) at the centre, three Palmers (TED walk-off, cut out) standing far away, then
           walking in toward it from the flicker on, growing as they come closer (tracks measured on the reference)
Also writes assets/img/l02-pentagon.png (the cut-out) and assets/img/l02-screen.png (the fine mesh over everything).
Type, negative boxes and the dark flicker are HTML: compositions/l02-pentagon.html.

Usage (from palmer-luckey/edit):
  python3 scripts/build_l02_pentagon.py --raw <footage folder> [--work <cache dir>] [--only pentagon,screen,scene]
                                       [--cast different,same]
"""
import argparse
import os
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FPS = 30
W, H = 1920, 1080
CLI = ["node", "/root/.claude/skills/hyperframes/scripts/plugin-cli.mjs"]
F0, F1 = 90, 200  # VO frames baked (90..199)

# ---- timing (VO frames), from the reference measured at 60 fps (its content is 30 fps) ----
NEG_FACE = (113, 114)  # (HTML) negative box on the face
NEG_TALL = (115, 116)  # (HTML) taller negative box
FLASH = 117  # the grid's top-centre cell flashes in, overexposed
OLD_DARK_FROM = 118  # the old scene darkens (x0.55); top-centre still new on 118, gone on 119
CELLS = {(0, 1): 120, (0, 0): 121, (0, 2): 121, (1, 0): 122, (1, 1): 123, (1, 2): 124, (2, 0): 125, (2, 1): 126,
         (2, 2): 127}
# edge vignette of the arriving grid scene, relaxing (fitted to the reference's cell brightness)
VIG = {117: 0.57, 118: 0.57, 119: 0.57, 120: 0.57, 121: 0.52, 122: 0.42, 123: 0.32, 124: 0.23, 125: 0.17, 126: 0.12,
       127: 0.07, 128: 0.05, 129: 0.03, 130: 0.02}
FLICKER = 145  # (HTML) the dark frame; the grid lines and the red words are gone from 146
WALK_FROM = 146  # the Palmers start walking in
GX, GY = (620, 1245), (348, 698)  # grid lines (measured)

# ---- the collage card (as before) ----
CARD = (510, 275, 900, 530)
CIRCLE = (965, 555, 300)
PALMER_CARD = dict(key="ted", src=60.00, head=(1150, 320, 540), at=(965, 440), height=245)
PENT_AERIAL = dict(key="circuit", src=488.30, crop=(560, 170, 800, 800))
PALMS = dict(key="circuit", src=302.0, crop=(250, 20, 220, 220), size=(420, 420))
BODY_DARK = (565, 612)
COLLAGE_SKIP = 6  # the cached TED card clip starts 6 frames before VO frame 90

# ---- the walks, cut out ----
#   ted       the TED talk's last seconds: Palmer walking off stage, side on (yellow/black Hawaiian shirt, khaki shorts).
#             One step, frames 44-59 of a clip from 913.40 s, looped (59 -> 44 is the closest seam in the clean range,
#             legs IoU 0.40); the talk fades out from frame 50, undone before the cut-out.
#   lawn      The Circuit (Bloomberg) 367.9 s: walking toward the camera on a lawn (white floral shirt, khaki shorts).
#   hall      60 Minutes (CBS) 570.4 s: walking toward the camera through Anduril's hall, seen from above (pink Hawaiian
#             shirt, black shorts, flip-flops). He is small in that shot, so the cut-out runs on a 2x crop around him
#             (it lost him in places at full frame); frames 0-80, before the host walks into him; no loop needed.
#   The full-gait loop of lawn is found automatically (the closest pair of leg poses ~1 s apart).
WALKS = {
    "ted": dict(key="ted", src=913.40, n=72, lo=44, hi=59, fps=30000 / 1001, pick="right", unfade=True, loop=(0, 16)),
    "lawn": dict(key="circuit", src=367.90, n=66, lo=6, hi=65, fps=24000 / 1001, pick="left"),
    "hall": dict(key="min60_auto", src=570.40, n=96, lo=0, hi=80, fps=30000 / 1001, pick="right",
                 crop=(690, 100, 640, 640), upscale=2, loop=(0, 81)),
}
# who walks where: A front-left, B back-left (ends behind the Pentagon's left wing), C from the right
CAST = {
    "same": [dict(id="B", walk="ted", phase=6, mirror=False), dict(id="A", walk="ted", phase=0, mirror=False),
             dict(id="C", walk="ted", phase=11, mirror=True)],
    "different": [dict(id="B", walk="hall", phase=0, mirror=False), dict(id="A", walk="ted", phase=0, mirror=False),
                  dict(id="C", walk="lawn", phase=4, mirror=False)],
}
OUT = {"same": "assets/video/l02-scene-same.mp4", "different": "assets/video/l02-scene.mp4"}
# reference walker tracks (t, feet x, feet y, height px); before 3.42 s they stand at their first point
TRACKS = {
    "A": [(3.42, 75, 590, 97), (3.467, 102, 595, 105), (3.567, 137, 600, 118), (3.667, 178, 601, 138),
          (3.767, 251, 612, 154), (3.867, 290, 620, 171), (3.967, 330, 628, 181), (4.067, 373, 635, 196),
          (4.167, 419, 642, 210), (4.267, 506, 661, 233), (4.367, 555, 669, 254), (4.467, 600, 682, 272),
          (4.567, 649, 690, 288), (4.667, 698, 698, 307)],
    # B is our own: he walks on into the middle of the Pentagon, ending behind it (clear of the small words)
    "B": [(3.42, 274, 552, 108), (3.567, 340, 558, 115), (3.767, 450, 574, 140), (3.967, 560, 590, 165),
          (4.167, 680, 606, 190), (4.367, 800, 622, 212), (4.667, 1000, 648, 245)],
    "C": [(3.42, 1840, 587, 99), (3.467, 1808, 591, 106), (3.567, 1780, 597, 116), (3.667, 1754, 604, 128),
          (3.767, 1690, 613, 161), (3.867, 1653, 616, 169), (3.967, 1623, 624, 179), (4.067, 1585, 631, 191),
          (4.167, 1553, 644, 209), (4.267, 1473, 658, 236), (4.367, 1436, 670, 251), (4.467, 1395, 678, 271),
          (4.567, 1353, 688, 290), (4.667, 1309, 701, 307)],
}
REF_T0, REF_T1 = 3.42, 4.667  # the reference's walk-in; ours runs from WALK_FROM to the scene's last frame
PENT_W, PENT_CX, PENT_BASE = 440, 1008, 742  # the Pentagon: building width px, centre x, base y


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def clip_mp4(raw, key, src, n, out, crop=None, scale=True, upscale=None):
    vf = ",".join(([f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}"] if crop else []) +
                  ([f"scale={crop[2] * upscale}:{crop[3] * upscale}:flags=lanczos"] if upscale else
                   (["scale=1920:-2"] if scale else ["null"])))
    if not os.path.exists(out):
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{src:.3f}", "-i", f"{raw}/{key}.mp4", "-an", "-frames:v", str(n),
             "-vf", vf, "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", out])


def cutout(src, out):
    if not os.path.exists(out):
        run(CLI + ["remove-background", src, "-o", out, "--quality", "best"])
    return out


def rgba_frames(webm):
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height", "-of", "csv=p=0", webm], capture_output=True, text=True)
    w, h = map(int, probe.stdout.strip().split(","))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", webm, "-f", "rawvideo",
                          "-pix_fmt", "rgba", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 4)


def frames_rgb(raw, key, src, n, crop=None, size=None):
    vf = []
    if crop:
        vf.append(f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}")
    if size:
        vf.append(f"scale={size[0]}:{size[1]}")
    vf.append(f"fps={FPS}")
    data = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{src:.3f}", "-i", f"{raw}/{key}.mp4", "-an", "-vf",
                           ",".join(vf), "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          check=True, capture_output=True).stdout
    w, h = size if size else (crop[2], crop[3])
    return np.frombuffer(data, np.uint8).reshape(-1, h, w, 3)


def bw(rgb):
    lum = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]) / 255.0
    lum = np.clip((lum - 0.04) / 0.90, 0, 1) ** 0.85
    return lum * lum * (3 - 2 * lum) * 0.55 + lum * 0.45


# ---- the screen: the reference's is a 5.0 px grid at 30 degrees (measured) ----
_SPOT = None


def spot():
    global _SPOT
    if _SPOT is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        a = np.radians(30.0)
        u, v = x * np.cos(a) + y * np.sin(a), -x * np.sin(a) + y * np.cos(a)
        _SPOT = (np.cos(2 * np.pi * u / 5.0) + np.cos(2 * np.pi * v / 5.0)) / 4 + 0.5
    return _SPOT


def dot_screen(tone, mix, seed):
    ink = np.clip((spot() - tone) / 0.22 + 0.5, 0, 1)
    out = tone * (1 - mix) + (1 - ink) * mix
    return np.clip(out + np.random.default_rng(seed).normal(0, 0.02, tone.shape).astype(np.float32), 0, 1)


def push(img, s):
    if abs(s - 1) < 1e-6:
        return img
    data = (1 / s, 0, (W / 2) * (1 - 1 / s), 0, 1 / s, (H / 2) * (1 - 1 / s))

    def one(ch):
        return np.asarray(Image.fromarray(np.ascontiguousarray(ch, dtype=np.float32), mode="F").transform(
            (W, H), Image.AFFINE, data, resample=Image.BICUBIC))

    return one(img) if img.ndim == 2 else np.stack([one(img[..., c]) for c in range(img.shape[2])], -1)


def encoder(out):
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    return subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", str(FPS),
         "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264",
         "-preset", "slow", "-crf", "16", "-tune", "grain", "-g", "15", "-colorspace", "bt709",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)


# =============================== the Pentagon (the user's image, cut out) ===============================
def build_pentagon(src, out, work):
    im = Image.open(src).convert("RGB")
    crop = im.crop((540, 380, 1130, 610))  # around the building
    cpath, rpath = f"{work}/pentagon_crop.png", f"{work}/pentagon_rb.png"
    crop.save(cpath)
    if os.path.exists(rpath):
        os.remove(rpath)
    run(CLI + ["remove-background", cpath, "-o", rpath])
    a = np.asarray(Image.open(rpath).convert("RGBA"))[..., 3].astype(np.float32) / 255
    m = cv2.morphologyEx((a > 0.92).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    hull = cv2.convexHull(max(cnts, key=cv2.contourArea))
    hm = np.zeros_like(m)
    cv2.fillPoly(hm, [hull], 1)
    hm = cv2.erode(hm, np.ones((3, 3), np.uint8))  # fills holes the model left (the portico steps), 1 px inside
    alpha = np.maximum(a, cv2.GaussianBlur(hm.astype(np.float32), (0, 0), 0.7))
    rgba = np.dstack([np.asarray(crop), (alpha * 255).round().astype(np.uint8)])
    ys, xs = np.nonzero(rgba[..., 3] > 8)
    rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    Image.fromarray(rgba, "RGBA").save(out)
    print("wrote", out, rgba.shape)


# =============================== the mesh over everything ===============================
def build_screen(out):
    """Dark mesh lines on the reference's 5.0 px / 30 degree grid, soft, plus faint 15 px horizontal scan lines and
    a gentle diagonal waviness. Alpha is set so flat paper under it has the reference's texture strength
    (high-pass std ~11 levels) - about a third of the earlier dot screen."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.radians(30.0)
    u, v = x * np.cos(a) + y * np.sin(a), -x * np.sin(a) + y * np.cos(a)
    line = lambda w: (0.5 + 0.5 * np.cos(2 * np.pi * w / 5.0)) ** 3
    mesh = np.maximum(line(u), line(v))
    scan = (0.5 + 0.5 * np.cos(2 * np.pi * y / 15.0)) ** 2
    wave = 0.5 + 0.5 * np.sin(2 * np.pi * (x * 0.26 - y) / 70.0)
    grain = np.abs(np.random.default_rng(20261214).normal(0, 0.012, (H, W))).astype(np.float32)
    alpha = np.clip(0.150 * mesh + 0.040 * scan + 0.012 * wave + grain, 0, 1)
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., :3] = 24
    rgba[..., 3] = np.round(alpha * 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(out, optimize=True)
    print("wrote", out, "alpha mean", round(float(alpha.mean()), 4))


# =============================== the walks ===============================
def legs_mask(c, ax, ft, h, size=300):
    """The lower 45% of a cut-out, aligned at its torso centre and feet, at a common height (for matching poses)."""
    s = size / max(h, 1.0)
    al = cv2.resize((c[..., 3] > 128).astype(np.uint8), (max(1, round(c.shape[1] * s)), max(1, round(c.shape[0] * s))),
                    interpolation=cv2.INTER_NEAREST)
    canvas = np.zeros((size + 20, size * 2), np.uint8)
    ox, oy = int(round(size - ax * s)), int(round(size + 10 - ft * s))
    ys, xs = np.nonzero(al)
    keep = (ys + oy >= int(size * 0.55)) & (ys + oy < size + 20) & (xs + ox >= 0) & (xs + ox < size * 2)
    canvas[ys[keep] + oy, xs[keep] + ox] = 1
    return canvas.astype(bool)


def load_walk(raw, work, name):
    """A walk, cut out: a list of (rgba crop, torso-centre x, feet y, smoothed height) frames forming a loop."""
    spec = WALKS[name]
    lo, hi = spec["lo"], spec["hi"]
    mp4 = f"{work}/walk_{name}.mp4"
    clip_mp4(raw, spec["key"], spec["src"], spec["n"], mp4, crop=spec.get("crop"), scale=False,
             upscale=spec.get("upscale"))
    if spec.get("unfade"):
        # the talk fades to black: undo it (gain from the stage's brightness) so the colours hold and the matte holds
        full = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-f", "rawvideo", "-pix_fmt", "rgb24",
                                             "-"], check=True, capture_output=True).stdout, np.uint8).reshape(-1, H, W, 3)
        comp = f"{work}/walk_{name}_comp.mp4"
        if not os.path.exists(comp):
            base = full[lo][100:400, 100:900].astype(np.float32).mean()
            enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                                    f"{W}x{H}", "-framerate", "30000/1001", "-i", "-", "-c:v", "libx264", "-crf", "12",
                                    "-preset", "fast", "-pix_fmt", "yuv420p", comp], stdin=subprocess.PIPE)
            for i in range(lo, hi + 1):
                g = base / max(full[i][100:400, 100:900].astype(np.float32).mean(), 1e-3)
                enc.stdin.write(np.clip(full[i].astype(np.float32) * g, 0, 255).astype(np.uint8).tobytes())
            enc.stdin.close()
            enc.wait()
        frames = rgba_frames(cutout(comp, f"{work}/walk_{name}_comp_cut.webm"))
    else:
        frames = rgba_frames(cutout(mp4, f"{work}/walk_{name}_cut.webm"))[lo:hi + 1]
    out = []
    for f in frames:
        a = (f[..., 3] > 128).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(a, 8)
        big = max(st[j][4] for j in range(1, n))
        comps = [j for j in range(1, n) if st[j][4] > max(3000, 0.3 * big)]
        side = (lambda j: st[j][0] + st[j][2] / 2)
        j = max(comps, key=side) if spec["pick"] == "right" else min(comps, key=side)
        x, y, w, h = st[j][:4]
        keep = cv2.dilate((lab == j).astype(np.uint8), np.ones((9, 9), np.uint8))
        rgba = f.copy()
        rgba[..., 3] = (rgba[..., 3] * keep).astype(np.uint8)
        x0, y0, x1, y1 = max(x - 12, 0), max(y - 12, 0), min(x + w + 12, W), min(y + h + 12, H)
        c = rgba[y0:y1, x0:x1].copy()
        al = c[..., 3] > 128
        rows = np.nonzero(al.any(axis=1))[0]
        top, bot = rows[0], rows[-1]
        torso = al[top + int(0.18 * (bot - top)):top + int(0.40 * (bot - top))]
        out.append([c, float(np.nonzero(torso)[1].mean()), float(bot), float(bot - top)])
    hs = np.array([o[3] for o in out])
    sm = np.array([np.median(hs[max(0, i - 4):i + 5]) for i in range(len(hs))])  # smooth out the gait's bob
    for o, v in zip(out, sm):
        o[3] = float(v)
    if "loop" in spec:
        i0, i1 = spec["loop"]
    else:
        L = [legs_mask(*o) for o in out]
        best = (-1, 0, 0)
        for i in range(len(out)):
            for j in range(i + 18, min(i + 35, len(out))):  # a full stride, ~1 s
                iou = (L[i] & L[j]).sum() / max((L[i] | L[j]).sum(), 1)
                if iou > best[0]:
                    best = (iou, i, j)
        _, i0, i1 = best
        print(f"walk {name}: loop frames {lo + i0}-{lo + i1 - 1} ({i1 - i0} frames), seam legs IoU {best[0]:.2f}")
    cyc = [tuple(o) for o in out[i0:i1]]
    print(f"walk {name}: {len(cyc)} frames in the loop, figure ~{np.median([o[3] for o in cyc]):.0f} px tall")
    return cyc


def track_at(tr, t):
    ts = [p[0] for p in tr]
    t = min(max(t, ts[0]), ts[-1])
    return tuple(float(np.interp(t, ts, [p[k] for p in tr])) for k in (1, 2, 3))


# =============================== the grid scene ===============================
def rough_lines():
    """Alpha mask of the 3x3 grid's hand-drawn lines: two wobbly verticals, two horizontals, the top one heavier and
    rough like a torn edge (as measured on the reference). Drawn at 2x and reduced."""
    rng = np.random.default_rng(7)
    S = 2
    im = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(im)

    def wob(n, amp, freq):
        ph = rng.uniform(0, 2 * np.pi, 3)
        t = np.linspace(0, 1, n)
        return amp * (np.sin(2 * np.pi * freq * t + ph[0]) + 0.5 * np.sin(2 * np.pi * freq * 2.7 * t + ph[1]) +
                      0.25 * np.sin(2 * np.pi * freq * 7.3 * t + ph[2]))

    def ribbon(p, w):
        g = np.gradient(p, axis=0)
        g /= np.hypot(g[:, 0], g[:, 1])[:, None] + 1e-9
        nrm = np.stack([-g[:, 1], g[:, 0]], 1)
        pts = np.concatenate([p + nrm * w[:, None] / 2, (p - nrm * w[:, None] / 2)[::-1]])
        d.polygon([(float(a) * S, float(b) * S) for a, b in pts], fill=255)

    for x0 in GX:
        n = 120
        yv = np.linspace(-10, H + 10, n)
        ribbon(np.stack([x0 + wob(n, 0.9, 1.3), yv], 1), 1.9 + 0.5 * np.abs(wob(n, 1.0, 3.1)))
    n = 200
    xv = np.linspace(-10, W + 10, n)
    ribbon(np.stack([xv, GY[1] + wob(n, 1.0, 1.1)], 1), 1.9 + 0.5 * np.abs(wob(n, 1.0, 2.9)))
    n = 640
    xv = np.linspace(-10, W + 10, n)
    ribbon(np.stack([xv, GY[0] + wob(n, 1.6, 0.9) + rng.normal(0, 0.35, n)], 1),
           2.6 + 1.6 * np.abs(wob(n, 1.0, 5.0)) + np.abs(rng.normal(0, 0.45, n)))
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0


def paper():
    """Warm grey paper, brighter at the centre (measured: ~205/197/189 at the centre, ~167/160/153 in the corners),
    with faint 15 px horizontal scan lines."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r2 = ((x - 980) / 1150) ** 2 + ((y - 600) / 760) ** 2
    shade = 1.0 - 0.21 * np.clip(r2, 0, 1.6) ** 0.9
    base = np.array([210, 202, 194], np.float32) / 255.0
    p = shade[..., None] * base
    p = p * (1 + 0.010 * np.cos(2 * np.pi * y / 15.0))[..., None]
    return np.clip(p, 0, 1)


def edge_weight():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    w = ((x - 960) / 960) ** 2 + 0.5 * ((y - 540) / 540) ** 2
    return np.clip(w / 0.69, 0, 1.2)


def paste(canvas, rgba, x0, y0, alpha_scale=1.0):
    """Alpha-composite an RGBA float (0-1) sprite onto canvas (H, W, 3) at integer (x0, y0), clipped."""
    h, w = rgba.shape[:2]
    cx0, cy0, cx1, cy1 = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    if cx0 >= cx1 or cy0 >= cy1:
        return
    s = rgba[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
    a = s[..., 3:4] * alpha_scale
    canvas[cy0:cy1, cx0:cx1] = canvas[cy0:cy1, cx0:cx1] * (1 - a) + s[..., :3] * a


def shadow(canvas, cx, cy, w, h, dark):
    x0, x1 = int(cx - w * 1.6), int(cx + w * 1.6)
    y0, y1 = int(cy - h * 3), int(cy + h * 3)
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    s = np.exp(-(((xx - cx) / w) ** 2 + ((yy - cy) / h) ** 2))
    canvas[y0:y1, x0:x1] *= (1 - dark * s)[..., None]


def walker_sprite(cyc, k, height, mirror):
    c, ax, ft, hgt = cyc[k]
    s = height / hgt  # his (smoothed) height in the source
    im = Image.fromarray(c[:, ::-1] if mirror else c)
    nw, nh = max(1, round(im.width * s)), max(1, round(im.height * s))
    im = im.resize((nw, nh), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.45))
    a = np.asarray(im).astype(np.float32) / 255.0
    rgb = a[..., :3]
    lum = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2])[..., None]
    rgb = lum + 0.92 * (rgb - lum)  # his own colours, a touch softened
    rgb = 0.03 + 0.95 * rgb * np.array([1.03, 1.0, 0.95])  # a little warmth and lift, like a printed cut-out
    sprite = np.dstack([np.clip(rgb, 0, 1), a[..., 3:4]])
    axs = (c.shape[1] - ax if mirror else ax) * s
    return sprite, axs, ft * s


def grid_frame(f, P, lines, pent, walks, cast):
    img = P.copy()
    if f < WALK_FROM:
        img = img * (1 - 0.85 * lines[..., None]) + 0.08 * 0.85 * lines[..., None]
    # the scene's things, far ones first
    items = []
    ph, pw = pent.shape[:2]
    items.append((PENT_BASE, "pent", None))
    walk_t = REF_T0 + (f - WALK_FROM) / max(1, (F1 - 1 - WALK_FROM)) * (REF_T1 - REF_T0)
    for wk in cast:
        x, fy, h = track_at(TRACKS[wk["id"]], walk_t if f >= WALK_FROM else REF_T0)
        items.append((fy, "walker", (wk, x, fy, h)))
    items.sort(key=lambda it: it[0])
    for _, kind, data in items:
        if kind == "pent":
            shadow(img, PENT_CX - 10, PENT_BASE - 4, pw * 0.50, 16, 0.22)
            paste(img, pent, int(round(PENT_CX - pw / 2)), int(round(PENT_BASE - ph)))
        else:
            wk, x, fy, h = data
            cyc, fps = walks[wk["walk"]], WALKS[wk["walk"]]["fps"]
            step = int((f - WALK_FROM) / FPS * fps) if f >= WALK_FROM else 0  # his own pace
            sprite, axs, fts = walker_sprite(cyc, (wk["phase"] + step) % len(cyc), h, wk["mirror"])
            shadow(img, x, fy + 2, h * 0.26, h * 0.025 + 2, 0.30)
            paste(img, sprite, int(round(x - axs)), int(round(fy - fts)))
    return np.clip(img, 0, 1)


# =============================== the collage ===============================
class Collage:
    def __init__(self, raw, work):
        n = COLLAGE_SKIP + (128 - F0)
        mp4 = f"{work}/collage_palmer.mp4"
        clip_mp4(raw, PALMER_CARD["key"], PALMER_CARD["src"], 46, mp4)
        self.palmer = rgba_frames(cutout(mp4, mp4[:-4] + ".webm"))
        r = CIRCLE[2]
        self.pent = frames_rgb(raw, PENT_AERIAL["key"], PENT_AERIAL["src"], n, PENT_AERIAL["crop"], (2 * r, 2 * r))
        palm = frames_rgb(raw, PALMS["key"], PALMS["src"], 1, PALMS["crop"], PALMS["size"])[0]
        palm_a = np.clip((0.55 - bw(palm.astype(np.float32))) / 0.25, 0, 1)
        self.palm_a = np.asarray(Image.fromarray((palm_a * 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(2))) / 255.0
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        cx0, cy0, cw, ch = CARD
        self.yy = yy
        self.in_card = (xx >= cx0) & (xx < cx0 + cw) & (yy >= cy0) & (yy < cy0 + ch)
        self.circ = np.hypot(xx - CIRCLE[0], yy - CIRCLE[1]) <= r
        self.vign = 1 - 0.55 * np.clip(np.hypot((xx - 960) / 960, (yy - 540) / 540) - 0.35, 0, 1)

    def frame(self, f):
        i = COLLAGE_SKIP + (f - F0)
        cx0, cy0, cw, ch = CARD
        r = CIRCLE[2]
        yy = self.yy
        card = np.full((H, W), 0.74, np.float32) - 0.06 * (yy - cy0) / ch
        disc = bw(self.pent[i].astype(np.float32)) * 0.48
        sub = card[CIRCLE[1] - r:CIRCLE[1] + r, CIRCLE[0] - r:CIRCLE[0] + r]
        m = self.circ[CIRCLE[1] - r:CIRCLE[1] + r, CIRCLE[0] - r:CIRCLE[0] + r]
        sub[m] = disc[m]
        ph, pw = self.palm_a.shape
        for pa_src, (px0, py0) in ((self.palm_a, (cx0 - 70, cy0 - 60)), (self.palm_a[::-1, :], (cx0 - 150, cy0 + ch - 330))):
            reg = card[py0:py0 + ph, px0:px0 + pw]
            pa = pa_src[: reg.shape[0], : reg.shape[1]] * 0.9
            reg[:] = reg * (1 - pa) + 0.12 * pa
        hx, hy, hh = PALMER_CARD["head"]
        s_p = PALMER_CARD["height"] / hh
        im = Image.fromarray(self.palmer[min(i, len(self.palmer) - 1)])
        im = im.resize((round(im.width * s_p), round(im.height * s_p)), Image.LANCZOS)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        layer.paste(im, (round(PALMER_CARD["at"][0] - hx * s_p), round(PALMER_CARD["at"][1] - hy * s_p)), im)
        la = np.asarray(layer).astype(np.float32)
        a = la[..., 3] / 255.0
        pl = bw(la[..., :3])
        body = np.clip((yy - BODY_DARK[0]) / (BODY_DARK[1] - BODY_DARK[0]), 0, 1)
        pl = pl * (1 - body) + (0.04 + 0.30 * pl) * body
        card = card * (1 - a) + pl * a
        card = np.where(self.in_card, card, 0.0)
        big = Image.fromarray((np.clip(card, 0, 1) * 255).astype(np.uint8)).resize((round(W * 2.3), round(H * 2.3)))
        big = big.crop(((big.width - W) // 2, (big.height - H) // 2, (big.width - W) // 2 + W, (big.height - H) // 2 + H))
        bgv = np.asarray(big.filter(ImageFilter.GaussianBlur(22))).astype(np.float32) / 255.0 * 0.45 + 0.07
        tone = np.where(self.in_card, card, bgv) * self.vign
        tone = push(tone, 1 + 0.035 * (f - F0) / (127 - F0))
        tone = dot_screen(tone, mix=0.30, seed=1000 + f)  # lighter than before: the reference's 5 px / 30 deg screen
        return np.repeat(tone[..., None], 3, axis=2)


# =============================== the whole scene ===============================
def build_scene(raw, work, out, cast):
    col = Collage(raw, work)
    walks = {name: load_walk(raw, work, name) for name in sorted({wk["walk"] for wk in cast})}
    P = paper()
    lines = rough_lines()
    pent_full = np.asarray(Image.open("assets/img/l02-pentagon.png").convert("RGBA")).astype(np.float32) / 255.0
    s = PENT_W / pent_full.shape[1]
    pim = Image.fromarray((pent_full * 255).astype(np.uint8), "RGBA")
    pent = np.asarray(pim.resize((round(pim.width * s), round(pim.height * s)), Image.LANCZOS)).astype(np.float32) / 255
    ew = edge_weight()[..., None]
    cell_mask = {}
    for (r, c) in CELLS:
        m = np.zeros((H, W), bool)
        xs, ys = (0,) + GX + (W,), (0,) + GY + (H,)
        m[ys[r]:ys[r + 1], xs[c]:xs[c + 1]] = True
        cell_mask[(r, c)] = m
    enc = encoder(out)
    for f in range(F0, F1):
        new = grid_frame(f, P, lines, pent, walks, cast) if f >= FLASH else None
        if new is not None and f in VIG:
            new = new * (1 - VIG[f] * ew)
        if f < FLASH:
            frame = col.frame(f)
        elif f < 128:
            old = col.frame(f)
            if f >= OLD_DARK_FROM:
                old = old * 0.55
            show = np.zeros((H, W), bool)
            if f == FLASH:
                show |= cell_mask[(0, 1)]
                new = np.clip(new * 1.12, 0, 1)
            elif f == OLD_DARK_FROM:
                show |= cell_mask[(0, 1)]
            for cell, fr in CELLS.items():
                if f >= fr:
                    show |= cell_mask[cell]
            frame = np.where(show[..., None], new, old)
        else:
            frame = new
        enc.stdin.write((np.clip(frame, 0, 1) * 255).round().astype(np.uint8).tobytes())
        if f % 10 == 0:
            print("frame", f)
    enc.stdin.close()
    enc.wait()
    print("wrote", out, F1 - F0, "frames")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", help="footage folder")
    ap.add_argument("--work", default="/tmp/l02-work")
    ap.add_argument("--only", default="pentagon,screen,scene")
    ap.add_argument("--cast", default="different,same", help="different (TED, The Circuit, 60 Minutes), same (TED x3)")
    args = ap.parse_args()
    os.makedirs(args.work, exist_ok=True)
    if "pentagon" in args.only:
        build_pentagon("assets/img/l02-pentagon-source.png", "assets/img/l02-pentagon.png", args.work)
    if "screen" in args.only:
        build_screen("assets/img/l02-screen.png")
    if "scene" in args.only:
        if not args.raw:
            ap.error("--raw is required for the scene")
        for name in args.cast.split(","):
            build_scene(args.raw, args.work, OUT[name], CAST[name])


if __name__ == "__main__":
    main()
