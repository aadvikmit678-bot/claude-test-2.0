"""S5 (reel DhGHkbigc97's start: a man from behind, his year popping up around him) and S6 (reel DhLdPr3x-yJ's start:
the contact sheet, the white flash, the grid wipe).     python3 tools/prep_open2.py s5 s6"""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look as L
from look import W, H, frame_of
from prep_open import clip, fin, ov, wipe, slip, FONTS

K5, K6, KW, KE = 139, 190, 203, 220             # S5 starts, S6 starts, its grid wipe starts, S6 ends


def stabilise(key, t0, t1, person):
    """lock the camera on the room: background features (outside the person's box) tracked frame to frame"""
    sh = L.Shot(key, t0, t1); F = sh.f; n = len(F); s = 0.5
    g = [cv2.cvtColor(cv2.resize(f, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY) for f in F]
    M = [np.eye(3)]; h, w = g[0].shape; mask = np.full((h, w), 255, np.uint8); x0, y0, x1, y1 = person; mask[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 0
    for i in range(1, n):
        p = cv2.goodFeaturesToTrack(g[i - 1], 500, 0.008, 9, mask=mask); q, st, _ = cv2.calcOpticalFlowPyrLK(g[i - 1], g[i], p, None, winSize=(27, 27), maxLevel=4)
        ok = st[:, 0] == 1; A, inl = cv2.estimateAffinePartial2D(q[ok], p[ok], ransacReprojThreshold=2.0); T = np.eye(3); T[:2] = A; T[0, 2] /= s; T[1, 2] /= s; M.append(M[-1] @ T)
    return sh.t, F, M


def smooth_path(M, sig=14):
    """the camera's own path without its shake: each frame's correction (scale, turn, shift) towards the smoothed path"""
    q = np.array([[np.hypot(m[0, 0], m[1, 0]), np.arctan2(m[1, 0], m[0, 0]), m[0, 2], m[1, 2]] for m in M]); n = len(q); u = np.arange(n); g = np.empty_like(q)
    for i in range(n):
        w = np.exp(-0.5 * ((u - i) / sig) ** 2); A = np.stack([np.ones(n), u - i], 1); W_ = w[:, None] * A; g[i] = np.linalg.solve(A.T @ W_, W_.T @ q)[0]
    out = []
    for i in range(n):
        k, r, x, y = g[i]; c, s_ = k * np.cos(r), k * np.sin(r); T = np.array([[c, -s_, x], [s_, c, y], [0, 0, 1]]); out.append(np.linalg.inv(T) @ M[i])
    return out


# Kanye on the frame, alone by the windows (x17 1:48.6-1:50.1): second, centre x, top of his cap y
HIM = np.array([(108.60, .52, .39), (108.67, .505, .39), (108.78, .47, .39), (108.89, .445, .41), (109.0, .43, .44), (109.11, .44, .47), (109.22, .455, .49), (109.33, .47, .49), (109.44, .485, .48),
                (109.55, .52, .48), (109.66, .54, .48), (109.77, .56, .48), (109.88, .57, .50), (109.99, .585, .50), (110.1, .58, .50)])


def s5():
    t, F, M = stabilise('x17', 108.60, 110.12, (0.36, 0.34, 0.68, 1.0)); C = smooth_path(M)
    hx = np.polyval(np.polyfit(HIM[:, 0] - 109.3, HIM[:, 1], 3), t - 109.3); hy = np.polyval(np.polyfit(HIM[:, 0] - 109.3, HIM[:, 2], 2), t - 109.3)
    def base(k):
        i = int(np.clip(round((k - K5) * 0.0625 * 0.445 * 29.97), 0, len(F) - 1)); z = 1.24 + 0.0012 * (k - K5); cx = float(np.clip(hx[i], 0.415, 0.585)) * 1920; cy = float(np.clip(hy[i] + 0.085, 0.41, 0.585)) * 1080
        A = np.float64([[z, 0, 960 - cx * z], [0, z, 540 - cy * z], [0, 0, 1]]) @ C[i]
        im = cv2.warpAffine(F[i].astype(np.float32), A[:2], (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        im = L.grade(im, 0.80, 0.85, 0.1, 0.12, contrast=1.42, teal=1.3, gamma=1.16, lift=4); l = im.mean(2, keepdims=True) / 255
        return im * (1 + l ** 2 * np.float32([0.10, 0.06, -0.14]))                          # cream in the windows, teal in the shadows, as the reference
    # ---- what he had: (source, second, width); each plays inside its frame
    src = [('r09', 23.6, 560), ('r09', 25.1, 640), ('r01', 6.5, 420), ('r01', 23.9, 420), ('r12', 3.5, 420), ('r12', 9.2, 420), ('r12', 14.8, 420), ('r11', 28.4, 420), ('r11', 14.2, 420), ('r11', 30.2, 420), ('r08', 24.6, 560),
           ('r11', 16.0, 420), ('scenepack', 280.6, 560), ('scenepack', 229.8, 560), ('ed_never', 45.8, 640), ('ed_never', 32.6, 560), ('forbes', 290.5, 560), ('ed_never', 54.8, 560), ('doc_fashion', 467.6, 480), ('doc_fashion', 575.5, 480),
           ('doc_fashion', 936.6, 480), ('doc_fashion', 1339.5, 480), ('doc_fashion', 607.5, 480), ('doc_fashion', 442.5, 480), ('forbes', 512.4, 560), ('forbes', 480.0, 560), ('sn_cinder', 14.0, 480), ('ad_boost', 40.0, 480), ('vma2009', 15.5, 480),
           ('r10', 9.6, 420), ('ttw_full', 196.2, 480), ('ttw_full', 138.2, 480), ('scenepack', 173.0, 480), ('scenepack', 211.0, 480), ('scenepack', 112.0, 480), ('msg_s3', 20.5, 480), ('jeen_roc', 9.0, 480), ('ed_never', 66.4, 560)]
    S = [L.Shot(a, b, b + 0.75, w) for a, b, w in src]
    crop = {'jeen_roc': (0.15, 0.0, 0.85, 1.0), 'scenepack': (0.0, 0.0, 0.86, 0.80), 'vma2009': (0.0, 0.0, 1.0, 0.80), 'forbes': (0, 0, 0.89, 0.89), 'doc_fashion': (0.14, 0.0, 0.86, 1.0)}
    rng = np.random.default_rng(22); fr = []; order = list(rng.permutation(len(S)))
    def add(i, k0, n, w, cx, cy, op=1.0, tall=0.0):
        a = S[i].f[0].shape; c = crop.get(src[i][0], (0, 0, 1, 1)); ar = a[1] * (c[2] - c[0]) / (a[0] * (c[3] - c[1])); h = w / ar * (1 + tall); fr.append((i, k0, k0 + n, w, h, cx, cy, op, c))
    # the reference's own first picture: about fourteen at once, three large ones, one see-through over his back
    slots = [(0.13, 0.13, 250), (0.62, 0.12, 610), (0.90, 0.24, 250), (0.93, 0.50, 230), (0.86, 0.80, 300), (0.27, 0.66, 330), (0.07, 0.45, 290), (0.10, 0.86, 250), (0.33, 0.24, 240), (0.74, 0.62, 260), (0.48, 0.90, 760), (0.40, 0.10, 170), (0.78, 0.36, 190), (0.20, 0.44, 210)]
    q = 0
    for j, (x, y, w) in enumerate(slots): add(order[q % len(S)], K5, [5, 6, 9, 8, 7, 7, 4, 6, 3, 7, 6, 8, 5, 8][j], w, x, y, 0.55 if w > 700 else 1.0); q += 1
    k = K5 + 2
    while k < 166:                                              # they keep changing, two or three a picture
        for _ in range(rng.integers(2, 5)):
            w = float(rng.choice([95, 130, 170, 210, 250, 300, 340, 420, 560, 700], p=[.10, .13, .15, .15, .14, .12, .09, .06, .04, .02]))
            x, y = rng.uniform(0.03, 0.97), rng.uniform(0.05, 0.95)
            if abs(x - 0.5) < 0.24 + w / 3840 and abs(y - 0.5) < 0.15 + w / 5400: y = 0.12 if y < 0.5 else 0.88       # the line stays clear
            add(order[q % len(S)], k, int(rng.integers(4, 10)), w, x, y, float(rng.choice([1.0, 1.0, 1.0, 0.7, 0.5])), float(rng.choice([0, 0, 0, 0.5]))); q += 1
        k += 1
    # "lost all of it": no new ones, and the last go out one after another; from k 180 he is alone
    left = [(0.12, 0.20, 420), (0.86, 0.22, 470), (0.90, 0.74, 380), (0.10, 0.76, 360), (0.31, 0.12, 250), (0.70, 0.90, 300), (0.30, 0.90, 210), (0.66, 0.13, 210), (0.95, 0.47, 190), (0.04, 0.48, 180)]
    for j, (x, y, w) in enumerate(left): add(order[(q + j) % len(S)], 163 + (j % 3), 5 + [1, 11, 7, 9, 3, 5, 2, 6, 8, 4][j] - (j % 3), w, x, y)
    import json; json.dump([(int(a), int(b), float(w), float(cx)) for (_, a, b, w, h, cx, cy, op, c) in fr if b <= 182 or a < 166], open(os.path.join(L.HERE, 's5_pops.json'), 'w'))
    def fn(k):
        im = base(k)
        for (i, a, b, w, h, cx, cy, op, c) in fr:
            if not a <= k < b or (k >= 166 and b > 182): continue
            f = S[i].f[min(len(S[i].f) - 1, int((k - a) * 0.0625 * len(S[i].f) / 0.75))]; hh, ww = f.shape[:2]; f = f[int(c[1] * hh):int(c[3] * hh), int(c[0] * ww):int(c[2] * ww)]
            ww_, hh_ = int(round(w)), int(round(h)); s = max(ww_ / f.shape[1], hh_ / f.shape[0]); g = cv2.resize(f, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
            oy, ox = (g.shape[0] - hh_) // 2, (g.shape[1] - ww_) // 2; g = g[max(0, oy):max(0, oy) + hh_, max(0, ox):max(0, ox) + ww_].astype(np.float32); g = L.grade(g, 0.98, 0.95, 0.15, 0.1, contrast=1.1, teal=0.5, lift=3)
            x0, y0 = int(round(cx * W - g.shape[1] / 2)), int(round(cy * H - g.shape[0] / 2)); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + g.shape[1]), min(H, y0 + g.shape[0])
            if X1 <= X0 or Y1 <= Y0: continue
            im[Y0:Y1, X0:X1] = im[Y0:Y1, X0:X1] * (1 - op) + g[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * op
        im = ov(im, k - K5, [0.55, 0.2]) * (1 - (1 - L.VIG) * 0.6)
        return L.lens(L.dots(im + L.grain(k, 4), 0.8), 7.0, 0.7)
    clip('s5', frame_of(K5), frame_of(K6), fn)


# ---- S6: the contact sheet
SHADE = (0.42 + 0.58 * L.smooth(700, 1130, L.xx))[..., None]        # the bright wall goes down behind the type
EDGE = ('060877 YE24', '808 077')
def sheet(photos, width=960, ph=950, gap=50, seed=0):
    """one column of film: black and white pictures with the film's rebate and its edge print"""
    n = len(photos); h = n * (ph + gap) + 30; im = np.zeros((h, width, 3), np.float32); im[:] = (12, 27, 24)
    rng = np.random.default_rng(seed); im += cv2.GaussianBlur(rng.normal(0, 1, (h, width)).astype(np.float32), (0, 0), 1.2)[..., None] * 5
    for i, p in enumerate(photos):
        y = 30 + i * (ph + gap); x0, x1 = 16, width - 52; s = max((x1 - x0) / p.shape[1], ph / p.shape[0]); g = cv2.resize(p, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
        oy, ox = (g.shape[0] - ph) // 2, (g.shape[1] - (x1 - x0)) // 2; im[y:y + ph, x0:x1] = g[oy:oy + ph, ox:ox + x1 - x0]
        im[y - 1:y + 2, x0:x1] = im[y - 1:y + 2, x0:x1] * 0.4 + 150; im[y:y + 7, x0:x0 + 12] = 238; im[y:y + 7, x1 - 12:x1] = 238
    font = ImageFont.truetype(os.path.join(FONTS, 'VT323-Regular.ttf'), 46); strip = Image.new('L', (h, 44), 0); d = ImageDraw.Draw(strip); x = 40 + seed * 130
    while x < h: d.text((x, -4), EDGE[0], font=font, fill=255); d.text((x + 330, -4), EDGE[1], font=font, fill=255); x += 640
    t = np.asarray(strip.rotate(90, expand=True), np.float32)[..., None] / 255; im[:, width - 46:width - 2] = im[:, width - 46:width - 2] * (1 - t) + np.float32([52, 120, 168]) * t
    return im


def bwp(key, t, box, exp=1.0, con=1.2, flip=False):              # a picture for the sheet: crop (x0, y0, x1, y1 in 0..1), black and white
    f = L.Shot(key, t, t + 0.12).f[0]; h, w = f.shape[:2]; f = f[int(box[1] * h):int(box[3] * h), int(box[0] * w):int(box[2] * w)]
    if flip: f = f[:, ::-1]
    return L.bw(f.astype(np.float32), exp * 1.12, con * 0.94, (1, 1, 0.99), 12)


def s6():
    left = [bwp('doc_fashion', 442.5, (0.18, 0, 0.92, 1), 1.0), bwp('doc_fashion', 1339.5, (0.18, 0.0, 0.86, 1), 1.15), bwp('r11', 41.8, (0.22, 0.28, 0.80, 0.95), 1.0), bwp('ttw_full', 196.2, (0.06, 0.0, 0.94, 1.0), 1.0)]
    right = [bwp('doc_fashion', 471.0, (0.20, 0.0, 0.86, 1.0), 0.95), bwp('doc_yeezy', 141.35, (0.27, 0.0, 0.76, 0.92), 1.0), bwp('r01', 6.5, (0.02, 0.0, 0.98, 1.0), 1.0), bwp('doc_fashion', 933.6, (0.08, 0.0, 0.86, 1), 1.15)]
    A, B = sheet(left, seed=0), sheet(right, seed=1); a = L.Shot('x17', 122.6, 125.2)
    # positions: the sheet's top edge on the frame, in bursts that ease out (the reference: each picture covers 0.70 of the last one's move)
    def burst(k, k0, d): return 0.0 if k < k0 else d * (1 - 0.70 ** (k - k0 + 1))
    posA = lambda k: 700 - burst(k, K6, 730) - burst(k, K6 + 6, 1000); posB = lambda k: 1330 - burst(k, K6, 1240) - burst(k, K6 + 7, 1010)
    def col(im, sh, y, x):
        y = int(round(y)); a0, b0 = max(0, y), min(H, y + sh.shape[0])
        if b0 > a0: im[a0:b0, x:x + 960] = sh[a0 - y:b0 - y]
    def paper_sheet(k):
        im = np.zeros((H, W, 3), np.float32); col(im, A, posA(k), 0); col(im, B, posB(k), 960); return im
    def fn(k):
        im = paper_sheet(min(k, KW + 2))
        if k in (K6, K6 + 1): im[:, :640] = 255 - im[:, :640]                               # a new picture comes in as a negative
        if k in (K6 + 7, K6 + 8): im[:, 960:] = 255 - im[:, 960:]
        if k == 201: return L.lens(L.dots(np.minimum(255, im * 0.30 + (L.paper() - 12) * (1.0 - 0.75 * L.smooth(0.25, 1.2, L.R))[..., None]) + L.grain(k, 2), 0.4))
        if k >= KW:
            src = a.at(123.2 + (k - KW) * 0.0625 * 0.9); new = L.place(src, 0.415, 0.46, 1.24 + 0.005 * (k - KW)); new = L.grade(new, 0.98, 0.92, 0.25, 0.35, contrast=1.16, teal=1.0, gamma=1.02, lift=5) * SHADE
            j = k - KW; im = wipe(im, new, j, blocks=((2, 2), (5, 3))) if j < 7 else new
        if k < KW: return L.dots(im + L.grain(k, 4), 0.4)
        return fin(im, k)
    clip('s6', frame_of(K6), frame_of(KE) + 2, fn)


if __name__ == '__main__':
    for t in sys.argv[1:] or ['s5', 's6']: globals()[t]()
