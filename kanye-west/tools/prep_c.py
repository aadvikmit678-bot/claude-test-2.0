"""Scene C: "At that point, the only person who could ever cancel Kanye was Kanye himself." (VO 42.40-47.43 s)
The pictures of the portrait, in the language of reel DhN2cd6ty4N 0:00-0:02 (one portrait whose look changes every few frames).

    python3 -I tools/prep_c.py looks      the user's five images and the base still, all on the same pair of eyes
    python3 -I tools/prep_c.py treat      the in-between looks: fade in, smear, negatives, flashes, static
    python3 -I tools/prep_c.py cards      the eight screens: his own loudest moments, every one of them looking at him
    python3 -I tools/prep_c.py years      the same eyes from 2002 to the last stare, one plate (film frames 100-151)

The base is ed_never 0:01.23 (gpt-frames/KANYE_base_frame.png), the five looks are the user's own images (gpt-frames/from-user).
Everything is made at 2112x1188 (10 % larger than the frame), so the scene can push in without enlarging pixels.
"""
import os, subprocess, sys
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.abspath(os.path.join(HERE, '..')); G = os.path.join(ROOT, 'gpt-frames'); PROJ = os.path.join(ROOT, 'cancel-scene'); OUT = os.path.join(PROJ, 'assets', 'img'); CLIPS = os.path.join(PROJ, 'assets', 'clips')
S = 1.1; W, H = int(1920 * S), int(1080 * S); EX, EY = 948.0, 452.0                # every pair of eyes sits here (in 1920x1080)

# file, the point between the pupils and the scale to the common size, the zone that stays rigid (out x0 x1 y0 y1), the source edge to land on (None: just crop)
LOOKS = dict(base=('KANYE_base_frame.png', (943.6, 406.0), 1.030, (300, 1600, 100, 900), (None, None, 0, None)),
             xray=('from-user/xray.webp', (955.9, 407.5), 1.025, (520, 1400, 105, 760), (0, 1920, 0, 1080)),
             moon=('from-user/moon.webp', (947.3, 413.5), 1.040, (420, 1480, 110, 860), (None, None, 0, None)),
             halo=('from-user/halo.webp', (950.7, 482.8), 1.035, (420, 1480, 60, 700), (None, None, None, 1080)),
             blueprints=('from-user/blueprints.webp', (949.5, 484.3), 1.045, (600, 1300, 100, 760), (0, 1920, 0, 1080)),
             handwriting=('from-user/handwriting.webp', (954.8, 505.2), 0.975, (600, 1300, 110, 760), (0, 1920, 0, 1080)))


def axis(n, e_out, e_src, s, r0, r1, a, b):
    """the source coordinate of every output coordinate: rigid between r0 and r1, easing outside to land on the picture's own edge"""
    o = np.arange(n, dtype=np.float64); k = lambda v: e_src + (v - e_out) / s; y = k(o)
    if a is not None: t = np.clip((r0 - o) / r0, 0, 1); y = y + (a - k(0)) * t * t
    if b is not None: t = np.clip((o - r1) / (n - 1 - r1), 0, 1); y = y + (b - 1 - k(n - 1)) * t * t
    return y


def warp(name):
    f, (ex, ey), s, (x0, x1, y0, y1), (ax, bx, ay, by) = LOOKS[name]; im = cv2.imread(os.path.join(G, f)); h, w = im.shape[:2]
    X = axis(1920, EX, ex, s, x0, x1, ax, bx); Y = axis(1080, EY, ey, s, y0, y1, ay, by)
    assert np.diff(X).min() > 0 and np.diff(Y).min() > 0, name
    xo = np.interp(np.linspace(0, 1919, W), np.arange(1920), X) * w / 1920; yo = np.interp(np.linspace(0, 1079, H), np.arange(1080), Y) * h / 1080
    mx, my = np.meshgrid(xo.astype(np.float32), yo.astype(np.float32))
    if w > 1.5 * W: im = cv2.GaussianBlur(im, (0, 0), .32 * w / W)
    return cv2.remap(im, mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)


