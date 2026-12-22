"""Part 2, the other version: film frames 414-662 (30 fps, voiceover 13.80-22.10 s, "Back in 2002 ... So he calls the album"), after reel
DhOLgC5NHF6 30.08-38.7 s.     python3 -I tools/prep_e.py preview | all | bench bear door polo crew trio stereo him note page

What the reel does there, measured (24 fps, 1440 x 1080; px below are of a 1080 high frame):
- real footage at its own speed, no camera move added; a wide lens blur and a vignette towards the edges;
- a cut is hidden in a focus pull of two or three frames: sigma 5-9-20 or 10-18 or 8|20, then sharp at once;
- the big change is a flash of two frames: the old picture with its left 66 % turned to negative, then the new one out of focus (19) with its
  right 66 % blown out (x 2.4);
- pictures and words do not change on the same frame: the cut is up to three frames away from the word.
Every output frame is a new source picture (24 and 25 fps footage runs 1.25 and 1.2 times faster), so nothing repeats and nothing is invented."""
import multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
cv2.setNumThreads(1)                                            # before any fork: its own threads do not survive one
import look as L
W, H = 1920, 1080; HERE = os.path.dirname(os.path.abspath(__file__)); PRJ = os.path.abspath(os.path.join(HERE, '..', 'part2-alt')); CL, IM = os.path.join(PRJ, 'assets/clips'), os.path.join(PRJ, 'assets/img')
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); R = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)); EDGE = L.smooth(.46, 1.04, R)[..., None]; VIG = (1 - .66 * L.smooth(.50, 1.34, R))[..., None]

# name: film frames, source, second, middle of the crop and its width (source px), exposure, contrast, saturation, colour, steadying (what to hold: x0 y0 x1 y1 of the source, smoothing in frames)
SHOT = dict(
    bench=(456, 471, 'doc_fashion', 575.30, (690, 330), 880, 1.42, 1.16, .90, (1.00, .97, .95), ((300, 60, 1100, 660), 6)),
    bear=(471, 496, 'doc_fashion', 602.21, (532, 456), 768, .72, 1.26, .84, (1.00, .99, .98), ((330, 230, 720, 700), 7)),
    door=(496, 517, 'jeen_roc', 74.05, (1060, 650), 1080, 1.02, 1.24, .92, (.98, .99, 1.03), ((600, 250, 1500, 1000), 6)),
    crew=(551, 562, 'ttw_full', 135.05, (868, 535), 1400, .74, 1.20, .66, (1.00, .99, .97), None),
    stereo=(579, 607, 'jeen_roc', 4.63, (764, 610), 1200, .92, 1.22, 1.05, (.98, 1.0, 1.03), ((400, 300, 1550, 950), 6)),
    him=(607, 634, 'ums2004', 12.90, (362, 188), 560, .58, 1.22, .90, (1.02, .98, .97), None),
    note=(634, 663, 'doc_fashion', 590.35, (608, 405), 896, .66, 1.24, .92, (1.01, .99, .96), None))
SOFT = {456: 'B', 471: 5, 472: 9, 473: 20, 496: 10, 497: 18, 516: 8, 517: 20, 551: 10, 552: 18, 561: 8, 562: 18, 606: 6, 607: 'B', 634: 10, 635: 18}


def pictures(key, t0, n):                                       # n different source pictures from t0 on
    t, f = L.grab(key, t0, t0 + n / 23 + .25); s = [cv2.resize(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY), (192, 108), interpolation=cv2.INTER_AREA).astype(np.float32) for x in f]; keep = [0]
    for i in range(1, len(f)):
        if np.abs(s[i] - s[keep[-1]]).mean() > (.12 if key == 'ums2004' else .5): keep.append(i)
    if key == 'ums2004': keep = list(range(len(f)))             # he sits still: every picture counts
    return [f[i] for i in keep[:n]]
def steady(F, roi, sig):                                        # how far to move each picture so that its subject glides
    x0, y0, x1, y1 = roi; g = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in F]; path = [np.zeros(2)]
    for a, b in zip(g, g[1:]):
        m = np.zeros_like(a); m[y0:y1, x0:x1] = 255; p = cv2.goodFeaturesToTrack(a, 260, .01, 9, mask=m); d = np.zeros(2)
        if p is not None and len(p) > 8:
            q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(31, 31), maxLevel=4); r, st2, _ = cv2.calcOpticalFlowPyrLK(b, a, q, None, winSize=(31, 31), maxLevel=4); ok = (st[:, 0] == 1) & (st2[:, 0] == 1) & (np.abs(p - r).max((1, 2)) < 1.0)
            if ok.sum() > 6: d = np.median((q - p)[ok, 0], 0)
        path.append(path[-1] + d)
    path = np.array(path); k = np.arange(-24, 25); w = np.exp(-k ** 2 / (2 * sig ** 2)); w /= w.sum(); n = len(path)
    lin = np.stack([np.polyval(np.polyfit(np.arange(n), path[:, i], 1), np.arange(n)) for i in (0, 1)], 1); res = np.pad(path - lin, ((24, 24), (0, 0)), 'reflect'); sm = lin + np.stack([np.convolve(res[:, i], w, 'valid') for i in (0, 1)], 1); return sm - path
