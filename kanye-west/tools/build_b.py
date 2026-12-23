# Part 2, run inside build.py: VO 13.86-20.64 s in the language of reel DhBNYoMzA9C. Every film frame has its own value.
# Type: Inter SemiBold, -0.086 em (captions 107-163 px, big words 200-310), Regular on black; the year in Instrument Serif
# 1040 px. A word is born as light: one frame of a white blob with a wide halo, then the word with a soft one.
FONT.update({'I4': ('Inter-Regular.otf', 400), 'I6': ('Inter-SemiBold.otf', 600), 'IS': ('InstrumentSerif-Regular.ttf', 400)})
FACES = ''.join(f"@font-face{{font-family:'{k}';src:url('assets/fonts/{f}') format('{'opentype' if f.endswith('otf') else 'truetype'}');font-display:block}}\n" for k, (f, _) in FONT.items())
W2, LS = '#FCFDF9', -0.086
import motion_b as M
USED = set()                                            # the baked pictures this build uses
fz = lambda n: ('f', n)
left = lambda n, n0, r=0.83: 1.0 if n <= n0 else r ** (n - n0)
def halo(size):
    # fitted to the reference's falloff round "It all" (108 px), "mic" (163) and "guest" (257): (blur, alpha, times)
    return [(130, .36, 1), (180, .79, 3), (60, .84, 1)] if size < 130 else [(40, .27, 2), (130, .10, 1), (320, .85, 2)] if size < 200 else [(90, .41, 1), (420, .97, 1), (10, .24, 1)]


