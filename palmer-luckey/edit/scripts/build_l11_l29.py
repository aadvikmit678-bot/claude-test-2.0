#!/usr/bin/env python3
"""L11-L29 of the Palmer Luckey edit ("At 21, Zuckerberg buys the whole thing..." to "...military headsets with
him."), VO 32.3333-79.8 s, in the style of the reel https://www.instagram.com/reel/DgGB0i9znBM/ (measured frame by
frame; notes/L11-L29.md).

Bakes the footage track assets/video/l11-l29.mp4: 1424 frames at 30 fps, frame i = VO frame 970 + i. Shots cut on the
words (Palmer on camera wherever the line allows), black and cream cards for the caption-only beats, a light-grey
"gallery" with framed shots cycling every 4 frames, and the reference's cut effects: 2-frame negative flashes,
1-frame glitch rectangles, zoom-blur whips and light leaks. The captions are HTML: compositions/l11-l29.html.

Usage (from palmer-luckey/edit):
  python3 scripts/build_l11_l29.py --raw <Palmer footage folder> --cine <cinematic clips folder> [--work <dir>]
"""
import argparse
import os
import subprocess

import cv2
import numpy as np

FPS = 30
W, H = 1920, 1080
F0 = 970  # VO frame of the section's first frame (32.3333 s)
WORK = "/tmp/l11-work"
N = 1424  # to 79.8 s

CINE = {  # short names for the clips from the Jamie Dimon / Larry Fink drives
    "mpile25": "b_MPILE_25_180.mp4",
    "mpile200": "b_MPILE_200_120.mp4",
    "money95": "b_MONEY_95_134.mp4",
    "fallcash": "b_money_can_be_used_in_difference_effect_in_bg_less_opacity._bklend.mp4",
    "supercar": "c____Create_Opportunities__Not_Excuses__Online_Income___Success_Mindset__0-13.7s_..mp4",
    "leak": "b_Pinterest_video__890094313847377302__0-1.267s_.mp4",
}


def fr(t):
    """VO seconds -> section frame index."""
    return int(round(t * FPS)) - F0


