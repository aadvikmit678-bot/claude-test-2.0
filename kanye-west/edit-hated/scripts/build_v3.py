"""The film's opening, version 3: "This is the most hated man in the music industry. Kanye West. A college dropout who built a $2 billion empire. Music, fashion, stadiums packed worldwide."
324 frames at 30 fps, 1920x1080, over assets/audio/vo-v2.wav.      usage: python3 build_v3.py WORK OUT_DIR [first last [step]]      WORK comes from prep_v3.py; writes OUT_DIR/%04d.png
Style: the first nine seconds of reel DhOLgC5NHF6, read again frame by frame at full size after the user's second complaint. What had been wrong in version 2, and what the reel does:
 - the picture does NOT shrink with its frame: the frame closes in over a picture that stays sharp and nearly keeps its size, and only then eases down (PS, measured with matched points inside the card). No motion blur on it at all.
 - the push-in on the street is open for half a frame, not 1.25; the swell .9, the walls 1.
 - everything far from the middle goes softly out of focus, in a circle: on all scenes here, the user asked for it by name.
What is ours, on the user's word: his concert plays as a video behind the card; no blocks, negatives or burnt pictures, no split flash and no bars ("the glitch effects, the square flash effects"): scenes change through a soft burst of light, words simply come into focus.
   0 "This is THE MOST HATED MAN" over the concert (he sings in front of the phone lights) | 53 "in the", then the card "music industry", over the stadium with its fires | 90 his channel runs up, "Kanye West" | 120 "a college dropout who" | 156 "built a $2 billion empire" | 220 "Music", "fashion", "stadiums", "packed" | 298 "worldwide\""""
import glob, os, sys
from functools import lru_cache
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../lib"))
import cv2
import numpy as np
from reel_look import *
WORK, OUT = sys.argv[1:3]; RNG = [int(x) for x in sys.argv[3:6]] or [0, 323]
LAST, FIRST = {52, 89, 119, 155, 219, 297, 323}, {53, 90, 120, 156, 220, 298}                          # the last frame of a scene and the first of the next: the burst of light lies over both and one more


# ---------------------------------------------------------------- pictures
CALM = {"season": 1.4, "f_him": 1.4, "w_season": 1.4, "dc22": 1.2, "w_dc22": 1.2, "smoke": 1.3}                                              # films which are graded hard already: how far their contrast may be raised
VIVID = {"dc22": .85, "w_dc22": .85, "laugh": 1.06, "rip": 1.06, "trees": 1.12, "mist": 1.06, "down": 1.05}
SLOW = {"m_bokeh": .8, "p_spot": .55, "m_purple": .85, "m_ear": .64, "m_desk": .7, "w_shoes": .86, "s_gold": .68}                                                                   # a shot shorter than its place


def levels(x, top=250.):
    """What a picture's lightness is stretched by: a firm black and a clean white, as in the reel."""
    l = luma(x.astype(np.float32)); a, b = np.percentile(l, 1.2), np.percentile(l, 99.4); a = min(a, 34); return a - 3, max(top / max(b - a, 60), .9) if b > 90 else min(top / max(b - a, 60), 2.2)


def grade(x, v, n): a, k = v; x = np.clip((x.astype(np.float32) - a) * min(k, CALM.get(n, 1.9)), 0, 255); l = luma(x)[..., None]; return np.clip(l + (x - l) * VIVID.get(n, 1.), 0, 255)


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


# ---------------------------------------------------------------- the ground: his concert, playing
@lru_cache(3)
def noise(i): r = np.random.default_rng(900 + i); g = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .75); return g / g.std()


def ground(g, name, first, light, soft=2.6, speed=1., deep=1.4):
    """light: how much of the footage's own light is left. deep: how far its greys go down (its lights stay). soft: out of focus, so that the card and the words lie in front of it."""
    t = (g - first) * speed; i = int(t); u = t - i; r = lambda i: luma(cv2.imread("%s/cl/%s/%03d.jpg" % (WORK, name, int(clamp(i, 0, count(name) - 1)))).astype(np.float32)); l = r(i) if u < .02 else r(i) * (1 - u) + r(i + 1) * u
    l = 255 * (np.clip(blur(l, soft), 0, 255) / 255) ** deep * light; return np.clip(l + noise(g) * (2.2 + l * .035), 0, 255)[..., None] * np.float32([1.012, 1., .985])


