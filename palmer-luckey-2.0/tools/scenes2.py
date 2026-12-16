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

import timeline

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
# v13, the user's notes: the walk with "and he walks into the Pentagon" stays; "dressed like" becomes the opening of
# their reference reel DgGB0i9znBM (a grid of cells filling with photos, the type glowing over it); a rectangle flash
# (their l01-opening-v1, 2.80-3.03 s); then "he's headed to the beach" as their l01 frame at 0:05, but with Palmer
# big on the left and their floating beach on the right, on a plain warm ground with a very light grain
import prep7  # noqa: E402

GRID_SCALE = [1.0, .9835, .9595, .944, .934, .910, .897, .882, .874, .861]   # the reel's pull-back, per 24 fps frame
GRID_START = [0, 1, 2, 2, 3, 4, 5, 6, 7]     # a cell's white frame (then its negative, then its photo), reading order
# the l01 flash (its f84-91 at 30 fps, here at 24): light grey panels over the new frame, the first two tinted teal
FLASH_RECTS = [(0, (90, 355, 650, 250), 1.0), (1, (90, 355, 650, 250), 1.0), (2, (292, 118, 210, 176), 0.72),
               (3, (1260, 805, 660, 235), 1.0), (5, (1495, 0, 425, 255), 1.0), (6, (1495, 0, 425, 255), 1.0)]
P_X, P_Y = 150, 105                          # Palmer (v14: TED, moving, prep7.walk): head at y 105, soles at 1035


def s2():
    sc = Scene('s2', 75, 158)
    g0, b0 = 35, 45                              # f110: the grid ("dressed" is said at f110.9); f120: the flash
    # ---- f75-109: the walk, untouched, with its line
    sc.video('s2-walk', 'assets/clips/s2_walkn.mp4', 0, g0)
    starts = [0] + [sc.lw(i) for i in (10, 11, 12, 13, 14)]
    cap_line(sc, 's2-a', [9, 10, 11, 12, 13, 14], g0, starts=starts, z=30)

    # ---- f110-119: the grid on black, pulling back about its middle cell while its cells fill in reading order
    sc.solid('s2-gblack', g0, b0 - g0, '#050506', z=8)
    sc.camera('s2-grid', z=9, origin=f'{prep7.GRID_C[0]}px {prep7.GRID_C[1]}px')
    for i, st in enumerate(GRID_START):
        x, y, cw, ch = prep7.cell_box(i)
        for tag, a_, n_ in (('_w', st, 1), ('_n', st + 1, 1), ('', st + 2, b0 - g0 - st - 2)):
            if n_ <= 0:
                continue
            if tag == '' and i in prep7.VIDEO_CELLS:     # v14: a moving cell, from its third frame on
                sc.video(f's2-c{i}', f'assets/clips/s2_cell_{i}.mp4', g0 + a_, n_, media_start=2 / FPS, z=1,
                         cam='s2-grid', box=(x, y, cw, ch))
            else:
                sc.img(f's2-c{i}{tag.replace("_", "")}', f'assets/img/s2_cell_{i}{tag}.jpg', g0 + a_, n_, x=x, y=y,
                       w=cw, h=ch, z=1, cam='s2-grid')
    lines = ''.join(f'<div style="position:absolute;left:{gx - 1.5}px;top:{prep7.GY[0]}px;width:3px;'
                    f'height:{prep7.GY[-1] - prep7.GY[0]}px;background:#bcbcbc"></div>' for gx in prep7.GX[1:3])
    lines += ''.join(f'<div style="position:absolute;left:{prep7.GX[0]}px;top:{gy - 1.5}px;'
                     f'width:{prep7.GX[-1] - prep7.GX[0]}px;height:3px;background:#bcbcbc"></div>' for gy in prep7.GY[1:3])
    sc.clip('s2-lines', g0, b0 - g0, lines, z=5, cam='s2-grid')
    sc.steps('#s2-grid', g0, [{'scale': v} for v in GRID_SCALE])
    # "dressed", "like": a frame of bloom, then the word sharp in its halo (ref "In" n002-003, "2018" n004-005)
    glow = {'dressed': (397.2, (97, 201, 1097, 736)), 'like': (1118.0, (817, 201, 816, 736))}
    for name, lf in (('dressed', g0 + 1), ('like', g0 + 7)):
        x, (bx, by, bw, bh) = glow[name]
        sc.img(f's2-bl-{name}', f'assets/img/s2_bloom_{name}.png', lf, 1, x=bx, y=by, w=bw, h=bh, z=20)
        sc.img(f's2-gl-{name}', f'assets/img/s2_glow_{name}.png', lf + 1, b0 - lf - 1, x=bx, y=by, w=bw, h=bh, z=20)
        sc.text(f's2-w-{name}', lf + 1, b0 - lf - 1, name, x, base=prep7.GLOW_BASE, size=prep7.GLOW_SZ,
                ls=prep7.GLOW_LS, z=21)

    # ---- f120-157: "he's headed to the beach". v17, the user: the old beach frame "is very very bad"; three versions
    # of the picture (tools/prep10.py has their clips): BEACH_STYLE=squares (default), split or clip. The user: "Don't
    # change the typography in any 3. Typography should be original only": the line is v16's in all three
    {'split': beach_split, 'clip': beach_clip}.get(BEACH_STYLE, beach_squares)(sc, b0)
    return sc


BEACH_STYLE = os.environ.get('BEACH_STYLE', 'squares')


def beach_caption(sc, b0):
    """the line as in v16, untouched: the words appended one by one, dark, at his chest's height"""
    bstarts = [max(b0, sc.lw(i)) for i in (17, 18, 19, 20, 21)]          # he's headed to the beach
    cap_line(sc, 's2-b', [17, 18, 19, 20, 21], sc.n, starts=bstarts, z=30, color='#141414', base=420,
             span=(650, 1790), gaps=(60, 200))


def beach_flash(sc, b0):
    """the flash into the frame, as in v16: the first two frames tinted teal, light grey panels popping over it"""
    sc.clip('s2-teal', b0, 2, '', z=25, style='background:#5fa7b6;mix-blend-mode:multiply',
            attrs='data-layout-allow-occlusion')
    for k, (lf, (x, y, w, h), op) in enumerate(FLASH_RECTS):
        sc.clip(f's2-fr{k}', b0 + lf, 1, f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
                                        f'opacity:{op};background:linear-gradient(90deg,#e3e3e1,#c9c9c6)"></div>', z=26)


