"""The film's scenes as building blocks. Give them pictures, clips and words; put them in a Film; render it.

Every scene has n (its length in frames) and draw(g), g counting from 0, which returns: the picture, what of it is covered (None: all), and where the lens is soft.
A Film joins scenes with the split flash: the last frame of one and the first of the next. A scene can also flash inside itself (flashes)."""
import os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import cv2
import numpy as np
from PIL import Image, ImageDraw
import fx
from fx import DX, DY, H, ROUND, SHARP, W, WIDE, Clip, Text, blur, burnt, broken, card, clamp, color, flash_in, flash_out, grain, ink, lay, lens, luma, move, negative, over, pale_negative, picture, shutter, smooth, threshold, window

SMALL = 38.6                                                                              # height of a capital in the small captions, px (3.6 % of the frame's height)


class Scene:
    flashes, flash, low, grain = (), True, 1., .8                                                    # flashes: frames g inside the scene with a split flash on g and g + 1; flash: joined to the scene before with one

    def overlay(self, d, g): pass                                                         # laid on after the lens, before the flash
    def top(self, d, g, flashing): pass                                                   # laid on last: it stays crisp through lens and flash


class Ground:
    """What stands behind the cards: a dark plate, lit in the middle, almost black in the corners. A clip loops; a still gets living grain."""

    def __init__(self, path=None): self.c = Clip(path or fx.asset("backgrounds", "crowd-dark-loop.mp4"))
    def __call__(self, g): x = self.c(g % self.c.n); return grain(x, 800 + g, 2.) if self.c.still else x


# ------------------------------------------------------------------ 1. a full picture falls back to a small card on which portraits change
class Face:
    """A portrait on the opening card. from_: the frame it comes on; face: (middle across, middle down, height) of the face as shares of the picture, or None to show the picture's middle;
    fill: how much of the card's height the face takes (.5 to .7); wide: width of the card for this picture; keep: hold on to the face even while the card is still wide."""

    def __init__(self, from_, path, face=None, fill=.58, wide=1., keep=False): self.from_, self.path, self.face, self.fill, self.wide, self.keep = from_, path, face, fill, wide, keep


