"""The picture of "And he does ... anywhere near him": frames 0-495 at 30 fps, 1920x1080, voiceover 47.3333-63.8667 s.
usage: python3 build_gone.py WORK OUT_DIR [first last [step]]     WORK comes from prep_gone.py; writes OUT_DIR/%04d.png
Style: reel DhOLgC5NHF6 from "he managed" (10.29 s) on. Every move is the reel's own, measured frame by frame; `n` counts its frames (24 a second), so n runs .8 for
each of ours. The reel is 1440x1080: heights are kept as they are, places across the frame are stretched by 4/3.
  0  the last three frames of the user's own clip ("Kanye himself"), which still lies over them on the timeline · 3 the flash out of it · 4 grin · 33 four quick rant shots · 77 the tilted wall of interviews, into one of them · 116 the adidas sign rushing back · 127 "to HIM drop" spinning into a card
  184 back to a card, "Within / a week" · 212 "Balenciaga's gone" · 248 the store card, blinks away on "gone" · 274 "$2B" over the shoes · 311 he walks off
  342 "For / 3 years" · 368 the audience · 392 the tombstone · 417 it shrinks onto the wall of brands and blinks away · 456 the water · 473 one red figure"""
import glob, os, sys
from functools import lru_cache
from multiprocessing import Pool
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
WORK, OUT = sys.argv[1:3]
RNG = [int(x) for x in sys.argv[3:6]] or [0, 495]
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/fonts/"); REG, BOLD = "NimbusSans-Regular.otf", "NimbusSans-Bold.otf"
W, H, N = 1920, 1080, 496
clamp = lambda x, a=0., b=1.: min(max(x, a), b)
tab = lambda x, t: float(np.interp(x, list(t), list(t.values())))
WHITE = np.float32([249, 248, 244])                                                # BGR, the reel's title white


# ---------------------------------------------------------------- footage
# how each clip is graded: black point, white point, gamma, colour. The reel's clips are contrasty with deep blacks and a little muted.
GRADE = {"grin": (16, 255, 1.20, .88), "pm": (14, 235, 1.0, .86), "mask": (18, 285, 1.25, .84), "arm": (20, 275, 1.42, .86), "bw": (16, 262, 1.18, 0.), "sign": (10, 250, 1.12, .92),
         "news": (12, 262, 1.10, .92), "silver": (10, 205, .98, .92), "shop": (10, 245, 1.05, .92), "fold": (14, 262, 1.36, .92), "stock": (10, 255, 1.12, .92),
         "field": (22, 262, 1.35, .92), "knit": (8, 262, 1.05, .92), "sole": (8, 225, 1.05, .92), "rows": (14, 235, 1.22, .90), "tread": (4, 215, .92, .9), "white": (24, 262, 1.55, .92),
         "proto": (14, 245, 1.22, .94), "circle": (16, 262, 1.45, .96), "walk": (14, 238, 1.14, .88), "clap": (12, 235, 1.12, .88), "seats": (12, 195, .98, .84), "rip": (20, 252, 1.24, .90),
         "water": (4, 205, .86, 0.), "floor": (50, 204, 1.18, 1.08), "w_pm": (2, 175, .80, .9), "w_split2": (4, 200, .88, .9), "w_dc": (8, 250, 1.05, .94), "b_times": (4, 190, .8, 1.), "b_leaf": (0, 262, 1.1, .8)}


@lru_cache(None)
def count(name): return len(glob.glob("%s/%s/*.jpg" % (WORK, name)))


@lru_cache(None)
def curve(name):
    lo, hi, g, s = GRADE.get(name, (10, 248, 1.06, .95) if name[1] == "_" else (12, 250, 1.1, .9)); x = np.arange(256, dtype=np.float32); return (np.clip((x - lo) / (hi - lo), 0, 1) ** g * 255).astype(np.float32), s


@lru_cache(30)
def clip(name, i, width=0):
    """Frame i of a clip, graded: float32 BGR 0-255."""
    x = cv2.imread("%s/%s/%03d.jpg" % (WORK, name, int(clamp(i, 0, count(name) - 1))))
    if name in CLEAN: x = CLEAN[name](x)
    if width: x = cv2.resize(x, (width, round(width * x.shape[0] / x.shape[1])), interpolation=cv2.INTER_AREA)
    if name == "silver": x = x[:, ::-1]                                             # turned round, so that the title's side of the frame is empty
    lut, s = curve(name); x = lut[x]
    if s != 1: l = (x @ np.float32([.114, .587, .299]))[..., None]; x = np.clip(l + (x - l) * s, 0, 255)
    return x


