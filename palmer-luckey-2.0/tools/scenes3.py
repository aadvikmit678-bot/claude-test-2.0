"""Scenes 11-17: the second 30 s of the edit (film f777-1497), imported by build.py. Frames are local to each
scene (lf), 24 fps.

Each scene is one device of the reference reel's second half (GTA 6 leak reel, ref f766-1467), measured frame by
frame at full resolution and rebuilt with the Palmer story's words and footage:
- S11 "At 21 ... 2 billion dollars": the reference's "At first" drop, the rigid scroll up to a rounded card, spread
  captions under it and giant type over it with word labels (ref f922-1061)
- S12 "That's where the story was supposed to end": the reference's decode line, a gradient bar that wipes across and
  leaves pixel type resolving out of scrambled lowercase (ref f889-921)
Nothing here moves the picture on its own: no zoom, push or pan. What moves is the reference's own type and cards,
on the reference's own per-frame values (hold-and-snap keys: one value per frame, no easing in between, and no motion
blur, as measured on the reference's scroll at 351 px a frame).
"""
import json, math, os

import numpy as np
from PIL import Image, ImageDraw

from build import (Scene, S, D, T, W, H, FPS, BLACK, PAPER, YELLOW, CYAN, INK, WORDS, wf, word, ROOT, CAP_SIZE,
                   CAP_LS, CAP_BASE, HERO_LS, BASEL, tw, cap_positions, cap_line, pil_font, pchip)

WORK = os.path.join(ROOT, '..', 'palmer-src', 'work2')
INK_RGB = (247, 248, 243)
GROUND_E = '#07080b'             # the reference's ground in the card scenes (7, 8, 11)
GROUND_D = '#0b0f11'             # and in the decode scene (11, 15, 17)


def ink(txt, size, fam='HN Medium', ls=0.0):
    """a word's ink box, set at x = 0 on its baseline: (left, right, top, bottom) in px (top is negative).
    Rasterised: a font's own bounding boxes are not reliable for where the ink starts."""
    f = pil_font(fam, size)
    pad = int(size * 0.6)
    im = Image.new('L', (int(f.getlength(txt)) + 2 * pad + 8, int(size * 2.2)), 0)
    d = ImageDraw.Draw(im)
    base, x = int(size * 1.4), float(pad)
    for ch in txt:
        d.text((x, base), ch, font=f, fill=255, anchor='ls')
        x += f.getlength(ch) + ls * size
    a = np.array(im) > 128
    xs, ys = np.where(a.any(0))[0], np.where(a.any(1))[0]
    return xs[0] - pad, xs[-1] - pad + 1, ys[0] - base, ys[-1] - base + 1


# ===================================================================== the reference's lens
# Away from the centre the reference's picture goes through a lens: type keeps its sharp edge but dims, and a soft
# copy of it spreads around it, red displaced up-left and blue down-right (measured on "crawling" / "just" at the
# frame's ends, ref f1050: fill 78 % of the centre's, a warm halo on the upper left, a cool one on the lower right;
# words inside about 500 px of the centre are clean).
def lens_L(x, y):
    r = math.hypot(x - 960, y - 540)
    return min(max((r - 500) / 480, 0.0), 1.0) ** 1.5


def lens_text(sc, eid, lf, n, txt, x, base, size=72, ls=-0.07, font='HN Medium', z=30, cam=None, rgb=INK_RGB,
              alpha=1.0, at=None, inner_style=''):
    """A word as the reference's lens shows it at its place on screen (at = where it rests on screen, when the
    word sits inside a moving wrapper): a sharp core that dims toward the frame's edge, plus soft red, green and
    blue copies (blurred; red up-left, blue down-right)."""
    w = tw(txt, size, font, ls)
    ax, ay = at if at else (x, base - 0.35 * size)
    L0, L1 = lens_L(ax, ay), lens_L(ax + w, ay)
    top = base - BASEL[font] * size
    if max(L0, L1) < 0.03:
        col = 'rgba(%d,%d,%d,%.2f)' % (*rgb, alpha) if alpha < 1 else '#%02x%02x%02x' % rgb
        sc.text(eid, lf, n, txt, x, y=top, size=size, font=font, ls=ls, color=col, z=z, cam=cam,
                inner_style=inner_style)
        return
    face = (f"position:absolute;white-space:nowrap;font-family:'{font}';font-size:{size}px;line-height:1;"
            f"letter-spacing:{ls}em")

    def core(L):
        k = (1 - 0.24 * L) * (1 - 0.30 * L) * alpha
        return 'rgba(%d,%d,%d,%.3f)' % (*rgb, k)

    def halo(L):
        return 0.34 * L * (1 - 0.24 * L) * alpha
    Lm = max(L0, L1)
    sig, sh, pad = 3 + 3 * Lm, 1 + 3.5 * Lm, 34
    ok = 'data-layout-allow-overlap data-layout-allow-occlusion'       # the copies are one word, layered on purpose
    layers = [f'<div {ok} style="{face};left:0;top:0;color:transparent;background:linear-gradient(90deg,{core(L0)},'
              f'{core(L1)});-webkit-background-clip:text;background-clip:text">{txt}</div>']
    for colr, d in (('#ff0000', -sh), ('#00ff00', 0.0), ('#0000ff', sh)):
        layers.append(
            f'<div {ok} style="{face};left:{d - pad:.1f}px;top:{d - pad:.1f}px;padding:{pad}px;color:{colr};'
            f'filter:blur({sig:.1f}px);mix-blend-mode:plus-lighter;-webkit-mask-image:linear-gradient(90deg,'
            f'rgba(0,0,0,{halo(L0):.3f}) {pad}px,rgba(0,0,0,{halo(L1):.3f}) calc(100% - {pad}px));'
            f'mask-image:linear-gradient(90deg,rgba(0,0,0,{halo(L0):.3f}) {pad}px,rgba(0,0,0,{halo(L1):.3f}) '
            f'calc(100% - {pad}px))">{txt}</div>')
    sc.clip(eid, lf, n, f'<div id="{eid}-t" style="position:absolute;left:{x}px;top:{top:.1f}px;width:{w + 4:.0f}px;'
                        f'height:{size}px">{"".join(layers)}</div>', z=z, cam=cam, inner_style=inner_style)


