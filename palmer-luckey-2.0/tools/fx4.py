"""Baked graphics for the second 30 s (film f777-1497).

    python3 -I tools/fx4.py [decode ...]

decode   the pixel line of S12 ("THAT'S WHERE THE STORY / WAS SUPPOSED TO END."): the reference's caps (f907-921),
         rebuilt glyph by glyph on its own 21-row grid, and every step of the decode (scrambled lowercase that
         resolves left to right, on twos)
"""
import json, os, random, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B  # noqa: E402

IMG = os.path.join(B.ROOT, 'assets', 'img')
WORK = os.path.join(B.ROOT, '..', 'palmer-src', 'work2')

# ---------------------------------------------------------------- the pixel face
# The reference's decode line, sampled on its grid: caps are 21 units tall (44 px), strokes 3 units, most glyphs 11
# units wide. (rows from the cap line down; lowercase sits on rows 6-20, descenders reach row 26.)
U = 44 / 21.0                     # px per unit at the reference's size
GAP = 30                          # px between two full-width glyphs (H-E, O-O, R-E), nominal ink to ink
SPACE = 37                        # what a word space adds (word gap 65, the reference's double space 102)
# the face's own side bearings, read off the reference line's gaps (px, relative to H): T-H 24, E-R 26, A-T 20, E-. 30
RB = {'E': -2, 'L': -2, 'T': -4, 'A': -4}
LB = {'T': -4, '.': 4}
SS = 4                            # supersampling of the bake
INK = (241, 247, 241)             # the ink colour at the middle of a stem in the reference
FRINGE = 0.25                     # red sits this far up-left of green, blue as far down-right (px): measured


def G(*spec):
    """rows from (count, pattern) pairs"""
    rows = []
    for n, p in spec:
        rows += [p] * n
    return rows


