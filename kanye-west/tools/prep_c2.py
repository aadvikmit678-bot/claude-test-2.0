"""Scene C again (v2, the user's notes): from "the only person" to "cancel Kanye" a fast black and white montage of the concert edits, in the
manner of issa_rho's edit at 8-9.6 s (light streaks from a long shutter, a figure smeared in smoke, his face, its negative), and only real
video of him for "was Kanye himself".     python3 -I tools/prep_c2.py montage | himself
Scene frame n = voiceover 42.40 s + n / 30."""
import math, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
cv2.setNumThreads(1)                                            # before any fork: its own threads do not survive one
import look as L, prep_c as C
W, H = 1920, 1080; NEW = {'issarho': 'issarho.mp4', 'bolqiaaa': 'bolqiaaa.mp4', 'rawvision': 'rawvision.mp4'}; L.KEYS.update({k: '../raw2/' + v for k, v in NEW.items()})
# from, to, source, second, speed, middle of the crop (x, y), zoom, exposure, contrast, the pan's entry speed, negative frames
SHOTS = [(36, 39, 'issarho', 8.13, 1.0, .50, .50, 1.00, 1.05, 1.15, 0, ()),
         (39, 44, 'r01', 5.28, 1.2, .46, .40, 1.12, 1.35, 1.25, 1, (43,)),
         (44, 49, 'r03', 11.12, 1.0, .56, .42, 1.10, 1.00, 1.25, 1, (48,)),
         (49, 51, 'r01', 44.08, 1.6, .58, .50, 1.00, 1.05, 1.20, 1, ()),
         (51, 55, 'bolqiaaa', 15.19, 1.1, .50, .46, 1.22, 1.15, 1.30, 1, (54,)),
         (55, 57, 'r12', 16.74, 1.6, .42, .56, 1.12, .92, 1.35, 1, ()),
         (57, 60, 'issarho', 1.21, 1.6, .56, .40, 1.25, 1.00, 1.20, 1, ()),
         (60, 63, 'r11', 17.21, 1.1, .42, .40, 1.18, 1.70, 1.25, 1, (62,)),
         (63, 66, 'bolqiaaa', 3.71, 1.0, .46, .52, 1.20, 1.75, 1.25, 1, ()),
         (66, 69, 'r03', 43.69, 1.3, .56, .52, 1.10, 1.10, 1.25, 1, ()),
         (69, 72, 'issarho', 8.25, 1.0, .50, .50, 1.00, 1.10, 1.15, 0, ()),
         (72, 77, 'issarho', 8.42, 2.7, .46, .50, 1.45, 1.05, 1.20, 1, ()),
         (77, 108, 'issarho', 8.965, 1.0, .50, .47, 1.14, 1.08, 1.18, 1, ())]