# ===================================================================== S11 at 21 (film f777-881)
# L11 "At 21, Zuckerberg buys the whole thing for 2 billion dollars."  Ref f922-1061 ("At first ... 2 FPS").
DROP_AT = [-92, -49, -34, -24, -16, -11, -7, -4, -1, 0]          # "At", px above its place, from the frame it cuts in
DROP_2ND = [-84, -44, -32, -23, -17, -12, -8, -2, -1, 0]         # the second word ("first"), 6 frames later there
SCROLL = [0, 1, 5, 11, 31, 46, 66, 92, 128, 179, 257, 412, 763, 918, 996, 1046, 1109, 1129, 1144, 1156, 1164,
          1170, 1174, 1176, 1177]                                # the world's travel up, px, one value a frame
DROP_BIG = [-65, -45, -34, -26, -14, -10, -7, -5, -3, -1, 0]     # the giant glyphs ("FPS" f1031-1041)
CARD_E = (62, 59, 1796, 838)     # the card at rest: x, y, w, h; radius 16
HEAD, HEAD_LS, HEAD_BASE = 109, -0.05, 575                       # "At first": 109 px, baseline 575, word gap 38
CAP_E, CAP_E_LS, CAP_E_BASE = 72, -0.07, 1013                    # the words under the card
BIG, BIG_BASE = 616, 698                                         # "2 FPS": 616 px, ink y 259-698
LABEL_BASE = 790                                                 # the small words under the giant glyphs


def cap_row(sc, prefix, items, until, z=30, left=66, right=1856, slots=None):
    """The reference's row under the card: the first word flush left with the card, the last flush right, one in
    between on the frame's centre (others spread evenly). items = [(text, lf)]; all clear at `until`. slots: the
    row's places when it has more of them than words (a two-word row sits left and centre)."""
    n = slots or len(items)
    boxes = [ink(t, CAP_E, ls=CAP_E_LS) for t, _ in items]
    for k, ((t, lf), (l, r, _, _)) in enumerate(zip(items, boxes)):
        wk = r - l
        if k == 0:
            x = left - l
        elif k == n - 1:
            x = right - r
        else:
            cx = left + (right - left) * k / (n - 1)
            x = cx - wk / 2 - l
        lens_text(sc, f'{prefix}{k}', lf, until - lf, t, round(x), CAP_E_BASE, size=CAP_E, ls=CAP_E_LS, z=z)


