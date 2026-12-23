"""The picture of "Nike said no to royalties": 48 frames at 30 fps, 1920x1080, voiceover 30.1133-31.70 s, then a hard cut into "so he walked to Adidas".
usage: python3 build_nike.py FOOTAGE_DIR WORK OUT_DIR     FOOTAGE_DIR holds the three Drive films in CLIPS; writes OUT_DIR/%04d.png
v2, after the user's note on v1 ("I don't want exactly like the next part ... simple Kanye West 2-3 clips and then caption typography on top of it, and I don't want this red Nike animation"):
three moving shots of him, cut hard, and one caption line over them that never changes place. Each shot is about this very refusal: he tells Hot 97 that Nike would not give him a royalty,
he complains about the Nike deal on BBC Radio 1 (v2 had the Sway interview here), and he rants about it alone on the Yeezus stage. The caption is the cold open's: thin Helvetica, one word in the heavy serif, words that fade in where they stand."""
import glob, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import cv2
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../edit-cold-open/scripts"))
from look import *
RAW, WORK, OUT = sys.argv[1:4]
# first frame, film, second in it, crop (x, y, width in shares of the picture: clear of every channel mark), black, white, gamma, colour
CLIPS = ((0, "12_nike-issues-adidas-deal.mp4", 176.47, (.165, .055, .735), 8, 205, .80, 1.05), (13, "04_how-kanye-built-yeezy.mp4", 314.80, (.145, 0., .66), 6, 236, 1.04, .95), (23, "06_kanye-and-fashion-doc.mp4", 1638.30, (0., .28, .72), 8, 300, 1.05, .95))
WORDS = (("Nike", THIN, 4), ("said", THIN, 13), ("no", HEAVY, 18), ("to", THIN, 23), ("royalties", THIN, 25)); BASE, SIZE, TR = 966, 104, -.04


def prep():
    for i, (a, f, t, *_) in enumerate(CLIPS): os.makedirs("%s/%d" % (WORK, i), exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", os.path.join(RAW, f), "-vf", "fps=30", "-frames:v", "27", "-q:v", "1", "-start_number", "0", "%s/%d/%%03d.jpg" % (WORK, i)], check=True)


def shot(f):
    i = max(k for k, c in enumerate(CLIPS) if c[0] <= f); a, _, _, (x, y, w), lo, hi, g, sat = CLIPS[i]; p = cv2.imread("%s/%d/%03d.jpg" % (WORK, i, f - a)); p = cv2.bilateralFilter(p, 5, 14, 2).astype(np.float32); h0, w0 = p.shape[:2]; k = W / (w * w0)
    p = cv2.warpAffine(p, np.float32([[k, 0, -x * w0 * k], [0, k, -y * h0 * k]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101); p = np.clip(p + .4 * (p - cv2.GaussianBlur(p, (0, 0), 2.2)), 0, 255)
    p = np.clip((p - lo) / (hi - lo), 0, 1) ** g * 255; l = (p @ np.float32([.114, .587, .299]))[..., None]; return np.clip(l + (p - l) * sat, 0, 255)


@lru_cache(None)
def line():
    K = SIZE * tall(THIN) / tall(HEAVY) * 1.03; z = [K if n == HEAVY else SIZE for _, n, _ in WORDS]; wd = [width(t, n, q, TR) for (t, n, _), q in zip(WORDS, z)]; gap = SIZE * .235; x = 960 - (sum(wd) + gap * (len(wd) - 1)) / 2; out = []
    for (t, n, s), q, v in zip(WORDS, z, wd): out.append((word(t, n, q, x, BASE, TR), s)); x += v + gap
    return out


def draw(f):
    p = film(lens(shot(f)), f); m = np.zeros((H, W), np.float32)
    for q, s in line():
        if f >= s: m = np.maximum(m, q * clamp((f - s + 1) / 3))
    return over(p, m)                                                                 # no shadow behind the words (the user took it out): the shots are chosen so that they stand on dark picture


def bake(f): cv2.imwrite("%s/%04d.png" % (OUT, f), np.clip(draw(f), 0, 255).round().astype(np.uint8)); return f


if __name__ == "__main__":
    prep(); os.makedirs(OUT, exist_ok=True)
    with Pool(4) as p: print(sum(1 for _ in p.imap_unordered(bake, range(48), chunksize=2)), "frames")
