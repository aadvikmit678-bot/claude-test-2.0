"""Part 2 (VO 13.86-20.64 s: "Back in 2002, this college dropout walks into Roc-A-Fella in a pink polo, in front of street
guys who want his beats, not him.") in the language of reel DhBNYoMzA9C.     python3 tools/prep_b.py split year drop ...
That reel is 24 fps with every frame moving and After Effects motion blur; here 30 fps, moves averaged over SUB sub-frames.
Its eases: what is left of a move shrinks to about 0.79 per frame at 24 fps, 0.83 at 30. Its dot screen (5 px square lattice)
lies over the type too, so it is laid in the browser, not here."""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look as L
from look import W, H
OUT = os.path.join(L.HERE, '..', 'assets', 'clips'); FONTS = os.path.join(L.HERE, '..', 'assets', 'fonts'); ST = os.path.join(L.SRC, 'work', 'st')
SUB, SHUT = 9, 0.62
rgb = lambda n: cv2.cvtColor(cv2.imread(os.path.join(ST, n)), cv2.COLOR_BGR2RGB).astype(np.float32)
rgba = lambda n: cv2.cvtColor(cv2.imread(os.path.join(ST, n), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32)
ease = lambda n, n0, r=0.83: 1.0 if n <= n0 else r ** (n - n0)          # what is left of a move that started at n0
WHITE = np.float32([250, 251, 247])


def mb(fn, n, moving=True):
    """the picture at frame n, blurred by its own movement"""
    if not moving: return fn(n)
    return sum(fn(n + SHUT * (i / (SUB - 1) - 0.5)) for i in range(SUB)) / SUB


def fin(im, k, soft=9.0, fr=0.8, g=3.5): return L.lens(im + L.grain(k, g), soft, fr)
_t = np.radians(30); _u, _v = L.xx * np.cos(_t) + L.yy * np.sin(_t), -L.xx * np.sin(_t) + L.yy * np.cos(_t); DOT = np.cos(2 * np.pi * _u / 5.01) + np.cos(2 * np.pi * _v / 5.01)     # that reel's screen: square, 30 degrees, 5 px
def pop(im, exp=1.0, con=1.32, sat=1.08, warm=0.12, green=0.08, lift=2, teal=0.2, hi=None): return L.grade(im, exp, sat, warm, green, lift=lift, contrast=con, teal=teal, hi=hi)


def clip(name, f0, f1, fn):
    print(name, L.write(os.path.join(OUT, name + '.mp4'), (np.clip(fn(n), 0, 255) for n in range(f0, f1)), crf=11), 'frames', flush=True)


def warp(src, s, x, y, bg=None, rot=0.0, border=cv2.BORDER_CONSTANT):
    """src scaled by s with its top left at x, y"""
    m = np.float32([[s, 0, x], [0, s, y]])
    if rot: r = cv2.getRotationMatrix2D((x + src.shape[1] * s / 2, y + src.shape[0] * s / 2), rot, 1); m = (np.vstack([r, [0, 0, 1]]) @ np.vstack([m, [0, 0, 1]]))[:2].astype(np.float32)
    return cv2.warpAffine(src, m, (W, H), flags=cv2.INTER_AREA if s < 0.55 else cv2.INTER_LINEAR if s > 4 else cv2.INTER_CUBIC, borderMode=border, borderValue=0)


def crop(f, b): h, w = f.shape[:2]; return f[int(b[1] * h):int(b[3] * h), int(b[0] * w):int(b[2] * w)].astype(np.float32)


class Clip:                                                  # a source stretch, cropped, played at `speed`
    def __init__(s, key, t0, t1, box=(0, 0, 1, 1), width=None): s.s = L.Shot(key, t0, t1, width); s.b = box; s.t0 = t0
    def at(s, t): return crop(s.s.at(t), s.b)
    def smooth(s, t):                                        # between two source frames
        T = s.s.t; i = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2)); a = float(np.clip((t - T[i]) / (T[i + 1] - T[i]), 0, 1)); return crop(s.s.f[i], s.b) * (1 - a) + crop(s.s.f[i + 1], s.b) * a


