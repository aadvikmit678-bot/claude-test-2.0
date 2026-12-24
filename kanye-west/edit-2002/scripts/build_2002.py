"""\"Back in 2002, this college dropout walks into Roc-A-Fella": 104 frames at 30 fps, 1920x1080. "Back" is spoken at frame 6, "2002" 14, "this" 45, "college" 51, "dropout" 61, "walks" 72, "into" 82, "Roc-A-Fella" 87.
usage: python3 build_2002.py WORK OUT_DIR [first last [step]]      WORK comes from prep_2002.py; writes OUT_DIR/%04d.png
Style: the start of reel DhDtnooTyWW, frame for frame (it runs at 30 too): "I'm Quitting / My 9 to 5" on white among cards that strobe in, one card shoots off to the right and the next picture arrives from the left; there
"Before / I Even / Get One" stands behind the man, thin lines close in, the picture changes tile by tile in a spiral, the lines leave, and a negative strobe ends it. Places are read off the reel's frames (1904x1078, times 1.0084)."""
import os, sys
from functools import lru_cache
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../lib"))
import cv2
import numpy as np
from reel_look import *
WORK, OUT = sys.argv[1:3]; RNG = [int(x) for x in sys.argv[3:6]] or [0, 103]
INK, TYPE = np.float32([12, 10, 10]), np.float32([249, 246, 248]); CUT, DROPOUT, TILES, WALKS, ROC, STROBE = 45, 60, 67, 72, 86, 100
smooth = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))


# ---------------------------------------------------------------- the white page
ZOOM = {0: 1.75, 1: 1.58, 2: 1.356, 3: 1.215, 4: 1.129, 5: 1.086, 6: 1.061, 7: 1.037, 8: 1.026, 9: 1.013, 10: 1.006, 11: 1., 16: 1., 20: 1.012, 24: 1.024, 28: 1.033, 32: 1.040, 36: 1.042, 45: 1.040}      # the camera drops back, then drifts in
LATE = 3                                                                                               # the first word is three frames later than the reel's, and so is the move it rides in on
#      middle, size, turn, first frame, shade of the empty card
CARDS = {"ML": (321, 584, 200, 185, -1., 1, 212), "TR": (1523, 174, 214, 180, 4.3, 3, 214), "BL": (419, 892, 212, 180, 3.5, 6, 220), "TC": (1024, 231, 240, 190, 0., 9, 238), "TL": (554, 178, 230, 190, -3.5, 12, 226), "MR": (1387, 494, 222, 190, 1.3, 15, 238),
         "BC": (931, 878, 240, 190, 0., 18, 240), "BR": (1310, 797, 228, 188, -2.7, 22, 236)}
SHOOT = {36: 0, 37: 6, 38: 12, 39: 20, 40: 34, 41: 56, 42: 92, 43: 160, 44: 280, 45: 480}              # the card with him at the microphone flies out to the right


@lru_cache(None)
def face(n, empty):
    """A card with round corners, twice its size: picture or plain grey."""
    _, _, w, h, _, _, v = CARDS[n]; w, h = w * 2, h * 2; r = 26
    if empty: x = np.float32(np.linspace(v - 6, v + 6, w))[None, :, None] * np.ones((h, 1, 3), np.float32) * np.float32([1.008, 1, 1])
    else:
        x = cv2.imread(WORK + "/a/004.png")[70:430, 318:738] if n == "MR" else cv2.imread("%s/st/%s.png" % (WORK, n)); x = cv2.resize(cover(x, w, h, .5, .4), (w, h), interpolation=cv2.INTER_AREA if x.shape[1] > w else cv2.INTER_CUBIC).astype(np.float32); x = np.clip((x - 8) * 1.08, 0, 255)
    a = np.zeros((h * 2, w * 2), np.uint8); r *= 2; cv2.rectangle(a, (r, 0), (w * 2 - r, h * 2), 255, -1); cv2.rectangle(a, (0, r), (w * 2, h * 2 - r), 255, -1); [cv2.circle(a, c, r, 255, -1) for c in ((r, r), (w * 2 - r, r), (r, h * 2 - r), (w * 2 - r, h * 2 - r))]
    a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; return cv2.copyMakeBorder(np.dstack([x * a, a]).astype(np.float32), 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=0)


