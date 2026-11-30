#!/usr/bin/env python3
"""Every picture and sound the scene uses, made from the user's Drive files (downloaded to SRC):

  img/<photo>.jpg      the seven Ashton photos, cropped to the polaroid's photo layer (644 x 657.5 units, 2 px a unit)
  img/tile_<brand>.png the four brand tiles at the same size: Skype's white S on Skype blue, Spotify's icon on black,
                       Uber's white wordmark on black, Airbnb's white Belo on coral
  clips/card.mp4       the card's talking head: CNBC's Sound Ventures interview 1:20-1:28, cropped above its banners
  audio/vo_scene.wav   the voiceover's line, 8.000 s from 17.78 s ("He's been so early ... Airbnb")

Run: python3 -I tools/assets.py <SRC dir> [names...]
"""
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

SRC = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "assets"))
PW, PH = 1288, 1315                                         # the photo layer: 644 x 657.5 units at 2 px a unit

# photo -> (source file, crop centre x, y as fractions, crop height as a fraction of the image height)
PHOTOS = {
    "p_disrupt_closeup": ("p_disrupt11_speaking.jpg", 0.47, 0.50, 0.86),
    "p_plaid_jacket": ("p_plaid_jacket.jpg", 0.47, 0.50, 1.00),
    "p_yc_stage": ("p_yc_stage.jpg", 0.40, 0.50, 1.00),
    "p_with_arrington": ("p_with_arrington.jpg", 0.50, 0.52, 0.96),
    "p_fedora": ("p_fedora.jpg", 0.43, 0.50, 1.00),
    "p_with_oseary": ("p_with_oseary.jpg", 0.53, 0.50, 1.00),
    "p_omr_stage": ("p_omr_stage.jpg", 0.50, 0.50, 1.00),
}


def crop_cover(im, cx, cy, hfrac, w, h):
    H0, W0 = im.shape[:2]
    ch = H0 * hfrac
    cw = ch * w / h
    if cw > W0:
        cw, ch = W0, W0 * h / w
    x0 = int(np.clip(cx * W0 - cw / 2, 0, W0 - cw))
    y0 = int(np.clip(cy * H0 - ch / 2, 0, H0 - ch))
    return cv2.resize(im[y0:y0 + int(ch), x0:x0 + int(cw)], (w, h), interpolation=cv2.INTER_AREA)


