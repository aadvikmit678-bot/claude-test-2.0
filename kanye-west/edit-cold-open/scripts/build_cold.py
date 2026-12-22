"""The cold open: his speech before "From rapping ...", 396 frames at 30 fps, 1920x1080, 13.2 s.
usage: python3 build_cold.py WORK OUT_DIR [first last [step]]     WORK comes from prep_cold.py; writes OUT_DIR/%04d.png
Only the user's speech clip is on screen, above its burned-in captions. The lettering is the user's own 20 s clip (kanye-west-v6): thin Helvetica for the small words, Helvetica
bold italic for the stressed ones, a heavy serif for the big ones, Inter with a glow; its white blooms, grid and blocks, negative frames, paper page, four panels, highlighted word,
black cut-out; and its picture: teal grade, colour fringes towards the edges, a 6.03 px dot mesh at 45 degrees (5.06 px at 30 in the second half), letters clean above it.
  0 "If you had the / opportunity" behind him · 42 "to play this / game of" · 71 "life" on the grid · 87 "you need to / appreciate" · 121 "every": four moments at once · 130 "moment" held while pages change
145 "a lot of / people" · 164 "don't" on paper · 170 a wall of "appreciate" behind him · 184 "their / moment" · 200 "until it's / past", which whips away · 237 "Everybody" over three cuts
254 "want to / know" · 273 "what I would / do" · 299 on black: "if I", "didn't", "win" · 338 his silence · 361 "I guess we'll / never", the trophy going up · 383 "know", alone on black · 394 black, for "From" to start on"""
import os, sys
from functools import lru_cache
from multiprocessing import Pool
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
WORK, OUT = sys.argv[1:3]
RNG = [int(x) for x in sys.argv[3:6]] or [0, 395]
W, H, N, ROWS = 1920, 1080, 396, 972
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/fonts/")
THIN, ITAL, HEAVY, SERIF, GLOW, BIG, PLAIN, MONO = "NimbusSans-Regular.otf", "NimbusSans-BoldItalic.otf", "Wittgenstein-Black.ttf", "Wittgenstein-Medium.ttf", "InterDisplay-SemiBold.otf", "InterDisplay-Bold.otf", "InterDisplay-Regular.otf", "RedHatMono-Bold.ttf"
WARM, PURE, INK = np.float32([241, 246, 249]), np.float32([246, 251, 252]), np.float32([14, 13, 13])
# where each piece of the speech starts in the film and in the clip: only the silences between his lines are cut
CUT = ((0, 3), (42, 64), (87, 152), (145, 258), (200, 325), (237, 389), (273, 437), (299, 475), (338, 586))
sf = lambda f: next(s + f - a for a, s in CUT[::-1] if a <= f)
clamp = lambda x, a=0., b=1.: min(max(x, a), b)
ease = lambda x: 1 - (1 - clamp(x)) ** 3
smooth = lambda x: clamp(x) ** 2 * (3 - 2 * clamp(x))


# ---------------------------------------------------------------- the picture
@lru_cache(12)
def speech(n): return cv2.bilateralFilter(cv2.imread("%s/src/%04d.jpg" % (WORK, n))[:ROWS], 7, 26, 3).astype(np.float32)


def grade(x):
    """The clip's stage is a hard blue and his suit is pure white: towards the teal, softer whites of the user's own Grammy shot, so that white letters read on the suit."""
    x = x / 255; b, g, r = cv2.split(x); w = np.clip((b - r) * 1.6, 0, 1); g = g + w * .30 * (b - g); b = b * (1 - .18 * w); r = r + .02 * w; x = cv2.merge([b, g, r]); l = (x @ np.float32([.114, .587, .299]))[..., None]
    x = l + (x - l) * .92; return np.clip(x / (1 + .70 * np.maximum(l, 0) ** 2.6) * 255, 0, 255)


def cam(n, x0, y0, k, dx=0., w=W, h=H):
    """The speech clip from (x0, y0), enlarged k times: his picture and his outline."""
    M = np.float32([[k, 0, -x0 * k + dx], [0, k, -y0 * k]]); p = cv2.warpAffine(speech(n), M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
    a = cv2.warpAffine(cv2.imread("%s/matte/%04d.png" % (WORK, n), 0), M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
    p = p + .45 * (p - cv2.GaussianBlur(p, (0, 0), 2.6)); return grade(np.clip(p, 0, 255)), a


@lru_cache(None)
def edge():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x - 960) / 960, (y - 540) / 540); t = np.clip((r - .60) / .62, 0, 1); return (t * t * (3 - 2 * t))[..., None]