class Scene2(Scene):
    def ink(s, txt, fam, size, ls):                          # the word's ink box from its pen origin on the baseline
        _F.setdefault((fam, round(size)), ImageFont.truetype(os.path.join(ROOT, 'assets/fonts', FONT[fam][0]), round(size))); f = _F[(fam, round(size))]; x = 0; a = []
        for i, c in enumerate(txt):
            if c != ' ': b = f.getbbox(c, anchor='ls'); a.append((x + b[0], b[1], x + b[2], b[3]))
            x += f.getlength(c) + ls * size + (WS * size if c == ' ' else 0)
        return min(p[0] for p in a), min(p[1] for p in a), max(p[2] for p in a), max(p[3] for p in a)
    def blob(s, eid, txt, n, x, base, size, fam='I6', ls=LS, dark=False, z=30):
        """one frame of light in the word's own shape: the word swollen and closed up (blur, then a hard alpha), and its halo in three
        layers, fitted to the reference's falloff (223 at 2 px from the shape, 163 at 24, 91 at 70, 29 at 150). Baked to a PNG: as a
        live SVG filter it stalls the layout check"""
        import hashlib, numpy as np, cv2
        from PIL import Image, ImageDraw
        key = hashlib.md5(repr((txt, round(x, 1), base, size, fam, ls, dark, 'v2')).encode()).hexdigest()[:10]; name = f'blob_{s.sid}_{eid}_{key}.png'; path = os.path.join(ROOT, 'assets/img', name); USED.add(name)
        if not os.path.exists(path):
            k = (fam, round(size)); _F.setdefault(k, ImageFont.truetype(os.path.join(ROOT, 'assets/fonts', FONT[fam][0]), round(size))); P = 400; im = Image.new('L', (W + 2 * P, H + 2 * P), 0); d = ImageDraw.Draw(im); q = x + P
            for c in txt: d.text((q, base + P), c, font=_F[k], fill=255, anchor='ls'); q += _F[k].getlength(c) + ls * size + (WS * size if c == ' ' else 0)
            G = lambda a, r: cv2.GaussianBlur(a, (0, 0), r); D = lambda a, r: cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
            m = np.asarray(im, np.float32) / 255; g = G(np.clip(24 * G(m, .135 * size) - 1.9, 0, 1), 2.4); al = 1 - (1 - .77 * G(D(g, 72), 80)) * (1 - .69 * G(D(g, 14), 20)) * (1 - .89 * G(g, 20)) * (1 - g); al = al[P:P + H, P:P + W]
            al = np.clip(al * 255 + np.random.default_rng(4).uniform(-.5, .5, al.shape) * (al > .002), 0, 255).round().astype(np.uint8); c = (10, 11, 10) if dark else (251, 254, 253); cv2.imwrite(path, cv2.merge([np.full((H, W), v, np.uint8) for v in c] + [al]))
        s.els.append(f'<img id="{s.sid}-{eid}" class="clip" src="assets/img/{name}" alt="" {s.span(fz(n), fz(n + 1))} style="position:absolute;left:0;top:0;width:1920px;height:1080px;z-index:{z}">')
    def glowpng(s, txt, fam, size, ls, layers, k):
        """the word's halo as a picture (a wide CSS text-shadow is drawn tile by tile and leaves seams in the dark): file, and its place from the pen"""
        import hashlib, numpy as np, cv2
        from PIL import Image, ImageDraw
        a = s.ink(txt, fam, size, ls); M = min(560, int(max(b for b, _, _ in layers) * 1.45) + 60); w, h = int(a[2] - a[0]) + 2 * M, int(a[3] - a[1]) + 2 * M; name = 'glow_' + hashlib.md5(repr((txt, fam, size, ls, layers, k, 'v1')).encode()).hexdigest()[:10] + '.png'; path = os.path.join(ROOT, 'assets/img', name); USED.add(name)
        if not os.path.exists(path):
            im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); q = M - a[0]
            for c in txt: d.text((q, M - a[1]), c, font=_F[(fam, round(size))], fill=255, anchor='ls'); q += _F[(fam, round(size))].getlength(c) + ls * size + (WS * size if c == ' ' else 0)
            m = np.asarray(im, np.float32) / 255; al = np.ones((h, w), np.float32)
            for bl, o, n in layers: al *= (1 - np.clip(o * k, 0, 1) * cv2.GaussianBlur(m, (0, 0), bl / 2, borderType=cv2.BORDER_CONSTANT)) ** n
            e = lambda n: np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 110, 0, 1); f = lambda t: t * t * (3 - 2 * t); al = (1 - al) * f(e(h))[:, None] * f(e(w))[None]
            al = np.clip(al * 255 + np.random.default_rng(4).uniform(-.5, .5, al.shape) * (al > .002), 0, 255).round().astype(np.uint8); cv2.imwrite(path, cv2.merge([np.full((h, w), v, np.uint8) for v in (251, 255, 254)] + [al]))
        return name, a[0] - M, a[1] - M, w, h
    def say(s, eid, txt, n0, n1, x=None, cx=None, base=600, size=153, fam='I6', ls=LS, color=W2, glow=1.0, z=30, blob=True, path=None, extra='', layers=None, cam=None):
        """the word, shown on frames n0..n1; blob on n0 - 1. path(n) -> dict of x, y (px), s (scale about the word's middle), b (blur px), bx (horizontal blur px), o"""
        w = tw(txt, fam, size, ls); x = cx - w / 2 if x is None else x
        if cam:
            a_ = s.ink(txt, fam, size, ls); mx, my = x + (a_[0] + a_[2]) / 2, base + (a_[1] + a_[3]) / 2; at = lambda n: (960 + (mx - 960) * cam(n)[0] + cam(n)[1], 540 + (my - 540) * cam(n)[0] + cam(n)[2])
            def path(n): v = abs(at(n + .5)[0] - at(n - .5)[0]); return dict(x=at(n)[0] - mx, y=at(n)[1] - my, s=cam(n)[0], bx=v * M.SHUT / 3.46 if v > 6 else 0)
        if blob: k_, X_, Y_ = cam(n0 - 1) if cam else (1, 0, 0); s.blob(eid + 'b', txt, n0 - 1, 960 + (x - 960) * k_ + X_, 540 + (base - 540) * k_ + Y_, size * k_, fam, ls)
        fid = f'{s.sid}-{eid}-f'; bx = path and any(path(n).get('bx') or path(n).get('by') for n in range(n0, n1)); a = s.ink(txt, fam, size, ls); g = ''
        if glow: f, ox, oy, gw, gh = s.glowpng(txt, fam, size, ls, layers or halo(size), glow); g = f'<img src="assets/img/{f}" alt="" style="position:absolute;left:{x + ox:.1f}px;top:{base + oy:.1f}px;width:{gw}px;height:{gh}px;max-width:none">'
        t = f'<div id="{s.sid}-{eid}-t" data-layout-allow-overflow style="position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:{x + (a[0] + a[2]) / 2:.1f}px {base + (a[1] + a[3]) / 2:.1f}px">{g}<div data-layout-allow-overlap data-layout-allow-occlusion style="{s.css(fam, size, ls, x, base, color, extra)}">{txt}</div></div>'
        if bx: t = f'<svg width="0" height="0" style="position:absolute"><filter id="{fid}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur id="{fid}g" stdDeviation="0 0"/></filter></svg><div id="{s.sid}-{eid}-w" style="position:absolute;left:0;top:0;width:1920px;height:1080px;filter:url(#{fid})">{t}</div>'
        s.box(eid, fz(n0), fz(n1), t, z)
        if path:
            for n in range(n0, n1):
                p = path(n); v = {k: round(p[q], 3) for k, q in (('x', 'x'), ('y', 'y'), ('scale', 's'), ('opacity', 'o')) if q in p}
                if 'b' in p: v['filter'] = f"blur({p['b']:.1f}px)" if p['b'] > .25 else 'none'
                if v: s.set(eid + '-t', fz(n), **v)
                if bx: s.js.append(f'tl.set("#{fid}g",{{attr:{{stdDeviation:"{p.get("bx", 0):.2f} {p.get("by", 0):.2f}"}}}},{s.t(fz(n))});')
        return x, w
    def dots(s, n1=None): s.els.append(f'<div id="{s.sid}-dots" class="clip" {s.span(fz(s.f0), fz(n1 or s.f1))} style="position:absolute;left:0;top:0;width:1920px;height:1080px;z-index:80;background:url(assets/img/dots.png) 0 0/81px 81px;mix-blend-mode:overlay;pointer-events:none"></div>')
