#!/usr/bin/env python3
"""The fill for the edit's big words (the reel fills its big words with a soft cloudy picture, e.g. "leads"):
soft mint clouds, 1080 x 1920, deterministic. Writes remotion/public/img/tex_mint.jpg.

Run: python3 -I tools/texture.py
"""
import os

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "remotion", "public", "img", "tex_mint.jpg"))
H, W = 1920, 1080
rng = np.random.default_rng(7)
acc = np.zeros((H, W), np.float32)
for cell, amp in ((420, 1.0), (180, 0.55), (70, 0.25), (24, 0.08)):      # cloud sizes in px, and their weight
    n = rng.random((H // cell + 3, W // cell + 3)).astype(np.float32)
    n = cv2.resize(n, ((W // cell + 3) * cell, (H // cell + 3) * cell), interpolation=cv2.INTER_CUBIC)
    acc += amp * n[cell:cell + H, cell:cell + W]
acc = cv2.GaussianBlur(acc, (0, 0), 6)
acc = (acc - acc.min()) / (acc.max() - acc.min())
acc = np.clip(acc * 0.85 + np.linspace(0.12, 0.0, W)[None, :] + np.linspace(0.0, 0.05, H)[:, None], 0, 1)
stops = np.float32([0.0, 0.3, 0.55, 0.8, 1.0])
rgb = np.float32([[95, 191, 106], [163, 236, 146], [201, 249, 184], [236, 255, 230], [255, 255, 255]])
img = np.stack([np.interp(acc, stops, rgb[:, c]) for c in range(3)], axis=-1)
cv2.imwrite(OUT, cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
print(OUT)