def lens(p):
    """Sharp in the middle; towards the edges soft, with red and blue pulled apart."""
    q = p.copy()
    for c, s in ((2, 1.0062), (0, .9938)): q[..., c] = cv2.warpAffine(p[..., c], np.float32([[s, 0, 960 * (1 - s)], [0, s, 540 * (1 - s)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return p + (cv2.GaussianBlur(q, (0, 0), 4.2) - p) * edge()


@lru_cache(None)
def dots(pitch, deg, amp):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); t = np.radians(deg); u, v = x * np.cos(t) + y * np.sin(t), y * np.cos(t) - x * np.sin(t); k = 2 * np.pi / pitch; return (1 + amp * (np.cos(k * u) + np.cos(k * v)))[..., None].astype(np.float32)


@lru_cache(None)
def specks(): g = np.random.default_rng(7).normal(0, 1, (H + 128, W + 128)).astype(np.float32); return cv2.GaussianBlur(g, (0, 0), .7) * 2.1


def film(p, f, second=False, grain=4.2):
    """The mesh and the grain over a finished picture, before its letters."""
    j = f // 2; y, x = (j * 53) % 128, (j * 89) % 128; return p * (dots(5.06, 30, .038) if second else dots(6.03, 45, .035)) + specks()[y:y + H, x:x + W, None] * grain


# ---------------------------------------------------------------- letters
@lru_cache(200)
def run(text, font, size, tr):
    """A word at twice its size: mask, padding, baseline, width (in film pixels)."""
    f = ImageFont.truetype(FD + font, int(round(size * 2))); P = int(size * .5); xs, x = [], 0.
    for i, c in enumerate(text): xs.append(x); x += (f.getlength(text[i:i + 2]) - f.getlength(text[i + 1:i + 2])) + tr * size * 2
    a, d = f.getmetrics(); im = Image.new("L", (int(x) + 2 * P, a + d + 2 * P), 0); g = ImageDraw.Draw(im)
    for c, q in zip(text, xs): one = Image.new("L", im.size, 0); ImageDraw.Draw(one).text((P + q, P), c, font=f, fill=255); im.paste(255, (0, 0), one)
    return np.asarray(im, np.float32) / 255, P, P + a, (x - tr * size * 2) / 2


width = lambda text, font, size, tr=-.05: run(text, font, size, tr)[3]
fit = lambda text, font, w, tr=-.05: w / width(text, font, 100, tr) * 100


def word(text, font, size, x, y, tr=-.05, at="l", sc=1., w=W, h=H):
    """A word on its baseline y, from x (at: l, c, r), scaled about its own middle."""
    m, p, base, wd = run(text, font, size, tr); x -= {"l": 0, "c": wd / 2, "r": wd}[at]; cx, cy, s = x + wd / 2, y - size * .34, sc / 2
    return cv2.warpAffine(m, np.float32([[s, 0, cx + (x - cx) * sc - p * s], [0, s, cy + (y - cy) * sc - base * s]]), (w, h), flags=cv2.INTER_AREA if sc < 1.6 else cv2.INTER_LINEAR)


def soft(m, s):
    if s < 5: return cv2.GaussianBlur(m, (0, 0), s)
    q = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / 4), (W, H), interpolation=cv2.INTER_LINEAR)


over = lambda p, m, col=WARM, a=1.: p + (col - p) * (m * a)[..., None]
light = lambda p, g: 255 - (255 - p) * (1 - np.clip(g, 0, 1))[..., None]
shade = lambda p, m, a=.45, s=11: p * (1 - a * np.roll(soft(m, s), 4, 0))[..., None]
fat = lambda m, d, s, g: np.clip(soft(cv2.dilate(m, cv2.getStructuringElement(2, (2 * d + 1, 2 * d + 1))), s) * g, 0, 1)
drag = lambda m, v: m if abs(v) < 2 else cv2.blur(m, (int(abs(v)) | 1, 1))


def plain(p, m, t, col=WARM):
    """The small words: half there on their first frame, then there."""
    return over(shade(p, m), m, col, .55 if t < 1 else 1.)


def bloom(p, m, t, col=WARM):
    """The stressed words of the first half: they come in swollen with light and are sharp after five frames."""
    if t < 2: return over(light(p, soft(m, 26) * 1.0 + soft(m, 9) * .55), fat(m, 3, 3.2, 1.35), col)
    if t < 4: return over(light(shade(p, m, .3), soft(m, 20) * .55), np.maximum(m, soft(m, 3) * .8), col)
    return over(light(shade(p, m), soft(m, 16) * .30 * clamp((7 - t) / 3)), m, col)


def glow(p, m, t, a=1., col=PURE):
    """The words of the second half: one frame of pure white shape, then the word with its glow."""
    if t < 1: return over(light(p, soft(m, 42) * 1.5 + soft(m, 18) * 1.0), fat(m, 15, 8, 1.9), PURE)
    b = 1.0 if t < 2 else .62; return over(light(shade(p, m, .25 * a), (soft(m, 34) * .8 + soft(m, 10) * .42) * b * a), soft(m, 1.8) * 1.05 if t < 2 else m, col, a)


settle = lambda t: 1 + .085 * np.exp(-max(t - 1, 0) / 2.4)


def row(p, items, f, size, x, y, at="l", tr=-.055, font=THIN):
    """A line whose words come in one by one, each in its final place."""
    full = " ".join(w for w, _ in items); X = x - {"l": 0, "c": width(full, font, size, tr) / 2, "r": width(full, font, size, tr)}[at]; done = ""
    for w, s in items:
        if f >= s: p = plain(p, word(w, font, size, X + (width(done, font, size, tr) + (tr * size if done else 0)), y, tr), f - s)
        done += w + " "
    return p


# ---------------------------------------------------------------- things his clip is made of
@lru_cache(None)
def lines():
    """The grid: 256 x 180 px, thin white lines that fade out towards their ends."""
    g = np.zeros((H, W), np.float32); y, x = np.arange(H, dtype=np.float32), np.arange(W, dtype=np.float32); fy, fx = np.clip(np.minimum(y - 40, 1040 - y) / 150, 0, 1), np.clip(np.minimum(x - 60, 1860 - x) / 260, 0, 1)
    for i in range(7): g[:, 192 + 256 * i:194 + 256 * i] = np.maximum(g[:, 192 + 256 * i:194 + 256 * i], fy[:, None])
    for j in range(1, 6): g[180 * j:180 * j + 2] = np.maximum(g[180 * j:180 * j + 2], fx[None])
    return g


def block(p, a, x0, y0, x1, y1, col=(255, 255, 255)): p[y0:y1, x0:x1] += (np.float32(col) - p[y0:y1, x0:x1]) * a; return p


@lru_cache(None)
def paper(): g = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 9); return (np.float32([244, 248, 249]) + cv2.resize(g / g.std(), (W, H))[..., None] * 1.7).astype(np.float32)