def s11():
    sc = Scene('s11', 777, 881, ground=GROUND_E)
    n = sc.n
    cx, cy, cw, ch = CARD_E
    # ---- the world: the headline and the card are one rigid body; it travels up SCROLL from lf 12
    a_scroll = 12
    sc.camera('s11-world', z=5)
    la, ra, _, _ = ink('At', HEAD, ls=HEAD_LS)
    lb, rb, _, _ = ink('21', HEAD, ls=HEAD_LS)
    total = (ra - la) + 38 + (rb - lb)
    x_at = 960 - total / 2 - la
    x_21 = 960 - total / 2 + (ra - la) + 38 - lb
    gone = a_scroll + 14                                          # the line has left the top by then
    sc.text('s11-at', 0, gone, 'At', round(x_at), base=HEAD_BASE, size=HEAD, ls=HEAD_LS, z=6, cam='s11-world')
    sc.steps('#s11-at-in', 0, [{'y': v} for v in DROP_AT])
    sc.text('s11-21', 3, gone - 3, '21', round(x_21), base=HEAD_BASE, size=HEAD, ls=HEAD_LS, z=6, cam='s11-world')
    sc.steps('#s11-21-in', 3, [{'y': v} for v in DROP_2ND])
    sc.steps('#s11-world', a_scroll, [{'y': -v} for v in SCROLL])
    rest = a_scroll + len(SCROLL) - 1
    # ---- the card: 1177 px below its resting place; the footage is baked with the lens (soft, split edges)
    world_top = cy + SCROLL[-1]
    m = CARD_MARGIN
    sc.camera('s11-card', z=4, cam='s11-world',
              style=f'left:{cx - m}px;top:{world_top - m}px;width:{cw + 2 * m}px;height:{ch + 2 * m}px')
    cut = 65
    sc.video('s11-v1', 'assets/clips/s11_zuck_a_card.mp4', a_scroll + 6, cut - (a_scroll + 6), z=1, cam='s11-card',
             box=(0, 0, cw + 2 * m, ch + 2 * m))
    sc.video('s11-v2', 'assets/clips/s11_zuck_b_card.mp4', cut, n - cut, z=1, cam='s11-card',
             box=(0, 0, cw + 2 * m, ch + 2 * m))
    # the card's tag ("Pc Build": 32 px, 45 px in, baseline 76 px down, 60 % white)
    lens_text(sc, 's11-tag', a_scroll + 6, n - (a_scroll + 6), 'Facebook × Oculus', cx + 45, world_top + 76, size=32,
              ls=-0.03, z=7, cam='s11-world', alpha=0.72, at=(cx + 45, cy + 66))
    # ---- the words under the card: a group is replaced when the next group's first word comes
    cap_row(sc, 's11-a', [('Zuckerberg', 22), ('buys', 35), ('the', 41)], 45)
    cap_row(sc, 's11-b', [('whole', 45), ('thing', 52), ('for', 59)], n)
    # ---- "$2B" over the card, each glyph when its word is said; its word sits under it, left edges aligned
    glyphs = [('$', 512, 83, 'dollars', 82), ('2', BIG, 65, 'two', 65), ('B', BIG, 73, 'billion', 72)]
    boxes = [ink(g, sz) for g, sz, *_ in glyphs]
    gap = 38
    total = sum(r - l for l, r, _, _ in boxes) + gap * (len(glyphs) - 1)
    x = 960 - total / 2
    mid = BIG_BASE - 435 / 2                                      # the numerals' middle: the "$" is centred on it
    for (g, sz, lf, lab, lf_lab), (l, r, t, b) in zip(glyphs, boxes):
        base = BIG_BASE if sz == BIG else mid - (t + b) / 2
        eid = f's11-g{lab}'
        sc.text(eid, lf, n - lf, g, round(x - l), base=round(base, 1), size=sz, ls=0, z=20)
        sc.steps(f'#{eid}-in', lf, [{'y': v} for v in DROP_BIG])
        ll, _, _, _ = ink(lab, CAP_E, ls=CAP_E_LS)
        lens_text(sc, f's11-l{lab}', lf_lab, n - lf_lab, lab, round(x - ll), LABEL_BASE, size=CAP_E, ls=CAP_E_LS, z=21)
        x += (r - l) + gap
    return sc


CARD_MARGIN = 16                 # the baked card clips carry this much ground around the card (the lens spills)


# ===================================================================== S12 the story (film f881-936)
# L12 "That's where the story was supposed to end."  Ref f889-921 ("THEY  WERE TOO LATE.").
def grad_css(grad, mult=(1, 1, 1)):
    return 'linear-gradient(90deg,' + ','.join(
        'rgb(%d,%d,%d) %.1f%%' % (*[min(255, round(c * k)) for c, k in zip(rgb, mult)], f * 100) for f, rgb in grad) + ')'


def s12():
    sc = Scene('s12', 881, 936, ground=GROUND_D)
    n = sc.n
    meta = json.load(open(os.path.join(WORK, 's12_decode.json')))
    pad = meta['pad']
    starts = [1, 20]                                              # the square: 3 frames before "That's" / "was"
    tops = [470, 566]                                             # the rows' cap lines (pitch 96, centred on 540)
    grad = [(f, tuple(c)) for f, c in meta['grad']]
    for li, ln in enumerate(meta['lines']):
        a, end = starts[li], ln['end']
        x0 = round(960 - ln['w'] / 2)
        bx, bw = x0 - meta['bar_pad'][0], ln['w'] + sum(meta['bar_pad'])
        by, bh = tops[li] + meta['bar_y'][0], meta['bar_y'][1] - meta['bar_y'][0]
        # ---- the line: one strip a step (the scramble re-rolls with every step), then the resolved line
        st = [s for s in ln['steps'] if s['img']]
        for k, s in enumerate(st):
            nxt = st[k + 1]['off'] if k + 1 < len(st) else end
            sc.img(f's12-t{li}-{k}', f'assets/img/{s["img"]}', a + s['off'], nxt - s['off'], x=x0 - pad,
                   y=tops[li] - pad, z=5)
        sc.img(f's12-f{li}', f'assets/img/{ln["final"]}', a + end, n - (a + end), x=x0 - pad, y=tops[li] - pad, z=5)
        # ---- the bar: a window onto a gradient fixed across the line, over the type; its bloom under the type
        box = f'position:absolute;left:{bx}px;top:{by}px;width:{bw}px;height:{bh}px'
        fill = 'position:absolute;left:0;top:0;width:100%;height:100%'
        g_core, g_glow = grad_css(grad), grad_css(grad, (1, 0.74, 0.60))
        glow = ''.join(
            f'<div style="{box};filter:blur({sig}px);opacity:{op};mix-blend-mode:plus-lighter">'
            f'<div class="s12-w{li}" style="{fill};background:{g_glow}"></div></div>'
            for sig, op in ((5, 0.25), (60, 0.6), (200, 1.0), (200, 0.2)))
        sc.clip(f's12-glow{li}', a, end, glow, z=3)
        sc.clip(f's12-bar{li}', a, end, f'<div class="s12-w{li}" style="{box};background:{g_core}"></div>', z=8)
        for s in ln['steps']:
            l, r = s['left'] * bw, (1 - s['right']) * bw
            sc.set(f'.s12-w{li}', a + s['off'], {'clipPath': f'inset(0px {r:.1f}px 0px {l:.1f}px)'})
        # ---- the lens's ghosts of the bright bar: a small dot and a soft ring under it, right of the middle
        gx, gy = 960 + 160, by + bh + 13
        ghosts = (f'<div style="position:absolute;left:{gx - 4}px;top:{gy - 4}px;width:8px;height:8px;border-radius:50%;'
                  f'background:rgba(255,255,255,.20);filter:blur(1px)"></div>'
                  f'<div style="position:absolute;left:{gx + 42 - 13}px;top:{gy + 10 - 13}px;width:26px;height:26px;'
                  f'border-radius:50%;background:rgba(255,255,255,.07);filter:blur(2px)"></div>')
        offs = [s['off'] for s in ln['steps']]
        sc.clip(f's12-gh{li}', a + offs[2], offs[7] - offs[2], ghosts, z=4)       # while the bar is long (ref f892-901)
    return sc


