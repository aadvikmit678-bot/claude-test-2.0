"""The film's opening, version 2: "This is the most hated man in the music industry. Kanye West. A college dropout who built a $2 billion empire. Music, fashion, stadiums packed worldwide."
324 frames at 30 fps, 1920x1080; the voice (assets/audio/vo-v2.wav, made by film/cut_vo6.py) starts with frame 0; its three pauses are cut, so that nothing ever waits.
usage: python3 build_v2.py WORK OUT_DIR [first last [step]]      WORK comes from prep_v2.py; writes OUT_DIR/%04d.png
Style: the first nine seconds of reel DhOLgC5NHF6, scene for scene and at its own speed. What is ours: the ground is his own stadium show as it was filmed, black and white, a little out of focus, darkened and grained (the user: "so that the front part is the main focus");
every picture is a moving clip from 2019 to 2026.
   0 the card falls back, "This is THE MOST HATED MAN" · 53 "in the" · 60 "music [card] industry" · 90 the wall of thumbnails, "Kanye West" · 120 "a" · 125 "college / dropout / who" · 156 "built a $2 billion [wall] empire" · 220 "Music", "fashion", "stadiums packed" · 298 "worldwide\""""
import glob, os, sys
from functools import lru_cache
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../lib"))
import cv2
import numpy as np
from reel_look import *
import reel_look as L
WORK, OUT = sys.argv[1:3]; RNG = [int(x) for x in sys.argv[3:6]] or [0, 323]
F1, F2 = {1, 52, 59, 89, 119, 155, 166, 219, 323}, {2, 53, 60, 90, 120, 156, 167, 220}                  # the split flash: the old picture's frame, then the new one's


# ---------------------------------------------------------------- pictures
ROOM = ("white", "smile", "close", "w_white", "w_close", "f_studio", "t02", "t11", "t19", "t24", "t32")               # the white room against his dark face: the walls a little down, his face up
VIVID = {"point": 1.06, "me": 1.06, "laugh": 1.06, "hands": 1.06, "gloves": 1.08, "rip": 1.08, "rogan": 1.10, "trees": 1.12, "s_green": 1.25}
DIM = {"s_green": .78}


def levels(x, top=250.):
    """What a picture's lightness is stretched by: a firm black and a clean white, as in the reel."""
    l = luma(x.astype(np.float32)); a, b = np.percentile(l, 1.2), np.percentile(l, 99.4); a = min(a, 34); return a - 3, max(top / max(b - a, 60), .9) if b > 90 else min(top / max(b - a, 60), 2.2)


def grade(x, v, n):
    a, k = v; x = np.clip((x.astype(np.float32) - a) * min(k, 1.9), 0, 255)
    if n in ROOM: l = luma(x)[..., None]; m = 238 * (l / 255 + 1e-4) ** .74; x = m + (x - l) * np.minimum(m / (l + 1), 1.35) * np.clip(l / 60, .35, 1)      # his face up, the walls down, no colour in the deep shadows
    l = luma(x)[..., None]; return np.clip(l + (x - l) * VIVID.get(n, 1.), 0, 255) * DIM.get(n, 1.)


@lru_cache(None)
def count(n): return len(glob.glob("%s/cl/%s/*.jpg" % (WORK, n)))


