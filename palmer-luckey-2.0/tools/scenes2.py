"""Scenes 2-10 of the 30 s edit (imported by build.py). Frames are local to each scene (lf), 24 fps.

The user's rule: no zoom, push, pull or pan of our own. Footage holds its frame; what moves is the footage itself,
the cuts, and the reference's own type and card devices, as measured frame by frame:
- spread caption words cut in on one frame at full strength (no fade), 2 frames before they are said
- hero words resolve from pixel blocks: big blocks, small blocks, sharp (the reference's "first" f99-f101)
- some words land stretched along their travel and snap down in held steps, with no overshoot ("billion",
  "completely", "209")
- fast moves carry a smear along the move, sized to the speed (the reference's f942); slow moves stay crisp
- one-frame punctuation: strobes, negatives, a bleached first frame, white cards before photos, silhouettes
"""
import json, math, os

from build import (Scene, S, D, T, W, H, FPS, BLACK, PAPER, YELLOW, CYAN, INK, WORDS, wf, word, ROOT, CAP_SIZE,
                   CAP_LS, CAP_BASE, HERO_LS, HEROES, BASEL, tw, cap_positions, cap_line, label, lockup,
                   lockup_final, selbox, selbox_live, hero, line_a,
                   smear_filter, pchip)

WORK = os.path.join(ROOT, '..', 'palmer-src', 'work2')
DARK = '#0b0c0e'


def px_resolve(sc, eid, lf, name, n_live, z=6, cam=None):
    """a hero word resolving: big pixel blocks (lf), small blocks (lf+1), the live word from lf+2"""
    sc.img(f'{eid}-pa', f'assets/img/px_{name}_a.png', lf, 1, z=z, cam=cam)
    sc.img(f'{eid}-pb', f'assets/img/px_{name}_b.png', lf + 1, 1, z=z, cam=cam)
    hero(sc, eid, lf + 2, n_live, name, z=z, cam=cam)


def white_card(sc, eid, lf, n, x, y, w, h, z=30, color=PAPER, radius=0):
    sc.clip(eid, lf, n, f'<div style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;'
                        f'height:{h:.0f}px;background:{color};border-radius:{radius}px"></div>', z=z)


# ===================================================================== S2 walk (film f75-157)
def s2():
    sc = Scene('s2', 75, 158)
    # the user's note: just the walk, a normal video of him with the text (no box, no cut-out, no strip), at normal
    # speed; the two spread lines as everywhere else
    sc.video('s2-walk', 'assets/clips/s2_walkn.mp4', 0, 83)
    starts = [0] + [sc.lw(i) for i in (10, 11, 12, 13, 14)]
    cap_line(sc, 's2-a', [9, 10, 11, 12, 13, 14], sc.lw(15), starts=starts, z=30)
    cap_line(sc, 's2-b', [15, 16, 17, 18, 19, 20, 21], 83, z=30, gaps=(60, 340))   # 7 words: inside 240-1680
    # f120: one high-key frame (black stays black, the picture blows out)
    sc.flash_dodge('s2-flash', 82, 1)
    return sc


# ===================================================================== S3 outfit (film f158-227)
# the reference's "Pc Build" cards (f936-1182), measured edge by edge: card 1 rises from the bottom edge and settles
# full width; card 2 (constant width) slides in from the right while card 1 narrows; card 3 does the same and the
# three re-flow into columns. Progress per reference frame (slow start, a fast middle, a long settle):
P_RISE = [0.0, 0.023, 0.099, 0.251, 0.594, 0.746, 0.822, 0.873, 0.933, 0.953, 0.968, 0.979, 0.987, 0.993, 1.0]
P_TWO = [0.0, 0.007, 0.026, 0.038, 0.053, 0.071, 0.094, 0.123, 0.160, 0.214, 0.302, 0.496, 0.689, 0.777, 0.831,
         0.899, 0.922, 0.940, 0.955, 0.967, 0.977, 0.985, 0.992, 1.0]
P_THREE = [0.0, 0.035, 0.086, 0.165, 0.334, 0.647, 0.772, 0.838, 0.883, 0.914, 0.937, 0.955, 0.980, 0.988, 0.993,
           0.997, 1.0]
CARD_TOP, CARD_BOT, CARD_L, CARD_R = 96, 900, 63, 1856
CARD_SRC = [  # clip, its B&W twin (or None), focus point in the source (px), when the card turns grey
    ('s3_ff', 's3_ff_bw', (1600, 900), 'two'),
    ('s3_sh', 's3_sh_bw', (1470, 560), 'three'),
    ('s3_shirt', None, (480, 600), None),
]