def unframe(x):
    """The stadium shot has a small white rectangle burned in beside the stands: paint it out."""
    x0, x1, y0, y1 = 980, 1180, 310, 450; r = x[y0:y1, x0:x1]; g = cv2.cvtColor(r, 6).astype(np.float32); d = g - cv2.medianBlur(g.astype(np.uint8), 31)
    m = (d > 16).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); c, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if c < 2: return x
    k = max(range(1, c), key=lambda j: st[j, 2] * st[j, 3] if st[j, 2] < 90 and st[j, 3] < 75 else 0); a, b, w, h = st[k, :4]; M = np.zeros_like(m); M[max(b - 6, 0):b + h + 6, max(a - 6, 0):a + w + 6] = 1
    x = x.copy(); x[y0:y1, x0:x1] = cv2.inpaint(r, M, 7, cv2.INPAINT_TELEA); return (np.clip((x.astype(np.float32) - 40) * (1.0, 1.0, 1.045) + 40, 0, 255)).astype(np.uint8)


# how much light the documentary's soft black frame leaves, measured on the white wall: in from the left, the right, the top, the bottom
RIM = [([0, 8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 88, 96, 104, 112, 120, 136], [.25, .30, .35, .41, .46, .51, .57, .63, .68, .71, .77, .81, .85, .89, .93, .95, 1]),
       ([0, 8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 88, 96, 104, 112, 120, 136], [.325, .38, .435, .49, .55, .61, .665, .715, .765, .81, .86, .9, .93, .965, .98, .995, 1]),
       ([0, 2, 8, 14, 20, 26, 32, 38, 44], [.2, .24, .37, .51, .63, .76, .865, .94, 1]), ([0, 51, 57, 63, 69, 75, 81, 87, 93, 99, 105, 111], [.01, .02, .056, .135, .24, .375, .5, .63, .76, .86, .945, 1])]


@lru_cache(None)
def rim(): a = [np.interp(np.arange(n), *r) for n, r in zip((1920, 1920, 1080, 1080), RIM)]; return (np.maximum(a[2] * a[3][::-1], .3)[:, None] * np.maximum(a[0] * a[1][::-1], .22)[None])[..., None].astype(np.float32)


def unrim(x):
    """The E! News clip sits in a soft black frame: give the light at its rim back. At the very bottom nothing is left, so the last 72 rows mirror the ones above."""
    a = rim(); x = x.astype(np.float32) / a; l = x.mean(2, keepdims=True); x = l + (x - l) * np.clip((a - .35) / .6, 0, 1); x[-72:] = x[-73:-145:-1]; return np.clip(x, 0, 255).astype(np.uint8)


def unbug(x):
    """The BBC mark over the corner of the sign."""
    M = np.zeros(x.shape[:2], np.uint8); M[22:108, :136] = 1; y = cv2.inpaint(x[:260, :260], M[:260, :260], 9, cv2.INPAINT_TELEA); x = x.copy(); x[:260, :260] = y; return x


CLEAN = {"floor": unframe, "news": unrim, "sign": unbug}


# ---------------------------------------------------------------- type
@lru_cache(None)
def font(name, s): return ImageFont.truetype(FONT + name, s)


