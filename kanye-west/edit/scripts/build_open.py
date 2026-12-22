"""The opening's picture, frames 0-299 at 30 fps, 1920x1080 (0-10 s of the voiceover).
usage: python3 build_open.py WORK CAM_TXT PORTRAITS_DIR OUT_DIR [first last]   writes OUT_DIR/%04d.png
A 0-61    "From rapping with his jaw wired shut to"  reel DhJdkIovDLi 0-3.75 s: pull-out, yellow words, polaroid, label, whip
B 62-110  "beating Jay-Z for a Grammy"               same reel 3.8-4.6 s: the player card swinging up on near-black
C 111-194 "to a $1.7 billion sneaker line"           same reel 4.67-6.5 s: footage behind a pixel grid, the counter, the whip
D 195-259 "Kanye West had it all"                    reel DdbFAtAqZXX 0-1.33 s: portraits in a red square, burn to black
(the words of D and "until 2022" are HTML, in compositions/open.html)
Every shot is laid out in the reel's own frame, a 1080x750 strip (1080x640 for the counter), and drawn straight at 1920x1080: VA, VB, VC
and ZD take strip pixels to the wide frame. At the strip's full height 127 px more of the scene shows on each side; what stood at the sides
moves out with them (LEFT, RIGHT, XW). The vertical cut (open-v4) is at commit 6a26fb6."""
import glob, json, os, sys
from functools import lru_cache
from multiprocessing import Pool
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
WORK, CAM, POR, OUT = sys.argv[1:5]
RNG = [int(x) for x in sys.argv[5:7]] or [0, 299]
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(HERE, "../assets/fonts/")
W, H, SW, SH, FPS = 1920, 1080, 1080, 750, 30
P0 = np.array([540., 375.])
YEL = np.array([42, 219, 240.])                                                    # BGR, measured off the reel
lin = lambda x: np.power(np.clip(np.asarray(x, np.float32), 0, 255) / 255, 2.2).astype(np.float32)
srgb = lambda x: np.power(np.clip(x, 0, 1), 1 / 2.2) * 255
clamp = lambda x, a=0., b=1.: min(max(x, a), b)
ease = lambda p: 1 - 2 ** (-10 * clamp(p)) if p < 1 else 1.
smooth = lambda p: (lambda q: q * q * (3 - 2 * q))(clamp(p))
rd = lambda p: cv2.imread(WORK + "/" + p)
m33 = lambda M: np.vstack([M, [0, 0, 1]])
view = lambda z, cy: np.array([[z, 0, W / 2 - 540 * z], [0, z, H / 2 - cy * z], [0, 0, 1.]])     # strip pixels to the wide frame, `cy` in the middle


# ---------------------------------------------------------------- shared
def over(dst, tex, M, persp=False):
    """tex (premultiplied, with alpha) over dst; only the part of the frame it reaches is drawn."""
    h, w = tex.shape[:2]; M = M if len(M) == 3 else m33(M); c = M @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1.]]); c = c[:2] / c[2]
    x0, y0 = (max(int(np.floor(v)) - 2, 0) for v in c.min(1)); x1, y1 = (min(int(np.ceil(v)) + 3, m) for v, m in zip(c.max(1), dst.shape[1::-1]))
    if x1 <= x0 or y1 <= y0: return
    M = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]]) @ M; f, M = (cv2.warpPerspective, M) if persp else (cv2.warpAffine, M[:2])
    t = f(tex, np.float32(M), (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)); d = dst[y0:y1, x0:x1]
    d *= 1 - t[..., 3:]; d += t[..., :3]


def premul(bgr, a):
    a = a[..., None].astype(np.float32); return np.dstack([lin(bgr) * a, a])


def grain(x, f, a):
    r = np.random.default_rng(1000 + f); n = r.normal(0, a, x.shape[:2]).astype(np.float32)
    return x + cv2.GaussianBlur(n, (0, 0), 1.)[..., None] * 2.14


@lru_cache(None)
def font(n, s): return ImageFont.truetype(FONT + n, s)


@lru_cache(None)
def glyphs(text, fn, size, track):
    """Letters of a line: [(char, x)], width; tracking in em, kerning kept."""
    f = font(fn, size); x, out = 0., []
    for i, c in enumerate(text):
        out.append((c, x)); nx = f.getlength(text[i:i + 2]) - f.getlength(text[i + 1:i + 2]) if i + 1 < len(text) else f.getlength(c)
        x += nx + track * size
    return out, x


# ---------------------------------------------------------------- A: the booth
# Every move here is the reel's own, measured frame by frame (data/shot1.json) and played at the reel's own speed; n counts its frames, 23.976 a second.
# Its shot lasts 3.75 s and our voice gives 2.03 s, so nothing is sped up: the long quiet drift in its middle is left out. The polaroid comes EARLY
# frames sooner, the focus goes over to it RACK frames sooner, and the way out lies over the end of the settling, LEAVE frames ahead of our count.
MOVE = json.load(open(HERE + "/data/shot1.json")); RF = 24000 / 1001; CUT = 61                                     # CUT: the smeared frame, on "beating"
EARLY, RACK, LEAVE = 5, 9, 90 - CUT / FPS * RF
rows = [eval(l) for l in open(CAM) if l.strip()]; rows = [r for r in rows if len(r) > 3]
U = np.array([r[0] for r in rows], float); sm = lambda v: np.convolve(np.pad(v, 2, "edge"), np.ones(5) / 5, "valid")
Sr, Rr, Cx, Cy = (np.array([r[k] for r in rows], float) for k in (1, 2, 3, 4))
for v in (Sr, Rr, Cx, Cy): v[12:] = sm(v)[12:]
rot = lambda r: np.array([[np.cos(np.radians(r)), -np.sin(np.radians(r))], [np.sin(np.radians(r)), np.cos(np.radians(r))]])
FOC = np.array([P0 + np.linalg.inv(s * rot(r)) @ (P0 - np.array([x, y])) for s, r, x, y in zip(Sr, Rr, Cx, Cy)])
ZA = H / SH; VA = view(ZA, 375)
LEFT, RIGHT = np.array([-60., 0.]), np.array([60., 0.])                             # wide: he, the wall and the yellow words go out to the left, the bear, the polaroid and its label to the right
XC = np.array([300., 184.]) + LEFT                                                    # the X-ray on the studio monitor: where the shot starts
def pchip(x, X, Y):
    d = np.diff(Y) / np.diff(X); m = np.r_[d[0], [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d[:-1], d[1:])], d[-1]]
    i = int(np.clip(np.searchsorted(X, x, "right") - 1, 0, len(X) - 2)); h = X[i + 1] - X[i]; t = (x - X[i]) / h
    return (2 * t ** 3 - 3 * t * t + 1) * Y[i] + (t ** 3 - 2 * t * t + t) * h * m[i] + (3 * t * t - 2 * t ** 3) * Y[i + 1] + (t ** 3 - t * t) * h * m[i + 1]


def calm(n):
    """The clock the drift runs on: the reel's own until its frame 27, then it eases to a stop by 41, so that all of it stands still when it lifts off, as in the reel (which has 25 frames more for that)."""
    a, b = 27., 41.; u = clamp((n - a) / (b - a)); return n if n <= a else a + (b - a) * (u - u ** 3 + u ** 4 / 2)