CAPS = {
    'T': G((3, '###########'), (18, '....###....')),
    'H': G((8, '###.....###'), (3, '###########'), (10, '###.....###')),
    'E': G((3, '##########'), (5, '###.......'), (3, '#########.'), (7, '###.......'), (3, '##########')),
    'Y': G((6, '###.....###'), (1, '#####.#####'), (3, '..###.###..'), (1, '..#######..'), (10, '....###....')),
    'W': G((2, '###.........###'), (6, '###...###...###'), (1, '###.#######.###'), (5, '###.###.###.###'),
           (1, '#######.#######'), (6, '..###.....###..')),
    'R': G((2, '#########..'), (1, '###########'), (5, '###.....###'), (1, '###########'), (2, '#########..'),
           (1, '###.###....'), (1, '###.#####..'), (3, '###...###..'), (1, '###...#####'), (4, '###.....###')),
    'O': G((2, '..#######..'), (1, '###########'), (15, '###.....###'), (1, '###########'), (2, '..#######..')),
    'L': G((18, '###.......'), (3, '##########')),
    'A': G((4, '....###....'), (1, '..#######..'), (5, '..###.###..'), (1, '#####.#####'), (3, '###.....###'),
           (3, '###########'), (4, '###.....###')),
    '.': G((18, '...'), (3, '###')),
    # drawn to match (not in the reference line)
    'U': G((18, '###.....###'), (1, '###########'), (2, '..#######..')),
    'D': G((2, '#########..'), (1, '###########'), (15, '###.....###'), (1, '###########'), (2, '#########..')),
    'P': G((2, '#########..'), (1, '###########'), (5, '###.....###'), (1, '###########'), (2, '#########..'),
           (10, '###........')),
    'N': G((2, '###.....###'), (4, '#####...###'), (1, '#######.###'), (6, '###.###.###'), (1, '###.#######'),
           (4, '###...#####'), (3, '###.....###')),
    'S': G((2, '..#######..'), (1, '###########'), (2, '###.....###'), (2, '###........'), (1, '#####......'),
           (1, '..#####....'), (1, '..#######..'), (1, '....#####..'), (1, '....#######'), (3, '........###'),
           (3, '###.....###'), (1, '###########'), (2, '..#######..')),
    "'": G((7, '###'), (14, '...')),
}
# the scramble: the reference's own lowercase (f896-906), rows 0-26
LOW = {
    'i': G((3, '..###'), (3, '.....'), (2, '#####'), (13, '..###'), (6, '.....')),
    'z': G((6, '...........'), (3, '###########'), (1, '........###'), (2, '......###..'), (1, '....#####..'),
           (1, '....###....'), (1, '..#####....'), (2, '..###......'), (1, '###........'), (3, '###########'),
           (6, '...........')),
    'y': G((6, '...........'), (6, '###.....###'), (1, '#####.#####'), (3, '..###.###..'), (1, '..#######..'),
           (3, '....###....'), (1, '..#####....'), (3, '..###......'), (1, '#####......'), (2, '###........')),
    'h': G((6, '###........'), (2, '###.#####..'), (1, '###########'), (2, '#####...###'), (10, '###.....###'),
           (6, '...........')),
    'u': G((6, '...........'), (10, '###.....###'), (2, '###...#####'), (1, '###########'), (2, '..#####.###'),
           (6, '...........')),
    'x': G((6, '...........'), (2, '###.....###'), (1, '#####.#####'), (1, '..###.###..'), (1, '..#######..'),
           (3, '....###....'), (1, '..#######..'), (1, '..###.###..'), (1, '#####.#####'), (4, '###.....###'),
           (6, '...........')),
    'f': G((2, '....#####..'), (1, '..#########'), (2, '..###...###'), (1, '..###......'), (3, '#########..'),
           (12, '..###......'), (6, '...........')),
    's': G((6, '...........'), (2, '..#######..'), (1, '###########'), (1, '###.....###'), (1, '#####...###'),
           (1, '..###......'), (1, '..#######..'), (1, '....#####..'), (1, '....#######'), (1, '........###'),
           (2, '###.....###'), (1, '###########'), (2, '..#######..'), (6, '...........')),
    'w': G((6, '...............'), (2, '###.........###'), (4, '###...###...###'), (4, '###.###.###.###'),
           (1, '#######.#######'), (4, '..###.....###..'), (6, '...............')),
    't': G((2, '........'), (4, '..###...'), (3, '########'), (9, '..###...'), (1, '..######'), (2, '....####'),
           (6, '........')),
    'p': G((6, '...........'), (2, '###.#####..'), (1, '###########'), (2, '#####...###'), (7, '###.....###'),
           (1, '###########'), (2, '#########..'), (6, '###........')),
    'q': G((6, '...........'), (2, '..#####.###'), (1, '###########'), (2, '###...#####'), (7, '###.....###'),
           (1, '###########'), (2, '..#########'), (6, '........###')),
    'o': G((6, '...........'), (2, '..#######..'), (1, '###########'), (9, '###.....###'), (1, '###########'),
           (2, '..#######..'), (6, '...........')),
    'e': G((6, '...........'), (2, '..#######..'), (1, '###########'), (3, '###.....###'), (3, '###########'),
           (2, '###........'), (1, '###.....###'), (1, '###########'), (2, '..#######..'), (6, '...........')),
    'b': G((6, '###........'), (2, '###.#####..'), (1, '###########'), (2, '#####...###'), (7, '###.....###'),
           (1, '###########'), (2, '#########..'), (6, '...........')),
    'v': G((6, '...........'), (6, '###.....###'), (1, '#####.#####'), (3, '..###.###..'), (1, '..#######..'),
           (4, '....###....'), (6, '...........')),
    'm': G((6, '.................'), (2, '###.#####.#####..'), (1, '#################'), (2, '#####..#####..###'),
           (10, '###....###....###'), (6, '.................')),
    '/': G((4, '........###'), (1, '......#####'), (3, '......###..'), (1, '....#####..'), (3, '....###....'),
           (1, '..#####....'), (3, '..###......'), (1, '#####......'), (4, '###........'), (6, '...........')),
    ';': G((6, '...'), (3, '###'), (9, '...'), (4, '###'), (2, '##.'), (3, '...')),
}
SCR = 'izyhuxfswtpqoebvm/;'