# ===================================================================== S13 24, rich (film f936-1034)
# The reference's "to / wipe / out / the", then "open source projects" (ref f812-851), then its cut-out shot
# (ref f1325-1342):
# - the first shot arrives small and grows to full size about the frame's centre in seven frames, its word riding
#   with it; black shows where the picture does not reach yet (measured by aligning ref f812-818 on f819)
# - one big word at the centre, replaced in place (152 px, each word centred by its own ink)
# - a cut, and smaller words appended at fixed places on one line (102 px, baseline 567, 133 px apart)
# - a cut, the person cut out over a stair-stepped cyan outline, and words at fixed places around them (66 px)
ARRIVE = [0.7213, 0.8369, 0.8967, 0.9394, 0.9687, 0.9901, 0.9974]     # ref f812-818; 1 from f819
HERO_SZ, HERO_LS_B, HERO_C = 152, -0.065, (959, 538)                  # "wipe" 297x137, "out" 198x104 (ref f818, f823)
SPREAD_SZ, SPREAD_LS, SPREAD_BASE, SPREAD_GAP = 102, -0.075, 567, 133  # "open source projects" (ref f842)
SIDE_SZ, SIDE_LS, SIDE_BASE = 66, -0.07, 560                          # "they could double dip." (ref f1340)
SIDE_X = (187, 569, 1243, 1580)                                       # where those four words start


def hero_word(sc, eid, lf, n, txt, cam=None, z=20):
    """one big word, its ink centred on the frame's centre (the reference centres each word by its own box)"""
    l, r, t, b = ink(txt, HERO_SZ, 'HN Medium', HERO_LS_B)
    sc.text(eid, lf, n, txt, round(HERO_C[0] - (l + r) / 2, 1), base=HERO_C[1] - (t + b) / 2, size=HERO_SZ,
            font='HN Medium', ls=HERO_LS_B, z=z, cam=cam)


def spread_line(sc, prefix, words, starts, until, size, ls, base, gap=None, xs=None, z=20):
    """words appended at fixed places on one line: centred as a whole with `gap` between them, or starting at xs"""
    ws = [tw(t, size, 'HN Medium', ls) for t in words]
    if xs is None:
        x, xs = 960 - (sum(ws) + gap * (len(ws) - 1)) / 2, []
        for w in ws:
            xs.append(round(x))
            x += w + gap
    for k, (t, x, lf) in enumerate(zip(words, xs, starts)):
        lens_text(sc, f'{prefix}{k}', lf, until - lf, t, x, base, size=size, ls=ls, z=z)
    return xs


def s13():
    sc = Scene('s13', 936, 1034)
    # ---- "24" / "rich": the stage shot grows in from the cut, the word with it (f936-972)
    sc.camera('s13-cam', z=2, origin='960px 540px')
    sc.video('s13-stage', 'assets/clips/s13_stage_lens.mp4', 0, 37, box=(-290, 3, 2292, 1364), cam='s13-cam')
    sc.steps('#s13-cam', 0, [{'scale': v} for v in ARRIVE] + [{'scale': 1}])
    hero_word(sc, 's13-24', 0, 23, '24', cam='s13-cam')
    hero_word(sc, 's13-rich', 23, 14, 'rich', cam='s13-cam')
    # ---- "a couple of Lambos": two photographs, the words appended on one line (f973-1003)
    sc.img('s13-la', 'assets/img/s13_lambo_a.jpg', 37, 10, w=W, h=H, z=2)
    sc.img('s13-lb', 'assets/img/s13_lambo_b.jpg', 47, 21, w=W, h=H, z=2)
    spread_line(sc, 's13-sp', ['a', 'couple', 'of', 'Lambos'], [37, 39, 44, 47], 68, SPREAD_SZ, SPREAD_LS,
                SPREAD_BASE, gap=SPREAD_GAP)
    # ---- "never work again": Palmer driving, cut out over the cyan outline, the words either side (f1004-1033)
    sc.video('s13-car', 'assets/clips/s13_car_lens.mp4', 68, 30, media_start=2 / FPS, z=2)
    sc.video('s13-cut', 'assets/cut/s13_car_cut.webm', 68, 30, z=6)
    spread_line(sc, 's13-nv', ['never', 'work', 'again'], [68, 74, 79], 98, SIDE_SZ, SIDE_LS, SIDE_BASE,
                xs=[SIDE_X[0], SIDE_X[1], SIDE_X[3]])
    return sc