def cam(t, own=True):
    """The camera at time t, and the reel's frame it stands on. `own`: ours starts in the X-ray, the reel's in the window; what is laid over it follows the reel's."""
    u = calm(max(t, 0) * RF)
    if u < 1: s, r, F = np.exp(np.interp(u, [0, 1], [np.log(9.6), np.log(Sr[0])])), 6.4 - .5 * u, XC + (1 - u) * np.array([-76., -20.])
    else:
        s, r = np.interp(u, U, Sr), np.interp(u, U, Rr); F = np.array([np.interp(u, U, FOC[:, 0]), np.interp(u, U, FOC[:, 1])])
        if own: F = F + clamp((s - 1) / (Sr[0] - 1)) ** 1.15 * (XC - FOC[0])
    A = s * rot(r); return u, np.c_[A, P0 - A @ F]


def at(tab, x): return float(np.interp(x, [v[0] for v in tab], [v[1] for v in tab]))


def leave(name, m):
    """The way out at the reel's frame m. It moves on every second frame only: words and polaroid on the even ones, the room one frame behind them."""
    d = MOVE["leave_" + name]; k = [i for i in sorted(map(int, d["steps"])) if i <= m + 1e-6]
    if not k: return np.eye(3)
    s, dx, dy = d["steps"][str(k[-1])]; x, y = d["at"]; return np.array([[s, 0, x + dx - s * x], [0, s, y + dy - s * y], [0, 0, 1.]])


PAD = 800
KS, KO = .51, np.array([4., 52.]) + LEFT; BS, BO = .60, np.array([536., -40.]) + RIGHT; RS, RO = .80, np.array([XC[0] - 790 * .80, XC[1] - 245 * .80])
SCR = np.float32([(604, 122), (967, 100), (973, 376), (622, 388)])                  # the monitor's screen in the room frame
aff = lambda k, o: np.array([[k, 0, o[0]], [0, k, o[1]]])


def levels(x, lo, hi, g=1., sat=1.):
    x = np.clip((x.astype(np.float32) / 255 - lo) / (hi - lo), 0, 1) ** g; l = (x @ np.float32([.114, .587, .299]))[..., None]; return np.clip(l + (x - l) * sat, 0, 1)