@lru_cache(None)
def word(text, face, size, track=0., grow=0.):
    """One line of type: coverage 0-1, where its left end and base line sit in that picture, its width. `track` and `grow` (a fatter outline) are shares of the size."""
    k = 8 if size < 80 else 4 if size < 200 else 2; f = font(face, round(size * k)); x, at = 0., []
    for i, c in enumerate(text):
        p = text[i:i + 2]; at.append(x); x += (f.getlength(p) - f.getlength(p[1]) if len(p) == 2 else f.getlength(c)) + track * size * k
    w = x - track * size * k; m = int(.4 * size) * k; im = Image.new("L", (int(np.ceil((w + 2 * m) / k)) * k, int(np.ceil(1.45 * size + 2 * m / k)) * k), 0); d = ImageDraw.Draw(im); base = m + int(1.0 * size) * k
    for c, x in zip(text, at): d.text((m + x, base), c, font=f, fill=255, anchor="ls", stroke_width=round(grow * size * k), stroke_fill=255)
    return cv2.resize(np.asarray(im, np.float32) / 255, (im.width // k, im.height // k), interpolation=cv2.INTER_AREA), m / k, base / k, w / k


def lay(d, wd, x, y, how="dark", op=1., r=0., anchor="c"):
    """A word into d with its base line at y. dark/white: that colour; diff: the reel's own blend, white that turns dark on bright ground. r: degrees, about its own middle."""
    a, ox, oy, w = wd; h, ww = a.shape; x = x - w / 2 if anchor == "c" else x
    if r: M = cv2.getRotationMatrix2D((ox + w / 2, oy - .3645 * HIM), -r, 1.); M[:, 2] += (x - ox, y - oy)
    else: M = np.float32([[1, 0, x - ox], [0, 1, y - oy]])
    c = M @ np.float32([[0, ww, ww, 0], [0, 0, h, h], [1, 1, 1, 1]]); x0, y0 = np.maximum(np.floor(c.min(1)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(c.max(1)).astype(int) + 2, (W, H))
    if x1 <= x0 or y1 <= y0: return
    M = np.float32(M); M[:, 2] -= (x0, y0); t = cv2.warpAffine(a, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)[..., None] * op; s = d[y0:y1, x0:x1]
    s[:] = s * (1 - t) + {"diff": lambda: np.abs(255 - s), "white": lambda: WHITE, "dark": lambda: np.float32([14, 11, 8])}[how]() * t


CAP = lambda s: word(s, REG, 53, -.03, .012)                                          # the small captions
CAPS = [(3, "And he"), (8, "does"), (33, "He goes on"), (44, "an"), (49, "antisemitic"), (65, "rant"), (77, "for"), (80, "weeks"), (100, "and"), (107, "dares"), (116, ""),
        (156, "So they"), (161, "drop him"), (184, ""), (249, "Gap's"), (260, "gone"), (274, "and"), (280, ""), (311, "goes"), (315, "with them"), (342, ""),
        (368, "the industry"), (380, "acts like"), (392, "he's"), (400, "dead"), (418, "No brand"), (433, "wants"), (440, "its"), (444, "logo"), (456, "anywhere"), (464, "near"), (473, "him")]


def caption(d, f):
    """White, as in the reel; letters that stand on something nearly white turn dark (the reel's "joined"). Through the flashes they stay white."""
    s = [c for a, c in CAPS if a <= f]
    if not s or not s[-1]: return
    a, ox, oy, w = CAP(s[-1]); x, y = 960 - w / 2 - ox, 545 - oy; x0, y0 = int(x), int(y); t = cv2.warpAffine(a, np.float32([[1, 0, x - x0], [0, 1, y - y0]]), (a.shape[1] + 1, a.shape[0] + 1), flags=cv2.INTER_LINEAR)[..., None]
    r = d[y0:y0 + t.shape[0], x0:x0 + t.shape[1]]; l = r @ np.float32([.114, .587, .299]); q = np.clip((cv2.GaussianBlur(l, (0, 0), 9) - 172) / 26, 0, 1)[..., None]; m = (l * t[..., 0]).sum() / t.sum(); q = (q if m < 168 else 1.) * (f not in F1 + F2); r[:] = r * (1 - t) + (WHITE * (1 - q) + np.float32([20, 16, 12]) * q) * t


# ---------------------------------------------------------------- the whole-frame looks
yy, xx = np.mgrid[:H, :W].astype(np.float32); DX, DY = xx - (W - 1) / 2, yy - (H - 1) / 2
_r = np.sqrt((DX / 773) ** 2 + (DY / 893) ** 2); _q = np.clip((_r - .69) / .45, 0, 1); SOFT = (_q * _q * (3 - 2 * _q))[..., None]       # where the edge blur sits, measured off the reel
_u, _v = (np.abs(DX) / 960) ** 3, (np.abs(DY) / 540) ** 3; SHADE = ((1 - .2 * _u - .1 * _v - .1 * _u * _v) ** (1 / 2.2))[..., None]    # the reel goes far darker at the sides; kept light: no dark oval
_X, _Y = DX / 960, DY / 540; PAGE = np.stack([sum(c * t for c, t in zip(C, (1, _X ** 2, _Y ** 2, _X ** 2 * _Y ** 2, _X ** 4, _Y ** 4, _X ** 4 * _Y ** 2, _X ** 2 * _Y ** 4, _X ** 6, _Y ** 6))) for C in (
    (243.828, 10.325, 11.733, -63.018, -12.175, -17.861, 25.421, 29.457, -5.216, -.967), (242.415, 18.83, 15.845, -90.9, -35.155, -37.603, 44.571, 44.3, 5.096, 10.884),
    (228.535, 18.655, 18.621, -101.271, -40.371, -50.742, 49.136, 51.57, 6.718, 17.55))], -1).astype(np.float32) / SHADE           # the pale page, fitted to the reel's


def blur(x, s):
    if s < 3: return cv2.GaussianBlur(x, (0, 0), s)
    k = 2 if s < 8 else 4; t = cv2.resize(x, (W // k, H // k), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(t, (0, 0), s / k, borderType=cv2.BORDER_REPLICATE), (W, H), interpolation=cv2.INTER_CUBIC)


def lens(x): return (x + (blur(x, 8.) - x) * SOFT) * SHADE
negative = lambda x: (255 - x) * .97


def flash1(x):
    """First frame of the split flash: the old picture out of focus, its left two thirds as a negative."""
    x = blur(x, 10.); s = 1269; x[:, :s] = negative(x[:, :s]); return x


OVER = np.interp(np.arange(256), [0, 12, 44, 76, 108, 140, 255], [0, 28, 123, 190, 238, 246, 252]).astype(np.float32)


def flash2(x):
    """Second frame: the new picture, further out of focus, all but its left third blown out."""
    x = np.clip(blur(x, 18.), 0, 255); s = 646; x[:, s:] = OVER[x[:, s:].astype(np.uint8)]; return x


F1, F2 = (3, 76, 126, 186, 212, 247, 273, 341, 367, 444, 455), (4, 77, 127, 187, 213, 248, 274, 342, 368, 445, 456)
CUTS = (33, 48, 57, 66, 280, 311, 380, 392, 473)                                      # soft cuts: a frame at 10 px, the next at 18


# ---------------------------------------------------------------- moving things
def over(d, t, M):
    """Texture t (premultiplied, with alpha) through a 3x3 matrix into d, only where it lands."""
    h, w = t.shape[:2]; c = M @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1.]]); c = c[:2] / c[2]; x0, y0 = (max(int(np.floor(v)) - 1, 0) for v in c.min(1)); x1, y1 = (min(int(np.ceil(v)) + 2, m) for v, m in zip(c.max(1), (W, H)))
    if x1 <= x0 or y1 <= y0: return
    M = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]]) @ M; t = cv2.warpPerspective(t, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)); s = d[y0:y1, x0:x1]; s *= 1 - t[..., 3:]; s += t[..., :3]


