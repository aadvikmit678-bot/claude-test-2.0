"""v3 plates made from the Higgsfield generations (prompts in README.md) and from existing stills.

Usage (from cal-ai/):  HF=<folder with the Higgsfield PNGs> python3 -I tools/make_plates.py

  HF/rules_page.png   the handwritten rules page (GPT Image 2.6, 2688x1520)
  HF/ground_a.png     dark plaster texture
  HF/ground_b.png     dark rag-paper texture
  HF/faces.png        10 x 6 grid of portraits
  HF/ambulance.png    an ambulance at night (v3.2, for "die")

Writes:
  assets/img/rules_page.jpg, rules_blank.jpg   the page with and without its ink (the ink is lifted out with
                                               OpenCV inpainting, so the two plates line up to the pixel and
                                               the composition can write each line by revealing the first)
  tools/data/rules_lines.json                  each line's band and ink extent on the 1920x1080 plate
  assets/img/ground_a.jpg, ground_b.jpg        the textured dark grounds (no flat black frames)
  assets/clips/faces.mp4                       "Millions of people, not one": from one face out to all 60,
                                               through a barrel (fish-eye) lens, expo.out
  assets/img/slide_neg.jpg                     Seth's 2015 slide as a negative (white type on near-black),
                                               so the white captions can sit on it with no plate behind them
  assets/img/ambulance.jpg                     the ambulance, cropped to the frame
"""
import json, os, subprocess, sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HF = os.environ.get("HF")
if not HF:
    sys.exit("set HF to the folder with the Higgsfield PNGs")
IMG = os.path.join(HERE, "assets", "img")
CLIPS = os.path.join(HERE, "assets", "clips")
DATA = os.path.join(HERE, "tools", "data")


def to_frame(im):
    """2688x1520 -> 1920x1080 (scale to cover, centre crop)."""
    h, w = im.shape[:2]
    s = max(1920 / w, 1080 / h)
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    y0 = (im.shape[0] - 1080) // 2
    x0 = (im.shape[1] - 1920) // 2
    return im[y0:y0 + 1080, x0:x0 + 1920]