def s3():
    sc = Scene('s3', 158, 228)
    a_rise, a_two, a_three = 0, 13, 34
    w2 = (CARD_R - CARD_L - 30) / 2
    w3 = (CARD_R - CARD_L - 2 * 26) / 3
    ch = CARD_BOT - CARD_TOP

    def prog(keys, a, x):
        return pchip(keys, x - a, end1=0.0)

    def layout(x):
        p1, p2, p3 = prog(P_RISE, a_rise, x), prog(P_TWO, a_two, x), prog(P_THREE, a_three, x)
        r1 = CARD_R - (CARD_R - (CARD_L + w2)) * p2 - (w2 - w3) * p3
        l2 = r1 + (80 - 50 * p2) - 4 * p3
        r2 = l2 + w2 - (w2 - w3) * p3
        l3 = r2 + 80 - 54 * p3
        r3 = l3 + w3
        rise = (1 - p1) * (1080 - CARD_TOP)
        return rise, [(CARD_L, r1), (l2, r2), (l3, r3)]
    starts = [a_rise, a_two, a_three]
    lens = [70 - a for a in starts]
    for k, (clip, bw, (fx, fy), grey) in enumerate(CARD_SRC):
        sw, sh = (960, 1200) if clip == 's3_shirt' else (1920, 1080)
        maxw = CARD_R - CARD_L if k == 0 else w2 if k == 1 else w3
        s = max(maxw / sw, ch / sh)
        cw, chh = sw * s, sh * s
        oy = min(max(fy * s - ch / 2, 0), chh - ch)
        x_base = CARD_L
        # the card: an untimed wrapper holds the window (a rounded clip) and the rise; inside it the picture keeps
        # its scale and slides only as far as needed to keep its subject in the window; only the videos are timed
        sc.camera(f's3-c{k}', z=10 + k)
        sc.camera(f's3-m{k}', z=1, cam=f's3-c{k}',
                  style=f'left:{x_base}px;top:{CARD_TOP - oy:.0f}px;width:{cw:.0f}px;height:{chh:.0f}px')
        for tag, src in (('c', clip), ('g', bw)):
            if not src:
                continue
            sc.video(f's3-v{k}{tag}', f'assets/clips/{src}.mp4', starts[k], lens[k], media_start=0.05, z=1 if tag == 'c' else 2,
                     cam=f's3-m{k}', box=(0, 0, round(cw), round(chh)), extra='opacity:0' if tag == 'g' else '')
        sc.set(f'#s3-c{k}', 0, {'clipPath': f'inset({CARD_TOP}px 0px {H - CARD_BOT}px {W}px round 16px)'})

        def frame(x, k=k, s=s, cw=cw, fx=fx):
            rise, cards = layout(x)
            l, r = cards[k]
            inset = f'inset({CARD_TOP}px {W - r:.1f}px {H - CARD_BOT}px {l:.1f}px round 16px)'
            if k == 0:
                dx = min(0.0, (r - 60) - (x_base + fx * s))
            else:
                dx = r - (x_base + cw)
            dx = min(max(dx, r - x_base - cw), l - x_base)
            return {'clipPath': inset, 'y': round(rise, 1) if k == 0 else 0}, round(dx, 1)
        for x, t in sc.ticks(starts[k], 70):
            props, dx = frame(x)
            sc.set_at(f'#s3-c{k}', t, props)
            sc.set_at(f'#s3-m{k}', t, {'x': dx})
        if grey:
            g0 = (a_two + 13) if grey == 'two' else (a_three + 6)
            sc.path(f'#s3-v{k}g', g0, [{'opacity': 0.0}, {'opacity': 0.45}, {'opacity': 0.85}, {'opacity': 1.0}])
    # the words along the bottom, as the reference's "Only seven days later" (one at a time, wide apart)
    cap_line(sc, 's3-w', [22, 23, 24, 25], 70, base=1003, size=70, z=40, span=(CARD_L + 10, CARD_R - 10),
             gaps=(120, 900))
    return sc