# ---- version 1, their reference Dc803cWhYln 5.67-8.0 s (frames 136-192 at 24 fps), measured frame by frame: a 2x2
# grid of four shots, abutting, no gaps. The squares come in as white panels, then their pictures washed, then clean
# (136-141); the whole grid pushing in from its top-left corner (1.03 .. 1.10, 142-144); one smeared frame (145) and
# the top-left square lands at 1.44 (146); its word comes in (147) as it keeps pushing slowly (1.47 -> 1.54); a
# three-frame whip pan to the top-right square, smeared along the move (156-158), its word on the landing; a slow push
# there, anchored at that corner; a two-frame whip down to the bottom-right square (168-169), its word on the landing;
# a negative block cut across its word (183); a two-frame pull back to the whole grid, every word in its square, a
# negative block in the middle (184-185); a held grid (186-189); a smeared glitch out (190-192). The square being read
# fills about 75 % of the frame, its neighbours at the edges. Here in 38 frames instead of 57, each square landing on
# its words: the top-left (Palmer walking up to his beach house) on "headed" (5.20 s), the top-right (Palmer on his
# boat's deck, the sky behind him) on "to" (5.44 s), the bottom-right (the beach) on "beach" (5.74 s); the bottom-left
# (a Hawaiian shirt on a stage) is seen in the grid. Their words in the squares are not used: the line stays v16's
# (the user), and the top squares, which it crosses, are framed for it to read (tools/prep10.py).
SQ_BOX = {'tl': (0, 0), 'tr': (960, 0), 'bl': (0, 540), 'br': (960, 540)}
SQ_IN = {'tl': 1, 'tr': 1, 'bl': 2, 'br': 2}            # the frame each picture comes in (its white panel the frame
                                                         # before, the picture washed on its first frame)
# the camera per frame: (scale, the square it holds by its outer corner, or 'c' the centre, or an explicit (x, y) for
# the frames in flight; the smear in screen px, x and y)
SQ_CAM = [(1.0, 'tl', (0, 0)), (1.0, 'tl', (0, 0)), (1.02, 'tl', (0, 0)), (1.08, 'tl', (2, 2)),        # k0-3 build
          (1.30, 'tl', (14, 14)), (1.45, 'tl', (3, 3)),                                                # k4-5 push in
          (1.47, 'tl', (0, 0)), (1.49, 'tl', (0, 0)), (1.505, 'tl', (0, 0)),                           # k6-8 hold
          (1.515, (-170, 0), (20, 0)), (1.52, (-640, 0), (64, 0)), (1.52, 'tr', (10, 0)),              # k9-11 whip
          (1.53, 'tr', (0, 0)), (1.54, 'tr', (0, 0)), (1.55, 'tr', (0, 0)), (1.56, 'tr', (0, 0)),     # k12-15 hold
          (1.565, (-1084.8, -420), (0, 64)), (1.57, 'br', (0, 10)),                                    # k16-17 whip
          (1.58, 'br', (0, 0)), (1.59, 'br', (0, 0)), (1.60, 'br', (0, 0)), (1.605, 'br', (0, 0)),    # k18-25 hold
          (1.61, 'br', (0, 0)), (1.615, 'br', (0, 0)), (1.62, 'br', (0, 0)), (1.625, 'br', (0, 0)),
          (1.63, 'br', (0, 0)),                                                                        # k26 block
          (1.28, (-512, -286), (12, 12)), (1.06, 'c', (4, 4)),                                         # k27-28 pull
          (1.05, 'c', (0, 0)), (1.045, 'c', (0, 0)), (1.04, 'c', (0, 0)), (1.035, 'c', (0, 0)),       # k29-35 grid
          (1.03, 'c', (0, 0)), (1.03, 'c', (0, 0)), (1.03, 'c', (0, 0)),
          (1.03, 'c', (36, 0)), (1.03, 'c', (90, 0))]                                                  # k36-37 out
# the negative blocks (screen px, under the line): one cut down through the beach under "beach" (their 183, over
# their word), then one in the middle of the pull back (184-185)
SQ_NEG = [(26, (1530, 110, 190, 790)), (27, (820, 440, 220, 520)), (28, (820, 440, 220, 520))]


def sq_xy(s, at):
    """the camera's translation for scale s, holding square `at`'s outer corner (or the centre) where it is"""
    if isinstance(at, tuple):
        return at
    cx, cy = {'tl': (0, 0), 'tr': (W, 0), 'bl': (0, H), 'br': (W, H), 'c': (W / 2, H / 2)}[at]
    return cx * (1 - s), cy * (1 - s)


def beach_squares(sc, b0):
    n = sc.n - b0
    assert len(SQ_CAM) == n, (len(SQ_CAM), n)
    sc.solid('s2-sq-black', b0, n, '#050506', z=8)
    smear_filter(sc, 's2sq-mb')
    sc.camera('s2-sq', z=9, origin='0px 0px', style='filter:url(#s2sq-mb)')
    for name, (x, y) in SQ_BOX.items():
        k = SQ_IN[name]
        sc.video(f's2-sq-{name}', f'assets/clips/s2_sq_{name}.mp4', b0 + k, n - k, z=1, cam='s2-sq',
                 box=(x, y, 960, 540))
        sc.clip(f's2-sq-{name}-w', b0 + k - 1, 1, f'<div style="position:absolute;left:{x}px;top:{y}px;width:960px;'
                f'height:540px;background:linear-gradient(90deg,#f1f1ef,#d8d8d5)"></div>', z=3, cam='s2-sq')
        sc.clip(f's2-sq-{name}-wash', b0 + k, 1, f'<div style="position:absolute;left:{x}px;top:{y}px;width:960px;'
                f'height:540px;background:rgba(236,236,234,.5)"></div>', z=3, cam='s2-sq')
    beach_caption(sc, b0)
    # a white block in difference blend inverts what is under it (the blend on the clip itself: its own stacking
    # context would leave nothing under a blend inside it)
    for k, (x, y, w, h) in SQ_NEG:
        sc.clip(f's2-sq-neg{k}', b0 + k, 1, f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;'
                f'height:{h}px;background:#fff"></div>', style='mix-blend-mode:difference', z=12,
                attrs='data-layout-allow-occlusion')
    for k, (s_, at, (bx, by)) in enumerate(SQ_CAM):
        x, y = sq_xy(s_, at)
        sc.set('#s2-sq', b0 + k, {'x': round(x, 1), 'y': round(y, 1), 'scale': s_})
        sc.set('#s2sq-mb-g', b0 + k, {'attr': {'stdDeviation': f'{bx / s_:.1f} {by / s_:.1f}'}})


