"""Scenes after the user's VR video (film f777 to the end), imported by build.py. Frames are local to each scene
(lf), 24 fps; each scene sits on the v13 timeline by tools/timeline.py.

Our scenes are devices of the reference reel's second half (GTA 6 leak reel, ref f766-1467), measured frame by frame
at full resolution and rebuilt with the Palmer story's words and footage:
- S12 "That's where the story was supposed to end": the reference's decode line, a gradient bar that wipes across and
  leaves pixel type resolving out of scrambled lowercase (ref f889-921)
The user's own l11-l29-v3 takes four lines (u11, u13, u15 and the end, utail): "At 21 ...", "Twenty-four, rich ...",
"after the sword ... forged again" and "Silicon Valley hated it ... military headsets with him".
Nothing here moves the picture on its own: no zoom, push or pan. What moves is the reference's own type and cards,
on the reference's own per-frame values (hold-and-snap keys: one value per frame, no easing in between, and no motion
blur, as measured on the reference's scroll at 351 px a frame).
"""
import json, math, os

import timeline
import prep8                       # u13: the rebuilt car and boat, and the frames their words came in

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


# ===================================================================== the card devices (S16 uses them)
# Ref f922-1061 ("At first ... 2 FPS"): the giant glyphs' drop, the row under the cards, the labels under the glyphs
DROP_BIG = [-65, -45, -34, -26, -14, -10, -7, -5, -3, -1, 0]     # the giant glyphs ("FPS" f1031-1041)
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




# ===================================================================== S12 the story (film f881-936)
# L12 "That's where the story was supposed to end."  Ref f889-921 ("THEY  WERE TOO LATE.").
def grad_css(grad, mult=(1, 1, 1)):
    return 'linear-gradient(90deg,' + ','.join(
        'rgb(%d,%d,%d) %.1f%%' % (*[min(255, round(c * k)) for c, k in zip(rgb, mult)], f * 100) for f, rgb in grad) + ')'


def s12():
    sc = Scene('s12', 881, 928, ground=GROUND_D)     # v14: 8 frames of the pause after "end." cut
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


# ===================================================================== one big word at the centre
# The reference's "wipe" / "out" (ref f818, f823): 152 px, each word centred by its own ink ("weapons" in S14)
HERO_SZ, HERO_LS_B, HERO_C = 152, -0.065, (959, 538)                  # "wipe" 297x137, "out" 198x104 (ref f818, f823)


def hero_word(sc, eid, lf, n, txt, cam=None, z=20):
    """one big word, its ink centred on the frame's centre (the reference centres each word by its own box)"""
    l, r, t, b = ink(txt, HERO_SZ, 'HN Medium', HERO_LS_B)
    sc.text(eid, lf, n, txt, round(HERO_C[0] - (l + r) / 2, 1), base=HERO_C[1] - (t + b) / 2, size=HERO_SZ,
            font='HN Medium', ls=HERO_LS_B, z=z, cam=cam)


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


def centre_line(sc, prefix, items, until, size=J_SZ, ls=J_LS, base=J_BASE, z=20, cam=None):
    """v14, the user: a line "all of it together, written at the centre". The words sit at their places in the
    finished line (one space apart, the line centred on the frame) and each comes in as it is said.
    items = [(text, lf)]."""
    sp = pil_font('HN Medium', size).getlength(' ')
    ws = [tw(t, size, 'HN Medium', ls) for t, _ in items]
    x = 960 - (sum(ws) + sp * (len(ws) - 1)) / 2
    for k, ((t, lf), w) in enumerate(zip(items, ws)):
        lens_text(sc, f'{prefix}{k}', lf, until - lf, t, round(x), base, size=size, ls=ls, z=z, cam=cam)
        x += w + sp


