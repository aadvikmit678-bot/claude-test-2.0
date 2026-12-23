"""Part 2 again (v4): the pictures of film frames 414-632 along the one camera of motion_b.py.     python3 -I tools/prep_d.py year drop ...
Sources, looks and pages are prep_b.py's; here nothing settles on its own: every picture rides the shared move, blurred by it."""
import math, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw
cv2.setNumThreads(1)                                         # before any fork: its own threads do not survive one
import look as L, motion_b as M
import prep_b as P
from prep_b import W, H, Clip, crop, poster, pop, rgb, warp, WHITE
SUB = 7
_FN = None
def _one(n): cv2.setNumThreads(1); return np.clip(_FN(n), 0, 255).astype(np.uint8)
def clip(name, f0, f1, fn):
    global _FN; _FN = fn
    with mp.get_context('fork').Pool(4) as pool: print(name, L.write(os.path.join(P.OUT, name + '.mp4'), pool.imap(_one, range(f0, f1)), crf=11), 'frames', flush=True)
def u8(a): return a if a.dtype == np.uint8 else np.clip(a, 0, 255).astype(np.uint8)
def mb(fn, n, speed=99, fine=False):                                      # blurred by the camera's own movement (a 223 degree shutter)
    if fine:                                                  # a fast pull-back over a face: many steps, fading at both ends, so that eyes and teeth do not double
        w = 1 - .95 * np.abs(np.linspace(-1, 1, 25)); acc = None
        for t, q in zip(np.linspace(-.44, .44, 25), w / w.sum()): a = fn(n + t); acc = np.zeros(a.shape, np.float32) if acc is None else acc; cv2.scaleAdd(np.float32(a), float(q), acc, acc)
        return acc
    k = 1 if speed < 2.5 else SUB if speed > 12 else 4
    if k == 1: return np.float32(fn(n))
    acc = None
    for i in range(k): a = fn(n + M.SHUT * (i / (k - 1) - .5)); acc = np.zeros(a.shape, np.float32) if acc is None else acc; cv2.accumulate(a, acc)
    return acc / k
def fin(im, k, soft=9.0, fr=.8, g=3.5):                       # prep_b's lens and grain, the soft part worked out at a quarter of the size
    im = np.float32(im) + L.grain(k, g); s = L.split(im); a = im + (s - im) * (L.M_FRINGE * fr); b = cv2.resize(cv2.GaussianBlur(cv2.resize(s, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), soft / 4), (W, H), interpolation=cv2.INTER_CUBIC); return a + (b - a) * (L.M_SOFT * fr)