@lru_cache(None)
def mids(n): return levels(cv2.imread("%s/cl/%s/%03d.jpg" % (WORK, n, count(n) // 2)))


@lru_cache(40)
def clip(n, t):
    t = clamp(t, 0, count(n) - 1); i = int(t); r = lambda i: cv2.imread("%s/cl/%s/%03d.jpg" % (WORK, n, i)); x = r(i)
    return grade(x if t - i < .01 else cv2.addWeighted(x, 1 - t + i, r(i + 1), t - i, 0), mids(n), n)


@lru_cache(None)
def still(n): x = cv2.imread("%s/st/%s.jpg" % (WORK, n)); return grade(x, levels(x), n)


# ---------------------------------------------------------------- the ground: his stadium show as it was filmed
@lru_cache(3)
def noise(i): r = np.random.default_rng(900 + i); g = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .75); return g / g.std()


def ground(g, name, first, light, soft=2.6, speed=1.):
    """light: how much of the footage's own light is left. soft: out of focus, so that the card and the words lie in front of it."""
    t = (g - first) * speed; i = int(t); u = t - i; r = lambda i: luma(cv2.imread("%s/cl/%s/%03d.jpg" % (WORK, name, int(clamp(i, 0, count(name) - 1)))).astype(np.float32)); l = r(i) if u < .02 else r(i) * (1 - u) + r(i + 1) * u
    l = blur(l, soft) * light; return np.clip(l + noise(g) * (2.2 + l * .035), 0, 255)[..., None] * np.float32([1.012, 1., .985])


# ---------------------------------------------------------------- "This is [card] THE MOST / HATED MAN"
CW = {0: 1416, 1: 1404, 2: 1370, 3: 1300, 4: 1204, 5: 1100, 6: 990, 7: 869, 8: 735, 9: 633, 10: 534, 11: 465, 12: 416, 13: 408, 16: 402, 20: 398, 24: 394, 28: 390, 33: 386, 43: 379}
CH = {0: 1079, 1: 1066, 2: 1042, 3: 1012, 4: 971, 5: 915, 6: 863, 7: 814, 8: 765, 9: 714, 10: 668, 11: 633, 12: 611, 13: 603, 16: 600, 20: 598, 23: 592, 28: 580, 33: 569, 43: 552}
CY = {0: 540, 5: 542.5, 8: 542.5, 10: 545, 12: 546, 19: 546, 22: 543, 28: 541, 33: 540, 43: 539}; CX = {0: 965, 3: 965, 6: 964, 8: 960, 11: 957, 14: 956, 43: 956}
# from frame, clip, the middle of what the card shows of it, how far in: close, half, close again, wide, like the reel's; the last one keeps his hands moving
FACES = ((0, "snarl", .60, .5, 1.), (4, "point", .40, .5, 1.), (6, "close", .55, .42, 1.25), (10, "gloves", .55, .42, 1.2), (13, "walk", .50, .50, 1.05), (16, "rogan", .55, .38, 1.35), (19, "grin", .47, .46, 1.15), (23, "me", .46, .46, 1.05), (25, "smile", .505, .50, 1.65), (29, "cap24", .48, .44, 1.1),
         (31, "stare", .45, .47, 1.08), (35, "laugh", .52, .42, 1.2), (38, "rip", .42, .5, 1.), (41, "white", .48, .42, 1.5), (45, "hands", .345, .5, 1.))
SLOW = {"hands": .5, "s_top": .68}                                                                     # held before he blinks; a shot shorter than its place
slide = lambda x, a, t, k: x + a * np.exp(-max(k, 0) / t)                                             # a word comes to rest from the right
WHERE = 240                                                                                            # the reel's layout sits in the middle of the wide frame, at its own size


@lru_cache(None)
def arrow():
    """The reel's hand-drawn arrow, from the card up to the word: drawn four times larger, then brought down."""
    k = 4; o = np.float32([880, 620]); P = lambda *q: (np.float32(q) - o) * k; p0, p1, p2, p3 = P((893, 721.5), (930, 717), (958, 690), (985.5, 651)); t = np.linspace(0, 1, 160)[:, None]
    c = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3; v = np.gradient(c, axis=0); v /= np.linalg.norm(v, axis=1, keepdims=True); e = np.stack([-v[:, 1], v[:, 0]], 1) * 4.9 * k; m = np.zeros((130 * k, 140 * k), np.uint8)
    cv2.fillPoly(m, [np.int32(np.concatenate([c + e, (c - e)[::-1]]) * 16)], 255, cv2.LINE_AA, 4); cv2.fillPoly(m, [np.int32(P((998.5, 632), (971.5, 647.5), (980.5, 651), (992, 659.5), (997.5, 663.5)) * 16)], 255, cv2.LINE_AA, 4)
    m = cv2.resize(m, (140, 130), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; a = np.zeros((H, W), np.float32); a[620:750, 880 + WHERE:1020 + WHERE] = m; return a


def card1(g):
    n = g * .8; base = ground(g, BG[0], BG[1], BG[2], 2.6, .48); f0, name, fx, fy, z = [f for f in FACES if f[0] <= g][-1]; pic = clip(name, (g - f0) * SLOW.get(name, 1))
    def draw(n):
        d = base.copy(); w, h = tab(n, CW), tab(n, CH); w = w + 480 * max(w - 402, 0) / 1014; q = clamp((1640 - w) / 900); card(d, cover(pic, w, h, .5 + (fx - .5) * q, .5 + (fy - .5) * q, 1 + (z - 1) * q), w, h, tab(n, CX), tab(n, CY)); return d
    d = shutter(draw, n, 1.25, 17 if n < 12.5 else 1); T = lambda s, z, gr, tr=0.: word(s, REG, z, tr, gr)
    put(d, ink(T("This is", 52.9, .016), WHERE + slide(489, 26, 12, n) - 6, 561, 1., "r"))
    w = T("THE", 76, .016); x = WHERE + slide(925, 31, 10.5, (g - 14) * .8)
    if g in (14, 15): bar(d, w, x, 522, WHITE)
    elif g >= 16: put(d, ink(w, x, 522))
    w = T("MOST", 80.4, .010); x = WHERE + slide(922, 28, 8, (g - 18) * .8)
    if g == 18: bar(d, w, x, 610, WHITE)
    elif g >= 20: put(d, ink(w, x, 610))
    if g in (18, 20) or g >= 22: put(d, arrow())
    a, b = T("HATED", 152.3, .008, -.01), T("MAN", 152.3, .008, -.01); gap = 38; x = 960 - (a[3] + gap + b[3]) / 2 - 4 + 18 * np.exp(-max(g - 30, 0) * .8 / 7)
    if g == 30 or g >= 33: put(d, ink(a, x, 975), YELLOW)
    elif g == 32: bar(d, a, x, 975, YELLOW)
    x += a[3] + gap + 18 * np.exp(-max(g - 44, 0) * .8 / 5)
    if g == 44: bar(d, b, x, 975, YELLOW)
    elif g >= 45: put(d, ink(b, x, 975), YELLOW)
    return d, None, (1.28,)                                                                             # "HATED MAN" is 1.28 times as wide as "MILLIONS"


# ---------------------------------------------------------------- one word on the dark
def dark(g, text=None, size=75., face=REG, tr=-.01, gr=.012, y=0.):
    d = np.zeros((H, W, 3), np.float32); m = np.zeros((H, W), np.float32)
    if text: m = ink(word(text, face, 120, tr, gr), 960, 540 + y, size / 120, "c"); put(d, m)
    return d, m, WIDE


AND = {93: .755, 95: .827, 96: .87, 97: .906, 98: .928, 99: .942, 100: .957, 103: 1.}
in_the = lambda g: dark(g, "in the" if 55 <= g <= 58 else None, 75, y=20)
one_a = lambda g: dark(g, "a" if g >= 121 else None, 96 * tab(93 + (g - 121) * .8, AND), BOLD, -.03, 0., 21)


# ---------------------------------------------------------------- "music [card] industry": it stands for a breath, swells in the reel's eleven frames and is gone
GW = {53: 490, 54: 487, 55: 485, 56: 481, 57: 479, 58: 478, 59.6: 477, 60: 482, 61: 505, 62: 537, 63: 559, 64: 575, 65: 585, 66: 595, 67: 604, 68: 610, 69: 616, 70: 623, 71: 628, 75: 640, 80: 648}
GH = {53: 650, 54: 648, 55: 646, 56: 642, 57: 640, 58: 638, 59.6: 637, 60: 644, 61: 677, 62: 722, 63: 748, 64: 767, 65: 782, 66: 796, 67: 806, 68: 816, 69: 823, 70: 832, 71: 838, 75: 852, 80: 861}


def card2(g):
    n = 53 + (g - 60) * 7 / 13 if g < 73 else 60 + (g - 73) * .8; base = ground(g, BG[3], BG[4], BG[5]); pic = clip("suit", g - 60)
    def draw(n): d = base.copy(); w, h = tab(n, GW), tab(n, GH); card(d, cover(pic, w, h, .505, .60, 1.22), w, h, 960, 539.5); return d
    d = shutter(draw, n, 1.25, 9 if 59.5 < n < 66 else 1)
    if g != 61: put(d, ink(word("music", REG, 54.7, 0., .016), WHERE + tab(n, {53: 405, 55: 404, 62: 402, 64: 399, 66: 397, 69: 395, 71: 394, 80: 391}), 560, 1., "r"))
    w = word("industry", REG, 54.7, 0., .016); x = WHERE + slide(1054, 24, 9, n - 60)
    if g in (72, 73): bar(d, w, x, 560, WHITE)
    elif g >= 75: put(d, ink(w, x, 560))
    return d, None, (1.,)


# ---------------------------------------------------------------- "Kanye West" over his channel, running up: everything on it is from the last years
K = 1.18; TW, TH, PX, PY = (round(v * K) for v in (458, 258, 479, 403))                                  # a little larger than the reel's, whose frame is narrower: three wide columns fill the picture in both
WALL = ((13, 1, 2, 22, 29), (0, 3, 4, 8, 28), (15, 11, 5, 7, 21), (19, 16, 6, 0, 12), (9, 20, 26, 23, 24), (31, 14, 17, 30, 25), (33, 18, 10, 32, 34), (27, 22, 13, 1, 2))
NAMES = ("Ye On The Download|The Download", "Kanye West Uncut|Fast Company", "Ye: I Feel Free|X17", "Ye Returns To Drink Champs|REVOLT", "Inside The Yeezy Design Process|Forbes", "Kanye West On Joe Rogan|JRE", "Ye Live In Madrid|2026", "Ye: The 2022 Interview|Drink Champs", "Kanye West On Design|Fast Company", "Ye Live In Jakarta|2026",
         "Ye Can't Stop Laughing|The Download", "Inside The Yeezy Office|X17", "Kanye West Explains Yeezy|Forbes", "Ye Live In Mexico City|2026", "R.I.P. To The Old Me|Drink Champs", "The Parking Lot Of Yeezys|Forbes", "Kanye West Laughs It Off|Fast Company", "Ye Live|2026", "The Full Interview|The Download", "Ye On The Collabs|X17",
         "Kanye West In The Sun|Forbes", "Ye On Top Of The World|2026", "Ye Says It All|Drink Champs", "Kanye West Shows His Phone|Fast Company", "Ye Picks The Clothes|X17", "Ye Live In Madrid|2026", "What Ye Really Thinks|The Download", "Kanye West At Home|Forbes", "Ye Live In Jakarta|2026", "Ye Goes Off|Drink Champs",
         "Kanye West: This Is Me|Fast Company", "Ten Thousand Yeezys|Forbes", "Ye Answers Everything|X17", "Ye Live In Mexico City|2026", "Ye On His Next Album|The Download")


@lru_cache(None)
def tile(i):
    x = still("t%02d" % i); w, h = TW * 2, TH * 2; p = cv2.resize(cover(x, w, h, .5, .45), (w, h), interpolation=cv2.INTER_AREA); a = np.zeros((h * 2, w * 2), np.uint8); r = round(28 * K)
    cv2.rectangle(a, (r, 0), (w * 2 - r, h * 2), 255, -1); cv2.rectangle(a, (0, r), (w * 2, h * 2 - r), 255, -1); [cv2.circle(a, c, r, 255, -1) for c in ((r, r), (w * 2 - r, r), (r, h * 2 - r), (w * 2 - r, h * 2 - r))]
    a = cv2.resize(a, (TW, TH), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; return np.dstack([cv2.resize(p, (TW, TH), interpolation=cv2.INTER_AREA) * a, a])


def lines(w, h, draw):
    """Type drawn four times larger on nothing, then brought down: premultiplied, with alpha."""
    s = 4; im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0)); draw(ImageDraw.Draw(im), s); a = np.asarray(im, np.float32); a = np.dstack([a[..., 2::-1] * (a[..., 3:] / 255), a[..., 3] / 255]); return cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)


@lru_cache(None)
def label(i):
    """The lines under a tile: title, channel, three dots."""
    def draw(d, s):
        t, m = NAMES[i].split("|"); f = font("Roboto-Medium.ttf", round(21.5 * K * s)); R, l = [], ""; y = 42 * K
        for v in t.split():
            if l and f.getlength(l + " " + v) > 390 * K * s: R.append(l); l = v
            else: l = (l + " " + v).strip()
        for l in R + [l]: d.text((s, y * s), l, font=f, fill=(241, 241, 241, 255), anchor="ls"); y += 29 * K
        d.text((s, y * s), m, font=font("Roboto-Regular.ttf", round(18 * K * s)), fill=(165, 165, 165, 255), anchor="ls")
        for j in range(3): d.ellipse(((TW - 9) * s, (27 + 7 * j) * s, (TW - 5.4) * s, (30.6 + 7 * j) * s), fill=(235, 235, 235, 255))
    return lines(TW, round(118 * K), draw)


@lru_cache(None)
def top():
    """The head of the page, as in the reel's first frames: a round picture, the name, two lines, a button."""
    d = round(200 * K); f = cv2.resize(cover(still("t03"), 400, 400, .55, .36, 1.7), (d, d), interpolation=cv2.INTER_AREA); m = np.zeros((d * 4, d * 4), np.uint8); cv2.circle(m, (d * 2, d * 2), d * 2, 255, -1); m = cv2.resize(m, (d, d), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    def draw(q, s):
        q.text((0, 62 * s), "Ye", font=font("Roboto-Medium.ttf", 62 * s), fill=(245, 245, 245, 255), anchor="ls"); q.text((0, 112 * s), "@ye  ·  Ye Live  ·  2026", font=font("Roboto-Regular.ttf", 25 * s), fill=(190, 190, 190, 255), anchor="ls")
        q.text((0, 154 * s), "Music, fashion, stadiums", font=font("Roboto-Regular.ttf", 25 * s), fill=(150, 150, 150, 255), anchor="ls"); q.rounded_rectangle((0, 184 * s, 176 * s, 232 * s), 24 * s, fill=(240, 240, 240, 255)); q.text((88 * s, 217 * s), "Subscribe", font=font("Roboto-Medium.ttf", 25 * s), fill=(15, 15, 15, 255), anchor="ms")
    a = lines(760, 240, draw); o = np.zeros((max(d, 240), d + 60 + 760, 4), np.float32); o[:d, :d] = np.dstack([f * m, m]); o[:240, d + 60:] = a; return o


RUN = [0., 146, 124, 105.4, 89.9, 77.6, 66.6, 62.1, 57.8, 53.1, 49.4, 47.1, 44.4, 41.9, 39.7, 37.9, 36.2, 34.7, 33.0]                                     # how far it runs in each of the reel's frames, from 73 on
while len(RUN) < 60: RUN.append(RUN[-1] * .955)
RUN = np.cumsum(RUN) * K


def scroll(g):
    n = (g - 90) * .8; at = lambda n: float(np.interp(n, np.arange(len(RUN)), RUN)); y0 = 742 - at(n); v = at(n + .6) - at(n - .6 if n > .6 else 0); pad = 110; d = np.full((H + 2 * pad, W, 3), 14, np.float32); fl = int(np.floor(y0)); fr = y0 - fl
    def lay(tx, x, ty):
        a, b, e, f = max(ty, 0), min(ty + tx.shape[0], H + 2 * pad), max(x, 0), min(x + tx.shape[1], W)
        if b > a and f > e: q = tx[a - ty:b - ty, e - x:f - x]; s = d[a:b, e:f]; s *= 1 - q[..., 3:]; s += q[..., :3]
    lay(top(), 960 - TW // 2 - PX, fl + pad - round(330 * K))
    for r in range(len(WALL)):
        for c, i in enumerate(WALL[r]): y, x = fl + r * PY + pad, 960 - TW // 2 + (c - 2) * PX; lay(tile(i), x, y); lay(label(i), x, y + TH)
    m = 41; ker = np.zeros(2 * pad + 1, np.float32)
    for i in range(m): p = clamp(pad + fr + v * ((i + .5) / m - .5), 0, 2 * pad - 1.01); j = int(np.floor(p)); ker[j] += (1 - p + j) / m; ker[j + 1] += (p - j) / m
    d = cv2.filter2D(d, -1, ker[::-1].reshape(-1, 1), borderType=cv2.BORDER_REPLICATE)[pad:pad + H].copy(); t = "Kanye West" if g >= 105 else "Kanye" if g >= 92 else None
    if t: put(d, ink(word(t, REG, 100, -.01, .018), 960, 576, 1., "c"))
    return d, np.ones((H, W), np.float32), (1.,)


# ---------------------------------------------------------------- "college / dropout / who": him today, talking with his hands
RAMP = {104: 1.533, 105: 1.295, 106: 1.171, 107: 1.112, 108: 1.077, 109: 1.043, 110: 1.036, 111: 1.031, 112: 1.026, 113: 1.016, 115: 1.010, 118: 1.0, 140: .985}


def shop(g):
    if g >= 140: return clip("trees", g - 140), None, WIDE          # the caption changes two frames before the shot, as in the reel ("guy")
    x = clip("stroll", g - 125); n = 104 + (g - 125) * .8
    def draw(n): s = 1.10 / tab(n, RAMP); return cv2.warpAffine(x, np.float32([[s, 0, 960 - s * 955], [0, s, 60 - 68 * (s - .72) / .38]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)   # smaller than the frame it is mirrored outward, as in the reel
    return shutter(draw, max(n, 104.), 1.25, 19 if n < 109 else 3), None, WIDE


CAPS = ((125, "college"), (138, "dropout"), (151, "who"), (156, None))


# ---------------------------------------------------------------- the wall of nine: words in the middle row, or in the middle
CELL, PITCH, KW = (661, 372), (667, 378), 1.6                                                         # a picture, the step from one to the next, and how much larger than the frame the wall is laid out
ZOOM1 = {134: 1.86, 135: 1.85, 136: 1.838, 137: 1.819, 138: 1.793, 139: 1.75, 140: 1.692, 141: 1.62, 142: 1.55, 143: 1.48, 144: 1.41, 145: 1.359, 146: 1.311, 147: 1.27, 148: 1.237, 149: 1.207, 150: 1.181, 151: 1.161, 152: 1.141, 153: 1.122, 154: 1.107, 155: 1.093,
         156: 1.081, 157: 1.069, 158: 1.059, 159: 1.05, 160: 1.043, 161: 1.035, 162: 1.029, 163: 1.022, 164: 1.0185, 165: 1.015, 166: 1.011, 167: 1.0075, 168: 1.004, 171: 1., 200: .996}
ZOOM2 = {183: 1.06, 184: 1.096, 185: 1.185, 186: 1.252, 187: 1.304, 188: 1.352, 189: 1.385, 190: 1.415, 191: 1.437, 192: 1.463, 193: 1.481, 194: 1.504, 195: 1.519, 196: 1.533, 197: 1.548, 198: 1.563, 199: 1.574, 200: 1.585, 201: 1.593, 202: 1.604, 203: 1.611, 204: 1.622, 205: 1.63, 230: 1.672}
AWAY = {206: 1.672, 207: 1.61, 208: 1.47, 209: 1.315, 210: 1.226, 211: 1.167, 212: 1.126, 213: 1.096, 214: 1.074, 215: 1.059, 216: 1.048, 217: 1.04, 219: 1.037, 230: 1.03}
# what each picture shows from which frame on: (frame, look, clip, the clip it breaks into). Looks: thr black and white, hot over-exposed, light a pale negative, x breaking up, None off
A = {(0, 0): ((156, "hot", "w_rogan"), (158, None), (160, "", "w_rogan"), (193, "x", "w_rogan", "w_spiral"), (195, "", "w_spiral")), (0, 1): ((162, "hot", "w_cap"), (164, "", "w_cap"), (178, "x", "w_cap", "w_dl2"), (179, "", "w_cap"), (181, "light", "w_cap"), (182, "", "w_cap"), (194, "", "w_dl2"), (208, "x", "w_dl2", "w_cap"), (209, "", "w_dl2")),
     (0, 2): ((165, "", "w_grin"), (187, "x", "w_grin", "w_rows"), (189, "", "w_rows")), (1, 1): ((167, "thr", "w_white"), (169, "", "w_white"), (172, "x", "w_white", "w_dc21"), (173, "", "w_white"), (175, "light", "w_white"), (178, "", "w_white"), (191, "", "w_laugh"), (212, "x", "w_laugh", "w_white"), (213, "", "w_laugh"), (216, None), (217, "thr", "w_laugh")),
     (2, 0): ((171, "hot", "w_dl"), (173, "", "w_dl"), (202, "light", "w_dl"), (204, "", "w_dl")), (2, 1): ((173, "hot", "w_sea"), (177, "", "w_sea"), (199, "x", "w_sea", "w_dc21"), (200, "", "w_dc21")), (2, 2): ((177, "hot", "w_close"), (179, "", "w_close"), (190, "x", "w_close", "w_dc21"), (191, "", "w_close"), (205, "light", "w_close"), (207, "", "w_close")),
     (1, 0): ((217, "hot", "m_bokeh"),)}
B = {(0, 0): ((219, "", "m_sky"), (230, "light", "m_sky"), (231, "", "m_sky"), (243, "hot", "f_green"), (244, "", "f_green"), (264, "", "s_pyro"), (284, "x", "s_pyro", "p_hands"), (285, "", "p_hands"), (292, "hot", "p_hands"), (294, None)),
     (0, 1): ((219, "", "m_mic"), (227, "x", "m_mic", "m_bend"), (228, "", "m_mic"), (241, "light", "f_pastel"), (243, "", "f_pastel"), (263, "hot", "s_fire"), (265, "", "s_fire"), (286, "", "p_yellow"), (293, "hot", "p_yellow"), (295, None)),
     (0, 2): ((219, "", "m_gold"), (233, "hot", "m_bend"), (234, "", "m_bend"), (246, "", "f_studio"), (265, "x", "f_studio", "s_laser"), (267, "", "s_laser"), (287, "hot", "p_phones"), (288, "", "p_phones"), (295, "hot", "p_phones"), (297, None)),
     (1, 0): ((219, "", "m_bokeh"), (242, "", "f_white"), (262, "", "s_dome"), (283, "", "p_crowd"), (290, "hot", "p_crowd"), (291, None)),
     (1, 2): ((219, "thr", "m_screen"), (222, "", "m_screen"), (236, "light", "m_screen"), (237, "", "m_screen"), (245, "x", "m_screen", "f_foam"), (247, "", "f_foam"), (266, "", "s_globe"), (286, "x", "s_globe", "p_red"), (287, "", "p_red"), (296, "thr", "p_red")),
     (2, 0): ((219, "", "m_desk"), (248, "", "f_blue"), (267, "", "s_top"), (285, "", "p_light"), (291, "hot", "p_light"), (292, None)),
     (2, 1): ((219, "", "m_mask"), (243, "x", "m_mask", "f_rows"), (244, "", "f_rows"), (261, "", "s_gold"), (288, "light", "p_spot"), (289, "", "p_spot"), (294, "hot", "p_spot"), (295, None)),
     (2, 2): ((219, "", "m_blue"), (225, "x", "m_blue", "m_desk"), (226, "", "m_blue"), (246, "hot", "f_sea"), (247, "", "f_sea"), (268, "", "s_green"), (289, "", "p_sea"), (295, "hot", "p_sea"), (296, None))}


sys.argv, _a = [sys.argv[0], WORK], sys.argv
from prep_v2 import C as CLIPS                                                                            # where he is in each clip, and how far in
sys.argv = _a


def seen(k, s, axis):
    """Which part of a cell of row or column k (0, 1, 2) can be seen when the wall is s times as large: from, to."""
    half, step, size = (960, PITCH[0], CELL[0]) if axis else (540, PITCH[1], CELL[1]); v = (half - (step - size / 2) * s) / (size * s); v = min(max(v, .2), 1.); return ((1 - v, 1.) if k == 0 else (0., v) if k == 2 else (0., 1.))


def aimed(name, i, rc, s):
    """The picture cut so that what matters in it stands in the middle of what can be seen of the cell; where the cell is out of sight the picture may run out (it is mirrored there)."""
    t = clamp(i * SLOW.get(name, 1), 0, count(name) - 1); i = int(t); r = lambda i: cv2.imread("%s/cl/%s/%03d.jpg" % (WORK, name, i)); x = r(i); x = x if t - i < .01 else cv2.addWeighted(x, 1 - t + i, r(i + 1), t - i, 0); h, w = x.shape[:2]; fx, fy, z = CLIPS[name][3:6]
    ch = min(h, w * CELL[1] / CELL[0]) / z; cw = ch * CELL[0] / CELL[1]; o = []
    for k, f, c, full, ax in ((rc[1], fx * w, cw, w, 1), (rc[0], fy * h, ch, h, 0)):
        a, b = seen(k, s, ax); p = f - (a + b) / 2 * c; o.append(int(round(max(min(p, full - b * c), -a * c))))                   # what is seen stays inside the picture
    x0, y0, cw, ch = o[0], o[1], int(cw), int(ch); p = [max(-y0, 0), max(y0 + ch - h, 0), max(-x0, 0), max(x0 + cw - w, 0)]
    if any(p): x = cv2.copyMakeBorder(x, *p, cv2.BORDER_REPLICATE if name in ("m_bokeh", "m_desk", "m_bend") else cv2.BORDER_REFLECT); x0, y0 = x0 + p[2], y0 + p[0]
    x = x[y0:y0 + ch, x0:x0 + cw]; t = (int(CELL[0] * KW), int(CELL[1] * KW)); return grade(cv2.resize(x, t, interpolation=cv2.INTER_AREA if cw > t[0] else cv2.INTER_CUBIC), mids(name), name)


def look(P, rc, g, zoom, end):
    s = [v for v in P.get(rc, ()) if v[0] <= g]
    if not s or s[-1][1] is None: return None
    v = s[-1]; U = P[rc]; own = [k for k, u in enumerate(U) if len(u) > 2 and u[2] == v[2]]; first = U[own[0]][0]; last = U[own[-1] + 1][0] if own[-1] + 1 < len(U) else end; z = zoom(first + .6 * (last - first)); x = aimed(v[2], g - first, rc, z)
    return {"": lambda: x, "thr": lambda: thr(x), "hot": lambda: hot(x), "light": lambda: light(x), "x": lambda: broken(x, aimed(v[3], 5, rc, z), g * 7 + rc[0] * 3 + rc[1])}[v[1]]()


def nine(g, P, n, zoom, words, blurry, at, end):
    """P the pictures' plan; words: (text, face, size, tracking, x, base line, anchor) in the wall's own pixels around the middle of the frame; at: the wall's size in a frame of ours; end: the scene's last frame."""
    bw, bh = int((3 * PITCH[0] + 40) * KW), int((3 * PITCH[1] + 40) * KW); w = np.zeros((bh, bw, 4), np.float32); w[..., :3] = 0; cw, ch = int(CELL[0] * KW), int(CELL[1] * KW)
    for rc in P:
        x = look(P, rc, g, at, end)
        if x is not None: y0, x0 = round(bh / 2 + ((rc[0] - 1) * PITCH[1] - CELL[1] / 2) * KW), round(bw / 2 + ((rc[1] - 1) * PITCH[0] - CELL[0] / 2) * KW); w[y0:y0 + ch, x0:x0 + cw, :3] = x; w[y0:y0 + ch, x0:x0 + cw, 3] = 1
    def view(a, n): s = zoom(n) / KW; return cv2.warpAffine(a, np.float32([[s, 0, 960 - s * bw / 2], [0, s, 540 - s * bh / 2]]), (W, H), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR)
    def draw(n):
        d = view(w, n); s = zoom(n); m = np.zeros((H, W), np.float32)
        for t, f, z, tr, x, y, an in words: m = np.maximum(m, ink(word(t, f, z * 2, tr), 960 + s * x, 540 + s * y, s / 2, an))
        return np.dstack([d, m])
    d = shutter(draw, n, 1., blurry); return d[..., :3].copy(), d[..., 3], None, d[..., 4].copy()


def empire(g):
    n = 143 + (g - 167) * .8; T = []; near = lambda f: 13 * np.exp(-(g - f) * .8 / 5)
    if 157 <= g <= 166: T.append(("built" if g < 162 else "a", BOLD, 56, -.01, 0, 2, "c"))
    if 167 <= g < 218: a = word("$2", BOLD, 114, -.055)[3] / 2; T.append(("$2", BOLD, 57, -.055, -642, 21, "l"))
    if 181 <= g < 218: T.append(("billion", BOLD, 57, -.055, -642 + a + 11 + near(181), 21, "l"))
    if 202 <= g < 218: T.append(("empire", BOLD, 57, -.055, 402 + near(202), 21, "l"))
    return nine(g, A, n, lambda n: tab(n, ZOOM1), T, 11 if 137 < n < 152 else 3, lambda f: tab(143 + (f - 167) * .8, ZOOM1), 220)


def trades(g):
    n = 183 + (g - 220) * .8 if g < 282 else 207 + (g - 282) * .8; z = (lambda n: tab(n, ZOOM2)) if g < 282 else (lambda n: tab(n, AWAY)); T = []
    for f, t in ((286, "packed"), (264, "stadiums"), (244, "fashion"), (222, "Music")):
        if g >= f: T.append((t, BOLD, 54, -.02, (12 + 30 * np.exp(-(g - f) * .8 / 9)) / z(n), 21, "c")); break
    return nine(g, B, n, z, T, 13 if n < 189 or 206 < n < 213 else 3, lambda f: tab(183 + (f - 220) * .8, ZOOM2) if f < 282 else tab(207 + (f - 282) * .8, AWAY), 298)


# ---------------------------------------------------------------- "worldwide": the globe, the crowd at its feet
BIG = {232: 378, 233: 389, 234: 402, 235: 410, 236: 418, 237: 425, 238: 432, 239: 437, 240: 443, 241: 447, 242: 453, 243: 457, 244: 463, 245: 467, 246: 471, 254: 501}


def world(g):
    z = 107 * tab(232 + (g - 298) * .8, BIG) / 471; d = np.zeros((H, W, 3), np.float32)
    if g >= 301: d = ground(g, "world", 299, .92, 1.6)
    elif g == 299: d = hot(ground(g, "world", 299, 1., 1.))
    w = word("worldwide", BOLD, 120, -.03); y = 540 + .545 * z
    if g == 298: bar(d, w, 960, y, WHITE, "c", z / 120)
    else: put(d, ink(w, 960, y, z / 120, "c"))
    return np.clip(d, 0, 255), None, WIDE


SCENES = ((0, card1), (53, in_the), (60, card2), (90, scroll), (120, one_a), (125, shop), (156, empire), (220, trades), (298, world))
BG = ("bg3", -48, 1., "bg2", 0, 1.)                                                                       # the ground of the two card scenes: clip, the frame it starts on, how much of its light


def frame(g):
    d, a, rx, *ov = [s for f, s in SCENES if f <= g][-1](g); d = lens(np.clip(d, 0, 255), rx)
    if ov: put(d, ov[0]); a = np.maximum(a, ov[0])
    if g in F1: d = flash1(d)
    elif g in F2: d = flash2(d, a)
    caption(d, ([t for f, t in CAPS if f <= g] or [None])[-1], g in F1 | F2)
    cv2.imwrite("%s/%04d.png" % (OUT, g), np.clip(grain(d, 4000 + g) + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2]); return g


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); R = range(RNG[0], RNG[1] + 1, *RNG[2:]); BG = os.environ["BG"].split(",") if "BG" in os.environ else BG; BG = [float(v) if i % 3 == 2 else int(v) if i % 3 else v for i, v in enumerate(BG)]
    with Pool(4) as p:
        for f in p.imap_unordered(frame, R, 1): print(f, end=" ", flush=True)