def between(name, i, cut="m"):
    """Frame i (a fraction) of a cut-out and its matte, moved along the optical flow between its two neighbours."""
    a, w = int(i), i - int(i); A, B = rd("%s_%02d.png" % (name, a)), rd("%s_%02d.png" % (name, a + 1)); ma, mb = (rd("%s_%s_%02d.png" % (name, cut, a + k))[..., 0] for k in (0, 1)); h, ww = ma.shape
    if w < .02: return A.astype(np.float32), ma.astype(np.float32) / 255
    g = [cv2.resize(cv2.cvtColor(x, 6), (ww // 3, h // 3), interpolation=cv2.INTER_AREA) for x in (A, B)]
    fl = cv2.resize(cv2.GaussianBlur(cv2.DISOpticalFlow_create(1).calc(g[0], g[1], None), (0, 0), 3), (ww, h)) * 3; yy, xx = np.mgrid[:h, :ww].astype(np.float32)
    mv = lambda x, k: cv2.remap(x, xx - fl[..., 0] * k, yy - fl[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return mv(A, w) * (1 - w) + mv(B, w - 1) * w, (mv(ma, w) * (1 - w) + mv(mb, w - 1) * w) / 255


def noise(h, w, cell, seed):
    r = np.random.default_rng(seed); n = cv2.resize(r.normal(0, 1, (h // cell + 4, w // cell + 4)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); return n / n.std()


@lru_cache(None)
def room():
    """The studio without him: the monitor redrawn whole with his jaw X-ray on it, dappled light on the wall, the right side dark."""
    im = rd("ptr_25.png").astype(np.float32); m = np.clip(cv2.dilate(rd("ptr_m_25.png")[..., 0], np.ones((45, 45))).astype(np.float32) / 255 * 1.5, 0, 1); q = .125
    f, inv = cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA), 1 - cv2.resize(m, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); num, den = f * 0, inv * 0
    for sd in (4, 12, 36): k = 1. / sd ** 2; num += cv2.GaussianBlur(f * inv[..., None], (0, 0), sd) * k; den += cv2.GaussianBlur(inv, (0, 0), sd) * k
    f = cv2.resize(num / (den[..., None] + 1e-5), (1440, 1080), interpolation=cv2.INTER_CUBIC); mm = cv2.GaussianBlur(m, (0, 0), 6)[..., None]; im = im * (1 - mm) + f * .55 * mm
    b = np.zeros((1080, 1440), np.uint8); cv2.fillPoly(b, [np.int32([(558, 78), (1012, 54), (1020, 452), (592, 462)])], 255, cv2.LINE_AA); b = cv2.GaussianBlur(b, (0, 0), 2).astype(np.float32)[..., None] / 255; im = im * (1 - b) + np.float32([44, 38, 40]) * b
    x = levels(im, .06, .86, 1.12, 1.18); h, w = x.shape[:2]
    d = np.clip(1.02 + .34 * noise(h, w, 96, 5) + .18 * noise(h, w, 40, 6), .42, 1.75); x = x * d[..., None] * np.where(d[..., None] > 1.05, np.float32([.90, .99, 1.05]), 1)
    # the wide frame sees past the photo's right edge: his own shelves again, larger and out of focus (a mirror image would show)
    e = cv2.copyMakeBorder(cv2.GaussianBlur(cv2.resize(x[:, 1020:].astype(np.float32), (PAD + 170, h), interpolation=cv2.INTER_CUBIC), (0, 0), 15), PAD, PAD, 0, 0, cv2.BORDER_REFLECT101); k = np.clip(np.arange(PAD + 170) / 170., 0, 1); k = (k * k * (3 - 2 * k)).astype(np.float32)[None, :, None]
    x = cv2.copyMakeBorder(x.astype(np.float32), PAD, PAD, PAD, PAD, cv2.BORDER_REFLECT101); x[:, -(PAD + 170):] = x[:, -(PAD + 170):] * (1 - k) + e * k; H_, W_ = x.shape[:2]; gx = np.arange(W_, dtype=np.float32) - PAD; gy = np.arange(H_, dtype=np.float32) - PAD
    dk = np.interp(gx, [500, 1050, 1300], [1, .80, .62])[None] * np.interp(gy, [380, 760, 1000], [1, .72, .52])[:, None]; x = x * dk[..., None].astype(np.float32)
    # the screen, and the light it throws on the wall
    sc = tone_xray(rd("xray.png")); n = sc.shape[:2][::-1]; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (n[0], 0), n, (0, n[1])]), SCR + PAD)
    on = np.clip(cv2.warpPerspective(np.dstack([sc, np.full(sc.shape[:2], 255., np.float32)]).astype(np.float32), M, (W_, H_), flags=cv2.INTER_AREA) / 255, 0, 1); L = np.power(np.clip(x, 0, 1), 2.2); a = on[..., 3:]
    gl = cv2.resize(cv2.GaussianBlur(cv2.resize(np.power(on[..., :3], 2.2) * a, (W_ // 8, H_ // 8), interpolation=cv2.INTER_AREA), (0, 0), 13), (W_, H_)); return (L + gl * .34).astype(np.float32), (sc, M)


@lru_cache(None)
def keys():
    """His Ensoniq sampler as the soft foreground: the reel's seats."""
    im = rd("keys_12.jpg"); h, w = im.shape[:2]; x = levels(cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC), .05, .80, 1.05, .85) * np.float32([1.0, .95, .92]) * .62
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32([(205, 520), (300, 520), (392, 526), (600, 622), (800, 720), (205, 720)])], 255, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32) / 255
    m *= (np.interp(np.arange(w), [206, 250], [0, 1])[None] * np.interp(np.arange(w), [680, 790], [1, 0])[None]).astype(np.float32); m = cv2.resize(m, (w * 2, h * 2)); L = cv2.GaussianBlur(premul(np.clip(x, 0, 1) * 255, m), (0, 0), 3.4)
    a = np.radians(-19); A = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) * 1.02; return L, np.c_[A, np.array([128., 566.]) + LEFT - A @ np.array([392 * 2., 526 * 2.])]


@lru_cache(None)
def bear_still():
    """The bear, held on one frame: in the reel nothing in the room moves by itself."""
    im, m = between("bear", 12, "w"); x = levels(im, .05, .76, .95, 1.22) * np.float32([.98, .90, 1.04]); h, w = m.shape
    m = m * np.interp(np.arange(h), [0, 430, 690], [1, 1, 0])[:, None].astype(np.float32); m = np.clip((m - .12) / .8, 0, 1); x = x * np.interp(np.arange(h), [0, 330, 690], [1, .92, .25])[:, None, None]
    return premul(np.clip(x, 0, 1) * 255, m)


@lru_cache(None)
def him_still():
    """Him, held on one frame like the reel's cut-outs, with a clean edge: loose flecks off, the pale rim of the old background trimmed and recoloured from inside."""
    im, m = between("ptr", 16); k, lab, st, _ = cv2.connectedComponentsWithStats((cv2.GaussianBlur(m, (0, 0), 2.2) > .5).astype(np.uint8), connectivity=4); body = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    ell = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d)); pad = lambda a: cv2.copyMakeBorder(a, 12, 12, 12, 12, cv2.BORDER_REPLICATE); cutb = lambda a: a[12:-12, 12:-12]
    body = cutb(cv2.erode(cv2.morphologyEx(pad(body), cv2.MORPH_OPEN, ell(9)), ell(5))); inner = cutb(cv2.erode(pad(body), ell(11))).astype(np.float32); w = cv2.GaussianBlur(inner, (0, 0), 4)[..., None]
    rim = np.clip(1 - cv2.GaussianBlur(inner, (0, 0), 1.6), 0, 1)[..., None]; im = im * (1 - rim * .8) + cv2.GaussianBlur(im * inner[..., None], (0, 0), 4) / np.maximum(w, 1e-3) * rim * .8
    return im.astype(np.float32), np.minimum(cv2.GaussianBlur(body.astype(np.float32), (0, 0), 1.3), 1)


def collage(t):
    """Wall, bear and Kanye at time t, each graded and focused on its own: he is sharp first, then the focus goes to the right, as in the reel."""
    n = max(t, 0) * RF + RACK; near, far = at(MOVE["focus"]["scene_left"], n), at(MOVE["focus"]["scene_right"], n)      # how soft the left and the right are, in px of the strip
    wall, scr = room(); wall = cv2.GaussianBlur(wall, (0, 0), 2.6 + 1.3 * near); bear = cv2.GaussianBlur(bear_still(), (0, 0), .8 + far / BS / np.sqrt(np.linalg.det(cam(t)[1][:, :2])))
    im, m = him_still(); im = im.copy(); P = im[940:1032, 616:834]; k = np.zeros((92, 218), np.float32); k[10:-10, 10:-10] = 1; k = cv2.GaussianBlur(k, (0, 0), 6)[..., None]; im[940:1032, 616:834] = P * (1 - k) + cv2.GaussianBlur(P, (0, 0), 13) * k
    im = im + (im - cv2.GaussianBlur(im, (0, 0), 3.2)) * .85; x = levels(im, .09, .95, 1.10, 1.03); h, w = m.shape; gx, gy = np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)
    x = x * (np.interp(gx, [0, 960, 1200, 1400], [1, 1, .72, .30])[None] * np.interp(gy, [0, 700, 930, 1070], [1, 1, .62, .12])[:, None])[..., None].astype(np.float32) * np.float32([1.06, 1.01, .95])
    m = np.clip((m - .10) / .82, 0, 1) * (np.interp(gx, [1290, 1400], [1, 0])[None] * np.interp(gy, [960, 1075], [1, 0])[:, None]).astype(np.float32); him = premul(np.clip(x, 0, 1) * 255, m)
    if near > .05: b = cv2.GaussianBlur(him, (0, 0), near / KS); q = np.interp(gx, [300, 640, 860], [1, .45, 0])[None, :, None].astype(np.float32); him = him * (1 - q) + b * q
    sh = lambda a, sd: cv2.GaussianBlur(cv2.resize(a[..., 3], None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), sd / 4)
    return wall, scr, bear, him, np.dstack([np.zeros((bear.shape[0] // 4, bear.shape[1] // 4, 3), np.float32), sh(bear, 34) * .55]), np.dstack([np.zeros((h // 4, w // 4, 3), np.float32), sh(him, 30) * .60]), near


def tone_xray(im):
    l = cv2.cvtColor(im, 6).astype(np.float32) / 255; l = np.clip((l - .08) / .84, 0, 1) ** 1.25
    a, b, c = np.float32([42, 16, 6]), np.float32([214, 122, 40]), np.float32([255, 244, 226]); l = l[..., None]
    return np.where(l < .5, a + (b - a) * l * 2, b + (c - b) * (l * 2 - 1))



SS = 1.6 * ZA                                                                       # type is drawn 1.6x its final size and scaled down
#        words, size, where its left end stands on the base line, how it was measured. As big in our frame as the reel's are in its own.
LINES = (("From", 163, (-14., 490.), "david"), ("Rapping", 196, (58., 600.), "dobrik")); PV = np.array([160., 284.]); TRK = -.06


def size_of(who, n): a, p, tp, q, tq = MOVE["size_" + who]; return 1 + p * np.exp(-(n - a) / tp) + q * np.exp(-(n - a) / tq)


def soft(T, sd):
    """Lens blur that changes across the width: column x gets the blur sd[x]."""
    lv = [0.] + [v for v in (.8, 1.6, 3.2, 6.4, 12.8, 25.6) if v / 2 < sd.max()]
    if len(lv) == 1: return T
    st = [T] + [cv2.GaussianBlur(T, (0, 0), v) for v in lv[1:]]; x = np.interp(sd, lv, np.arange(len(lv))); o = np.zeros_like(T)
    for j, q in enumerate(st): o += q * np.clip(1 - np.abs(x - j), 0, 1).astype(np.float32)[None, :, None]
    return o


def line_tex(i, n, ss):
    """One yellow line at the reel's frame n. Letters stand below their place and come up in steps, 8 a second; each turns from cream to yellow on its own
    time, on every frame. The left end is in focus first, then the right end."""
    text, size, _, who = LINES[i]; L = MOVE["letters"]; w = L[who]; sz = round(size * ss); fn = "InterDisplay-ExtraBold.otf"; gl, wd = glyphs(text, fn, sz, TRK); f = font(fn, sz)
    pad = round(90 * ss); hh, ww = round(sz * 1.75) + 2 * pad, round(wd) + 2 * pad; rgb, al, glow = np.zeros((hh, ww, 3), np.float32), np.zeros((hh, ww), np.float32), np.zeros((hh, ww), np.float32)
    held = 3 * np.floor(n / 3 + 1e-6); last = len({"david": "David", "dobrik": "Dobrik"}[who]) - 1; seen = False
    for j, (c, x) in enumerate(gl):
        low = at(L["below"], held - w["due"] - j * w["apart"] * last / (len(gl) - 1))
        if low > 1.05: continue
        q = n - w["yellow"] - j * L["yellow_apart"]; col = np.array([np.interp(q, [v[0] for v in L["rgb"]], [v[1][k] for v in L["rgb"]]) for k in (2, 1, 0)]); y = pad + low * sz; seen = True
        im = Image.new("L", (ww, hh), 0); ImageDraw.Draw(im).text((pad + x, y), c, font=f, fill=255); m = np.asarray(im, np.float32) / 255
        if y - int(y): m = cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, y - int(y)]]), (ww, hh))
        rgb = rgb * (1 - m[..., None]) + lin(col) * m[..., None]; al = al * (1 - m) + m; glow = np.maximum(glow, m * clamp((206 - col[0]) / 164))
    if not seen: return None
    r_ = lambda a, sd: cv2.resize(cv2.GaussianBlur(cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), sd * ss / SS), (ww, hh))
    g = r_(glow, 4.2 * SS / 1.6) * .08 + r_(glow, 9.8 * ZA) * .17; dk = r_(al, 7 * ZA) * .22; T = np.dstack([rgb, al])
    lo, hi = at(MOVE["focus"]["words_left"][who], n + RACK), at(MOVE["focus"]["words_right"][who], n + RACK * smooth((n - 12) / 14)); xs = np.linspace(0, 1, ww, dtype=np.float32)
    near = size_of(who, calm(n)) * np.sqrt(np.linalg.det(cam(n / RF, own=False)[1][:, :2]))   # measured as it is on screen, so a line that is still close to the lens gets less of it
    T = soft(T, (lo * np.clip((.66 - xs) / .42, 0, 1) + hi * np.clip((xs - .34) / .42, 0, 1)) * ss / near); g *= np.interp(n, [4, 12, 20, 28], [.25, .45, .8, 1])
    G = np.dstack([lin(YEL * np.array([.5, .84, 1.]))[None, None] * g[..., None], np.zeros_like(g)]).astype(np.float32); base = np.dstack([np.zeros_like(rgb), dk]); base = base * (1 - g[..., None] * .2) + G
    return base * (1 - T[..., 3:]) + T, pad