@lru_cache(None)
def arrow():
    """A drawn arrow from the card's lower right corner up to the word beside it."""
    k = 4; o = np.float32([880, 620]); P = lambda *q: (np.float32(q) - o) * k; p0, p1, p2, p3 = P((893, 721.5), (930, 717), (958, 690), (985.5, 651)); t = np.linspace(0, 1, 160)[:, None]
    c = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3; v = np.gradient(c, axis=0); v /= np.linalg.norm(v, axis=1, keepdims=True); e = np.stack([-v[:, 1], v[:, 0]], 1) * 4.9 * k; m = np.zeros((130 * k, 140 * k), np.uint8)
    cv2.fillPoly(m, [np.int32(np.concatenate([c + e, (c - e)[::-1]]) * 16)], 255, cv2.LINE_AA, 4); cv2.fillPoly(m, [np.int32(P((998.5, 632), (971.5, 647.5), (980.5, 651), (992, 659.5), (997.5, 663.5)) * 16)], 255, cv2.LINE_AA, 4)
    a = np.zeros((H, W), np.float32); a[620:750, 1120:1260] = cv2.resize(m, (140, 130), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; return a


class OpeningCard(Scene):
    flashes, low = (1,), 1.28

    def __init__(self, faces, words, ground=None, n=53, arrow_on=(18, 20, 22)): self.f, self.w, self.b, self.n, self.a = sorted(faces, key=lambda f: f.from_), words, ground or Ground(), n, arrow_on

    def draw(self, g):
        base = self.b(g); f = [f for f in self.f if f.from_ <= g][-1]; pic = picture(f.path); fx_, fy, z = .5, .5, 1.
        if f.face: x, y, h = f.face; z = max(f.fill / h, 1.); fx_, fy = x, y + (.5 - .43) / z                                     # the face sits at 43 % of the card's height

        def one(g):
            d = base.copy(); w, h = move("card_fall", "width", g) * f.wide, move("card_fall", "height", g); q = 1. if f.keep else clamp((1500 - w) / 900)
            card(d, window(pic, w, h, .5 + (fx_ - .5) * q, .5 + (fy - .5) * q, 1 + (z - 1) * q), w, h, move("card_fall", "middle_x", g), move("card_fall", "middle_y", g)); return d
        d = shutter(one, g, 15 if g < 15.6 else 1)
        for t in self.w: t.draw(d, g)
        if self.a and (g in self.a[:-1] or g >= self.a[-1]): lay(d, arrow(), color("light"))
        return d, None, ROUND


# ------------------------------------------------------------------ 2. single words on black, a breath between two scenes
class WordOnDark(Scene):
    def __init__(self, words, n, swell=False): self.w, self.n, self.swell = words, n, swell

    def draw(self, g):
        d = np.zeros((H, W, 3), np.float32); m = np.zeros((H, W), np.float32)
        for t in self.w:
            if t.on <= g <= t.off and g not in t.gone: a = t.cover(g, move("word_on_dark_grow", "scale", g - t.on) if self.swell else 1., 960, t.y); lay(d, a, color(t.color)); m = np.maximum(m, a)
        return d, m, WIDE


# ------------------------------------------------------------------ 3. word [picture] word; the picture swells on the second word
class SwellingCard(Scene):
    def __init__(self, pic, left, right, focus=(.5, .5, 1.), ground=None, n=38): self.p, self.l, self.r, self.f, self.b, self.n = pic, left, right, focus, ground or Ground(), n

    def draw(self, g):
        base = self.b(g); pic = picture(self.p)

        def one(g): d = base.copy(); w, h = move("card_swell", "width", g), move("card_swell", "height", g); card(d, window(pic, w, h, *self.f), w, h, 960, 539.5); return d
        d = shutter(one, g, 7 if 11 < g < 19.5 else 1)
        if self.l.on <= g and g not in self.l.gone: lay(d, self.l.cover(g, extra=move("card_swell", "left_word_dx", g)), color(self.l.color))
        self.r.draw(d, g); return d, None, ROUND


# ------------------------------------------------------------------ 4. a name over a wall of thumbnails running up
TW, TH, PX, PY = 458, 258, 479, 403


@lru_cache(None)
def tile(path):
    x = picture(path); w, h = TW * 2, TH * 2; p = cv2.resize(window(x, w, h, .5, .42), (w, h), interpolation=cv2.INTER_AREA); m = Image.new("L", (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2, h * 2), 56, fill=255)
    a = cv2.resize(np.asarray(m), (TW, TH), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; return np.dstack([cv2.resize(p, (TW, TH), interpolation=cv2.INTER_AREA) * a, a])


@lru_cache(None)
def label(title, by):
    """The two lines under a thumbnail and its three dots, as a video site shows them."""
    s = 4; im = Image.new("RGBA", (TW * s, 118 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); face = "label" if fx.STYLE.get("font_label") else "regular"; f = fx.font(face, round(21.5 * s)); rows, l = [], ""
    for v in title.split():
        if l and f.getlength(l + " " + v) > 390 * s: rows.append(l); l = v
        else: l = (l + " " + v).strip()
    y = 42
    for l in rows + [l]: d.text((s, y * s), l, font=f, fill=(241, 241, 241, 255), anchor="ls"); y += 29
    d.text((s, y * s), by, font=fx.font(face, round(18 * s)), fill=(165, 165, 165, 255), anchor="ls")
    for j in range(3): d.ellipse(((TW - 9) * s, (27 + 7 * j) * s, (TW - 5.4) * s, (30.6 + 7 * j) * s), fill=(235, 235, 235, 255))
    a = np.asarray(im, np.float32); a = np.dstack([a[..., 2::-1] * (a[..., 3:] / 255), a[..., 3] / 255]); return cv2.resize(a, (TW, 118), interpolation=cv2.INTER_AREA)


class ThumbWall(Scene):
    """rows: tuples of five (picture, title, second line); the middle one of a row passes behind the name, so give it a picture the name reads on."""

    def __init__(self, rows, words, n=46): self.rows, self.w, self.n = rows, words, n

    def draw(self, g):
        up = lambda g: move("thumb_wall_run", "up", g); y0 = 742 - up(g); v = up(g + .625) - up(max(g - .625, 0)); pad = 90; d = np.full((H + 2 * pad, W, 3), 14, np.float32); fl = int(np.floor(y0)); fr = y0 - fl
        for r in range(-1, len(self.rows)):
            for c, (p, title, by) in enumerate(self.rows[r % len(self.rows)]):
                y, x = fl + r * PY + pad, 731 + (c - 2) * PX
                if y > H + 2 * pad or y + TH + 118 < 0: continue
                for tx, ty in ((tile(p), y), (label(title, by), y + TH)):
                    a, b, e, f = max(ty, 0), min(ty + tx.shape[0], H + 2 * pad), max(x, 0), min(x + tx.shape[1], W)
                    if b > a and f > e: q = tx[a - ty:b - ty, e - x:f - x]; s = d[a:b, e:f]; s *= 1 - q[..., 3:]; s += q[..., :3]
        m = 31; k = np.zeros(2 * pad + 1, np.float32)                                      # motion blur: one upright kernel as long as the step of this frame
        for i in range(m): p = clamp(pad + fr + v * ((i + .5) / m - .5), 0, 2 * pad - 1.01); j = int(np.floor(p)); k[j] += (1 - p + j) / m; k[j + 1] += (p - j) / m
        d = cv2.filter2D(d, -1, k[::-1].reshape(-1, 1), borderType=cv2.BORDER_REPLICATE)[pad:pad + H].copy()
        for t in self.w: t.draw(d, g)
        return d, np.ones((H, W), np.float32), ROUND


# ------------------------------------------------------------------ 5. a full shot with one small caption in the middle
class FullShot(Scene):
    """captions: [(from frame, "words"), ...], None to clear. ramp: the shot starts at two thirds of its size, mirrored outward where it does not cover the frame, and swells to full size in ten frames under an open shutter; it hangs from its top edge, so a picture taller than 16:9 keeps the head in.
    soft: frames on which the picture is out of focus after the cut, (1, 2) or (0, 1); flash=False for a plain hard cut."""

    def __init__(self, clip, n, start=0, captions=(), ramp=False, soft=(), flash=True, flashes=(), cap=SMALL, y=545.): self.c, self.n, self.s, self.t, self.r, self.soft, self.flash, self.flashes, self.cap, self.y = clip, n, start, captions, ramp, soft, flash, flashes, cap, y

    def draw(self, g):
        x = self.c(self.s + g); k = W / x.shape[1]
        if self.r:
            def one(g): s = k * move("shot_ramp_in", "scale", max(g, 0)); return cv2.warpAffine(x, np.float32([[s, 0, 960 - s * x.shape[1] / 2], [0, s, 0]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            return shutter(one, g, 17 if g < 6.3 else 3), None, WIDE
        if x.shape[:2] != (H, W): x = cv2.resize(window(x, W, H), (W, H), interpolation=cv2.INTER_CUBIC)
        return x, None, WIDE

    def after(self, d, g): return blur(d, (10., 18.)[self.soft.index(g)]) if g in self.soft else d

    def top(self, d, g, flashing): caption(d, ([w for f, w in self.t if f <= g] or [None])[-1], flashing, self.cap, self.y)


def caption(d, text, flashing=False, cap=SMALL, y=545.):
    """In the light colour; letters that would stand on something nearly white turn dark instead of getting a shadow. Through the flashes they stay light."""
    if not text: return
    a = Text(text, cap, 960, y, "c").cover(0); l = luma(d); q = np.clip((cv2.GaussianBlur(l, (0, 0), 9) - 172) / 26, 0, 1); q = q if (l * a).sum() / a.sum() < 168 else np.ones_like(q)
    q = q * (not flashing); t = a[..., None]; d *= 1 - t; d += (color("light") * (1 - q[..., None]) + color("dark") * q[..., None]) * t


# ------------------------------------------------------------------ 6. the wall of nine
CELL, PITCH, KW = (661, 372), (667, 378), 1.5
# the camera: size of the wall at the moment q, seen from frame g (q runs through the open shutter around g)
settle = lambda q, g: move("wall_nine_settle", "scale", q - 11)                           # drops back while its pictures arrive
push = lambda q, g: move("wall_nine_push", "scale", q)                                    # goes into the empty middle
push_then_back = lambda q, g, at=60: push(q, g) if g < at else move("wall_nine_back", "scale", q - at)


class WallOfNine(Scene):
    """plan: {(row, column): [(from frame, look, clip, clip it breaks into), ...]}; looks: "" plain, "threshold", "burnt", "negative", "broken", None for off. words: Texts in the wall's own pixels around the middle of the frame.
    steady: a word in the empty middle grows with the wall but keeps its place across."""

    def __init__(self, plan, words, n, camera=settle, blurry=(0, 0), inward=False, steady=False, flashes=(), flash=True): self.p, self.w, self.n, self.z, self.b, self.i, self.st, self.flashes, self.flash = plan, words, n, camera, blurry, inward, steady, flashes, flash

    def cell(self, rc, g, q):
        s = [v for v in self.p[rc] if v[0] <= g]
        if not s or s[-1][1] is None: return None
        v = s[-1]; first = min(u[0] for u in self.p[rc] if len(u) > 2 and u[2] is v[2]); x = cv2.resize(v[2](g - first), (int(CELL[0] * KW), int(CELL[1] * KW)), interpolation=cv2.INTER_CUBIC)
        if q: x = cv2.warpAffine(x, np.float32([[1, 0, (1 - rc[1]) * .20 * q * x.shape[1]], [0, 1, (1 - rc[0]) * .22 * q * x.shape[0]]]), (x.shape[1], x.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)       # what is in a picture moves towards the middle while the wall leaves the frame
        return {"": lambda: x, "threshold": lambda: threshold(x), "burnt": lambda: burnt(x), "negative": lambda: pale_negative(x), "broken": lambda: broken(x, v[3](5), g * 7 + rc[0] * 3 + rc[1])}[v[1]]()

    def draw(self, g):
        bw, bh = int((3 * PITCH[0] + 40) * KW), int((3 * PITCH[1] + 40) * KW); w = np.zeros((bh, bw, 4), np.float32); cw, ch = int(CELL[0] * KW), int(CELL[1] * KW); z0 = self.z(g, g)
        for rc in self.p:
            x = self.cell(rc, g, clamp((z0 - 1.12) / .45) if self.i else 0.)
            if x is not None: y0, x0 = round(bh / 2 + ((rc[0] - 1) * PITCH[1] - CELL[1] / 2) * KW), round(bw / 2 + ((rc[1] - 1) * PITCH[0] - CELL[0] / 2) * KW); w[y0:y0 + ch, x0:x0 + cw, :3] = x; w[y0:y0 + ch, x0:x0 + cw, 3] = 1
        T = [t for t in self.w if t.on <= g <= t.off and g not in t.gone]

        def one(q):
            z = self.z(q, g); s = z / KW; d = cv2.warpAffine(w, np.float32([[s, 0, 960 - s * bw / 2], [0, s, 540 - s * bh / 2]]), (W, H), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR); m = np.zeros((H, W), np.float32)
            for t in T: k = z / z0 if self.st else 1.; m = np.maximum(m, ink(t.line, 960 + (t.x - 960 + t.slide[0] * np.exp(-(g - t.on) / t.slide[1])) * (k if self.st else z), 540 + (t.y - 540) * z, z, t.anchor))
            return np.dstack([d, m])
        d = shutter(one, g, 11 if any(a <= g < b for a, b in zip(self.b[::2], self.b[1::2])) else 3); self.ov = d[..., 4], color(T[0].color if T else "light"); return d[..., :3].copy(), np.maximum(d[..., 3], d[..., 4]), SHARP

    def overlay(self, d, g): lay(d, *self.ov)


# ------------------------------------------------------------------ 7. the last word, a faint picture behind it
class LastWord(Scene):
    def __init__(self, word, clip=None, n=27, speed=.75): self.w, self.c, self.n, self.v = word, clip, n, speed

    def draw(self, g):
        d = np.zeros((H, W, 3), np.float32); s = move("last_word_grow", "scale", g); t = self.w
        if self.c and (g >= 3 or g == 1): d = self.c.between((g - 1) * self.v); d = burnt(d) if g == 1 else grain(d, 600 + g, 2.)
        if g == 0: ln = t.line; a, ox, oy, w = ln; r = np.where(a.max(1) > .5)[0]; y = 540 + (t.y - 540) * s; m = np.zeros((H, W), np.float32); cv2.rectangle(m, (round((960 - w / 2 * s - 1) * 16), round((y + (r[0] - oy) * s - 3) * 16)), (round((960 + w / 2 * s + 8) * 16), round((y + (r[-1] + 1 - oy) * s + 5) * 16)), 1., -1, cv2.LINE_AA, 4); lay(d, m, color(t.color))
        else: lay(d, ink(t.line, 960, 540 + (t.y - 540) * s, s, "c"), color(t.color))
        return np.clip(d, 0, 255), None, WIDE


# ------------------------------------------------------------------ 8. the white page: a line of type among cards that strobe in, the camera dropping back
#          middle, size, turn, first frame, grey of the empty card
PAGE_CARDS = {"left": (321, 584, 200, 185, -1., 1, 212), "top right": (1523, 174, 214, 180, 4.3, 3, 214), "bottom left": (419, 892, 212, 180, 3.5, 6, 220), "top": (1024, 231, 240, 190, 0., 9, 238), "top left": (554, 178, 230, 190, -3.5, 12, 226), "right": (1387, 494, 222, 190, 1.3, 15, 238),
              "bottom": (931, 878, 240, 190, 0., 18, 240), "bottom right": (1310, 797, 228, 188, -2.7, 22, 236)}
_soft = np.maximum(smooth((np.abs(DX * DY) / (960 * 540) - .15) / .25), .30 * smooth((np.abs(DX) - 520) / 200))[..., None]


class WhitePage(Scene):
    """pictures: {place: (file, (x0, y0, x1, y1) as shares, or None)}, places as in PAGE_CARDS; "right" is the card that shoots off to the right before the next scene. words: Texts, with fade=4."""

    def __init__(self, pictures, words, n=45): self.p, self.w, self.n = pictures, words, n

    @lru_cache(None)
    def face(self, place, empty):
        _, _, w, h, _, _, v = PAGE_CARDS[place]; w, h = w * 2, h * 2
        if empty: x = np.float32(np.linspace(v - 6, v + 6, w))[None, :, None] * np.ones((h, 1, 3), np.float32) * np.float32([1.008, 1, 1])
        else:
            f, box = self.p[place]; x = picture(f) if f.lower().endswith((".jpg", ".png")) else Clip(f)(4); a, b = x.shape[:2]; x = x if box is None else x[int(box[1] * a):int(box[3] * a), int(box[0] * b):int(box[2] * b)]
            x = cv2.resize(window(x, w, h, .5, .4), (w, h), interpolation=cv2.INTER_AREA if x.shape[1] > w else cv2.INTER_CUBIC); x = np.clip((x - 8) * 1.08, 0, 255)
        m = Image.new("L", (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2, h * 2), 52, fill=255); a = cv2.resize(np.asarray(m), (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; return cv2.copyMakeBorder(np.dstack([x * a, a]).astype(np.float32), 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=0)

    def draw(self, g):
        def one(t):
            s = move("page_camera", "scale", t); d = np.full((H, W, 3), 255, np.float32); d[..., 0] = 254; d[..., 1] = 253
            for place in self.p:
                cx, cy, w, h, turn, first, _ = PAGE_CARDS[place]; k = g - first
                if k < 0: continue
                yaw = {0: 82., 1: 44.}.get(k, 0.) if place == "left" else 0.; empty = k == 1 if place == "left" else k in (0, 2)       # empty card, picture, empty card, picture: that is the strobe; the first card swings open instead
                x, y = 960 + (cx - 960) / 1.037 * s + (move("card_shoots_off", "dx", t) if place == "right" else 0), 540 + (cy - 540) / 1.037 * s; c, q = np.cos(np.radians(turn)), np.sin(np.radians(turn)); z = s / 1.037; T = self.face(place, empty); th, tw = T.shape[:2]
                over(d, T, np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]]) @ np.array([[c * z, -q * z, 0], [q * z, c * z, 0], [0, 0, 1.]]) @ np.array([[np.cos(np.radians(yaw)), 0, 0], [0, 1, 0], [np.sin(np.radians(yaw)) / 900, 0, 1.]]) @ np.diag([.5, .5, 1.]) @ np.array([[1, 0, -tw / 2], [0, 1, -th / 2], [0, 0, 1.]]))
            for w in self.w: w.draw(d, g, scale=s, cx=960, cy=540)
            return d
        d = shutter(one, g, 11 if g < 13 or g > 39 else 3, .5); b = cv2.GaussianBlur(d, (0, 0), sigmaX=9, sigmaY=.8); return d + (b - d) * _soft, None, "none"


# ------------------------------------------------------------------ 9. a huge word behind him; the shot changes tile by tile and the word stays
class Placed:
    """A clip with its matte, laid on the frame: size and where its top left corner lies. Past its rims it runs on mirrored and out of focus. slow: length in frames it is stretched to."""

    def __init__(self, clip, matte, scale=1., x=0., y=0., slow=None): self.c, self.m, self.k, self.x, self.y, self.slow = clip, matte, scale, x, y, slow

    def raw(self, i): return np.dstack([self.c(i), self.m(i)[..., 0]])

    def at(self, g):
        """Between two frames both are carried along their motion and mixed, so that slowed film still runs smoothly."""
        t = clamp(g * (self.c.n - 1.1) / self.slow, 0, self.c.n - 1.01) if self.slow else g; i = int(np.floor(t)); u = t - i
        if u < .02: return self.raw(i)
        a, b = self.raw(i), self.raw(i + 1); G = [cv2.resize(np.clip(luma(v[..., :3]) * 1.4, 0, 255).astype(np.uint8), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for v in (a, b)]; D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); h, w = a.shape[:2]; my, mx = np.mgrid[:h, :w].astype(np.float32)
        f = [cv2.resize(cv2.GaussianBlur(D.calc(p, q, None), (0, 0), 3), (w, h), interpolation=cv2.INTER_LINEAR) * 2 for p, q in (G, G[::-1])]
        A = cv2.remap(a, mx - f[0][..., 0] * u, my - f[0][..., 1] * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); B = cv2.remap(b, mx - f[1][..., 0] * (1 - u), my - f[1][..., 1] * (1 - u), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return A * (1 - u) + B * u

    def frame(self, g, dx):
        x = self.at(g); h, w = x.shape[:2]; u, v = (np.arange(W, dtype=np.float32) - self.x - dx) / self.k, (np.arange(H, dtype=np.float32) - self.y) / self.k; far = np.maximum(np.maximum(-u, u - w + 1), 0)
        fold = lambda q, n, c: np.where(q < 0, -q * c, np.where(q > n - 1, n - 1 - (q - n + 1) * c, q)).astype(np.float32); U, V = np.broadcast_to(fold(u, w, .42)[None], (H, W)).copy(), np.broadcast_to(fold(v, h, .45)[:, None], (H, W)).copy()
        p = cv2.remap(x[..., :3], U, V, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101); m = cv2.warpAffine(x[..., 3], np.float32([[self.k, 0, self.x + dx], [0, self.k, self.y]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0) / 255
        b = cv2.resize(cv2.GaussianBlur(cv2.resize(p, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), sigmaX=9, sigmaY=2.2), (W, H), interpolation=cv2.INTER_LINEAR); return np.clip(p + (b - p) * np.maximum(_FAR, smooth(far / 60)[None])[..., None], 0, 255), m


_FAR = 1 - (1 - smooth((np.abs(DX) - 470) / 250)) * (1 - smooth((np.abs(DY) - 340) / 190))
COLS, ROWS, SPIRAL = (0, 572, 1288, W), (0, 364, 764, H), ((0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (1, 0), (1, 1))
PANE = np.float32([247, 243, 244]) * (1 - .10 * smooth(np.hypot(DX / 960, DY / 540) - .35))[..., None]


class WordBehind(Scene):
    """first, second: Placed. big: the Text behind him; front: Texts before everything. change: the frame on which the tiles begin."""
    flash, grain = False, 2.2

    def __init__(self, first, second, big, front, n=59, change=22): self.a, self.b, self.big, self.f, self.n, self.c = first, second, big, front, n, change

    def lines(self, d, g):
        if not 8 <= g <= 50: return
        m = np.zeros((H, W), np.float32); X, Y = DX + (W - 1) / 2, DY + (H - 1) / 2; at = lambda c, g: move("four_lines", c, g)
        for c in ("top", "bottom"): y = at(c, g) * 1.0019 + 4 - 4 * X / W; m = np.maximum(m, .74 * np.clip(1.9 - np.abs(Y - y), 0, 1))
        for c in ("left", "right"):
            x = at(c, g); v = abs(at(c, g + .5) - at(c, g - .5)); q = float(smooth((abs(x - 960) - 430) / 330)); s = 3.4 * q + min(v * .30, 26); n = .74 * np.clip((1.9 if q < .4 else 3.) - np.abs(X - x - 2.6 + 2.6 * Y / H), 0, 1)
            if s > .5: n = cv2.GaussianBlur(n, (0, 0), sigmaX=s, sigmaY=.01) * (1 + .25 * q)
            m = np.maximum(m, n)
        lay(d, np.clip(m, 0, 1), color("light"), .92)

    def shot(self, s, g, since):
        n = 9 if g < 7 else 1; acc = 0
        for j in range(n):
            dx = -344 * .8 ** (g + ((j + .5) / n - .5) * .5 if n > 1 else g); x, m = s.frame(since, dx); y = x.copy()
            if self.big.on <= g: lay(y, self.big.cover(g, extra=dx) * (1 - m), color(self.big.color))
            acc = acc + y
        x = acc / n
        for t in self.f:
            if t.on <= g <= t.off: lay(x, t.cover(g, extra=-344 * .8 ** g if t.on < 10 else 0.), color(t.color))
        self.lines(x, g); return x

    def draw(self, g):
        k = g - self.c
        if k < 0: d = self.shot(self.a, g, g)
        else:
            b = self.shot(self.b, g, k); d = b
            if k <= len(SPIRAL):                                                          # a tile is white for a frame, half white over the new picture for the next, then the new picture
                d = (self.shot(self.a, g, g) if k < len(SPIRAL) else b).copy()
                for i, (r, c) in enumerate(SPIRAL):
                    if i > k: break
                    s = np.s_[ROWS[r]:ROWS[r + 1], COLS[c]:COLS[c + 1]]; d[s] = PANE[s] if i == k else (PANE[s] * .5 + b[s] * .5 if i == k - 1 else b[s])
        v = {self.n - 4: 1., self.n - 3: .5, self.n - 2: 0., self.n - 1: .35}.get(g, 0.); d = np.clip(d, 0, 255); return d * (1 - v) + (255 - d) * v, None, "none"                  # it ends in a strobe to the negative


# ------------------------------------------------------------------ 10. a full shot falls back to a card on a pale page, blinks over to another picture and grows again
class CardOnPage(Scene):
    flash, flashes = False, (4, 31)

    def __init__(self, first, second, left, right, page=None, n=37, start=0, captions=()): self.a, self.b, self.l, self.r, self.p, self.n, self.s, self.t = first, second, left, right, page or fx.asset("backgrounds", "page-pale.png"), n, start, captions

    def draw(self, g):
        page = picture(self.p) / fx.SHADE; new = g >= 17; p = self.b(g - 17) if new else self.a(self.s + g); p = negative(p) if g in (16, 17, 19) else p
        size = lambda q: move("card_falls_back", "scale", q) if g < 21 else move("card_grows", "scale", q - 21)

        def one(q): d = page.copy(); s = size(q); card(d, p, W * s, H * s, rim=1.3 if s < .99 else 0); return d
        d = page.copy() if g in (18, 20) else shutter(one, g, 5 if 12 < g < 29 else 17)
        if g < 31:
            for t in (self.l, self.r): t.draw(d, g)
        return d, None, WIDE

    def top(self, d, g, flashing): caption(d, ([w for f, w in self.t if f <= g] or [None])[-1], flashing)


# ------------------------------------------------------------------ joining and rendering
class Film:
    def __init__(self, scenes): self.s = scenes; self.at = np.cumsum([0] + [s.n for s in scenes]).tolist(); self.n = self.at[-1]

    def frame(self, f):
        i = max(k for k, a in enumerate(self.at[:-1]) if a <= f); s = self.s[i]; g = f - self.at[i]; d, covered, kind = s.draw(g); d = np.clip(d, 0, 255); d = d if kind == "none" else lens(d, kind, low=s.low); s.overlay(d, g)
        out = g in s.flashes or (g == s.n - 1 and i + 1 < len(self.s) and self.s[i + 1].flash); in_ = g - 1 in s.flashes or (g == 0 and i > 0 and s.flash)
        d = flash_out(d) if out else flash_in(d, covered) if in_ else s.after(d, g) if hasattr(s, "after") else d
        s.top(d, g, out or in_); return np.clip(grain(d, 4000 + f, s.grain) + .5, 0, 255).astype(np.uint8)


_film = None


def _start(build): global _film; _film = build()
def _one(f): return _film.frame(f)


def render(build, out, first=0, last=None, workers=None, sound=None, crf=14):
    """build: a function without arguments, at the top level of your script, that returns the Film. out: an .mp4, or a folder for PNG frames. Call it under  if __name__ == "__main__":"""
    n = build().n; last = n - 1 if last is None else last; workers = workers or max(min((os.cpu_count() or 4), 6), 1); mp4 = out.lower().endswith(".mp4"); p = None
    if mp4:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H), "-r", "30", "-i", "-"] + (["-i", sound, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k"] if sound else []) + ["-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-g", "15", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    else: os.makedirs(out, exist_ok=True)
    with Pool(workers, _start, (build,)) as pool:
        for f, x in zip(range(first, last + 1), pool.imap(_one, range(first, last + 1), 1)):
            if mp4: p.stdin.write(x.tobytes())
            else: cv2.imwrite("%s/%04d.png" % (out, f), x, [cv2.IMWRITE_PNG_COMPRESSION, 2])
            if f % 30 == 0: print("%d / %d" % (f, last), end="  ", flush=True)
    if mp4:
        p.stdin.close()
        if p.wait(): sys.exit("ffmpeg could not write " + out)
    print("\n%s: %d frames" % (out, last - first + 1))
