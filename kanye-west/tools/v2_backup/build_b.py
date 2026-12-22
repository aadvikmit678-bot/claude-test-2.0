# Part 2, run inside build.py: VO 13.86-20.64 s in the language of reel DhBNYoMzA9C. Every film frame has its own value.
# Type: Inter SemiBold, -0.086 em (captions 107-163 px, big words 200-310), Regular on black; the year in Instrument Serif
# 1040 px. A word is born as light: one frame of a white blob with a wide halo, then the word with a soft one.
FONT.update({'I4': ('Inter-Regular.otf', 400), 'I6': ('Inter-SemiBold.otf', 600), 'IS': ('InstrumentSerif-Regular.ttf', 400)})
FACES = ''.join(f"@font-face{{font-family:'{k}';src:url('assets/fonts/{f}') format('{'opentype' if f.endswith('otf') else 'truetype'}');font-display:block}}\n" for k, (f, _) in FONT.items())
W2, LS = '#FCFDF9', -0.086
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
    def say(s, eid, txt, n0, n1, x=None, cx=None, base=600, size=153, fam='I6', ls=LS, color=W2, glow=1.0, z=30, blob=True, path=None, extra='', layers=None):
        """the word, shown on frames n0..n1; blob on n0 - 1. path(n) -> dict of x, y (px), s (scale about the word's middle), b (blur px), bx (horizontal blur px), o"""
        w = tw(txt, fam, size, ls); x = cx - w / 2 if x is None else x
        if blob: s.blob(eid + 'b', txt, n0 - 1, x, base, size, fam, ls)
        fid = f'{s.sid}-{eid}-f'; bx = path and any(path(n).get('bx') for n in range(n0, n1)); a = s.ink(txt, fam, size, ls); g = ''
        if glow: f, ox, oy, gw, gh = s.glowpng(txt, fam, size, ls, layers or halo(size), glow); g = f'<img src="assets/img/{f}" alt="" style="position:absolute;left:{x + ox:.1f}px;top:{base + oy:.1f}px;width:{gw}px;height:{gh}px;max-width:none">'
        t = f'<div id="{s.sid}-{eid}-t" data-layout-allow-overflow style="position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:{x + (a[0] + a[2]) / 2:.1f}px {base + (a[1] + a[3]) / 2:.1f}px">{g}<div data-layout-allow-overlap data-layout-allow-occlusion style="{s.css(fam, size, ls, x, base, color, extra)}">{txt}</div></div>'
        if bx: t = f'<svg width="0" height="0" style="position:absolute"><filter id="{fid}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur id="{fid}g" stdDeviation="0 0"/></filter></svg><div id="{s.sid}-{eid}-w" style="position:absolute;left:0;top:0;width:1920px;height:1080px;filter:url(#{fid})">{t}</div>'
        s.box(eid, fz(n0), fz(n1), t, z)
        if path:
            for n in range(n0, n1):
                p = path(n); v = {k: round(p[q], 3) for k, q in (('x', 'x'), ('y', 'y'), ('scale', 's'), ('opacity', 'o')) if q in p}
                if 'b' in p: v['filter'] = f"blur({p['b']:.1f}px)" if p['b'] > .25 else 'none'
                if v: s.set(eid + '-t', fz(n), **v)
                if bx: s.js.append(f'tl.set("#{fid}g",{{attr:{{stdDeviation:"{p.get("bx", 0):.2f} 0"}}}},{s.t(fz(n))});')
        return x, w
    def dots(s, n1=None): s.els.append(f'<div id="{s.sid}-dots" class="clip" {s.span(fz(s.f0), fz(n1 or s.f1))} style="position:absolute;left:0;top:0;width:1920px;height:1080px;z-index:80;background:url(assets/img/dots.png) 0 0/81px 81px;mix-blend-mode:overlay;pointer-events:none"></div>')
def scene2(sid, n0, n1): s = Scene2(sid, n0, n1); SC.append(s); return s

# ==== "Back"   out of the dark
s = scene2('p1', 414, 421); s.say('back', 'Back', 416, 421, cx=960, base=580, size=110, fam='I4', ls=-.07); s.dots()

# ==== "in"   the four pictures
s = scene2('p2', 421, 429); s.video('b2.mp4'); s.say('in', 'in', 424, 429, cx=960, base=586, size=140, extra='filter:drop-shadow(0 0 14px rgba(0,0,0,.55));'); s.dots()