# ---- version 2, their reference Dg-fjk4o3X1 4.16-5.24 s (frames 104-131 at 25 fps), measured: a negative frame; the
# frame divided, one shot on each half, a soft seam (105-110); a thin bright white line with a soft glow lands on the
# seam (111), bright for 8 frames, dimming over 3 (119-121); then a strip opens at the seam and widens until it fills
# the frame (122-131). Here, the user's brief: his cut-out on the plain ground first ("he's headed"); the negative and
# the division on "to"; the beach panning smoothly on the right half ("to the beach"); the line on "beach"; the
# floating beach image is gone.
SPLIT, LINE = 11, 16             # f131 (5.458 s), just after "to" (5.44 s); the line on "beach." (its caption, f136)


def beach_split(sc, b0):
    n = sc.n - b0
    sc.clip('s2-ground', b0, n, '', z=10, style='background:radial-gradient(ellipse 75% 80% at 50% 48%,'
                                                 '#d7d2cb 0%,#cfcac2 55%,#c2bcb4 100%)')
    for k in range(n):
        sc.img(f's2-gr{k}', f'assets/img/s2_grain_{k % 3}.png', b0 + k, 1, z=11,
               style='opacity:0.055;mix-blend-mode:overlay')
    sc.clip('s2-shadow', b0, n, f'<div style="position:absolute;left:{P_X + 202 - 250}px;top:{P_Y + 930 - 30}px;'
                                f'width:500px;height:60px;border-radius:50%;background:radial-gradient(closest-side,'
                                f'rgba(40,34,28,0.34),rgba(40,34,28,0.14) 60%,rgba(40,34,28,0))"></div>', z=12)
    sc.video('s2-palmer', 'assets/clips/s2_palmer_walk.webm', b0, n, z=13, box=prep7.WALK_BOX)
    beach_caption(sc, b0)
    beach_flash(sc, b0)
    # the division: a negative frame, then the beach on the right half, panning (tools/prep10.py: an eased 240 px)
    a, ln = b0 + SPLIT, b0 + LINE
    sc.flash_negative('s2-split-neg', a - 1, 1)
    sc.video('s2-beachpan', 'assets/clips/s2_beach_pan.mp4', a, sc.n - a, z=15, box=(960, 0, 960, 1080))
    line = ('<div class="s2-line" style="position:absolute;left:958px;top:0;width:4px;height:1080px;background:#fff;'
            'box-shadow:0 0 5px rgba(255,255,255,.95),0 0 16px rgba(255,255,255,.55),0 0 38px rgba(255,255,255,.25)">'
            '</div>')
    end = sc.n - 4                                                       # the strip opens on the last 4 frames
    sc.clip('s2-split-line', ln, end - ln, line, z=24)
    sc.steps('.s2-line', end - 3, [{'opacity': v} for v in (0.55, 0.3, 0.12)])
    # the strip opening at the seam onto black, into the cards (their 122-131)
    for k, wd in enumerate((60, 240, 640, 1360)):
        sc.clip(f's2-split-open{k}', end + k, 1, f'<div style="position:absolute;left:{960 - wd / 2:.0f}px;top:0;'
                f'width:{wd}px;height:1080px;background:#050506"></div>', z=40, attrs='data-layout-allow-occlusion')


# ---- version 3, the user's own clip (uploaded with v17): Palmer walking a beach, a coconut in his hand. "Make a third
# version by just using this clip": the clip, full frame, from its start, without its sound; the line and the flash
# into it as in v16.
def beach_clip(sc, b0):
    sc.video('s2-userbeach', 'assets/clips/s2_user_beach.mp4', b0, sc.n - b0, z=10)
    # the user on this version: the line "at the center, written in white": the film's own caption over footage
    # (white, spread across the centre, baseline 568), its words cutting in as in v16
    bstarts = [max(b0, sc.lw(i)) for i in (17, 18, 19, 20, 21)]          # he's headed to the beach
    cap_line(sc, 's2-b', [17, 18, 19, 20, 21], sc.n, starts=bstarts, z=30)
    beach_flash(sc, b0)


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
    sc = Scene('s3', 158, 222)                      # v14: 6 frames of the pause after "shirt." cut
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
    lens = [sc.n - a for a in starts]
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
        for x, t in sc.ticks(starts[k], sc.n):
            props, dx = frame(x)
            sc.set_at(f'#s3-c{k}', t, props)
            sc.set_at(f'#s3-m{k}', t, {'x': dx})
        if grey:
            g0 = (a_two + 13) if grey == 'two' else (a_three + 6)
            sc.path(f'#s3-v{k}g', g0, [{'opacity': 0.0}, {'opacity': 0.45}, {'opacity': 0.85}, {'opacity': 1.0}])
    # ---- the words on the cards (the user: written on the cards themselves, moving with them, like S16's figures
    # and read-outs; the row under the cards is gone). Each word stands big on its card and rides with it (no move
    # of its own: nothing diagonal); when the next card comes it leaves letter by letter from the left while the
    # card's narrowing edge cuts it, and it is typed small into the card's top-right corner, which it then follows.
    # Card 3 keeps its two words, "shirt" rising into place under "Hawaiian" once the card has settled (S16's "Fury").
    def edges(lf):
        rise, cards = layout(lf)
        return rise, cards
    settle = {0: a_two, 1: a_two + 23, 2: a_three + 16}          # each card's resting frame (its centre is set there)
    figs = [  # (card, text, size, baseline, lf it comes, lf it starts to leave or None)
        (0, 'Flip-flops', 330, 617, 0, a_two + 2),
        (1, 'shorts', 250, 588, 22, a_three + 2),
        (2, 'Hawaiian', 104, 718, 37, None),                     # low on card 3: over the shirt, clear of his
        (2, 'shirt', 196, 878, 50, None),                        # eyes and mouth (a close-up)
    ]
    for j, (k, txt, size, base, lf0, leave) in enumerate(figs):
        l_s, r_s = edges(settle[k])[1][k]
        cxk = (l_s + r_s) / 2
        x0 = cxk - tw(txt, size, ls=-0.04) / 2
        html, _ = letters_html(f's3-f{j}-', txt, x0, base, size, -0.04)
        eid = f's3-fig{j}'
        sc.clip(eid, lf0, sc.n - lf0, html, z=40)
        for lf in range(lf0, sc.n):
            rise, cs = edges(lf)
            l, r = cs[k]
            dx = l - l_s
            props = {'x': round(dx, 1), 'y': round(rise, 1) if k == 0 else 0}
            if leave is not None and lf >= leave - 2:              # the card's own edge cuts it as it narrows
                props['clipPath'] = f'inset(0px {max(W - (r - dx), 0):.1f}px 0px 0px)'
            elif txt == 'shirt':                                   # it rises from under the card's foot
                props['clipPath'] = f'inset(0px 0px {H - CARD_BOT}px 0px)'
            sc.set(f'#{eid}-in', lf, props)
        if leave is not None:
            for i in range(len(txt)):
                sc.set(f'#s3-f{j}-{i}', leave + i, {'opacity': 0})
        if txt == 'shirt':                                         # ref "30" (f1187-1197): it rises into place
            sc.steps(f'#{eid} > div > div', lf0, [{'y': v} for v in (43, 29, 20, 15, 10, 7, 4, 3, 2, 1, 0)])
    # the read-outs: typed two letters a frame into the card's top-right corner, 44 px in, riding with that edge
    for k, txt, a in ((0, 'Flip-flops', a_two + 14), (1, 'shorts', a_three + 10)):
        r_a = edges(a)[1][k][1]
        x = r_a - 44 - tw(txt, 32, ls=-0.03)
        eid = f's3-ro{k}'
        steps = [txt[:n] for n in range(2, len(txt) + 2, 2)]
        inner = ''.join(f'<div id="{eid}-s{i}" style="position:absolute;left:{x:.1f}px;top:{CARD_TOP + 76 - 0.76 * 32:.1f}px;'
                        f'font:32px/1 \'HN Medium\';letter-spacing:-0.03em;color:rgba(247,248,243,0.9);white-space:nowrap;'
                        f'opacity:0">{t}</div>' for i, t in enumerate(steps))
        sc.clip(eid, a, sc.n - a, inner, z=42)
        for i in range(len(steps)):
            sc.set(f'#{eid}-s{i}', a + i, {'opacity': 1})
            if i:
                sc.set(f'#{eid}-s{i - 1}', a + i, {'opacity': 0})
        for lf in range(a, sc.n):
            sc.set(f'#{eid}-in', lf, {'x': round(edges(lf)[1][k][1] - r_a, 1)})
    return sc