def glyph(ch):
    rows = CAPS.get(ch) or LOW[ch]
    return np.array([[c == '#' for c in r] for r in rows], bool)


W_PX = {'E': 20, 'L': 20}          # the reference's E and L measure 20 px, not 10 units' 21


def gw(ch):
    """a glyph's ink width in px at the reference's size"""
    return W_PX.get(ch) or round(len((CAPS.get(ch) or LOW[ch])[0]) * U)


def line_layout(text):
    """[(char, x)] and the line's width, ink to ink (the reference's own gaps)"""
    out, x, prev = [], 0, None
    for ch in text:
        if ch == ' ':
            x += SPACE
            continue
        if prev is not None:
            x += GAP + RB.get(prev, 0) + LB.get(ch, 0)
        out.append((ch, x))
        x += gw(ch)
        prev = ch
    return out, x


def draw_line(text, pad=12):
    """the line as an RGBA strip: the unit grid filled at 44/21 px per unit (4x supersampled), with the reference's
    softness and its quarter-pixel colour fringe (red up-left, blue down-right)"""
    lay, w = line_layout(text)
    h = round(27 * U)
    a = np.zeros(((h + 2 * pad) * SS, (w + 2 * pad) * SS), np.float32)
    for ch, x in lay:
        g = glyph(ch)
        gh, gwu = g.shape
        ww = gw(ch) * SS
        hh = round(gh * U * SS)
        ys = np.minimum((np.arange(hh) / (U * SS)).astype(int), gh - 1)
        xs = np.minimum((np.arange(ww) / (ww / gwu)).astype(int), gwu - 1)
        cell = g[ys][:, xs].astype(np.float32)
        y0, x0 = pad * SS, (pad + x) * SS
        a[y0:y0 + hh, x0:x0 + ww] = np.maximum(a[y0:y0 + hh, x0:x0 + ww], cell)
    m = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.62 * SS))
    m = np.array(m).astype(np.float32) / 255.0
    d = max(1, round(FRINGE * SS))
    chans = [np.roll(np.roll(m, -d, 0), -d, 1), m, np.roll(np.roll(m, d, 0), d, 1)]
    small = [np.array(Image.fromarray((c * 255).astype(np.uint8)).resize((w + 2 * pad, h + 2 * pad), Image.BOX))
             .astype(np.float32) / 255.0 for c in chans]
    al = np.maximum(np.maximum(small[0], small[1]), small[2])
    rgb = np.stack(small, -1) * np.array(INK, np.float32) / np.maximum(al[..., None], 1e-4)
    out = np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA'), pad, w


# ---------------------------------------------------------------- S12 decode
DECODE_LINES = ["THAT'S WHERE THE STORY", 'WAS SUPPOSED TO END.']
# the reference's decode (f889-907), as read frame by frame: frames after the square appears, the bar's left and
# right ends (fractions of its span), how much of the line is resolved, how far the scramble reaches (fractions of
# the letters). Each step holds until the next (graphics on twos); at 18 the bar is gone and the line is final.
REF_STEPS = [(0, 0, .051, 0, 0), (2, 0, .257, 0, 0), (3, 0, .723, 0, 0), (5, .02, .89, 0, 0),
             (7, .121, .961, 0, .15), (9, .538, .992, .15, .45), (11, .829, 1, .2, .8), (13, .934, 1, .5, .95),
             (15, .981, 1, .7, 1), (16, .999, 1, .85, 1)]
