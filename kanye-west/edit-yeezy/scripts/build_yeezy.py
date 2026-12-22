"""The picture for "So he walked to Adidas and Yeezy went nuclear", rebuilt from the opening of the reel DeubjvURpH8 (0 - 2.2 s).
1920x1080, 30 fps, 93 frames; frame 0 is 31.70 s on the voiceover. The reel runs at 25 fps: r below is always its own frame number,
and every table is its own measurement on 1916x1078.   python3 build_yeezy.py PREP_DIR FONTS_DIR OUT_DIR first last [step]"""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
D, FD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, N = 1920, 1080, 93; U = W / 600.                                                   # U: the 600-wide grid the objects were measured on
lin = lambda a: np.power(np.asarray(a, np.float32) / 255, 2.2)
srgb = lambda a: np.power(np.clip(a, 0, 1), 1 / 2.2) * 255
Xn, Yn = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
# the paper's own shading, sampled on a 9 x 6 grid
PAPER = [[(160, 159, 153), (185, 181, 175), (206, 199, 193), (219, 212, 205), (223, 217, 210), (219, 212, 205), (207, 200, 193), (188, 181, 175), (163, 160, 156)], [(172, 170, 164), (199, 194, 187), (221, 214, 207), (236, 229, 220), (240, 234, 226), (236, 229, 221), (222, 215, 207), (201, 194, 188), (175, 171, 166)],
         [(179, 177, 170), (207, 202, 194), (230, 223, 215), (243, 236, 228), (246, 239, 231), (243, 236, 228), (230, 223, 215), (207, 201, 194), (181, 176, 170)], [(180, 178, 170), (208, 202, 195), (231, 224, 216), (243, 237, 229), (246, 240, 232), (243, 237, 229), (230, 223, 215), (208, 200, 194), (181, 176, 170)],
         [(175, 173, 166), (202, 196, 189), (224, 217, 209), (238, 231, 222), (242, 236, 227), (237, 231, 222), (223, 216, 208), (202, 195, 188), (176, 171, 166)], [(163, 163, 157), (189, 185, 179), (210, 203, 196), (223, 216, 209), (228, 221, 213), (223, 216, 208), (210, 203, 196), (190, 184, 177), (166, 163, 157)]]
BLUE = [[(40, 56, 103), (43, 62, 113), (48, 71, 126), (51, 74, 136), (52, 75, 138), (51, 74, 136), (47, 71, 128), (44, 63, 114), (38, 56, 102)], [(37, 60, 107), (45, 67, 119), (50, 74, 133), (54, 80, 143), (55, 81, 145), (53, 79, 143), (52, 75, 137), (46, 68, 122), (38, 61, 108)],
        [(41, 60, 111), (47, 71, 128), (54, 77, 141), (55, 81, 146), (55, 82, 147), (55, 81, 146), (54, 77, 141), (47, 69, 123), (41, 60, 111)], [(41, 60, 111), (46, 69, 124), (52, 76, 139), (55, 81, 145), (55, 82, 147), (55, 81, 145), (52, 77, 140), (47, 71, 128), (41, 60, 111)],
        [(38, 61, 108), (45, 67, 119), (51, 74, 136), (53, 79, 143), (55, 81, 146), (53, 79, 144), (51, 74, 136), (45, 67, 119), (37, 60, 107)], [(40, 57, 103), (44, 63, 114), (47, 71, 128), (51, 74, 136), (52, 75, 137), (50, 73, 135), (48, 72, 129), (44, 63, 114), (39, 57, 103)]]


def shade(g):
    g = np.float32(g); mx, my = (Xn / (W - 1) * 8).astype(np.float32), (Yn / (H - 1) * 5).astype(np.float32); return cv2.GaussianBlur(cv2.remap(g, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101), (0, 0), 40)


rg = np.random.default_rng(3); FIB = cv2.GaussianBlur(rg.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.6); FIB /= FIB.std(); PAPER, BLUE = shade(PAPER), shade(BLUE)
SPECK = [(rg.uniform(.04, .96) * W, rg.uniform(.05, .95) * H, rg.uniform(.7, 1.7), rg.uniform(.25, .8)) for _ in range(34)] + [(432, 628, 2., .9), (1020, 220, 1.6, .7), (1290, 640, 1.4, .5)]


