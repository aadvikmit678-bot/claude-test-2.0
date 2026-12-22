"""The picture for "The College Dropout and becomes a star overnight. And that's how it went. Every time somebody said no to
Kanye West, he came back bigger", rebuilt from the reel Dgp4RAaocEg (0 - 5.7 s) frame by frame. 1920x1080, 30 fps, 244 frames.
Frame 0 is 21.98 s on the voiceover. All positions below are the reel's own, measured on its 1280x720 frames (K scales them).
python3 build_dropout.py CLIPS_DIR FONT OUT_DIR first last [step]"""
import sys, os, glob, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
D, FONT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, K = 1920, 1080, 1.5; N = 244
PURPLE, PAGE, WALL = (94, 63, 156), 233, 243
lin = lambda a: np.power(np.asarray(a, np.float32) / 255, 2.2)
srgb = lambda a: (np.power(np.clip(a, 0, 1), 1 / 2.2) * 255)
Xn, Yn = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))


@lru_cache(64)
def clip(name): return sorted(glob.glob("%s/%s/*.jpg" % (D, name)))


@lru_cache(90)
def shot(name, i):
    F = clip(name); return cv2.cvtColor(cv2.imread(F[max(0, min(int(i), len(F) - 1))]), cv2.COLOR_BGR2RGB)


def crop(a, ar, cx=.5, cy=.5):
    h, w = a.shape[:2]
    if w / h > ar: n = int(h * ar); x = int((w - n) * cx); return a[:, x:x + n]
    n = int(w / ar); y = int((h - n) * cy); return a[y:y + n]


# ---- type: Inter Display Medium, tightly tracked and 9% wide, as the reel sets it. x-height box and widths come from the ink
TR, SX = -.083, 1.09


@lru_cache(64)
def word(t, tr=TR, sx=SX, fs=260, wt=0):
    f = ImageFont.truetype(FONT, fs); x = fs * .4; pos = []
    for c in t: pos.append(x); x += f.getlength(c) + (tr * fs if c != " " else tr * fs * .3)
    im = Image.new("L", (int(x + fs * .4), int(fs * 1.7)), 0); d = ImageDraw.Draw(im); base = int(fs * 1.15)
    for c, p in zip(t, pos): m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text((p, base), c, font=f, fill=255, anchor="ls", stroke_width=wt); im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(m)))
    a = np.asarray(im, np.float32) / 255; xs = np.where(a.max(0) > .5)[0]; x0, x1 = xs[0], xs[-1] + 1
    return a[:, max(x0 - 20, 0):x1 + 20], (20 if x0 >= 20 else x0), x1 - x0, base, fs, sx


def warp(src, M, inter=cv2.INTER_LINEAR): return cv2.warpPerspective(src, M.astype(np.float64), (W, H), flags=inter, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def fit(src, w):                                                                        # shrink first, so nothing shimmers
    k = w / src.shape[1]; return cv2.resize(src, (max(2, int(round(src.shape[1] * k))), max(2, int(round(src.shape[0] * k)))), interpolation=cv2.INTER_AREA) if k < .8 else src


def tmask(t, cx, base, fs, A=None, stretch=1., vs=1., **kw):
    """word centred on cx (px of the 1280 frame), baseline at base, font size fs; A is an extra 3x3 (1920 space)"""
    a, x0, inkw, b, f0, sx = word(t, **kw); k = fs * K / f0; kx, ky = k * sx * stretch, k * vs; q = max(1., .8 / max(ky, .02)) if ky < .8 else 1.
    if ky < .8: s = cv2.resize(a, None, fx=ky * 1.0, fy=ky * 1.0, interpolation=cv2.INTER_AREA); r = ky
    else: s, r = a, 1.
    M = np.array([[kx / r, 0, cx * K - (x0 + inkw / 2) * kx], [0, ky / r, base * K - b * ky], [0, 0, 1.]])
    return warp(s, M if A is None else A @ M)


def width_fs(t, w, **kw): a, x0, inkw, b, f0, sx = word(t, **kw); return w * f0 / (inkw * sx)


def over(img, m, col, op=1.): c = lin(col); m = (m * op)[..., None]; img *= 1 - m; img += m * c


def quadM(w, h, q): return cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(q) * np.float32([K, K]))


def put(img, pic, q, op=1., gain=1., A=None):
    """pic (sRGB uint8 or linear float) into the quad q (1280 space), antialiased edge"""
    q = np.float32(q); ww = max(np.hypot(*(q[1] - q[0])), np.hypot(*(q[2] - q[3]))) * K; p = fit(pic, ww * 1.15); p = lin(p) if p.dtype == np.uint8 else p
    if gain != 1: p = np.clip(p * gain, 0, 1)
    h, w = p.shape[:2]; p = cv2.copyMakeBorder(p, 2, 2, 2, 2, cv2.BORDER_REPLICATE); al = np.zeros(p.shape[:2], np.float32); al[2:-2, 2:-2] = 1
    M = quadM(w, h, q) @ np.array([[1, 0, -2.], [0, 1, -2.], [0, 0, 1]]); M = M if A is None else A @ M
    a = warp(al, M)[..., None] * op; img *= 1 - a; img += warp(p, M) * a