# ===================================================================== S4 fired (film f228-275)
# The reference's "sold 53 Million copies" (ref f26-79), frame for frame (the user: "Facebook" arrives the way "sold"
# arrives; the pages and the highlight as they were; when the last word comes, black, and the line pulls back at
# exactly the reference's speed). The logo the label lands beside is Facebook's "f" (the GTA VI logo's place), so
# the word "Facebook" is never on screen twice (the user's standing note).
LAB_SM, LAB_SM_BASE = 56, 554            # the label while it lands: ref "sold" x-height 29 px, baseline 554
SOLD_STRETCH = [2.0, 1.6, 1.3, 1.1]      # ref f32-35: it lands stretched wide and settles (ref 2.65, 1.78, 1.26,
                                         # 1.14 on a 4-letter word; held lower on our 8-letter one)
SOLD_PAD = [59, 40, 40]                  # its box's side padding, ref f32-34 (black, white, white)
SOLD_DRIFT = [(0, 1.0), (-1, 0.94), (-3, 0.93), (-7, 0.93)]     # ref f36-39: its left edge and scale on black
ICON_C, ICON_D = (1480, 540), 450        # the logo: ref GTA VI logo 648-1235 x 318-767 (the label left of it);
                                         # right of centre here, so the label never crosses Zuckerberg's face
# ref f70-79 ("copies"): the line on black pulls back about the big word while the small words close in; the
# screen gaps as a share of the first frame's (ref: 150 -> 34 px on the left, 122 -> 26 on the right)
DEV_SCALE = [1, .958, .933, .913, .901, .882, .877, .872, .869, .869]
DEV_GAP_L = [1, .96, .92, .907, .887, .787, .38, .373, .233, .227]
DEV_GAP_R = [1, .959, .885, .869, .852, .762, .352, .352, .213, .213]