# ===================================================================== S14 instead (film f1034-1166)
# L14 "But instead of retiring to a beach, Palmer takes his flip-flops into the Pentagon and starts building
# weapons."  Ref f1343-1425:
# - the giant word: the shot goes on inside the letters of INSTEAD, which open from a slit on held steps, turn
#   negative for two frames and cut (baked: prep3.word_clip)
# - plain shots with the reference's small words at fixed places on one line, the middle of the frame left free
#   ("their biggest ... wide open": 61 px, baseline 539, starting at x 248, 549, 1260, 1553)
# - the rapid montage: a new picture every frame, the label box jumping about, the 1-bit frames, the dither and the
#   three-frame dissolve into the next shot (baked: prep3.build_clip)
# - one big word on the centre of the strike ("wipe" / "out": 152 px)
J_SZ, J_LS, J_BASE = 61, -0.07, 539
J_X = (248, 549, 1260, 1553)
J_RIGHT = 1700                                                       # a long last word ends here


def j_line(sc, prefix, items, until, z=20):
    """items = [(text, lf, x or None)]: None places the last word (it starts at the 4th place, or ends at J_RIGHT)"""
    for k, (t, lf, x) in enumerate(items):
        if x is None:
            x = min(J_X[3], J_RIGHT - tw(t, J_SZ, 'HN Medium', J_LS))
        lens_text(sc, f'{prefix}{k}', lf, until - lf, t, round(x), J_BASE, size=J_SZ, ls=J_LS, z=z)


P_RIGHT = 1270                                                       # the row ends here when the subject stands at the right


def j_run(sc, prefix, items, until, x0, x1, z=20):
    """The same row with its words spread evenly from x0 to x1 (the reference's 'open source projects' line):
    for a shot whose subject stands at one side.  items = [(text, lf)]."""
    ws = [tw(t, J_SZ, 'HN Medium', J_LS) for t, _ in items]
    gap = (x1 - x0 - sum(ws)) / (len(items) - 1)
    x = x0
    for k, ((t, lf), w) in enumerate(zip(items, ws)):
        lens_text(sc, f'{prefix}{k}', lf, until - lf, t, round(x), J_BASE, size=J_SZ, ls=J_LS, z=z)
        x += w + gap
    return gap


def s14():
    sc = Scene('s14', 1034, 1179, ground=GROUND_E)
    lw = lambda f: f - sc.f0
    # ---- INSTEAD (f1034-1046)
    sc.video('s14-word', 'assets/clips/s14_instead.mp4', 0, 13, z=2)
    # ---- "of retiring to a beach" (f1047-1077)
    a, b = lw(1047), lw(1078)
    sc.video('s14-beach', 'assets/clips/s14_beach_lens.mp4', a, b - a, z=2)
    x_a = J_X[2] + tw('to a', J_SZ, 'HN Medium', J_LS) - tw('a', J_SZ, 'HN Medium', J_LS)
    j_line(sc, 's14-b', [('of', a, J_X[0]), ('retiring', a, J_X[1]), ('to', lw(1057), J_X[2]), ('a', lw(1061), x_a),
                         ('beach', lw(1063), None)], b)
    # ---- "Palmer takes his flip-flops" (f1078-1108)
    a, b = lw(1078), lw(1109)
    sc.video('s14-palmer', 'assets/clips/s14_palmer_lens.mp4', a, b - a, z=2)
    j_run(sc, 's14-p', [('Palmer', a), ('takes', lw(1086)), ('his', lw(1092)), ('flip-flops', lw(1095))], b, J_X[0], P_RIGHT)
    # ---- "into the Pentagon" (f1109-1131)
    a, b = lw(1109), lw(1132)
    sc.video('s14-pent', 'assets/clips/s14_pent_lens.mp4', a, b - a, z=2)
    j_line(sc, 's14-i', [('into', a, J_X[0]), ('the', lw(1113), J_X[1]), ('Pentagon', lw(1117), None)], b)
    # ---- "and starts building": the montage, the dither and the dissolve (f1132-1152)
    a, b = lw(1132), lw(1153)
    sc.video('s14-build', 'assets/clips/s14_build.mp4', a, b - a, z=2)
    # ---- "weapons" on the strike: the flash lands on f1155, as the word is said (f1153-1165)
    a = lw(1153)
    sc.video('s14-strike', 'assets/clips/s14_strike_lens.mp4', a, sc.n - a, media_start=3 / FPS, z=2)
    hero_word(sc, 's14-weapons', a, sc.n - a, 'weapons')
    # ---- the next picture arrives through its own shapes (ref f1222-1230): a real fireball grows out of the
    # strike's own and covers the frame in nine frames (f1170-1178); the word stays under it, as the reference's
    # captions do
    for k in range(9):
        sc.img(f's14-burst{k}', f'assets/img/s14_burst_{k}.png', lw(1170) + k, 1, 0, 0, W, H, z=40)
    return sc


