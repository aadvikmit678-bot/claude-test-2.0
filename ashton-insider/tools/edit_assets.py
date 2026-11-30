#!/usr/bin/env python3
"""Stills and sound for the 0-25.8 s edit (Raw Canvas black #080808 and mint #C9F9B8), into assets/edit/:

  print_*.jpg      "his name is ashton kutcher": black-and-white prints with a white border, face-centred 4:5
  stage_*.jpg      "but in real life ... investors in tech": 9:16 crops with room for a slow push
  nyse_mint.jpg    "insider trading": the NYSE floor in a black-to-mint duotone, 9:16
  wall_*.jpg       the polaroid wall's other photos (1288 x 1315, the polaroid's photo layer)
  tile_sv.png      Sound Ventures' mark in white on near-black (a wall polaroid)
  anthropic_white.png  Anthropic's wordmark in white on transparent (the investment card)
  vo_edit.wav      the voice file 0-25.8 s (to just after "Airbnb")

Run: python3 -I tools/edit_assets.py <SRC dir> <SRC2 dir>
"""
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

SRC, SRC2 = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "assets", "edit"))
os.makedirs(OUT, exist_ok=True)
MINT = np.float32([201, 249, 184])
INK = np.float32([8, 8, 8])
HAAR = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")


def face_centre(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    s = 800 / max(g.shape)
    small = cv2.resize(g, None, fx=s, fy=s)
    faces = HAAR.detectMultiScale(small, 1.1, 5, minSize=(30, 30))
    if len(faces) == 0:
        return None
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    return (x + w / 2) / s, (y + h / 2) / s, h / s


def crop_at(img, cx, cy, w_out, h_out, zoom=1.0):
    H, W = img.shape[:2]
    ar = w_out / h_out
    ch = min(H, W / ar) / zoom
    cw = ch * ar
    x0 = int(np.clip(cx - cw / 2, 0, W - cw))
    y0 = int(np.clip(cy - ch / 2, 0, H - ch))
    return cv2.resize(img[y0:y0 + int(ch), x0:x0 + int(cw)], (w_out, h_out), interpolation=cv2.INTER_AREA)


def bw(img, contrast=1.18, lift=6):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = np.clip((g - 128) * contrast + 128, 0, 255)
    g = g * (1 - lift / 255) + lift
    return cv2.cvtColor(g.astype(np.uint8), cv2.COLOR_GRAY2BGR)


def prints():
    """black-and-white prints, face a third from the top, with a thin white border"""
    for name, (f, zoom) in {"beanie": ("por_beanie.jpg", 1.0), "eu": ("por_eu.jpg", 1.0), "floral": ("por_floral.jpg", 1.0),
                            "saopaulo": ("por_saopaulo.jpg", 1.0), "shankbone": ("por_shankbone.jpg", 1.25),
                            "usaf": ("por_usaf.jpg", 1.0), "whitecap": ("por_whitecap.jpg", 1.0),
                            "dog": ("por_dog.jpg", 1.6), "sunglasses": ("por_sunglasses.jpg", 1.3)}.items():
        img = cv2.imread(f"{SRC2}/{f}")
        fc = face_centre(img)
        H, W = img.shape[:2]
        cx, cy = (fc[0], fc[1] + 0.12 * min(H, W / 0.8) / zoom) if fc else (W / 2, H / 2)
        im = bw(crop_at(img, cx, cy, 760, 950, zoom))
        im = cv2.copyMakeBorder(im, 22, 22, 22, 22, cv2.BORDER_CONSTANT, value=(236, 236, 236))
        cv2.imwrite(f"{OUT}/print_{name}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("   prints")


def stages():
    for name, f, cx, cy in (("closeup", f"{SRC}/p_disrupt11_speaking.jpg", 0.47, 0.42),
                            ("tc50", f"{SRC2}/stage_tc50.jpg", 0.76, 0.55)):
        img = cv2.imread(f)
        H, W = img.shape[:2]
        im = crop_at(img, cx * W, cy * H, 1188, 2112)
        cv2.imwrite(f"{OUT}/stage_{name}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("   stages")


def nyse():
    img = cv2.imread(f"{SRC2}/nyse_bw.jpg")
    H, W = img.shape[:2]
    im = crop_at(img, 0.5 * W, 0.5 * H, 1188, 2112)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    g = np.clip((g - 0.5) * 1.25 + 0.5, 0, 1) ** 1.35            # deep blacks, the floor's lights in mint
    rgb = INK[None, None] * (1 - g[..., None]) + MINT[None, None] * g[..., None]
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(f"{OUT}/nyse_mint.jpg", quality=90)
    print("   nyse_mint.jpg")


def wall():
    PW, PH = 1288, 1315
    for name, f, cx, cy in (("boards", f"{SRC2}/nyse_boards.jpg", 0.5, 0.5), ("tc50", f"{SRC2}/stage_tc50.jpg", 0.72, 0.55),
                            ("bill", f"{SRC2}/bill100.jpg", 0.55, 0.5), ("office", f"{SRC2}/anthropic_office.jpg", 0.42, 0.55),
                            ("battlefield", f"{SRC2}/stage_disrupt19.jpg", 0.5, 0.5),
                            ("oseary", f"{SRC}/p_with_oseary.jpg", 0.53, 0.5)):
        img = cv2.imread(f)
        H, W = img.shape[:2]
        im = crop_at(img, cx * W, cy * H, PW, PH).astype(np.float32)
        g = im @ np.float32([0.114, 0.587, 0.299])
        im = g[..., None] + (im - g[..., None]) * 0.88
        im = im * (1 - 6 / 255) + 6
        cv2.imwrite(f"{OUT}/wall_{name}.jpg", np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    # Sound Ventures' mark, white on near-black
    im = np.asarray(Image.open(f"{SRC2}/sv_icon.png").convert("RGB")).astype(np.float32)
    a = np.clip(1 - im.mean(axis=2) / 255, 0, 1)
    ys, xs = np.where(a > 0.05)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    w = int(PW * 0.40)
    h = int(round(a.shape[0] * w / a.shape[1]))
    a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    tile = np.full((PH, PW, 3), 14, np.float32)
    x0, y0 = (PW - w) // 2, (PH - h) // 2
    tile[y0:y0 + h, x0:x0 + w] = tile[y0:y0 + h, x0:x0 + w] * (1 - a[..., None]) + MINT * a[..., None]
    Image.fromarray(tile.astype(np.uint8)).save(f"{OUT}/tile_sv.png")
    print("   wall_*.jpg tile_sv.png")


def anthropic():
    im = np.asarray(Image.open(f"{SRC2}/anthropic_white.png").convert("RGB")).astype(np.float32)
    a = np.clip((255 - im.mean(axis=2)) / (255 - 31), 0, 1)     # the letters are (31, 31, 30) on white
    ys, xs = np.where(a > 0.05)
    a = a[max(0, ys.min() - 2):ys.max() + 3, max(0, xs.min() - 2):xs.max() + 3]
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = 255
    out[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(f"{OUT}/anthropic_white.png")
    print(f"   anthropic_white.png {out.shape[1]}x{out.shape[0]}")


def audio():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{SRC}/vo.mp3", "-t", "25.8", "-af",
                    "afade=t=out:st=25.75:d=0.05", "-ar", "48000", "-ac", "2", f"{OUT}/vo_edit.wav"], check=True)
    print("   vo_edit.wav (0-25.8 s)")


if __name__ == "__main__":
    ALL = {f.__name__: f for f in (prints, stages, nyse, wall, anthropic, audio)}
    for n in sys.argv[3:] or list(ALL):
        ALL[n]()
