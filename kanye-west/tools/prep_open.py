"""Footage for the opening (VO 0-13.75 s), in the look of reel DhLdPr3x-yJ (tools/look.py). One clip per scene in assets/clips/.
    python3 tools/prep_open.py s1 s2 ...      (no names = all)
Every picture is a step k at 16 a second; a clip covers film frames [f0, f1) at 30 fps."""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look as L
from look import W, H, step, frame_of
OUT = os.path.join(L.HERE, '..', 'assets', 'clips'); FONTS = os.path.join(L.HERE, '..', 'assets', 'fonts'); os.makedirs(OUT, exist_ok=True)
BOX43 = (218, 0, 1484, 1080)                                   # the reference's 4:3 archive frame, black at the sides


def fin(im, k, dots=1.0, grain=4.0, vig=1.0):
    im = im * (1 - (1 - L.VIG) * vig)
    return L.lens(L.dots(im + L.grain(k, grain), dots))


def clip(name, f0, f1, fn):
    last = (None, None)
    def gen():
        nonlocal last
        for n in range(f0, f1):
            k = step(n)
            if last[0] != k: last = (k, np.clip(fn(k), 0, 255).astype(np.uint8))
            yield last[1]
    print(name, L.write(os.path.join(OUT, name + '.mp4'), gen()), 'frames', flush=True)


OVER = [0.9, 0.45, 0.2, 0.08]                                   # the first pictures after a cut
def ov(im, j, seq=OVER): return L.over(im, seq[j]) if 0 <= j < len(seq) else im


# ---- S1  From rapping with his jaw wired shut   k 0-31
def s1():
    a = L.Shot('r11', 13.6, 14.7); b = L.Shot('doc_incredible', 268.6, 270.2); c = L.Shot('doc_incredible', 272.0, 273.4); d = L.Shot('ttw_full', 99.95, 100.2)
    def fn(k):
        if k < 2: return fin(np.zeros((H, W, 3), np.float32) + 3, k, 0.3, 2)
        if k < 10:
            im = L.place(a.at(13.665 + (k - 2) * 0.0625 * 1.15), 0.53, 0.47, 1.04 + 0.008 * (k - 2)); im = L.bw(im, 1.02, 1.22, (1.0, 0.985, 0.95)); return fin(ov(im, k - 2, [0.6, 0.25, 0.08]), k)
        if k < 18:
            im = L.place(b.at(268.75 + (k - 10) * 0.0625), 0.60, 0.55, 1.14 + 0.01 * (k - 10)); im = L.grade(im, 1.75, 0.95, 0.35, 0.25, contrast=1.12, teal=1.2); return fin(ov(im, k - 10, [0.5, 0.2]), k)
        if k < 24:
            im = L.place(c.at(272.2 + (k - 18) * 0.0625 * 1.6), 0.5, 0.5, 1.06 + 0.01 * (k - 18)); im = L.grade(im, 1.7, 0.95, 0.35, 0.2, contrast=1.12, teal=1.2)
            return fin(L.neg(im) if k == 18 else im, k)
        im = L.place(d.at(100.036), 0.5, 0.5, 1.0 + 0.010 * (k - 24), (149, 0, 1622, 1080), bg=0); im = L.grade(im, 0.92, 0.95, 0.25, 0.1, contrast=1.05); return fin(ov(im, k - 24, [0.75, 0.35, 0.12]), k)
    clip('s1', 0, frame_of(32), fn)


# ---- S2  to beating Jay-Z for a Grammy   k 32-60
def s2():
    a = L.Shot('ed_never', 45.5, 46.5, 1920); b = L.Shot('ttw_full', 199.3, 199.75); c = L.Shot('scenepack', 280.0, 281.6)
    def fn(k):
        if k < 40:
            im = L.place(a.at(45.62 + (k - 32) * 0.0625 * 1.1), 0.5, 0.47, 1.06 + 0.008 * (k - 32)); im = L.grade(im, 0.84, 0.95, 0.2, 0.25, contrast=1.08, teal=0.8, hi=(0.42, 0.42))
            return fin(L.neg(im) if k == 32 else ov(im, k - 33, [0.3, 0.1]), k)
        if k < 47:
            im = L.place(b.at(199.5), 0.66, 0.60, 1.30 + 0.014 * (k - 40), BOX43, bg=0); im = L.bw(im, 0.84, 1.15, (1.0, 0.99, 0.95)); return fin(ov(im, k - 40, [0.75, 0.35, 0.12]), k)
        im = L.place(c.at(280.22 + (k - 47) * 0.0625 * 1.12), 0.386, 0.386, 1.30 - 0.0 * k); im = L.well(L.grade(im, 0.86, 1.0, 0.2, 0.2, contrast=1.08, teal=0.8, hi=(0.40, 0.46)), 0.22, rx=520, ry=170); return fin(ov(im, k - 47), k)
    clip('s2', frame_of(32), frame_of(61), fn)