def scene2(sid, n0, n1): s = Scene2(sid, n0, n1); SC.append(s); return s

# v4 (the user on v3: "one thing is happening, then cut to another thing ... not feeling like one motion graphic"): the pictures and the
# words share one camera (motion_b.py). A shot starts at full speed on its cut and slows on a long tail; the next cuts ride the same move.
# ==== "Back in 2002"   v6: written as in version 5 (reel DhOLgC5NHF6), word by word on his voice, in the white glow of this one: "Back" is born as light and
# rises into place, "in" flickers, the number glides in from the left out of a long blur and leaves with the pictures
s = scene2('p1', 414, 453); s.video('b3.mp4'); B_ = dict(fam='HB', ls=-.02); GL = [(12, .55, 1), (40, .42, 2), (130, .26, 1), (320, .85, 2)]
s.say('back', 'Back', 417, 423, cx=960, base=588, size=135, path=lambda n: dict(zip(('y', 'by'), {417: (22, 3.2), 418: (13, 1.7), 419: (8, .8), 420: (4, 0), 421: (1.5, 0)}.get(n, (0, 0)))), layers=GL, **B_)
s.say('in', 'in', 423, 428, cx=960, base=588, size=135, blob=False, path=lambda n: dict(zip(('o', 'y', 'by'), {423: (1, 30, 5), 425: (1, 12, 2), 427: (1, 2, 0)}.get(n, (0, 0, 0)))), layers=GL, **B_)
s.say('year', '2002', 428, 453, cx=960, base=730, size=540, layers=[(10, .80, 1), (36, .50, 1), (120, .40, 1)], blob=False, color='#FBFCF8', path=lambda n: dict(o=0 if n == 429 else 1, x=M.year(n), bx=abs(M.year(n + .5) - M.year(n - .5)) * .8 / 3.46), **B_)
s.dots()

# ==== "this college dropout"   the words, the man and the wall are one plate on one slide
s = scene2('p4', 453, 485); s.video('b4.mp4'); X, B1, B2 = 1262, 520, 688; bear = lambda n: (1, M.bear(n), 0)
s.say('this', 'this', 456, 462, x=X, base=B1, size=163, cam=bear); s.say('thisk', 'this', 462, 463, x=X, base=B1, size=163, color='#0b0c0b', glow=0, blob=False, cam=bear)
s.blob('colb', 'college', 463, X + M.bear(463), B1, 163); s.say('colk', 'college', 464, 465, x=X, base=B1, size=163, color='#0b0c0b', glow=0, blob=False, cam=bear)
s.say('col', 'college', 465, 485, x=X, base=B1, size=163, blob=False, cam=bear); s.say('drop', 'dropout', 473, 485, x=X, base=B2, size=163, cam=bear); s.dots(465)       # the cut-out is clean: its wall has its own dots