def card(d, pic, w, h, r=0., cy=540.):
    """A picture w by h pixels, its middle at (960, cy), turned by r degrees."""
    k = min(max(w / pic.shape[1], h / pic.shape[0]), 1.); t = cv2.resize(pic, (max(round(pic.shape[1] * k), 2), max(round(pic.shape[0] * k), 2)), interpolation=cv2.INTER_AREA) if k < .8 else pic
    t = np.dstack([t, np.ones(t.shape[:2], np.float32)]); t = cv2.copyMakeBorder(t, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); th, tw = t.shape[:2]; a = np.radians(r); c, s = np.cos(a), np.sin(a)
    over(d, t, np.array([[c, -s, 960], [s, c, cy], [0, 0, 1]]) @ np.diag([w / (tw - 2), h / (th - 2), 1.]) @ np.array([[1, 0, -tw / 2], [0, 1, -th / 2], [0, 0, 1.]]))


def shutter(draw, n, open_=1., k=15):
    """The average of draw() over the time the shutter is open, in the reel's frames."""
    s = None
    for i in range(k): x = draw(n + open_ * ((i + .5) / k - .5)); s = x if s is None else s + x
    return s / k


RISE = {-1: 150, 0: 113, 1: 90, 3: 64, 5: 48, 7: 38, 11: 20, 21: 2, 30: 0}                   # a side word comes up from below: pixels under its place, reel frames since it appeared


def side(d, wd, x, y, k, op):
    """A word beside the card, k reel frames old: it rises, smeared at first."""
    if k < -.4: return
    m = 9 if k < 6 else 3; o = op * tab(k, {-.4: .18, .4: .3, 1: .9, 3: 1})
    a, ox, oy, w = wd; s = sum(cv2.warpAffine(a, np.float32([[1, 0, 0], [0, 1, tab(k + (i + .5) / m - .5, RISE) - tab(k, RISE) + 60]]), (a.shape[1], a.shape[0] + 120), flags=cv2.INTER_LINEAR) for i in range(m)) / m
    lay(d, (s, ox, oy + 60, w), x, y + tab(k, RISE), "diff", o)


# "to" [HIM] "drop": the word spins while a strip of video opens across it, and the strip becomes the picture
HIM = 185; TO, DROP = 127, 130; F_HIM = 138; NEWS = 148
TURN = {296: 1, 297: 3, 298: 10, 299: 24, 300: 46, 301: 85, 302: 150, 303: 220, 304: 285, 305: 312, 306: 327, 307: 339, 308: 347, 309: 353.5, 310: 358, 311: 360, 400: 360}
STRIP = {304: 0, 305: 16, 306: 26, 307: 44, 308: 73, 309: 117, 310: 140, 310.5: 140}
GROW = {310.5: 300, 311: 362, 312: 514, 313: 714, 314: 830, 315: 910, 316: 967, 317: 1011, 318: 1043, 319: 1066, 320: 1080, 400: 1080}
LIME = [np.interp(np.arange(256), [0, 4, 15, 24, 35, 46, 55, 64, 75, 85, 95, 110, 255], v).astype(np.float32) for v in (
    [4, 10, 19, 29, 39, 39, 53, 88, 97, 118, 126, 125, 125], [20, 45, 138, 184, 220, 247, 253, 253, 252, 251, 254, 255, 255], [8, 28, 104, 143, 171, 182, 194, 206, 211, 211, 213, 218, 218])]