# ---- S3  to a $1.7 billion (a: the field, b: the spiral)   k 61-92
def s3():
    a = L.Shot('forbes', 97.0, 101.5); b = L.Shot('forbes', 509.95, 512.4)
    def fn(k):
        if k < 82:
            im = L.place(a.at(97.4 + (k - 61) * 0.0625 * 1.2), 0.446, 0.446, 1.125 + 0.004 * (k - 61)); im = L.well(L.grade(im, 1.02, 1.12, 0.45, 0.2, contrast=1.10, teal=0.6, hi=(0.5, 0.6)), 0.50, cy=520, rx=700, ry=240); return fin(ov(im, k - 61), k)
        im = L.place(b.at(510.1 + (k - 82) * 0.0625 * 2.2), 0.446, 0.446, 1.13 + 0.012 * (k - 82)); im = L.well(L.grade(im, 1.05, 1.25, 0.35, 0.1, contrast=1.12, teal=0.8, hi=(0.42, 0.55)), 0.48, cy=560, rx=800, ry=220); return fin(L.neg(im) if k == 82 else im, k)
    clip('s3', frame_of(61), frame_of(93), fn)


# ---- S3c  sneaker line: the white card, three pictures   k 93-106   (the black strip and the type are live)
def s3c():
    ph = [L.Shot('sn_cinder', 27.9, 28.9).at(28.4), L.Shot('ad_boost', 29.6, 30.4).at(30.0), L.Shot('forbes', 494.4, 495.4).at(495.0)]
    pos = [(0.50, 0.50, 1.0), (0.485, 0.5, 1.0), (0.42, 0.45, 1.05)]
    def fn(k):
        j = k - 93; i = 0 if j < 5 else 1 if j < 9 else 2
        s = 1 + 0.18 * 0.62 ** j; w, h = 486 * s, 806 * s; pa = L.paper(); im = L.place(ph[i], *pos[i], box=(960 - w / 2, 540 - h / 2, w, h), bg=pa)
        m = np.abs(im - pa).sum(2, keepdims=True) > 0; g = L.grade(im, 0.80 if i == 1 else 1.05, 0.95, 0.1, 0.0, contrast=1.25 if i == 1 else 1.1, lift=2); im = np.where(m, g, pa)
        return L.lens(L.dots(im + L.grain(k, 2.0), 0.5))
    clip('s3c', frame_of(93), frame_of(107), fn)


# ---- the grid wipe: 8 columns x 6 rows, row by row, white first, then white at 55 % over the new picture
CX = [0, 192, 448, 704, 959, 1216, 1470, 1727, 1920]; CY = [0, 181, 362, 540, 719, 899, 1080]
def wipe(old, new, j, blocks=()):
    front = [4, 13, 23, 33, 42, 50, 58][min(j, 6)]; o = old.copy()
    for i in range(48):
        r, c = divmod(i, 8); y0, y1, x0, x1 = CY[r], CY[r + 1], CX[c], CX[c + 1]; d = front - i
        if d <= 0: continue
        if d <= 5: o[y0:y1, x0:x1] = 252
        elif d <= 10: o[y0:y1, x0:x1] = 0.45 * new[y0:y1, x0:x1] + 0.55 * 250
        else: o[y0:y1, x0:x1] = new[y0:y1, x0:x1]
    for (jj, r) in blocks:
        if jj == j: y0, y1 = CY[r], CY[r + 1]; o[y0:y1, 192:704] = 255 - o[y0:y1, 192:704] * 0.9
    return o


SLIP = [(330, 1.0), (92, 0.55), (45, 0.25), (12, 0.08), (0, 0.0)]     # the gate slip: the new picture's offset, its overexposure
def slip(im, j):
    if j >= len(SLIP): return im
    dy, e = SLIP[j]; o = np.full_like(im, 246); o[dy:] = L.over(im, e)[:H - dy]; return o


# ---- S4  Kanye West had it all   k 107-138
def s4():
    ph = [L.Shot('forbes', 494.4, 495.4).at(495.0)]; a = L.Shot('forbes', 433.4, 436.6); b = L.Shot('r09', 24.9, 26.6)
    def card():
        w, h = 486, 806; pa = L.paper(); im = L.place(ph[0], 0.42, 0.45, 1.05, box=(960 - w / 2, 540 - h / 2, w, h), bg=pa); m = np.abs(im - pa).sum(2, keepdims=True) > 0
        im = np.where(m, L.grade(im, 1.05, 0.95, 0.1, 0, contrast=1.1, lift=2), pa); im[489:591] = 255 - im[489:591]; return im
    old = card()
    def fn(k):
        if k < 121:
            src = a.at(433.7 + (k - 107) * 0.0625 * 1.1)[:, ::-1]
            im = L.place(src, 0.555, 0.47, 1.13 + 0.004 * (k - 107)); im = L.grade(im, 0.92, 1.35, 0.15, 0.7, contrast=1.22, teal=0.8, gamma=1.02)
            j = k - 107
            if j < 7: im = wipe(old, im, j, blocks=((2, 2),))
            if j == 8: im[540:719, 192:704] = 255 - im[540:719, 192:704]
            return fin(im, k)
        im = L.place(b.at(24.98 + (k - 121) * 0.0625 * 1.05), 0.5, 0.47, 1.05 + 0.004 * (k - 121)); im = L.grade(im, 1.12, 1.0, 0.0, 0.0, contrast=1.08, teal=0.4); return fin(slip(im, k - 121), k)
    clip('s4', frame_of(107), frame_of(139), fn)


if __name__ == '__main__':
    todo = sys.argv[1:] or ['s1', 's2', 's3', 's3c', 's4']
    for t in todo: globals()[t]()