def save(name, im, q=95):
    p = os.path.join(OUT, name); im = np.clip(im, 0, 255).astype(np.uint8)
    cv2.imwrite(p, im, [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444] if p.endswith('.jpg') else [])


sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lin = lambda x: np.where(x <= .04045, x / 12.92, ((np.maximum(x, 0) + .055) / 1.055) ** 2.4)
enc = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
blur = lambda a, sx, sy=None: cv2.GaussianBlur(a, (0, 0), sigmaX=sx, sigmaY=sy or sx, borderType=cv2.BORDER_REFLECT)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); U, V = xx / W, yy / H


def grain(im, seed, amt):
    n = np.random.default_rng(seed).normal(0, 1, (H, W)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), .7); n /= n.std(); return im + n[..., None] * amt


def run_h(a, L, direction):
    """a horizontal smear: each pixel becomes the mean of the L pixels before (+1) or after (-1) it"""
    k = np.zeros((1, 2 * L + 1), np.float32); k[0, L:] = 1; k = k if direction > 0 else k[:, ::-1]; return cv2.filter2D(a, -1, k / k.sum(), borderType=cv2.BORDER_REPLICATE)


def base_grade(im):
    """the still as it plays in the scene: a little more contrast, the green out of the blacks, a soft vignette"""
    x = im.astype(np.float32) / 255; l = x.mean(2, keepdims=True); x = l + (x - l) * .88                                # BGR
    x = x + (1 - l) ** 4 * np.float32([.004, -.004, 0]); x = np.clip((x - .012) * 1.06, 0, 1); r = np.hypot((U - .494) / .62, (V - .47) / .72)
    return np.clip(x * (1 - .42 * sm(.62, 1.25, r))[..., None], 0, 1) * 255


def flash(im, ev, tint=(1.0, .955, .965), haze=.20, bloom=.55, floor=(.40, .30, .33)):
    """the press flash: the picture relit from the front, blown out and hazy (the reference: mean 164-185, blacks at 79-100, lavender whites)"""
    x = im.astype(np.float32) / 255; g_ = x.mean(2, keepdims=True); x = lin(np.clip(g_ + (x - g_) * .42, 0, 1)); y = x * ev; y = y / (1 + y * .72); y = enc(np.clip(y, 0, 1)); b = blur(y, 38) * .6 + blur(y, 120) * .4
    y = 1 - (1 - y) * (1 - bloom * b); f = np.float32(floor); y = f + (1 - f) * y; y = y * (1 - haze) + haze * np.float32(tint); return np.clip(y * np.float32(tint), 0, 1) * 255


