"""Chrome/ice texture for the script words (the reel fills relax/countless/wrong with one).
Deterministic: fixed seed. usage: python3 -I make_texture.py"""
import numpy as np
from PIL import Image
rng = np.random.default_rng(7)
W, H = 2400, 1000
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
u, v = x / W, y / H
# low-frequency domain-warped field
def waves(u, v, n, f0):
    acc = np.zeros_like(u)
    for _ in range(n):
        a, b, c, ph = rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.6, 1.4), rng.uniform(0, 6.28)
        acc += np.sin((a * u + b * v) * f0 * c * 6.28 + ph) / n
    return acc
wu = u + 0.08 * waves(u, v, 5, 1.2); wv = v + 0.12 * waves(u, v, 5, 1.0)
field = 0.55 * waves(wu, wv, 7, 1.0) + 0.25 * waves(wu * 2.1, wv * 1.4, 6, 1.6) + 0.6 * (wv - 0.5) - 0.25 * (wu - 0.5)
t = (np.sin(field * 3.4) * 0.5 + 0.5) ** 0.9          # reflective bands
stops = [(0.00, (36, 46, 92)), (0.16, (72, 104, 168)), (0.32, (150, 194, 234)), (0.46, (232, 242, 255)),
         (0.62, (255, 255, 255)), (0.76, (178, 232, 242)), (0.88, (112, 166, 216)), (1.00, (52, 70, 130))]
xs = [s[0] for s in stops]; img = np.zeros((H, W, 3), np.float32)
for ch in range(3): img[..., ch] = np.interp(t, xs, [s[1][ch] for s in stops])
# a few crisp specular streaks
for _ in range(9):
    cx, cy, ang, ln = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(-0.5, 0.5), rng.uniform(120, 420)
    d = np.abs((x - cx) * np.sin(ang) - (y - cy) * np.cos(ang)); along = np.abs((x - cx) * np.cos(ang) + (y - cy) * np.sin(ang))
    m = np.clip(1 - d / 5, 0, 1) * np.clip(1 - along / ln, 0, 1)
    img = img * (1 - m[..., None] * 0.8) + 255 * m[..., None] * 0.8
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save("assets/tex/chrome.png")
g = img.mean(axis=2, keepdims=True); grey = g * 0.72 + img * 0.28; grey = grey * 0.78 + 40
Image.fromarray(np.clip(grey, 0, 255).astype(np.uint8)).save("assets/tex/chrome-grey.png")
print("ok")
