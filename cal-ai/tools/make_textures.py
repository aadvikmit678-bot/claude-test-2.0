"""Make the two texture images the film uses instead of CSS gradients.

assets/img/paper.jpg  - light paper ground (radial falloff + fixed-seed fibre noise)
assets/img/scrim.png  - soft dark radial scrim with alpha, laid behind light captions
Usage (from cal-ai/): python3 -I tools/make_textures.py
"""
import math, os, random
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(HERE, "assets", "img")
rnd = random.Random(7)

W, H = 1920, 1080
paper = Image.new("RGB", (W, H))
px = paper.load()
c0, c1 = (243, 241, 236), (213, 209, 200)
for y in range(H):
    for x in range(W):
        d = min(1.0, math.hypot((x - W * 0.5) / (W * 0.62), (y - H * 0.42) / (H * 0.78)))
        k = d ** 1.6
        px[x, y] = tuple(int(c0[i] + (c1[i] - c0[i]) * k) for i in range(3))
noise = Image.new("L", (W // 2, H // 2))
noise.putdata([128 + int(rnd.gauss(0, 9)) for _ in range(noise.width * noise.height)])
noise = noise.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.6))
paper = Image.blend(paper, Image.merge("RGB", (noise, noise, noise)), 0.06)
paper.save(os.path.join(IMG, "paper.jpg"), quality=90)

SW, SH = 1600, 720
scrim = Image.new("RGBA", (SW, SH), (6, 5, 4, 0))
sp = scrim.load()
for y in range(SH):
    for x in range(SW):
        d = math.hypot((x - SW / 2) / (SW / 2), (y - SH / 2) / (SH / 2))
        a = 0.0 if d >= 1 else (0.48 * (1 - d) ** 1.25 + 0.1 * (1 - d))
        sp[x, y] = (6, 5, 4, int(255 * min(0.58, a)))
scrim.save(os.path.join(IMG, "scrim.png"))
print("textures written")
