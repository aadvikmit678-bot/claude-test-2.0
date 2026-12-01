"""Make the texture images the film uses instead of CSS gradients.

assets/img/paper.jpg    - light paper ground (radial falloff + fixed-seed fibre noise)
assets/img/led_2020.png - the green dot-matrix "2020" tile of the COVID grid
(v1 also made a dark scrim for behind the captions; the user asked for no shadows behind text, so v2 has none.)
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

print("paper written")


# LED tile for the COVID date grid (the user's preset crisis-date-grid): green dot-matrix digits on black,
# pitch 12 px, dots 3.7 px, with a soft glow. 560 x 538, the tile's size on screen (the left column of the grid).
from PIL import ImageDraw, ImageFont
LW, LH = 560, 538
font_px = 190
canvas = Image.new("L", (LW, LH), 0)
d = ImageDraw.Draw(canvas)
try:
    fnt = ImageFont.truetype("DejaVuSans-Bold.ttf", font_px)
except OSError:
    fnt = ImageFont.load_default()
box = d.textbbox((0, 0), "2020", font=fnt)
d.text(((LW - (box[2] - box[0])) / 2 - box[0], (LH - (box[3] - box[1])) / 2 - box[1]), "2020", fill=255, font=fnt)
led = Image.new("RGB", (LW, LH), (4, 10, 4))
lp = led.load()
cp = canvas.load()
pitch, r = 12, 1.85
for gy in range(pitch // 2, LH, pitch):
    for gx in range(pitch // 2, LW, pitch):
        on = cp[gx, gy] > 128
        col = (90, 255, 120) if on else (14, 40, 18)
        for yy in range(int(gy - r), int(gy + r) + 1):
            for xx in range(int(gx - r), int(gx + r) + 1):
                if 0 <= xx < LW and 0 <= yy < LH and (xx - gx) ** 2 + (yy - gy) ** 2 <= r * r:
                    lp[xx, yy] = col
glow = led.filter(ImageFilter.GaussianBlur(6))
led = Image.blend(led, glow, 0.35)
led.save(os.path.join(IMG, "led_2020.png"))
print("led tile written")
