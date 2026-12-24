"""The film's opening: "This is the most hated man in the music industry. Kanye West. A college dropout who built a $2 billion empire. Music, fashion, stadiums packed worldwide."
360 frames at 30 fps, 1920x1080; the new voiceover (assets/audio/vo.wav, made by film/cut_vo5.py from vo-new.mp3) starts with frame 0.
usage: python3 build_hated.py WORK OUT_DIR [first last [step]]      WORK comes from prep_faces.py, then prep_hated.py; writes OUT_DIR/%04d.png
Style: the first ten seconds of reel DhOLgC5NHF6, scene for scene: "This [card] LAWYER GIVES MILLIONS" / "of" / "legal [card] advice" / "free" / "and" / "he's the closest guy" / "a real life [wall] Harvey Specter" /
"Because while every other lawyer" / "billboards". Its blue ground is his black-and-white show here, with the reel's own fall of light, out of focus and lightly grained (the user: "so that the front part is the main focus").
   0 the card · 52 "in the" · 60 "music [card] industry" · 98 the wall of thumbnails, "Kanye West" · 144 "a" · 150 "college / dropout / who" · 180 "built a $2 billion [wall] empire" · 258 "Music", "fashion", "stadiums packed" · 333 "worldwide\""""
import glob, os, sys
from functools import lru_cache
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../lib"))
import cv2
import numpy as np
from reel_look import *
import reel_look as L
WORK, OUT = sys.argv[1:3]; RNG = [int(x) for x in sys.argv[3:6]] or [0, 359]
F1, F2 = {1, 52, 59, 97, 143, 179, 190, 257, 359}, {2, 53, 60, 98, 144, 180, 191, 258}                  # the split flash: the old picture's frame, then the new one's


# ---------------------------------------------------------------- pictures
GAMMA = {"hands": 1.22, "lean": 1.22}                                                      # darker, so that the captions stay white on them


def tone(x, n): x = (x / 255) ** GAMMA[n] * 255; l = luma(x)[..., None]; return l + (x - l) * .80


def levels(x, top=250., sat=.95):
    """What a picture's lightness is stretched by: a firm black and a clean white, as in the reel."""
    l = luma(x.astype(np.float32)); a, b = np.percentile(l, 1.2), np.percentile(l, 99.4); a = min(a, 34); return a - 3, max(top / max(b - a, 60), .9) if b > 90 else min(top / max(b - a, 60), 2.2), sat


def grade(x, v): a, k, s = v; x = np.clip((x.astype(np.float32) - a) * min(k, 1.9), 0, 255); l = luma(x)[..., None]; return np.clip(l + (x - l) * s, 0, 255)


@lru_cache(20)
def still(n): x = cv2.imread("%s/st/%s.png" % (WORK, n)); return x.astype(np.float32) if n in FACE else grade(x, levels(x))                    # the portraits come graded


@lru_cache(None)
def count(n): return len(glob.glob("%s/cl/%s/*.jpg" % (WORK, n)))