# ==== "2002"
s = scene2('p3', 429, 453); s.video('b3.mp4'); size, ls = 1040, -.057; w = tw('2002', 'IS', size, ls)
s.say('year', '2002', 429, 453, x=960 - w / 2, base=920, size=size, fam='IS', ls=ls, layers=[(8, .75, 1), (30, .40, 1), (90, .22, 1)], blob=False, color='#FBFCF8',
      path=lambda n: dict(x=-26 + 176 * left(n, 431, .895), s={429: 1.30, 430: 1.19, 431: 1.07}.get(n, 1.0), b={429: 34, 430: 21, 431: 9, 432: 2.4}.get(n, 0), bx={431: 6, 432: 4, 433: 2.5, 434: 1.5}.get(n, 0)))
s.dots()

# ==== "this college dropout"
s = scene2('p4', 453, 485); s.video('b4.mp4'); X = 1262
s.say('this', 'this', 454, 462, x=X, base=620, size=163); s.say('thisk', 'this', 462, 463, x=X, base=620, size=163, color='#0b0c0b', glow=0, blob=False)
s.blob('colb', 'college', 463, X, 716, 163); s.say('colk', 'college', 464, 465, x=X, base=716, size=163, color='#0b0c0b', glow=0, blob=False)
drift = lambda n: dict(x=-.35 * (n - 465)); s.say('col', 'college', 465, 485, x=X, base=716, size=163, blob=False, path=drift); s.say('drop', 'dropout', 473, 485, x=X, base=884, size=163, path=drift); s.dots(465)       # the cut-out is clean: its wall has its own dots

# ==== "walks"   black on the white corridor
s = scene2('p5', 485, 493); s.video('b5.mp4')
s.say('walks', 'walks', 485, 493, x=1292, base=560, size=158, color='#0a0b0a', glow=0, blob=False, path=lambda n: dict(x=330 * left(n, 484.4, .72), bx=58 * left(n, 484.4, .72))); s.dots()

# ==== "into Roc-A-Fella"   the marked name
s = scene2('p6', 493, 517); s.video('b6.mp4'); s.say('into', 'into', 495, 501, x=196, base=486, size=92); s.say('into2', 'into', 505, 509, x=196, base=486, size=92, blob=False); s.dots()      # not on the white page, and gone after: as the reference's side words

# ==== "in a pink polo"
s = scene2('p7', 517, 551); s.video('b7.mp4'); s.say('ina', 'in a', 518, 521, cx=960, base=592, size=148)
def zoom(n0, a, y, b): return lambda n: dict(s=1 + a * left(n, n0, .83), y=y * left(n, n0, .83), b=b * left(n, n0, .70))
s.say('pink', 'pink', 521, 532, cx=960, base=884, size=214, blob=False, path=zoom(521, 2.5, 420, 26))
s.say('polo', 'polo', 533, 551, cx=960, base=884, size=214, path=lambda n: dict(s=1 + .11 * left(n, 533, .90))); s.dots()

# ==== "in front of street guys"
s = scene2('p8', 551, 577); s.video('b8.mp4'); sz, gp, bl = 118, 26, 930; ws = [tw(t, 'I6', sz, LS) for t in ('in', 'front', 'of')]; x = 930 - (sum(ws) + 2 * gp) / 2
s.say('fin', 'in', 552, 562, x=x, base=bl, size=sz); s.say('front', 'front', 555, 562, x=x + ws[0] + gp, base=bl, size=sz); s.say('of', 'of', 560, 562, x=x + ws[0] + ws[1] + 2 * gp, base=bl, size=sz)
s.say('street', 'street', 562, 577, cx=960, base=560, size=214, blob=False, path=zoom(562, .9, 90, 15)); s.say('guys', 'guys', 571, 577, cx=960, base=742, size=214); s.dots()

# ==== "who want his beats"
s = scene2('p9', 577, 605); s.video('b9.mp4'); pan = lambda n: dict(s=1 + .62 * left(n, 576.6, .80), b=(7 * left(n, 576.6, .72) if n < 584 else 0))
for eid, t, a, b in (('who', 'who', 578, 581), ('want', 'want', 582, 585), ('his', 'his', 586, 589)): s.say(eid, t, a, b, cx=900, base=640, size=168, path=pan, blob=a != 578)
s.say('hisk', 'his', 589, 590, cx=900, base=640, size=168, color='#0a0b0a', glow=0, blob=False); s.blob('beatsb', 'beats', 590, 560, 590, 214, dark=True)
s.say('beats', 'beats', 591, 605, cx=610, base=668, size=262, blob=False, path=lambda n: dict(s=1 - .19 * left(n, 591, .80), x=230 * left(n, 591, .80), y=-150 * left(n, 591, .80), bx=26 * left(n, 591, .74))); s.dots()