def rules():
    im = cv2.imread(os.path.join(HF, "rules_page.png"))
    H, W = im.shape[:2]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.medianBlur(cv2.resize(g, (W // 4, H // 4)).astype(np.uint8), 31)
    bg = cv2.resize(bg, (W, H)).astype(np.float32)
    ink = ((bg - g) > 22) & (bg > 120)              # clearly darker than the paper around it
    pen = np.zeros((H, W), np.uint8)
    cv2.line(pen, (1420, 1405), (2320, 925), 255, 120)   # the fountain pen stays
    area = np.zeros((H, W), np.uint8)
    cv2.rectangle(area, (430, 120), (2300, 1180), 255, -1)   # the written part of the page
    ink &= (pen == 0) & (area > 0)
    ink = cv2.morphologyEx(ink.astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    mask = cv2.dilate(ink, np.ones((11, 11), np.uint8))
    blank = cv2.inpaint(im, mask, 9, cv2.INPAINT_TELEA).astype(np.float32)
    # paper grain from a clean patch below the last line, mirror-tiled (no seams) over the filled strokes
    patch = im[1150:1406, 640:896].astype(np.float32)
    hp = patch - cv2.GaussianBlur(patch, (0, 0), 4)
    q = np.concatenate([np.concatenate([hp, hp[:, ::-1]], 1), np.concatenate([hp[::-1], hp[::-1, ::-1]], 1)], 0)
    tile = np.tile(q, (H // 512 + 1, W // 512 + 1, 1))[:H, :W]
    m = cv2.GaussianBlur(mask, (0, 0), 3).astype(np.float32)[..., None] / 255.0
    blank = np.clip(blank + m * tile, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(IMG, "rules_page.jpg"), to_frame(im), [cv2.IMWRITE_JPEG_QUALITY, 93])
    cv2.imwrite(os.path.join(IMG, "rules_blank.jpg"), to_frame(blank), [cv2.IMWRITE_JPEG_QUALITY, 93])
    # the lines: rows of ink on the 1920x1080 plate, split where a run of empty rows separates them
    m1 = to_frame(cv2.cvtColor(ink, cv2.COLOR_GRAY2BGR))[..., 0] > 0
    rows = m1.sum(axis=1)
    bands, start = [], None
    for y, n in enumerate(rows):
        if n > 3 and start is None:
            start = y
        elif n <= 3 and start is not None:
            if y - start > 12:
                bands.append([start, y])
            start = None
    merged = []
    for b in bands:          # descenders and the underline sit close below their line: merge gaps < 18 px
        if merged and b[0] - merged[-1][1] < 18:
            merged[-1][1] = b[1]
        else:
            merged.append(b)
    lines = []
    for y0, y1 in merged:
        cols = np.where(m1[y0:y1].sum(axis=0) > 0)[0]
        lines.append({"y0": int(y0) - 8, "y1": int(y1) + 8, "x0": int(cols.min()) - 10, "x1": int(cols.max()) + 12})
    names = ["company", "rules", "r1", "r2", "r3"]
    if len(lines) != len(names):
        sys.exit(f"expected 5 lines of ink, found {len(lines)}: {lines}")
    out = dict(zip(names, lines))
    json.dump(out, open(os.path.join(DATA, "rules_lines.json"), "w"), indent=1)
    print("rules plates;", out)


def grounds():
    for n in ("ground_a", "ground_b"):
        im = cv2.imread(os.path.join(HF, n + ".png"))
        cv2.imwrite(os.path.join(IMG, n + ".jpg"), to_frame(im), [cv2.IMWRITE_JPEG_QUALITY, 92])
        print("ground", n)


def ambulance():
    im = cv2.imread(os.path.join(HF, "ambulance.png"))
    cv2.imwrite(os.path.join(IMG, "ambulance.jpg"), to_frame(im), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("still ambulance")


def ease_expo_out(x):
    return 1 if x >= 1 else 1 - 2 ** (-10 * x)


def faces(n_frames=36, fps=30):
    """One face (row 3, column 4) to the whole grid in 0.6 s, expo.out, then a slow drift (1.2 s: v4's narrator
    at normal speed holds the shot 1.01 s); a barrel lens
    (r_src = r * (0.72 + 0.28 r^2), corners fixed) bulges the centre the whole time."""
    src = cv2.imread(os.path.join(HF, "faces.png"))
    src = to_frame(src)
    src = cv2.resize(src, (3840, 2160), interpolation=cv2.INTER_CUBIC)   # headroom for the first, closest frames
    H, W = 1080, 1920
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
    r2 = (nx * nx + ny * ny) / 2.0                       # 1 at the corners
    k = 0.72 + 0.28 * r2
    bx, by = nx * k, ny * k                              # barrel: sample nearer the centre near the centre
    # the face to start on: tile (col 3, row 2) of the 10 x 6 grid, in 0..1 plate coordinates
    fx, fy = (3 + 0.5) / 10, (2 + 0.5) / 6
    out = os.path.join(CLIPS, "faces.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                          "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-g", "12",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in range(n_frames):
        tt = f / fps
        e = ease_expo_out(min(1.0, tt / 0.6))
        zoom = 3.0 + (1.06 - 3.0) * e - 0.03 * max(0.0, tt - 0.6)
        cx = fx + (0.5 - fx) * e
        cy = fy + (0.5 - fy) * e
        # plate coords (0..1) for each output pixel: centre (cx, cy), half-extent 0.5 / zoom
        u = cx + bx * 0.5 / zoom
        v = cy + by * 0.5 / zoom
        mx = (u * 3840).astype(np.float32)
        my = (v * 2160).astype(np.float32)
        frame = cv2.remap(src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        p.stdin.write(frame.tobytes())
    p.stdin.close()
    p.wait()
    print("clip faces")


def slide_neg():
    im = cv2.imread(os.path.join(IMG, "slide_top.jpg")).astype(np.float32)
    neg = 255 - im
    # lift the black to the house near-black and soften the white type a touch
    neg = 20 + neg * (238 - 20) / 255
    cv2.imwrite(os.path.join(IMG, "slide_neg.jpg"), np.clip(neg, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print("still slide_neg")


if __name__ == "__main__":
    only = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--only=")), None)
    for name, fn in (("rules", rules), ("grounds", grounds), ("faces", faces), ("slide_neg", slide_neg),
                     ("ambulance", ambulance)):
        if only is None or name in only:
            fn()