# ==== "in"   f421-426   four pictures of 2002, white first (the reference's 9.71-10.12 s)
def split():
    P = [Clip('doc_fashion', 435.85, 436.9, (0.30, 0, 1, 1)), Clip('ttw_full', 164.3, 165.4, (0.24, 0.02, 0.97, 0.98)), Clip('doc_fashion', 348.2, 349.4, (0.0, 0.0, 1, 1)), Clip('jeen_roc', 2.0, 3.2, (0.17, 0.02, 0.83, 0.98))]; ay = [.14, .30, .36, .22]
    T = [435.95, 164.55, 348.4, 2.15]; box = [(0, 0), (960, 0), (0, 540), (960, 540)]; on = [421, 422, 424, 423]; white = {421: (1,), 422: (3,), 423: (2,)}
    def cell(i, n):
        f = pop(P[i].at(T[i] + (n - 421) / 30), [0.74, .88, .84, 0.72][i], 1.24)
        def one(u): return _cell(f, [-1, 1, -1, 1][i] * 190 * ease(u, on[i], 0.62) * (u < on[i] + 7), ay[i])
        return mb(one, n, n < on[i] + 4)
    def _cell(f, dx, a):
        s = max(960 / f.shape[1], 540 / f.shape[0]) * 1.06; m = np.float32([[s, 0, 480 - f.shape[1] * s / 2 + dx], [0, s, -(f.shape[0] * s - 540) * a]]); return cv2.warpAffine(f, m, (960, 540), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    def fn(n):
        im = np.zeros((H, W, 3), np.float32)
        for i, (x, y) in enumerate(box):
            if i in white.get(n, ()): im[y:y + 540, x:x + 960] = WHITE
            elif n >= on[i]: im[y:y + 540, x:x + 960] = cell(i, n)
        return fin(im, n)
    clip('b2', 421, 426, fn)


# ==== "2002"   f426-453   the reference's "2020": the number stands still, the pictures cut under it on his voice
#                 "two" 426, "thou-" 430, "-sand" 436, "two" 441, the pause 448. The pictures themselves do not zoom or drift
def year():
    P = [(426, Clip('ttw_full', 158.4, 159.6, (0.09, 0.0, 0.94, 0.97)), 158.7, .5, .40, 1.05), (430, Clip('jeen_roc', 8.6, 9.8, (0.15, 0.10, 0.83, 0.90)), 8.85, .5, .36, 1.12),
         (436, Clip('doc_fashion', 266.0, 266.8, (.15, 0, .86, .92)), 266.1, .5, .40, 1.0), (441, Clip('doc_fashion', 589.2, 590.2, (.14, 0, .72, .60)), 589.4, .5, .38, .98), (448, Clip('scenepack', 64.6, 65.6, (.135, .02, .85, .98)), 64.9, .5, .34, .92)]
    def fn(n):
        i = max(j for j, p in enumerate(P) if n >= p[0]); f0, c, t, cx, cy, e = P[i]; f = c.at(t + (n - f0) / 30); im = L.place(f, cx, cy, 1.05); im = pop(im, e, 1.34, 1.02, hi=(0.55, 0.62))
        if n < 429: im = cv2.GaussianBlur(im, (0, 0), [26, 13, 5][n - 426])
        return fin(L.well(im, 0.26, 960, 545, 1100, 420), n)
    clip('b3', 426, 453, fn)


# ==== "this college dropout"   f453-485   the white cells, the slide in, the two negatives, the cut-out
GX, GY = [0, 450, 1290, 1920], [0, 367, 785, 1080]


def bear_mask():
    """Kanye and the bear's head: the matte lost the bear, so its outline is found on the red wall (GrabCut from a rough outline)"""
    p = os.path.join(ST, 'bear_mask.png')
    if os.path.exists(p): return cv2.imread(p, 0).astype(np.float32) / 255
    im = cv2.imread(os.path.join(ST, 'S_bear.png')); a = cv2.imread(os.path.join(ST, 'S_bear_cut.png'), cv2.IMREAD_UNCHANGED)[..., 3]; k = 1280 / 1010
    out = np.int32(np.float32([(72, 300), (92, 266), (150, 258), (196, 285), (240, 262), (328, 250), (332, 228), (352, 206), (400, 208), (436, 246), (440, 300), (470, 360), (506, 430), (492, 500), (476, 540), (474, 610), (452, 655), (380, 672), (318, 676), (318, 720), (240, 720), (238, 650), (212, 632), (190, 594), (136, 544), (120, 480), (124, 450), (92, 424), (76, 360)]) * k)
    core = np.int32(np.float32([(100, 310), (150, 285), (200, 320), (250, 285), (330, 275), (420, 320), (470, 420), (470, 500), (440, 600), (330, 640), (230, 600), (170, 530), (150, 450), (115, 400)]) * k)
    m = np.full(im.shape[:2], cv2.GC_BGD, np.uint8); m[a > 8] = cv2.GC_PR_BGD; z = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(z, [out], 1); m[z > 0] = cv2.GC_PR_FGD; z[:] = 0; cv2.fillPoly(z, [core], 1); m[z > 0] = cv2.GC_FGD; m[a > 235] = cv2.GC_FGD
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); wall = ((hsv[..., 0] < 7) | (hsv[..., 0] > 172)) & (hsv[..., 1] > 190) & (hsv[..., 2] > 90); wall = cv2.erode(wall.astype(np.uint8), np.ones((5, 5))) > 0; m[wall & (a < 60) & (m != cv2.GC_FGD)] = cv2.GC_BGD
    cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); g = ((m == 1) | (m == 3)).astype(np.uint8)
    g = cv2.morphologyEx(cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((9, 9))), cv2.MORPH_OPEN, np.ones((7, 7))); c, lab, st, _ = cv2.connectedComponentsWithStats(g); g = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    h = 1 - g; c, lab, st, _ = cv2.connectedComponentsWithStats(h)
    for i in range(1, c):
        if st[i, 4] < 6000: g[lab == i] = 1
    g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 2.2); g = np.clip((g - 0.42) / 0.3, 0, 1); cv2.imwrite(p, (g * 255).astype(np.uint8)); return g