def tiled(f, zoom, dx=0.0, dy=0.0, cx=.5, cy=.5):             # a picture covering the frame, its edges mirrored on (the reference's tile)
    h, w = f.shape[:2]; s = max(W / w, H / h) * zoom; return cv2.warpAffine(u8(f), np.float32([[s, 0, W / 2 - cx * w * s + dx], [0, s, H / 2 - cy * h * s + dy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def scaled(im, z, cx=960, cy=540): return cv2.warpAffine(im, np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


BESIDE = (1.30, .300)                                         # close-up and middle of the last picture of 2002, here and under the next one
def number():                                                # the year as the browser sets it (build_b.py): Helvetica Neue Bold 540 px, its halo; for the frames where it leaves under the next picture
    from PIL import Image, ImageDraw
    F = P.ft('HelveticaNeue-Bold.otf', 540); ls = -.02 * 540; q = 960 - (F.getlength('2002') + 3 * ls) / 2; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for ch in '2002': d.text((q, 730), ch, font=F, fill=255, anchor='ls'); q += F.getlength(ch) + ls
    m = np.asarray(im, np.float32) / 255; a = 1 - m
    for bl, o in ((10, .80), (36, .50), (120, .40)): a = a * (1 - o * cv2.GaussianBlur(m, (0, 0), bl / 2))
    return 1 - a


# ==== "Back in 2002"   414-453   four pictures build under the number, then four full ones (v7: one fewer, the others longer); all on one slide to the left
def year():
    C = [Clip('doc_fashion', 435.85, 436.9, (0.30, 0, 1, 1)), Clip('ttw_full', 164.3, 165.4, (0.24, 0.02, 0.97, 0.98)), Clip('doc_fashion', 348.2, 349.4, (0.0, 0.0, 1, 1)), Clip('jeen_roc', 2.0, 3.2, (0.17, 0.02, 0.83, 0.98))]
    T = [435.95, 164.55, 348.4, 2.15]; E = [.74, .88, .84, .72]; ay = [.14, .30, .36, .22]; box = [(0, 0), (960, 0), (0, 540), (960, 540)]; on = [414, 415, 416, 417]; white = {414: 1, 415: 2, 416: 3}      # all four are up when "Back" lands
    Q = [(426, Clip('ttw_full', 158.4, 159.6, (0.09, 0.0, 0.94, 0.97)), 158.7, .40, 1.05), (433, Clip('jeen_roc', 8.6, 9.8, (0.15, 0.10, 0.83, 0.90)), 8.85, .36, 1.12),
         (440, Clip('doc_fashion', 589.2, 590.2, (.14, 0, .72, .60)), 589.4, .38, .98), (447, Clip('scenepack', 64.6, 65.6, (.135, .02, .85, .98)), 64.9, .34, .92)]
    v = cv2.VideoCapture(os.path.join(P.OUT, 's6.mp4')); v.set(cv2.CAP_PROP_POS_FRAMES, 56); last = u8(v.read()[1][..., ::-1] * .82)       # "beat him" slides on under the first pictures: no black
    def four(n):
        im = mb(lambda u: cv2.warpAffine(last, np.float32([[1, 0, M.grid(u) - M.grid(414)], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT), n, 30) if n < 419 else np.zeros((H, W, 3), np.float32)
        for i, (x, y) in enumerate(box):
            if white.get(n) == i: im[y:y + 540, x:x + 960] = WHITE
            elif n >= on[i]:
                f = u8(pop(C[i].at(T[i] + (n - 414) / 30), E[i], 1.24)); s = max(960 / f.shape[1], 540 / f.shape[0]) * 1.06; Y = -(f.shape[0] * s - 540) * ay[i]
                im[y:y + 540, x:x + 960] = mb(lambda u: cv2.warpAffine(f, np.float32([[s, 0, 480 - f.shape[1] * s / 2 + .62 * M.grid(u)], [0, s, Y]]), (960, 540), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), n, .62 * abs(M.grid(n) - M.grid(n + 1)))
        return im
    def fn(n):
        if n < 426: return fin(L.well(four(n), .30, 960, 545, 1100, 420), n)
        i = max(j for j, q in enumerate(Q) if n >= q[0]); f0, c, t, cy, e = Q[i]; z, cx = {426: (1.30, .345), 433: (1.36, .403), 440: (1.30, .395), 447: BESIDE}[f0];        # moved over, so that he stands beside the number and not behind it
        f = u8(pop(c.at(t + (n - f0) / 30), e, 1.34, 1.02, hi=(.55, .62)))
        im = mb(lambda u: tiled(f, z, M.pics(u), 0, cx, cy), n, abs(M.pics(n) - M.pics(n + 1))); return fin(L.well(im, .26, 960, 545, 1100, 420), n)
    clip('b3', 414, 453, fn)


# ==== "this college dropout"   453-485   the white cells open from the right, where the picture comes from; the photograph becomes the
#                 cut-out on the way, on the same slide. The man, the wall and the words are one plate: no zoom
def drop():
    src = rgb('S_bear.png'); m = P.bear_mask(); s = 1.25; X, Y, x0 = -84, -6, -140; cw = 2700; strip = src[:, 1062:]
    wide = np.concatenate([src] + [strip[:, ::-1] if i % 2 == 0 else strip for i in range(8)], 1)[:, :2300]; raw = pop(wide, 1.0, 1.18, 1.0, .05, 0.0, teal=0); Mk = cv2.copyMakeBorder(m, 0, 0, 0, wide.shape[1] - src.shape[1], cv2.BORDER_CONSTANT, value=0)
    big = lambda a: cv2.warpAffine(a, np.float32([[s, 0, X - x0], [0, s, Y]]), (cw, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)         # a plate 2700 wide, its left edge at x0
    xx, yy = np.mgrid[0:H, 0:cw].astype(np.float32)[::-1]; xx = xx + x0; photo = big(raw); fg = big(poster(pop(wide, 1.12, 1.30, 1.12, .10, 0.0, teal=0))); w = cv2.GaussianBlur(wide.mean(2), (0, 0), 1.0)[..., None]; w = big(np.clip((w - 40) * 1.5 + 60, 0, 255) * np.float32([1, 1, .98]))
    A = np.clip(big(Mk), 0, 1); A = A * (xx > X); d = cv2.dilate((A > .5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (43, 43))); e = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 5); e = np.clip((e - .46) / .14, 0, 1)
    vg = 1.02 - .86 * L.smooth(.10, 1.25, np.hypot((xx - 800) / 1150, (yy - 250) / 900)); u_, v_ = xx * math.cos(math.radians(30)) + yy * .5, -xx * .5 + yy * math.cos(math.radians(30)); dt = np.cos(2 * np.pi * u_ / 5.01) + np.cos(2 * np.pi * v_ / 5.01)
    w = w * (.30 + 1.42 * np.maximum(vg, 0)[..., None]) * (1 - .66 * L.smooth(1010, 1330, xx) * L.smooth(90, 470, yy))[..., None]; w = w * (1 + .062 * dt[..., None]); w = w * (1 - .45 * cv2.GaussianBlur(e, (0, 0), 26)[..., None])
    cut = w * (1 - e[..., None]) + WHITE * e[..., None]; cut = u8(cut * (1 - A[..., None]) + fg * A[..., None]); photo = u8(photo)
    view = lambda pl, dx: cv2.warpAffine(pl, np.float32([[1, 0, x0 + dx], [0, 1, 0]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    was = Clip('scenepack', 64.6, 65.8, (.135, .02, .85, .98)); num = number()[..., None]; yr = lambda u: -220 - (M.bear(453) - M.bear(u))       # the last picture of 2002 and its number, still on the move
    def before(n):
        f = pop(was.at(64.9 + (n - 447) / 30), .92, 1.34, 1.02, hi=(.55, .62)); f = u8(L.well(tiled(f, BESIDE[0], 0, 0, BESIDE[1], .34).astype(np.float32), .26, 960, 545, 1100, 420)); num8 = u8(num[..., 0] * 255)
        def one(u): t = np.float32([[1, 0, yr(u)], [0, 1, 0]]); a = cv2.warpAffine(num8, np.float32([[1, 0, yr(u) + M.glide(u)], [0, 1, 0]]), (W, H), flags=cv2.INTER_LINEAR)[..., None].astype(np.float32) / 255; return cv2.warpAffine(f, t, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * (1 - a) + np.float32([251, 253, 248]) * a
        return mb(one, n, 30)
    GX, GY = [0, 630, 1470, 1920], [0, 367, 785, 1080]; order = [(r, c) for r in range(3) for c in (2, 1, 0)]
    def fn(n):
        sp = abs(M.bear(n) - M.bear(n + 1)); pic = mb(lambda u: view(photo if n < 465 else cut, M.bear(u)), n, sp)
        if n < 462:
            im = before(n); k = n - 453
            for r, c in order[:k]: im[GY[r]:GY[r + 1], GX[c]:GX[c + 1]] = pic[GY[r]:GY[r + 1], GX[c]:GX[c + 1]]
            r, c = order[k]; im[GY[r]:GY[r + 1], GX[c]:GX[c + 1]] = WHITE; return fin(im, n, 7)
        if n < 465: return fin(L.neg(pic) if n in (462, 464) else pic, n, 7)
        return fin(pic, n, 6, .22, 2.5)
    clip('b4', 453, 485, fn)


# ==== "walks"   485-493   the Roc-A-Fella corridor, black on white
def walks():
    c = Clip('jeen_roc', 76.85, 77.62, (0.15, 0.0, 0.84, 0.72))
    def base(n):
        f = c.smooth(76.95 + (n - 485) / 30 * 1.9); l = cv2.GaussianBlur(f.max(2), (0, 0), 1.5); q = np.clip((l - 40) / 30, 0, 1); q = q * q * (3 - 2 * q); h, w = q.shape; u = np.arange(w) / w; q = np.maximum(q, 0.92 * L.smooth(.60, .70, u)[None] * (l > 24)); return q[..., None] * WHITE
    def fn(n): f = u8(base(n)); return fin(mb(lambda u: warp(f, 1920 / f.shape[1] * 1.22, -190 + M.hall(u), -40, border=cv2.BORDER_REFLECT), n, abs(M.hall(n) - M.hall(n + 1))), n, 8, .6, 3)
    clip('b5', 485, 493, fn)


# ==== "into Roc-A-Fella"   493-517   six pages on one slow push
def pages():
    # every line is documented: in-house producer (Come Home with Me, 2002), first Roc beat on The Truth (2000), four of the thirteen songs on
    # The Blueprint (11 Sep 2001), the visit to the office with his own songs (jeen-yuhs), the album in Feb 2004
    G, GI, T = 'Gelasio-VF.ttf', 'Gelasio-Italic-VF.ttf', 'Wittgenstein-500.ttf'; SM, JB = 'SpaceMono-Regular.ttf', 'JetBrainsMono-VF.ttf'
    A = ['came up in chicago. in-house producer for the label. his first beat there', "was in 2000. beats for jay-z. beanie sigel. cam'ron. the blueprint came", 'out in september 2001 and he had made four of its songs. in 2002 he came'], ['back to the office to play them his own. he rapped over it himself. they', 'knew the beats already. this time he was not there to sell them a beat.', 'he was there to be heard. the college dropout: february 2004.']
    B = ["this can't be life. izzo (h.o.v.a.). takeover. heart of the city. never", 'change. all of them produced by kanye west. grep: "rapper": no matches in', 'the credits. grep: "producer": every one of them.'], ['credits for 2000 and 2001. no solo album yet and no release date.', 'the college dropout: february 2004. it was still two years away.', 'he played them his own songs anyway.']
    C = ['He carried his music from room to room in the office and', 'played it for anyone in the building who would listen.'], ['The label already knew him well. It knew him as the man', 'who made the beats, and beats were what it wanted from him.']
    D = ['The label had him down as a producer, and he had made four', 'of the thirteen songs on The Blueprint the year before.'], ['He told them that he was not only a producer but a rapper,', 'and he played them the songs to prove it.']
    # look, the name's font and weight, lines over and under, their font, size and line height, what stands before and after the two words
    SPEC = [(SM, None, *A, JB, 46, 74, '2002: he walks', 'records'), (G, 400, ['By then he was', 'an in-house producer'], ['behind four of the beats', 'on The Blueprint'], G, 158, 262, 'he walked', 'Records'),
            (G, 700, *C, G, 56, 88, 'He came', 'to be heard'), (T, None, ['They wanted his beats', 'and the beats were selling'], ['the producer in the room', 'and he rapped anyway'], T, 172, 268, 'he went', 'to play'),
            (JB, 500, *B, JB, 46, 74, 'he goes', 'office'), (GI, 500, *D, G, 56, 88, 'In 2002 he walks', 'a producer'), (G, 400, ['He was not there', 'to sell them a beat'], ['with songs of his own', 'and he played them'], G, 158, 262, 'he came', 'in 2002'),
            (T, None, *D[::-1], G, 56, 88, 'and he walked', 'as a rapper'), (G, 400, ['The beats were his', 'and now the songs'], ['were his as well', 'and he said so'], G, 158, 262, 'walks', 'in a')]
    PH = M.PHRASE; b = PH['base']; (xi, si), (xn, wn) = PH['into'], PH['name']; fit = lambda f, w: next(P.ft(f, s, w) if w else P.ft(f, s) for s in np.arange(260, 60, -1.0) if (P.ft(f, s, w) if w else P.ft(f, s)).getlength('Roc-A-Fella') <= wn)
    x0, x1, y0, y1 = xi - 14, xn + wn + 26, b - 150, b + 58; dx, dy = np.maximum(np.maximum(x0 - L.xx, L.xx - x1), 0) / W, np.maximum(np.maximum(y0 - L.yy, L.yy - y1), 0) / H
    sg = np.hypot(5.0 * (dx > 0) + 19 * L.smooth(0, .17, dx), 4.2 * (dy > 0) + 13 * L.smooth(0, .42, dy)); keep = np.clip(1 - .74 * L.smooth(0, .20, dx) - .42 * L.smooth(.02, .46, dy), .05, 1)[..., None]; LV = [0, 3, 6, 10, 16, 25]
    def focus(a):                                             # a shallow lens: the further from the two words, the softer
        o = np.zeros_like(a); S = [a] + [cv2.GaussianBlur(a, (0, 0), s) for s in LV[1:]]
        for i in range(len(LV) - 1): t = np.clip((sg - LV[i]) / (LV[i + 1] - LV[i]), 0, 1); m = (sg >= LV[i]) & ((sg < LV[i + 1]) | (i == len(LV) - 2)); o += (S[i] * (1 - t[..., None]) + S[i + 1] * t[..., None]) * m[..., None]
        return o
    def one(kind, nf, nw, over, under, bf, bs, lh, pre, post):
        ground = np.float32({'term': (3, 9, 6), 'dark': (6, 7, 6), 'light': (249, 249, 243)}[kind]); ink = {'term': (74, 206, 108), 'dark': (226, 228, 218), 'light': (26, 26, 22)}[kind]; F = fit(nf, nw); f = P.ft(bf, bs, 400) if bf in (G, JB) else P.ft(bf, bs); im = Image.new('RGB', (W, H), tuple(int(c) for c in ground)); d = ImageDraw.Draw(im); big = bs > 100
        d.text((xi - .22 * F.size - F.getlength(pre), b), pre, font=F, fill=ink, anchor='ls'); d.text((xn + wn + .30 * F.size, b), post, font=F, fill=ink, anchor='ls'); X = xi - F.getlength(pre) * .5 if big else xi - 210
        for j, t in enumerate(over[::-1]): d.text((X, b - lh * (j + 1) - (0 if big else 190)), t, font=f, fill=ink, anchor='ls')
        for j, t in enumerate(under): d.text((X, b + lh * (j + 1) + (0 if big else 160)), t, font=f, fill=ink, anchor='ls')
        a = focus(np.asarray(im, np.float32)); a = ground + (a - ground) * keep
        if kind == 'light': a = a * (1 - .15 * L.smooth(.70, 1.35, L.R))[..., None]
        s = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(s); t = F.getbbox('RF', anchor='ls')[1]; d.rectangle((xn - 14, b + t - 24, xn + F.getlength('Roc-A-Fella') + 14, b + 34), fill=(246, 244, 62, 255)); d.text((xn, b), 'Roc-A-Fella', font=F, fill=(12, 14, 10, 255), anchor='ls'); s = np.asarray(s, np.float32)
        return a, s[..., :3], s[..., 3:] / 255, kind
    PG = [one(k, *sp) for (_, k), sp in zip(M.PAGES, SPEC)]; at = [n for n, _ in M.PAGES]
    def fn(n):
        i = max(j for j, q in enumerate(at) if n >= q); a, s, m, kind = PG[i]; z = M.page(n); e = z * (1 + .010 * (n - at[i])); c = lambda q, k, bm: cv2.warpAffine(q, np.float32([[k, 0, 960 * (1 - k)], [0, k, 540 * (1 - k)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=bm)
        a = c(a, e, cv2.BORDER_REPLICATE); mm = c(m, z, cv2.BORDER_CONSTANT)[..., None]; a = a * (1 - mm) + c(s, z, cv2.BORDER_REPLICATE) * mm      # the page moves a little faster than the words on it
        if kind == 'term': a = a * (1 - .16 * ((L.yy % 6) < 2))[..., None]
        return a + L.grain(n, 2.5)
    clip('b6', 493, 517, fn)


# ==== "in a pink"   517-532   in his closet, the camera already going back
def closet():
    c = Clip('doc_rise', 875.1, 875.9, (.0, .0, .68, .68))
    def fn(n): f = u8(pop(c.at(875.25 + (n - 517) / 30), .92, 1.30, .98, .10, hi=(.62, .55))); return fin(L.well(mb(lambda u: tiled(f, 1.02 * M.closet(u), 0, 0, .5, .45), n, 20), .34, 960, 860, 620, 200), n, 9)
    clip('b7', 517, 532, fn)


# ==== "polo in front of street guys"   532-577   one wall, one move: back from the pink cloth, along it, to them, and away
def guys():
    S, _, X = P.pink_scene(); s0 = 1.46; fx, fy = X + 655, 372; hw, hh = 960 / s0, 540 / s0; me = S[max(0, int(fy - hh)):int(fy + hh), int(fx - hw):int(fx + hw)]; duo = pop(rgb('S_duo.png')[0:1000], .86, 1.22, 1.0, hi=(.42, .45)); fr = lambda c, e=1.0: pop(c, e, 1.28, 1.0)
    crew = Clip('ttw_full', 135.2, 137.4, (.09, .03, .92, .97)); hats = Clip('ttw_full', 172.3, 174.1, (.09, .03, .92, .97)); trio = Clip('ttw_full', 149.1, 150.6, (.09, .03, .92, .97)); gas = Clip('ttw_full', 176.55, 178.1, (.09, .03, .92, .97)); shop = Clip('ttw_full', 182.7, 184.9, (.09, .03, .92, .97)); boots = fr(crop(L.Shot('doc_fashion', 461.0, 461.06).f[0], (0, 0, 1, 1)), .9)
    # where they hang: centre x, y, width (a picture 1920 wide fills the frame at distance 1), how far behind him, brightness
    mall = Clip('ttw_full', 165.8, 167.6, (.09, .03, .92, .97)); desk = Clip('ttw_full', 141.0, 143.0, (.09, .03, .92, .97))
    HANG = [(hats, 172.35, -1890, 40, 1560, .10, .95), (crew, 135.3, -1420, -1120, 1500, .30, 1.1), (trio, 149.15, -1500, 1190, 1560, .26, .85), (gas, 176.6, 420, -1190, 1560, .30, .80), (boots, 0, 420, 1360, 1450, .30, .55),
            (mall, 165.9, 2330, -1190, 1500, .28, .85), (shop, 182.8, 4050, -620, 1560, .24, .80), (desk, 141.1, 4080, 640, 1560, .22, 1.25), (gas, 177.0, 2350, 1480, 1500, .34, .60)]
    pic = lambda q, t, n: q if isinstance(q, np.ndarray) else fr(q.at(t + max(0, n - 530) / 30), 1.0)
    def draw(im, src, wx, wy, ww, d, dim, cam):              # upright pictures: only the part on screen is worked out
        D, cx, cy = cam; k = 1 / (D + d); s = ww * k / src.shape[1]; h = src.shape[0] * s; x, y = 960 + (wx - cx) * k - ww * k / 2, 540 + (wy - cy) * k - h / 2; X0, Y0, X1, Y1 = max(0, round(x)), max(0, round(y)), min(W, round(x + ww * k)), min(H, round(y + h))
        if X1 > X0 and Y1 > Y0: im[Y0:Y1, X0:X1] = cv2.warpAffine(src, np.float32([[s, 0, x - X0], [0, s, y - Y0]]), (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    me8, duo8 = u8(me), u8(duo)
    def fit(src, ww, d, n):                                   # a copy near its size on screen, so that small pictures stay clean
        s = ww / (M.wall(n)[0] + d) / src.shape[1]; return src if s > .8 else cv2.resize(src, None, fx=s * 1.12, fy=s * 1.12, interpolation=cv2.INTER_AREA)
    def fn(n):
        near = M.wall(n); seen = near[0] > .97 or near[1] > 0; P_ = []
        if seen:
            for q, t, wx, wy, ww, d, dim in sorted(HANG, key=lambda a: -a[5]):
                if dim > 0: a = fit(u8(pic(q, t, n) * dim), ww, d, n); P_.append((cv2.GaussianBlur(a, (0, 0), 1.3), wx, wy, ww, d))
        dd, mm = fit(duo8, 2150, 0, n), fit(me8, 1920, 0, n)
        def one(u):
            cam = M.wall(u); im = np.zeros((H, W, 3), np.uint8)
            for a, wx, wy, ww, d in P_: draw(im, a, wx, wy, ww, d, 1, cam)
            if seen: draw(im, dd, 2330, 60, 2150, 0, 1, cam)
            draw(im, mm, 0, 0, 1920, 0, 1, cam); return im
        return fin(L.well(mb(one, n, 20, fine=n < 546), .40 * float(L.smooth(558, 564, n)), 960, 600, 620, 230), n, 9)
    clip('b8', 532, 577, fn)


# ==== "who want his"   577-590   "beats"  590-605   back from the two of them; back from his hands to him
def beats():
    jz = Clip('doc_fashion', 421.65, 422.9, (.125, .03, .70, .765)); kb = Clip('doc_fashion', 518.75, 520.5, (0, 0, 1, 1))
    def fade(a, l=.0, r=.0, b=.0, t=.0):
        h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x / w, y / h; k = np.ones((h, w), np.float32)
        for q, e in ((l, u), (r, 1 - u), (b, 1 - v), (t, v)): k = k * L.smooth(0, q, e) if q else k
        return a * k[..., None]
    q_ = lambda im, s, x, y, k: warp(im, s * k, 960 + (x - 960) * k, 540 + (y - 540) * k)
    def duoshot(n):
        a = fade(pop(jz.at(421.7 + (n - 577) / 30), 1.15, 1.25, .95, .1), .02, .10, .22); b = fade(pop(crop(kb.s.at(518.8 + (n - 577) / 30), (.52, .05, .838, .70)), 1.0, 1.3, .95, .1), .34, .10, .22, .06)
        a, b = u8(a), u8(b); return mb(lambda u: q_(a, 1.72, -215, 118, M.two(u)) + q_(b, 2.30, 1150, 24, M.two(u)), n, 20 if n < 584 else 6)
    a = cv2.imread(os.path.join(P.ST, 'kb', 'k_cut.png'), cv2.IMREAD_UNCHANGED)[..., 3].astype(np.float32) / 255; full = np.zeros((720, 1280), np.float32); full[:a.shape[0], 384:384 + a.shape[1]] = a; K = np.clip((cv2.GaussianBlur(crop(full, (.52, .05, .838, .70)), (0, 0), 1.2) - .35) / .3, 0, 1); sil = lambda n: q_(K, 2.30, 1150, 24, M.two(n))[..., None]
    def keys(n):                                             # from his hands on the keys back to him; the left stays dark for the word
        f = pop(crop(kb.s.at(518.9 + (n - 589) / 30), (.10, .0, .838, 1.0)), 1.04, 1.28, 1.0, .1); f = u8(f); h, w = f.shape[:2]; s = 1.80; x0, y0 = 1950 - w * s, -120
        def one(u): z = M.keys(u); e = (z - 1) / (M.keys(590) - 1); hx, hy = 1255, 800; return warp(f, s * z, 960 + 330 * e + (x0 - (960 + (hx - 960) * e)) * z, 540 + 40 * e + (y0 - (540 + (hy - 540) * e)) * z)
        im = mb(one, n, 20 if n < 598 else 6); return im * np.maximum(.02 + .98 * L.smooth(.36, .66, L.xx / W), .62 * L.smooth(.66, .86, L.yy / H + .10 * L.xx / W) * L.smooth(.0, .25, L.xx / W))[..., None]
    def fn(n):
        if n < 588: return fin(duoshot(n), n, 8)
        if n == 588: m = sil(n); return fin(duoshot(n) * (1 - m) + WHITE * m, n, 5)
        if n == 589: m = sil(n); return fin(L.neg(duoshot(n)) * (1 - m) + 4 * m, n, 5)
        return fin(keys(n), n, 9)
    clip('b9', 577, 605, fn)


# ==== "not him"   605-632   one shot, one pull-back: Kanye alone in the dark, his fingers at his temples (doc_rise 15:35, 2005). v7: no white page under "not"
def him():
    c = Clip('doc_rise', 934.9, 936.4)
    def man(n):
        f = c.smooth(935.02 + (n - 605) / 30); h, w = f.shape[:2]; f = np.clip(f - 5, 0, 255); f = pop(f, 1.10, 1.26, .96, .10, .02, lift=1); y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x / w, y / h
        f = f * (L.smooth(.02, .16, u) * L.smooth(.0, .14, 1 - u) * (1 - .55 * L.smooth(.62, 1.02, v)))[..., None]; f = u8(f); s = 1.13; x0, y0 = 1322 - .425 * w * s, 452 - .30 * h * s
        return mb(lambda q: warp(f, s * M.him(q), 960 + (x0 - 960) * M.him(q), 540 + (y0 - 540) * M.him(q)), n, 20 if n < 613 else 4)
    clip('b10', 605, 632, lambda n: fin(man(n), n, 8))


if __name__ == '__main__':
    for t in sys.argv[1:] or ['year', 'drop', 'walks', 'pages', 'closet', 'guys', 'beats', 'him']: globals()[t]()