# ===================================================================== S4 fired (film f228-284)
def s4():
    sc = Scene('s4', 228, 285)
    meta = json.load(open(os.path.join(WORK, 's4_fired.json')))
    cap, wx, wy = meta['cap'], meta['wx'], meta['wy']
    # one line through the whole flip-book, as the reference's "sold | 53 Million | copies" (f40-69): the label box
    # 50 px left of the highlight, the highlight 45 px left of the word, 41 px above its cap, 57 px below; all
    # centred on y 540, "fired" centred on the frame
    hl_x, hl_y, hl_h, hl_w = wx - 45, wy - 41, cap + 41 + 57, 545
    lab_base = 569
    lab_w = tw('Facebook', 90, ls=-0.05) + 60
    lab_x = round(hl_x - 50 - lab_w)
    rx = hl_x + hl_w + 50
    # f0-7: Zuckerberg at his desk with the Facebook wordmark over him, as it was first (the user: the wordmark first,
    # then the other "Facebook"; never both at once, nothing moving); f8-11 the wordmark gone, "Facebook" lands the
    # way the reference's "sold" does (f31 a glitch slice, f32 the label box, f33 the grey high-key card, f35
    # overexposed white) and stays where it is for the whole beat
    sc.video('s4-soc', 'assets/clips/s4_social.mp4', 0, 12)
    logo = open(os.path.join(ROOT, 'assets', 'img', 'facebook_2015_white.svg')).read()
    logo = logo[logo.index('<svg'):].replace('width="266px" height="100px"', 'width="940" height="353"')
    sc.clip('s4-logo', 0, 8, f'<div style="position:absolute;left:490px;top:352px;width:940px;height:353px">{logo}</div>',
            z=10)
    sc.clip('s4-slice', 8, 1,
            f'<div style="position:absolute;left:{lab_x - 30}px;top:{lab_base - 92}px;width:{lab_w + 380:.0f}px;'
            f'height:70px;background:#000"></div>'
            f'<div style="position:absolute;left:{lab_x + 240}px;top:{lab_base - 78}px;width:460px;height:42px;'
            f'background:#8b8f92"></div>'
            f'<div style="position:absolute;left:{lab_x + 150}px;top:{lab_base - 90}px;font:66px/1 \'HN Medium\';'
            f'color:#fff;transform:scaleX(1.7);transform-origin:0 0">Facebook</div>', z=30)
    label(sc, 's4-lab0', 9, 1, 'Facebook', lab_x, lab_base, z=30)
    sc.clip('s4-card', 10, 1, '<div style="position:absolute;left:330px;top:140px;width:672px;height:792px;'
                              '-webkit-backdrop-filter:grayscale(1) brightness(1.55) contrast(0.85);'
                              'backdrop-filter:grayscale(1) brightness(1.55) contrast(0.85)"></div>', z=20,
            attrs='data-layout-allow-occlusion')
    label(sc, 's4-labw', 10, 1, 'Facebook', lab_x, lab_base, bg=INK, fg=DARK, z=45)
    sc.flash_high('s4-wh', 11, 1, z=25, color='#e9e9e6')
    sc.text('s4-labk', 11, 1, 'Facebook', lab_x + 30, base=lab_base, size=90, ls=-0.05, color=DARK, z=45)
    # f12-30 (ref f40-69): the found headlines, a new page every 1-2 frames, light and dark, "fired" on one spot
    seq = [('cnet_l', 2), ('wsjb_d', 2), ('cnet_d', 2), ('wsjc_d', 2), ('wsjb_l', 2), ('cnet_l', 1), ('wsjd_l', 2),
           ('cnet_d', 2), ('wsjc_l', 2), ('wsjd_d', 2), ('cnet_l', 2)]
    lf = 12
    for k, (name, n) in enumerate(seq):
        sc.img(f's4-p{k}', f'assets/img/s4_fired_{name}.jpg', lf, n, z=5)
        lf += n
    p_end = lf                                          # 33
    label(sc, 's4-lab', 12, p_end - 12, 'Facebook', lab_x, lab_base, z=20)
    # the highlight: a thin bar at the left of the "f" two frames in, growing to the right at the reference's pace
    # (speeding up to ~54 px a frame), inverting the page under it: black box on light pages, white on dark
    sc.clip('s4-hl', 14, p_end - 14, f'<div id="s4-hl-b" style="position:absolute;left:{hl_x}px;top:{hl_y}px;'
                                      f'width:{hl_w}px;height:{hl_h}px;background:#fff;transform-origin:0 50%"></div>',
            z=8, style='mix-blend-mode:difference', attrs='data-layout-allow-occlusion')
    widths = [12, 30, 54, 84, 120, 162, 210, 264, 318, 372, 426, 480, 534, 545]
    sc.path('#s4-hl-b', 14, [{'scaleX': w / hl_w} for w in widths], nd=4)
    # "him", "him at", "him at 24" in a box like the label's, sliding in from the right edge (ref f68-69, "copies")
    # and growing word by word
    lh, la, l24 = sc.lw(28) + 1, sc.lw(29) + 1, sc.lw(30) + 1
    smear_filter(sc, 's4-rb-mb')
    for eid, a, b, txt in (('s4-rb0', lh, la, 'him'), ('s4-rb1', la, l24, 'him at'), ('s4-rb2', l24, p_end, 'him at 24')):
        label(sc, eid, a, b - a, txt, rx, lab_base, z=20)
    sc.set('#s4-rb0-in', lh, {'filter': 'url(#s4-rb-mb)'})
    sc.path('#s4-rb0-in', lh, [{'x': W - rx - 55}, {'x': 300}, {'x': 90}, {'x': 18}, {'x': 0}], blur='s4-rb-mb')
    # f33-54: a match cut to black (the user): the same three words exactly where they sat on the pages, the label's
    # word and the box's words at 90 px, "fired" at the pages' size and place; they hold, no zoom, nothing joins in
    f_size = cap / 0.72

    def match(color):
        return (f'<div style="position:absolute;left:{lab_x + 30}px;top:{lab_base - 0.76 * 90:.1f}px;'
                f'font:90px/1 \'HN Medium\';letter-spacing:-0.05em;color:{color};white-space:nowrap">Facebook</div>'
                f'<div style="position:absolute;left:{wx}px;top:{wy + cap - 0.76 * f_size:.1f}px;'
                f'font:{f_size:.1f}px/1 \'HN Medium\';letter-spacing:-0.05em;color:{color};white-space:nowrap">'
                f'fired</div>'
                f'<div style="position:absolute;left:{rx + 30}px;top:{lab_base - 0.76 * 90:.1f}px;'
                f'font:90px/1 \'HN Medium\';letter-spacing:-0.05em;color:{color};white-space:nowrap">him at 24</div>')
    sc.clip('s4-match', p_end, 55 - p_end, match(INK), z=55)
    # f55-56 (ref f78-79): the strobe; the user's montage takes over on its own white frame (S5)
    sc.solid('s4-st1', 55, 1, PAPER, z=60)
    sc.clip('s4-lk', 55, 1, match(DARK), z=61)
    sc.clip('s4-lw', 56, 1, match(INK), z=61)
    return sc


# ===================================================================== S5 worth (film f285-383)
MONEY_SMALL, MONEY_BIG = 148, 450
BIG_BASE = 706
L05_T0 = 11.84             # the user's montage: its t=0 is VO 11.84 s (audio correlation 0.885)