def s4():
    from scenes3 import ink
    sc = Scene('s4', 228, 276)
    meta = json.load(open(os.path.join(WORK, 's4_fired.json')))
    cap, wx, wy = meta['cap'], meta['wx'], meta['wy']
    f_size = cap / 0.72
    fl, fr_ = (int(v) for v in ink('fired', round(f_size, 1), 'HN Medium', -0.05)[:2])
    # one line through the pages, as the reference's "sold | 53 Million | copies" (f40-69): the highlight 45 px
    # either side of "fired", the label box 50 px left of it, the right box 50 px right of it (the user: the gap
    # between "Facebook fired" and "him at 24" was too wide)
    hl_x, hl_y, hl_h = wx + fl - 47, wy - 41, cap + 41 + 57
    hl_w = (fr_ - fl) + 94
    lab_base = 569
    lab_w = tw('Facebook', 90, ls=-0.05) + 60
    lab_x = round(hl_x - 50 - lab_w)
    rx = hl_x + hl_w + 50

    # ---- f228-230 (ref f28-30): the Social Network shot with the logo; the shot runs on under the label until the
    # frame goes white (ref f35)
    sc.video('s4-soc', 'assets/clips/s4_social.mp4', 0, 7)
    ix, iy = ICON_C[0] - ICON_D // 2, ICON_C[1] - ICON_D // 2
    sc.img('s4-icon', 'assets/img/s4_fb_f.png', 0, 7, x=ix, y=iy, w=ICON_D, h=ICON_D, z=10)

    # ---- the label lands (ref f31-39). Its resting place (ref f36): left of the logo, 93 px clear of its edge
    w_sm = tw('Facebook', LAB_SM, ls=-0.05)
    c_rest = ICON_C[0] - ICON_D / 2 - 93 - w_sm / 2

    def lab_small(eid, lf, s, c, fg=INK, box=None, pad=0, z=30, sy=1.0):
        html = ''
        if box:
            html += (f'<div style="position:absolute;left:{c - s * w_sm / 2 - pad:.1f}px;top:{LAB_SM_BASE - 50}px;'
                     f'width:{s * w_sm + 2 * pad:.1f}px;height:63px;background:{box}"></div>')
        html += (f'<div style="position:absolute;left:{c - w_sm / 2:.1f}px;top:{LAB_SM_BASE - 0.76 * LAB_SM:.1f}px;'
                 f'width:{w_sm:.1f}px;font:{LAB_SM}px/1 \'HN Medium\';letter-spacing:-0.05em;color:{fg};'
                 f'white-space:nowrap;transform:scale({s},{sy});transform-origin:50% 70%">Facebook</div>')
        sc.clip(eid, lf, 1, html, z=z)
    c_st = c_rest + 0.37 * w_sm                  # stretched, it sits a little right of its rest (ref f32-34)
    # f231 (ref f31): the box stretched across the logo, a glitch slice through it
    bw4 = SOLD_STRETCH[0] * w_sm + 2 * SOLD_PAD[0]
    gx0, gw = c_st - bw4 / 2 + 58, 1.55 * bw4
    gt = (f'<div style="position:absolute;left:{gx0 + gw / 2 - w_sm / 2:.1f}px;top:{LAB_SM_BASE - 0.76 * LAB_SM:.1f}px;'
          f'width:{w_sm:.1f}px;font:{LAB_SM}px/1 \'HN Medium\';letter-spacing:-0.05em;color:{{c}};white-space:nowrap;'
          f'transform:scale(3.0,1.15);transform-origin:50% 70%">Facebook</div>')
    sc.clip('s4-glitch', 3, 1,
            f'<div style="position:absolute;left:{gx0:.1f}px;top:{LAB_SM_BASE - 50}px;width:{gw:.1f}px;height:62px;'
            f'background:#050506"></div>' + gt.replace('{c}', '#f4f4f2') +
            f'<div style="position:absolute;left:{gx0 + 0.36 * gw:.1f}px;top:{LAB_SM_BASE - 18}px;width:{0.26 * gw:.1f}px;'
            f'height:34px;background:#8b8f92;overflow:hidden"><div style="position:absolute;'
            f'left:{-(0.36 * gw) + 26:.1f}px;top:{-(LAB_SM_BASE - 18) + 9}px;width:{W}px;height:{H}px">'
            + gt.replace('{c}', '#1a1b1d').replace(f'left:{gx0 + gw / 2 - w_sm / 2:.1f}px',
                                                     f'left:{gx0 + gw / 2 - w_sm / 2:.1f}px') +
            '</div></div>', z=30)
    # f232 (ref f32): the black box, the word stretched
    lab_small('s4-l4', 4, SOLD_STRETCH[0], c_st, box='#050506', pad=SOLD_PAD[0])
    # f233 (ref f33): the grey card over the left of the frame, the label in a white box with black type
    sc.clip('s4-card', 5, 1, f'<div style="position:absolute;left:{ICON_C[0] - 636}px;top:134px;width:674px;'
                             f'height:794px;-webkit-backdrop-filter:grayscale(1) brightness(1.55) contrast(0.85);'
                             f'backdrop-filter:grayscale(1) brightness(1.55) contrast(0.85)"></div>', z=20,
            attrs='data-layout-allow-occlusion')
    lab_small('s4-l5', 5, SOLD_STRETCH[1], c_st, fg=DARK, box=INK, pad=SOLD_PAD[1])
    # f234 (ref f34): the whole frame grey and blown out, the white box
    sc.clip('s4-grey', 6, 1, '<div style="position:absolute;left:0;top:0;width:1920px;height:1080px;'
                             '-webkit-backdrop-filter:grayscale(1) brightness(1.5) contrast(1.1);'
                             'backdrop-filter:grayscale(1) brightness(1.5) contrast(1.1)"></div>', z=20,
            attrs='data-layout-allow-occlusion')
    lab_small('s4-l6', 6, SOLD_STRETCH[2], c_st, fg=DARK, box=INK, pad=SOLD_PAD[2])
    # f235 (ref f35): white, the logo grey, the word black with no box
    sc.solid('s4-white', 7, 1, '#f3f3ee', z=8)
    sc.img('s4-icon-g', 'assets/img/s4_fb_f_grey.png', 7, 1, x=ix, y=iy, w=ICON_D, h=ICON_D, z=10)
    lab_small('s4-l7', 7, SOLD_STRETCH[3], c_rest, fg=DARK)
    # f236-239 (ref f36-39): black, the logo alone in colour, then it falls away into the frame and is gone; the
    # word white, drifting a little left
    sc.solid('s4-black', 8, 4, BLACK, z=8)
    sc.img('s4-icon-k', 'assets/img/s4_fb_f.png', 8, 3, x=ix, y=iy, w=ICON_D, h=ICON_D, z=10)
    sc.set('#s4-icon-k-in', 10, {'scale': 0.51, 'rotation': 8, 'x': 15, 'y': -5,
                                 'transformOrigin': f'{ICON_C[0]}px {ICON_C[1]}px'})
    sc.clip('s4-dot', 11, 1, f'<div style="position:absolute;left:{ICON_C[0] + 12}px;top:{ICON_C[1] - 45}px;'
                             f'width:5px;height:5px;border-radius:3px;background:#3b6fe0"></div>', z=10)
    for k, (dx, sk) in enumerate(SOLD_DRIFT):
        left = c_rest - w_sm / 2 + dx
        lab_small(f's4-l{8 + k}', 8 + k, sk, left + sk * w_sm / 2)

    # ---- f240-261 (ref f40-69): the found headlines, a new page every 1-2 frames, light and dark, "fired" on one
    # spot; the label box at the left of the line
    seq = [('cnet_l', 2), ('wsjb_d', 2), ('cnet_d', 2), ('wsjc_d', 2), ('wsjb_l', 2), ('cnet_l', 1), ('wsjd_l', 2),
           ('cnet_d', 2), ('wsjc_l', 2), ('wsjd_d', 2), ('cnet_l', 2), ('wsjc_d', 1)]
    lf = 12
    for k, (name, n) in enumerate(seq):
        sc.img(f's4-p{k}', f'assets/img/s4_fired_{name}.jpg', lf, n, z=5)
        lf += n
    p_end = lf                                          # 34
    label(sc, 's4-lab', 12, p_end - 12, 'Facebook', lab_x, lab_base, z=20)
    # the highlight: a thin bar at the left of the "f" two frames in, growing to the right at the reference's pace
    # (the user: "the highlight bar loading is correct"), inverting the page under it
    sc.clip('s4-hl', 14, p_end - 14, f'<div id="s4-hl-b" style="position:absolute;left:{hl_x}px;top:{hl_y}px;'
                                      f'width:{hl_w}px;height:{hl_h}px;background:#fff;transform-origin:0 50%"></div>',
            z=8, style='mix-blend-mode:difference', attrs='data-layout-allow-occlusion')
    widths = [w for w in (12, 30, 54, 84, 120, 162, 210, 264, 318, 372, 426) if w < hl_w] + [hl_w]
    sc.steps('#s4-hl-b', 14, [{'scaleX': round(w / hl_w, 4)} for w in widths])
    # "him", "him at", "him at 24" in a box like the label's, sliding in from the right edge (ref f68-69, "copies")
    # and growing word by word
    lh, la, l24 = sc.lw(28) + 1, sc.lw(29) + 1, sc.lw(30) + 1
    for eid, a, b, txt in (('s4-rb0', lh, la, 'him'), ('s4-rb1', la, l24, 'him at'), ('s4-rb2', l24, p_end, 'him at 24')):
        label(sc, eid, a, b - a, txt, rx, lab_base, z=20)
    sc.steps('#s4-rb0-in', lh, [{'x': W - rx - 55}, {'x': 300}, {'x': 90}, {'x': 18}, {'x': 0}])

    # ---- f262-275 (ref f70-79): as "24" comes, black; the three words where they sat on the pages, white; the line
    # pulls back about "fired" while the small words close in (v14: smoothly, from this first black frame), then the
    # reference's flash (white, the type black) and its last frame
    d0 = p_end
    l_l, l_r = (int(v) for v in ink('Facebook', 90, 'HN Medium', -0.05)[:2])
    r_l, r_r = (int(v) for v in ink('him at 24', 90, 'HN Medium', -0.05)[:2])
    tx_l, tx_r = lab_x + 30, rx + 30
    gl0 = (wx + fl) - (tx_l + l_r)
    gr0 = (tx_r + r_l) - (wx + fr_)
    cx, cy = wx + (fl + fr_) / 2, wy + cap - 72

    def span(cls, txt, x, top, size):
        return (f'<div class="{cls}" style="position:absolute;left:{x:.1f}px;top:{top:.1f}px;font:{size:.1f}px/1 '
                f'\'HN Medium\';letter-spacing:-0.05em;color:{INK};white-space:nowrap">{txt}</div>')
    dev = (span('s4-dl', 'Facebook', tx_l, lab_base - 0.76 * 90, 90)
           + span('s4-db', 'fired', wx, wy + cap - 0.76 * f_size, f_size)
           + span('s4-dr', 'him at 24', tx_r, lab_base - 0.76 * 90, 90))
    sc.solid('s4-dblack', d0, 14, BLACK, z=50)
    sc.clip('s4-dev', d0, 14, dev, z=55, inner_style=f'transform-origin:{cx:.1f}px {cy:.1f}px')
    # v14, the user: the pull-back starts on the first black frame, and the small words close in smoothly (the
    # reference's jump at its f76 read as abrupt): one eased move over twelve frames from the reference's first
    # values to its last, then its flash and its last frame
    for i in range(14):
        p_ = min((i + 1) / 12, 1.0)
        e = 1 - (1 - p_) ** 2.2                      # quick at first, settling into place
        s_ = 1 + (DEV_SCALE[-1] - 1) * e
        gl = gl0 * (1 + (DEV_GAP_L[-1] - 1) * e)
        gr = gr0 * (1 + (DEV_GAP_R[-1] - 1) * e)
        sc.set('#s4-dev-in', d0 + i, {'scale': round(s_, 5)})
        sc.set('#s4-dev .s4-dl', d0 + i, {'x': round(gl0 - gl / s_, 2)})
        sc.set('#s4-dev .s4-dr', d0 + i, {'x': round(-(gr0 - gr / s_), 2)})
    sc.solid('s4-flash', d0 + 12, 1, '#f3f3ee', z=52)
    sc.set('#s4-dev div', d0 + 12, {'color': DARK})
    sc.set('#s4-dev div', d0 + 13, {'color': INK})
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
    clip_start = (sc.f0 + sc.shift - 0.5) / FPS                   # the clip's start on the new timeline
    sc.video('s5-l05', 'assets/clips/s5_l05.mp4', 0, 66, media_start=clip_start - timeline.new_t(L05_T0))
    # f66-95: our money montage in its place, first frame bleached; only "dollars" is written (the montage already
    # said "$61 billion"); then black
    m0 = 66
    sc.video('s5-flip', 'assets/clips/s5_flip3.mp4', m0, 96 - m0)
    sc.flash_dodge('s5-bleach', m0, 1)
    # "dollars" written where the reference writes "4.7 billion" (the user): big, the same 450 px type, centred on
    # the frame on that line's baseline, and landing the way its "billion" lands (f151-159): coarse pixel blocks,
    # finer blocks, then the smooth word, all stretched 3.4x tall about its middle (it fills the frame's height) for
    # three frames, 1.45x for three, then at rest. It then holds still: no panoramic expand
    xd, base = DOLLARS_XB
    wd = tw('dollars', MONEY_BIG, ls=HERO_LS)
    ld = sc.lw(39)
    org = f'{xd + wd / 2:.0f}px {base - 0.36 * MONEY_BIG:.0f}px'
    tall = f'transform-origin:{org};transform:scaleY(3.4)'
    sc.img('s5-dpa', 'assets/img/px_dollars_a.png', ld, 1, z=30, inner_style=tall)
    sc.img('s5-dpb', 'assets/img/px_dollars_b.png', ld + 1, 1, z=30, inner_style=tall)
    sc.text('s5-dollars', ld + 2, 96 - ld - 2, 'dollars', xd, base=base, size=MONEY_BIG, ls=HERO_LS, z=30,
            inner_style=f'transform-origin:{org}')
    sc.steps('#s5-dollars-in', ld + 2, [{'scaleY': 3.4}] * 3 + [{'scaleY': 1.45}] * 3 + [{'scaleY': 1.0}])
    sc.solid('s5-blk', 96, 3, BLACK, z=70)
    return sc