# (VO start, VO end, kind, source, source in-point, options)
# kinds: clip | black | cream | gallery | montage. Options: crop=(x, y, w, h) in source px, z=(z0, z1) push,
# focus=(fx, fy) push centre in output px, unfade=True (TED walk-off fades to black: undo it)
SHOTS = [
    (32.3333, 33.400, "clip", "min60_auto", 477.6, dict(crop=(300, 60, 1600, 900), z=(1.0, 1.06))),  # At 21: Palmer on stage at the Oculus launch (60 Minutes bug cropped)
    (33.400, 34.000, "clip", "circuit", 333.0, dict(crop=(0, 0, 1760, 990), z=(1.05, 1.0))),  # Zuckerberg in the Rift
    (34.000, 34.733, "clip", "wsj", 95.6, dict(crop=(480, 90, 1230, 692), z=(1.0, 1.05), dim=0.85)),  # Palmer, press flashes
    (34.733, 35.000, "black", None, 0, {}),  # "for"
    (35.000, 35.633, "clip", "cine:mpile25", 0.0, dict(z=(1.0, 1.08), dim=0.62)),  # $2 billion
    (35.633, 36.600, "clip", "cine:mpile200", 0.0, dict(z=(1.04, 1.12), dim=0.62)),
    (36.600, 37.433, "gallery", None, 0, {}),  # That's where the story
    (37.433, 38.967, "cream", None, 0, {}),  # was supposed to end.
    (38.967, 39.867, "clip", "wsj", 102.5, dict(crop=(320, 0, 1380, 776), z=(1.0, 1.06))),  # 24: Palmer, 2017
    (39.867, 40.567, "clip", "cine:fallcash", 3.0, dict(z=(1.0, 1.06), dim=0.8)),  # rich
    (40.567, 41.167, "clip", "cine:supercar", 8.6, dict(z=(1.0, 1.04))),  # a couple of Lambos
    (41.167, 41.767, "clip", "cine:supercar", 9.6, dict(z=(1.04, 1.0))),
    (41.767, 42.967, "clip", "circuit", 195.0, dict(crop=(0, 0, 1760, 990), z=(1.0, 1.05))),  # never work again: his Autopia car
    (42.967, 43.533, "black", None, 0, {}),  # But instead of
    (43.533, 44.200, "clip", "circuit", 303.0, dict(crop=(0, 0, 1760, 990), z=(1.0, 1.05))),  # retiring: palms, Newport
    (44.200, 44.867, "clip", "circuit", 368.6, dict(crop=(0, 0, 1760, 990), z=(1.0, 1.05))),  # to a beach: his beach house
    (44.867, 45.633, "clip", "jakepaul", 50.8, dict(z=(1.0, 1.05))),  # Palmer takes his
    (45.633, 46.100, "clip", "ted", 914.9, dict(crop=(900, 300, 960, 540), unfade=True)),  # flip-flops
    (46.100, 46.967, "clip", "circuit", 489.0, dict(crop=(300, 140, 1280, 720), z=(1.0, 1.06))),  # the Pentagon
    (46.967, 47.433, "clip", "edit1", 29.1, dict(z=(1.0, 1.05))),  # and starts: robot arms
    (47.433, 47.933, "clip", "bluechip", 58.0, dict(z=(1.0, 1.04))),  # building
    (47.933, 48.867, "montage", None, 0, dict(items=[  # weapons: 4-frame cuts
        ("wsj", 5.0, (200, 160, 1440, 810)), ("bolt", 122.0), ("jakepaul", 26.2), ("edit_montage", 7.0), ("shock_vfx", 16.5),
        ("montage2", 7.5), ("bolt", 124.5)])),
    (48.867, 49.733, "clip", "jakepaul", 237.9, dict(z=(1.0, 1.05))),  # He names the company
    (49.733, 50.033, "clip", "min60_auto", 367.4, dict(crop=(130, 190, 1580, 889), z=(1.0, 1.03))),  # ANDURIL sign
    (50.033, 50.600, "clip", "edit_montage", 1.0, dict(z=(1.0, 1.04))),  # Anduril logo
    (50.600, 51.300, "clip", "ironman_cave", 2.0, dict(z=(1.0, 1.05))),  # after the sword
    (51.300, 52.133, "clip", "ironman_cave", 21.0, dict(z=(1.0, 1.06))),  # Lord of the Rings: the forge
    (52.133, 52.900, "clip", "ironman_cave", 29.0, dict(z=(1.0, 1.05))),  # broken
    (52.900, 54.267, "clip", "ironman_cave", 36.0, dict(z=(1.0, 1.12))),  # forged again
    (54.267, 54.933, "clip", "bolt", 45.0, dict(crop=(360, 0, 1560, 878), z=(1.0, 1.04))),  # built drones (its own corner text cropped)
    (54.933, 55.633, "clip", "bolt", 111.7, dict(z=(1.0, 1.04))),  # that hunt
    (55.633, 56.300, "clip", "bolt", 121.8, dict(z=(1.0, 1.05))),  # on their own
    (56.300, 56.967, "clip", "montage2", 1.3, dict(z=(1.0, 1.04), dim=0.85)),  # towers
    (56.967, 57.933, "clip", "wsj", 127.9, dict(crop=(20, 75, 1690, 951), z=(1.0, 1.06), dim=0.6)),  # that never sleep
    (57.933, 58.700, "clip", "jakepaul", 24.8, dict(z=(1.0, 1.03))),  # fighter jets
    (58.700, 59.233, "clip", "jakepaul", 25.4, dict(z=(1.0, 1.04))),  # with no
    (59.233, 60.067, "clip", "jakepaul", 26.0, dict(z=(1.0, 1.05))),  # pilots
    (60.067, 60.567, "black", None, 0, {}),  # And one
    (60.567, 61.300, "clip", "min60_auto", 222.6, dict(crop=(290, 160, 1600, 900), z=(1.0, 1.05))),  # brain: Lattice, Palmer at the wall
    (61.300, 62.333, "clip", "edit_montage", 13.0, dict(z=(1.0, 1.05), dim=0.85)),  # running all of it
    (62.333, 63.033, "clip", "circuit", 495.0, dict(crop=(300, 140, 1280, 720), z=(1.0, 1.05))),  # Silicon Valley
    (63.033, 63.633, "clip", "circuit", 339.45, dict(crop=(0, 90, 1760, 990), z=(1.0, 1.04))),  # hated it: Palmer (Circuit 5:40)
    (63.633, 63.933, "clip", "circuit", 891.0, dict(crop=(0, 0, 1760, 990), z=(1.04, 1.08), dim=0.85)),  # the Google protest sign, no caption
    (63.933, 64.467, "clip", "jakepaul", 466.0, dict(z=(1.0, 1.04))),  # but Palmer
    (64.467, 65.400, "clip", "min60_putin", 639.0, dict(crop=(130, 0, 1580, 889), z=(1.0, 1.04))),  # didn't care
    (65.400, 66.533, "clip", "circuit", 1369.0, dict(crop=(0, 0, 1760, 990), z=(1.0, 1.05))),  # He goes toe to toe
    (66.533, 67.467, "clip", "min60_auto", 399.8, dict(crop=(500, 379, 1000, 562), z=(1.0, 1.06))),  # Lockheed
    (67.467, 67.867, "clip", "min60_auto", 400.6, dict(crop=(550, 234, 900, 506), z=(1.0, 1.04))),  # Boeing
    (67.867, 68.300, "clip", "min60_auto", 401.0, dict(crop=(640, 0, 720, 405), z=(1.0, 1.04))),  # Northrop
    (68.300, 68.967, "clip", "shock_vfx", 16.3, dict(z=(1.0, 1.05))),  # Grumman: B-2
    (68.967, 69.933, "clip", "edit2", 79.6, dict(crop=(0, 0, 1640, 922), z=(1.0, 1.05))),  # And guess what?
    (69.933, 70.567, "clip", "min60_auto", 701.0, dict(crop=(280, 150, 1600, 900), z=(1.0, 1.04))),  # He beats: the Fury in the hangar, under the flag
    (70.567, 71.433, "clip", "jakepaul", 322.3, dict(z=(1.0, 1.05))),  # all of them: Palmer by the Fury
    (71.433, 72.200, "clip", "circuit", 555.0, dict(crop=(0, 0, 1760, 990), z=(1.0, 1.05))),  # Peter Thiel's
    (72.200, 72.900, "clip", "circuit", 543.0, dict(crop=(880, 60, 880, 495), z=(1.0, 1.05))),  # Founders Fund
    (72.900, 73.567, "clip", "cine:money95", 0.0, dict(z=(1.0, 1.05), dim=0.7)),  # backed the company
    (73.567, 74.733, "clip", "circuit", 645.0, dict(crop=(0, 0, 1760, 990), z=(1.0, 1.05))),  # and military contracts
    (74.733, 75.167, "clip", "fact", 0.5, dict(z=(1.0, 1.04))),  # started: Arsenal-1
    (75.167, 76.333, "clip", "cine:fallcash", 6.0, dict(z=(1.0, 1.08), dim=0.7)),  # rolling in
    (76.333, 77.333, "clip", "min60_auto", 518.0, dict(crop=(290, 190, 1520, 855), z=(1.0, 1.05))),  # And Zuckerberg?
    (77.333, 78.300, "clip", "jakepaul", 498.6, dict(z=(1.0, 1.04))),  # He came back to build
    (78.300, 78.767, "clip", "ted", 328.4, dict(z=(1.0, 1.05))),  # military headsets
    (78.767, 79.333, "clip", "ted", 329.0, dict(z=(1.0, 1.04))),
    (79.333, 79.800, "clip", "nightvision", 27.0, dict(z=(1.0, 1.04))),  # with him
]
# gallery items: (source, in-point, crop x, y, w, h): crops of Oculus-era footage, no channel logos, shown 1120x920.
# The phrase, at the reference's 100 px, grows to 1063 px wide; the later items, which carry all of it, are the darker ones.
GALLERY = [("wsj", 91.8, (300, 170, 1047, 860)),  # young Palmer, Oculus founder (Kickstarter interview), titles cropped
           ("min60_auto", 487.0, (440, 80, 1217, 1000)),  # Forbes 30 under 30
           ("circuit", 316.5, (380, 80, 1217, 1000)),  # the DK1 on his head
           ("min60_auto", 476.2, (480, 80, 1217, 1000)),  # Palmer in the Rift
           ("circuit", 327.5, (380, 80, 1217, 1000)),  # the press pack
           ("circuit", 315.0, (0, 80, 1217, 1000))]  # young Palmer holding the DK1, held to the cut