# ===================================================================== S15  the mark, the ring, the sword card
NAVY = '#181e26'                 # the reference's ground in this device (24, 30, 38)


def s15():
    """L15 "He names the company Anduril, after the sword from Lord of the Rings that was broken and forged
    again." (film f1179-1302) on the reference's badge, word ring and news card (ref f1231-1325). Both halves are
    baked by prep4.py from measured values: the pictures here are the reference's lens work (zoom blur, glow, rack
    focus, a card in perspective), which is a clip's job, not CSS's."""
    sc = Scene('s15', 1179, 1303, ground=NAVY)
    sc.video('s15-ring', 'assets/clips/s15_ring.mp4', 0, 75, z=2)                 # f1179-1253
    sc.video('s15-card', 'assets/clips/s15_card.mp4', 75, sc.n - 75, z=2)        # f1254-1302
    return sc


# ===================================================================== S16  drones, towers, jets: the card carousel
# L16-18 "Built drones that hunt on their own. Towers that never sleep. Fighter jets with no pilots." on the
# reference's carousel (ref f943-1221). The reference's row under the cards carries the line's lead-in; its key
# figure stands giant over the newest card with the spoken words as small labels under it ("2 FPS": two / frames /
# per / second); when the next card comes the figure leaves letter by letter, cut by the card's edge, and is typed
# small into the card's corner. Here the figure is what each thing is called: Bolt, Sentry, Fury.
import cards as C  # noqa: E402

S16_F0 = 1303
S16_RISE, S16_TWO, S16_THREE = 0, 41, 91            # card 1 rises f1303; card 2 starts f1344; card 3 f1394
TAG_SZ, TAG_IN, TAG_BASE = 32, 45, C.TOP + 76      # a card's tag: 32 px, 45 px in, baseline 76 px down (ref "Pc Build")
BIG2, BIG2_LS, BIG2_BASE, LAB2, LAB2_BASE = 250, -0.04, 636, 50, 780     # the figure on card 2 (ref "40")
BIG3, BIG3_LS, BIG3_BASE, LAB3, LAB3_BASE = 250, -0.04, 556, 44, 684     # and on card 3 (ref "30": top 376)
DROP_40 = [-93, -50, -35, -25, -19, -14, -10, -6, -4, -1, 0]      # the figure's drop into place (ref f1126-1136)
RISE_A = [24, 21, 15, 11, 8, 6, 4, 2, 2, 1, 0]      # its first label comes a frame earlier and rises (ref "Frames")
RISE_B = [34, 29, 21, 9, 9, 8, 5, 2, 1, 0]          # the later ones rise a little further (ref "per", "second")
# the third card's figure comes the other way, up from below (ref "30", f1187-1197), under a mark that has climbed
# from the card's middle to sit over it (ref: the console's logo, top 449 -> 278 over f1180-1196)
RISE_30 = [43, 29, 20, 15, 10, 7, 4, 3, 2, 1, 0]
RISE_30A = [66, 44, 28, 18, 11, 7, 4, 2, 1, 0]      # its first label (a frame early), then the others
RISE_30B = [38, 23, 16, 11, 8, 5, 3, 1, 0]
MARK_UP = [171, 170, 165, 160, 152, 117, 61, 37, 25, 18, 12, 8, 6, 4, 2, 1, 0]      # from 7 frames before the figure


def _edges(lf):
    return C.layout(lf, S16_RISE, S16_TWO, S16_THREE)


def giant(sc, key, glyphs, size, base, cx, gap, labels, lab_size, lab_base, leave, card, ls=0.0, z=20, rise=None,
          move=None):
    """A figure over a card: glyphs = [(char, lf it drops in)], set by their ink with `gap` px between, centred on
    cx; labels = [(text, lf, 'L' + glyph index | 'R' + glyph index)] under it; from `leave` its glyphs go one by
    one from the left, every third frame, and the card's right edge cuts the rest."""
    n = sc.n
    boxes = [ink(g, size) for g, _ in glyphs]
    total = sum(r - l for l, r, _, _ in boxes) + gap * (len(glyphs) - 1)
    wrap = f's16-{key}'
    sc.camera(wrap, z=z)
    x = cx - total / 2
    xs = []
    for i, ((g, lf), (l, r, _, _)) in enumerate(zip(glyphs, boxes)):
        gone = (leave + 2 + 3 * i) if leave is not None else n
        eid = f's16-{key}{i}'
        sc.text(eid, lf, gone - lf, g, round(x - l), base=base, size=size, ls=0, z=1, cam=wrap)
        sc.steps(f'#{eid}-in', lf, [{'y': v} for v in (move or (DROP_BIG if size > 400 else DROP_40))])
        xs.append((x, x + (r - l)))
        x += (r - l) + gap
    for j, (t, lf, where) in enumerate(labels):
        side, gi = where[0], int(where[1:])
        ll, lr, _, _ = ink(t, lab_size, ls=CAP_E_LS)
        lx = xs[gi][0] - ll if side == 'L' else xs[gi][1] - lr
        gone = (leave + 2 + 3 * gi) if leave is not None else n
        eid = f's16-{key}l{j}'
        if rise:                                      # under "40" the labels rise into place; under "2 FPS" they cut in
            lf = lf - 1 if j == 0 else lf
        lens_text(sc, eid, lf, gone - lf, t, round(lx), lab_base, size=lab_size, ls=CAP_E_LS, z=2, cam=wrap)
        if rise:
            sc.steps(f'#{eid}-in', lf, [{'y': v} for v in rise[0 if j == 0 else 1]])
    if leave is not None:
        vals = []
        for lf in range(leave, min(leave + 26, n)):
            _, cs = _edges(lf)
            vals.append({'clipPath': f'inset(0px {max(W - cs[card][1], 0):.1f}px 0px 0px)'})
        sc.set(f'#{wrap}', 0, {'clipPath': 'inset(0px 0px 0px 0px)'})
        sc.steps(f'#{wrap}', leave, vals)
    return xs