def s14():
    sc = Scene('s14', 1034, 1132, ground=GROUND_E)
    lw = lambda f: f - sc.f0
    # ---- INSTEAD (f1034-1046)
    sc.video('s14-word', 'assets/clips/s14_instead.mp4', 0, 13, z=2)
    # ---- "of retiring to a beach" (f1047-1077): v14, the user: all of it together, written at the centre
    a, b = lw(1047), lw(1078)
    sc.video('s14-beach', 'assets/clips/s14_beach_lens.mp4', a, b - a, z=2)
    centre_line(sc, 's14-b', [('of', a), ('retiring', a), ('to', lw(1057)), ('a', lw(1061)), ('beach', lw(1063))], b)
    # ---- "Palmer takes his flip-flops" (f1078-1108)
    a, b = lw(1078), lw(1109)
    sc.video('s14-palmer', 'assets/clips/s14_palmer_lens.mp4', a, b - a, z=2)
    j_run(sc, 's14-p', [('Palmer', a), ('takes', lw(1086)), ('his', lw(1092)), ('flip-flops', lw(1095))], b, J_X[0], P_RIGHT)
    # ---- "into the Pentagon" (f1109-1131); "and starts building" is the user's clip now (s14x)
    a, b = lw(1109), sc.n
    sc.video('s14-pent', 'assets/clips/s14_pent_lens.mp4', a, b - a, z=2)
    j_line(sc, 's14-i', [('into', a, J_X[0]), ('the', lw(1113), J_X[1]), ('Pentagon', lw(1117), None)], b)
    return sc


def s14x():
    """"and starts building": the user's palmer-anduril-color from the fighter jet (6.067 s) to the 8 s mark (the
    PULSAR box), untouched, in place of our montage (v14, the user: "replace this B-roll ... with the one you have
    attached next"); the voice waits for it before "weapons" (tools/timeline.py: 8 frames since v15). Its words at the
    centre."""
    sc = Scene('s14x', timeline.X_START, timeline.X_START + timeline.X_LEN)
    sc.video('s14x-v', 'assets/clips/s14x_user.mp4', 0, sc.n)
    lw = lambda f: f - 1132                           # its first frame is old f1132 (no edit inside it)
    centre_line(sc, 's14x-w', [('and', lw(1134) - 2), ('starts', lw(1137) - 2), ('building', lw(1145) - 2)], sc.n)
    return sc


def s14w():
    """"weapons" on the strike (f1153-1169, as in v12: the user called it perfect), then a plain cut to the last
    2 s of the user's clip, until "Anduril" (f1170-1198), with its words, "He names the company" (v14, the user:
    "Where are captions here?"). No fire."""
    w = timeline.W_LEN                   # v15: the blast holds w frames more (the reviewer), the voice pauses with it
    sc = Scene('s14w', 1153, 1199 + w, ground=GROUND_E)
    sc.video('s14-strike', 'assets/clips/s14_strike_lens.mp4', 0, 17 + w, media_start=3 / FPS, z=2)
    hero_word(sc, 's14-weapons', 0, 17 + w, 'weapons')
    sc.video('s14w-after', 'assets/clips/s14w_after.mp4', 17 + w, sc.n - 17 - w, z=2)
    lw = lambda f: f - sc.f0 + w                 # the words after the hold: their old frames, moved by it
    centre_line(sc, 's14w-w', [('He', lw(1177) - 2), ('names', lw(1180) - 2), ('the', lw(1185) - 2),
                               ('company', lw(1188) - 2)], sc.n)
    return sc


# ===================================================================== S15  the mark, the ring, the sword card
NAVY = '#181e26'                 # the reference's ground in this device (24, 30, 38)


def s15():
    """L15 "Anduril, after the sword from Lord of the Rings that was broken and forged again." (film f1199-1302:
    the mark comes on "Anduril", the user's note) on the reference's badge, word ring and news card (ref f1231-1325). Both halves are
    baked by prep4.py from measured values: the pictures here are the reference's lens work (zoom blur, glow, rack
    focus, a card in perspective), which is a clip's job, not CSS's."""
    sc = Scene('s15', 1199, 1217, ground=NAVY)
    sc.video('s15-ring', 'assets/clips/s15_ring.mp4', 0, sc.n, z=2)               # f1199-1216: mark, badge, name
    return sc