REF_END = 18
BAR_PAD = (25, 61)                # the bar's span runs from 25 px before the line to 61 px after it
BAR_Y = (-3, 48)                  # its core, from the cap line (51 px tall on 44 px caps)
# the bar is a window onto this gradient, fixed across its span (fraction -> rgb), sampled from the reference
BAR_GRAD = [(0, (50, 136, 210)), (.028, (58, 134, 210)), (.068, (86, 132, 210)), (.109, (112, 129, 211)),
            (.149, (130, 123, 209)), (.189, (158, 116, 205)), (.229, (180, 113, 203)), (.269, (194, 110, 197)),
            (.310, (204, 108, 192)), (.350, (213, 103, 187)), (.390, (223, 100, 184)), (.430, (228, 96, 179)),
            (.470, (232, 93, 174)), (.511, (237, 92, 171)), (.551, (239, 100, 169)), (.591, (238, 111, 166)),
            (.631, (240, 122, 165)), (.671, (241, 130, 160)), (.712, (241, 138, 150)), (.752, (244, 146, 144)),
            (.792, (246, 158, 135)), (.832, (247, 165, 119)), (.872, (248, 168, 99)), (.913, (248, 170, 78)),
            (.953, (248, 172, 55)), (.993, (248, 176, 36))]


def scrambled(text, res, scr, rng):
    """the first `res` letters as they are, lowercase noise up to letter `scr`, nothing after"""
    out, k = '', 0
    for ch in text:
        if ch == ' ':
            out += ' '
            continue
        if k < res:
            out += ch
        elif k < scr:
            out += rng.choice(SCR)
        k += 1
    return out.rstrip()


def dim_tail(im, text, pad, n=2, k=0.62):
    """the last n letters of a step (the ones beside the bar) at k of full strength: they are still coming in"""
    lay, _ = line_layout(text)
    if len(lay) <= n:
        return im
    a = np.array(im).astype(np.float32)
    x0 = lay[-n][1] + pad - 6
    a[:, x0:, 3] *= k
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


# line 2: the same ten steps, a little slower than the reference, resolved on the voice's "end." (v15: in v14 the
# pause cut after "end." took the scene's last 8 frames, and with them the resolved "TO END.": 27 frames was too long)
LINE_OFFS = ([s[0] for s in REF_STEPS], [0, 2, 4, 6, 9, 11, 13, 16, 18, 19])
LINE_END = (REF_END, 21)


def decode():
    """every step of both lines, as strips; the schedule and layout go to work2/s12_decode.json. The first line runs
    at the reference's own speed, the second (longer to say) at two thirds of it, still in held steps."""
    meta = {'lines': [], 'pad': None, 'bar_pad': BAR_PAD, 'bar_y': BAR_Y, 'grad': BAR_GRAD}
    for li, text in enumerate(DECODE_LINES):
        n = len(text.replace(' ', ''))
        _, w = line_layout(text)
        rng = random.Random(41 + li)
        steps = []
        for (off, bl, br, res, scr), o in zip(REF_STEPS, LINE_OFFS[li]):
            r_, s_ = round(res * n), max(round(res * n), round(scr * n))
            st = {'off': o, 'left': bl, 'right': br, 'img': None}
            if s_ > 0:
                t = scrambled(text, r_, s_, rng)
                im, pad, _ = draw_line(t)
                if s_ < n or r_ < n - 3:
                    im = dim_tail(im, t, pad)
                st['img'] = f's12_dec_{li}_{o:02d}.png'
                st['text'] = t
                st['w'], st['h'] = im.size
                im.save(os.path.join(IMG, st['img']))
            steps.append(st)
        im, pad, _ = draw_line(text)
        name = f's12_dec_{li}_final.png'
        im.save(os.path.join(IMG, name))
        meta['pad'] = pad
        meta['lines'].append({'text': text, 'w': w, 'end': LINE_END[li], 'steps': steps, 'final': name,
                              'fw': im.size[0], 'fh': im.size[1]})
        print('decode line', li, repr(text), 'width', w, [(s['off'], s.get('text')) for s in steps])
    json.dump(meta, open(os.path.join(WORK, 's12_decode.json'), 'w'), indent=1)


if __name__ == '__main__':
    what = sys.argv[1:] or ['decode']
    if 'decode' in what:
        decode()