# cut effects, at VO seconds
NEGATIVE = [(34.667, 2), (46.100, 2), (52.500, 2), (69.933, 2), (76.333, 2)]  # (start, frames)
GLITCH = [40.567, 52.567, 62.333, 66.533, 73.000]  # one frame each
WHIP = [47.433, 57.933, 73.567]  # zoom-blur across the cut
LEAK = [35.000, 50.033, 70.567, 76.333]  # light leak (screen)


def src_path(raw, cine, key):
    if key.startswith("cine:"):
        return os.path.join(cine, CINE[key[5:]])
    return os.path.join(raw, f"{key}.mp4")


def read_frames(path, t0, n, crop=None, size=(W, H)):
    vf = ["fps=30"]
    if crop:
        x, y, w, h = crop
        vf.append(f"crop={w}:{h}:{x}:{y}")
    vf.append(f"scale={size[0]}:{size[1]}:flags=lanczos,setsar=1")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", path, "-an", "-vf", ",".join(vf),
                          "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    fs = np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0], 3)
    if len(fs) < n:  # source ran out: hold the last frame
        fs = np.concatenate([fs, np.repeat(fs[-1:], n - len(fs), axis=0)]) if len(fs) else np.zeros((n, size[1], size[0], 3), np.uint8)
    return fs[:n]


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def grade(f, i):
    """The footage look: a touch desaturated, a soft S-curve, fine grain. No vignette: no dark oval anywhere."""
    x = f.astype(np.float32) / 255.0
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    x = lum + 0.86 * (x - lum)
    x = x + 0.10 * (x - 0.5) * (1 - np.abs(2 * x - 1))  # gentle contrast, keeps the ends
    g = np.random.default_rng(10000 + i).normal(0, 0.016, (H // 2, W // 2, 1)).astype(np.float32)
    x = x + cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.clip(x * 255, 0, 255).astype(np.uint8)


def push(f, z, focus=None):
    if abs(z - 1) < 1e-4:
        return f
    fx, fy = focus or (W / 2, H / 2)
    M = np.float32([[z, 0, fx * (1 - z)], [0, z, fy * (1 - z)]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def ease(u):
    return 1 - (1 - u) ** 2


def black_frame(i):
    x = np.full((H, W, 3), 4, np.float32)
    x += np.random.default_rng(20000 + i).normal(0, 1.6, (H, W, 1))
    return np.clip(x, 0, 255).astype(np.uint8)


def cream_frame(i):
    """The reference's light card: flat warm off-white with paper grain, no darkening at the edges."""
    base = np.full((H, W, 3), [239, 236, 231], np.float32)
    base += np.random.default_rng(30000 + i).normal(0, 2.2, (H, W, 1))
    return np.clip(base, 0, 255).astype(np.uint8)


def gallery_bg():
    """A flat light-grey wall, no darkening at the edges."""
    return np.full((H, W, 3), [226, 226, 225], np.float32)


def build(raw, cine, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    # 1424 full-HD frames (~9 GB): kept on disk while the cut effects are applied
    frames = np.lib.format.open_memmap(os.path.join(WORK, "l11_frames.npy"), mode="w+", dtype=np.uint8, shape=(N, H, W, 3))
    filled = np.zeros(N, bool)
    for (t0, t1, kind, key, sin, opt) in SHOTS:
        a, b = fr(t0), fr(t1)
        n = b - a
        if kind == "black":
            for j in range(n):
                frames[a + j] = black_frame(a + j)
        elif kind == "cream":
            for j in range(n):
                frames[a + j] = cream_frame(a + j)
        elif kind == "gallery":
            # the reference's gallery: framed shots 85% of the frame high, centred on a flat light-grey wall, 4 frames each
            bg = gallery_bg()
            PH = 920
            pics = []
            for gk, gt, gc in GALLERY:
                pw = int(round(PH * gc[2] / gc[3]))
                f = read_frames(src_path(raw, cine, gk), gt, 8, crop=gc, size=(pw, PH))  # the last item plays on
                pics.append([q.astype(np.float32) * 0.8 for q in f])  # a touch darker, so the white words read
            for j in range(n):
                k = min(j // 4, len(pics) - 1)
                pic = pics[k][min(j - 4 * k, 7)]
                ph, pw = pic.shape[:2]
                x = bg.copy()
                y0, x0 = (H - ph) // 2, (W - pw) // 2
                x[y0:y0 + ph, x0:x0 + pw] = pic
                frames[a + j] = grade(np.clip(x, 0, 255).astype(np.uint8), a + j)
        elif kind == "montage":
            items = opt["items"]
            for j in range(n):
                k = min(j // 4, len(items) - 1)
                if j % 4 == 0 or j == 0:
                    ik, it = items[k][:2]
                    seg = read_frames(src_path(raw, cine, ik), it, 4, crop=items[k][2] if len(items[k]) > 2 else None)
                frames[a + j] = grade(push(seg[j % 4], 1.0 + 0.012 * (j % 4)), a + j)
        else:
            seg = read_frames(src_path(raw, cine, key), sin, n, crop=opt.get("crop"))
            if opt.get("unfade"):  # the TED talk fades out here: hold its brightness
                m0 = seg[0].astype(np.float32).mean()
                seg = np.stack([np.clip(q.astype(np.float32) * (m0 / max(q.astype(np.float32).mean(), 1)), 0, 255).astype(np.uint8) for q in seg])
            if opt.get("dim"):  # bright skies: bring them down so the white captions read
                seg = (seg.astype(np.float32) * opt["dim"]).astype(np.uint8)
            z0, z1 = opt.get("z", (1.0, 1.0))
            for j in range(n):
                z = z0 + (z1 - z0) * ease(j / max(n - 1, 1))
                frames[a + j] = grade(push(seg[j], z, opt.get("focus")), a + j)
        filled[a:b] = True
        print(f"{t0:7.3f}-{t1:7.3f} {kind:8s} {key or '':16s} frames {a}-{b - 1}")
    assert filled.all(), np.nonzero(~filled)[0][:10]

    # --- cut effects ---
    for t, k in NEGATIVE:  # inverted, a cool cast (the reference's 2-3 frame negatives)
        a = fr(t)
        for j in range(a, min(a + k, N)):
            x = 255 - frames[j].astype(np.float32)
            frames[j] = np.clip(x * np.array([0.86, 1.0, 1.06]) + np.array([0, 6, 10]), 0, 255).astype(np.uint8)
    rng = np.random.default_rng(77)
    for t in GLITCH:  # one frame: a displaced, brighter rectangle of the frame 3 later
        j = fr(t)
        src = frames[min(j + 3, N - 1)].astype(np.float32)
        w, h = int(rng.uniform(0.32, 0.5) * W), int(rng.uniform(0.3, 0.45) * H)
        x0, y0 = int(rng.uniform(0.15, 0.85) * W - w / 2), int(rng.uniform(0.25, 0.75) * H - h / 2)
        x0, y0 = max(0, min(W - w, x0)), max(0, min(H - h, y0))
        dx, dy = int(rng.uniform(-60, 60)), int(rng.uniform(-30, 30))
        sx0, sy0 = max(0, min(W - w, x0 + dx)), max(0, min(H - h, y0 + dy))
        patch = src[sy0:sy0 + h, sx0:sx0 + w]
        lum = patch.mean(axis=2, keepdims=True)
        patch = np.clip((lum + 0.5 * (patch - lum)) * 1.35 + 18, 0, 255)
        frames[j][y0:y0 + h, x0:x0 + w] = patch.astype(np.uint8)
    for t in WHIP:  # zoom blur across the cut: 2 frames either side
        c = fr(t)
        for j, s in ((c - 2, 0.45), (c - 1, 1.0), (c, 1.0), (c + 1, 0.45)):
            if 0 <= j < N:
                f = frames[j].astype(np.float32)
                acc = f.copy()
                for q in range(1, 7):
                    acc += push(frames[j], 1 + 0.035 * q * s).astype(np.float32)
                frames[j] = np.clip(acc / 7, 0, 255).astype(np.uint8)
    leak = read_frames(os.path.join(cine, CINE["leak"]), 0.0, 38)
    for t in LEAK:  # screen blend, fading out
        a = fr(t)
        for j in range(38):
            if a + j >= N:
                break
            k = 0.85 * (1 - j / 38) ** 1.5
            L = leak[j].astype(np.float32) / 255 * k
            x = frames[a + j].astype(np.float32) / 255
            frames[a + j] = np.clip((1 - (1 - x) * (1 - L)) * 255, 0, 255).astype(np.uint8)

    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", "30",
         "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264",
         "-preset", "slow", "-crf", "22", "-tune", "film", "-g", "30", "-colorspace", "bt709",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in frames:
        enc.stdin.write(f.tobytes())
    enc.stdin.close()
    enc.wait()
    print("wrote", out, N, "frames")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", required=True)
    ap.add_argument("--cine", required=True)
    ap.add_argument("--work", default="/tmp/l11-work")
    a = ap.parse_args()
    global WORK
    WORK = a.work
    os.makedirs(WORK, exist_ok=True)
    build(a.raw, a.cine, "assets/video/l11-l29.mp4")


if __name__ == "__main__":
    main()