# ===================================================================== the user's own footage (l11-l29-v3)
# The user's note: for these lines only, the exact part of their clip (its sound is our voice, t = VO - 32.333 s;
# tools/prep6.py cuts each part to our frames). Their captions are in their pictures.
def u11():
    """L11 "At 21, Zuckerberg buys the whole thing for 2 billion dollars." (old f777-880)"""
    sc = Scene('u11', 777, 881)
    sc.video('u11-v', 'assets/clips/u11.mp4', 0, sc.n)
    return sc


# Their caption style (measured on their frames 283-318): Helvetica Neue Roman 125 px, no tracking, light grey
# (222, 222, 223) with a soft white glow; a word comes in with one frame of bloom (white, its glow blown out to
# ~150 px), then holds its glow unchanged. The glows are sums of blurred copies fitted to their glow's falloff.
U_FONT, U_SZ, U_BASE = 'HN Roman', 125, 586
U_GLOW = ('0 0 3px rgba(255,255,255,.5),0 0 8px rgba(255,255,255,.23),0 0 72px rgba(255,255,255,.37),'
          '0 0 140px rgba(255,255,255,.59),0 0 140px rgba(255,255,255,.59)')
U_BLOOM = ('0 0 3px rgba(255,255,255,.4),0 0 12px rgba(255,255,255,.6),0 0 16px rgba(255,255,255,.5),'
           '0 0 24px rgba(255,255,255,.5),'
           '0 0 40px rgba(255,255,255,.6),0 0 72px rgba(255,255,255,.7),'
           + ','.join(['0 0 140px rgba(255,255,255,.96)'] * 4))


def their_line(sc, prefix, items, until):
    """v14, the user: their words "written together at the center", in their own caption style. Each word at its
    place in the finished line (one space apart, the line centred), coming in on the frame theirs did.
    items = [(text, lf)]."""
    sp = pil_font(U_FONT, U_SZ).getlength(' ')
    ws = [tw(t, U_SZ, U_FONT, 0) for t, _ in items]
    x = 960 - (sum(ws) + sp * (len(ws) - 1)) / 2
    for k, ((t, lf), w) in enumerate(zip(items, ws)):
        sc.text(f'{prefix}{k}b', lf, 1, t, round(x), base=U_BASE, size=U_SZ, font=U_FONT, ls=0, color='#ffffff',
                z=31, style=f'text-shadow:{U_BLOOM}')
        sc.text(f'{prefix}{k}', lf + 1, until - lf - 1, t, round(x), base=U_BASE, size=U_SZ, font=U_FONT, ls=0,
                color='rgb(222,222,223)', z=30, style=f'text-shadow:{U_GLOW}')
        x += w + sp


def u13():
    """L13 "Twenty-four, rich, a couple of Lambos, never work again." (old f936-1033). v14: their frames to the
    negative flash, then the car and the boat rebuilt clean from The Circuit in their look (tools/prep8.py), so
    "never work again" is written together at the centre (the user's note), on the frames their words came in."""
    sc = Scene('u13', 936, 1034)
    sc.video('u13-v', 'assets/clips/u13.mp4', 0, sc.n)
    e = prep8.entries()
    their_line(sc, 'u13-w', [('never', e['never']), ('work', e['work']), ('again', e['again'])], sc.n)
    return sc


def u15():
    """"after the sword from Lord of the Rings that was broken and forged again." (old f1217-1302)"""
    sc = Scene('u15', 1217, 1296)                    # v14: no held frame, the pause after "again." cut
    sc.video('u15-v', 'assets/clips/u15.mp4', 0, sc.n)
    return sc


def utail():
    """"Silicon Valley hated it, but Palmer didn't care. He goes toe to toe ... [Palmer, the user's metromedia.house
    video, v18:] We were competing against Northrop Grumman, Lockheed Martin, and Boeing. ... And guess what, we beat
    all of them. Peter Thiel's Founders Fund backed the company and military contracts started rolling in. And
    Zuckerberg? He came back to build military headsets with him." (new f1462 to the end; tools/prep6.py, tail)"""
    sc = Scene('utail', timeline.TAIL_START, timeline.TOTAL)
    sc.video('utail-v', 'assets/clips/utail.mp4', 0, sc.n)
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


SCENES = [u11, s12, u13, s14, s14x, s14w, s15, u15, s16, s17, utail]