def him(f):
    n0 = {155: 310.4, 156: 311.2}.get(f, 297 + (f - F_HIM) * .8); pic = clip("news", f - NEWS)
    if n0 >= 320.5: return pic
    if f == 156: g = cv2.cvtColor(pic.astype(np.uint8), 6); pic = np.dstack([v[g] for v in LIME])
    page = PAGE.copy(); side(page, word("to", BOLD, 68, -.03), 299, 566, (f - TO) * .8, .8); side(page, word("drop", BOLD, 68, -.03), 1680, 566, (f - DROP) * .8, .8)

    def draw(n):
        d = page.copy()
        if n0 >= 296.5 and n < 310.5:
            lay(d, word("HIM", BOLD, HIM, -.075), 960, 543 + .3645 * HIM, "dark", tab(n0, {296: 0, 297: .36, 298: .92, 299: 1}), tab(n, TURN)); h = tab(n, STRIP)
            if h > 1: y = pic.shape[0]; q = round(1920 * h / 286 / 2) if h < 140 else 470; card(d, pic[max(y // 2 - q, 0):y // 2 + q], 286, h, tab(n, TURN), 543)
        elif n >= 310.5: h = tab(n, GROW); card(d, pic, h * 16 / 9, h, 0, 543 - 3 * clamp((n - 311) / 5))
        return d
    if n0 < 296.5: return page
    return shutter(draw, n0, *((.1, 3) if f in (155, 156) else (1., 25 if n0 < 306 or 311 < n0 < 316 else 13)))


# "Within" [card] "a week": the picture falls back to a card, the card blinks to the next clip and fills the frame again
SHRINK = {380: 1, 381.4: 1, 382: .983, 383: .957, 384: .92, 385: .87, 386: .838, 387: .756, 388: .640, 389: .588, 390: .567, 391: .556, 392: .551, 396.5: .551, 397: .553, 398: .555, 399: .5565, 400: .562, 401: .57,
          402: .58, 403: .594, 404: .61, 405: .657, 406: .71, 407: .885, 408: .945, 409: .98, 410: 1, 500: 1}
WEEK0, SILVER, BAR = 184, 197, 211


def title(d, f):
    t1, t2 = word("Balenciaga's", REG, 107, -.03, .02), word("gone", REG, 137, -.03, .02)
    if f in (BAR, BAR + 1): d[467:554, 263:int(263 + t1[3])] = 255
    if f > 212: lay(d, t1, 263, 549, "white", anchor="l")
    if f in (233, 235) or f >= 237: lay(d, t2, 113, 656, "white", anchor="l")


def week(f):
    n0 = 382 + (f - WEEK0) * .8; blink = {196: 1, 197: 1, 198: 0, 199: 1, 200: 0}.get(f, 2); pic = clip("news", f - NEWS) if f < SILVER else clip("silver", f - SILVER)
    if n0 >= 410.4: d = pic.copy(); title(d, f); return d
    if blink == 1: pic = negative(pic)

    def draw(n):
        d = PAGE.copy(); s = tab(n, SHRINK)
        if blink: card(d, pic, 1920 * s, 1080 * s)
        return d
    d = shutter(draw, n0, 1., 5 if 391 < n0 < 403 else 17) if blink else PAGE.copy(); side(d, word("Within", REG, 54, -.02, .02), 240, 559.5, (f - 188) * .8, .8 if f < 212 else 0); side(d, word("a week", REG, 54, -.02, .02), 1712, 559.5, (f - 195) * .8, .8 if f < 212 else 0)
    title(d, f); return d


# "Gap's gone": three shots of his shift at the store on one card, then the card blinks away
def store(f):
    d = PAGE.copy(); name, a, h = [v for v in (("shop", 248, 660), ("fold", 252, 624), ("stock", 256, 676)) if v[1] <= f][-1]
    if f < 260 or f == 261: p = clip(name, f - a); card(d, negative(p) if f == 261 else p, h * 4 / 3, h)
    return d


# the sum: a number that keeps changing over two-frame cuts of the shoes
SHOES = ((274, "field"), (283, "knit"), (285, "sole"), (288, "rows"), (290, "tread"), (293, "white"), (295, "proto"), (298, "circle"))
SUMS = ("20B", "2.3B", "2.2B", "2.2B", "2.3B", "1.8B", "$1.8B", "$2.13B", "$2.4B", "$1.9B", "$2.1B", "$2B")


def sum_(f):
    a, name = [v for v in SHOES if v[0] <= f][-1]; d = clip(name, f - a).copy()
    if f >= 280: lay(d, word(SUMS[min(int((f - 280) * .8), len(SUMS) - 1)], REG, 290, -.042, .02), 960, 640, "white")
    return d


# "For / 3 years"
SLIDE = {737.4: 1240, 738: 1076, 740: 763, 741: 501, 742: 433, 743: 375, 744: 324, 745: 281, 746: 243, 747: 211, 748: 181, 749: 156, 750: 135, 751: 116, 752: 100, 753: 87, 754: 76, 755: 66}


def years(f):
    d = PAGE.copy()
    if 343 <= f < 349: lay(d, word("For", BOLD, 105, -.03), 960, 580 + 26 * np.exp(-(f - 343) * .8 / 3), "dark", .97)
    if f < 349 or f == 350: return d
    a, ox, oy, w = word("3 years", BOLD, 420, -.02); n = 738 + (f - 349) * .8; at = lambda m: -tab(m, SLIDE) * 4 / 3; m = 41 if f < 356 else 13; c = at(n); D = 500
    s = sum(cv2.warpAffine(a, np.float32([[1, 0, D + at(n + .22 * ((i + .5) / m - .5)) - c], [0, 1, 0]]), (a.shape[1] + 2 * D, a.shape[0]), flags=cv2.INTER_LINEAR) for i in range(m)) / m
    lay(d, (s, ox + D, oy, w), 968 + c, 690, "dark", .45 if f == 349 else 1.); return d


# ---------------------------------------------------------------- the two walls: tiles 458x258, 479 apart, titles under them as on a video site
TW, TH, PX, PY = 458, 258, 479, 410
NAMES = {"dc": ("Ye On Drink Champs", "Drink Champs"), "split": ("Ye vs Piers Morgan", "Piers Morgan Uncensored"), "split2": ("Ye And Piers Morgan Argue", "Piers Morgan Uncensored"), "pm": ("Ye On Piers Morgan Uncensored", "Piers Morgan Uncensored"),
         "mask": ("Ye In A Full Face Mask", "Interview"), "tim": ("Ye On Timcast IRL", "Timcast"), "bw": ("Ye Talks For Hours On Drink Champs", "Drink Champs"), "bw2": ("Ye And The Drink Champs Hosts", "Drink Champs"),
         "x1": ("Ye Talks To Photographers", "X17"), "x2": ("Ye Explains Himself", "X17"), "x3": ("Ye In His Showroom", "X17"), "x4": ("Ye Keeps Talking", "X17"), "x5": ("Ye Walks Through The Clothes", "X17"), "paps": ("Ye Pushes Through The Cameras", "E! News"),
         "sign": ("Adidas", "The Sign"), "nike": ("Nike", "The Store"), "adi": ("Adidas On The Avenue", "The Store"), "foot": ("Foot Locker", "The Queue"), "ceo": ("The CEO Of Adidas", "Kasper Rorsted"), "lv": ("Louis Vuitton", "The Show"),
         "times": ("Times Square", "The Signs"), "list": ("Margiela Rick Owens Y-3 Visvim", "The Window"), "store": ("Inside The Adidas Store", "New York"), "front": ("The Adidas Store", "New York"), "coat": ("Adidas Winter", "The Store"), "leaf": ("Adidas Originals", "The Trefoil")}


@lru_cache(None)
def corners(w):
    k = 4; im = Image.new("L", (w * k, round(w * TH / TW) * k), 0); ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 14 * w / TW * k, fill=255); return cv2.resize(np.asarray(im, np.float32) / 255, (w, im.height // k), interpolation=cv2.INTER_AREA)


@lru_cache(90)
def tile(pre, name, i, w):
    p = clip(pre + name, i); p = cv2.resize(p, (w, round(w * TH / TW)), interpolation=cv2.INTER_AREA if w < p.shape[1] else cv2.INTER_CUBIC); a = corners(w)[..., None]
    return cv2.copyMakeBorder(np.dstack([p * a, a]).astype(np.float32), 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))


@lru_cache(None)
def label(name, k):
    """The lines under a tile: title, the channel, three dots. k: pixels for one of the wall's."""
    t, m = NAMES[name]; s = 4 * k; im = Image.new("RGBA", (round(TW * s), round(118 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font("Roboto-Medium.ttf", round(21.5 * s)); L, l = [], ""
    for v in t.split():
        if l and f.getlength(l + " " + v) > 390 * s: L.append(l); l = v
        else: l = (l + " " + v).strip()
    L.append(l); y = 42
    for l in L: d.text((1 * s, y * s), l, font=f, fill=(241, 241, 241, 255), anchor="ls"); y += 29
    d.polygon([(2 * s, (y - 13) * s), (2 * s, (y - 1) * s), (12 * s, (y - 7) * s)], outline=(165, 165, 165, 255), width=round(1.4 * s)); d.text((20 * s, y * s), m, font=font("Roboto-Regular.ttf", round(18 * s)), fill=(165, 165, 165, 255), anchor="ls")
    for j in range(3): d.ellipse(((TW - 9) * s, (27 + 7 * j) * s, (TW - 5.4) * s, (30.6 + 7 * j) * s), fill=(235, 235, 235, 255))
    a = np.asarray(im, np.float32); a = np.dstack([a[..., 2::-1] * (a[..., 3:] / 255), a[..., 3] / 255]); return cv2.copyMakeBorder(cv2.resize(a, (round(TW * k), round(118 * k)), interpolation=cv2.INTER_AREA), 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))


# the tilted wall. Corners read off the reel's frames, wall coordinates -> screen; the wide frame sees 240 px more on each side
TILT = {-1: ("split2", "x1", "bw2", "x2", "pm", "tim", "x3"), 0: ("x2", "paps", "dc", "split", "mask", "bw", "x4"), 1: ("x5", "x3", "pm", "tim", "x1", "split2", "bw2")}
SEEN = {484: [(0, 0, 512, 271), (458, 0, 972, 285), (458, 258, 962, 543), (0, 258, 480, 511), (-479, 0, 125, 263), (-21, 0, 501, 271), (-21, 258, 467, 510), (-479, 258, 51, 485), (479, 0, 991, 284), (479, 258, 980, 547), (0, 410, 446, 676), (458, 410, 955, 720), (458, 668, 948, 1073), (0, 668, 397, 990)],
        498: [(0, 0, 528, 275), (458, 0, 997, 280), (458, 258, 993, 530), (0, 258, 512, 530), (0, 410, 505, 692), (458, 410, 1008, 706), (458, 668, 1020, 1027), (0, 668, 480, 1015), (-21, 0, 508, 273), (-21, 258, 491, 527), (-479, 0, 69, 263), (-479, 258, 21, 526), (479, 0, 1000, 280), (479, 258, 1013, 536)],
        502: [(0, 0, 533, 262), (458, 0, 1018, 262), (458, 258, 1038, 537), (0, 258, 521, 537), (0, 410, 510, 716), (458, 410, 1041, 720), (458, 668, 1063, 1056), (0, 668, 501, 1054), (-21, 0, 510, 263), (-21, 258, 496, 537)]}
Q = np.float32([(-479, 0), (937, 0), (937, 668), (-479, 668)])                                # the patch whose corners are carried from one of those frames to the next
IN = {505: (1.45, 486, 392), 507: (1.90, 556, 402), 509: (2.24, 664, 416), 512: (2.52, 806, 474), 515: (2.66, 896, 512), 518: (2.75, 940, 530), 521: (2.80, 956, 538)}   # then straight on: size, where the middle of the "Drink Champs" tile is


def _quads():
    k, v = [], []
    for n, p in SEEN.items():
        p = np.float64(p); M, _ = cv2.findHomography(p[:, :2], p[:, 2:]); k.append(n); v.append(cv2.perspectiveTransform(Q[None], M)[0] + (240, 0))
    for n, (s, x, y) in IN.items(): k.append(n); v.append((Q - (-479 + TW / 2, TH / 2)) * s + (x, y))
    return np.float64(k), np.float64(v)


KN, KV = _quads()


def smooth(x, X, Y):
    """Through the points without overshooting (monotone cubic), for whole arrays."""
    d = np.diff(Y, axis=0) / np.diff(X).reshape(-1, 1, 1); a, b = d[:-1], d[1:]; m = np.concatenate([d[:1], np.where(a * b <= 0, 0, 2 * a * b / np.where(a + b == 0, 1, a + b)), d[-1:]])
    i = int(np.clip(np.searchsorted(X, x, "right") - 1, 0, len(X) - 2)); h = X[i + 1] - X[i]; t = clamp((x - X[i]) / h, -.5, 1.2)
    return (2 * t ** 3 - 3 * t * t + 1) * Y[i] + (t ** 3 - 2 * t * t + t) * h * m[i] + (3 * t * t - 2 * t ** 3) * Y[i + 1] + (t ** 3 - t * t) * h * m[i + 1]


def tilted(f):
    def draw(n):
        d = np.full((H, W, 3), 15, np.float32); M = cv2.getPerspectiveTransform(Q, np.float32(smooth(n, KN, KV)))
        for r, row in TILT.items():
            for c, name in enumerate(row):
                x, y = (c - 3) * PX, r * PY; q = cv2.perspectiveTransform(np.float32([[(x, y), (x + TW, y), (x + TW, y + TH + 118), (x, y + TH + 118)]]), M)[0]
                if q[:, 0].max() < 0 or q[:, 0].min() > W or q[:, 1].max() < 0 or q[:, 1].min() > H: continue
                w = 1260 if name == "dc" and n > 503 else 458 if n < 503 else 916; t = tile("w_", name, f - 77, w); g = label(name, 1 if n < 503 else 2); k = TW / w
                over(d, t, M @ np.array([[k, 0, x - k], [0, k, y - k], [0, 0, 1.]])); k = 1. if n < 503 else .5; over(d, g, M @ np.array([[k, 0, x - k], [0, k, y + TH - k], [0, 0, 1.]]))
        return d
    n = 486 + (f - 77) * .776; return shutter(draw, n, .8, 3 if n < 500 else 13)


# the flat wall behind the framed tombstone
FLAT = (("coat", "front", "ceo", "store", "leaf"), ("nike", "leaf", "foot", "adi", "lv"), ("list", "store", "nike", "ceo", "sign"), ("times", "sign", "lv", "front", "foot"), ("ceo", "foot", "adi", "list", "nike"), ("sign", "times", "leaf", "coat", "store"), ("lv", "adi", "sign", "nike", "front"))
OUTER = {959: 1, 960: .933, 961: .867, 962: .820, 963: .783, 964: .756, 965: .733, 966: .717, 967: .702, 968: .689, 969: .678, 970: .670, 971: .663, 972: .657, 973: .652, 974: .648}
INNER = {958: 1, 959: .95, 960: .874, 961: .8185, 962: .778, 963: .746, 964: .722, 965: .702, 966: .687, 967: .674, 968: .663, 969: .654, 970: .646, 971: .641, 972: .635, 973: .631, 974: .628}
WALL0 = 417; ROW = 385; V0, DECAY = 41.8, .9705                                                 # how fast the wall runs up at first, pixels a reel frame, and what is left of that a frame later


def wall(f):
    k = (f - WALL0) * .8; gone = V0 * (1 - DECAY ** k) / (1 - DECAY); v = V0 * DECAY ** k * .8; y0 = 96 - gone; pad = 40; d = np.full((H + 2 * pad, W, 3), 15, np.float32); fl = int(np.floor(y0)); fr = y0 - fl
    for r, row in enumerate(FLAT):
        for c, name in enumerate(row):
            y = fl + r * ROW + pad; x = 740 + (c - 2) * PX; t = tile("b_", name, f - WALL0, TW)
            for tx, ty in ((t, y), (label(name, 1), y + TH)):
                a, b, e, g = max(ty - 1, 0), min(ty - 1 + tx.shape[0], H + 2 * pad), max(x - 1, 0), min(x - 1 + tx.shape[1], W)
                if b > a and g > e: q = tx[a - ty + 1:b - ty + 1, e - x + 1:g - x + 1]; s = d[a:b, e:g]; s *= 1 - q[..., 3:]; s += q[..., :3]
    m = 21; ker = np.zeros(2 * pad + 1, np.float32)
    for i in range(m): p = pad + fr + v * ((i + .5) / m - .5); j = int(np.floor(p)); ker[j] += (1 - p + j) / m; ker[j + 1] += (p - j) / m
    d = cv2.filter2D(d, -1, ker[::-1].reshape(-1, 1), borderType=cv2.BORDER_REPLICATE)[pad:pad + H]
    if f >= 445: l = (d @ np.float32([.114, .587, .299]))[..., None]; d = l + (d - l) * .1
    return d


def framed(f):
    d = wall(f); n0 = 959 + (f - WALL0) * .8
    if f > 434 or f == 433: return d
    d = blur(d, 5.); pic = tomb(f - 392)

    def draw(n):
        e = d.copy(); o, i = tab(n, OUTER), tab(n, INNER); edge = np.full((270, 480, 3), 250 if f != 434 else 8, np.float32)
        card(e, edge, 1920 * i + (o - i) * 1440, 1080 * o); card(e, negative(pic) if f == 434 else pic, 1920 * i, 1080 * i); return e
    return shutter(draw, n0, 1., 15 if n0 < 966 else 5)


def sign(f):
    s = 1 + 1.1 * np.exp(-(f - 116) * .8 / 2.2); p = clip("sign", f - 116); cx, cy = 975, 556; at = lambda k: 1 + 1.1 * np.exp(-((f - 116) * .8 + k) / 2.2)
    return sum(cv2.warpAffine(p, np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for z in (at(.5 * ((i + .5) / 13 - .5)) for i in range(13))) / 13


BLACK = lambda f: np.zeros((H, W, 3), np.float32)
shot = lambda name, a: (lambda f: clip(name, f - a).copy())
STONE = {0: 262, 4: 244, 10: 280, 22: 284, 28: 262, 34: 280, 40: 262, 44: 254, 49: 240}                      # how far down the 1364 px high picture the frame sits, so that "RIP" stays in it


def tomb(i): y = tab(i, STONE); return cv2.warpAffine(clip("rip", i), np.float32([[1, 0, 0], [0, 1, -y]]), (W, H), flags=cv2.INTER_LINEAR)
SCENES = ((0, lambda f: cv2.imread("%s/prev/%03d.jpg" % (WORK, min(f, 2))).astype(np.float32)), (4, shot("grin", 0)), (33, shot("pm", 33)), (48, shot("mask", 48)), (57, shot("arm", 57)), (66, shot("bw", 66)), (77, tilted), (116, sign), (126, BLACK), (127, him), (184, week), (248, store),
          (274, sum_), (311, shot("walk", 311)), (342, years), (368, shot("clap", 368)), (380, shot("seats", 380)), (392, lambda f: tomb(f - 392)), (417, framed), (456, shot("water", 456)), (473, shot("floor", 473)))


def frame(f):
    d = np.clip([s for a, s in SCENES if a <= f][-1](f), 0, 255); d = lens(d) if f > 3 else d
    if f in F1: d = flash1(d)
    elif f in F2: d = flash2(d)
    elif f == 125: d = negative(d)
    elif f + 1 in CUTS: d = blur(d, 10.)
    elif f in CUTS: d = blur(d, 18.)
    caption(d, f); r = np.random.default_rng(4000 + f); d = d + r.normal(0, .8, (H, W, 1)).astype(np.float32)
    cv2.imwrite("%s/%04d.png" % (OUT, f), np.clip(d + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2]); return f


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); L = range(RNG[0], RNG[1] + 1, *RNG[2:])
    with Pool(4) as p:
        for i, f in enumerate(p.imap_unordered(frame, L, 1)): print(f, end=" ", flush=True)