PAGE_SOFT = np.maximum(smooth((np.abs(DX * DY) / (960 * 540) - .15) / .25), .30 * smooth((np.abs(DX) - 520) / 200))[..., None]      # the reel's outer corners are smeared sideways, the rest of the page is sharp


def page(f):
    line = [(w, word(w, BOLD, 144.7, -.07)) for w in ("Back in", "2002")]; gap = 38; total = line[0][1][3] + gap + line[1][1][3]; born = {"Back in": 5, "2002": 13}

    def draw(t):
        s = tab(max(t - LATE, 0), ZOOM); d = np.full((H, W, 3), 255, np.float32); d[..., 0] = 254; d[..., 1] = 253
        for n, (cx, cy, w, h, turn, first, _) in CARDS.items():
            k = f - first
            if k < 0: continue
            yaw = {0: 82., 1: 44.}.get(k, 0.) if n == "ML" else 0.; empty = k == 1 if n == "ML" else k in (0, 2); x, y = 960 + (cx - 960) / 1.037 * s + (tab(t, SHOOT) if n == "MR" else 0), 540 + (cy - 540) / 1.037 * s; c, q = np.cos(np.radians(turn)), np.sin(np.radians(turn)); z = s / 1.037; T = face(n, empty); th, tw = T.shape[:2]
            M = np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]]) @ np.array([[c * z, -q * z, 0], [q * z, c * z, 0], [0, 0, 1.]]) @ np.array([[np.cos(np.radians(yaw)), 0, 0], [0, 1, 0], [np.sin(np.radians(yaw)) / 900, 0, 1.]]) @ np.diag([.5, .5, 1.]) @ np.array([[1, 0, -tw / 2], [0, 1, -th / 2], [0, 0, 1.]]); over(d, T, M)
        x = 855 - total / 2
        for t_, w in line:
            o = min(max(f - born[t_] + 1, 0) * .25, 1.)
            if o: put(d, ink(w, 960 + (x - 960) * s, 540 + 14 * s, s), INK, o)
            x += w[3] + gap
        return d
    d = shutter(draw, f, .5, 11 if f < 10 + LATE or f > 39 else 3); b = cv2.GaussianBlur(d, (0, 0), sigmaX=9, sigmaY=.8); return d + (b - d) * PAGE_SOFT


# ---------------------------------------------------------------- the two pictures of him
PIC = {"a": ((168, 10, 1098, 710), 1.234, 544, 108), "b": ((262, 14, 1622, 1066), 1.0266, 330, 0)}        # the part used, its size, where it lies: he stands on the "p", so that both o's of "Dropout" show beside him


@lru_cache(None)
def raw(d, i):
    (x0, y0, x1, y1), *_ = PIC[d]; x = cv2.imread("%s/%s/%03d.png" % (WORK, d, i))[y0:y1, x0:x1].astype(np.float32); m = cv2.imread("%s/%sm/%03d.png" % (WORK, d, i), 0)[y0:y1, x0:x1].astype(np.float32) / 255
    if d == "a": q = np.clip((x - 7) / 236, 0, 1) ** 1.22; q = q + (q * q * (3 - 2 * q) - q) * .38; x = 255 * q * .93; l = luma(x)[..., None]; x = np.clip(l + (x - l) * 1.10, 0, 255) * np.float32([1.03, 1.01, .97])      # a clean picture, the bright wall held down enough for white type to stand on it
    else: x = np.clip((x - 8) / 240, 0, 1); x = (1 - (1 - x) ** 1.75) ** 1.10; x = 255 * (x + (x * x * (3 - 2 * x) - x) * .30); l = luma(x)[..., None]; x = np.clip(l + (x - l) * 1.30, 0, 255) * np.float32([1.10, 1.0, .985]) * .97
    return np.dstack([x, m * 255])