# his face over the stadium: (from, to, second, speed, negative). From 9.24 s the edit itself is the negative with the white glasses, the
# frame the user picked: it holds on "Kanye"; then his face in the dark again, played slowly backwards, for the squares to open on
FACE = [(77, 80, 8.965, .6, 0), (80, 81, 9.03, 1, 1), (81, 83, 9.03, .6, 0), (83, 84, 9.08, 1, 1), (84, 88, 9.08, .6, 0), (88, 91, 9.245, 1.0, 0), (91, 92, 9.18, 1, 0), (92, 95, 9.345, 1.0, 0), (95, 108, 9.215, -.55, 0)]
FLASH = {51: .8, 63: .5, 77: 1.0, 88: .35}
JOLT = {81: 60, 84: 60, 88: 74, 91: 60, 92: 40, 95: 74}
def lum(f): return (f.astype(np.float32) @ np.float32([.30, .58, .12])) / 255
def put(g, cx, cy, z, dx): h, w = g.shape; s = max(W / w, H / h) * z; y = np.clip(H / 2 - cy * h * s, H - h * s, 0); return cv2.warpAffine(g, np.float32([[s, 0, W / 2 - cx * w * s + dx], [0, s, y]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def drag(g, v):                                                  # a long shutter: the picture averaged along its way, and what shines drawn out into lines
    if abs(v) < 3: return g
    q = 1 if abs(v) < 60 else 2; w, h = W // q, H // q; a = g if q == 1 else cv2.resize(g, (w, h), interpolation=cv2.INTER_AREA); hi = np.clip((a - .55) / .45, 0, 1) ** 1.4; k = int(np.clip(abs(v) / q / 2.2, 9, 70)); av, tr = np.zeros_like(a), np.zeros_like(a)
    for i in range(k): t = i / (k - 1) - .5; m = np.float32([[1, 0, v / q * t], [0, 1, .06 * v / q * t]]); av += cv2.warpAffine(a, m, (w, h), borderMode=cv2.BORDER_REFLECT); tr = np.maximum(tr, cv2.warpAffine(hi, m, (w, h), borderMode=cv2.BORDER_REFLECT) * (1 - .45 * abs(2 * t)))
    o = np.clip(np.maximum(av / k, .62 * tr), 0, 1); return o if q == 1 else cv2.resize(o, (W, H), interpolation=cv2.INTER_CUBIC)
def by_frame(key, t0, t1):                                       # the new files by frame number (their first picture is not at 0 s)
    c = cv2.VideoCapture(os.path.join(L.SRC, 'raw2', NEW[key])); f = c.get(5); a, b = int(max(0, t0) * f), int(t1 * f) + 2; o = []
    for i in range(b):
        if not c.grab(): break
        if i >= a: o.append(c.retrieve()[1][..., ::-1])
    return (a + np.arange(len(o))) / f, np.array(o)
def glow(g, a=.80):
    q = cv2.resize(np.clip((g - .42) / .58, 0, 1) ** 1.3, (W // 4, H // 4), interpolation=cv2.INTER_AREA); b = .50 * cv2.GaussianBlur(q, (0, 0), 4) + .42 * cv2.GaussianBlur(q, (0, 0), 13) + .34 * cv2.GaussianBlur(q, (0, 0), 38); return 1 - (1 - g) * (1 - np.clip(a * cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1))
def ink(g, seed, amt=.030):                                      # cream whites, warm blacks, grain
    n = np.random.default_rng(seed).normal(0, 1, (H, W)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), .8); g = np.clip(g + n / n.std() * amt * (.35 + 1.3 * g * (1 - g) * 2), 0, 1)[..., None]; return (np.float32([7, 5, 8]) + g * (np.float32([255, 249, 240]) - np.float32([7, 5, 8])))[..., ::-1]


_SRC = {}
def _shot(n):
    a, b, key, t0, sp, cx, cy, z, ex, co, pan, neg = next(s for s in SHOTS if s[0] <= n < s[1]); T, F = _SRC[a]; t = t0 + (n - a) / 30 * sp; one = lambda q: lum(F[int(np.argmin(np.abs(T - q)))]); neg = n in neg
    if a == 77: f0, f1, t0, sp, neg = next(s for s in FACE if s[0] <= n < s[1]); t = t0 + (n - f0) / 30 * sp
    g = one(t)
    if a == 72: g = sum(w * one(t - .04 * i) for i, w in enumerate((.40, .26, .20, .14)))                         # the figure smeared over a tenth of a second
    g = np.clip((np.clip(g * ex, 0, 1.4) - .40) * co + .40, 0, 1); k, r = n - a, b - 1 - n                     # frames since the cut, frames left
    way = lambda u: 235 * math.exp(-u / .48) if pan else 0; out = lambda u: 150 * math.exp(-u / .42) if pan and b < 108 and b - a > 2 else 0      # a smear on the cut, then he can be read
    v = -(way(k) - way(k + 1)) - (out(r) - out(r + 1)) if pan else 0; g = put(g, cx, cy, z, way(k + .5) - out(r + .5)); g = drag(g, 1.15 * v if pan else 26)
    if n in JOLT: g = drag(g, JOLT[n])                                                                         # the face jolts with each flicker
    if neg: g = 1 - g
    if n in FLASH: g = np.clip(g * (1 + 1.1 * FLASH[n]) + .16 * FLASH[n], 0, 1)
    g = glow(g, .55 if neg or 88 <= n < 95 else .85)
    if n >= 96: g = g * (1 - .20 * min(1, (n - 95) / 5))                                                       # a little down, for the white squares
    return np.clip(ink(g, 900 + n), 0, 255).astype(np.uint8)
def montage():
    for a, b, k, t0, sp, *_ in SHOTS: _SRC[a] = by_frame(k, 8.9, 9.6) if a == 77 else (by_frame if k == 'issarho' else L.grab)(k, t0 - .16, t0 + (b - a) / 30 * sp + .12)
    with mp.get_context('fork').Pool(4) as pool: print(C.film(os.path.join(C.CLIPS, 'c_montage.mp4'), pool.imap(_shot, range(36, 108)), W, H, 12), 'frames')


# name, source, second of its first frame, film frames, the point between his eyes there (picture 1920 wide), where it goes, scale, exposure, saturation
VID = [('2002', 'doc_rise', 640.00, (100, 114), (1222, 340), (955, 300), 1.62, .95, .84), ('2022', 'x17', 35.93, (114, 125), (716, 150), (955, 298), 2.02, .76, .60), ('2026', 'rawvision', 20.66, (125, 152), (962, 398), (955, 300), 2.30, 1.10, .92)]
def himself():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); vig = (1 - .60 * L.smooth(.45, 1.12, np.hypot((xx - 955) / 1230, (yy - 455) / 800)))[..., None]
    def fr():
        for name, key, t0, (a, b), (ex, ey), (tx, ty), s, e, sat in VID:
            T, F = L.grab(key, t0 - .05, t0 + (b - a) / 30 + .1); k = 1920 / F.shape[2]
            for n in range(a, b):
                f = F[int(np.argmin(np.abs(T - (t0 + (n - a) / 30))))][..., ::-1]; at = lambda dx, mode: cv2.warpAffine(f, np.float32([[s * k, 0, tx - ex * s + dx], [0, s * k, ty - ey * s]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=mode, borderValue=(255, 0, 255))
                if n == a: g = at(0, cv2.BORDER_CONSTANT); m = ((g[..., 0] > 250) & (g[..., 1] < 4) & (g[..., 2] > 250)).mean(); print(name, 'uncovered !!' if m > 0 else 'covered')
                pan = lambda u: 235 * math.exp(-u / .85) if a > 100 else 0.0; q = n - a
                g = at(0, cv2.BORDER_REFLECT).astype(np.float32) if pan(q) < 1 else sum(at(pan(q + .62 * (i / 14 - .5)), cv2.BORDER_REFLECT).astype(np.float32) for i in range(15)) / 15
                bl = cv2.GaussianBlur(g, (0, 0), 1.8); g = g + (g - bl) * .60; g = C.tone(g, e, sat, 1.16 if name != '2022' else 1.26, .36 if name != '2022' else .44) * vig
                q = cv2.resize(np.clip(g - 150, 0, 255), (W // 4, H // 4), interpolation=cv2.INTER_AREA); g = g + .45 * cv2.resize(cv2.GaussianBlur(q, (0, 0), 12), (W, H), interpolation=cv2.INTER_CUBIC); yield C.grain_small(g, 800 + n, 4.2)
    print(C.film(os.path.join(C.CLIPS, 'c_himself.mp4'), fr(), W, H, 12), 'frames')


if __name__ == '__main__': globals()[sys.argv[1]]()