def flash(p, t, a=(.72, .42, .2, .07)): return p if t >= len(a) else 255 - (255 - np.clip(p * (1 + a[t]), 0, 255)) * (1 - a[t] * .75)


def scene(f, x0, y0, k, behind=None, dx=0., v=0., second=False):
    """A shot of him; `behind` draws on the stage before he is put back in front of it."""
    p, a = cam(sf(f), x0, y0, k, dx)
    if behind: p = np.clip(behind(p), 0, 255) * (1 - a[..., None]) + p * a[..., None]
    if abs(v) > 2: p = cv2.blur(p, (int(abs(v)) | 1, 1))
    return film(lens(p), f, second)


SAID = "if you had the opportunity to play this game of life you need to appreciate every moment a lot of people don't appreciate their moment until it's past everybody want to know what I would do".split()


def pages(f):
    """"moment" stays where it is, marked, while the page under it changes every three frames; the pages are his own speech."""
    i, t = (f - 130) // 3, (f - 130) % 3; font, ink, bg, col = ((SERIF, 14, None, (30, 28, 28)), (PLAIN, 0, (9, 9, 9), (222, 224, 224)), (MONO, 0, (15, 26, 13), (96, 176, 104)), (THIN, 14, None, (30, 28, 28)), (SERIF, 0, (9, 9, 9), (222, 224, 224)))[i]
    p = paper().copy() if bg is None else np.full((H, W, 3), bg, np.float32); size = {MONO: 142}.get(font, 168); X, Y, tr = 640, 602, -.045 if font != MONO else -.03; wd = width("moment", font, size, tr); at = SAID.index("moment"); L = np.zeros((H, W), np.float32)
    L += word(" ".join(SAID[at - 3:at]), font, size, X - size * .24, Y, tr, "r") + word(" ".join(SAID[at + 1:at + 5]), font, size, X + wd + size * .24, Y, tr)
    for j, (a, b) in enumerate(((0, 7), (7, 13), (20, 25), (25, 30), (30, 36))): L += word(" ".join(SAID[a:b]), font, size, 960 + (-150, 130, -60, 170, -90)[(j + i) % 5] - 9 * t, Y + (-2, -1, 1, 2, 3)[j] * 212, tr, "c")
    q = np.abs(np.arange(W, dtype=np.float32) - 960) / 960; r = np.abs(np.arange(H, dtype=np.float32) - 540) / 540; L = np.clip(L, 0, 1) * (np.clip(1.25 - q, 0, 1) ** 1.3)[None] * (np.clip(1.22 - r, 0, 1) ** 1.3)[:, None]
    p = over(p, L, np.float32(col), .82); p = film(p, f, True, 2.6); s = 1 + .05 * np.exp(-(f - 130) / 2.); x0, x1, y0, y1 = X - 26 * s, X + wd + 26 * s, Y - size * .80 * s, Y + size * .27 * s
    p[int(y0):int(y1), int(x0):int(x1)] = (72, 238, 250); return over(p, word("moment", font, size, X, Y, tr), INK)