# ==== "walks"   black on the white corridor
s = scene2('p5', 485, 493); s.video('b5.mp4'); s.say('walks', 'walks', 485, 493, x=1190, base=560, size=158, color='#0a0b0a', glow=0, blob=False, cam=lambda n: (1, M.hall(n), 0)); s.dots()

# ==== "into Roc-A-Fella"   v7: "into" stands right before the marked name, on its line; the two hold their place and size while nine pages change behind
# them (motion_b.PAGES); white with a close glow on the dark ones, black on paper; the pages and the word on one slow push
s = scene2('p6', 493, 517); s.video('b6.mp4'); page = lambda n: (M.page(n), 0, 0); IX, IS_ = M.PHRASE['into']; GI_ = [(10, .55, 1), (34, .34, 2), (110, .20, 1)]; run = []
for n, k in [(n, 'light' if [k for a, k in M.PAGES if a <= n][-1] == 'light' else 'dark') for n in range(494, 517)]:
    if run and run[-1][2] == k: run[-1][1] = n + 1
    else: run.append([n, n + 1, k])
for i, (a, b, k) in enumerate(run): s.say(f'into{i}', 'into', a, b, x=IX, base=M.PHRASE['base'], size=IS_, blob=a == 494, cam=page, layers=GI_, **(dict(color='#0d0e0c', glow=0) if k == 'light' else {}))
s.dots()

# ==== "in a pink"   the closet runs on through "pink"; the line builds on his voice
s = scene2('p7', 517, 532); s.video('b7.mp4'); sz, gp, bl = 158, 34, 900; a, c = tw('in a', 'I6', sz, LS), tw('pink', 'I6', sz, LS); x = 960 - (a + gp + c) / 2; cl = lambda n: (M.closet(n), 0, 0)
s.say('ina', 'in a', 518, 532, x=x, base=bl, size=sz, cam=cl); s.say('pinkc', 'pink', 525, 532, x=x + a + gp, base=bl, size=sz, cam=cl); s.dots()

# ==== "polo in front of street guys"   one move over one wall; every word hangs on it where he says it
s = scene2('p8', 532, 577); s.video('b8.mp4'); wall = M.wall_cam
sz, gp, bl = 206, 40, 902; a, b = tw('pink', 'I6', sz, LS), tw('polo', 'I6', sz, LS); x = 960 - (a + gp + b) / 2
s.say('pink', 'pink', 532, 563, x=x, base=bl, size=sz, blob=False, cam=wall); s.say('polo', 'polo', 533, 563, x=x + a + gp, base=bl, size=sz, cam=wall)
sz, gp, bl = 210, 46, 540 + 790; ws = [tw(t, 'I6', sz, LS) for t in ('in', 'front', 'of')]; x = 960 + 500
s.say('fin', 'in', 552, 577, x=x, base=bl, size=sz, cam=wall); s.say('front', 'front', 555, 577, x=x + ws[0] + gp, base=bl, size=sz, cam=wall); s.say('of', 'of', 560, 577, x=x + ws[0] + ws[1] + 2 * gp, base=bl, size=sz, cam=wall)
sz, gp, bl = 400, 80, 540 + 210; a, b = tw('street', 'I6', sz, LS), tw('guys', 'I6', sz, LS); x = 960 + 2330 - (a + gp + b) / 2
s.say('street', 'street', 563, 577, x=x, base=bl, size=sz, cam=wall); s.say('guys', 'guys', 571, 577, x=x + a + gp, base=bl, size=sz, cam=wall); s.dots()

# ==== "who want his beats"
s = scene2('p9', 577, 605); s.video('b9.mp4'); two = lambda n: (M.two(n), 0, 0)
for eid, t, a, b in (('who', 'who', 578, 581), ('want', 'want', 582, 585), ('his', 'his', 586, 589)): s.say(eid, t, a, b, cx=900, base=640, size=168, blob=a != 578, cam=two)
s.say('hisk', 'his', 589, 590, cx=900, base=640, size=168, color='#0a0b0a', glow=0, blob=False, cam=two); bw_ = tw('beats', 'I6', 262, LS); s.blob('beatsb', 'beats', 590, 575 - bw_ / 2 * 1.10, 640 + 8, 262 * 1.10)
s.say('beats', 'beats', 591, 605, x=575 - bw_ / 2, base=640, size=262, blob=False, path=lambda n: dict(s=1 + .10 * (M.keys(n) - 1) / (M.keys(591) - 1))); s.dots()