def typed(sc, eid, txt, lfs, right, base, size=TAG_SZ, z=22, alpha=0.9, follow=None):
    """A read-out typed into a card's corner: its letters come at lfs; it ends `right` px from the frame's left.
    follow = (card index, from lf): it keeps its distance to that card's right edge while the card narrows."""
    n = sc.n
    x = right - tw(txt, size, 'HN Medium', -0.03)
    sc.camera(eid + '-w', z=z)
    for i, lf in enumerate(lfs):
        end = lfs[i + 1] if i + 1 < len(lfs) else n
        lens_text(sc, f'{eid}{i}', lf, end - lf, txt[:i + 1], round(x), base, size=size, ls=-0.03, z=1, alpha=alpha,
                  cam=eid + '-w')
    if follow:
        k, a = follow
        r0 = _edges(a)[1][k][1]
        sc.steps(f'#{eid}-w', a, [{'x': round(_edges(lf)[1][k][1] - r0, 1)} for lf in range(a, min(a + 20, n))])


def s16():
    sc = Scene('s16', S16_F0, 1442, ground=GROUND_E)
    n = sc.n
    lw = lambda f: f - sc.f0
    sc.video('s16-cards', 'assets/clips/s16_cards.mp4', 0, n, z=2)
    # ---- the tags: one word in each card's corner, riding with its card
    for k, a in enumerate((S16_RISE, S16_TWO, S16_THREE)):
        wrap = f's16-tag{k}w'
        sc.camera(wrap, z=18)
        l_rest = _edges(n - 1)[1][k][0]
        lens_text(sc, f's16-tag{k}', a, n - a, 'Anduril', round(l_rest + TAG_IN), TAG_BASE, size=TAG_SZ, ls=-0.03,
                  z=1, alpha=0.72, cam=wrap)
        vals = []
        for lf in range(a, n):
            rise, cs = _edges(lf)
            vals.append({'x': round(cs[k][0] - l_rest, 1), 'y': round(rise, 1) if k == 0 else 0})
        sc.steps(f'#{wrap}', a, vals[:30] if k else vals[:16])
        if k < 2:                                    # card 2 moves again when card 3 comes
            b = S16_THREE
            sc.steps(f'#{wrap}', b, [{'x': round(_edges(lf)[1][k][0] - l_rest, 1), 'y': 0} for lf in range(b, b + 18)])
    # ---- the row under the cards: each line's lead-in; a row is replaced when the next one's first word comes
    cap_row(sc, 's16-a', [('Built', lw(1303)), ('drones', lw(1310)), ('that', lw(1321))], lw(1354))
    cap_row(sc, 's16-b', [('Towers', lw(1354)), ('that', lw(1365))], lw(1397), slots=3)
    cap_row(sc, 's16-c', [('Fighter', lw(1397)), ('jets', lw(1405)), ('with', lw(1412))], n)
    # ---- card 1: "Bolt", its letters as the words are said, the words under them
    giant(sc, 'bolt', [('B', lw(1325)), ('o', lw(1331)), ('l', lw(1333)), ('t', lw(1339))], BIG, BIG_BASE, 960, 38,
          [('hunt', lw(1325), 'L0'), ('on', lw(1331), 'L1'), ('their', lw(1333), 'L2'), ('own', lw(1339), 'R3')],
          60, LABEL_BASE, S16_TWO, 0)                 # a narrow "l": its word and the next sit a little smaller
    # its read-out, typed into the grey card's corner (ref "2 FPS": f1096, 1102, 1104, 1108)
    r1 = _edges(S16_TWO + 24)[1][0][1]
    typed(sc, 's16-ro1', 'Bolt', [S16_TWO + 22, S16_TWO + 27, S16_TWO + 30, S16_TWO + 33], r1 - 44, TAG_BASE,
          follow=(0, S16_THREE))
    # ---- card 2: "Sentry" drops in whole on "never" (ref "40", f1126)
    c2 = _edges(S16_TWO + 24)[1][1]
    a = lw(1371)
    giant(sc, 'sentry', [(ch, a) for ch in 'Sentry'], BIG2, BIG2_BASE, (c2[0] + c2[1]) / 2, 15,
          [('never', a, 'L0'), ('sleep', lw(1378), 'R5')], LAB2, LAB2_BASE, S16_THREE, 1, rise=(RISE_A, RISE_B))
    r2 = _edges(n - 1)[1][1][1]
    typed(sc, 's16-ro2', 'Sentry', [S16_THREE + 14 + 2 * i for i in range(6)], r2 - 34, TAG_BASE)
    # ---- card 3: its designation first (ref: the console's mark), then "Fury" on "no"
    c3 = _edges(n - 1)[1][2]
    mid3 = (c3[0] + c3[1]) / 2
    a = lw(1418)
    wm = 'YFQ-44A'
    wx = round(mid3 - tw(wm, 46, 'HN Medium', 0.04) / 2)
    w_base = BIG3_BASE - round(0.72 * BIG3) - 44          # 44 px over the figure's top (ref: the logo over "30")
    w0 = S16_THREE + 12
    lens_text(sc, 's16-yfq', w0, n - w0, wm, wx, w_base, size=46, ls=0.04, z=21)
    sc.set('#s16-yfq-in', w0, {'y': MARK_UP[0]})
    sc.steps('#s16-yfq-in', a - 7, [{'y': v} for v in MARK_UP])
    giant(sc, 'fury', [(ch, a) for ch in 'Fury'], BIG3, BIG3_BASE, mid3, 13,
          [('no', a, 'L0'), ('pilots', lw(1424), 'R3')], LAB3, LAB3_BASE, None, 2, rise=(RISE_30A, RISE_30B),
          move=RISE_30)
    return sc