def view(f, c, w, d=(0, 0)): s = W / w; return cv2.warpAffine(f, np.float32([[s, 0, W / 2 - (c[0] - d[0]) * s], [0, s, H / 2 - (c[1] - d[1]) * s]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def grade(f, ex, co, sat, tint):
    x = np.clip((np.clip(f.astype(np.float32), 0, 255) / 255) ** 2.2 * ex, 0, 4); x = x * (1 + x / 6.0) / (1 + x * .72 * (x > 0)) if ex > 1.5 else x; x = np.clip(x, 0, 1) ** (1 / 2.2); x = np.where(x < .32, .32 * (x / .32) ** co, 1 - .68 * ((1 - x) / .68) ** (co * .93)); l = (x @ np.float32([.3, .58, .12]))[..., None]; return (l + (x - l) * sat) * np.float32(tint) * 255
def blur(a, s):
    if s < 5: return cv2.GaussianBlur(a, (0, 0), s)
    q = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / 4), (W, H), interpolation=cv2.INTER_CUBIC)
def lens(a): b = blur(a, 9.0); a = a + (b - a) * EDGE; hi = blur(np.clip(a - 165, 0, 255), 22); return (a + .28 * hi) * VIG
def crisp(a, k=.55): b = cv2.GaussianBlur(a, (0, 0), 2.0); return a + (a - b) * k
def pull(a, n):                                                 # the focus pull and the flash
    s = SOFT.get(n)
    if s is None: return a
    if s == 'B': b = blur(a, 19); g = np.where(xx < W * .335, 1.10, 2.40)[..., None]; return b * g + (xx >= W * .335)[..., None] * 14
    return blur(a, s) * (1.27 if n == 562 else 1.0)
WELL = np.exp(-(((xx - 960) / 230) ** 2 + ((yy - 530) / 90) ** 2))[..., None]              # a breath of shade behind the word
def finish(a, n): g = np.random.default_rng(5000 + n).normal(0, 1, (H // 2, W // 2, 1)).astype(np.float32); return np.clip(a + cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * 1.6, 0, 255).astype(np.uint8)


def unstamp(F):                                                 # the channel's stamp on the notebook clip: painted out, the picture around it stands still
    o = []
    for f in F:
        z = f[430:720, 860:1140]; r, g, b = [z[..., i].astype(np.int16) for i in range(3)]; m = ((r - b > 95) & (r - g > 62) & (r > 150)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((19, 19), np.uint8)); m = cv2.dilate(m, np.ones((9, 9), np.uint8)); f = f.copy(); f[430:720, 860:1140] = cv2.inpaint(z.copy(), m, 9, cv2.INPAINT_TELEA); o.append(f)
    return o
def undouble(F):                                                # frames the old film scan made of two (475, 478, 482, 485, seen by eye): drawn again, half way between their neighbours
    g = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in F]; o = list(F); bad = [4, 7, 11, 14]; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); h, w = g[0].shape; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    for i in bad:
        a, b = g[i - 1], g[i + 1]; f, r = dis.calc(a, b, None), dis.calc(b, a, None); A = cv2.remap(F[i - 1], X - .5 * f[..., 0], Y - .5 * f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); B = cv2.remap(F[i + 1], X - .5 * r[..., 0], Y - .5 * r[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); o[i] = cv2.addWeighted(A, .5, B, .5, 0)
    return o
_F = {}
def frame(name, n):
    a, b, key, t, c, w, ex, co, sat, tint, st = SHOT[name]; F, D = _F[name]; f = cv2.bilateralFilter(F[min(n - a, len(F) - 1)], 5, 14, 2.2); return finish(pull(lens(crisp(grade(view(f, c, w, D[min(n - a, len(D) - 1)]), ex, co, sat, tint))) * (1 - .30 * WELL), n), n)
def _one(q): return frame(*q)
def load(name):
    a, b, key, t, c, w, ex, co, sat, tint, st = SHOT[name]; F = pictures(key, t, b - a); F = unstamp(F) if name == 'note' else undouble(F) if name == 'bear' else F; D = steady(F, *st) if st else np.zeros((len(F), 2)); _F[name] = (F, D); print(name, len(F), 'pictures for', b - a, 'frames; moved by at most', np.abs(D).max(0).round(1), 'px', flush=True)
def shot(name):
    load(name); a, b = SHOT[name][:2]
    with mp.get_context('fork').Pool(4) as pool: L.write(os.path.join(CL, f'e_{name}.mp4'), pool.imap(_one, [(name, n) for n in range(a, b)]), crf=11)
def jpg(name, a): cv2.imwrite(os.path.join(IM, name), np.clip(a, 0, 255).astype(np.uint8)[..., ::-1], [1, 96])


_S = {}
def polo(out=True):                                             # the portrait: a still picture with live grain; its two doors are drawn in the scene
    import prep_b as P
    S, _, X = P.pink_scene(); s = 1.10; fx, fy = X + 597, 500; a = cv2.warpAffine(S, np.float32([[s, 0, W / 2 - fx * s], [0, s, H / 2 - fy * s]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); a = lens(crisp(grade(a, .56, 1.24, .97, (1.0, .98, .95)), .35)) * (1 - .22 * WELL)
    if out: _S['polo'] = a; still('polo', 517, 551)
    return a
def trio(out=True):                                             # Kareem Burke, Jay-Z and Damon Dash, who owned Roc-A-Fella: a photograph. The camera drifts past them, the man in front by more than the two behind him
    f = L.grab('doc_incredible', 248.7, 248.8)[1][0]; a = view(f, (925, 541), 1800); l = (a.astype(np.float32) @ np.float32([.42, .46, .12]))[..., None]; a = l * np.float32([1.0, .985, .97]) + (a - l) * .22; a = grade(a, 1.75, 1.24, 1.0, (1, 1, 1))
    if out: _S['trio'] = a.astype(np.float32); still('trio', 562, 579)
    return lens(crisp(a, .3))
FRONT = L.smooth(430, 640, xx) * L.smooth(1500, 1280, xx)
def _still(q):
    name, n = q; a = _S[name]
    if name == 'trio': t = (n - 570) * .85; a = lens(crisp(cv2.remap(a, xx + t * (.35 + .65 * FRONT), yy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), .3)) * (1 - .22 * WELL)
    return finish(blur(a, 20) if n == 517 else pull(a, n), n)
def still(name, a, b):
    with mp.get_context('fork').Pool(4) as pool: print(name, L.write(os.path.join(CL, f'e_{name}.mp4'), pool.imap(_still, [(name, n) for n in range(a, b)]), crf=11), 'frames')
def page():                                                     # the reel's pale page, sampled along its middle lines and corners; the last frame of part 1 for the first flash
    r = [0, .60, .75, .875, 1.0, 1.42]; a = np.stack([np.interp(R, r, c) for c in ((228, 228, 226, 220, 211, 192), (241, 241, 240, 236, 229, 213), (246, 246, 246, 242, 235, 222))], 2); a = a + np.random.default_rng(3).normal(0, .8, (H, W, 1)); cv2.imwrite(os.path.join(IM, 'e_page.png'), np.clip(a, 0, 255).astype(np.uint8)[..., ::-1])
    v = cv2.VideoCapture(os.path.join(HERE, '..', 'renders', 'kanye-west-v4.mp4')); v.set(cv2.CAP_PROP_POS_FRAMES, 413); f = v.read()[1][..., ::-1].astype(np.float32); jpg('e_last.jpg', blur(f, 6)); print('page')


def preview():                                                  # first, middle and last frame of each, with the caption where it will be
    from PIL import Image, ImageDraw, ImageFont
    ft = ImageFont.truetype(os.path.join(HERE, '..', 'assets/fonts/HelveticaNeue-Roman.otf'), 64); CAP = dict(bench='college', bear='dropout', door='Roc-A-Fella', polo='pink', crew='in front of', trio='street', stereo='beats', him='him', note='he calls'); rows = []
    for name in sys.argv[2:] or list(CAP):
        if name in SHOT: load(name); a, b = SHOT[name][:2]; fr = [frame(name, n) for n in (a + 3, (a + b) // 2, b - 2)]
        else: fr = [finish(globals()[name](False), 1)]
        row = []
        for f in fr: im = Image.fromarray(f); d = ImageDraw.Draw(im); t = CAP[name]; w = sum(ft.getlength(c) - 1.9 for c in t); x = 960 - w / 2; [(d.text((x, 549), c, font=ft, fill=(255, 255, 255), anchor='ls'), x := x + ft.getlength(c) - 1.9) for c in t]; row.append(cv2.resize(np.asarray(im)[..., ::-1], (768, 432), interpolation=cv2.INTER_AREA))
        rows.append(np.hstack((row + [np.zeros_like(row[0])] * 3)[:3]))
    os.makedirs(os.path.join(PRJ, 'renders'), exist_ok=True); cv2.imwrite(os.path.join(PRJ, 'renders', 'preview.jpg'), np.vstack(rows), [1, 88])
if __name__ == '__main__':
    if sys.argv[1] == 'preview': preview()
    else: [globals()[t]() if t in ('polo', 'trio', 'page') else shot(t) for t in (list(SHOT) + ['polo', 'trio', 'page'] if sys.argv[1] == 'all' else sys.argv[1:])]