def line_at(i, n, ss, pad):
    """Where that line stands, in the camera's space: close to the lens first, then back to its place around the point PV both lines share."""
    _, size, (x, y), who = LINES[i]; k = size_of(who, n); up = font("InterDisplay-ExtraBold.otf", round(size * ss)).getmetrics()[0]
    return np.array([[k, 0, PV[0] * (1 - k)], [0, k, PV[1] * (1 - k)], [0, 0, 1]]) @ np.array([[1 / ss, 0, x - pad / ss], [0, 1 / ss, y - (pad + up) / ss], [0, 0, 1]])


@lru_cache(None)
def polaroid():
    w, h = 800, 1010; r = np.random.default_rng(4); p = np.full((h, w, 3), (236, 240, 241), np.float32)
    p *= (1 - .10 * np.linspace(0, 1, h)[:, None, None] - .05 * np.linspace(0, 1, w)[None, :, None]); p += r.normal(0, 2.2, (h, w, 1))
    ph = rd("hospital.png")[2:718, 112:690]; ph = cv2.resize(ph, (w - 92, h - 262), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    g = ph @ np.float32([.114, .587, .299]); ph = g[..., None] + (ph - g[..., None]) * .82; ph = np.clip((ph - 12) * .93, 0, 255) ** 1.04 * .82; ph += r.normal(0, 7, ph.shape[:2])[..., None]
    y0, x0 = 58, 46; p[y0:y0 + ph.shape[0], x0:x0 + ph.shape[1]] = ph; p[y0 - 3:y0, x0:-x0] *= .82
    a = np.zeros((h, w), np.float32); a[3:-3, 3:-3] = 1; a = cv2.GaussianBlur(a, (0, 0), 1.2); T = premul(np.clip(p, 0, 255), a)
    pad = 120; o = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.float32); s = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); s[pad + 26:-pad + 26, pad + 14:-pad + 14] = .55; o[..., 3] = cv2.GaussianBlur(s, (0, 0), 34)
    q = o[pad:-pad, pad:-pad]; q *= 1 - T[..., 3:]; q += T; return o, pad, w, h


def polaroid_quad(n):
    """Its corners on the reel's photo frame n, in the camera's space: it shoots up for two frames, then glides back into its place for almost two seconds."""
    d = MOVE["photo"]; mv = np.array(d["moved"]); k = np.arange(len(mv)) + d["from"]; q = np.array(d["rest"]) + np.array([[np.interp(n, k, mv[:, c, a]) * (1.25, 1)[a] for a in (0, 1)] for c in range(4)]); z = d["shoots_in"]
    q = q[0] + (q - q[0]) @ rot(np.interp(n, z["n"], z["turn"], right=0)).T; q[:, 1] += np.interp(n, z["n"], z["down"], right=0); return q + [9, 0]


@lru_cache(8)
def polaroid_soft(l, r):
    """It comes in out of focus; the focus then runs over it from its left edge to its right."""
    T, pad, w, h = polaroid(); x = np.clip((np.arange(T.shape[1]) - pad) / w, 0, 1); return (soft(T, l + (r - l) * x) if max(l, r) > .3 else T), pad, w, h


LAB = np.array([508., 207.]); LSZ, LFN = 66, "InterDisplay-SemiBold.otf"; SAID = (("jaw", .77), ("wired", 1.03), ("shut", 1.30)); DRAW, FADE = 1.04, 1.65        # base line of 'jaw wired shut', and when: on the words


def label(t):
    """'jaw wired shut' and its arrow, twice its size. A word lights up where it is, dark orange, yellow, white, on every frame, while its height changes only ten
    times a second; the arrow grows eight times a second; then all of it fades."""
    q2 = 2; ox, oy = 40, 150; T = np.zeros((420 * q2, 520 * q2, 4), np.float32); fs = LSZ * q2; f = font(LFN, fs); up = f.getmetrics()[0]; d = MOVE["label"]; x = float(ox * q2)
    gone = float(np.interp((t - FADE) * RF * 1.3, np.arange(len(d["gone"])), d["gone"])) if t > FADE else 1.
    for word, t0 in SAID:
        gl, wd = glyphs(word, LFN, fs, -.06)
        if t >= t0:
            k = (t - t0) * RF; low = float(np.interp((np.floor(t * d["rise"]["steps_a_second"] + 1e-6) / d["rise"]["steps_a_second"] - t0) * RF, d["rise"]["x"], d["rise"]["px"])) * LSZ / d["type_px"]
            y = (oy + low) * q2 - up; im = Image.new("L", T.shape[1::-1], 0)
            for c, dx in gl: ImageDraw.Draw(im).text((x + dx, y), c, font=f, fill=255)
            m = np.asarray(im, np.float32) / 255 * np.interp(k, np.arange(len(d["alpha"])), d["alpha"]); col = lin(np.array([np.interp(k, np.arange(len(d["rgb"])), [v[c] for v in d["rgb"]]) for c in (2, 1, 0)]))
            sh = cv2.GaussianBlur(m, (0, 0), 11 * q2) * .7; T *= 1 - sh[..., None]; T[..., 3] += sh; T *= 1 - m[..., None]; T += np.dstack([col[None, None] * m[..., None], m])
        x += wd + 15 * q2
    a = int(np.floor((t - DRAW) * 8 + 1e-6))
    if a >= 0:
        s = np.linspace(0, 1, 90)[:, None]; P = ((1 - s) ** 3 * np.array([0, 0]) + 3 * (1 - s) ** 2 * s * np.array([10, 48]) + 3 * (1 - s) * s * s * np.array([56, 86]) + s ** 3 * np.array([146, 85]) + ARROW + [ox, oy]) * q2
        n = max(2, round(90 * (.03, .18, .42, .70, .93, 1)[min(a, 5)])); h = (0, 0, 0, 0, .5, 1)[min(a, 5)] * q2
        m = np.zeros(T.shape[:2], np.uint8); dr = lambda q: cv2.polylines(m, [np.round(np.float32(q) * 16).astype(np.int32)], False, 255, round(8.5 * q2), cv2.LINE_AA, 4); dr(P[:n]); cv2.circle(m, tuple(int(v) for v in P[0]), 4 * q2, 255, -1, cv2.LINE_AA)
        if h: [dr([P[-1], P[-1] + np.array(v) * h]) for v in ((-17, -15), (-18, 16))]
        m = cv2.GaussianBlur(m, (0, 0), .8 * q2).astype(np.float32) / 255; T *= 1 - m[..., None]; T += np.dstack([lin(np.array([240, 242, 243.]))[None, None] * m[..., None], m])
    return T * gone