# ===================================================================== S6 kid (film f384-457)
def wiggle_keys(seed, lf0, lf1, f0, amp=3.0, freq=3.0):
    """the user's wiggle preset (After Effects wiggle(3, 12)), very small here (the user: "very, very little"): a
    smooth seeded path through 3 random knots a second, one value a frame; returns [(lf, x, y)]"""
    import random
    r = random.Random(seed)
    kx = [r.uniform(-1, 1) for _ in range(400)]
    ky = [r.uniform(-1, 1) for _ in range(400)]

    def cr(k, x):
        i, f = int(math.floor(x)), x - math.floor(x)
        p_ = lambda j: k[max(0, min(len(k) - 1, j))]
        a_, b_, c_, d_ = p_(i - 1), p_(i), p_(i + 1), p_(i + 2)
        return 0.5 * (2 * b_ + (-a_ + c_) * f + (2 * a_ - 5 * b_ + 4 * c_ - d_) * f * f
                      + (-a_ + 3 * b_ - 3 * c_ + d_) * f * f * f)
    return [(lf, round(amp * cr(kx, (f0 + lf) / FPS * freq + 1), 2), round(amp * cr(ky, (f0 + lf) / FPS * freq + 1), 2))
            for lf in range(lf0, lf1)]


def wiggle(sc, sel, lf0, lf1, seed, amp=3.0):
    for lf, x, y in wiggle_keys(seed, lf0, lf1, sc.f0, amp):
        sc.set(sel, lf, {'x': x, 'y': y})