def money_layout():
    w61 = tw('61', MONEY_BIG, ls=HERO_LS)
    wb = tw('billion', MONEY_BIG, ls=HERO_LS)
    gap = 69
    x61 = round(960 - (w61 + gap + wb) / 2)
    return x61, round(x61 + w61 + gap)


BILLION_XB = (money_layout()[1], BIG_BASE)
DOLLARS_XB = (round(960 - tw('dollars', MONEY_BIG, ls=HERO_LS) / 2), BIG_BASE)


def letters_html(cls, txt, x, base, size, ls, color=INK, fam='HN Medium'):
    """a word as one absolutely placed span per letter (for the panoramic widen); returns html and letter centres"""
    from build import pil_font
    f = pil_font(fam, size)
    out, cx, xs = '', x, []
    for j, ch in enumerate(txt):
        adv = f.getlength(ch)
        out += (f'<div class="{cls}" id="{cls}{j}" style="position:absolute;left:{cx:.1f}px;'
                f'top:{base - BASEL[fam] * size:.1f}px;font:{size}px/1 \'{fam}\';color:{color};white-space:pre;'
                f'transform-origin:50% 62%">{ch}</div>')
        xs.append(cx + adv / 2)
        cx += adv + ls * size
    return out, xs


def s5():
    sc = Scene('s5', 285, 384)
    # f0-65: the user's montage, untouched, in sync with the voice: "Now, his weapons company is worth $61 billion",
    # up to the last frame of its "$61 billion" card (its frame 82); its closing money-counting b-roll is cut
    clip_start = (sc.f0 - 0.5) / FPS
    sc.video('s5-l05', 'assets/clips/s5_l05.mp4', 0, 66, media_start=clip_start - L05_T0)
    # f66-95: our money montage in its place, first frame bleached; only "dollars" is written (the montage already
    # said "$61 billion"): it cuts in clean at full strength like the reference's "dollars." (f164), then the
    # reference's panoramic widen (f166-179); then black
    m0 = 66
    sc.video('s5-flip', 'assets/clips/s5_flip3.mp4', m0, 96 - m0)
    sc.flash_dodge('s5-bleach', m0, 1)
    xd, base = DOLLARS_XB
    wd = tw('dollars', MONEY_BIG, ls=HERO_LS)
    ld = sc.lw(39)
    hd, cd = letters_html('s5-D', 'dollars', xd, base, MONEY_BIG, HERO_LS)
    sc.clip('s5-dol', ld, 96 - ld, f'<div id="s5-dol-g" style="position:absolute;left:0;top:0;width:{W}px;'
                                           f'height:{H}px;transform-origin:{xd + wd / 2:.0f}px '
                                           f'{base - 0.36 * MONEY_BIG:.0f}px" data-layout-allow-overlap>{hd}</div>',
            z=30, attrs='data-layout-allow-overlap')
    # the panoramic widen: the middle of the word holds, letters move out and stretch wider the further out they sit
    # (the cube of their distance), faster every frame; the ends dip and tilt a little
    p0, p1 = ld + 2, 95                                # the reference: "dollars." f164, the widen f166-179
    x0 = xd + wd / 2

    def frac(x):
        t = min(max((x - p0) / (p1 - p0), 0.0), 1.0) * 15
        return (4.7 * t + 0.38 * t * t) / (4.7 * 15 + 0.38 * 225)
    for j_, c in enumerate(cd):
        d = c - x0
        u = d / 560

        def fn(x, d=d, u=u):
            a = frac(x)
            A = 0.62 * a
            return {'x': A * d * u * u, 'scaleX': 1 + 3 * A * u * u, 'y': 30 * a * abs(u) ** 3,
                    'rotation': 7 * a * (1 if d > 0 else -1) * u * u}
        sc.each(f'#s5-D{j_}', p0, p1 + 1, fn, nd=2)
    sc.solid('s5-blk', 96, 3, BLACK, z=70)
    return sc


# ===================================================================== S6 kid (film f384-457)
def brackets(x, y, w, h, L=72, t=12, color='#ffffff'):
    b = ''
    for cx, cy, sx, sy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        hx = cx if sx > 0 else cx - L
        hy = cy if sy > 0 else cy - t
        vx = cx if sx > 0 else cx - t
        vy = cy if sy > 0 else cy - L
        b += (f'<div style="position:absolute;left:{hx:.0f}px;top:{hy:.0f}px;width:{L}px;height:{t}px;'
              f'background:{color}"></div><div style="position:absolute;left:{vx:.0f}px;top:{vy:.0f}px;'
              f'width:{t}px;height:{L}px;background:{color}"></div>')
    return b