# ---------------------------------------------------------------- "This is [picture] THE MOST / HATED MAN"
CW = {0: 1416, 1: 1404, 2: 1370, 3: 1300, 4: 1204, 5: 1100, 6: 990, 7: 869, 8: 735, 9: 633, 10: 534, 11: 465, 12: 416, 13: 408, 16: 402, 20: 398, 24: 394, 28: 390, 33: 386, 43: 379}
CH = {0: 1079, 1: 1066, 2: 1042, 3: 1012, 4: 971, 5: 915, 6: 863, 7: 814, 8: 765, 9: 714, 10: 668, 11: 633, 12: 611, 13: 603, 16: 600, 20: 598, 23: 592, 28: 580, 33: 569, 43: 552}
CY = {0: 540, 5: 542.5, 8: 542.5, 10: 545, 12: 546, 19: 546, 22: 543, 28: 541, 33: 540, 43: 539}; CX = {0: 965, 3: 965, 6: 964, 8: 960, 11: 957, 14: 956, 43: 956}
# the picture itself: how far it has gone down (minus the logarithm of its size) in each of the reel's frames; 1 fills the frame. It hangs back behind its frame, which is what makes the move smooth
PS = {0: 0, 1: 0, 2: .002, 3: .005, 4: .0089, 5: .0149, 6: .0231, 7: .0352, 8: .0542, 9: .0827, 10: .1307, 11: .198, 12: .2641, 13: .3171, 14: .359, 15: .394, 16: .4234, 17: .4482, 18: .4697, 19: .4886, 20: .5051, 21: .5197, 22: .5335, 23: .5456, 24: .5563, 25: .566, 26: .5746, 27: .5827, 28: .5897, 29: .5957, 30: .6017, 33: .6146, 43: .645}
FACES = ((0, "hood"), (4, "smile"), (6, "season"), (10, "kimmel"), (13, "mist"), (16, "sofa"), (19, "dark"), (23, "laugh"), (25, "smoke"), (29, "studio"), (31, "dc22"), (35, "down"), (38, "orange"), (41, "rip"), (45, "shades"))      # the reel's rhythm: a new one every two or three of its frames, light and dark in turn
slide = lambda x, a, t, k: x + a * np.exp(-max(k, 0) / t)                                             # a word comes to rest from the right
WHERE = 240                                                                                            # the reel's layout sits in the middle of the wide frame, at its own size