def four(p, f):
    """"every": the frame fills with four other moments of the speech, each arriving as a white panel."""
    for i, (s, n, x, y, cx) in enumerate(((121, 26, 0, 0, 742), (123, 498, 960, 540, 772), (125, 612, 960, 0, 700), (127, 414, 0, 540, 800))):
        if f == s: p[y:y + 540, x:x + 960] = PURE
        elif f > s: k = 1.03 + .012 * (f - s); q, _ = cam(n + f - s, cx - 480 / k, 62, k, 0, 960, 540); p[y:y + 540, x:x + 960] = film(np.pad(q, ((0, 540), (0, 960), (0, 0))), f, True)[:540, :960]
    return p


def wall(f):
    """Rows of "appreciate" running past behind him, from the middle row outwards."""
    t = f - 170; k = clamp((f - 183) / 3); size, m = 236, np.zeros((H, W), np.float32); wd = width("appreciate", ITAL, size) + 46
    for i in range(-2, 3):
        if t < abs(i): continue
        x = (0 if i % 2 else -wd / 2) + (1 if i % 2 else -1) * (10 * t + 80) - 260; a = (1. if i == 0 else .62) * (1 - .72 * k)
        for j in range(-1, 4): m = np.maximum(m, word("appreciate", ITAL, size, x + j * wd, 505 + i * 226) * a)
    return lambda p: over(light(p * (1 - .30 * smooth(t / 3)), soft(m, 24) * .30 * (1 - k)), m)