def s6():
    sc = Scene('s6', 384, 458)
    # young Palmer at his bench in 2012 (a real video, WSJ 1:32.5), the whole of "So how does a kid who fixed
    # broken"; the 2012 Kickstarter clip itself moves to S10 ("in his parents' garage") so nothing repeats
    sc.video('s6-bench', 'assets/clips/s6_bench.mp4', 0, 42, rate=0.82)     # stays inside the shot (cut at 94.04)
    idx = [40, 41, 42, 43, 44, 45]
    pos_a = cap_positions(idx)
    until = sc.lw(46)
    for k, (i, (t, x, w)) in enumerate(zip(idx, pos_a)):
        if i != 44:
            sc.text(f's6-a{k}', sc.lw(i), until - sc.lw(i), t, x, base=CAP_BASE, z=45)
    # "kid" (the user: no blue reticle, something from the reference): the reference's "Leaker" (f445-448). A tall
    # white card with the word black and stretched, the word white and stretched on the picture, the card again,
    # shorter, then the word at rest in the line, in an italic serif
    _, xk, wk = pos_a[4]
    lk = sc.lw(44)
    ckx = xk + wk / 2

    def kid(color, size, sy, cy=545):
        return (f'<div style="position:absolute;left:{ckx:.0f}px;top:{cy - 0.55 * size:.0f}px;'
                f'transform:translateX(-50%) scaleY({sy});transform-origin:50% 55%;'
                f'font:italic {size}px/1.1 \'Instrument Serif\';color:{color};white-space:nowrap">kid</div>')

    def card(y0, y1):
        return (f'<div style="position:absolute;left:{ckx - 120:.0f}px;top:{y0}px;width:240px;height:{y1 - y0}px;'
                f'background:#f4f4f1"></div>')
    sc.clip('s6-k0', lk, 1, card(0, H) + kid(DARK, 130, 5.6), z=46)
    sc.clip('s6-k1', lk + 1, 1, kid(INK, 130, 4.8), z=46)
    sc.clip('s6-k2', lk + 2, 1, card(270, 820) + kid(DARK, 130, 3.2), z=46)
    sc.clip('s6-k3', lk + 3, until - lk - 3, kid(INK, 104, 1.0, cy=CAP_BASE - 0.36 * 104), z=46)
    # "iPhones": the selection box snaps onto the word, then grows big slowly, on twos (the reference's low frame
    # rate), into the card; the broken-iPhone pictures are inside it while it grows, a new one every 2 frames
    L2 = cap_line(sc, 's6-b', [46, 47, 48], sc.lw(49), z=45)
    cap_line(sc, 's6-c', [49, 50, 51], 74, z=45, color=DARK, span=(170, 1130))   # clear of the card
    xi, wi_, li = L2[48]
    selbox(sc, 's6-sel0', li, 2, xi - 18, 494, wi_ + 36, 98, z=40)
    cx = xi + wi_ / 2
    fx, fy, fw, fh = min(cx - 300, W - 660), 150, 600, 760
    sx0, sy0, sw0, sh0 = xi - 18, 494, wi_ + 36, 98
    g0 = li + 2
    lp = sc.lw(49)                                     # "for": the paper comes with the line's first word
    grow = [0.16, 0.34, 0.52, 0.7, 0.86, 1.0]

    def gbox(p):
        return (sx0 + (fx - sx0) * p, sy0 + (fy - sy0) * p, sw0 + (fw - sw0) * p, sh0 + (fh - sh0) * p)
    for k, p in enumerate(grow):
        f = g0 + 2 * k
        n = 2 if k < len(grow) - 1 else 72 - f
        selbox(sc, f's6-sg{k}', f, min(n, max(1, lp - f)) if f < lp else n, *gbox(p), z=40,
               color='#ffffff' if f < lp else DARK)
        if f < lp < f + n:
            selbox(sc, f's6-sgk{k}', lp, f + n - lp, *gbox(p), z=40, color=DARK)
    order = [0, 6, 1, 7, 2, 8, 3, 9, 4, 10, 5, 11]
    cards = ''.join(f'<img class="s6-c" id="s6-c{k}" src="assets/img/s6_card_{k}.jpg" style="position:absolute;'
                    f'left:{fx:.0f}px;top:{fy}px;width:{fw}px;height:{fh}px;opacity:0">' for k in range(12))
    sc.clip('s6-card', g0, 72 - g0, cards, z=20)
    for k, p in enumerate(grow):                      # the window grows with the square, on twos
        bx, by, bw, bh = gbox(p)
        sc.set('#s6-card-in', g0 + 2 * k, {'clipPath': f'inset({by:.1f}px {W - bx - bw:.1f}px {H - by - bh:.1f}px '
                                                        f'{bx:.1f}px)'})
    for j_, c in enumerate(order):
        f = g0 + 2 * j_
        if f >= 72:
            break
        sc.set('#s6-card .s6-c', f, {'opacity': 0})
        sc.set(f'#s6-c{c}', f, {'opacity': 1})
    # "for pocket money": the ground cuts to paper (the reference's "DMCA takedowns", f784-811); black type, the
    # handles go dark, 1-bit pixel bills and a coin print in on twos, each as grey blocks first
    sc.solid('s6-paper', lp, 74 - lp, PAPER, z=15)
    for k, (img, x, y) in enumerate((('bill', 250, 180), ('coin', 700, 230), ('bill', 360, 700),
                                      ('bill', 820, 660))):
        f0 = lp + 2 * k
        sc.img(f's6-g{k}', f'assets/img/s6_px_{img}_grey.png', f0, 1, x=x, y=y, z=18)
        sc.img(f's6-i{k}', f'assets/img/s6_px_{img}_k.png', f0 + 1, 72 - f0 - 1, x=x, y=y, z=18)
    # f72 (reference f411 / f461): one frame of white with the next subject, the Fury, as a black silhouette
    sc.img('s6-stamp', 'assets/img/s7_sil_fury.png', 72, 1, z=60)
    return sc