def poster(im, n=5):
    """the reference's cut-out skin: flat tones"""
    a = np.clip(im, 0, 255).astype(np.uint8)
    for _ in range(2): a = cv2.bilateralFilter(a, 9, 40, 9)
    a = a.astype(np.float32); l = a.max(2, keepdims=True) + 1; q = (np.floor(l / 255 * n) + 0.5) / n * 255; q = cv2.GaussianBlur(q, (0, 0), 0.8)[..., None] if q.ndim == 3 else q; return a * (0.45 + 0.55 * q / l)


def drop():
    src = rgb('S_bear.png'); m = bear_mask(); s = 1.25; X, Y = -84, -6; pad = 420
    strip = src[:, 1062:]; wide = np.concatenate([src] + [strip[:, ::-1] if i % 2 == 0 else strip for i in range(6)], 1)[:, :1280 + pad + 400]      # the wall goes on to the right
    raw = pop(wide, 1.0, 1.18, 1.0, 0.05, 0.0, teal=0)
    M = cv2.copyMakeBorder(m, 0, 0, 0, pad + 400, cv2.BORDER_CONSTANT, value=0)
    fg = poster(pop(wide, 1.12, 1.30, 1.12, 0.10, 0.0, teal=0)); wall = wide.mean(2, keepdims=True); wall = cv2.GaussianBlur(wall, (0, 0), 1.0)[..., None]; wall = np.clip((wall - 40) * 1.5 + 60, 0, 255) * np.float32([1, 1, .98])
    big = lambda a, dx=0, dy=0, z=1.0: warp(a, s * z, X + dx + (1 - z) * 640, Y + dy + (1 - z) * 420, border=cv2.BORDER_REFLECT)
    slide = lambda u: -980 * ease(u, 453.4, 0.735)
    def white(n):                                            # cells that are white at frame n, cells that already show the picture
        order = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)]; k = n - 453; return ({order[k]} if k < 9 else set()) | ({(2, 0)} if n == 458 else set()), set(order[:k])
    SET = lambda n: .060 * ease(n, 465, .66) if n < 478 else 0.0
    def cut(n):
        z = 1 + SET(n); A = np.clip(big(M, z=z), 0, 1); fgz = big(fg, z=z)
        d = cv2.dilate((A > .5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (43, 43))); e = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 5); e = np.clip((e - .46) / .14, 0, 1)
        w = big(wall, z=1 + .45 * SET(n)); vg = 1.02 - 0.86 * L.smooth(0.10, 1.25, np.hypot((L.xx - 800) / 1150, (L.yy - 250) / 900)); w = w * (0.30 + 1.42 * np.maximum(vg, 0)[..., None]) * (1 - 0.66 * L.smooth(1010, 1330, L.xx) * L.smooth(90, 470, L.yy))[..., None]; w = w * (1 + .062 * DOT[..., None])
        sh = cv2.GaussianBlur(e, (0, 0), 26); w = w * (1 - .45 * sh[..., None]); out = w * (1 - e[..., None]) + WHITE * e[..., None]; return out * (1 - A[..., None]) + fgz * A[..., None]
    def fn(n):
        if n < 462:
            pic = mb(lambda u: big(raw, slide(u)), n); im = np.zeros((H, W, 3), np.float32); wh, sh = white(n)
            for (r, c) in sh: im[GY[r]:GY[r + 1], GX[c]:GX[c + 1]] = pic[GY[r]:GY[r + 1], GX[c]:GX[c + 1]]
            if n == 454: im[:GY[1], :GX[1]] = L.over(pic, .9)[:GY[1], :GX[1]]
            for (r, c) in wh: im[GY[r]:GY[r + 1], GX[c]:GX[c + 1]] = WHITE
            return fin(im, n, 7)
        if n < 465: im = big(raw, slide(n)); return fin(L.neg(im) if n in (462, 464) else im, n, 7)
        return fin(mb(cut, n, True) if n < 471 else cut(n), n, 6, .22, 2.5)
    clip('b4', 453, 485, fn)