# ---------------------------------------------------------------- the film
def draw(f):
    if f < 42:                                                                      # If you had the / opportunity
        k = 1.345 + .055 * smooth(f / 44); t = f - 19; size = fit("opportunity", HEAVY, 1790)

        def big(p):
            if t < 0: return p
            q = lambda u: 1500 * np.exp(-u / 1.75) - 1.6 * u; v = q(t - .5) - q(t + .5) if t else 900; m = drag(word("opportunity", HEAVY, size, 962 + q(t), 520, at="c"), v * .8); return over(light(p, soft(m, 30) * .35 * np.exp(-t / 5)), m)
        p = flash(scene(f, 738 - 960 / k, 34, k, big), f); return row(p, (("If", 5), ("you", 8), ("had", 10), ("the", 17)), f, 96, 118, 190)
    if f < 87:
        k = 1.55 + .07 * smooth((f - 42) / 45); p = scene(f, 0, 30, k); p = flash(p, f - 42, (.55, .2))
        if f < 71:                                                                  # to play this / game of
            p = row(p, (("to", 44), ("play", 48), ("this", 55)), f, 96, 130, 330)
            if f >= 61: p = bloom(p, word("game", ITAL, 240, 114, 578, sc=settle(f - 60)), f - 61)
            if f >= 68: p = plain(p, word("of", THIN, 96, 114 + width("game", ITAL, 240) + 34, 578, -.055), f - 68)
            return p
        t = f - 71; size = fit("life", SERIF, 700, -.045); m = word("life", SERIF, size, 132, 726, -.045); p = over(p, lines(), PURE, .62 * clamp((t + 1) / 3))          # life: blocks run down the grid, the word is first cut out of one, then half there, then there
        if t < 6:
            r = t // 2; y = (180, 360, 720)[r]; p = block(p, .94, 704, y, 1728, y + 180); p = block(p, .5, 448, y, 704, y + 180, (214, 206, 206))
            if r: p = block(p, .30, 1216, y - 180, 1728, y)
        if t < 2: q = p.copy(); block(q, .97, 192, 180, 1216, 900); block(q, .8, 192, 180, 448, 900, (150, 92, 112)); block(q, .62, 448, 180, 704, 900, (60, 52, 56)); z = np.zeros((H, W, 1), np.float32); z[360:720, 192:1216] = 1; return over(p + (q - p) * z, m * z[..., 0], INK)
        if t < 4: return over(p, m, WARM, .5)
        x = np.arange(W, dtype=np.float32); g = np.clip((150 + 560 - x) / 420, 0, 1)[None]; A = lambda dx, dy: cv2.warpAffine(m, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H)); d = 1 + 1.6 * np.exp(-(t - 4) / 2.5)
        p = shade(p, m, .3); p = over(p, A(-9 * d, -5 * d) * g, np.float32([44, 40, 196]), .85); p = over(p, A(7 * d, 7 * d) * g, np.float32([188, 66, 52]), .85); return p + (WARM + (np.float32([208, 250, 214]) - WARM) * (g * .9)[..., None] - p) * m[..., None]
    if f < 130:
        k = 1.41 + .08 * smooth((f - 87) / 40); p = scene(f, 738 - 960 / k, 98, k); p = flash(p, f - 87, (.45, .16))
        if f < 121:                                                                 # you need to / appreciate
            p = row(p, (("you", 89), ("need", 91), ("to", 97)), f, 96, 960, 800, "c"); return bloom(p, word("appreciate", ITAL, 236, 956, 985, at="c", sc=settle(f - 98)), f - 99) if f >= 99 else p
        return glow(four(p, f), word("every", BIG, 270, 960, 622, -.045, "c", settle(f - 121)), f - 121)          # every
    if f < 145: return pages(f)                                                     # moment
    if f < 164:                                                                     # a lot of / people
        g = min(f, 162); k = 1.55 + .05 * smooth((g - 145) / 18); p = scene(g, 1440 - 1920 / k, 32, k, second=True); p = flash(p, f - 145, (.55, .2)); p = row(p, (("a", 147), ("lot", 149), ("of", 153)), g, 96, 1064, 330)
        if g >= 157: p = glow(p, word("people", GLOW, 246, 1052, 588, -.045, sc=settle(g - 157)), g - 157)
        return 255 - np.clip(p, 0, 255) if f == 163 else p
    if f < 170:                                                                     # don't
        t = f - 164; m = word("don't", GLOW, 420, 960, 690, -.05, "c", 1.05 - .05 * ease(t / 6)); return over(paper().copy(), soft(m, 4.5) if t == 0 else m, INK)
    if f < 200:                                                                     # appreciate / their / moment
        k = 1.37 + .07 * smooth((f - 170) / 30); p = scene(f, 752 - 960 / k, 40, k, wall(f), second=True)
        if f >= 184: p = plain(p, word("their", THIN, 92, 960, 818, -.055, "c"), f - 184)
        return bloom(p, word("moment", HEAVY, 246, 960, 1002, at="c", sc=settle(f - 186)), f - 187) if f >= 187 else p
    if f < 237:                                                                     # until it's / past, whipped away
        q = lambda u: 2300 * clamp(u / 10.5) ** 2.7; u = max(f - 226, 0); v = q(u + .5) - q(max(u - .5, 0)) if u else 0; k = 1.54 + .06 * smooth((f - 200) / 30); p = scene(f, 0, 30, k, dx=-q(u), v=v * .85); p = flash(p, f - 200, (.45, .16)); z = -q(u) * 1.25
        if u == 0: p = row(p, (("until", 204), ("it's", 212)), f, 96, 130, 330)
        else: m = drag(word("until it's", THIN, 96, 130 + z, 330, -.055), v * 1.05); p = over(p, m)
        if f >= 218: m = word("past", HEAVY, 432, 112 + z, 690, sc=settle(f - 217)); p = bloom(p, m, f - 218) if u < 3 else over(p, drag(m, v * 1.05))
        return p
    if f < 254:                                                                     # Everybody, over three cuts
        t = f - 237; q = lambda u: 1500 * np.exp(-u / 1.5); v = q(t - .5) - q(t + .5) if t else 700
        p = scene(f, 752 - 960 / 1.36, 64, 1.36, dx=q(t), v=v * .8, second=True) if f < 247 else flash(scene(f, 0, 26, 1.62, second=True), f - 247, (.4, .12))
        s = f - 239
        if s < 0: return p
        z = lambda u: -1700 * np.exp(-u / 1.9) + 1.5 * u; v = z(s + .5) - z(s - .5) if s else 800; m = drag(word("Everybody", BIG, 372, 118 + z(s), 985, -.05), v * .8); return glow(p, m, max(s, 2) if s else 1)
    if f < 273:                                                                     # want to / know
        k = 1.58 + .05 * smooth((f - 254) / 19); p = flash(scene(f, 1440 - 1920 / k, 28, k, second=True), f - 254, (.5, .18)); p = row(p, (("want", 254), ("to", 260)), f, 96, 1128, 330)
        return glow(p, word("know", GLOW, 290, 1112, 600, -.045, sc=settle(f - 263)), f - 263) if f >= 263 else p
    if f < 299:                                                                     # what I would / do
        k = 1.53 + .06 * smooth((f - 273) / 26); p = scene(f, 0, 30, k, second=True); p = flash(p, f - 273, (.5, .18)); p = row(p, (("what", 275), ("I", 278), ("would", 283)), f, 96, 130, 330)
        if f in (286, 287): a = cam(sf(f), 0, 30, k)[1]; p = p * (1 - a[..., None]) + PURE * a[..., None]; return 255 - np.clip(p, 0, 255) if f == 287 else p
        return glow(p, word("do", BIG, 500, 106, 770, -.055, sc=settle(f - 288)), f - 288) if f >= 288 else p
    if f < 361:                                                                     # him on black, the blue of the stage taken off his hair and collar: if I / didn't / win, then nothing
        k = 1.54 + .16 * smooth((f - 299) / 75); n = sf(f); hx = 765 if f < 338 else 750; p, a = cam(n, hx - 1290 / k, 30 + 14 * (k - 1.54), k)
        b, g, r = cv2.split(p); w = np.clip((b - r * 1.10) / 55, 0, 1); p = cv2.merge([np.minimum(b, r * 1.10 + 4), np.minimum(g, r * 1.04 + 2), r]) * (1 - .62 * w)[..., None]; p = film(lens(np.clip((p - 5) * 1.06, 0, 255) * a[..., None]), f, True)
        if f < 313: return row_glow(p, (("if", 301), ("I", 306)), f)
        if f < 326: return glow(p, word("didn't", GLOW, 250, 132, 620, -.045, sc=settle(f - 313)), f - 313)
        return glow(p, word("win", BIG, 500, 118, 700, -.055, sc=settle(f - 326) * (1 - .0012 * (f - 326))), f - 326, 1 - smooth((f - 337) / 9)) if f < 346 else p
    if f < 383:                                                                     # I guess we'll / never
        k = 1.335 + .05 * smooth((f - 361) / 24); p = flash(scene(f, clamp(752 - 960 / k, 0, 1440 - 1920 / k), 36, k, second=True), f - 361, (.8, .45, .2, .07))
        p = row(p, (("I", 361), ("guess", 365), ("we'll", 371)), f, 104, 960, 790, "c"); return bloom(p, word("never", ITAL, 290, 954, 985, at="c", sc=settle(f - 373)), f - 374) if f >= 374 else p
    p = film(np.zeros((H, W, 3), np.float32), f, True, 2.6); t = f - 383                # know, alone on black; then black for "From"
    return glow(p, word("know", HEAVY, fit("know", HEAVY, 1560, -.06), 954, 742, -.06, "c", settle(t) * (1 - .004 * t)), t) if t < 11 else p * 0


def row_glow(p, items, f):
    x = 132
    for w, s in items:
        if f >= s: p = glow(p, word(w, GLOW, 250, x, 620, -.045, sc=settle(f - s)), f - s)
        x += width(w, GLOW, 250, -.045) + 62
    return p


def bake(f): cv2.imwrite("%s/%04d.png" % (OUT, f), np.clip(draw(f), 0, 255).round().astype(np.uint8)); return f


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); L = list(range(RNG[0], RNG[1] + 1, RNG[2] if len(RNG) > 2 else 1))
    with Pool(4) as p: n = sum(1 for _ in p.imap_unordered(bake, L, chunksize=2))
    print(n, "frames")