def pchip(x, y):
    x, y = np.float64(x), np.float64(y); h = np.diff(x); d = np.diff(y) / h; m = np.r_[d[0], [0 if a * b <= 0 else (h0 + h1) * 1.5 / ((2 * h1 + h0) / a / 2 + (h1 + 2 * h0) / b / 2) / 1. for a, b, h0, h1 in zip(d[:-1], d[1:], h[:-1], h[1:])], d[-1]]

    def f(t):
        if t <= x[0]: return float(y[0])
        i = min(int(np.searchsorted(x, t, "right")) - 1, len(h) - 1); u = (t - x[i]) / h[i]; u2, u3 = u * u, u * u * u; return float((2 * u3 - 3 * u2 + 1) * y[i] + (u3 - 2 * u2 + u) * h[i] * m[i] + (-2 * u3 + 3 * u2) * y[i + 1] + (u3 - u2) * h[i] * m[i + 1])
    return f


Z = 1920 / 1916.
# each portrait: the frames it holds, then dots left / right / top / bottom against r; the picture fills .82 of the dots' square
DOT = [(0, 5, [0, 4], [781, 779], [1049, 1047], [407, 403], [686, 683], .822), (5, 11, [5, 10], [758, 754], [1067, 1070], [382, 379], [705, 707], .839), (11, 17, [11, 16], [726, 716], [1099, 1110], [348, 331], [738, 742], .837),
       (17, 60, [17, 19, 20, 21, 22, 23, 24, 26, 28, 29, 34, 36, 37, 38, 39, 40], [681, 669, 664, 659, 654, 651, 648, 645, 643, 643, 641, 641, 640, 640, 640, 640], [1141, 1145, 1145.5, 1146, 1147, 1148, 1150, 1153, 1157, 1158, 1161, 1161.5, 1162, 1162, 1162, 1162],
        [296, 287, 285, 282, 280, 279, 279, 281, 283, 284, 301, 317, 331, 351, 377, 410], [777, 783, 787, 791, 796, 799, 803, 811, 818, 821, 843, 860, 875, 895, 921, 954], .826)]
DOT = [(a, b, *[pchip(x, v) for v in (l, r, t, m)], k) for a, b, x, l, r, t, m, k in DOT]
S = pchip([0, 4, 10, 12, 14, 16, 17, 18, 20, 24, 28, 30, 33, 35, 40], [.80, .805, .82, .83, .843, .868, .89, .90, .925, .964, .977, .984, .995, 1., 1.])      # the lettering's size
CX = pchip([0, 4, 11, 12, 14, 16, 17, 20, 24, 28, 33, 35, 40], [630, 626.5, 624.5, 622.5, 617.5, 607.5, 602, 580, 560, 554, 552, 550.5, 549]); TOP = pchip([0, 4, 10, 12, 14, 16, 17, 20, 24, 28, 30, 33, 35, 37, 38, 39, 40], [451, 447, 445, 441, 436, 430, 429, 427, 426, 429, 433, 444, 456, 480, 500, 526, 559])
RX = pchip([17, 18, 20, 24, 28, 30, 35, 40], [1124, 1129, 1131, 1134, 1143, 1146, 1147, 1146])
BURST = pchip([15.6, 16, 17, 18, 19, 20, 21, 22, 23, 24, 26, 28, 31, 35, 37, 40], [.02, .12, .364, .502, .608, .703, .78, .871, .947, 1., 1.11, 1.196, 1.254, 1.316, 1.34, 1.375])


# ---- lettering
@lru_cache(64)
def word(t, face, fs, tr, sw):
    f = ImageFont.truetype("%s/%s" % (FD, face), fs); x = fs * .3; im = Image.new("L", (int(fs * (len(t) * .85 + 1)), int(fs * 1.6)), 0); d = ImageDraw.Draw(im); b = int(fs * 1.15)
    for c in t: d.text((x, b), c, font=f, fill=255, anchor="ls", stroke_width=sw); x += f.getlength(c) + tr * fs
    a = np.asarray(im, np.float32) / 255; xs = np.where(a.max(0) > .5)[0]; return a, xs[0], xs[-1] + 1, b


def warp(src, M): return cv2.warpAffine(src, np.float32(M), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def text(img, t, x, base, size, face="NimbusSans-Regular.otf", tr=-.062, sw=5, align="c", fs=300, op=1.):
    a, x0, x1, b = word(t, face, fs, tr, sw); k = size / fs; s = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); kx = s.shape[1] / a.shape[1]; ox = x - {"c": (x0 + x1) / 2, "l": x0, "r": x1}[align] * kx
    m = warp(s, [[1, 0, ox], [0, 1, base - b * k]])[..., None] * op; img *= 1 - m; img += m * lin((9, 9, 10)); return (x1 - x0) * kx


# ---- pictures and objects
@lru_cache(16)
def photo(n): return cv2.cvtColor(cv2.imread("%s/pic_%s.png" % (D, n)), cv2.COLOR_BGR2RGB)