@lru_cache(None)
def mids(n): return levels(cv2.imread("%s/cl/%s/%03d.jpg" % (WORK, n, count(n) // 2)))


@lru_cache(60)
def clip(n, i): x = grade(cv2.imread("%s/cl/%s/%03d.jpg" % (WORK, n, int(clamp(i, 0, count(n) - 1)))), mids(n)); return tone(x, n) if n in GAMMA else x


# ---------------------------------------------------------------- the ground: his stadium show, black and white
@lru_cache(4)
def _bg(i):
    """His own black and white show, a crowd with its hands up in front of one light (file 26): out of focus, taken down to how far each place is above or below the picture's middle grey."""
    l = luma(cv2.imread("%s/cl/bg/%03d.jpg" % (WORK, int(clamp(i, 0, count("bg") - 1)))).astype(np.float32)); q = np.log(cv2.GaussianBlur(l, (0, 0), 2.6) + 16); a = q - blur(q, 34.); m = cv2.dilate((blur(l, 6.) > 176).astype(np.float32), np.ones((35, 35), np.uint8))
    a = a * (1 - cv2.GaussianBlur(m, (0, 0), 20)); b = blur(l, 110.); n = lambda x, k: (x - x.mean()) / (x.std() + k); return np.clip(.66 * n(a, .02) + .40 * n(b, 6), -1.4, 2.2)            # the crowd by its local contrast; the light only as a glow, without its outline


_R = np.hypot(DX / 960, DY / 540); LIT = np.interp(_R, [0, .55, .65, .75, .85, .95, 1.05, 1.15, 1.25, 1.35, 1.5], [38, 36.5, 35, 32.5, 29.5, 25.5, 20.5, 15.5, 11.5, 9, 8]).astype(np.float32)      # how the reel's blue falls off from its middle, as grey


@lru_cache(2)
def noise(i):
    r = np.random.default_rng(900 + i); g = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .85); return g / g.std()


def ground(g):
    """Lit in the middle, nearly black in the corners, like the reel's; the show is only a faint picture in it, with a fine grain, in slow motion."""
    t = g * .155; i = int(t); q = _bg(i) + (_bg(i + 1) - _bg(i)) * (t - i); l = LIT * (1 + .46 * q); return np.clip(l + noise(g) * (1.0 + l * .045), 0, 255)[..., None] * np.float32([1.01, 1., .99])


# ---------------------------------------------------------------- "This is [card] THE MOST / HATED MAN"
CW = {0: 1416, 1: 1404, 2: 1370, 3: 1300, 4: 1204, 5: 1100, 6: 990, 7: 869, 8: 735, 9: 633, 10: 534, 11: 465, 12: 416, 13: 408, 16: 402, 20: 398, 24: 394, 28: 390, 33: 386, 43: 379}
CH = {0: 1079, 1: 1066, 2: 1042, 3: 1012, 4: 971, 5: 915, 6: 863, 7: 814, 8: 765, 9: 714, 10: 668, 11: 633, 12: 611, 13: 603, 16: 600, 20: 598, 23: 592, 28: 580, 33: 569, 43: 552}
CY = {0: 540, 5: 542.5, 8: 542.5, 10: 545, 12: 546, 19: 546, 22: 543, 28: 541, 33: 540, 43: 539}; CX = {0: 965, 3: 965, 6: 964, 8: 960, 11: 957, 14: 956, 43: 956}
# the portraits (prep_faces.py) and where the face is in them: middle across, middle down, height, as shares of the picture
FACE = {"shades": (.507, .334, .484), "white": (.444, .38, .536), "red": (.425, .408, .485), "grammy": (.488, .438, .434), "hood": (.458, .565, .699), "shutter": (.551, .347, .489), "stern": (.468, .584, .639), "blue": (.554, .505, .494), "smile2": (.479, .362, .541), "tux": (.517, .384, .481),
        "fast": (.487, .376, .455), "blond": (.488, .472, .562), "pablo": (.502, .251, .336), "suit": (.442, .278, .398), "stare": (.481, .442, .598), "grey": (.501, .44, .518), "heart808": (.508, .4, .537), "vma": (.40, .5, 1.)}
# from frame, picture, how much of the card's height the face fills (the reel's: .54 to .86), width of its card, and whether it keeps to the face while the card is still wide
FACES = ((0, "shades", .52, 1.), (4, "white", .60, 1., 1), (6, "red", .68, 1., 1), (10, "grammy", .58, 1., 1), (13, "hood", .70, 1.), (16, "shutter", .49, 1.), (19, "stern", .66, 1.), (23, "blue", .52, .985), (25, "smile2", .56, .955), (29, "tux", .56, .985),
         (31, "heart808", .56, .985), (35, "blond", .58, 1.), (38, "pablo", .54, .965), (41, "fast", .56, .98), (45, "stare", .60, .98))


def frame_on(name, fill):
    """The middle of the crop and its zoom that put the face at 43 % of the card's height, filling that much of it."""
    x, y, h = FACE[name]; z = max(fill / h, 1.); return x, y + (.5 - .43) / z, z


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
    n = g * .8; base = ground(g); _, name, fill, wf, *near = [f for f in FACES if f[0] <= g][-1]; pic = still(name); fx, fy, z = frame_on(name, fill)
    def draw(n):
        d = base.copy(); w, h = tab(n, CW), tab(n, CH); w = (w + 480 * max(w - 402, 0) / 1014) * wf; q = 1. if near else clamp((1500 - w) / 900); card(d, cover(pic, w, h, .5 + (fx - .5) * q, .5 + (fy - .5) * q, 1 + (z - 1) * q), w, h, tab(n, CX), tab(n, CY)); return d
    d = shutter(draw, n, 1., 15 if n < 12.5 else 1); T = lambda s, z, gr, tr=0.: word(s, REG, z, tr, gr)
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
one_a = lambda g: dark(g, "a" if g in (145, 147, 148, 149) else None, 96 * tab(93 + (g - 145) * .8, AND), BOLD, -.03, 0., 21)


# ---------------------------------------------------------------- "music [card] industry"
GW = {53: 490, 54: 487, 55: 485, 56: 481, 57: 479, 58: 478, 59.6: 477, 60: 482, 61: 505, 62: 537, 63: 559, 64: 575, 65: 585, 66: 595, 67: 604, 68: 610, 69: 616, 70: 623, 71: 628, 75: 640, 80: 648}
GH = {53: 650, 54: 648, 55: 646, 56: 642, 57: 640, 58: 638, 59.6: 637, 60: 644, 61: 677, 62: 722, 63: 748, 64: 767, 65: 782, 66: 796, 67: 806, 68: 816, 69: 823, 70: 832, 71: 838, 75: 852, 80: 861}


def card2(g):
    n = 53 + (g - 60) * 7 / 12 if g < 72 else 60 + (g - 72) * .8; base = ground(g); pic, (fx, fy, z) = still("vma"), (.385, .5, 1.)
    def draw(n): d = base.copy(); w, h = tab(n, GW), tab(n, GH); card(d, cover(pic, w, h, fx, fy, z), w, h, 960, 539.5); return d
    d = shutter(draw, n, 1., 7 if 59.5 < n < 66 else 1)
    if g != 61: put(d, ink(word("music", REG, 54.7, 0., .016), WHERE + tab(n, {53: 405, 55: 404, 62: 402, 64: 399, 66: 397, 69: 395, 71: 394, 80: 391}), 560, 1., "r"))
    w = word("industry", REG, 54.7, 0., .016); x = WHERE + slide(1054, 24, 9, n - 60)
    if g in (72, 73): bar(d, w, x, 560, WHITE)
    elif g >= 75: put(d, ink(w, x, 560))
    return d, None, (1.,)


# ---------------------------------------------------------------- "Kanye West" over a wall of what he is known for, running up
TW, TH, PX, PY = 458, 258, 479, 403
WALL = ((9, 1, 6, 33, 20), (15, 0, 21, 3, 16), (25, 12, 7, 24, 5), (2, 17, 23, 26, 22), (30, 4, 27, 11, 8), (31, 19, 28, 13, 10), (14, 34, 32, 29, 18), (20, 8, 17, 0, 6))
NAMES = ("2009 MTV Video Music Awards|MTV", "2005 Grammys Acceptance Speech|Recording Academy", "Otis|JAY-Z And Kanye West", "Runaway Live|MTV", "Yeezus Tour|Live", "Through The Wire|Kanye West", "Kanye West On Sway In The Morning|SiriusXM", "Stronger|Kanye West", "Inside The Yeezy Design Process|Forbes", "Ye Live|2026",
         "Yeezy Season 3|Madison Square Garden", "Yeezy Season 1|The Show", "A Verse On The Porch|Kanye West", "The Interview|Kanye West", "Ye Live In Jakarta|2026", "Kanye West On Hot 97|HOT 97", "I Told You So|The Red Carpet", "The Pink Polo|Kanye West", "At Home|Kanye West", "In The Showroom|X17",
         "Ye Live In Jakarta|2026", "Kanye West At The Innovation Festival|Fast Company", "With John Legend|Kanye West", "The Grammys|Kanye West", "Fashion Week|Kanye West", "Red Carpet|Kanye West", "808s & Heartbreak|Kanye West", "Best Rap Album|The 2005 Grammys", "Ye Live|2026", "Rolling Loud|Live", "Kanye West On Charlie Rose|The Interview", "The College Dropout|Kanye West",
         "Ye Live In Jakarta|2026", "The Parking Lot Of Yeezys|Forbes", "Ye Live|2026")


@lru_cache(None)
def tile(i):
    x = still("t%02d" % i); k = 2; w, h = TW * k, TH * k; p = cv2.resize(cover(x, w, h, .5, .42), (w, h), interpolation=cv2.INTER_AREA); a = np.zeros((h * 2, w * 2), np.uint8); r = 28 * 2 // 2
    cv2.rectangle(a, (r, 0), (w * 2 - r, h * 2), 255, -1); cv2.rectangle(a, (0, r), (w * 2, h * 2 - r), 255, -1); [cv2.circle(a, c, r, 255, -1) for c in ((r, r), (w * 2 - r, r), (r, h * 2 - r), (w * 2 - r, h * 2 - r))]
    a = cv2.resize(a, (TW, TH), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; return np.dstack([cv2.resize(p, (TW, TH), interpolation=cv2.INTER_AREA) * a, a])


@lru_cache(None)
def label(i):
    """The lines under a tile: title, channel, three dots."""
    t, m = NAMES[i].split("|"); s = 4; im = Image.new("RGBA", (TW * s, 118 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font("Roboto-Medium.ttf", round(21.5 * s)); R, l = [], ""
    for v in t.split():
        if l and f.getlength(l + " " + v) > 390 * s: R.append(l); l = v
        else: l = (l + " " + v).strip()
    y = 42
    for l in R + [l]: d.text((s, y * s), l, font=f, fill=(241, 241, 241, 255), anchor="ls"); y += 29
    d.text((s, y * s), m, font=font("Roboto-Regular.ttf", round(18 * s)), fill=(165, 165, 165, 255), anchor="ls")
    for j in range(3): d.ellipse(((TW - 9) * s, (27 + 7 * j) * s, (TW - 5.4) * s, (30.6 + 7 * j) * s), fill=(235, 235, 235, 255))
    a = np.asarray(im, np.float32); a = np.dstack([a[..., 2::-1] * (a[..., 3:] / 255), a[..., 3] / 255]); return cv2.resize(a, (TW, 118), interpolation=cv2.INTER_AREA)


RUN = [0., 146, 124, 105.4, 89.9, 77.6, 66.6, 62.1, 57.8, 53.1, 49.4, 47.1, 44.4, 41.9, 39.7, 37.9, 36.2, 34.7, 33.0]                                     # how far it runs in each of the reel's frames, from 73 on
while len(RUN) < 60: RUN.append(RUN[-1] * .955)
RUN = np.cumsum(RUN)


def scroll(g):
    n = (g - 98) * .8; at = lambda n: float(np.interp(n, np.arange(len(RUN)), RUN)); y0 = 742 - at(n); v = at(n + .5) - at(n - .5 if n > .5 else 0); pad = 90; d = np.full((H + 2 * pad, W, 3), 14, np.float32); fl = int(np.floor(y0)); fr = y0 - fl
    for r in range(-1, len(WALL)):
        for c, i in enumerate(WALL[r % len(WALL)]):
            y, x = fl + r * PY + pad, 731 + (c - 2) * PX
            for tx, ty in ((tile(i), y), (label(i), y + TH)):
                a, b, e, f = max(ty, 0), min(ty + tx.shape[0], H + 2 * pad), max(x, 0), min(x + tx.shape[1], W)
                if b > a and f > e: q = tx[a - ty:b - ty, e - x:f - x]; s = d[a:b, e:f]; s *= 1 - q[..., 3:]; s += q[..., :3]
    m = 31; ker = np.zeros(2 * pad + 1, np.float32)
    for i in range(m): p = clamp(pad + fr + v * ((i + .5) / m - .5), 0, 2 * pad - 1.01); j = int(np.floor(p)); ker[j] += (1 - p + j) / m; ker[j + 1] += (p - j) / m
    d = cv2.filter2D(d, -1, ker[::-1].reshape(-1, 1), borderType=cv2.BORDER_REPLICATE)[pad:pad + H].copy(); t = "Kanye West" if g >= 118 else "Kanye" if g >= 105 else None
    if t: put(d, ink(word(t, REG, 92, -.01, .018), 960, 573, 1., "c"))
    return d, np.ones((H, W), np.float32), (1.,)


# ---------------------------------------------------------------- "college / dropout / who": him in 2004, straight into the lens
RAMP = {104: 1.533, 105: 1.295, 106: 1.171, 107: 1.112, 108: 1.077, 109: 1.043, 110: 1.036, 111: 1.031, 112: 1.026, 113: 1.016, 115: 1.010, 118: 1.0, 140: .985}


def shop(g):
    if g >= 164: return clip("lean", g - 164), None, WIDE          # the caption changes two frames before the shot, as in the reel ("guy")
    x = clip("hands", g - 150); n = 104 + (g - 150) * .8; k = W / x.shape[1]
    def draw(n): s = k / tab(n, RAMP); return cv2.warpAffine(x, np.float32([[s, 0, 960 - s * x.shape[1] / 2], [0, s, 0]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)   # smaller than the frame it is mirrored outward, as in the reel, but never over his head: it hangs from the top
    return shutter(draw, max(n, 104.), 1., 17 if n < 109 else 3), None, WIDE


CAPS = ((150, "college"), (162, "dropout"), (176, "who"), (180, None))


# ---------------------------------------------------------------- the wall of nine: words in the middle row, or in the middle
CELL, PITCH, KW = (661, 372), (667, 378), 1.5                                                         # a picture, the step from one to the next, and how much larger than the frame the wall is laid out
ZOOM1 = {134: 1.86, 135: 1.85, 136: 1.838, 137: 1.819, 138: 1.793, 139: 1.75, 140: 1.692, 141: 1.62, 142: 1.55, 143: 1.48, 144: 1.41, 145: 1.359, 146: 1.311, 147: 1.27, 148: 1.237, 149: 1.207, 150: 1.181, 151: 1.161, 152: 1.141, 153: 1.122, 154: 1.107, 155: 1.093,
         156: 1.081, 157: 1.069, 158: 1.059, 159: 1.05, 160: 1.043, 161: 1.035, 162: 1.029, 163: 1.022, 164: 1.0185, 165: 1.015, 166: 1.011, 167: 1.0075, 168: 1.004, 171: 1., 200: .996}
ZOOM2 = {183: 1.06, 184: 1.096, 185: 1.185, 186: 1.252, 187: 1.304, 188: 1.352, 189: 1.385, 190: 1.415, 191: 1.437, 192: 1.463, 193: 1.481, 194: 1.504, 195: 1.519, 196: 1.533, 197: 1.548, 198: 1.563, 199: 1.574, 200: 1.585, 201: 1.593, 202: 1.604, 203: 1.611, 204: 1.622, 205: 1.63, 230: 1.672}
AWAY = {206: 1.672, 207: 1.61, 208: 1.47, 209: 1.315, 210: 1.226, 211: 1.167, 212: 1.126, 213: 1.096, 214: 1.074, 215: 1.059, 216: 1.048, 217: 1.04, 219: 1.037, 230: 1.03}
# what each picture shows from which frame on: (frame, look, clip, the clip it breaks into). Looks: thr black and white, hot over-exposed, light a pale negative, x breaking up, None off
A = {(0, 0): ((180, "hot", "spiral"), (182, None), (184, "", "spiral"), (217, "x", "spiral", "sea"), (219, "", "sea")), (0, 1): ((186, "hot", "trees"), (188, "", "trees"), (202, "x", "trees", "pine"), (203, "", "trees"), (205, "light", "trees"), (206, "", "trees"), (217, "", "wall10"), (220, "x", "wall10", "trees"), (221, "", "wall10")),
     (0, 2): ((189, "", "car"), (234, "x", "car", "laugh"), (236, "", "laugh")), (1, 1): ((191, "thr", "close"), (193, "", "close"), (196, "x", "close", "smile"), (197, "", "close"), (199, "light", "close"), (202, "", "close"), (217, "", "smile"), (243, "x", "smile", "close"), (244, "", "smile"), (252, None), (254, "thr", "smile")),
     (2, 0): ((195, "hot", "hands10"), (197, "", "hands10"), (238, "light", "hands10"), (240, "", "hands10")), (2, 1): ((197, "hot", "rows"), (201, "", "rows"), (229, "x", "rows", "shoes"), (230, "", "shoes")), (2, 2): ((201, "hot", "desk10"), (203, "", "desk10"), (219, "x", "desk10", "laugh"), (220, "", "desk10"), (222, "light", "desk10"), (224, "", "desk10"), (226, None), (227, "", "desk10")),
     (1, 0): ((255, "hot", "booth"),)}
B = {(0, 0): ((257, "", "keys26"), (283, "hot", "season5"), (284, "", "season5"), (299, "", "wave39"), (322, "hot", "wave39"), (325, None)), (0, 1): ((257, "", "vma"), (265, "x", "vma", "season1"), (267, "", "vma"), (281, "light", "season1"), (283, "", "season1"), (300, "hot", "planet"), (302, "", "planet"), (325, "hot", "planet"), (326, None)),
     (0, 2): ((257, "", "heart"), (286, "", "garden"), (302, "x", "garden", "gold39"), (304, "", "gold39"), (326, "hot", "gold39"), (329, None)), (1, 0): ((257, "", "booth"), (282, "", "knit"), (301, "", "phone39"), (329, "hot", "phone39"), (330, None)), (1, 2): ((257, "hot", "flames"), (260, "", "flames"), (284, "x", "flames", "hoods"), (286, "", "hoods"), (303, "", "arms39"), (334, None)),
     (2, 0): ((257, "", "spot26"), (287, "", "hall"), (304, "", "hands39"), (329, "hot", "hands39"), (331, None)), (2, 1): ((257, "", "robes"), (272, "light", "robes"), (273, "", "robes"), (281, "x", "robes", "bwshow"), (282, "", "bwshow"), (300, "", "fire"), (331, "hot", "fire"), (332, None)), (2, 2): ((257, "", "neon"), (285, "hot", "shoes"), (286, "", "shoes"), (305, "", "globe39"), (331, "hot", "globe39"), (333, None))}


def look(P, rc, g, q=0.):
    s = [v for v in P.get(rc, ()) if v[0] <= g]
    if not s or s[-1][1] is None: return None
    v = s[-1]; first = min(u[0] for u in P[rc] if len(u) > 2 and u[2] == v[2]); x = cv2.resize(clip(v[2], g - first), (int(CELL[0] * KW), int(CELL[1] * KW)), interpolation=cv2.INTER_CUBIC)
    if q: x = cv2.warpAffine(x, np.float32([[1, 0, (1 - rc[1]) * .20 * q * x.shape[1]], [0, 1, (1 - rc[0]) * .22 * q * x.shape[0]]]), (x.shape[1], x.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return {"": lambda: x, "thr": lambda: thr(x), "hot": lambda: hot(x), "light": lambda: light(x), "x": lambda: broken(x, clip(v[3], 5), g * 7 + rc[0] * 3 + rc[1])}[v[1]]()


def nine(g, P, n, zoom, words, blurry, inward=False):
    """P the pictures' plan; words: (text, face, size, tracking, x, base line, anchor) in the wall's own pixels around the middle of the frame."""
    bw, bh = int((3 * PITCH[0] + 40) * KW), int((3 * PITCH[1] + 40) * KW); w = np.zeros((bh, bw, 4), np.float32); w[..., :3] = 0; cw, ch = int(CELL[0] * KW), int(CELL[1] * KW)
    for rc in P:
        x = look(P, rc, g, clamp((zoom(n) - 1.12) / .45) if inward else 0.)
        if x is not None: y0, x0 = round(bh / 2 + ((rc[0] - 1) * PITCH[1] - CELL[1] / 2) * KW), round(bw / 2 + ((rc[1] - 1) * PITCH[0] - CELL[0] / 2) * KW); w[y0:y0 + ch, x0:x0 + cw, :3] = x; w[y0:y0 + ch, x0:x0 + cw, 3] = 1
    def view(a, n): s = zoom(n) / KW; return cv2.warpAffine(a, np.float32([[s, 0, 960 - s * bw / 2], [0, s, 540 - s * bh / 2]]), (W, H), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR)
    def draw(n):
        d = view(w, n); s = zoom(n); m = np.zeros((H, W), np.float32)
        for t, f, z, tr, x, y, an in words: m = np.maximum(m, ink(word(t, f, z * 2, tr), 960 + s * x, 540 + s * y, s / 2, an))
        return np.dstack([d, m])
    d = shutter(draw, n, 1., blurry); return d[..., :3].copy(), d[..., 3], None, d[..., 4].copy()


def empire(g):
    n = 143 + (g - 191) * .8; T = []; near = lambda f: 13 * np.exp(-(g - f) * .8 / 5)
    if 181 <= g <= 190: T.append(("built" if g < 186 else "a", BOLD, 56, -.01, 0, 2, "c"))
    if 191 <= g < 255: a = word("$2", BOLD, 114, -.055)[3] / 2; T.append(("$2", BOLD, 57, -.055, -642, 21, "l"))
    if 205 <= g < 255: T.append(("billion", BOLD, 57, -.055, -642 + a + 11 + near(205), 21, "l"))
    if 226 <= g < 255: T.append(("empire", BOLD, 57, -.055, 402 + near(226), 21, "l"))
    return nine(g, A, n, lambda n: tab(n, ZOOM1), T, 9 if 137 < n < 152 else 3)


def trades(g):
    n = 183 + (g - 258) * .8 if g < 318 else 207 + (g - 318) * .8; z = (lambda n: tab(n, ZOOM2)) if g < 318 else (lambda n: tab(n, AWAY)); T = []
    for f, t in ((322, "packed"), (300, "stadiums"), (281, "fashion"), (259, "Music")):
        if g >= f: T.append((t, BOLD, 54, -.02, (12 + 30 * np.exp(-(g - f) * .8 / 9)) / z(n), 21, "c")); break
    return nine(g, B, n, z, T if g < 333 else [], 11 if n < 189 or 206 < n < 213 else 3, True)


# ---------------------------------------------------------------- "worldwide", over him on top of the globe
BIG = {232: 378, 233: 389, 234: 402, 235: 410, 236: 418, 237: 425, 238: 432, 239: 437, 240: 443, 241: 447, 242: 453, 243: 457, 244: 463, 245: 467, 246: 471, 254: 501}


def world(g):
    z = 107 * tab(232 + (g - 333) * .8, BIG) / 471; d = np.zeros((H, W, 3), np.float32)
    if g >= 336 or g == 334: i = (g - 334) * .75; k = int(i); x = clip("globe", k) * (1 - i + k) + clip("globe", k + 1) * (i - k); l = luma(x); l = hot(np.repeat(l[..., None], 3, 2))[..., 0] if g == 334 else 112 * np.clip(l / 235, 0, 1) ** .9; d = (l + noise(g) * (1.3 + l * .035))[..., None] * np.float32([1.01, 1., .99])
    w = word("worldwide", BOLD, 120, -.03); y = 540 + .545 * z
    if g == 333: bar(d, w, 960, y, WHITE, "c", z / 120)
    else: put(d, ink(w, 960, y, z / 120, "c"))
    return np.clip(d, 0, 255), None, WIDE


SCENES = ((0, card1), (53, in_the), (60, card2), (98, scroll), (144, one_a), (150, shop), (180, empire), (258, trades), (333, world))


def frame(g):
    d, a, rx, *ov = [s for f, s in SCENES if f <= g][-1](g); d = lens(np.clip(d, 0, 255), rx)
    if ov: put(d, ov[0]); a = np.maximum(a, ov[0])
    if g in F1: d = flash1(d)
    elif g in F2: d = flash2(d, a)
    caption(d, ([t for f, t in CAPS if f <= g] or [None])[-1], g in F1 | F2)
    cv2.imwrite("%s/%04d.png" % (OUT, g), np.clip(grain(d, 4000 + g) + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2]); return g


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); R = range(RNG[0], RNG[1] + 1, *RNG[2:])
    with Pool(4) as p:
        for f in p.imap_unordered(frame, R, 1): print(f, end=" ", flush=True)