rect = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s * K) if s > .15 else a


def lens(img, k=.12, r0=0., border=None):
    """the reel's pincushion: p' = p (1 + k (r2 - r0)), r in half widths"""
    x, y = (Xn - W / 2 + .5) / (W / 2), (Yn - H / 2 + .5) / (W / 2); r = np.sqrt(x * x + y * y); u = r.copy()
    for _ in range(6): u = r / (1 + k * (u * u - r0))
    f = np.where(r > 1e-6, u / np.maximum(r, 1e-6), 1 / (1 - k * r0)); return cv2.remap(img, (x * f * W / 2 + W / 2 - .5).astype(np.float32), (y * f * W / 2 + H / 2 - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


rng0 = np.random.default_rng(5); PG = cv2.GaussianBlur(rng0.normal(0, 1, (9, 16)).astype(np.float32), (0, 0), .8); PG = cv2.resize(PG, (W, H), interpolation=cv2.INTER_CUBIC)


def page(level, soft=0.):
    """paper: flat grey-white, a breath of unevenness; soft > 0 is the dark line round the frame while the camera whips"""
    v = level + PG * 1.1 + 1.5 * (1 - np.abs(Xn / W * 2 - 1)); im = np.repeat(lin(v)[..., None], 3, 2)
    if soft > 0:
        e = np.minimum(np.minimum(Xn, W - 1 - Xn), np.minimum(Yn, H - 1 - Yn)); im *= (1 - .42 * min(soft, 1) * np.exp(-e / (4.5 * K)))[..., None]
    return im


def smear(img, dx, dy, n=15):
    """motion blur along a straight path (px of the 1280 frame)"""
    L = np.hypot(dx, dy) * K
    if L < 1: return img
    s = int(np.ceil(L)) | 1; k = np.zeros((s + 2, s + 2), np.float32); c = (s + 1) / 2; cv2.line(k, (int(round(c - dx * K / 2)), int(round(c - dy * K / 2))), (int(round(c + dx * K / 2)), int(round(c + dy * K / 2))), 1., 1, cv2.LINE_AA); return cv2.filter2D(img, -1, k / k.sum(), borderType=cv2.BORDER_REPLICATE)


def about(s, cx=640., cy=360., dx=0., dy=0.): cx, cy = cx * K, cy * K; return np.array([[s, 0, cx - s * cx + dx * K], [0, s, cy - s * cy + dy * K], [0, 0, 1.]])


# ================= A: footage, the nine cells, a word at a time (reel f0-17) =================
ZA = [1.194, 1.165, 1.129, 1.103, 1.089, 1.0767, 1.0659, 1.054, 1.0487, 1.0405, 1.0343, 1.029, 1.0235, 1.0206, 1.0161, 1.0123, 1.0096, 1.0066, 1.0042, 1.0016, 1.]
CELL = [("BR", [(896, 505), (1290, 514), (1290, 730), (898, 730)]), ("BL", [(-10, 507), (396, 500), (394, 730), (-10, 730)]), ("TR", [(884, -10), (1290, -10), (1290, 211), (884, 220)]),
        ("TL", [(-10, -10), (406, -10), (406, 226), (-10, 216)]), ("BC", [(417, 491), (863, 491), (870, 730), (410, 730)]), ("MR", [(868, 240), (1290, 228), (1290, 497), (868, 480)]),
        ("ML", [(-10, 228), (412, 240), (412, 480), (-10, 497)]), ("TC", [(417, -10), (863, -10), (860, 231), (422, 231)]), ("C", [(427, 240), (853, 240), (853, 480), (427, 480)])]
FADE = [1, 1, .75, .37, .17, .06]


def footage(i, s, bl=0., g=1.):
    a = shot("bleachers", i); h, w = a.shape[:2]; im = put_full(a, s); im = grade(im) * g; return blur(im, bl)


def put_full(a, s):
    h, w = a.shape[:2]; f = max(W / w, H / h) * s; M = np.array([[f, 0, W / 2 - f * w / 2], [0, f, H / 2 - f * h / 2], [0, 0, 1.]]); return cv2.warpPerspective(lin(a), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)


def grade(im): y = im @ np.float32([.3, .59, .11]); im = y[..., None] + (im - y[..., None]) * .92; return np.clip(im * 1.02, 0, 1) ** 1.22        # deep blacks, as the reel's own shot


BA = [7., 5.5, 3.6, 1.5, 0]


def shot_a(o):
    b = BA[o] if o < len(BA) else 0; im = footage(o, ZA[o] * 1.0, b)
    if o < 7: m = tmask("The", 640, 383, 64)
    else: m = tmask("College", 640, 383, 64)
    over(im, np.clip(blur(m, b * .62) * (1.15 if b else 1), 0, 1), (255, 255, 255))
    for j, (n, q) in enumerate(CELL):
        age = o - 2 * j
        if 0 <= age < len(FADE): put(im, np.full((40, 60, 3), 243, np.uint8), q, FADE[age])
    return im


# ================= B: the shot drops back into a polaroid between two words (reel f21-39) =================
def shot_b(t, src, si, left, right, crop_y=.5, fw=(300, 1046), fz=65):
    """t: the reel's own frame number, 21-39. src clip, si its frame"""
    s = (.965 + .304 * np.exp(-(t - 21) / 3.6)) / .985; hot = max(0., 1 - (t - 21) / 4.) if t < 25 else 0.; bl = 0 if t < 37.2 else 1.6 if t < 38.4 else 4.2
    pic = crop(shot(src, si), 1.9, .5, crop_y); g = put_full(crop(shot(src, si), W / H, .5, crop_y), 1.02); y = blur((g @ np.float32([.3, .59, .11])), 9.); im = np.repeat((y * .125 + .0006)[..., None], 3, 2)
    A = about(s, 640, 362); card = np.zeros_like(im); P = grade(lin(pic)) if src == "bleachers" else lin(pic); P = P ** (1 + .45 * hot); y = (P @ np.float32([.3, .59, .11]))[..., None]; P = np.clip(P + (y - P) * .5 * hot, 0, 1)
    put(card, np.full((60, 90, 3), 236, np.uint8), rect(400, 204, 880, 520), A=A); cm = np.zeros((H, W, 3), np.float32); put(cm, np.full((60, 90, 3), 255, np.uint8), rect(400, 204, 880, 520), A=A)
    put(card, P, rect(435, 230, 849, 447), gain=1 + 6. * hot ** .9 if hot else 1., A=A)
    if hot: card = np.clip(card * (1 + .5 * hot) + cm * .02, 0, 1)
    im = im * (1 - cm) + card * cm
    if hot:                                                                             # it arrives blown out, light spilling off the card
        glow = blur(cm[..., 0], 5) * .9 * hot ** .35 + blur(cm[..., 0], 14) * .62 * hot ** .5 + blur(cm[..., 0], 34) * .42 * hot ** .7 + blur(cm[..., 0], 80) * .2 * hot; im += glow[..., None] * np.float32([.96, .98, 1.]) * (1 - cm * .97); im = im * (1 - .55 * hot) + blur(im, 2.6) * .55 * hot
    for w, cx in ((left, fw[0]), (right, fw[1])): over(im, tmask(w, cx, 383 - (65 - fz) * .36, fz, A=about(s / 1.0, 640, 360)), (236, 236, 236))
    return lens(blur(np.clip(im, 0, 1), bl), .06, .2)


# ================= C, D: the stretched "and", then full-frame shots bowed by the lens (reel f40-55) =================
def shot_c(o):
    im = page(PAGE); f = o - 36                                                         # reel frame 40 + f
    if f < 4:
        w = [352, 306, 273, 255][f]; h = w * 9 / 16; put(im, crop(shot("bear", f), 16 / 9), rect(640 - w / 2, 360 - h / 2, 640 + w / 2, 360 + h / 2)); fs = width_fs("and", 203) * w / 255; b = 360 + 45 * w / 255
        if f == 0: over(im, tmask("and", 640, b, fs), PURPLE)
        elif f < 3: fk = width_fs("and", [0, 756, 665][f]); hh = [0, 119, 105][f] / 142; over(im, tmask("and", 640, 360 + [0, 57, 50][f], width_fs("and", 290) * hh, stretch=[0, 756, 665][f] / (290 * hh)), (6, 6, 6))
        else: over(im, tmask("and", 640, b, fs), (250, 250, 250))
        return lens(blur(im, [5., 3.2, 2.5, .5][f]), .12, .02)
    w = [477, 449, 427, 409][f - 4]; h = w * 9 / 16; put(im, crop(shot("beat", f), 16 / 9), rect(640 - w / 2, 360 - h / 2, 640 + w / 2, 360 + h / 2)); k = w / 477
    if f < 7: over(im, tmask("and", 640, 360 + 41 * k, width_fs("and", 188 * k)), (250, 250, 250))
    else: over(im, tmask("becomes", 640, 360 + 33 * k, width_fs("still", 112)), PURPLE)
    return lens(im, .12, .06)


def shot_d(o):
    f = o - 44; im = page(PAGE); s = [.905, .896, .889, .884, .955, .94, .928, .92][f]
    if f < 4: a = lin(crop(shot("tvshow", f), 16 / 9)) * 1.35
    else: a = lin(255 - crop(shot("itproducer", f - 4), 16 / 9)); a = np.clip(a - .012, 0, 1) * .8 * np.float32([.86, .95, 1.])     # the magazine page as a negative, a dark page of type like the reel's
    h, w = a.shape[:2]; X = W / K * s / 2; Y = H / K * s / 2; put(im, np.clip(a, 0, 1), rect(640 - X, 360 - Y, 640 + X, 360 + Y))
    fs = width_fs("still", 118) * (s / .889 if f < 4 else s / .93); over(im, tmask("becomes", 640, 392, fs), PURPLE if f == 0 else (250, 250, 250))
    im = lens(im, .12, 0.)
    return smear(blur(im, 1.5), 3, 9) if f == 6 else smear(blur(im, 3.6), 5, 26) if f == 7 else im


# ================= E: a picture with a word each side; the right one is typed wrong, blacked out, then lands (reel f56-79) =================
SHAKE = [(54, -15, 2.2), (4, 33, 1.0), (15, 9, 1.8), (9, 3, .9)]                       # the whip's smear on its first four frames: dx, dy, softness
XE = [151, 111, 78, 60, 47, 36, 28, 21, 16, 11, 8, 6, 4, 3, 2, 1, 1, 0]


def shot_e(o):
    f = o - 52; x = XE[f] if f < len(XE) else 0; y = 41 * np.exp((o - 91) / 3.6); soft = [1, .9, .8, .5][f] if f < 4 else 0; im = page(PAGE + (4 if o >= 89 else 0), soft); pic = crop(shot("plaque", f), 1.332)
    out = o - 89; dim = [1, .82, .66][out] if out >= 0 else 1.; P = lin(pic) * .98
    if out >= 1: P = P * .93 + .03
    if out == 2: P = mosh(P, 3)
    if out == 2: im = tint_blocks(im, 9)
    put(im, P, rect(328 + x, 122 + y, 958 + x, 595 + y)); wc = lambda a: tuple(int(c * dim + 235 * (1 - dim)) for c in a); lx, base = 160 + x, 377 + y; fl = width_fs("haven't", 149)
    if f == 0: over(im, tmask("star", lx, base, fl * 1.4), PURPLE)
    elif f < 4: put(im, np.full((9, 9, 3), 0, np.uint8), rect(lx - 105, 329 + y, lx + 105, 388 + y))
    else: over(im, tmask("a star", lx, base, fl), wc((8, 8, 8)))
    rx = 1111 + x
    if f in (5, 6): over(im, tmask("A star", rx, base + 2, fl * 1.3), PURPLE)
    elif f in (7, 8): over(im, tmask("* st>r", rx - 2, base + 2, fl * 1.3), PURPLE)
    elif f == 9: over(im, tmask("* st'>}", rx - 2, base + 2, fl * 1.3), PURPLE)
    elif f in (10, 11, 12):
        over(im, tmask("* s" if f == 10 else "overnight", rx - (88 if f == 10 else 0), base + 2, fl * 1.3), PURPLE if f == 10 else (8, 8, 8)); put(im, np.full((9, 9, 3), 0, np.uint8), rect(rx - 105 + (18 if f == 10 else 0), 329 + y, rx + 105 + (18 if f == 10 else 0), 388 + y))
    elif f == 13: over(im, tmask("overnight", rx, base + 4, fl * 1.3, wt=1), (4, 4, 4))
    elif f > 13: over(im, tmask("overnight", rx, base, fl), wc((8, 8, 8)))
    if f < 4: dx, dy, b = SHAKE[f]; im = smear(blur(im, b), dx, dy)
    return blur(im, [0, .7, 1.2][out]) if out >= 0 else im


def mosh(P, seed):
    """macroblocks knocked out of place and off colour, for one frame: the shot goes cold and a few blocks turn"""
    r = np.random.default_rng(seed); P = np.clip(P, 0, 1).copy(); h, w = P.shape[:2]; bw, bh = w // 10, h // 9; o = P.copy(); y = P @ np.float32([.3, .59, .11]); P = np.clip((P - .02) * np.float32([.78, .93, 1.24]), 0, 1); m = np.zeros((h, w, 4), np.float32)
    for _ in range(15):
        x, yy = int(r.integers(0, 10)) * bw, int(r.integers(0, 9)) * bh; n, k = int(r.integers(1, 4)) * bw, int(r.integers(1, 3)) * bh; c = np.float32([(.18, .85, .42), (.95, .25, .62), (.55, .3, .95), (.2, .5, 1.), (.75, .9, 1.)][r.integers(0, 5)]); m[yy:yy + k, x:x + n, :3] = c; m[yy:yy + k, x:x + n, 3] = r.uniform(.25, .6)
    m = cv2.GaussianBlur(m, (0, 0), 2.2 * w / 900); d = np.stack([np.roll(o, bw // 2, 1)[..., k] for k in range(3)], -1); a = m[..., 3:]; return np.clip(P * (1 - a) + (d * .55 + m[..., :3] * (y[..., None] * .7 + .12)) * a, 0, 1)


def tint_blocks(im, seed):
    r = np.random.default_rng(seed); g = r.normal(0, 1, (9, 16, 3)).astype(np.float32) * np.float32([.022, .014, .006]); g = blur(cv2.resize(g, (W, H), interpolation=cv2.INTER_NEAREST), 5); g -= np.float32([.05, .03, -.03]); return np.clip(im + g, 0, 1)


# ================= F: one word at a time on black (reel f80-124) =================
FW = [(92, "And", 64, 0), (103, "that's", 64, 0), (109, "how", 128, 0), (112, "it", 64, 0), (116, "went", 64, 1)]


def shot_f(o, ghost=True):
    im = np.zeros((H, W, 3), np.float32) + .00015; n = o - 92; dy = ([-116, -94, -74, -60, -49, -41, -34, -28, -23, -19, -15, -12, -9, -7, -5, -3, -2, -1] + [0] * 40)[n]; st, w, fs, pur = [q for q in FW if q[0] <= o][-1]; b = 384 + dy + (24 if fs > 100 else 0); fs = width_fs("need", 190) * (fs / 64)
    m = tmask(w, 640, b, fs)
    if pur:
        a = o - st; g = np.exp(-a / 2.2); c = lin((122, 87, 192)) + (lin((150, 112, 214)) - lin((122, 87, 192))) * g; im += (blur(m, 7) * .30 + blur(m, 26) * .34)[..., None] * lin((92, 58, 170)) * (.10 + .9 * g); mm = m[..., None]; return im * (1 - mm) + mm * c
    if n < 2 and ghost:                                                                 # the last picture's blocks still dying in the dark
        r = np.random.default_rng(4); g = np.zeros((72, 128, 3), np.float32); q = [.55, .2][n]
        g[18:28, 60:74] = lin((132, 20, 150)) * q; g[25:31, 59:81] += r.random((6, 22, 3)).astype(np.float32) * lin((60, 90, 90)) * q; g[18:31, 74:81] += lin((40, 34, 46)) * q; g[0:7, 59:76] += lin((58, 58, 54)) * q * .7; g[44:56, 76:81] += lin((44, 40, 12)) * q * .6; im += blur(cv2.resize(g, (W, H), interpolation=cv2.INTER_NEAREST), 2.4)
    b_ = [2.0, 1.4, .8][n] if n < 3 else 0; m = smear(blur(m, b_), 0, [22, 13, 8][n]) if n < 3 else m; over(im, np.clip(m * (1.2 if n < 3 else 1), 0, 1), (255, 255, 255)); return im


# ================= G: two frames of broken signal (reel f125, f126) =================
def nz(r, sx, sy, inter=cv2.INTER_CUBIC): return cv2.resize(r.normal(0, 1, (int(H / (sy * K)) + 2, int(W / (sx * K)) + 2)).astype(np.float32), (W, H), interpolation=inter)


def contour(f, k):
    """thin lines where a field crosses its levels"""
    f = f * k; gx, gy = cv2.Sobel(f, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(f, cv2.CV_32F, 0, 1, ksize=3) / 8; d = np.abs(np.mod(f, 1) - .5) / (np.sqrt(gx * gx + gy * gy) + 1e-4); return np.clip(1.15 - d, 0, 1)


def signal(seed):
    """three textures of a decoder that has lost the picture: dragged red streaks, wavy pulled columns, contour lines"""
    r = np.random.default_rng(seed); body = nz(r, 150, 26) + nz(r, 50, 9) * .7; st = nz(r, 26, 1.2) * .55 + nz(r, 70, 2.) * .5 + nz(r, 7, 1.1) * .4; v = np.clip(st * .5 + body * .42 + .06, 0, 1.4)
    S = np.stack([v * .50, v ** 3 * .02, v * .11], -1); l = contour(nz(r, 46, 8) + nz(r, 15, 4) * .4 + body * .4, .8) * np.clip(nz(r, 60, 14) + .15, 0, 1); hot = np.clip(nz(r, 40, 10) * .7, 0, 1); S = S + l[..., None] * (np.float32([.66, .06, .17]) * (1 - hot[..., None]) + np.float32([.72, .55, .58]) * hot[..., None])
    wob = (nz(r, 60, 5) * 1.5 + nz(r, 24, 12) * 1.6) * K; n = 1300; a = r.random(n).astype(np.float32); hue = r.random(n).astype(np.float32); on = np.interp(np.arange(n), np.arange(0, n, 12), r.random(len(range(0, n, 12)))).astype(np.float32) > .33; v = np.clip(a - .3, 0, 1) ** 1.5 * 1.7 * on
    row = np.stack([v, v * np.where(hue > .55, .82, .05), v * np.where(hue > .55, .84, .26)], -1)[None]; B = cv2.remap(row, ((Xn + wob) * n / W).astype(np.float32), np.zeros_like(Xn), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    f = nz(r, 34, 10) + nz(r, 12, 5) * .4; c = contour(f, 1.15) * np.clip(nz(r, 30, 12) * .5 + .6, 0, 1); w = np.clip(nz(r, 110, 60) * .5 + .4, 0, 1)[..., None]; C = np.clip(body * .22 + .62 + st * .16, 0, 1)[..., None] * np.float32([.50, .03, .12]) + c[..., None] * (np.float32([.85, .10, .24]) * (1 - w) + np.float32([.80, .60, .44]) * w)
    S, B, C = (np.nan_to_num(np.clip(q, 0, 1)).astype(np.float32) ** 1.9 for q in (S, B, C)); return S, B, C, r


def glitch(im, which, seed):
    im = im.copy(); S, B, C, r = signal(seed); Y = lambda v: int(v * K); br = nz(r, 14, 40)

    def line(y0, y1, T=None, full=.6):                                                    # a torn strip with a broken bright hairline along each edge
        a, b = Y(y0), Y(y1)
        if T is not None: im[a:b] = np.maximum(im[a:b], T[a:b])
        for yy in (a, b - 1): k = np.clip(br[yy] + full, 0, 1) * (r.random(W // 3 + 1).repeat(3)[:W] > .35); im[yy:yy + 2] = np.maximum(im[yy:yy + 2], (k[:, None] * np.where(nz(r, 30, 40)[yy][:, None] > .1, np.float32([.52, .5, .46]), np.float32([.6, .05, .06]))).astype(np.float32))
    if which == 0:
        for _ in range(46): x, y = int(r.integers(340, 960) * K), int(r.integers(35, 112) * K); im[y:y + 1, x:x + int(r.integers(5, 26))] = np.float32([.015, .01, .3])
        line(137, 138, None, .7); line(147, 149, None, .5); line(210, 222, S * 1.2, .8)
        y0, y1 = Y(222), Y(392); u = np.linspace(-1, 1, y1 - y0); e = (535 - 60 * np.abs(u) ** 2.4)[:, None] * K + br[y0:y1] * 8; m = np.clip((e - Xn[y0:y1]) / 14, 0, 1)[..., None]; im[y0:y1] = np.maximum(im[y0:y1] * (1 - m * .8), S[y0:y1] * m * 1.25)
        y0, y1 = Y(250), Y(386); st = nz(r, 26, 2.2) * .7 + nz(r, 8, 1.6) * .5; u = np.linspace(-1, 1, y1 - y0)[:, None]; m = np.clip((st[y0:y1] - .1) * 2.2, 0, 1) * np.clip((Xn[y0:y1] / K - 1090 - 130 * np.abs(u + .1) ** 1.5) / 60, 0, 1); im[y0:y1] = np.maximum(im[y0:y1], m[..., None] * np.float32([.02, .42, .29])); y0 = Y(366); m = np.clip((Xn[y0:y1] / K - 950) / 120, 0, 1)[..., None]; im[y0:y1] = np.maximum(im[y0:y1], C[y0:y1] * m)
        line(391, 393, None, .9); line(490, 506, S * 1.7, .9); line(573, 591, S * 1.5, .9); a, b = Y(577), Y(589); m = (np.abs(Xn[a:b] / W - .43) < .1)[..., None]; im[a:b] = np.maximum(im[a:b] * (1 - m), B[a:b] * m); a = Y(688); im[a:] = np.maximum(B[a:], S[a:] * .5); line(687, 690, None, .8)
        g = np.zeros((H, W), np.float32)
        for a, c in ((178, 256), (281, 285), (356, 395), (405, 429)): g[Y(172):Y(194), Y(a):Y(c)] = 1
        im += blur(g, 1.2)[..., None] * np.float32([.004, .008, .95]); im[Y(215):] += (np.exp(-((Xn[Y(215):] / K - 440) / 3.) ** 2) * .16)[..., None] * np.float32([.04, .0, 1.])
    else:
        a, b = Y(2), Y(50); m = (np.clip((Xn[a:b] / K - 112) / 20, 0, 1) * np.clip((672 - Xn[a:b] / K) / 10, 0, 1))[..., None]; im[a:b] = np.maximum(im[a:b], np.where(Xn[a:b, :, None] / K < 500, blur(S, 2.4)[a:b] * 1.5 + C[a:b] * .4, C[a:b] * .8) * m)
        y0, y1 = Y(55), Y(302); z = S[y0:y1] * 1.25; bh, bw = Y(27.2), Y(78); z[:Y(98)] *= np.where((np.arange(Y(98)) // 3) % 2 == 0, 1.15, .25)[:, None, None].astype(np.float32)
        for j, y in enumerate(range(0, y1 - y0, bh)):
            for i, x in enumerate(range(0, W, bw)):
                k, sl = r.random(), np.s_[y:y + bh, x:x + bw]; ab = np.s_[y0 + y:min(y0 + y + bh, y1), x:x + bw]; right = i / (W / bw)
                if j == 0 or (j < 3 and k > .24 + .5 * right): continue
                if j >= 3 and k < .30 - .12 * right: z[sl] = 0
                elif k < .62 - .42 * right: z[sl] = B[ab] * 1.1 + S[ab] * .35
                elif k < .74: z[sl] = S[ab] * .6 + np.float32([.055, .001, .008])
                else: z[sl] = C[ab] * 1.15
        im[y0:y1] = np.maximum(im[y0:y1], z); line(54, 56, None, .8); line(301, 303, None, .8); line(397, 412, S * .7, .8); a, b = Y(399), Y(411); m = (Xn[a:b] / K > 480)[..., None] * np.clip(nz(r, 90, 60)[a:b] + .5, 0, 1)[..., None]; im[a:b] = np.maximum(im[a:b], B[a:b] * m)
        a, b, c, d = Y(512), Y(568), Y(1119), Y(1277); im[a:b, c:d] = C[a:b, c:d] * 1.15; a, b, c, d = Y(512), Y(531), Y(650), Y(800); im[a:b, c:d] = np.maximum(im[a:b, c:d], S[a:b, c:d] * (S[a:b, c:d, :1] > .4))
    return np.clip(im, 0, 1)


def pull(im, seed):
    """every few columns slip up or down on their own"""
    r = np.random.default_rng(seed); d = r.normal(0, 9, W // 14 + 1).repeat(14)[:W].astype(np.float32) * K; return cv2.remap(im, Xn, Yn + d[None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


# ================= H: a wall of pictures round one line (reel f127-170) =================
SW = {127: 1.85, 128: 1.566, 129: 1.442, 130: 1.324, 131: 1.242, 132: 1.196, 133: 1.161, 134: 1.132, 135: 1.107, 136: 1.089, 137: 1.074, 138: 1.058, 139: 1.048, 140: 1.039, 141: 1.031, 142: 1.024, 143: 1.017, 144: 1.013, 145: 1.01, 146: 1.007, 147: 1.004, 148: 1.002, 149: 1.001}
LX = {150: 0, 151: -.4, 152: -1, 153: -2.2, 154: -3.4, 155: -4.6, 156: -6, 157: -7.6, 158: -9.6, 159: -12, 160: -15, 161: -18, 162: -21.6, 163: -25.6, 164: -30, 165: -35.6, 166: -41.6, 167: -48.6, 168: -57, 169: -70, 170: -92}
# picture n: its corners on the wall at rest, how far it moves against the line (depth), the frame it burns in on
Q = {1: ([(878, 396), (1038, 398), (1044, 636), (883, 627)], .82, 127), 2: ([(491, 551), (851, 556), (857, 765), (487, 765)], 1.18, 129), 3: ([(375, 93), (577, 97), (577, 229), (378, 226)], .67, 131), 4: ([(14, 465), (422, 458), (419, 663), (0, 693)], .72, 133),
     5: ([(973, 60), (1291, 38), (1274, 241), (965, 248)], .72, 135), 6: ([(714, -92), (884, -97), (888, 77), (712, 80)], 1.1, 137), 7: ([(194, 158), (330, 161), (333, 341), (199, 342)], .9, 139), 8: ([(1071, 583), (1330, 600), (1338, 762), (1078, 745)], 1.15, 141), 9: ([(1013, 312), (1154, 312), (1154, 406), (1013, 405)], .85, 143)}
BURN = [None, 170., 60., 12., 3.8, 1.7]                                                       # white first, then the exposure falls: gain per frame after it lands
ORDER = [6, 3, 5, 4, 7, 1, 9, 2, 8]


def wall(r, words, pics, i, most=700, move={}):
    """r: the reel's frame, 127-170; words: [(text, colour)]; pics: slot -> (clip, first frame, cx, cy, mono); i: frames since it began"""
    s = SW.get(r, 1.); x = LX.get(r, 0); f = r - 127; im = page(WALL, [1, .9, .8, .5][f] if f < 4 else 0)
    fs = 47.5; gap = 41; ws = [word(t)[2] * SX * fs / 260 for t, _ in words]; tot = sum(ws) + gap * (len(ws) - 1)
    if tot > most: q = most / tot; fs *= q; gap *= q; ws = [v * q for v in ws]; tot = most
    cx = 648 - tot / 2; A = about(s, 648, 360, x, 0); tm = []
    for (t, c), w in zip(words, ws): tm.append((tmask(t, cx + w / 2, 375, fs, A=A), c)); cx += w + gap
    allm = np.clip(sum(m for m, _ in tm), 0, 1)
    if f >= 1:                                                                          # the line's own echo, printed faintly up and down the wall
        p = 5.6 * K; L = int(205 * K); k = np.zeros((2 * L + 1, 1), np.float32)
        for j in range(int(-L // p), int(L // p) + 1): k[int(L + j * p)] = 1 - abs(j * p / L) ** 1.8
        e = cv2.filter2D(allm, -1, k, borderType=cv2.BORDER_CONSTANT); e = cv2.GaussianBlur(e, (0, 0), .9); im *= (1 - np.clip(e * .0062, 0, .075))[..., None]
    for n in ORDER:
        q, m, on = Q[n]; age = r - on
        if age < 0 or n not in pics: continue
        name, st, px, py, mono = pics[n]; q = np.float32(q) + np.float32(move.get(n, (0, 0))); S = 1 + (s - 1) * m; q = (q - (648, 360)) * S + (648, 360) + (x * m, 0); ar = np.hypot(*(Q[n][0][1][0] - Q[n][0][0][0], Q[n][0][1][1] - Q[n][0][0][1])) / np.hypot(Q[n][0][3][0] - Q[n][0][0][0], Q[n][0][3][1] - Q[n][0][0][1]); a = crop(shot(name, st + i), ar, px, py)
        if mono < 0: a = np.clip(a.astype(np.float32) * -mono, 0, 255).astype(np.uint8)
        elif mono: a = np.repeat(np.clip(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32) * mono, 0, 255).astype(np.uint8)[..., None], 3, 2)
        if age == 0: put(im, np.full((40, 60, 3), 255, np.uint8), q); continue
        P = lin(fit(a, np.hypot(*(q[1] - q[0])) * K * 1.15))
        if age < len(BURN): y = (P @ np.float32([.3, .59, .11]))[..., None]; g = BURN[age] if age == 5 else BURN[age] * float(np.clip(.2 / (y.mean() + .01), .8, 3.4)); P = np.clip((y + (P - y) * 1.9) * g + .004 * g, 0, 1); P = np.where(P > .9, 1, P)
        put(im, P, q)
    for m, c in tm: over(im, m, c)
    if f < 4: dx, dy, b = SHAKE[f]; im = smear(blur(im, b), dx * .8, dy)
    if r >= 169:                                                                        # the exposure runs away and only the darkest things are left
        im = smear(blur(im, 9), 26 if r == 169 else 34, 4); im = np.clip((im + (.009 if r == 169 else .015)) * (30 if r == 169 else 46), 0, 1)
    return im


NO = {1: ("no_chaka", 0, .5, .4, -1.7), 2: ("no_office", 6, .5, .3, 0), 3: ("no_sway", 0, .5, .5, 0), 4: ("no_think", 0, .62, .4, 1.05), 5: ("no_kimmel", 0, .5, .5, 0), 6: ("no_zane", 0, .4, .5, 0), 7: ("no_fifty", 0, .5, .3, 0), 8: ("no_tmz", 0, .6, .5, 0), 9: ("no_label", 0, .5, .2, 0)}
BIG = {1: ("big_grammy", 0, .5, .4, 0), 2: ("big_yeezus", 0, .5, .3, 0), 3: ("big_sign", 0, .5, .5, 0), 4: ("big_globe", 0, .5, .6, 0), 5: ("big_sparks", 12, .7, .5, 0), 6: ("big_lasers", 0, .5, .9, 0), 7: ("big_suit", 0, .5, .3, 0), 8: ("big_donda", 0, .5, .6, 0), 9: ("big_pablo", 0, .5, .5, 0)}
INK = (10, 10, 10)
L1 = [("Every", INK), ("time", INK), ("somebody", INK), ("said", INK), ("no", PURPLE)]; L2 = [("he", INK), ("came", INK), ("back", INK), ("bigger", PURPLE)]


def frame(o):
    if o < 18: return shot_a(o)
    if o < 36: return shot_b(21 + (o - 18) * 18 / 17., "bleachers", o, "College", "Dropout", fw=(262, 1018 + 32))
    if o < 44: return shot_c(o)
    if o < 52: return shot_d(o)
    if o < 92: return shot_e(o)
    if o < 131: return shot_f(o)
    if o < 133: return glitch(smear(blur(shot_f(130) * .8, 1.6), 7, 1) if o == 131 else pull(smear(blur(shot_f(130) * .75, 1.2), 2, 22), 5), o - 131, 11 + 9 * (o - 131))
    if o < 177: return wall(127 + min(o - 133, 43), L1, NO, o - 133, 632, {7: (-44, -34)})
    if o < 200:
        im = shot_b(21 + (o - 177) * 18 / 22., "power", o - 177, "to", "Kanye West", .35, (330, 1068), 56)
        return im if o < 198 else glitch(im * .16 if o == 198 else pull(smear(im * .06, 2, 22), 6), o - 198, 31 + 9 * (o - 198))
    return wall(127 + min(o - 200, 43), L2, BIG, o - 200)


GR = np.random.default_rng(8)


def finish(im, o): g = np.random.default_rng(900 + o).normal(0, 1, (H, W, 1)).astype(np.float32); return np.clip(srgb(im) + g * .9 + .5, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    from multiprocessing import Pool
    a, b, st = int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(OUT, exist_ok=True); cv2.setNumThreads(1)

    def one(o): cv2.imwrite("%s/%04d.png" % (OUT, o), cv2.cvtColor(finish(frame(o), o), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return o
    ids = [int(v) for v in os.environ["ONLY"].split(",")] if os.environ.get("ONLY") else range(a, b, st)
    with Pool(4) as p: list(p.imap_unordered(one, ids))