ARROW = np.array([126., 34.])                                                        # its start, from the start of the label's base line


def whip(q):
    """the reel's frame 90: the picture smeared top to bottom until only streaks are left, pale above the tile's seam, darker under it"""
    def streak(a, lum, sat, seed):
        c = a.mean(0, keepdims=True); c = cv2.GaussianBlur(c, (0, 0), 9 * ZA) * .55 + cv2.GaussianBlur(c, (0, 0), 46 * ZA) * .45; g = (c @ np.float32([.114, .587, .299]))[..., None]; g2 = np.power(g / g.mean(), .62) * lum; c = np.maximum(g2 * (1 + (c / g - 1) * sat), 0)
        r = np.random.default_rng(seed); n = cv2.GaussianBlur(r.normal(0, 1, (5, W)).astype(np.float32), (0, 0), 6 * ZA, sigmaY=.6); m = cv2.GaussianBlur(r.normal(0, 1, (1, W)).astype(np.float32), (0, 0), 2.2 * ZA); n = cv2.resize(n / n.std(), (W, a.shape[0]), interpolation=cv2.INTER_CUBIC) * .07 + m / m.std() * .03
        return c * (1 + n)[..., None]
    o = np.empty_like(q); s = 700; o[:s] = streak(np.concatenate([q[:475], q[:475]])[:s], .217, .38, 5); o[s:] = streak(np.concatenate([q[190:377], q[864:]])[:H - s], .094, .95, 6); return o


@lru_cache(1)
def acc_still(): return lin(shot_a(CUT - 1))