# ===================================================================== S7 jets (film f458-550)
def s7():
    sc = Scene('s7', 458, 551)
    sc.video('s7-taxi', 'assets/clips/s7_taxi.mp4', 0, 6)
    sc.video('s7-fly', 'assets/clips/s7_fly.mp4', 6, 9, media_start=0.25)
    cap_line(sc, 's7-a', [52, 53, 54], 15)
    sc.flash_negative('s7-neg0', 13, 2)
    # "FIGHTER", then "JETS": wide display type across the top over the take-off (the reference's "FIRING"),
    # then four frames of the dithered negative with the word still on
    sc.video('s7-take', 'assets/clips/s7_takeoff.mp4', 15, 12, media_start=0.39)
    wide = dict(size=330, font='HN Heavy', ls=0.0, z=20, anchor='center',
                style='transform:translateX(-50%) scaleX(1.4);transform-origin:50% 0')
    lf_f, lf_j = sc.lw(55), sc.lw(56)
    sc.text('s7-fi', lf_f, lf_j - lf_f, 'FIGHTER', 960, base=330, **wide)
    sc.text('s7-je', lf_j, 31 - lf_j, 'JETS', 960, base=330, **wide)
    sc.img('s7-dn1', 'assets/img/s7_dneg_a.png', 27, 2, z=10)
    sc.img('s7-dn2', 'assets/img/s7_dneg_b.png', 29, 2, z=10)
    # the military, a cut every 5-7 frames, the line on the caption baseline; one negative frame
    clips = [('s7_apache', 31, 7, 0.04), ('s7_f16', 38, 6, 0.04), ('s7_ch53', 44, 6, 0.04), ('s7_tank', 50, 5, 0.04),
             ('s7_static', 55, 7, 0.04), ('s7_fly', 62, 5, 0.45)]
    for k, (c, a, n, m) in enumerate(clips):
        sc.video(f's7-m{k}', f'assets/clips/{c}.mp4', a, n, media_start=m)
    sc.flash_negative('s7-neg1', 55, 1)
    cap_line(sc, 's7-b', [57, 58, 59, 60, 61], 67)
    # "on earth": a white globe icon, halftone-dot rings rippling out on twos, white inversions
    lo = 67
    gx, gy, gr = 960, 540, 150                    # the user: the globe in the centre, between "on" and "earth"
    globe = (f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0">'
             f'<g fill="none" stroke="{INK}" stroke-width="9" transform="translate({gx},{gy})">'
             f'<circle r="{gr}"/><ellipse rx="{gr * 0.42:.0f}" ry="{gr}"/><ellipse rx="{gr * 0.8:.0f}" ry="{gr}"/>'
             f'<line x1="-{gr}" y1="0" x2="{gr}" y2="0"/><path d="M-{gr * 0.87:.0f} -{gr * 0.5:.0f} '
             f'Q0 -{gr * 0.3:.0f} {gr * 0.87:.0f} -{gr * 0.5:.0f}"/><path d="M-{gr * 0.87:.0f} {gr * 0.5:.0f} '
             f'Q0 {gr * 0.3:.0f} {gr * 0.87:.0f} {gr * 0.5:.0f}"/></g></svg>')
    sc.clip('s7-globe', lo, 92 - lo, globe, z=20)
    for r_i in range(3):
        f0 = lo + 2 + r_i * 6
        n = 92 - f0
        dots = ''
        for rr, cnt in ((100, 90), (109, 98), (118, 106)):
            dots += ''.join(f'<circle cx="{math.cos(2 * math.pi * k / cnt) * rr:.1f}" '
                            f'cy="{math.sin(2 * math.pi * k / cnt) * rr:.1f}" r="2.6"/>' for k in range(cnt))
        sc.clip(f's7-ring{r_i}', f0, n, f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0">'
                                        f'<g transform="translate({gx},{gy})"><g id="s7-rg{r_i}" fill="{INK}">'
                                        f'{dots}</g></g></svg>', z=19, attrs='data-layout-allow-occlusion')
        sc.set(f'#s7-rg{r_i}', f0, {'svgOrigin': '0 0'})
        sc.each(f'#s7-rg{r_i}', f0, 92, lambda x, f0=f0: {'scale': 1.6 + max(0.0, x - f0) * 0.42,
                                                          'opacity': max(0.0, 0.85 - max(0.0, x - f0) / 22)})
    cap_line(sc, 's7-c', [62, 63], 92, gap=440)
    # f92 (reference f411): white with the next shot's subject as a black pixel silhouette
    sc.img('s7-sil', 'assets/img/s8_sil_palmer.png', 92, 1, z=60)
    sc.flash_negative('s7-inv1', 76, 1)
    sc.flash_negative('s7-inv2', 79, 2)
    return sc


# ===================================================================== S8 name (film f551-600)
NAME_SIZE, NAME_BASE, NAME_SX = 437, 430, 0.71


def name_html(color=INK, show_luckey=True):
    o = '' if show_luckey else 'opacity:0'
    return (f'<div style="position:absolute;left:26px;top:{NAME_BASE - BASEL["HN Medium"] * NAME_SIZE:.1f}px;'
            f'font:{NAME_SIZE}px/1 \'HN Medium\';letter-spacing:{HERO_LS}em;color:{color};white-space:pre;'
            f'transform:scaleX({NAME_SX});transform-origin:0 0">Palmer <span style="{o}">Luckey</span></div>')