def treat():
    os.makedirs(OUT, exist_ok=True); base = cv2.imread(os.path.join(OUT, 'c_base.png')).astype(np.float32); mt = cv2.imread(os.path.join(OUT, 'c_matte.png'), 0).astype(np.float32)[..., None] / 255
    g = (base @ np.float32([.16, .54, .30]))[..., None]; gs = np.clip(g / 255, 0, 1)

    # ---- the fade in (the reference's first six pictures): light runs up from what shines, the right side still dark, dust, then a leak from below right
    hi = np.clip((gs - .34) / .5, 0, 1); ray = np.zeros_like(hi[..., 0]); cur = hi[..., 0].copy()
    for j in range(0, 190, 2): ray = np.maximum(ray, np.roll(cur, -j, 0) * (1 - j / 190) ** 1.6)
    ray = blur(ray, 1.6, 5)[..., None] * np.float32([.86, .95, 1.0]); soft = blur(base, 9); top = sm(.30, .10, V)[..., None]; b0 = base * (1 - top) + soft * top
    dust = np.zeros((H, W), np.float32); rng = np.random.default_rng(11)
    for _ in range(26):                                                               # hairs and specks on the film
        x, y = rng.uniform(.02, .98) * W, rng.uniform(.05, .95) * H; a = rng.uniform(0, 6.28); L = rng.uniform(8, 34); pts = [(int(x + L * t * np.cos(a + 1.7 * t * t)), int(y + L * t * np.sin(a + 1.7 * t * t))) for t in np.linspace(0, 1, 9)]
        cv2.polylines(dust, [np.int32(pts)], False, float(rng.uniform(.25, .7)), 1, cv2.LINE_AA)
    dust = blur(dust, .8)[..., None]
    def leak(k, cx, cy):                                                              # a diagonal band of light, white in the core, pink outside, cyan on its hard edge
        d = (U - cx) * .78 - (V - cy) * .62; u = (U - cx) * .62 + (V - cy) * .78; core = np.exp(-(np.clip(d, 0, 9) / .105) ** 2 - (np.clip(-d, 0, 9) / .27) ** 2) * sm(-.55, .25, u); edge = np.exp(-((d - .085) / .055) ** 2) * sm(-.3, .3, u)
        return k * (core[..., None] * np.float32([.86, .84, 1.0]) + .22 * edge[..., None] * np.float32([1.0, .86, .55]))
    right = lambda a: (1 - a * sm(.66, .86, U))[..., None]; F = []
    for i, (ex, dark, milk, ry, lk) in enumerate([(.62, 1.0, .000, 1.0, 0), (.80, .92, .012, .9, 0), (.92, .70, .060, .75, .20), (.98, .50, .085, .55, .42)]):
        x = b0 / 255 * ex * right(dark) + ray * .55 * ry; x = x * (1 - milk) + milk * np.float32([.92, .90, 1.0]); L = leak(lk, .80 - .05 * i, .98 - .05 * i); x = 1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(L, 0, 1)); F.append(x + dust * (.10 if i > 1 else .03))
    pale = .40 + .235 * (1 - gs) ** 1.4 - .13 * hi; pale = blur(pale.astype(np.float32), 5)[..., None] if pale.ndim == 3 and pale.shape[2] == 1 else pale; pale = np.repeat(pale, 3, 2) * np.float32([.985, .975, 1.0]); L = leak(.75, .60, .74); F.append(1 - (1 - np.clip(pale, 0, 1)) * (1 - .35 * np.clip(L, 0, 1)))
    x = b0 / 255 * 1.05; x = x * .84 + .16 * np.float32([.86, .84, .92]); L = leak(1.0, .56, .66); F.append(1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(L * 1.05, 0, 1)) + dust * .16)
    x = b0 / 255 * 1.10; x = x * .93 + .07 * np.float32([.86, .84, .92]); L = leak(.62, .44, .60); F.append(1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(L, 0, 1)) + dust * .10)
    for i, x in enumerate(F): save(f'c_in{i}.jpg', grain(np.clip(x, 0, 1) * 255, 40 + i, 3.2))

    # ---- black and white, its two sides run out sideways (the reference's frame 6)
    k = np.clip(gs * 1.62, 0, 1) ** 1.06; k = np.clip((k - .055) * 1.22, 0, 1)
    def sides(src, a, b, seed):
        r = np.random.default_rng(seed); out = src.copy(); w = np.zeros((H, W), np.float32)
        for sgn in (-1, 1):
            band = cv2.resize(r.uniform(-.08, .06, (15, 1)).astype(np.float32), (1, H), interpolation=cv2.INTER_CUBIC) + cv2.resize(r.uniform(-.035, .035, (74, 1)).astype(np.float32), (1, H), interpolation=cv2.INTER_LINEAR); band = np.repeat(band, W, 1); e = (a if sgn < 0 else b) + band * (1 if sgn > 0 else -1) * .8
            col = np.clip((e * W), 0, W - 1).astype(np.float32); st = cv2.remap(src, col, yy, cv2.INTER_LINEAR); run = run_h(blur(src[..., 0], 1, 3), 210, -sgn); m = sm(-.02, .15, (U - e) * sgn)[..., None]; mix = blur(st, .1, 3.2).reshape(H, W, -1) * .42 + run.reshape(H, W, -1) * .62; out = out * (1 - m) + mix * m
        return out
    bw = sides(k[..., 0].astype(np.float32)[..., None], .235, .775, 3); bw = np.clip(bw, 0, 1); save('c_bw_smear.jpg', grain(np.repeat(bw, 3, 2) * 255 * np.float32([1, .985, 1]), 60, 7))
    # the second picture of it: the smear further in
    bw2 = np.clip(sides(k[..., 0].astype(np.float32)[..., None], .30, .705, 8), 0, 1); save('c_bw_smear2.jpg', grain(np.repeat(bw2, 3, 2) * 255 * np.float32([1, .985, 1]), 61, 7))

    # ---- the negatives: him turned to light on a dark ground, a dark ring behind, one side dragged (frames 10 and 14)
    v = np.clip(gs * 2.1, 0, 1); nman = np.clip(1 - v, 0, 1) ** 1.25 * .90 + .05; ring = np.hypot((U - .494) / .36, (V - .40) / .56); bg = (.155 * sm(.80, 1.25, ring))[..., None] + .30 * v * (1 - .8 * sm(.55, .95, np.abs(U - .494) / .5)[..., None]); n1 = nman * mt + bg * (1 - mt); n1 = n1.astype(np.float32)
    drag = run_h(n1, 58, 1)[..., None] if n1.ndim == 2 else run_h(n1, 58, 1).reshape(H, W, 1); m = sm(.485, .56, U)[..., None]; a1 = n1 * (1 - m) + (.62 * drag + .38 * n1) * m; save('c_neg1.jpg', grain(np.repeat(np.clip(a1, 0, 1), 3, 2) * 255, 62, 7))
    n2 = np.clip(1 - v ** .9, 0, 1) * .92 + .05; ax = np.hypot((U - .494) / .118, np.maximum(V - .40, 0) / .265); hd = sm(1.12, .90, ax)[..., None]; hd = np.maximum(hd, (sm(.47, .40, V) * sm(.20, .16, np.abs(U - .494)))[..., None]); face = np.clip(v * 1.2, 0, 1) * .62; n2 = (n2 * (1 - hd) + face * hd) * mt + (.17 + .25 * v * .6) * (1 - mt); n2 = blur(n2.astype(np.float32), 3.4, 2.2)[..., None]; save('c_neg2.jpg', grain(np.repeat(np.clip(n2, 0, 1), 3, 2) * 255 * np.float32([1.01, .985, 1]), 63, 6))
    # hard black and white with its own ghost (frame 15)
    h1 = np.clip((np.clip(gs * 2.3, 0, 1) ** 1.05 - .06) * 1.25, 0, 1).astype(np.float32); gh = cv2.warpAffine(h1, np.float32([[1.012, 0, -.012 * EX * S + 9], [0, 1.012, -.012 * EY * S - 5]]), (W, H), borderMode=cv2.BORDER_REPLICATE)[..., None]; h1 = np.maximum(h1 * .92, gh * .60); save('c_bw_ghost.jpg', grain(np.repeat(np.clip(h1, 0, 1), 3, 2) * 255, 64, 6))

    # ---- the press flashes: the whole room, and the one that catches only the lower half (a rolling shutter)
    f1 = flash(base, 15.0); f2 = flash(base, 9.5, haze=.12, floor=(.30, .21, .25)); half = sm(.475, .585, V + .012 * np.sin(U * 9))[..., None]; f3 = base * (1 - half) + flash(base, 13.0, haze=.10, floor=(.36, .27, .30)) * half
    for n, f in (('full', f1), ('half', f3), ('late', f2)): save(f'c_flash_{n}.jpg', grain(f, 70, 3))
    for n, f in (('base', base), ('flash_full', f1), ('flash_half', f3), ('flash_late', f2)): cv2.imwrite(os.path.join(OUT, f'c_man_{n}.png'), np.dstack([np.clip(f, 0, 255), mt[..., 0] * 255]).astype(np.uint8))

    # ---- static: short white dashes on black, a few of them coloured, in four pictures; and the same in his own shape
    for j in range(4):
        r = np.random.default_rng(90 + j); h2, w2 = 297, 528; a = np.zeros((h2, w2), np.float32)
        for _ in range(3): L = int(r.integers(3, 9)); q = (r.random((h2, w2 + L)) > .93).astype(np.float32); q = np.maximum.reduce([np.roll(q, s, 1) for s in range(L)])[:, :w2]; a = np.maximum(a, q * r.uniform(.45, 1, (h2, w2)).astype(np.float32))
        a *= cv2.resize(r.uniform(.45, 1.15, (33, 1)).astype(np.float32), (w2, h2), interpolation=cv2.INTER_NEAREST); c = np.repeat(a[..., None], 3, 2); t = cv2.resize(r.random((h2, w2 // 6)).astype(np.float32), (w2, h2), interpolation=cv2.INTER_NEAREST)
        c[..., 1] *= np.where(t > .82, .55, 1); c[..., 2] *= np.where(t < .12, .5, 1); c = np.clip(c + .035, 0, 1) * np.float32([1.0, .97, .98]) * 255
        cv2.imwrite(os.path.join(OUT, f'c_static{j}.png'), c.astype(np.uint8)); big = cv2.resize(c, (W, H), interpolation=cv2.INTER_NEAREST); cv2.imwrite(os.path.join(OUT, f'c_man_static{j}.png'), np.dstack([np.clip(big, 0, 255), mt[..., 0] * 255]).astype(np.uint8))


# ---- the real Kanyes. Frame n of the scene is n / 30 s after voiceover 42.40 s
FPS = 30
def film(path, frames, w, h, crf=13):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-g', '10', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    n = 0
    for f in frames: p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes()); n += 1
    p.stdin.close(); p.wait(); return n


def tone(im, exp=1.0, sat=.86, con=1.10, piv=.36, cool=.012, lift=4):
    """one print for footage from twenty years of cameras"""
    x = np.clip(im / 255 * exp, 0, 1.6); x = np.where(x > .78, .78 + (1 - np.exp(-(x - .78) / .20)) * .20, x); l = x.mean(2, keepdims=True); x = l + (x - l) * sat; x = np.clip((x - piv) * con + piv, 0, 1); x = x + (1 - l) ** 3 * np.float32([cool, 0, -cool]); return np.clip(x, 0, 1) * (255 - lift) + lift


#            key          from       crop (x y w h of the picture)     out size    speed  exposure sat
CARDS = dict(telethon=('funny',        51.90, (.470, .030, .402, .690),  (560, 540),  1.0,  .86, .56),
             sway=('funny',           324.70, (.500, .150, .485, .539),  (800, 500),  1.0,  .64, .56),
             drink=('ed_runaway',      96.25, (.170, .050, .576, .720),  (800, 500),  1.0,  .70, .36),
             shop=('doc_rise',       1270.62, (.050, .000, .550, .611),  (560, 350),  0.95, .84, .50),
             tmz=('doc_rise',        4557.60, (.170, .010, .720, .800),  (640, 400),  1.0,  .90, .58),
             vma=('vma2009',           13.42, (.130, .040, .684, .760),  (840, 526),  1.0, 1.00, .70),
             x17=('x17',              594.70, (.050, .030, .750, .833),  (800, 500),  1.0,  .56, .56),
             surface=('doc_rise',    3360.40, (.280, .137, .700, .722),  (560, 326),  1.0,  .68, .0))


def cards():
    import look
    os.makedirs(CLIPS, exist_ok=True)
    for name, (key, t0, (cx, cy, cw, ch), (w, h), sp, ex, sat) in CARDS.items():
        n = 62; T, F = look.grab(key, t0 - .05, t0 + n / FPS * sp + .1); H0, W0 = F.shape[1:3]; x0, y0, x1, y1 = int(cx * W0), int(cy * H0), int((cx + cw) * W0), int((cy + ch) * H0); ar = (x1 - x0) / (y1 - y0) / (w / h); assert .97 < ar < 1.03, (name, ar)
        def fr():
            for i in range(n):
                f = F[int(np.argmin(np.abs(T - (t0 + i / FPS * sp))))][y0:y1, x0:x1, ::-1]; k = w / (x1 - x0); f = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA if k < .9 else cv2.INTER_CUBIC).astype(np.float32)
                f = tone(f, ex, sat, 1.20, .34, .020, 3); yield f + np.random.default_rng(500 + i).normal(0, 2.0, (h, w, 1))
        print(name, W0, H0, 'crop', x0, y0, x1, y1, 'scale', round(w / (x1 - x0), 2), film(os.path.join(CLIPS, f'c_{name}.mp4'), fr(), w, h), 'frames')


# name, key, second of its first frame, film frames, [second, x, y of the point between his pupils, picture scaled to 1920 wide], scale, exposure, saturation
YX, YY = 955.0, 402.0
YEARS = [('2002', 'doc_rise', 640.00, (100, 108), [(640.0, 1215, 352), (640.2, 1227, 326), (640.4, 1236, 312)], 1.55, .95, .84),
         ('2004', 'scenepack', 177.80, (108, 111), [(177.0, 1030, 311), (177.8, 1046, 330), (178.3, 1080, 356)], 1.53, .90, .84),
         ('2008', 'doc_rise', 2199.00, (111, 114), [(2199.0, 975, 365)], 1.175, .86, .80),
         ('2010', 'ed_runaway', 73.62, (114, 117), [(73.5, 637, 430), (73.8, 630, 424)], 2.17, 1.08, .92),
         ('2015', 'bbc_adidas', 26.00, (117, 120), [(25.0, 957, 421), (26.0, 957, 420)], 1.20, .92, .84),
         ('2018', 'funny', 8.00, (120, 123), [(7.7, 956.5, 280.5), (8.0, 983, 266.5), (8.3, 1006.5, 260.5)], 2.02, .96, .84),
         ('2020', 'forbes', 33.93, (123, 125), [(33.9, 818.5, 477.5), (34.1, 820, 469)], 1.43, .98, .84),
         ('last', 'scenepack', 249.20, (125, 152), [(249.2, 956.5, 452), (249.7, 948, 459), (250.2, 929, 460)], 1.355, 1.16, .62)]


def years():
    import look
    r = np.hypot((np.mgrid[0:1080, 0:1920][1] - 955) / 1230, (np.mgrid[0:1080, 0:1920][0] - 455) / 800); vig = (1 - .62 * sm(.45, 1.12, r))[..., None].astype(np.float32); os.makedirs(CLIPS, exist_ok=True)
    def fr():
        for name, key, t0, (n0, n1), P, s, ex, sat in YEARS:
            T, F = look.grab(key, t0 - .05, t0 + (n1 - n0) / FPS + .1); H0, W0 = F.shape[1:3]; k = 1920 / W0; tt, px, py = zip(*P)
            for n in range(n0, n1):
                t = t0 + (n - n0) / FPS; f = F[int(np.argmin(np.abs(T - t)))][..., ::-1]; x, y = np.interp(t, tt, px), np.interp(t, tt, py); q = s
                M = np.float32([[q * k, 0, YX - x * q], [0, q * k, YY - y * q]]); g = cv2.warpAffine(f, M, (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 0, 255)).astype(np.float32)
                if n == n0: m = ((g[..., 0] > 250) & (g[..., 1] < 4) & (g[..., 2] > 250)).mean(); print(name, f'eyes at {x:.0f},{y:.0f}, scale {q * k:.2f} of the source', '!! uncovered' if m > 0 else 'covered')
                if name == '2015': g[:14, :110] = g[14:28, :110][::-1]                      # the last pixels of the BBC mark
                b = cv2.GaussianBlur(g, (0, 0), 1.6); g = g + (g - b) * .55; g = tone(g, ex, sat, 1.14) * vig; yield grain_small(g, 800 + n, 4.2)
    print(film(os.path.join(CLIPS, 'c_years.mp4'), fr(), 1920, 1080, 12), 'frames')


def grain_small(im, seed, amt): n = np.random.default_rng(seed).normal(0, 1, im.shape[:2]).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), .75); return im + (n / n.std())[..., None] * amt


if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'looks':
        for k in LOOKS:
            im = warp(k)
            if k == 'base': cv2.imwrite(os.path.join(OUT, 'c_base.png'), base_grade(im).astype(np.uint8))
            else: save(f'c_{k}.jpg', im, 96)
        print('looks done', W, H)
    if what == 'treat': treat(); print('treatments done')
    if what == 'cards': cards()
    if what == 'years': years()