# ==== "walks"   f485-493   the Roc-A-Fella corridor, black on white
def walks():
    c = Clip('jeen_roc', 76.85, 77.62, (0.15, 0.0, 0.84, 0.72))
    def base(n):
        f = c.smooth(76.95 + (n - 485) / 30 * 1.9); l = cv2.GaussianBlur(f.max(2), (0, 0), 1.5); q = np.clip((l - 40) / 30, 0, 1); q = q * q * (3 - 2 * q); h, w = q.shape; u = np.arange(w) / w; q = np.maximum(q, 0.92 * L.smooth(.60, .70, u)[None] * (l > 24)); return q[..., None] * WHITE
    def fn(n):
        f = base(n); im = mb(lambda u: warp(f, 1920 / f.shape[1] * 1.22, -150 + 210 * ease(u, 484.6, .60), -40, border=cv2.BORDER_REFLECT), n)
        if n < 488: im = im * .7 + cv2.blur(im, (1, 1)) * .3
        return fin(im, n, 8, .6, 3)
    clip('b5', 485, 493, fn)


# ==== "into Roc-A-Fella"   f493-517   six pages, the name marked at the same place on each
def ft(f, s, wght=None):
    o = ImageFont.truetype(os.path.join(FONTS, f), s)
    if wght: o.set_variation_by_axes([wght])
    return o