def photos():
    os.makedirs(f"{OUT}/img", exist_ok=True)
    for name, (f, cx, cy, hf) in PHOTOS.items():
        im = crop_cover(cv2.imread(f"{SRC}/{f}"), cx, cy, hf, PW, PH).astype(np.float32)
        # a light print look so digital photos sit with the aged paper (as the reference's film stills do): a little
        # less saturation, the blacks lifted a touch, a faint warmth
        g = im @ np.float32([0.114, 0.587, 0.299])
        im = g[..., None] + (im - g[..., None]) * 0.88
        im = im * (1 - 6 / 255) + 6
        im = im * np.float32([0.97, 1.0, 1.03])                 # BGR: a touch less blue, a touch more red
        cv2.imwrite(f"{OUT}/img/{name}.jpg", np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
        print(f"   {name}.jpg from {f}")


def rgb(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float32)


def background_mask(img, thr=236):
    """the white page around a logo: white pixels connected to the border"""
    white = (img.min(axis=2) >= thr).astype(np.uint8)
    h, w = white.shape
    mask = np.zeros((h + 2, w + 2), np.uint8)
    out = white.copy()
    for seed in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if out[seed[1], seed[0]] == 1:
            cv2.floodFill(out, mask, seed, 2)
    return (out == 2)


def place(tile, mark_rgb, mark_a, width_frac, cy_frac=0.5):
    """a mark (colour + alpha, any size) centred on the tile at a fraction of its width"""
    h0, w0 = mark_a.shape
    w = int(PW * width_frac)
    h = int(round(h0 * w / w0))
    m_rgb = cv2.resize(mark_rgb, (w, h), interpolation=cv2.INTER_AREA)
    m_a = cv2.resize(mark_a, (w, h), interpolation=cv2.INTER_AREA)[..., None]
    x0, y0 = (PW - w) // 2, int(PH * cy_frac - h / 2)
    reg = tile[y0:y0 + h, x0:x0 + w]
    tile[y0:y0 + h, x0:x0 + w] = reg * (1 - m_a) + m_rgb * m_a
    return tile


def trim(a, *imgs, pad=4):
    ys, xs = np.where(a > 0.02)
    y0, y1, x0, x1 = max(0, ys.min() - pad), ys.max() + pad + 1, max(0, xs.min() - pad), xs.max() + pad + 1
    return [a[y0:y1, x0:x1]] + [i[y0:y1, x0:x1] for i in imgs]


def gradient(top, bottom):
    t = np.linspace(0, 1, PH, dtype=np.float32)[:, None, None]
    return np.float32(top) * (1 - t) + np.float32(bottom) * t * np.ones((1, PW, 1), np.float32)


def tiles():
    os.makedirs(f"{OUT}/img", exist_ok=True)
    # Skype: the white S of its 2019 icon, on Skype blue
    im = rgb(f"{SRC}/logo_skype_icon.png")
    badge = ~background_mask(im)
    badge = cv2.erode(badge.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    core = ((im[..., 0] > 128) & badge).astype(np.uint8)       # the S: the white inside the blue badge
    n, lab, st, _ = cv2.connectedComponentsWithStats(core)
    big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    near = cv2.dilate((lab == big).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
    a = np.clip((im[..., 0] - 40) / (255 - 40), 0, 1) * near
    a, = trim(a)
    tile = gradient([0, 175, 240], [0, 120, 212])
    tile = place(tile, np.full(a.shape + (3,), 255, np.float32), a, 0.36)
    Image.fromarray(np.clip(tile, 0, 255).astype(np.uint8)).save(f"{OUT}/img/tile_skype.png")
    # Spotify: its green icon (circle with the black waves) on near-black
    im = rgb(f"{SRC}/logo_spotify_icon.png")
    a = (~background_mask(im)).astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), 1.0)
    a, c = trim(a, im)
    tile = np.full((PH, PW, 3), 18, np.float32)
    tile = place(tile, c, a, 0.56)
    Image.fromarray(np.clip(tile, 0, 255).astype(np.uint8)).save(f"{OUT}/img/tile_spotify.png")
    # Uber: the wordmark in white on black
    im = rgb(f"{SRC}/logo_uber_wordmark.png")
    a = np.clip(1 - im.mean(axis=2) / 255, 0, 1)
    a, = trim(a)
    tile = np.zeros((PH, PW, 3), np.float32)
    tile = place(tile, np.full(a.shape + (3,), 255, np.float32), a, 0.66)
    Image.fromarray(np.clip(tile, 0, 255).astype(np.uint8)).save(f"{OUT}/img/tile_uber.png")
    # Airbnb: the Belo in white on Rausch coral (from the clean lockup; the icon file has a checkerboard baked in)
    im = rgb(f"{SRC}/logo_airbnb_wordmark.png")
    a = np.clip((255 - im[..., 1]) / (255 - 90), 0, 1)
    cols = np.where(a.max(axis=0) > 0.3)[0]
    gaps = np.where(np.diff(cols) > 20)[0]                      # the first gap after the Belo
    a = a[:, :cols[gaps[0]] + 1] if len(gaps) else a
    a, = trim(a)
    tile = gradient([255, 90, 95], [240, 70, 82])
    tile = place(tile, np.full(a.shape + (3,), 255, np.float32), a, 0.44)
    Image.fromarray(np.clip(tile, 0, 255).astype(np.uint8)).save(f"{OUT}/img/tile_airbnb.png")
    print("   tile_skype.png tile_spotify.png tile_uber.png tile_airbnb.png")


def card():
    os.makedirs(f"{OUT}/clips", exist_ok=True)
    # 1920x1080 at 29.97: Ashton's head and shoulders, the crop's bottom (760) above the lower thirds (770-924)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "80.0", "-t", "8.4", "-i", f"{SRC}/clip_soundventures.mp4",
                    "-vf", "crop=864:740:578:20,fps=30", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "14",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", f"{OUT}/clips/card.mp4"], check=True)
    print("   clips/card.mp4 (864 x 740, 30 fps, 8.4 s)")


def audio():
    os.makedirs(f"{OUT}/audio", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "17.78", "-t", "8.0", "-i", f"{SRC}/vo.mp3",
                    "-af", "afade=t=in:d=0.006,afade=t=out:st=7.985:d=0.015", "-ar", "48000", "-ac", "2",
                    f"{OUT}/audio/vo_scene.wav"], check=True)
    print("   audio/vo_scene.wav (17.78 s + 8.000 s of the voice file)")


ALL = {"photos": photos, "tiles": tiles, "card": card, "audio": audio}
if __name__ == "__main__":
    for n in sys.argv[2:] or list(ALL):
        ALL[n]()