# ==== "not"   "him"   v7: both over the one shot of him, in the same place
s = scene2('p10', 605, 632); s.video('b10.mp4'); s.say('not', 'not', 606, 612, cx=500, base=640, size=256, cam=lambda n: (M.him(n), 0, 0))
s.say('him', 'him', 613, 632, cx=500, base=640, size=256, cam=lambda n: (M.him(n), 0, 0)); s.dots()


def SFX_B(ev, F):
    """part 2's effects (frames at 30 fps): a flash and a tick for each word born as light, a readout for the white cells, glitches on
    the negatives, a shutter per picture and per page, the big hits on 2002, the cut-out, beats, not, him; one soft swoosh"""
    f = lambda n: n / 30
    def light(n, i=12, db=-15, tick=293): ev(f(n), i, db, dur=.34); ev(f(n + 1), tick, db - 1, dur=.09)
    ev(f(414), 18, -14, dur=.35); ev(f(414), 417, -15); ev(f(415), 410, -4); light(416, 23, -17); ev(f(417), 421, 6); ev(f(417), 65, -13, dur=.09)
    for n in (423, 425, 427): ev(f(n), 101, -11, dur=.05)
    ev(f(426), 417, -12); ev(f(428), 893, -13, pan=-.45); ev(f(428), 57, -17, dur=1.1, pan=-.2); ev(f(430), 1282, -11, dur=.9); ev(f(433), 410, 2); ev(f(440), 417, -9); ev(f(447), 411, -10, dur=.3); ev(f(452), 851, -15, align='peak')
    ev(f(453), 23, -14, dur=.4); ev(f(453), 67, -12, dur=.29); ev(f(454), 293, -15, dur=.09); ev(f(458), 410, -3); ev(f(462), 305, -15, dur=.12); ev(f(463), 18, -16, dur=.2); ev(f(464), 307, -16, dur=.2)
    ev(f(465), 392, -8); ev(f(465), 417, -11); light(472, 23, -16)
    ev(f(484), 893, -16, align='peak'); ev(f(485), 1314, -15, dur=.5); ev(f(485), 65, -11)
    for j, (n, _) in enumerate(M.PAGES): i = (410, 417)[j % 2]; ev(f(n), i, 0 if i == 410 else -14, dur=.14, pan=(-.3, .2, -.2, .3, -.1, .1, -.2, .2, 0)[j]); ev(f(n), 236, -18, dur=.12, pan=(.2, -.2, .3, -.3, .1, 0, .2, -.2, 0)[j])      # a page and a shutter on each
    ev(f(494), 293, -13, dur=.09); ev(f(505), 53, -17, dur=.12)
    ev(f(517), 30, -13, dur=.2); ev(f(518), 421, 1); light(524, 12, -18); ev(f(525), 421, 3); ev(f(531), 893, -14, dur=.35, pan=-.2); light(532, 23, -12); ev(f(532), 496, -11, dur=.6); ev(f(532), 417, -10)
    ev(f(547), 912, -16, align='peak'); ev(f(552), 421, -4); ev(f(555), 101, -11, dur=.07); ev(f(560), 65, -12)
    light(562, 18, -13); ev(f(563), 498, -8, dur=1.0); light(570, 12, -17); ev(f(571), 1314, -14, dur=.7); ev(f(576), 893, -19, align='peak')
    ev(f(577), 224, -16, dur=.4); ev(f(578), 421, 0); light(581, 23, -18); light(585, 23, -18); ev(f(588), 12, -13, dur=.3); ev(f(589), 309, -15, dur=.12); ev(f(590), 319, -9, dur=.1)
    ev(f(591), 1285, -8, dur=.9); ev(f(591), 417, -11); ev(f(591), 421, 0)
    ev(f(605), 392, -13); ev(f(605), 12, -20, dur=.3); ev(f(606), 421, 1); ev(f(612), 12, -17, dur=.3); ev(f(613), 1276, -12, dur=.8, lp=240); ev(f(613), 421, 0); ev(20.68, 1234, -8, dur=.36, lp=900)

for _o in os.listdir(os.path.join(ROOT, 'assets/img')):      # baked pictures no longer used
    if _o.startswith(('glow_', 'blob_')) and _o not in USED: os.remove(os.path.join(ROOT, 'assets/img', _o))