def s8():
    sc = Scene('s8', 551, 601)
    m0 = 4 / FPS
    # the original (v5), which the user wants back: the B&W plate, the name behind his head, the colour cut-out with
    # the yellow stepped outline on top, all three on one clock; f1 (reference f413): one frame with the plate white
    sc.video('s8-plate', 'assets/clips/s8_arms_bw.mp4', 0, 41, media_start=m0, rate=0.9)
    sc.solid('s8-white', 1, 1, PAPER, z=2)
    sc.video('s8-cut', 'assets/cut/s8_arms.webm', 0, 41, media_start=m0, rate=0.9, z=10)
    cap_line(sc, 's8-a', [64, 65, 66], sc.lw(67), z=20)
    lp, ll = sc.lw(67), sc.lw(68)
    sc.clip('s8-pal', lp, ll - lp, name_html(show_luckey=False), z=5)
    sc.clip('s8-name', ll, 39 - ll, name_html(), z=5)
    # exit triplet (reference f438-440): negative, desaturated, overexposed white with black type; then black
    sc.clip('s8-nm39', 39, 2, name_html(), z=5)
    sc.flash_negative('s8-neg', 39, 1)
    sc.flash_grey('s8-grey', 40, 1)
    sc.flash_high('s8-wh', 41, 1, color='#bdbdb9', z=40)
    sc.clip('s8-blk-type', 41, 1, name_html(color=DARK), z=41)
    sc.solid('s8-blk', 42, 8, BLACK, z=45)
    return sc


# ===================================================================== S9 seventeen (film f601-689)
def s9():
    sc = Scene('s9', 601, 690)
    phys = json.load(open(os.path.join(ROOT, 'tools', 's9_physics60.json')))     # sampled at 60 fps
    # "At" small on top; "17" as LCD pixels, then super-condensed, rising 1.34x tall and relaxing in 6 frames
    # (the reference's "209", f505-518)
    # the user: the old "At 17" was bad. "At" small and centred, "17" a centred hero word resolving from big pixel
    # blocks to small blocks to sharp (the reference's "first", f99-101)
    sc.text('s9-at', sc.lw(69), 18 - sc.lw(69), word(69), 960, base=300, z=20, anchor='center')
    l17 = sc.lw(70)
    px_resolve(sc, 's9-17', l17, 'seventeen', 18 - l17 - 2, z=20)
    # "he decides": the simulator as 1-bit dither on twos, white glitch rectangles
    sc.video('s9-sim', 'assets/clips/s9_sim_dither2.mp4', 18, 18, media_start=0.2)   # 1-bit figure on black
    for k, (f, x, y, w, h) in enumerate(((21, 1240, 120, 300, 40), (25, 220, 700, 420, 30), (29, 1300, 820, 180, 60),
                                         (33, 600, 160, 240, 34))):
        sc.clip(f's9-gl{k}', f, 1, f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
                                   f'background:#f2f2f2"></div>', z=15)
    cap_line(sc, 's9-a', [71, 72], 36)
    # a row of 8 clones going from 1-bit white to colour, left to right on twos; white inversions
    l_row = 36
    CL_Y = 318                                   # the user: the row and its line in the centre of the frame
    xs = [round(960 + (i - 3.5) * 165 - 105) for i in range(8)]
    for i in range(8):
        smear_filter(sc, f's9-mb{i}')
        sc.img(f's9-cl{i}', f'assets/img/s9_clone_{i}.png', l_row + 2 * i, 89 - l_row - 2 * i, x=xs[i], y=CL_Y, w=210,
               h=235, z=10 + i, inner_style=f'transform-origin:{xs[i] + 105}px {CL_Y + 117}px;filter:url(#s9-mb{i})')
    sc.flash_negative('s9-inv1', 42, 2)
    sc.flash_negative('s9-inv2', 46, 2)
    cap_line(sc, 's9-b', [73, 74, 75, 76, 77, 78], sc.lw(79), base=CL_Y + 235 + 118)
    # "sucks": the clones are knocked out of frame (precomputed rigid bodies, smeared along their speed); the word
    # lands 3x tall and squashes to normal by the 6th frame, then erodes from the left into blocks
    ls_ = sc.lw(79)
    frames = phys['frames']

    def body(tau, i):
        """clone i, tau seconds after the hit: linear between the simulation's 60 fps samples"""
        q = max(0.0, tau * 60)
        k = min(int(q), len(frames) - 2)
        f = min(q - k, 1.0)
        a, b = frames[k][i], frames[k + 1][i]
        return {key: a[key] + (b[key] - a[key]) * f for key in a}
    prev = [None] * 8
    for x, t in sc.ticks(ls_, 89):
        for i in range(8):
            b = body((x - ls_) / FPS, i)
            sc.set_at(f'#s9-cl{i}-in', t, {'x': round(b['x'], 1), 'y': round(b['y'], 1), 'rotation': round(b['rz'], 1),
                                           'rotationX': round(b['rx'], 1), 'rotationY': round(b['ry'], 1),
                                           'transformPerspective': 1200})
            vx, vy = (b['x'] - prev[i]['x'], b['y'] - prev[i]['y']) if prev[i] else (0.0, 0.0)
            sc.set_at(f'#s9-mb{i}-g', t, {'attr': {'stdDeviation': f'{abs(vx) * 0.17:.1f} {abs(vy) * 0.17:.1f}'}})
            prev[i] = b
    size, base = 330, 640
    wsx = tw('sucks', size, ls=HERO_LS)
    xs0 = round(960 - wsx / 2)
    sc.text('s9-sucks', ls_, 89 - ls_, 'sucks', xs0, base=base, size=size, ls=HERO_LS, z=30,
            style=f'transform-origin:50% {(BASEL["HN Medium"] - 0.26) * size:.0f}px')
    sc.steps('#s9-sucks-t', ls_, [{'scaleY': 3.0}] * 3 + [{'scaleY': 1.7}, {'scaleY': 1.25}, {'scaleY': 1.08},
                                                           {'scaleY': 1.0}])
    cells = ''
    top = base - 0.76 * size
    for r in range(5):
        for c in range(24):
            cells += (f'<div class="s9e s9e{c // 3}" style="position:absolute;'
                      f'left:{xs0 - 10 + c * (wsx + 20) / 24:.0f}px;top:{top + r * 0.9 * size / 5:.0f}px;'
                      f'width:{(wsx + 20) / 24 + 1:.0f}px;height:{0.9 * size / 5 + 1:.0f}px;background:{BLACK};'
                      f'opacity:0"></div>')
    sc.clip('s9-erode', ls_ + 9, 89 - ls_ - 9, cells, z=31, attrs='data-layout-allow-occlusion')
    for k in range(8):
        sc.set(f'#s9-erode .s9e{k}', ls_ + 9 + k, {'opacity': 1})
    return sc