# ===================================================================== S17  one brain: the glowing row
# L19 "And one brain running all of it." on the reference's last device (ref f1426-1467, "in under two weeks."):
# black, one row of words on baseline 539, each cut in a frame or two before it is said and held; white type with a
# bloom round it. Measured on ref f1456: 72 px, the row runs x 244-1670; the halo adds 28 levels 14 px off the
# type, 13 at 56 px, 8 at 100 px.
K_SZ, K_LS, K_BASE, K_L, K_R = 72, -0.07, 539, 244, 1670
# The halo as a sum of blurs of the type itself, fitted to ref f1456 away from the ink (rms error 1.6 levels):
K_GLOW = [(8, 0.168), (14, 0.183), (30, 0.276), (60, 0.22), (100, 0.96), (160, 0.185)]      # (sigma px, gain)
K_PAD = 430


def glow_png(key, txt, x, base=K_BASE, size=K_SZ, ls=K_LS):
    """one word's bloom as a picture with alpha (assets/img/s17_glow_<key>.png): returns its box on the frame.
    A CSS shadow this wide comes out in bands in the renderer; a baked one does not."""
    import cv2
    f = pil_font('HN Medium', size)
    wd = int(tw(txt, size, 'HN Medium', ls)) + 8
    x0, y0 = max(int(x) - K_PAD, 0), max(int(base - size) - K_PAD, 0)
    x1, y1 = min(int(x) + wd + K_PAD, W), min(int(base) + K_PAD, H)
    im = Image.new('L', (x1 - x0, y1 - y0), 0)
    d, xx = ImageDraw.Draw(im), float(x - x0)
    for ch in txt:
        d.text((xx, base - y0), ch, font=f, fill=255, anchor='ls')
        xx += f.getlength(ch) + ls * size
    m = np.asarray(im, np.float32) / 255
    g = sum(k * cv2.GaussianBlur(m, (0, 0), sg) for sg, k in K_GLOW)
    # fade to nothing at the picture's own edges, and dither the last bit so the wide haze does not band
    ys, xs = np.mgrid[0:m.shape[0], 0:m.shape[1]].astype(np.float32)
    edge = np.minimum.reduce([xs + (x0 > 0) * 1e6 if x0 == 0 else xs, m.shape[1] - 1 - xs if x1 < W else xs * 0 + 1e6,
                              ys if y0 > 0 else ys * 0 + 1e6, m.shape[0] - 1 - ys if y1 < H else ys * 0 + 1e6])
    g = g * np.clip(edge / 90, 0, 1)
    rng = np.random.default_rng(17 + sum(map(ord, key)))
    a = np.clip(g * 255 * 255 / 239 + rng.random(g.shape, np.float32) - 0.5, 0, 255).round().astype(np.uint8)
    rgba = np.dstack([np.full(a.shape + (3,), 0, np.uint8) + np.uint8(INK_RGB), a])
    Image.fromarray(rgba).save(os.path.join(ROOT, 'assets', 'img', f's17_glow_{key}.png'), optimize=True)
    return x0, y0, x1 - x0, y1 - y0


def s17():
    sc = Scene('s17', 1442, 1497, ground=GROUND_E)
    words = [('And', 1444), ('one', 1451), ('brain', 1455), ('running', 1465), ('all', 1476), ('of', 1480),
             ('it.', 1484)]
    boxes = [ink(t, K_SZ, ls=K_LS) for t, _ in words]
    gap = (K_R - K_L - sum(r - l for l, r, _, _ in boxes)) / (len(words) - 1)
    x = float(K_L)
    for k, ((t, f), (l, r, _, _)) in enumerate(zip(words, boxes)):
        lf = f - sc.f0
        gx, gy, gw, gh = glow_png(str(k), t, round(x - l))
        sc.img(f's17-g{k}', f'assets/img/s17_glow_{k}.png', lf, sc.n - lf, gx, gy, gw, gh, z=19)
        lens_text(sc, f's17-w{k}', lf, sc.n - lf, t, round(x - l), K_BASE, size=K_SZ, ls=K_LS, z=20)
        x += (r - l) + gap
    return sc


SCENES = [s11, s12, s13, s14, s15, s16, s17]