def page(kind, before, after, over_, under, size=150, pitch=None, small=54, cy=544, head=None, note=None):
    """one page: the line with the marked name through the middle, lines over and under it"""
    term = kind == 'term'; dark = kind != 'light'; ground = {'term': (3, 9, 6), 'dark': (6, 7, 6), 'light': (249, 249, 243)}[kind]; ink = {'term': (62, 178, 92), 'dark': (222, 224, 214), 'light': (28, 28, 24)}[kind]
    F = ft('SpaceMono-Regular.ttf', size) if term else ft('Gelasio-VF.ttf', size, 400); f = ft('JetBrainsMono-VF.ttf', small, 400) if term else ft('Gelasio-VF.ttf', small, 400); it = ft('Gelasio-Italic-VF.ttf', 34, 400)
    im = Image.new('RGB', (W, H), ground); d = ImageDraw.Draw(im); nm = 'Roc-A-Fella'; w = F.getlength(nm); x = 700; b = cy + size * .33
    a = F.getbbox('Rf', anchor='ls'); px, py = size * .05, size * .13; box = (x - px, b + a[1] - py, x + w + px, b + size * .16 + py * .55)
    d.text((x - F.getlength(before), b), before, font=F, fill=ink, anchor='ls'); d.text((x + w, b), after, font=F, fill=ink, anchor='ls')
    d.rectangle(box, fill=(246, 244, 62)); d.text((x, b), nm, font=F, fill=(12, 14, 10), anchor='ls')
    if pitch:                                                 # a page seen close: the lines above and below at the same size
        for j, t in enumerate(over_): d.text((x - F.getlength(before) + 0, b - pitch * (len(over_) - j)), t, font=F, fill=ink, anchor='ls')
        for j, t in enumerate(under): d.text((x - F.getlength(before) + 0, b + pitch * (j + 1)), t, font=F, fill=ink, anchor='ls')
    else:
        dim = tuple(int(c * .8 + g * .2) for c, g in zip(ink, ground)); x0 = max(70, x - F.getlength(before)); x1 = x0 if not term else -70
        for j, t in enumerate(over_): d.text((x1, 60 + j * small * 1.6), t, font=f, fill=dim, anchor='ls')
        for j, t in enumerate(under): d.text((x1, 912 + j * small * 1.6), t, font=f, fill=dim, anchor='ls')
        if head: d.text((x0, box[1] - 74), head, font=ft('JetBrainsMono-VF.ttf', 30, 400) if term else it, fill=dim, anchor='ls')
        if note: d.text((x0, box[3] + 92), note, font=ft('JetBrainsMono-VF.ttf', 30, 400) if term else it, fill=dim, anchor='ls')
        if not term: d.line((x0, box[3] + 150, x0 + 1000, box[3] + 150), fill=tuple(int(c * .25 + g * .75) for c, g in zip(ink, ground)), width=2)
    a = np.asarray(im, np.float32); g = np.float32(ground); u = L.xx / W; keep = np.maximum(1 - .86 * L.smooth(.70, 1.0, u) - .80 * L.smooth(.10, .0, u), 0)[..., None]
    hl = np.zeros((H, W, 1), np.float32); hl[int(box[1]):int(box[3]) + 1, int(box[0]):int(box[2]) + 1] = 1; soft = cv2.GaussianBlur(a, (0, 0), 7); k = (np.maximum(L.smooth(.60, .92, u), L.smooth(.16, .04, u)) * (np.abs(L.yy - cy) > (0 if pitch else size)) + 0)[..., None]; k = np.maximum(k, L.smooth(.72, 1.0, u)[..., None])
    a = (a * (1 - k) + soft * k) * (1 - hl) + a * hl; a = g + (a - g) * np.maximum(keep, hl)
    if term: a = a * (1 - .20 * ((L.yy % 6) < 2))[..., None]
    a = a + (np.exp(-((L.yy - cy + 34) / 1.2) ** 2) * (46 if dark else -70) * (1 - np.abs(u - .5) * 1.5).clip(0, 1))[..., None] * (1 - hl)      # the scan line
    if not dark: a = a * (1 - .13 * L.smooth(.75, 1.35, L.R))[..., None]
    return a