@lru_cache(64)
def shoe(n, cells):
    """a cut-out turned into cells, as the reel's objects are: one flat colour a cell, hard steps along the edge"""
    a = cv2.imread("%s/shoe_%s.png" % (D, n.strip("<")), -1).astype(np.float32); a = a[:, ::-1] if n[0] == "<" else a; al = a[..., 3:] / 255; p = np.concatenate([lin(a[..., 2::-1]) * al, al], -1); h, w = p.shape[:2]; c = cells; q = cv2.resize(p, (c, max(1, round(c * h / w))), interpolation=cv2.INTER_AREA)
    al = np.clip((q[..., 3:] - .42) * 12, 0, 1); rgb = q[..., :3] / np.maximum(q[..., 3:], .05); g = 8; y = (rgb @ np.float32([.3, .59, .11]))[..., None]; rgb = np.clip(y + (rgb - y) * 1.12, 0, 1); return np.pad(np.concatenate([rgb * al, al], -1).repeat(g, 0).repeat(g, 1), ((g, g), (g, g), (0, 0)))


def paste(img, o, cx, cy, w, ang, op=1.):
    """premultiplied rgba o, w wide without its margin, turned ang degrees about its centre"""
    h0, w0 = o.shape[:2]; k = w / (w0 - 16); q = cv2.resize(o, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else o; r = k * w0 / q.shape[1]; c, s = np.cos(np.radians(ang)) * r, np.sin(np.radians(ang)) * r; hx, hy = q.shape[1] / 2, q.shape[0] / 2
    z = warp(q, [[c, -s, cx - c * hx + s * hy], [s, c, cy - s * hx - c * hy]]); img *= 1 - z[..., 3:] * op; img += z[..., :3] * op


def portrait(img, n, x0, y0, x1, y1, shadow=True):
    p = photo(n); k = (x1 - x0) / p.shape[1]; M = [[k, 0, x0], [0, k, y0]]
    if shadow:
        m = np.zeros((H // 4, W // 4), np.float32); cv2.rectangle(m, (int(x0 / 4 + .5), int(y0 / 4 + 1.)), (int(x1 / 4 + .8), int(y1 / 4 + 1.2)), 1, -1); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 2.1), (W, H), interpolation=cv2.INTER_LINEAR); img *= 1 - m[..., None] * .52
    q = lin(cv2.resize(p, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)); z = np.pad(np.concatenate([q, np.ones_like(q[..., :1])], -1), ((1, 1), (1, 1), (0, 0))); z = warp(z, [[(x1 - x0) / q.shape[1], 0, x0 - 1], [0, (y1 - y0) / q.shape[0], y0 - 1]]); img *= 1 - z[..., 3:]; img += z[..., :3]


def disc(img, x, y, r, col, op):
    a, b, c, d = int(x - r - 4), int(x + r + 5), int(y - r - 4), int(y + r + 5)
    if a < 0 or c < 0 or b > W or d > H: return
    m = (np.clip(r + .5 - np.hypot(Xn[c:d, a:b] - x, Yn[c:d, a:b] - y), 0, 1) * op)[..., None]; img[c:d, a:b] = img[c:d, a:b] * (1 - m) + m * lin(col)


# where each object sits at r = 24 from the picture's centre (600-wide grid), how wide, how far it leans, in front of the picture or behind
SPOT = [((-211, -121), 176, -22, 1), ((211, -111), 172, 13, 1), ((-198, 58), 150, 17, 1), ((213, 56), 176, 16, 1), ((-71, -104), 62, -14, 0), ((46, -112), 64, 9, 0), ((-150, -36), 62, 26, 1), ((-88, 98), 62, -20, 0)]
# dark and coloured pairs in the four big places: white ones vanish against the paper while they fly. "<" turns a shoe to point left
ADI = ["<NMD-R1-Core-Black-Lush-Red", "Forum-Low-White-Royal-Blue", "<Gazelle-Indoor-Collegiate-Green", "Campus-00s-Core-Black", "<Superstar-Cloud-White-Core-Black", "Handball-Spezial-Light-Blue", "<Samba-OG-Cloud-White-Core-Black", "Samba-OG-Collegiate-Green"]
YZY = ["<Yeezy-Boost-750-Triple-Black", "Yeezy-Wave-Runner-700-Solid-Grey", "<Yeezy-Boost-350-V2-Semi-Frozen-Yellow", "Yeezy-Boost-350-V2-Core-Black-Red", "<Yeezy-Boost-350-V2-Zebra", "Yeezy-Boost-350-Low-Turtledove", "<Yeezy-Slide-Pure", "Yeezy-Boost-700-Magnet"]


def scene(r, pics, left, right, under, shoes):
    """r: the reel's frame, 0-40. pics: the four portraits; left/right/under: [(word, r it lands, line)]"""
    a, b, L, R, T, B, kp = [q for q in DOT if q[0] <= r < q[1]][0]; pic = pics[[q[0] for q in DOT].index(a)]; l, rr, t, bb = [f(r) * Z for f in (L, R, T, B)]; cx, cy = (l + rr) / 2, (t + bb) / 2; hw = (rr - l) * kp / 2; s = S(r) * Z; img = lin(PAPER + FIB[..., None] * .55)
    for x, y, q, o in SPECK: z = 1 + (S(r) - .9) * .18; disc(img, (x - W / 2) * z + W / 2 + 1.2 * np.sin(r * .7 + x), (y - H / 2) * z + H / 2 + (T(r) - 283 if r > 28 else 0) * .25, q, (38, 34, 32), o)
    for x in (l, rr):
        for y in (t, bb): rad = 9.4 * min(1, (rr - l) / 420 + .1); disc(img, x + 1.5, y + 2.5, rad + 1.5, (110, 104, 98), .35); disc(img, x, y, rad, (44, 44, 50), .97)
    top = TOP(r) * Z; cxl = CX(r) * Z
    for w, on, line in left:
        if r >= on and not any(line == q[2] and q[1] > on and r >= q[1] for q in left): text(img, w, cxl + 78 * s, top + (66, 141, 224)[line] * s, 91 * s, align="r")
    for w, on in right:
        if r >= on: text(img, w, RX(r) * Z, top + 130 * s, 118.2 * s, "NimbusSansNarrow-Bold.otf", tr=-.026, sw=4, align="l")
    for w, on in under:
        if r >= on: text(img, w, RX(r) * Z, top + 216 * s, 91 * s, align="l")
    # the objects: one scale for all of them, from behind the picture outwards, with the shutter open for most of the frame
    if r >= 15.9:
        n = 14 if r < 22 else 7 if r < 27 else 3; ks = [BURST(max(15.6, r - .35 + .8 * (j + .5) / n)) for j in range(n)]; sm = 1. if r >= 16.9 else .42
        for front in (0, 1):
            if front: portrait(img, pic, cx - hw, cy - 5 * Z - hw, cx + hw, cy - 5 * Z + hw)
            lay = [q for q in zip(SPOT, shoes) if q[0][3] == front]; al = np.zeros((H, W, 4), np.float32)
            for (o, w, ang, _), nm in lay:
                g = np.zeros((H, W, 4), np.float32); c = shoe(nm, int(w * U / (8.6 if w > 100 else 3.6 if not front and o[1] < 0 else 5.2))); lx, ly = cx + o[0] * ks[-1] * U, cy + o[1] * ks[-1] * U
                if min(abs(cx + o[0] * kk * U - W / 2) - w * kk * U * .62 for kk in ks) > W / 2 or abs(ly - H / 2) - w * ks[-1] * U * .5 > H / 2: continue
                for kk in ks:
                    z = np.zeros((1,)); h0, w0 = c.shape[:2]; k = w * kk * U / (w0 - 16); q = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else c; rr_ = k * w0 / q.shape[1]; co, si = np.cos(np.radians(ang)) * rr_, np.sin(np.radians(ang)) * rr_; hx, hy = q.shape[1] / 2, q.shape[0] / 2; px, py = cx + o[0] * kk * U, cy + o[1] * kk * U
                    g += warp(q, [[co, -si, px - co * hx + si * hy], [si, co, py - si * hx - co * hy]])
                g *= sm / len(ks); img *= 1 - g[..., 3:]; img += g[..., :3]
    else: portrait(img, pic, cx - hw, cy - 5 * Z - hw, cx + hw, cy - 5 * Z + hw)
    return img


# ---- the brand page: coloured pieces flying in for three of the reel's frames, then the mark, hard cut
Y_, G_, O_, R_ = (243, 204, 47), (46, 160, 103), (230, 134, 34), (222, 62, 70)
tri = lambda x0, y0, x1, y1, c: {"br": [(x0, y1), (x1, y1), (x1, y0)], "tl": [(x0, y0), (x1, y0), (x0, y1)], "tr": [(x0, y0), (x1, y0), (x1, y1)]}[c]
PIECE = [[("rect", (103, 76, 198, 104), Y_), ("pill", (97, 166, 177, 246), G_), ("tr", (176, 175, 209, 209), O_), ("tl", (277, -6, 317, 38), R_), ("br", (276, 37, 297, 59), G_), ("rect", (437, 101, 471, 176), G_), ("dome", (469, 75, 522, 100), O_), ("half", (511, 176, 570, 233), R_), ("br", (262, 260, 296, 294), O_), ("br", (325, 258, 381, 318), Y_)],
         [("rect", (131, 81, 213, 133), Y_), ("pill", (114, 173, 202, 245), G_), ("tr", (186, 178, 219, 211), O_), ("tl", (277, 0, 343, 68), R_), ("br", (275, 62, 297, 83), G_), ("rect", (416, 105, 449, 179), G_), ("dome", (381, 80, 431, 105), O_), ("pill", (535, 128, 640, 154), R_), ("half", (490, 179, 548, 234), R_), ("br", (262, 249, 296, 282), O_), ("br", (323, 235, 380, 293), Y_)],
         [("rect", (173, 84, 236, 176), Y_), ("pill", (139, 175, 256, 246), G_), ("tr", (200, 180, 233, 211), O_), ("tl", (278, 51, 346, 125), R_), ("br", (277, 109, 297, 130), G_), ("rect", (373, 108, 405, 181), G_), ("dome", (335, 84, 384, 108), O_), ("pill", (405, 131, 540, 156), R_), ("half", (459, 181, 515, 236), R_), ("br", (262, 223, 296, 257), O_), ("br", (323, 202, 379, 260), Y_)]]


def pieces(img, k):
    ss = 2
    for kind, (x0, y0, x1, y1), col in PIECE[k]:
        m = Image.new("L", (W * ss, H * ss), 0); d = ImageDraw.Draw(m); q = [v * U * ss for v in (x0, y0, x1, y1)]
        if kind == "rect": d.rounded_rectangle(q, 9 * ss, fill=255)
        elif kind == "pill": d.rounded_rectangle(q, min(q[2] - q[0], q[3] - q[1]) / 2, fill=255)
        elif kind == "dome": d.pieslice([q[0], q[1], q[2], q[1] + 2 * (q[3] - q[1])], 180, 360, fill=255)
        elif kind == "half": c, e = ((q[0] + q[2]) / 2 + 6, (q[1] + q[3]) / 2 + 4), (q[2] - q[0]) * .56; d.pieslice([c[0] - e, c[1] - e, c[0] + e, c[1] + e], 135, 315, fill=255)
        else: d.polygon(tri(*q, kind), fill=255)
        a = cv2.resize(np.asarray(m, np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)[..., None]; img = img * (1 - a) + a * lin(col)
    return img


@lru_cache(1)
def mark():
    a = cv2.imread(D + "/mark.png", 0).astype(np.float32) / 255; return a


def brand(r):
    img = lin(BLUE + FIB[..., None] * .5)
    if r < 41: return pieces(img, max(0, min(2, int(r) - 38)))
    a = mark(); w = 660 * (510 - (r - 41) * 1.4) / 510; k = w / a.shape[1]; q = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); m = warp(q, [[w / q.shape[1], 0, (W - w) / 2], [0, w / q.shape[1], H / 2 + 6 - a.shape[0] * k / 2]])[..., None]; return img * (1 - m) + m * lin((235, 232, 236))


def frame(o):
    t = (o + .001) / 30; r = t * 25
    if t < 1.52: return scene(r, ("22", "15", "12", "17"), [("so", 0, 0), ("so he", 4.5, 0), ("walked", 8.3, 1), ("to", 15, 2)], [("ADIDAS", 17)], [("and", 35.4)], ADI)
    if t < 1.88: return brand(38 + (t - 1.52) * 25)
    if t < 2.16: return scene(11 + (t - 1.88) / .28 * 5.99, ("", "", "13", ""), [("went", 0, 1)], [], [], YZY)
    return scene(17 + (t - 2.16) * 25, ("", "", "", "23"), [("went", 0, 1)], [("NUCLEAR", 0)], [], YZY)


def finish(im, o):
    n = np.random.default_rng(300 + o).normal(0, 1, (H, W)).astype(np.float32); n = (n * .55 + cv2.GaussianBlur(n, (0, 0), 1.1) * 1.7)[..., None]; return np.clip(srgb(im) + n * 1.15 + .5, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    from multiprocessing import Pool
    a, b, st = int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(OUT, exist_ok=True); cv2.setNumThreads(1)

    def one(o): cv2.imwrite("%s/%04d.png" % (OUT, o), cv2.cvtColor(finish(frame(o), o), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return o
    with Pool(4) as p: list(p.imap_unordered(one, [int(v) for v in os.environ["ONLY"].split(",")] if os.environ.get("ONLY") else range(a, b, st)))