def window(d, pic, s, w, h, cx, cy, soft=1.8):
    """Picture pic (as large as the frame) at size s, seen through a frame w by h around (cx, cy)."""
    k = 1. if s > .82 else .72; p = pic if k == 1 else cv2.resize(pic, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); q = s / k; y = cv2.warpAffine(p, np.float32([[q, 0, cx - q * p.shape[1] / 2], [0, q, cy - q * p.shape[0] / 2]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = np.zeros((H, W), np.float32); cv2.rectangle(a, (round((cx - w / 2) * 16), round((cy - h / 2) * 16)), (round((cx + w / 2) * 16), round((cy + h / 2) * 16)), 1., -1, cv2.LINE_AA, 4); a = cv2.GaussianBlur(a, (0, 0), soft)[..., None]; return d * (1 - a) + y * a


def come(d, a, k, color=WHITE):
    """Lay a word on; in its first two frames it comes into focus."""
    if k >= 0: put(d, a if k > 1 else blur(a, (5., 1.8)[k]), color, (.75, 1., 1.)[min(k, 2)])


@lru_cache(None)
def arrow():
    """The reel's hand-drawn arrow, from the card up to the word: drawn four times larger, then brought down."""
    k = 4; o = np.float32([880, 620]); P = lambda *q: (np.float32(q) - o) * k; p0, p1, p2, p3 = P((893, 721.5), (930, 717), (958, 690), (985.5, 651)); t = np.linspace(0, 1, 160)[:, None]
    c = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3; v = np.gradient(c, axis=0); v /= np.linalg.norm(v, axis=1, keepdims=True); e = np.stack([-v[:, 1], v[:, 0]], 1) * 4.9 * k; m = np.zeros((130 * k, 140 * k), np.uint8)
    cv2.fillPoly(m, [np.int32(np.concatenate([c + e, (c - e)[::-1]]) * 16)], 255, cv2.LINE_AA, 4); cv2.fillPoly(m, [np.int32(P((998.5, 632), (971.5, 647.5), (980.5, 651), (992, 659.5), (997.5, 663.5)) * 16)], 255, cv2.LINE_AA, 4)
    m = cv2.resize(m, (140, 130), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; a = np.zeros((H, W), np.float32); a[620:750, 880 + WHERE:1020 + WHERE] = m; return a


def card1(g):
    n = g * .8; f0, name = [f for f in FACES if f[0] <= g][-1]; w, h = tab(n, CW), tab(n, CH); d = window(ground(g, "bg", 0, BG[0], BG[1]), clip(name, g - f0), np.exp(-tab(n, PS)), w + 480 * max(w - 402, 0) / 1014, h, tab(n, CX), tab(n, CY)); T = lambda s, z, gr, tr=0.: word(s, REG, z, tr, gr)
    put(d, ink(T("This is", 52.9, .016), WHERE + slide(489, 26, 12, n) - 6, 561, 1., "r"))
    come(d, ink(T("THE", 76, .016), WHERE + slide(925, 31, 10.5, (g - 15) * .8), 522), g - 15); come(d, ink(T("MOST", 80.4, .010), WHERE + slide(922, 28, 8, (g - 19) * .8), 610), g - 19); come(d, arrow(), g - 21)
    a, b = T("HATED", 152.3, .008, -.01), T("MAN", 152.3, .008, -.01); gap = 38; x = 960 - (a[3] + gap + b[3]) / 2 - 4; come(d, ink(a, slide(x, 18, 7, (g - 31) * .8), 975), g - 31, YELLOW); come(d, ink(b, slide(x + a[3] + gap, 18, 6, (g - 45) * .8), 975), g - 45, YELLOW)
    return d, (1.28,)                                                                                  # "HATED MAN" is 1.28 times as wide as "MILLIONS"


# ---------------------------------------------------------------- "in the", then "music [card] industry": over the stadium, which plays on. The card stands for a breath, swells in the reel's eleven frames and is gone
GW = {53: 490, 54: 487, 55: 485, 56: 481, 57: 479, 58: 478, 59.6: 477, 60: 482, 61: 505, 62: 537, 63: 559, 64: 575, 65: 585, 66: 595, 67: 604, 68: 610, 69: 616, 70: 623, 71: 628, 75: 640, 80: 648}
GH = {53: 650, 54: 648, 55: 646, 56: 642, 57: 640, 58: 638, 59.6: 637, 60: 644, 61: 677, 62: 722, 63: 748, 64: 767, 65: 782, 66: 796, 67: 806, 68: 816, 69: 823, 70: 832, 71: 838, 75: 852, 80: 861}


def card2(g):
    base = ground(g, "bg_b", 53, BG[2], BG[3]); n = 53 + (g - 60) * 7 / 13 if g < 73 else 60 + (g - 73) * .8
    if g < 60: come(base, ink(word("in the", REG, 75, -.01, .012), 960, 560, 1., "c"), g - 55); return base, (1.,)
    pic = clip("suit", g - 60)
    def draw(n): d = base.copy(); w, h = tab(n, GW), tab(n, GH); card(d, cover(pic, w, h, .505, .60, 1.22), w, h, 960, 539.5, 1.8); return d
    d = shutter(draw, n, .9, 9 if 59.5 < n < 66 else 1)
    if g < 62: d = base + (blur(d, (9., 3.)[g - 60]) - base) * (.7, 1.)[g - 60]
    come(d, ink(word("music", REG, 54.7, 0., .016), WHERE + tab(n, {53: 405, 55: 404, 62: 402, 64: 399, 66: 397, 69: 395, 71: 394, 80: 391}), 560, 1., "r"), g - 60)
    come(d, ink(word("industry", REG, 54.7, 0., .016), WHERE + slide(1054, 24, 9, n - 60), 560), g - 73); return d, (1.,)


# ---------------------------------------------------------------- "Kanye West" over his channel, running up
K = 1.18; TW, TH, PX, PY = (round(v * K) for v in (458, 258, 479, 403))                                  # a little larger than the reel's, whose frame is narrower: three wide columns fill the picture in both
WALL = ((13, 3, 0, 1, 9), (25, 7, 2, 16, 8), (20, 12, 6, 11, 4), (19, 5, 21, 22, 23), (18, 30, 10, 14, 24), (28, 26, 33, 34, 17), (27, 15, 31, 29, 32), (9, 3, 0, 1, 13))
NAMES = ("The Incredible Story Of Kanye West|Documentary", "Kanye West At Home|2020", "Ye At Fashion Week|2024", "Kanye West On Kimmel|2018", "Ye Live In Madrid|2026", "Ye: The Full Story|Documentary", "Ye: Talking|2024", "Ye Returns To Drink Champs|2022", "Ye And Drake Live|2021", "Ye Live In Jakarta|2026",
         "Yeezy Season One|2015", "Kanye West Answers Everything|2020", "Inside The Yeezy Design Process|Forbes", "Kanye West Live|On Tour", "R.I.P. To The Old Me|Drink Champs", "Ten Thousand Yeezys|Forbes", "Kanye West Uncut|Fast Company", "Ye On Top Of The World|2026", "Ye On The Download|2024", "Ye Walks To His Stage|2026",
         "Ye In The Clouds|2021", "Follow God|2019", "Ye Says It All|Drink Champs", "Ye On Piers Morgan|2022", "Ye: I Feel Free|X17", "Ye Live At Rolling Loud|2024", "Ye Can't Stop Laughing|The Download", "Yeezy 350 Cinder|Sneakers", "Ye Live In Jakarta|2026", "Kanye West Sits Down|Interview",
         "Kanye West: This Is Me|Fast Company", "The Parking Lot Of Yeezys|Forbes", "Yeezus Live|On Tour", "Ye In The Studio|2024", "The First Yeezy Show|2015")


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
    d = round(200 * K); f = cv2.resize(cover(still("t01"), 400, 400, .5, .36, 1.7), (d, d), interpolation=cv2.INTER_AREA); m = np.zeros((d * 4, d * 4), np.uint8); cv2.circle(m, (d * 2, d * 2), d * 2, 255, -1); m = cv2.resize(m, (d, d), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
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
    return d, (1.,)


# ---------------------------------------------------------------- "a college dropout who": he walks through the crowd to his stage, then talks with his hands
RAMP = {104: 1.533, 105: 1.295, 106: 1.171, 107: 1.112, 108: 1.077, 109: 1.043, 110: 1.036, 111: 1.031, 112: 1.026, 113: 1.016, 115: 1.010, 118: 1.0, 140: .985}


def shop(g):
    if g >= 140: return clip("trees", g - 140), WIDE          # the caption changes two frames before the shot, as in the reel ("guy")
    x = clip("stroll", g - 120); n = 104 + (g - 120) * .8
    def draw(n): s = 1.10 / tab(n, RAMP); return cv2.warpAffine(x, np.float32([[s, 0, 960 - s * 955], [0, s, 60 - 68 * (s - .72) / .38]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)   # smaller than the frame it is mirrored outward, as in the reel
    return shutter(draw, max(n, 104.), .5, 13 if n < 110 else 1), WIDE


CAPS = ((122, "a"), (126, "college"), (138, "dropout"), (151, "who"), (156, None))


# ---------------------------------------------------------------- the wall of nine: words in the middle row, or in the middle
CELL, PITCH, KW = (661, 372), (667, 378), 1.6                                                         # a picture, the step from one to the next, and how much larger than the frame the wall is laid out
ZOOM1 = {134: 1.86, 135: 1.85, 136: 1.838, 137: 1.819, 138: 1.793, 139: 1.75, 140: 1.692, 141: 1.62, 142: 1.55, 143: 1.48, 144: 1.41, 145: 1.359, 146: 1.311, 147: 1.27, 148: 1.237, 149: 1.207, 150: 1.181, 151: 1.161, 152: 1.141, 153: 1.122, 154: 1.107, 155: 1.093,
         156: 1.081, 157: 1.069, 158: 1.059, 159: 1.05, 160: 1.043, 161: 1.035, 162: 1.029, 163: 1.022, 164: 1.0185, 165: 1.015, 166: 1.011, 167: 1.0075, 168: 1.004, 171: 1., 200: .996}
ZOOM2 = {183: 1.06, 184: 1.096, 185: 1.185, 186: 1.252, 187: 1.304, 188: 1.352, 189: 1.385, 190: 1.415, 191: 1.437, 192: 1.463, 193: 1.481, 194: 1.504, 195: 1.519, 196: 1.533, 197: 1.548, 198: 1.563, 199: 1.574, 200: 1.585, 201: 1.593, 202: 1.604, 203: 1.611, 204: 1.622, 205: 1.63, 230: 1.672}
AWAY = {206: 1.672, 207: 1.61, 208: 1.47, 209: 1.315, 210: 1.226, 211: 1.167, 212: 1.126, 213: 1.096, 214: 1.074, 215: 1.059, 216: 1.048, 217: 1.04, 219: 1.037, 230: 1.03}
# what each picture shows from which frame on: (frame, clip). A new one is there within three frames, nothing flickers
A = {(0, 0): ((158, "w_kimmel"), (199, "w_down")), (0, 1): ((162, "w_dc22"), (195, "w_gold")), (0, 2): ((165, "w_fc"), (189, "w_piers")), (1, 1): ((167, "w_shades"), (192, "w_season")), (2, 0): ((170, "w_shoes"), (195, "w_sea")), (2, 1): ((173, "w_cinder"), (203, "w_dark")), (2, 2): ((176, "w_sofa"),)}
B = {(0, 0): ((220, "m_arms"), (246, "f_cinder"), (266, "s_pyro"), (288, "p_fans")), (0, 1): ((220, "m_purple"), (244, "f_pastel"), (264, "s_fire"), (286, "p_yellow")), (0, 2): ((220, "m_beam"), (247, "f_him"), (267, "s_stage"), (289, "p_spot")), (1, 0): ((220, "m_bokeh"), (244, "f_white"), (264, "s_dome"), (286, "p_crowd")),
     (1, 2): ((220, "m_mask"), (245, "f_foam"), (265, "s_globe"), (287, "p_red")), (2, 0): ((220, "m_desk"), (247, "f_blue"), (267, "s_beam"), (289, "p_light")), (2, 1): ((220, "m_smoke"), (245, "f_rows"), (265, "s_gold"), (287, "p_phones")), (2, 2): ((220, "m_ear"), (248, "f_models"), (268, "s_wide"), (290, "p_sea"))}


sys.argv, _a = [sys.argv[0], WORK], sys.argv
from prep_v3 import C as CLIPS                                                                            # where he is in each clip, and how far in
sys.argv = _a


def seen(k, s, axis):
    """Which part of a cell of row or column k (0, 1, 2) can be seen when the wall is s times as large: from, to."""
    half, step, size = (960, PITCH[0], CELL[0]) if axis else (540, PITCH[1], CELL[1]); v = (half - (step - size / 2) * s) / (size * s); v = min(max(v, .2), 1.); return ((1 - v, 1.) if k == 0 else (0., v) if k == 2 else (0., 1.))


def aimed(name, i, rc, s):
    """The picture cut so that what matters in it stands in the middle of what can be seen of the cell; where the cell is out of sight the picture may run out (it is mirrored there)."""
    t = clamp(i * SLOW.get(name, 1), 0, count(name) - 1); i = int(t); r = lambda i: cv2.imread("%s/cl/%s/%03d.jpg" % (WORK, name, i)); x = r(i); x = x if t - i < .01 else cv2.addWeighted(x, 1 - t + i, r(i + 1), t - i, 0); h, w = x.shape[:2]; fx, fy, z = CLIPS[name][4:7]
    ch = min(h, w * CELL[1] / CELL[0]) / z; cw = ch * CELL[0] / CELL[1]; o = []
    for k, f, c, full, ax in ((rc[1], fx * w, cw, w, 1), (rc[0], fy * h, ch, h, 0)):
        a, b = seen(k, s, ax); p = f - (a + b) / 2 * c; o.append(int(round(max(min(p, full - b * c), -a * c))))                   # what is seen stays inside the picture
    x0, y0, cw, ch = o[0], o[1], int(cw), int(ch); p = [max(-y0, 0), max(y0 + ch - h, 0), max(-x0, 0), max(x0 + cw - w, 0)]
    if any(p): x = cv2.copyMakeBorder(x, *p, cv2.BORDER_REPLICATE if name in ("m_bokeh", "m_desk", "m_arms", "m_ear") else cv2.BORDER_REFLECT); x0, y0 = x0 + p[2], y0 + p[0]
    x = x[y0:y0 + ch, x0:x0 + cw]; t = (int(CELL[0] * KW), int(CELL[1] * KW)); return grade(cv2.resize(x, t, interpolation=cv2.INTER_AREA if cw > t[0] else cv2.INTER_CUBIC), mids(name), name)


def look(P, rc, g, zoom, start, end):
    U = P[rc]; k = [i for i, u in enumerate(U) if u[0] <= g]
    if not k: return None
    def pic(i): last = U[i + 1][0] if i + 1 < len(U) else end; return aimed(U[i][1], g - U[i][0], rc, zoom(U[i][0] + .6 * (last - U[i][0])))
    k = k[-1]; x = pic(k); t = (g - U[k][0] + 1) / 3
    return x if t >= 1 or U[k][0] == start else x * t + (pic(k - 1) if k else 0) * (1 - t)


def nine(g, P, n, zoom, words, blurry, at, start, end):
    """P the pictures' plan; words: (text, face, size, tracking, x, base line, anchor) in the wall's own pixels around the middle of the frame; at: the wall's size in a frame of ours; start, end: the scene's first frame and the next one's."""
    bw, bh = int((3 * PITCH[0] + 40) * KW), int((3 * PITCH[1] + 40) * KW); w = np.zeros((bh, bw, 3), np.float32); cw, ch = int(CELL[0] * KW), int(CELL[1] * KW)
    for rc in P:
        x = look(P, rc, g, at, start, end)
        if x is not None: y0, x0 = round(bh / 2 + ((rc[0] - 1) * PITCH[1] - CELL[1] / 2) * KW), round(bw / 2 + ((rc[1] - 1) * PITCH[0] - CELL[0] / 2) * KW); w[y0:y0 + ch, x0:x0 + cw] = x
    def draw(n):
        s = zoom(n); m = np.zeros((H, W), np.float32); d = cv2.warpAffine(w, np.float32([[s / KW, 0, 960 - s / KW * bw / 2], [0, s / KW, 540 - s / KW * bh / 2]]), (W, H), flags=cv2.INTER_AREA if s / KW < .6 else cv2.INTER_LINEAR)
        for t, f, z, tr, x, y, an in words: m = np.maximum(m, ink(word(t, f, z * 2, tr), 960 + s * x, 540 + s * y, s / 2, an))
        return np.dstack([d, m])
    d = shutter(draw, n, 1., blurry); return d[..., :3].copy(), "wall", d[..., 3].copy()


def empire(g):
    n = 143 + (g - 167) * .8; T = []; near = lambda f: 13 * np.exp(-(g - f) * .8 / 5)
    if 157 <= g <= 166: T.append(("built" if g < 162 else "a", BOLD, 56, -.01, 0, 2, "c"))
    if g >= 167: a = word("$2", BOLD, 114, -.055)[3] / 2; T.append(("$2", BOLD, 57, -.055, -642, 21, "l"))
    if g >= 181: T.append(("billion", BOLD, 57, -.055, -642 + a + 11 + near(181), 21, "l"))
    if g >= 202: T.append(("empire", BOLD, 57, -.055, 402 + near(202), 21, "l"))
    return nine(g, A, n, lambda n: tab(n, ZOOM1), T, 11 if 137 < n < 152 else 3, lambda f: tab(143 + (f - 167) * .8, ZOOM1), 156, 220)


OUT_AT, OUT_BY = 283, .55                                                                                # the wall opens again on "packed", in a longer breath than the reel's ("not abrupt")
def trades(g):
    n = 183 + (g - 220) * .8 if g < OUT_AT else 206 + (g - OUT_AT) * OUT_BY; z = (lambda n: tab(n, ZOOM2)) if g < OUT_AT else (lambda n: tab(n, AWAY)); T = []
    for f, t in ((287, "packed"), (265, "stadiums"), (245, "fashion"), (224, "Music")):
        if g >= f: T.append((t, BOLD, 54, -.02, (12 + 30 * np.exp(-(g - f) * .8 / 9)) / z(n), 21, "c")); break
    return nine(g, B, n, z, T, 13 if n < 189 or 206 < n < 213 else 3, lambda f: tab(183 + (f - 220) * .8, ZOOM2) if f < OUT_AT else tab(206 + (f - OUT_AT) * OUT_BY, AWAY), 220, 298)


# ---------------------------------------------------------------- "worldwide": on top of the globe, the stadium on fire around him
BIG = {232: 378, 233: 389, 234: 402, 235: 410, 236: 418, 237: 425, 238: 432, 239: 437, 240: 443, 241: 447, 242: 453, 243: 457, 244: 463, 245: 467, 246: 471, 254: 501}


def world(g): z = 107 * tab(232 + (g - 298) * .8, BIG) / 471; w = word("worldwide", BOLD, 120, -.03); return ground(g, "world", 298, BG[4], BG[5], 1., 2.3), WIDE, ink(w, 960, 540 + .545 * z, z / 120, "c")


SCENES = ((0, card1), (53, card2), (90, scroll), (120, shop), (156, empire), (220, trades), (298, world))
BG = (.70, 2.2, .95, 2., 1.15, 1.4)                                                                       # behind the card, behind "music industry", "worldwide": how much of the concert's own light, how soft


def burst(x, s, e): l = (np.clip(blur(x, s), 0, 255) / 255) ** 2.2 * e; return (1 - np.exp(-l * 1.12)) ** (1 / 2.2) * 255 if e > 1.9 else np.clip(l, 0, 1) ** (1 / 2.2) * 255


def frame(g):
    d, rx, *ov = [s for f, s in SCENES if f <= g][-1](g); d = np.clip(d, 0, 255); d = lens(d, WIDE, 6.) if rx == "wall" else lens(d, rx, 10.7 if rx is WIDE else 8.)
    if ov: put(d, ov[0])
    if g in LAST: d = burst(d, 6., 1.7)
    elif g in FIRST: d = burst(d, 20., 4.5)
    elif g - 1 in FIRST: d = burst(d, 6., 1.6)
    caption(d, ([t for f, t in CAPS if f <= g] or [None])[-1], g in LAST or g in FIRST)
    cv2.imwrite("%s/%04d.png" % (OUT, g), np.clip(grain(d, 4000 + g) + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2]); return g


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); R = range(RNG[0], RNG[1] + 1, *RNG[2:]); BG = [float(v) for v in os.environ["BG"].split(",")] if "BG" in os.environ else BG
    with Pool(4) as p:
        for f in p.imap_unordered(frame, R, 1): print(f, end=" ", flush=True)