# ==== "not"   black on white;  "him"   alone
s = scene2('p10', 605, 632); s.video('b10.mp4'); s.say('not', 'not', 605, 612, cx=960, base=654, size=310, color='#0a0b0a', glow=0, blob=False, path=lambda n: dict(x=311 * left(n, 605, .836), bx=32 * left(n, 605, .80)))
s.say('him', 'him', 613, 632, cx=352, base=726, size=262, path=lambda n: dict(x=64 * left(n, 613, .80), s=1 - .07 * left(n, 613, .82), bx=11 * left(n, 613, .70))); s.dots()


def SFX_B(ev, F):
    """part 2's effects (frames at 30 fps): a flash and a tick for each word born as light, a readout for the white cells, glitches on
    the negatives, a shutter per picture and per page, the big hits on 2002, the cut-out, beats, not, him; one soft swoosh"""
    f = lambda n: n / 30
    def light(n, i=12, db=-15, tick=293): ev(f(n), i, db, dur=.34); ev(f(n + 1), tick, db - 1, dur=.09)
    light(415, 12, -14)
    ev(f(421), 53, -13, dur=.16); ev(f(422), 417, -16); ev(f(423), 410, -5); ev(f(424), 417, -20); ev(f(425), 30, -21, dur=.2); ev(f(424), 421, -4)
    ev(f(429), 1282, -9, dur=1.1); ev(f(429), 18, -12); ev(f(429), 1338, -13, dur=1.3, align='peak'); ev(f(435), 417, -13); ev(f(441), 410, 1); ev(f(447), 417, -14)
    ev(f(453), 23, -14, dur=.4); ev(f(453), 67, -12, dur=.29); ev(f(454), 293, -15, dur=.09); ev(f(458), 410, -3); ev(f(462), 305, -15, dur=.12); ev(f(463), 18, -16, dur=.2); ev(f(464), 307, -16, dur=.2)
    ev(f(465), 392, -7); ev(f(465), 417, -11); light(472, 23, -16)
    ev(f(485), 851, -15); ev(f(485), 1314, -15, dur=.5); ev(f(485), 65, -11)
    for j, i in enumerate((410, 417, 410, 417, 410, 417)): ev(f(493 + 4 * j), i, 1 if i == 410 else -13, pan=(-.3, .2, -.2, .3, -.1, .1)[j]); ev(f(493 + 4 * j), 236, -17, pan=(.2, -.2, .3, -.3, .1, 0)[j])
    ev(f(494), 293, -13, dur=.09); ev(f(505), 53, -17, dur=.12)
    ev(f(517), 30, -14, dur=.3); ev(f(518), 421, 1); ev(f(519), 417, -14); ev(f(521), 806, -21); ev(f(521), 496, -12); light(532, 23, -15)
    ev(f(551), 851, -24); ev(f(552), 421, -4); ev(f(555), 101, -11, dur=.07); ev(f(560), 65, -12)
    ev(f(562), 18, -13); ev(f(562), 498, -8, dur=1.0); light(570, 12, -17); ev(f(571), 1314, -14, dur=.7)
    ev(f(577), 224, -16, dur=.4); ev(f(578), 421, 0); light(581, 23, -18); light(585, 23, -18); ev(f(588), 12, -13, dur=.3); ev(f(589), 309, -15, dur=.12); ev(f(590), 319, -9, dur=.1)
    ev(f(591), 1285, -8, dur=1.0); ev(f(591), 557, -17, dur=.5)
    ev(f(605), 392, -9); ev(f(605), 30, -18, dur=.3); ev(f(612), 12, -19, dur=.3); ev(f(613), 1276, -12, dur=.8, lp=240); ev(20.68, 1234, -8, dur=.36, lp=900)

for _o in os.listdir(os.path.join(ROOT, 'assets/img')):      # baked pictures no longer used
    if _o.startswith(('glow_', 'blob_')) and _o not in USED: os.remove(os.path.join(ROOT, 'assets/img', _o))