# ===================================================================== S10 Oculus (film f690-776)
def s10():
    sc = Scene('s10', 690, 777)
    # the forge (Iron Man's cave): the hammer, the sparks; young Palmer with his prototype. Still frames.
    l_in = sc.lw(85)                                   # "in": the garage line and the prototype shot
    sc.video('s10-ham', 'assets/clips/s10_hammer.mp4', 0, 12, media_start=0.05)
    sc.video('s10-spk', 'assets/clips/s10_sparks.mp4', 12, l_in - 12, media_start=0.3)
    # the user: a video here, not the still. Young Palmer in his workshop, the 2012 Kickstarter clip (WSJ 1:31.3)
    sc.video('s10-kick', 'assets/clips/s10_kick.mp4', l_in, 46 - l_in, media_start=0.04)
    cap_line(sc, 's10-a', [80, 81, 82, 83, 84], l_in)
    cap_line(sc, 's10-b', [85, 86, 87, 88], 46)
    # black: a cool dot where the logo will be; on "Oculus" the mark grows out of it and the letters build one a
    # frame (the reference's Windows logo, pane by pane); "Rift"; then a flash
    lo, lr = sc.lw(89), sc.lw(90)
    svg = open(os.path.join(ROOT, 'assets', 'img', 'oculus_white.svg')).read()
    svg = svg[svg.index('<svg'):]
    svg = svg.replace('<svg', '<svg viewBox="0 0 986.2 212.38" width="740" height="159" ', 1).replace('id="',
                                                                                                    'id="s10-')
    lx, ly, lw_, lh = 590, 460, 740, 159
    mark_cx, mark_cy = lx + 352 / 986.2 * lw_ / 2, ly + lh / 2
    glow = 'drop-shadow(0 0 14px rgba(150,205,255,0.85)) drop-shadow(0 0 40px rgba(120,190,255,0.5))'
    sc.clip('s10-dot', 50, lo - 50, f'<div style="position:absolute;left:{mark_cx - 9:.0f}px;top:{mark_cy - 9:.0f}px;'
                                    f'width:18px;height:18px;border-radius:9px;background:#dff1ff;'
                                    f'box-shadow:0 0 22px 8px rgba(140,200,255,0.8)"></div>', z=20)
    sc.clip('s10-logo', lo, 87 - lo, f'<div id="s10-logo-t" style="position:absolute;left:{lx}px;top:{ly}px;'
                                     f'width:{lw_}px;height:{lh}px;filter:{glow}">{svg}</div>', z=20)
    parts = ['#s10-path43', '#s10-path41', '#s10-path49', '#s10-path53', '#s10-logo-t rect', '#s10-path45',
             '#s10-path47']
    for sel in parts:
        sc.set(sel, lo, {'opacity': 0})
    sc.set('#s10-path43', lo, {'opacity': 1, 'scale': 0.3, 'transformOrigin': '50% 50%'})
    sc.path('#s10-path43', lo, [{'scale': 0.3}, {'scale': 0.7}, {'scale': 1.0}], nd=4)
    for k, sel in enumerate(parts[1:]):
        sc.set(sel, lo + 2 + k, {'opacity': 1})
    sc.text('s10-rift', lr, 87 - lr, word(90), 960, base=CAP_BASE + 150, z=21, anchor='center')
    # the end (the user's call: no light rays, a flash): one full white frame, one overexposed frame, then black
    sc.solid('s10-flash', 84, 1, '#ffffff', z=60)
    sc.flash_high('s10-hot', 85, 1, color='#e6e6e2')
    sc.solid('s10-end', 86, 1, BLACK, z=60)
    return sc


SCENES = [s2, s3, s4, s5, s6, s7, s8, s9, s10]