def pages():
    # every line here is documented: in-house producer (Come Home with Me, 2002), first Roc beat on The Truth (2000), four of the
    # thirteen songs on The Blueprint (11 Sep 2001), the office visit (jeen-yuhs), "a producer first" (Jay-Z), the album in Feb 2004
    P = [page('term', '', ' records', ['came up in chicago. in-house producer for the label. his first beat there', 'was in 2000. beats for jay-z. beanie sigel. cam\'ron. the blueprint came', 'out in september 2001 and he had made four of its songs. in 2002 he came'], ['back to the office to play them his own. he rapped over it himself. they', 'knew the beats already. this time he was not there to sell them a beat.'], size=112, small=48, head='kanye@chicago:~$ cat credits.txt'),
         page('dark', 'for ', ' Records,', ['By then he was', 'an in-house producer'], ['behind four of the beats', 'on The Blueprint.'], pitch=256, size=158),
         page('light', '', ' saw a producer.', ['He carried his music from room to room in the office and', 'played it for anyone in the building who would listen.'], ['The label already knew him well. It knew him as the man', 'who made the beats, and beats were what it wanted from him.'], size=150, small=56, head='New York, 2002'),
         page('term', 'for ', '.', ['this can\'t be life. izzo (h.o.v.a.). takeover. heart of the city. never', 'change. all of them produced by kanye west. grep: "rapper": no matches in', 'the credits. grep: "producer": every one of them. see also: soul samples,'], ['pitched up. credits for 2000 and 2001. no solo album yet and no release', 'date. the college dropout: february 2004. it was still two years away.'], size=112, small=48, head='kanye@chicago:~$ grep -r "west" ./tapes'),
         page('light', 'At ', ' he was', ['They wanted his beats.', 'The beats were selling.'], ['the producer in the room.', 'He rapped anyway.'], pitch=256, size=158),
         page('dark', '', ' hesitated.', ['White tees, chains and throwback jerseys were the look in', 'that building, and he had not come dressed for it.'], ['He came in dressed like a student on his way to a lecture', 'and told them that he was not only a producer but a rapper.'], size=150, small=56, head='The offices, Manhattan')]
    def fn(n):
        i = min(5, (n - 493) // 4); z = 1.0 + 0.0016 * ((n - 493) % 4); a = P[i]; m = np.float32([[z, 0, 960 * (1 - z)], [0, z, 544 * (1 - z)]]); a = cv2.warpAffine(a, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return a + L.grain(n, 2.5)
    clip('b6', 493, 517, fn)


# ==== "in a pink polo"   f517-551   two close looks at the cloth, then the pull back
def pink_mask():
    a = rgba('S_pink_cut.png')[..., 3] / 255; k = 1280 / 758; z = np.zeros(a.shape, np.float32)
    cv2.fillPoly(z, [np.int32(np.float32([(100, 640), (172, 648), (226, 566), (243, 575), (238, 720), (100, 720)]) * k)], 1.0); a = a * (1 - cv2.GaussianBlur(z, (0, 0), 1.5)); return np.clip((cv2.GaussianBlur(a, (0, 0), .8) - .25) / .6, 0, 1)


def pink_scene():                                             # Kanye on a clean wall, wide enough for any framing
    s = rgb('S_pink.png'); m = pink_mask()[..., None]; h, w = s.shape[:2]; X = 420; y, x = np.mgrid[0:h, 0:w + 2 * X].astype(np.float32); wall = 226 - 58 * L.smooth(.15, 1.3, np.hypot((x - w / 2 - X) / 1050, (y - 420) / 900)); wall = wall[..., None] * np.float32([1.0, .995, .97])
    g = pop(s, 1.14, 1.08, 1.06, 0.04, 0.0, teal=0); M = cv2.copyMakeBorder(m, 0, 0, X, X, cv2.BORDER_CONSTANT, value=0); G = cv2.copyMakeBorder(g, 0, 0, X, X, cv2.BORDER_CONSTANT, value=0)
    sh = cv2.GaussianBlur(M, (0, 0), 26); sh = np.roll(sh, 26, 1); wall = wall * (1 - .30 * sh[..., None]); M = M[..., None]; return wall * (1 - M) + G * M, M[..., 0], X


def polo():
    S, M, X = pink_scene(); s0, fx, fy = 1.46, X + 655, 372; c = Clip('doc_rise', 875.1, 875.9, (.0, .0, .68, .68))      # 2003, in his closet; the same framing as the picture in guys()
    def pink(u): s = s0 * (1 + .045 * ease(u, 524, .62)); return warp(S, s, 960 - fx * s, 540 - fy * s, border=cv2.BORDER_REPLICATE)
    def fn(n):
        if n < 524: im = pop(L.place(c.at(875.25 + (n - 517) / 30), .5, .45, 1.02), .92, 1.30, .98, .10, hi=(.62, .55)); return fin(L.well(im, .34, 960, 860, 620, 200), n, 9)
        return fin(mb(pink, n) if n < 530 else pink(600), n, 9)
    clip('b7', 517, 551, fn)


# ==== "in front of street guys"   f551-577   he is a small picture in front of them; then them
def framed(c, exp=1.0, con=1.28, sat=1.0): return pop(c, exp, con, sat)


def guys():
    S, M, X = pink_scene(); s0, cx0, cy0 = 1.46, X + 655, 372; x0, y0 = cx0 - 960 / s0, cy0 - 540 / s0; card = cv2.resize(S[int(y0) if y0 > 0 else 0:int(y0 + 1080 / s0), int(x0):int(x0 + 1920 / s0)], (1920, 1080), interpolation=cv2.INTER_CUBIC)
    duo = pop(rgb('S_duo.png')[0:1000], .86, 1.22, 1.0, hi=(.42, .45)); nel = framed(crop(L.Shot('doc_fashion', 457.9, 457.96).f[0], (0, 0, 1, 1)), .95); tim = framed(crop(L.Shot('doc_fashion', 461.0, 461.06).f[0], (0, 0, 1, 1)), .95)
    crew = framed(crop(L.Shot('ttw_full', 135.9, 135.96).f[0], (.03, .03, .97, .97)), 1.1); hats = framed(crop(L.Shot('ttw_full', 172.6, 172.66).f[0], (.04, .06, .97, .97)), .85); trio = framed(crop(L.Shot('ttw_full', 149.0, 149.06).f[0], (.03, .03, .97, .97)), .85); jay = framed(crop(L.Shot('doc_fashion', 424.6, 424.66).f[0], (.14, 0, .80, .76)), 1.5)
    def draw(im, src, w, cx, cy, dim=1.0, soft=0.0):
        s = w / src.shape[1]; a = warp(src, s, cx - w / 2, cy - src.shape[0] * s / 2); m = warp(np.ones(src.shape[:2], np.float32), s, cx - w / 2, cy - src.shape[0] * s / 2)[..., None]
        if soft: a = cv2.GaussianBlur(a, (0, 0), soft); m = cv2.GaussianBlur(m, (0, 0), soft)[..., None]; return im * (1 - m) + a * dim
        return im * (1 - m) + a * m * dim
    # A: the camera pulls back from his picture; the others stand further back (their place at rest: centre x, y, width; depth)
    back = [(duo, 330, 300, 620, 1.5, .85), (nel, 1590, 250, 640, 1.9, .8), (tim, 1500, 860, 700, 1.3, .8), (hats, 300, 900, 560, 1.7, .8), (crew, 930, 70, 640, 2.1, .9)]
    def A(u):
        e = ease(u, 550.6, .80); D = 2.45 - 1.45 * e; im = np.zeros((H, W, 3), np.float32)
        for src, x, y, w, z, dim in sorted(back, key=lambda b: -b[4]):
            k = (z + 2.45) / (z + D); im = draw(im, src, w * k, 960 + (x - 960) * k, 545 + (y - 545) * k, dim)
        return draw(im, card, 1920 / D, 960, 540 + 40 * (1 - e))
    # B: "street guys": close on them, out of focus, then their picture with more of them around it in the dark
    around = [(crew, 330, 130, 760, .85), (trio, 1640, 210, 660, .75), (hats, 210, 800, 600, .75), (tim, 1680, 880, 720, .8), (nel, 960, 1080, 560, .6)]
    def B(u):
        e = ease(u, 561.6, .80); k = 1 + 2.2 * e; im = np.zeros((H, W, 3), np.float32)
        for src, x, y, w, dim in around: kk = 1 + 1.15 * e; im = draw(im, src, w * kk, 960 + (x - 960) * kk, 540 + (y - 540) * kk, dim)
        return draw(im, duo, 1010 * k, 960 - 252 * e, 548 + 330 * e)
    def fn(n):
        if n < 562: return fin(mb(A, n, n < 561), n, 9)
        im = L.well(mb(B, n, n < 575), .52, 960, 590, 560, 210); b = [15, 9, 5, 2.4, 1][n - 562] if n < 567 else 0; return fin(cv2.GaussianBlur(im, (0, 0), b) if b else im, n, 9)
    clip('b8', 551, 577, fn)


# ==== "who want his beats"   f577-605   Jay-Z and Kanye across the dark; the white shape, the negative, then him at the keys
def beats():
    jz = Clip('doc_fashion', 421.65, 422.9, (.125, .03, .70, .765)); kb = Clip('doc_fashion', 518.75, 520.5, (0, 0, 1, 1)); os.makedirs(os.path.join(ST, 'kb'), exist_ok=True)
    def fade(a, l=.0, r=.0, b=.0, t=.0):                       # a picture that melts into black at its sides
        h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x / w, y / h; k = np.ones((h, w), np.float32)
        if l: k *= L.smooth(0, l, u)
        if r: k *= L.smooth(0, r, 1 - u)
        if b: k *= L.smooth(0, b, 1 - v)
        if t: k *= L.smooth(0, t, v)
        return a * k[..., None]
    def duoshot(n):
        a = fade(pop(jz.at(421.7 + (n - 577) / 30), 1.15, 1.25, .95, .1), .02, .10, .22); b = fade(pop(crop(kb.s.at(518.8 + (n - 577) / 30), (.52, .05, .838, .70)), 1.0, 1.3, .95, .1), .34, .10, .22, .06)
        def one(u): k = 1 + .34 * ease(u, 577, .66); q = lambda im, s, x, y: warp(im, s * k, 960 + (x - 960) * k, 540 + (y - 540) * k); return q(a, 1.72, -215, 118) + q(b, 2.30, 1150, 24)
        return mb(one, n, n < 588)
    def keys(n):
        f = pop(crop(kb.s.at(518.9 + (n - 589) / 30), (.157, .0, .838, 1.0)), 1.04, 1.28, 1.0, .1); h, w = f.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x / w, y / h
        k = np.maximum(.012 + .988 * L.smooth(.36, .58, u), .75 * L.smooth(.66, .82, v + .10 * u) * L.smooth(.0, .22, u)); f = f * (k * L.smooth(0, .03, 1 - u))[..., None]
        return warp(f, 1.98, 1960 - w * 1.98, -205)
    desk = Clip('doc_incredible', 210.2, 211.0, (.12, .05, .90, .83))
    def faders(n):                                           # leaning over the mixing desk
        f = pop(L.place(desk.at(210.4 + (n - 596) / 30), .5, .5, 1.02), 1.42, 1.22, .95, .1); return f * (1 - .80 * L.smooth(.60, .10, L.xx / W) * L.smooth(.92, .55, L.yy / H))[..., None]
    def hands(n):                                            # his hands on the keys, close
        f = pop(L.place(crop(kb.s.at(519.25 + (n - 601) / 30), (.27, .44, .80, .97)), .5, .55, 1.0), 1.30, 1.30, 1.0, .1); return f * (.10 + .90 * L.smooth(.16, .62, L.xx / W + .22 * (L.yy / H - .5)))[..., None]
    def shape():                                             # Kanye's outline in the two-shot
        p = os.path.join(ST, 'kb', 'k.png'); q = p.replace('k.png', 'k_cut.png')
        if not os.path.exists(q): cv2.imwrite(p, cv2.cvtColor(np.clip(crop(kb.s.at(519.15), (.30, 0, .838, 1.0)) * 1.25, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)); os.system(f'cd {L.HERE}/.. && npx --yes hyperframes@0.10.43 remove-background {p} -o {q} > /dev/null 2>&1')
        a = cv2.imread(q, cv2.IMREAD_UNCHANGED)[..., 3].astype(np.float32) / 255; full = np.zeros((720, 1280), np.float32); full[:a.shape[0], 384:384 + a.shape[1]] = a; return crop(full, (.52, .05, .838, .70))
    K = np.clip((cv2.GaussianBlur(shape(), (0, 0), 1.2) - .35) / .3, 0, 1); sil = lambda: warp(K, 2.30, 1150, 24)[..., None]
    def fn(n):
        if n < 588: return fin(duoshot(n), n, 8)
        if n == 588: m = sil(); return fin(duoshot(n) * (1 - m) + WHITE * m, n, 5)
        if n == 589: m = sil(); return fin(L.neg(duoshot(n)) * (1 - m) + 4 * m, n, 5)
        if n == 590: return fin(L.neg(duoshot(n)), n, 5)
        return fin(keys(n) if n < 596 else faders(n) if n < 601 else hands(n), n, 9)
    clip('b9', 577, 605, fn)


# ==== "not"   f605-612   the white wall; "him"   f612-632   Kanye alone in the dark, his fingers at his temples (doc_rise 15:35, 2005)
def him():
    rng = np.random.default_rng(8); pap = np.ones((H, W, 3), np.float32) * WHITE; n1 = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 60); pap += (n1 / n1.std() * 1.6)[..., None]
    for x, y0, y1, a in ((1382, 0, 380, 14), (1390, 330, 1080, 9), (610, 500, 640, 6)): pap[y0:y1, x:x + 3] -= a
    for y, x0, x1, a in ((516, 380, 1500, 6), (742, 900, 1240, 8)): pap[y:y + 2, x0:x1] -= a
    pap = cv2.GaussianBlur(pap, (0, 0), 1.0); c = Clip('doc_rise', 934.9, 936.4)
    def man(n):
        f = c.smooth(935.25 + (n - 612) / 30); h, w = f.shape[:2]; f = np.clip(f - 5, 0, 255); f = pop(f, 1.10, 1.26, .96, .10, .02, lift=1); y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x / w, y / h
        f = f * (L.smooth(.02, .16, u) * L.smooth(.0, .14, 1 - u) * (1 - .55 * L.smooth(.62, 1.02, v)))[..., None]
        def one(q): s = 1.13 * (1 + .055 * ease(q, 612, .62)); return warp(f, s, 1322 - .425 * w * s, 452 - .30 * h * s)
        return mb(one, n) if n < 618 else one(700)
    def fn(n): return fin(pap.copy(), n, 4, .3, 2) if n < 612 else fin(man(n), n, 8)
    clip('b10', 605, 632, fn)


if __name__ == '__main__':
    for t in sys.argv[1:] or ['split', 'year', 'drop', 'walks', 'pages', 'polo', 'guys', 'beats', 'him']: globals()[t]()