def between(d, t):
    """Frame t of a shot, also between two of its frames: both are carried along their motion and mixed, so that slowed film still runs smoothly."""
    i = int(np.floor(t)); u = t - i
    if u < .02: return raw(d, i)
    a, b = raw(d, i), raw(d, i + 1); g = [cv2.resize(np.clip(luma(v[..., :3]) * 1.4, 0, 255).astype(np.uint8), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for v in (a, b)]; D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); h, w = a.shape[:2]; my, mx = np.mgrid[:h, :w].astype(np.float32)
    f = [cv2.resize(cv2.GaussianBlur(D.calc(p, q, None), (0, 0), 3), (w, h), interpolation=cv2.INTER_LINEAR) * 2 for p, q in (g, g[::-1])]; A = cv2.remap(a, mx - f[0][..., 0] * u, my - f[0][..., 1] * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); B = cv2.remap(b, mx - f[1][..., 0] * (1 - u), my - f[1][..., 1] * (1 - u), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return A * (1 - u) + B * u


FAR = 1 - (1 - smooth((np.abs(DX) - 470) / 250)) * (1 - smooth((np.abs(DY) - 340) / 190))
slip = lambda f: -344 * .8 ** (f - CUT)                                                                # the camera's way in from the right, as in the reel: a fifth less every frame


def lay_pic(d, t, dx):
    """Picture and matte on the frame. Past its rims the picture runs on, mirrored and drawn wide, so that nothing but wall and shelves shows there (never a second him); out there the reel is out of focus sideways anyway."""
    x = between(d, t); _, k, X, Y = PIC[d]; h, w = x.shape[:2]; u, v = (np.arange(W, dtype=np.float32) - X - dx) / k, (np.arange(H, dtype=np.float32) - Y) / k; far = np.maximum(np.maximum(-u, u - w + 1), 0)
    fold = lambda q, n, c: np.where(q < 0, -q * c, np.where(q > n - 1, n - 1 - (q - n + 1) * c, q)).astype(np.float32); U, V = np.broadcast_to(fold(u, w, .42)[None], (H, W)).copy(), np.broadcast_to(fold(v, h, .45)[:, None], (H, W)).copy()
    p = cv2.remap(x[..., :3], U, V, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101); m = cv2.warpAffine(x[..., 3], np.float32([[k, 0, X + dx], [0, k, Y]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0) / 255
    b = cv2.resize(cv2.GaussianBlur(cv2.resize(p, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), sigmaX=9, sigmaY=2.2), (W, H), interpolation=cv2.INTER_LINEAR); return np.clip(p + (b - p) * np.maximum(FAR, smooth(far / 60)[None])[..., None], 0, 255), m


X0 = 212
BIG = lambda: word("Dropout", BOLD, 420, -.07)
SMALL = lambda s, z=94.5: word(s, BOLD, z, -.07)
#  top line, bottom line, left line, right line, frame by frame (the reel's, its second move three frames earlier here)
T_ = {52: -30, 53: -8, 54: 20, 55: 79, 56: 141, 57: 153.5, 58: 161, 59: 165.5, 60: 169, 61: 171, 62: 173, 64: 174.5, 66: 176, 67: 178, 68: 180, 69: 184, 70: 187, 71: 196, 72: 245, 73: 254, 74: 258, 75: 261, 76: 263, 77: 264, 79: 265.5, 82: 266}
B_ = {52: 1110, 53: 1088, 54: 1076, 55: 1054, 56: 1014, 57: 1006.5, 58: 1002, 59: 999, 60: 996.5, 61: 995, 63: 993, 66: 991, 67: 990, 68: 988, 69: 985, 70: 980, 71: 970, 72: 920, 73: 909, 74: 906, 75: 903.5, 76: 901.5, 77: 900, 80: 898.5, 82: 898}
L_ = {53: -40, 54: -8, 55: 63, 56: 149, 57: 165, 58: 175, 59: 181, 60: 187, 61: 189, 62: 192, 64: 195, 65: 199, 66: 202, 67: 206, 68: 214, 69: 223, 70: 241, 71: 272, 72: 446, 73: 480, 74: 492, 75: 503, 76: 510, 77: 515, 79: 519, 82: 521}
R_ = {53: 1940, 54: 1905, 55: 1811, 56: 1734, 57: 1719, 58: 1710, 59: 1705, 60: 1701, 61: 1696, 63: 1695, 65: 1690, 66: 1687, 67: 1680, 68: 1674, 69: 1661, 70: 1645, 71: 1617, 72: 1426, 73: 1393, 74: 1376, 75: 1365, 76: 1358, 77: 1353, 79: 1348, 82: 1347}
OUT_ = ((90, 265, 899, 518, 1349), (91, 260.5, 902, 508, 1357), (92, 251, 907, 487, 1375), (93, 232, 919.5, 442, 1414), (94, 113, 994, 165, 1647), (95, -14, 1068, -60, 1880), (96, -60, 1140, -200, 2050))
for o in OUT_:
    for t, v in zip((T_, B_, L_, R_), o[1:]): t[o[0]] = v


def lines(d, f):
    """Two across, two down, leaning a hair as in the reel. Drawn by distance, so that a line that leans does not step. Out at the sides the upright ones go soft."""
    if f < 53 or f > 95: return
    m = np.zeros((H, W), np.float32); X, Y = DX + (W - 1) / 2, DY + (H - 1) / 2
    for tb in (T_, B_): y = tab(f, tb) * 1.0019 + 4 - 4 * X / W; m = np.maximum(m, .74 * np.clip(1.9 - np.abs(Y - y), 0, 1))
    for tb in (L_, R_):
        x = tab(f, tb) * 1.0084; v = abs(tab(f + .5, tb) - tab(f - .5, tb)); q = float(smooth((abs(x - 960) - 430) / 330)); s = 3.4 * q + min(v * .30, 26); n = .74 * np.clip((1.9 if q < .4 else 3.) - np.abs(X - x - 2.6 + 2.6 * Y / H), 0, 1)
        if s > .5: n = cv2.GaussianBlur(n, (0, 0), sigmaX=s, sigmaY=.01) * (1 + .25 * q)
        m = np.maximum(m, n)
    put(d, np.clip(m, 0, 1), TYPE, .92)


def scene(d, f):
    """One of the two pictures with the type behind and in front of him."""
    n = 9 if f < 52 else 1; acc = 0
    for j in range(n):
        dx = slip(f + ((j + .5) / n - .5) * .5) if n > 1 else slip(f); x, m = lay_pic(d, f - CUT if d == "a" else clamp((f - TILES) * 21.9 / 36, 0, 21.99), dx); y = x.copy()
        if f >= DROPOUT: put(y, ink(BIG(), X0 + dx, 652) * (1 - m), TYPE)
        acc = acc + y
    x = acc / n; dx = slip(f)
    if f >= CUT + 1: w = SMALL("this college" if f >= 50 else "this", 86); put(x, ink(w, 1124 + dx, 414), TYPE)
    if f >= WALKS: w = SMALL("walks into"); put(x, ink(w, X0 + 31, 758), TYPE)
    if f >= ROC: w2 = SMALL("Roc-A-Fella"); put(x, ink(w2, X0 + 31 + SMALL("walks into")[3] + 17, 758), TYPE)
    lines(x, f); return x


COLS, ROWS, SPIRAL = (0, 572, 1288, W), (0, 364, 764, H), ((0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (1, 0), (1, 1))
PANE = np.float32([247, 243, 244]) * (1 - .10 * smooth(np.hypot(DX / 960, DY / 540) - .35))[..., None]


def field(f):
    k = f - TILES
    if k < 0: return scene("a", f)
    b = scene("b", f)
    if k > len(SPIRAL): return b
    a = scene("a", f) if k < len(SPIRAL) else b; d = a.copy()
    for i, (r, c) in enumerate(SPIRAL):                                                               # a tile is white for a frame, half white over the new picture for the next, then the new picture
        if i > k: break
        s = np.s_[ROWS[r]:ROWS[r + 1], COLS[c]:COLS[c + 1]]; d[s] = PANE[s] if i == k else (PANE[s] * .5 + b[s] * .5 if i == k - 1 else b[s])
    return d


def frame(f):
    d = page(f) if f < CUT else field(f); v = {100: 1., 101: .5, 102: 0., 103: .35}.get(f, 0.); d = np.clip(d, 0, 255); d = d * (1 - v) + (255 - d) * v
    cv2.imwrite("%s/%04d.png" % (OUT, f), np.clip(grain(d, 7000 + f, .7 if f < CUT else 2.2) + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2]); return f


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); R = range(RNG[0], RNG[1] + 1, *RNG[2:])
    with Pool(4) as p:
        for f in p.imap_unordered(frame, R, 1): print(f, end=" ", flush=True)