KID_SZ = 104                      # "kid" at rest: the reference's "Leaker" stands 1.35x the row's words
DM_SZ, DM_GAP = 96, 120           # "for pocket money": the reference's "DMCA TAKEDOWNS" (cap about 75 px)
DM_TOP, DM_ROW = 309, 628         # its baselines: the first word at the top (ref "DMCA" f784), then the row (f786+);
                                  # v14: the row in the box the user drew, left of the iPhone card (x 100-1120)
# the money icons print in one after another (grey blocks, then the 1-bit picture), around the row, clear of the card
DM_ICONS = [  # (picture, x, y, scale, lf it starts printing)
    ('bill', 640, 360, 1.0, 50), ('coin', 170, 150, 1.5, 52), ('bill', 800, 790, 1.0, 54), ('coin', 230, 820, 1.5, 56),
    ('coin', 960, -40, 1.5, 62)]
DM_PUSH = {**{63 + i: 1 + 0.0045 * i for i in range(9)}, 72: 1.10, 73: 1.10}    # ref f799-811: the slow push, a step


def s6():
    sc = Scene('s6', 384, 458)
    # young Palmer at his bench in 2012 (a real video, WSJ 1:32.5), the whole of "So how does a kid who fixed
    # broken"
    sc.video('s6-bench', 'assets/clips/s6_bench.mp4', 0, 42, rate=0.82)     # stays inside the shot (cut at 94.04)
    idx = [40, 41, 42, 43, 44, 45]
    pos_a = cap_positions(idx)
    until = sc.lw(46)
    for k, (i, (t, x, w)) in enumerate(zip(idx, pos_a)):
        if i != 44:
            sc.text(f's6-a{k}', sc.lw(i), until - sc.lw(i), t, x, base=CAP_BASE, z=45)
    # "kid" (the user: like the reference, in the same type as the other words): the reference's "Leaker" (ref
    # f445-448). A white card the frame's full height with the word black and stretched 5.4x tall, the word white
    # and stretched on the picture, a shorter card (the word's height plus 17 px), then the word at rest in the row
    _, xk, wk = pos_a[4]
    lk = sc.lw(44)
    ckx = xk + wk / 2
    wkid = tw('kid', KID_SZ)
    top = CAP_BASE - BASEL['HN Medium'] * KID_SZ
    cy = CAP_BASE - 0.36 * KID_SZ                     # the word's middle: it stretches about it

    def kid(color, sy, sx=1.0):
        return (f'<div style="position:absolute;left:{ckx - wkid / 2:.1f}px;top:{top:.1f}px;width:{wkid + 8:.1f}px;'
                f'font:{KID_SZ}px/1 \'HN Medium\';letter-spacing:{CAP_LS}em;color:{color};white-space:nowrap;'
                f'transform:scale({sx},{sy});transform-origin:{wkid / 2:.1f}px {cy - top:.1f}px">kid</div>')

    def card(y0, y1):
        return (f'<div style="position:absolute;left:{ckx - wkid / 2 - 49:.0f}px;top:{y0:.0f}px;'
                f'width:{wkid + 76:.0f}px;height:{y1 - y0:.0f}px;background:#f4f4f1"></div>')
    hk = 0.72 * KID_SZ * 5.4 / 2                     # half the stretched word's height
    sc.clip('s6-k0', lk, 1, card(0, H) + kid(DARK, 5.4), z=46)
    sc.clip('s6-k1', lk + 1, 1, kid(INK, 4.9, 0.85), z=46)
    sc.clip('s6-k2', lk + 2, 1, card(cy - hk - 17, cy + hk + 17) + kid(DARK, 5.4), z=46)
    sc.clip('s6-k3', lk + 3, until - lk - 3, kid(INK, 1.0), z=46)

    # "iPhones": the selection box snaps onto the word, then grows big on twos into the card, on black; inside it
    # the iPhones (the user: zoomed in on the phone, no hands, lined up, only iPhones), a new one every 2 frames;
    # v14, the user: the card carries on through "for pocket money" on the right (as it did before), a new iPhone
    # every 4 frames there, its handles dark on the paper; the card and its box wiggle very slightly
    L2 = cap_line(sc, 's6-b', [46, 47, 48], sc.lw(49), z=45)
    xi, wi_, li = L2[48]
    selbox(sc, 's6-sel0', li, 2, xi - 18, 494, wi_ + 36, 98, z=40)
    cx = xi + wi_ / 2
    fx, fy, fw, fh = min(cx - 300, W - 660), 150, 600, 760
    sx0, sy0, sw0, sh0 = xi - 18, 494, wi_ + 36, 98
    g0 = li + 2
    lp = sc.lw(49)                                     # "for": the paper
    sc.solid('s6-black', g0, lp - g0, BLACK, z=14)
    grow = [0.25, 0.55, 0.82, 1.0]

    def gbox(p):
        return (sx0 + (fx - sx0) * p, sy0 + (fy - sy0) * p, sw0 + (fw - sw0) * p, sh0 + (fh - sh0) * p)
    sc.camera('s6-cardw', z=20)
    for k, p in enumerate(grow):
        f = g0 + 2 * k
        last = k == len(grow) - 1
        if not last:
            selbox(sc, f's6-sg{k}', f, 2, *gbox(p), z=2, cam='s6-cardw')
        else:
            selbox(sc, f's6-sg{k}', f, lp - f, *gbox(p), z=2, cam='s6-cardw')
            selbox(sc, f's6-sgk', lp, sc.n - lp, *gbox(p), z=2, color=DARK, cam='s6-cardw')
    flips = [(g0 + 2 * k, k) for k in range(4)] + [(lp + 4 * j, (4 + j) % 6) for j in range((sc.n - lp + 3) // 4)]
    cards = ''.join(f'<img class="s6-c" id="s6-c{k}" src="assets/img/s6_ip_{k}.jpg" style="position:absolute;'
                    f'left:{fx:.0f}px;top:{fy}px;width:{fw}px;height:{fh}px;opacity:0">' for k in range(6))
    sc.clip('s6-card', g0, sc.n - g0, cards, z=1, cam='s6-cardw')
    for k, p in enumerate(grow):                      # the window grows with the square, on twos
        bx, by, bw, bh = gbox(p)
        sc.set('#s6-card-in', g0 + 2 * k, {'clipPath': f'inset({by:.1f}px {W - bx - bw:.1f}px {H - by - bh:.1f}px '
                                                        f'{bx:.1f}px)'})
    for f, k in flips:
        if f < sc.n:
            sc.set('#s6-card .s6-c', f, {'opacity': 0})
            sc.set(f'#s6-c{k}', f, {'opacity': 1})
    wiggle(sc, '#s6-cardw', g0, sc.n, seed=61)
    DM_LEFT = (fx - 40) / 2                            # the words' line, centred in the paper left of the card

    # "for pocket money": the reference's "DMCA TAKEDOWNS" (ref f784-811). Paper; the first word at the top, then
    # dropped to the row; money icons printing in one after another (grey blocks, then the picture); two frames of
    # negative; each new word re-centres the row; then the reference's slow push and its last step with a ghost of
    # the words above them. The icons wiggle very slightly.
    sc.clip('s6-paper', lp, sc.n - lp, '', z=15, style='background:radial-gradient(ellipse 80% 85% at 50% 50%,'
                                                       '#f1efea 0%,#ebe8e2 60%,#dcd8d1 100%)')
    sc.camera('s6-dm', z=16, origin=f'{DM_LEFT:.0f}px 560px')
    for k, (pic, x, y, s_, lf0) in enumerate(DM_ICONS):
        w0, h0 = (240, 132) if pic == 'bill' else (120, 108)
        w_, h_ = round(w0 * s_), round(h0 * s_)
        pix = 'image-rendering:pixelated'
        sc.img(f's6-ig{k}', f'assets/img/s6_px_{pic}_grey.png', lf0, 1, x=x, y=y, w=w_, h=h_, z=2, cam='s6-dm',
               style=pix)
        sc.img(f's6-ik{k}', f'assets/img/s6_px_{pic}_k.png', lf0 + 1, sc.n - lf0 - 1, x=x, y=y, w=w_, h=h_, z=2,
               cam='s6-dm', style=pix)
        for eid in (f'#s6-ig{k}-in', f'#s6-ik{k}-in'):
            wiggle(sc, eid, lf0, sc.n, seed=70 + k, amp=2.5)
    words = [word(i) for i in (49, 50, 51)]
    ws = [tw(t, DM_SZ) for t in words]
    arrive = [lp, sc.lw(50), sc.lw(51) + 1]           # "money" right after the negative frames (ref "TAKEDOWNS")

    def row(n_):                                      # the first n_ words centred as a row
        tot = sum(ws[:n_]) + DM_GAP * (n_ - 1)
        xs, x = [], DM_LEFT - tot / 2
        for w in ws[:n_]:
            xs.append(round(x, 1))
            x += w + DM_GAP
        return xs
    for k, t in enumerate(words):
        a_ = arrive[k]
        sc.text(f's6-dw{k}', a_, sc.n - a_, t, 0, base=DM_ROW, size=DM_SZ, color=DARK, z=4, cam='s6-dm')
        for n_ in range(k + 1, 4):
            lf = arrive[n_ - 1]
            sc.set(f'#s6-dw{k}-in', lf, {'x': row(n_)[k]})
    # the first word stands at the top for two frames, then drops to the row and settles (ref f784-788)
    sc.steps('#s6-dw0-in', lp, [{'y': DM_TOP - DM_ROW}, {'y': DM_TOP - DM_ROW}, {'y': -24}, {'y': -12}, {'y': 0}])
    sc.flash_negative('s6-neg', arrive[2] - 2, 2, z=60)
    sc.steps('#s6-dm', 63, [{'scale': DM_PUSH[f]} for f in range(63, 74)])
    ghost = ''.join(f'<div style="position:absolute;left:{x:.1f}px;top:{DM_ROW - 58 - BASEL["HN Medium"] * DM_SZ:.1f}px;'
                    f'font:{DM_SZ}px/1 \'HN Medium\';letter-spacing:{CAP_LS}em;color:#a9a6a0;white-space:nowrap">{t}</div>'
                    for t, x in zip(words, row(3)))
    sc.clip('s6-ghost', 72, 2, ghost, z=3, cam='s6-dm',
            inner_style=f'transform-origin:{DM_LEFT:.0f}px {DM_ROW - 60}px;transform:scale(1.12)')
    return sc


# ===================================================================== S7 jets (film f458-550)
def s7():
    sc = Scene('s7', 458, 542)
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
    # v17, the user: the jet under "military" (s7_fly, 62-66) is gone; the static fire before it runs on over it (its
    # shot has no cut through its 15 frames: 0.04 s + 12 frames ends at 0.54 s)
    clips = [('s7_apache', 31, 7, 0.04), ('s7_f16', 38, 6, 0.04), ('s7_ch53', 44, 6, 0.04), ('s7_tank', 50, 5, 0.04),
             ('s7_static', 55, 12, 0.04)]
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
        sc.each(f'#s7-rg{r_i}', f0, sc.n, lambda x, f0=f0: {'scale': 1.6 + max(0.0, x - f0) * 0.42,
                                                          'opacity': max(0.0, 0.85 - max(0.0, x - f0) / 22)})
    cap_line(sc, 's7-c', [62, 63], 92, gap=440)
    sc.flash_negative('s7-inv1', 76, 1)
    sc.flash_negative('s7-inv2', 79, 2)
    return sc


# ===================================================================== the user's VR video (new f533-748)
def svr():
    """"His name is Palmer Luckey. At 17, he decides every VR headset on the market sucks, so he builds his own in
    his parents' garage: Oculus Rift." The user's own palmer_vr_60fps_v6, untouched (tools/prep6.py cuts it to
    24 fps). Its sound is our voiceover with the pauses after "Luckey." and "sucks," cut short; the timeline cuts the
    same two pauses, so its first frame is VO 22.917 s, on new frame 533."""
    sc = Scene('svr', timeline.VR_START, timeline.S11_NEW)
    sc.video('svr-v', 'assets/clips/svr_user.mp4', 0, sc.n)
    return sc


SCENES = [s2, s3, s4, s5, s6, s7, svr]