def shot_a(f):
    if f == CUT: return grain(srgb(whip(acc_still())), f, 1.6)
    t = f / FPS; n = t * RF; c = calm(n); wall, scr, bear, him, bsh, hsh, near = collage(t); m = n + LEAVE
    TW, TB, TK_ = m33(aff(RS, RO - RS * PAD)), m33(aff(BS, BO)), m33(aff(KS, KO)); q4 = np.diag([4., 4, 1]); mv = lambda x, y: np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]])
    # shutter: only the pull-out at the start is blurred, as in the reel; from there on every frame is crisp
    sh = .55 / FPS * clamp((.30 - t) / .12); a, b = cam(max(t - sh, 0))[1], cam(t)[1]; pt = np.array([[-127, 0, 1], [1207, 750, 1], [1207, 0, 1.]]).T
    v = np.abs((a - b) @ pt).max() * ZA; k_ = 1 if f == 0 or sh <= 0 else int(np.clip(v / 3.6, 5, 140)); acc = np.zeros((H, W, 3), np.float32); sc = premul(scr[0], np.ones(scr[0].shape[:2], np.float32)); out = leave("scene", m)
    for i in range(k_):
        M = cam(max(t - sh * i / k_, 0) if k_ > 1 else t)[1]; B = VA @ out @ m33(M); z = np.sqrt(abs(np.linalg.det(M[:, :2])))
        near_ = lambda k, c: np.array([[1 + k * (z - 1), 0, -c[0] * k * (z - 1)], [0, 1 + k * (z - 1), -c[1] * k * (z - 1)], [0, 0, 1]])   # nearer layers grow a little more
        d = cv2.warpAffine(wall, np.float32((B @ TW)[:2]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        over(d, sc if near < .1 else cv2.GaussianBlur(sc, (0, 0), 1.6 * near), B @ TW @ scr[1], True)
        N = B @ near_(.05, (760 + RIGHT[0], 150)); over(d, bsh, (N @ mv(-16, 14) @ TB @ q4)[:2]); over(d, bear, (N @ TB)[:2])
        N = B @ near_(.07, (470 + LEFT[0], 330)); over(d, hsh, (N @ mv(-10, 12) @ TK_ @ q4)[:2]); over(d, him, (N @ TK_)[:2])
        N = B @ near_(.12, (470 + LEFT[0], 700)); over(d, keys()[0], (N @ m33(keys()[1]))[:2])
        acc += d / k_
    if at(MOVE["focus"]["scene_leaving"], m) > .1: acc = cv2.GaussianBlur(acc, (0, 0), at(MOVE["focus"]["scene_leaving"], m) * ZA)
    # what lies over the picture: each on its own curve, in the reel's camera
    C = m33(cam(t, own=False)[1]); ss = [SS * clamp(np.ceil(size_of(l[3], c) * np.sqrt(np.linalg.det(C[:2, :2])) / 1.3 * 4) / 4, 1, 2.25) if n > 2.5 else 0 for l in LINES]
    def line(i):
        T = line_tex(i, n, ss[i]) if n >= (3, 9)[i] else None
        if not T: return
        M = VA @ leave(LINES[i][3], m) @ C @ line_at(i, c, ss[i], T[1]); hh, ww = T[0].shape[:2]; x = M[0, 0] * np.arange(ww) + M[0, 1] * hh / 2 + M[0, 2]; y = M[1, 1] * hh / 2 + M[1, 2]
        T[0][..., :3] *= lin(255 * (1 - .09 * np.clip(((x - 940) / 800) ** 2 + ((y - 600) / 640) ** 2, 0, 1)))[None, :, None]; over(acc, T[0], M[:2])
    line(0)
    if n + EARLY > 13:
        q = polaroid_quad(c + EARLY); Q = (VA @ leave("photo", m) @ C @ np.c_[q, np.ones(4)].T).T[:, :2]; w = np.hypot(*(Q[1] - Q[0])) / ZA; sd = [round(at(MOVE["focus"][e], n + RACK) * 800 / w * 4) / 4 for e in ("photo_left", "photo_right")]
        T, pad, pw, ph = polaroid_soft(*sd); over(acc, T, cv2.getPerspectiveTransform(np.float32([(pad, pad), (pad + pw, pad), (pad + pw, pad + ph), (pad, pad + ph)]), np.float32(Q)), True)
    line(1)
    if t >= SAID[0][1]:
        up = float(np.interp(m, sorted(map(int, MOVE["leave_label"])), [MOVE["leave_label"][k] for k in sorted(MOVE["leave_label"], key=int)]))   # the label leaves on every frame
        over(acc, label(t), (VA @ mv(0, up) @ C @ np.array([[.5, 0, LAB[0] - 40], [0, .5, LAB[1] - 150], [0, 0, 1]]))[:2])
    return grain(srgb(acc), f, 1.6)


# ---------------------------------------------------------------- B: the card
# the video's corners in the reel, one row per frame at 23.976 fps from the card's first frame (91 in the reel): top y, bottom y,
# half widths of the top and bottom edge, centre x. It only tips back (no blur, no roll), then drifts, then punches in on the cut.
CARD = np.array([(1650, 2900, 780, 1100, 590), (1313, 2380, 625, 900, 578), (1133, 2040, 568, 772, 569), (1033, 1809, 532, 683, 562), (965, 1643, 507, 616, 558), (913, 1538, 488.5, 571, 552), (873, 1463, 477.5, 538, 550.5), (840, 1407, 469.5, 514.5, 550),
                 (814, 1364, 464, 498, 546.5), (792, 1330, 459.5, 485.5, 546), (773, 1303, 456, 476, 543.5), (758, 1282, 453, 468, 543), (745, 1264, 451.5, 463, 541.5), (735, 1250, 451, 459, 541), (726, 1239, 450, 456, 540), (719, 1231, 450.5, 454, 540), (713, 1225, 451, 453.5, 540)], float)
PUNCH = np.array([(0, 0), (1, 5), (2, 20), (3, 50)], float)                         # half width gained over the last frames
END = 110
VB = view(1.36, 950)                                                               # wide: the whole card, bar and buttons included, inside the frame


def card_quad(f):
    n = (f - CUT - 1.75) * 23.976 / FPS; c = [pchip(clamp(n, 0, 16), np.arange(17.), CARD[:, k]) for k in range(5)]; q = max(n - 16, 0); up = .18 * ((c[0] + c[1]) / 2 - 969); c[0] -= up; c[1] -= up   # it rises a little less far: the frame is lower
    if q: d = 14 * (1 - np.exp(-q / 9)) + .30 * q; c[0] -= d; c[1] -= d * .72; c[2] -= 1.2 * (1 - np.exp(-q / 9)); c[3] -= 3.5 * (1 - np.exp(-q / 9))
    g = pchip(clamp((f - (END - 3.4)) * 23.976 / FPS, 0, 3), PUNCH[:, 0], PUNCH[:, 1]); k = 1 + g / 452; cy = (c[0] + c[1]) / 2; T, B = cy + (c[0] - cy) * k, cy + (c[1] - cy) * k; a, b = c[2] * k, c[3] * k; x = c[4]
    return np.float32([(x - a, T), (x + a, T), (x + b, B), (x - b, B)])


def shot_b(f):
    if f < CUT + 2: return np.full((H, W, 3), 15, np.float32)
    win = f >= 93; j = f - 93; k = 1.5; tw, th = 1560, 1170; ui = cv2.imread(WORK + ("/card_b.png" if win else "/card_a.png"), -1).astype(np.float32); T = np.full((th, tw, 3), 15, np.float32)
    v = (rd("gram_%02d.jpg" % min(j, 29)) if win else rd("jay_%02d.jpg" % min(f - CUT - 2, 39))).astype(np.float32); x0, y0, x1, y1 = (round(z * k) for z in (28, 135, 972, 666)); v = cv2.resize(v, (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC)
    v = v + (v - cv2.GaussianBlur(v, (0, 0), 2.6)) * .7; v = levels(v, .05, .90 if win else .80, .94, 1.08 if win else .92) * (np.float32([1, 1, 1]) if win else np.float32([1.12, 1.03, .95])); v = np.clip(v, 0, 1) * 255
    py = v.shape[0] - round(20 * k); pr = .215 + .0021 * (f - 59); X = lambda p: int(16 * k + p * (v.shape[1] - 32 * k)); lay = v.copy(); cv2.line(lay, (X(0), py), (X(1), py), (200, 200, 200), 9, cv2.LINE_AA); v = v * .62 + lay * .38; cv2.line(v, (X(0), py), (X(pr), py), (38, 20, 238), 11, cv2.LINE_AA)
    m = np.zeros(v.shape[:2], np.uint8); r = round(14 * k); cv2.rectangle(m, (r, 0), (m.shape[1] - r - 1, m.shape[0]), 255, -1); cv2.rectangle(m, (0, r), (m.shape[1], m.shape[0] - r - 1), 255, -1)
    for cx in (r, m.shape[1] - r - 1):
        for cy in (r, m.shape[0] - r - 1): cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    a = m[..., None] / 255.; T[y0:y1, x0:x1] = T[y0:y1, x0:x1] * (1 - a) + v * a; a = ui[..., 3:] / 255; T = T * (1 - a) + ui[..., :3] * a
    M = cv2.getPerspectiveTransform(np.float32([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), card_quad(f)); s = cv2.warpPerspective(lin(T), np.diag([2., 2, 1]) @ VB @ M, (W * 2, H * 2), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(float(z) for z in lin(np.array([15., 15, 15]))))
    return srgb(cv2.resize(s, (W, H), interpolation=cv2.INTER_AREA))


# ---------------------------------------------------------------- C: the counter
CH = 640
ZC = W / SW; VC = view(ZC, CH / 2)


def sweep(f):
    """One fast pass round the shoe: far off, right past the lens, then away behind it. Two takes joined inside the whip."""
    def at(f):
        q = f - 111; cut = 27.
        if q < cut: name, i, z, x, y = "sa", 4 + q * .60, np.interp(q, [0, 12, 20, 27], [.84, .90, 1.20, 1.95]), np.interp(q, [0, 12, 20, 27], [930, 950, 890, 560]), np.interp(q, [0, 14, 27], [500, 515, 560]); ro = np.interp(q, [0, 14, 27], [0, -1.5, -8])
        else: p = q - cut; e = np.exp(-p / 8.5); name, i, z, x, y = "sb", p * .74, max(.81, .815 + 1.1 * e - .0002 * p), 960 + 480 * e, 540 + 30 * e; ro = 7 * e - .05 * p
        return name, i, z * 1.0, x, y, ro
    acc = np.zeros((H, W, 3), np.float32); a, b = at(f), at(f - .5); v = (abs(a[3] - b[3]) * a[2] + abs(a[2] - b[2]) * 500) if a[0] == b[0] else 90; n = int(np.clip(v * ZC / 2.5, 3, 64)); c = {}
    for k in range(n):
        name, i, z, x, y, ro = at(f - .55 * k / n); i = int(clamp(i, 0, (19 if name == "sa" else 42))); key = (name, i)
        if key not in c: c[key] = np.power(rd("%s_%02d.jpg" % key).astype(np.float32) / 255, 2.2)
        A = rot(ro) * (SW / 1500 * z); M = np.c_[A, np.array([SW / 2, CH / 2]) - A @ np.array([x, y])]; acc += cv2.warpAffine(c[key], np.float32((VC @ m33(M))[:2]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101) / n
    return (levels(srgb(acc), .02, .88, .78, 1.12) * 255).astype(np.float32)


def shot_c(f, raw=False):
    n = (f - 111) * 24 / FPS; t = f / FPS; s = sweep(f)
    dark = np.interp(n, [0, 9, 20, 34, 67], [.96, .76, .70, .74, .78]); hz = .62 * np.exp(-n / 6.) + .16 * np.exp(-n / 1.6); s = s * dark * (1 - hz) + 196 * hz
    x0, y0, q = round((74 - .30 * n) * ZC), round(186 * ZC + VC[1, 2]), round(34 * ZC); pm = np.zeros((H, W), np.uint8); cv2.rectangle(pm, (x0 + q, y0), (W, H), 255, -1); cv2.rectangle(pm, (x0, y0 + q), (W, H), 255, -1); cv2.circle(pm, (x0 + q, y0 + q), q, 255, -1, cv2.LINE_AA)
    pa = (cv2.GaussianBlur(pm, (0, 0), ZC).astype(np.float32) / 255 * smooth(n / 5))[..., None]; s = s * (1 - .20 * pa) + 7 * pa * (1 - hz)      # the reel's panel: barely there
    k = (1 - .22 * np.exp(-n / 1.7)) * (1 + .0021 * n); F = font("RedHatMono-Bold.ttf", 148); V = font("InterDisplay-Bold.otf", 150); D = font("InterDisplay-Medium.otf", 136)
    v = 1.7e9 if t >= 4.88 else 1.0e9 + .7e9 * (1 - (1 - clamp((t - 3.70) / 1.18)) ** 2.2); txt = "${:,}".format(int(round(v))) if v < 1.7e9 else "$1,700,000,000"
    Wt, Ht = 2600, CH * 2; base = Image.new("L", (Wt, Ht), 0); d = ImageDraw.Draw(base); al = np.zeros((Ht, Wt), np.float32); col = np.zeros((Ht, Wt, 3), np.float32); glow = np.zeros((Ht, Wt), np.float32)
    dim = Image.new("L", (Wt, Ht), 0); q = ImageDraw.Draw(dim)
    for y, w in ((720, "Yeezy Boost 350 V2 Zebra Bred Cream White"), (996, "Yeezy Boost 700 Wave Runner Mauve Static")):
        for c, x in glyphs(w, "InterDisplay-Medium.otf", 136, -.035)[0]: q.text((346 + x, y), c, font=D, fill=255)
    lift = .20 + .10 * smooth((t - 5.14) / .25); dm = np.asarray(dim, np.float32) / 255 * lift * smooth(n / 5)
    chars, x = [], 340.
    for c in txt: chars.append((c, x, F, 482)); x += 88.8
    x += 34
    for c, dx in glyphs("sales", "InterDisplay-Bold.otf", 150, -.045)[0]: chars.append((c, x + dx, V, 487))
    rn = np.random.default_rng(7); order = rn.permutation(len(chars))
    for i, (c, cx_, fo, y) in enumerate(chars):
        if c == " ": continue
        p = smooth((t - (4.80 + .015 * order[i])) / .46); sw = .5 + .5 * np.sin(i * .62 - n * .42); p = p * (1 - .38 * sw ** 3); m = np.zeros((Ht, 200), np.float32); x0 = int(cx_) - 20; g_ = Image.new("L", (200, Ht), 0); ImageDraw.Draw(g_).text((cx_ - x0, y), c, font=fo, fill=255); m = np.asarray(g_, np.float32) / 255
        w = min(200, Wt - x0); sl = (slice(None), slice(x0, x0 + w)); m = m[:, :w]; cc = np.array([226, 232, 234.]) * (1 - p) + np.array([36, 214, 240.]) * p
        col[sl] = col[sl] * (1 - m[..., None]) + cc * m[..., None]; al[sl] = al[sl] * (1 - m) + m; glow[sl] = np.maximum(glow[sl], m * p)
    gs = cv2.GaussianBlur(cv2.resize(glow, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), 6); gl = cv2.resize(gs * .46 + cv2.GaussianBlur(gs, (0, 0), 13) * .80 + cv2.GaussianBlur(gs, (0, 0), 30) * .85, (Wt, Ht))
    M = np.float32((VC @ np.array([[k / 2, 0, 540 * (1 - k)], [0, k / 2, 295 * (1 - k)], [0, 0, 1]]))[:2]); wp = lambda z: cv2.warpAffine(z, M, (W, H), flags=cv2.INTER_LINEAR)
    pre = lambda z: cv2.GaussianBlur(z, (0, 0), .4)
    dm_, al_, gl_, co_ = wp(pre(dm)), wp(pre(al)), wp(gl), wp(pre(col))
    s = s * (1 - dm_[..., None]) + 235 * dm_[..., None]; s = s + (255 - s) * (gl_[..., None] * np.float32([.08, .74, .84]) * .80); s = s * (1 - al_[..., None]) + co_
    if f >= 193 and not raw:
        j = f - 193; ang, Ln, gn, dy, yl = ((np.radians(35), 330, 2.1, 150, 5.5), (np.radians(27), 420, 2.7, 40, 6.5))[j]; q = lin(np.clip(s, 0, 255)); xs = np.arange(W) / ZC; yt = cv2.GaussianBlur(al_ * (.66 + .20 * np.sin(xs / 67. + 1.3 + 2 * j) + .16 * np.sin(xs / 29. + j))[None].astype(np.float32), (0, 0), 19 * ZC, sigmaY=13 * ZC)[..., None]; hot = np.linspace(0, 1, W)[None, :, None] ** 2 * (.25, .75)[j]; yt = yt * (np.float32([.012, .66, .84]) * (1 - hot) + np.float32([.62, .92, .98]) * hot).astype(np.float32) * yl / gn * 1.7; g = (q @ np.float32([.114, .587, .299]))[..., None]; q = np.clip(g + (q - g) * 1.5, 0, 2) * (1 - np.clip(yt.max(2, keepdims=True), 0, .8)) + yt; a = np.zeros_like(q); N = 240
        for i in range(N): e = (i / (N - 1) - .5) * Ln * ZC; a += cv2.warpAffine(q, np.float32([[1, 0, np.cos(ang) * e], [0, 1, np.sin(ang) * e + dy * ZC]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101) / N
        s = srgb(a * gn + (.0, .03)[j]).astype(np.float32)
    gr = .25 if f >= 193 else 1.; cell = 1 + np.array([.06, .06, .06, -.167, -.28]) * gr; gx, gy = cell[np.arange(W) % 5], cell[np.arange(H) % 5]      # the reel's 3 px grid, as big in the wide frame
    s = np.clip(np.clip(s, 0, 255) * (gx[None] * gy[:, None])[..., None], 0, 255).astype(np.float32)
    return s


# ---------------------------------------------------------------- D: the portraits
ORDER = [26, 25, 19, 28, 24, 31, 11, 18, 27, 21, 0, 10, 33, 29, 32, 6, 8, 2, 16, 12, 4, 22, 17, 14]
HOLD = [3, 2, 2, 2, 2, 3, 2, 2, 2, 3, 2, 2, 2, 3, 2, 2, 2, 3, 2, 2, 3, 2, 2, 60]
D0 = 195
ZD, XW = H / SH, W / H * SH / SW                                                    # XW: how much further out the things at the sides stand in the wide frame
START = np.r_[0, np.cumsum(HOLD)][:len(ORDER)] + D0
RED = (38, 28, 205)


@lru_cache(None)
def portrait(i):
    im = cv2.imread("%s/%02d.png" % (POR, i)); fx, fy = FACE[i]; k = 1.24 if i != 14 else 1.0
    return im, fx, fy, k


def bezier(P, a, b, n=70):
    s = np.linspace(clamp(a), clamp(b), n)[:, None]; P = np.array(P, float); return (1 - s) ** 3 * P[0] + 3 * (1 - s) ** 2 * s * P[1] + 3 * (1 - s) * s * s * P[2] + s ** 3 * P[3]


@lru_cache(None)
def dim(i):
    """The reel keeps everything round the square dark (median about 35-70 of 255): how much each picture has to come down."""
    g = cv2.cvtColor(cv2.resize(portrait(i)[0], (144, 108), interpolation=cv2.INTER_AREA), 6).astype(np.float32); m = np.ones(g.shape, bool); m[22:80, 48:96] = 0; return min(1., 66 / max(np.median(g[m]) * .74, 1)) ** .85


def shot_d(f):
    s = np.zeros((H, W, 3), np.float32); z = 1 + .0052 * (f - D0); rf = np.random.default_rng(90000 + f)
    cen = np.array([W / 2, 392. * ZD]); half = 158 * z * ZD; put = lambda p, k: (np.asarray(p, float) - [540, 392]) * [XW * ZD * k, ZD * k] + cen
    if f <= 254:
        cur = int(np.searchsorted(START, f, "right") - 1)
        for q in range(max(0, cur - 3), cur + 1):
            im, fx, fy, k = portrait(ORDER[q]); r = np.random.default_rng(500 + q); kz = k * z * ZD
            M = np.float32([[kz, 0, cen[0] - kz * fx], [0, kz, cen[1] - kz * fy]]); L = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT101).astype(np.float32)
            g = L @ np.float32([.114, .587, .299]); g = np.clip((g - 118) * 1.16 + 112, 0, 255); g = (g * .80 - 34 * np.clip((g - 120) / 135, 0, 1)) * .92 * dim(ORDER[q]); g = np.where(g < 125, 125 * (g / 125) ** 1.85, 125 + (g - 125) * .92)      # the reel's blacks: a quarter of the picture is under 5, the middle near 35
            bw = np.repeat(g[..., None], 3, 2)
            c = np.clip((L - 128) * 1.06 + 128, 0, 255); x0, x1, y0, y1 = (int(round(v)) for v in (cen[0] - half, cen[0] + half, cen[1] - half, cen[1] + half)); bw[y0:y1, x0:x1] = c[y0:y1, x0:x1]
            ins = r.uniform(0, 1, 4); l, t, rr, b = (0, 0, W, H) if q == cur - 3 or q == 0 else (int(ins[0] ** 2 * 120 * ZD), int(ins[1] ** 2 * 60 * ZD), W - int(ins[2] ** 2 * 150 * ZD), H - int(ins[3] ** 2 * 40 * ZD))
            s[t:b, l:rr] = bw[t:b, l:rr]
        cv2.rectangle(s, (int(cen[0] - half), int(cen[1] - half)), (int(cen[0] + half), int(cen[1] + half)), RED, 3, cv2.LINE_AA)
    u = (f - D0) / 60
    for P, a, b in (([(-30, 330), (330, 360), (210, 600), (20, 790)], u * 1.5 - .75, u * 1.9), ([(1065, 300), (1090, 480), (1010, 660), (840, 790)], u * 1.4 - .5, u * 2.2 + .25), ([(-10, 210), (60, 120), (130, 60), (260, -20)], u * 1.7 - 1.0, u * 1.7 - .55)):
        if b > max(a, 0) and a < 1: p = bezier(P, a, b); cv2.polylines(s, [np.round(put(p, 1 + (z - 1) * .5) * 16).astype(np.int32)], False, RED, 3, cv2.LINE_AA, 4)
    if f <= 257:                                                                    # tiny lines typing on: his 2005 Grammy speech
        im = Image.fromarray(np.zeros((H, W), np.uint8)); d = ImageDraw.Draw(im); n = f - D0; c = lambda x, y: tuple(put((x, y), z))
        d.text(c(142, 118), "everybody want to know what I would do"[:int(n * .72)], font=font("Z003-MediumItalic.otf", round(23 * z * ZD)), fill=120)
        d.text(c(575, 580), "if I didn't win I guess we'll never know"[:int(n * .72)], font=font("Z003-MediumItalic.otf", round(22 * z * ZD)), fill=185); d.text(c(146, 642), "Grammys 2005"[:int(n * .3)], font=font("NimbusRoman-Regular.otf", round(22 * z * ZD)), fill=70)
        a = np.asarray(im, np.float32)[..., None] / 255 * (f <= 254); s = s * (1 - a) + 255 * a
    if 255 <= f <= 257:                                                             # film burn
        s[:] = 0; r = np.random.default_rng(31); N = lambda sd: cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (75, 133)).astype(np.float32), (0, 0), sd), (W, H), interpolation=cv2.INTER_CUBIC)
        n = N(5.0); n = n / n.std() + .55 * (lambda q: q / q.std())(N(2.0)); yy, xx = np.mgrid[:H, :W].astype(np.float32) / ZD; xx = 540 + (xx - W / ZD / 2) / XW; n = n + .9 * np.clip((xx - 600) / 480, 0, 1) - .5 * np.clip((yy - 200) / 400, 0, 1)
        th = (2.15, 1.60, 1.22)[f - 255]; e = np.clip((n - th) / .28, 0, 1)[..., None]; hot = np.clip((n - th - .12) / .4, 0, 1)[..., None]; lo, hi = ((np.float32([8, 6, 52]), np.float32([14, 10, 84])), (np.float32([34, 78, 98]), np.float32([120, 168, 178])), (np.float32([70, 132, 138]), np.float32([226, 241, 243])))[f - 255]; s = (lo * (1 - hot) + hi * hot) * e
    if f in (258, 259):                                                             # the white bar passing
        x = np.linspace(0, 1, W, dtype=np.float32); c, w = ((.50, .20), (.965, .042))[f - 258]; b = np.clip(1.5 - np.abs(x - c) / w * 1.5, 0, 1); b = b * b * (3 - 2 * b); s[:] = 0; s += (b * 232)[None, :, None]; s[:30] = 226
    if f <= 259:                                                                    # dust and hairs
        for _ in range(int(rf.integers(7, 14))):
            x, y, r_ = rf.integers(0, W), rf.integers(0, H), rf.uniform(.8, 3.4) * ZD; c = (12, 12, 12) if (f in (258, 259) or rf.random() < .72) else (170, 170, 170)
            cv2.ellipse(s, (int(x), int(y)), (max(1, int(r_ * rf.uniform(.6, 1.6))), max(1, int(r_))), rf.uniform(0, 180), 0, 360, c, -1, cv2.LINE_AA)
        if f <= 254 or f == 258:
            r = np.random.default_rng(700 + f // 3); x = int(r.uniform(.2, .8) * W); y0, y1 = int(r.uniform(-.2, .3) * H), int(r.uniform(.75, 1.2) * H); lay = s.copy(); cv2.line(lay, (x, y0), (x + int(r.uniform(-3, 3)), y1), (8, 8, 8), 1, cv2.LINE_AA); s = s * .35 + lay * .65
        if f <= 254 and f % 5 == 2:
            p = np.cumsum(rf.normal(0, 5 * ZD, (14, 2)), 0) + [rf.uniform(150, W - 150), rf.uniform(120, H - 120)]; cv2.polylines(s, [np.int32(p)], False, (20, 20, 20), 1, cv2.LINE_AA)
        s = grain(s, f, 4.5 if f <= 254 else 1.5)
    return s


def faces():
    """Head centre of every portrait, from the cut-out model (the reel already lines them up roughly)."""
    p = WORK + "/faces.txt"
    if not os.path.exists(p):
        import onnxruntime as ort
        S = ort.InferenceSession(os.path.expanduser("~/.cache/hyperframes/background-removal/models/u2net_human_seg.onnx"), providers=["CPUExecutionProvider"]); o = {}
        for i in sorted(set(ORDER)):
            im = cv2.imread("%s/%02d.png" % (POR, i)); x = cv2.resize(im, (320, 320), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255
            m = S.run(None, {S.get_inputs()[0].name: ((x - [.485, .456, .406]) / [.229, .224, .225]).astype(np.float32).transpose(2, 0, 1)[None]})[0][0, 0]; m = cv2.resize((m - m.min()) / np.ptp(m), (1440, 1080)) > .5; c = m[:, 600:850]
            top = int(np.argmax(c.sum(1) > 70)); xs = np.where(c[top + 40:top + 130])[1]; o[i] = (float(xs.mean() + 600), float(top + 128))
        open(p, "w").write(repr(o))
    return {**eval(open(p).read()), 32: (800., 565.), 0: (722., 585.), 24: (716., 540.), 14: (724., 540.), 33: (742., 520.)}


FACE = faces() if RNG[1] >= D0 else {}


def frame(f):
    x = shot_a(f) if f <= CUT else shot_b(f) if f < 111 else shot_c(f) if f < 195 else shot_d(f) if f < 260 else np.zeros((H, W, 3), np.float32)
    cv2.imwrite("%s/%04d.png" % (OUT, f), np.clip(x + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return f


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); st = int(sys.argv[7]) if len(sys.argv) > 7 else 1; todo = list(range(RNG[0], RNG[1] + 1, st))
    with Pool(4) as p:
        for i, f in enumerate(p.imap_unordered(frame, todo)):
            if i % 40 == 39: print(i + 1, "of", len(todo), flush=True)
    print("done", len(todo))
