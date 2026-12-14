"""Write index.html and compositions/s*.html for the 30 s Palmer Luckey edit (GTA 6 leak reel style).

Every time is a frame at 24 fps. A scene's elements use frames local to the scene. Hosts and clips start a quarter
of a frame early, so every rendered frame samples inside the window, and a video's clip frame k is sampled at
k + 0.5.

Type is measured from the reference reel (Helvetica Neue Medium throughout, tracked tight):
    captions      78 px, -0.06 em, baseline y 568, a centred line with wide gaps (x 240-1680)
    label box     90 px in a black box, padding 12/30
    lockup        78 px small words + 160 px big word, vertically centred on y 540
    hero words    -0.068 em; "first" 470 px, "4.7 billion" 450 px, "the Multibillion" 273 px
    colour        #F7F8F3 (measured 247, 248, 243)

    python3 -I tools/build.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
FPS = 24
W, H = 1920, 1080
TOTAL = 777                      # 32.375 s
BLACK, PAPER, YELLOW, CYAN = '#08090B', '#F0EFEB', '#EDCA17', '#1794C6'
INK = '#F7F8F3'
WORDS = json.load(open(os.path.join(HERE, 'words.json')))

CAP_SIZE, CAP_LS, CAP_BASE = 78, -0.06, 568
HERO_LS = -0.068
# baseline below the top of a line-height:1 box, in em (measured in Chromium)
BASEL = {'HN Medium': 0.76, 'HN Bold': 0.75, 'HN Heavy': 0.76, 'HN Black': 0.77, 'Coolvetica': 1.10}
FONT_FILES = {'HN Medium': 'HelveticaNeue-Medium.otf', 'HN Bold': 'HelveticaNeue-Bold.otf',
              'HN Heavy': 'HelveticaNeue-Heavy.otf', 'HN Black': 'HelveticaNeue-Black.otf',
              'Coolvetica': 'Coolvetica-HvComp.otf'}

# hero words: name -> (text, x of the box, baseline, size, family, tracking em, pixel block of the first frame)
HEROES = {
    'pentagon': ('Pentagon', 110, 450, 290, 'HN Medium', HERO_LS, 22),
    'beach': ('beach', 1830 - 929, 300, 360, 'HN Medium', HERO_LS, 22),
}


def wf(i):
    """frame (rounded) of word i's start, from the forced alignment"""
    return round(WORDS[i]['start'] * FPS)


def word(i):
    return WORDS[i]['w'].strip(',.?!')


def T(f):
    return f'{f / FPS:.5f}'


def S(f):
    return f'{(f - 0.25) / FPS:.5f}'


def D(n):
    return f'{n / FPS:.5f}'


_FONTS = {}


def pil_font(fam, size):
    from PIL import ImageFont
    k = (fam, size)
    if k not in _FONTS:
        _FONTS[k] = ImageFont.truetype(os.path.join(ROOT, 'assets', 'fonts', FONT_FILES[fam]), size)
    return _FONTS[k]


def tw(txt, size, fam='HN Medium', ls=CAP_LS):
    """visual width of a line set with letter-spacing (Chrome adds it after every glyph; the last one is empty)"""
    return pil_font(fam, size).getlength(txt) + (len(txt) - 1) * ls * size


FONTS = """
@font-face{font-family:'HN Medium';src:url('assets/fonts/HelveticaNeue-Medium.otf') format('opentype');font-display:block}
@font-face{font-family:'HN Bold';src:url('assets/fonts/HelveticaNeue-Bold.otf') format('opentype');font-display:block}
@font-face{font-family:'HN Heavy';src:url('assets/fonts/HelveticaNeue-Heavy.otf') format('opentype');font-display:block}
@font-face{font-family:'HN Black';src:url('assets/fonts/HelveticaNeue-Black.otf') format('opentype');font-display:block}
@font-face{font-family:'Coolvetica';src:url('assets/fonts/Coolvetica-HvComp.otf') format('opentype');font-display:block}
@font-face{font-family:'Instrument Serif';src:url('assets/fonts/InstrumentSerif-Regular.ttf') format('truetype');font-display:block}
"""


class Scene:
    def __init__(self, sid, f0, f1, ground=BLACK):
        self.sid, self.f0, self.f1, self.n = sid, f0, f1, f1 - f0
        self.els, self.css, self.js = [], [], []
        self.ground = ground
        self.cam_children = {}

    def lw(self, i, lead=2):
        """local frame a word's caption appears: `lead` frames before it is said"""
        return max(0, wf(i) - self.f0 - lead)

    # ---- elements (lf = frame local to the scene, n = frames shown)
    def clip(self, eid, lf, n, inner, style='', z=1, cls='', inner_style='', cam=None, attrs=''):
        """A timed box (full frame by default) with an inner wrapper #<eid>-in that GSAP may move."""
        html = (f'<div id="{eid}" class="clip {cls}" data-start="{S(lf)}" data-duration="{D(n)}" {attrs} '
                f'style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;z-index:{z};{style}">'
                f'<div id="{eid}-in" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;{inner_style}">'
                f'{inner}</div></div>')
        if cam:
            self.cam_children.setdefault(cam, []).append(html)
        else:
            self.els.append(html)

    def video(self, eid, src, lf, n, media_start=0.0, z=1, cam=None, rate=1.0, fit='cover', box=None,
              extra=''):
        """A muted video clip, optionally inside a camera wrapper (an untimed div GSAP moves)."""
        x, y, w, h = box or (0, 0, W, H)
        r = f'data-playback-rate="{rate}" ' if rate != 1.0 else ''
        v = (f'<video id="{eid}" class="clip" src="{src}" data-start="{S(lf)}" data-duration="{D(n)}" '
             f'data-media-start="{media_start:.5f}" {r}data-hf-media-start-basis="local" muted playsinline '
             f'style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;object-fit:{fit};'
             f'z-index:{z};{extra}"></video>')
        if cam:
            self.cam_children.setdefault(cam, []).append(v)
        else:
            self.els.append(v)

    def camera(self, cid, z=1, origin='50% 50%', style='', cam=None):
        """Open a camera wrapper: videos and layers added with cam=cid go inside it, in order."""
        self.cam_children.setdefault(cid, [])
        if cam:
            self.cam_children.setdefault(cam, []).append(('CAM', cid, z, origin, style))
        else:
            self.els.append(('CAM', cid, z, origin, style))

    def in_cam(self, cid, html):
        self.cam_children.setdefault(cid, []).append(html)

    def text(self, eid, lf, n, txt, x, y=None, size=CAP_SIZE, font='HN Medium', color=INK, z=5, anchor='left',
             ls=CAP_LS, style='', inner_style='', box=None, base=None, cam=None):
        """A text clip. x = the text box's left (or centre, anchor='center'); y = its top, or base = baseline."""
        if base is not None:
            y = base - BASEL[font] * size
        lsv = f'{ls}em' if isinstance(ls, (int, float)) else ls
        tx = f'left:{x}px' if anchor == 'left' else f'left:{x}px;transform:translateX(-50%)'
        b = ''
        if box:
            b = f'background:{box[0]};color:{box[1]};padding:{box[2]}px {box[2] + 4}px;'
        self.clip(eid, lf, n,
                  f'<div id="{eid}-t" style="position:absolute;{tx};top:{y:.1f}px;font-family:\'{font}\';'
                  f'font-size:{size}px;line-height:1;letter-spacing:{lsv};color:{color};white-space:nowrap;'
                  f'{b}{style}">{txt}</div>', z=z, inner_style=inner_style, cam=cam)

    def img(self, eid, src, lf, n, x=0, y=0, w=None, h=None, z=5, style='', inner_style='', cam=None):
        sz = (f'width:{w}px;' if w else '') + (f'height:{h}px;' if h else '')
        self.clip(eid, lf, n, f'<img src="{src}" style="position:absolute;left:{x}px;top:{y}px;{sz}{style}">',
                  z=z, inner_style=inner_style, cam=cam, attrs='data-layout-allow-occlusion')

    def solid(self, eid, lf, n, color, z=50, style=''):
        self.clip(eid, lf, n, '', style=f'background:{color};{style}', z=z, attrs='data-layout-allow-occlusion')

    def flash_negative(self, eid, lf, n=1, z=90):
        """A negative frame: a white layer in difference blend inverts everything under it."""
        self.clip(eid, lf, n, '', style='background:#fff;mix-blend-mode:difference', z=z,
                  attrs='data-layout-allow-occlusion')

    def flash_high(self, eid, lf, n=1, z=90, color='#d9d9d6'):
        """A high-key frame: a light layer in screen blend lifts the blacks and washes out the colour."""
        self.clip(eid, lf, n, '', style=f'background:{color};mix-blend-mode:screen', z=z,
                  attrs='data-layout-allow-occlusion')

    def flash_dodge(self, eid, lf, n=1, z=90, color='#ffffff'):
        """The reference's high-key frame (f120): black stays near black, the picture and type blow out toward white
        (white in overlay doubles the darks and clips everything above mid-grey)."""
        self.clip(eid, lf, n, '', style=f'background:{color};mix-blend-mode:overlay', z=z,
                  attrs='data-layout-allow-occlusion')

    def flash_grey(self, eid, lf, n=1, z=90):
        """A desaturated frame: a grey layer in color blend keeps the luma and drops the hue."""
        self.clip(eid, lf, n, '', style='background:#808080;mix-blend-mode:saturation', z=z,
                  attrs='data-layout-allow-occlusion')

    # ---- timeline
    def set(self, sel, lf, props):
        self.js.append(f'tl.set({json.dumps(sel)}, {json.dumps(props)}, {T(lf)});')

    def tween(self, sel, lf, n, frm, to, ease='expo.out'):
        to = dict(to, duration=n / FPS, ease=ease)
        self.js.append(f'tl.fromTo({json.dumps(sel)}, {json.dumps(frm)}, {json.dumps(to)}, {T(lf)});')

    def steps(self, sel, lf, vals, every=1):
        """Hold-and-snap keys (graphics on twos when every=2): vals = [props, props, ...] one per step."""
        for k, p in enumerate(vals):
            self.set(sel, lf + k * every, p)

    # ---- output
    def _render(self, items):
        out = []
        for e in items:
            if isinstance(e, tuple) and e[0] == 'CAM':
                _, cid, z, origin, style = e
                kids = self._render(self.cam_children.get(cid, []))
                out.append(f'<div id="{cid}" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;'
                           f'z-index:{z};transform-origin:{origin};{style}">{"".join(kids)}</div>')
            else:
                out.append(e)
        return out

    def html(self):
        body = self._render(self.els)
        return f"""<template>
<style>
{FONTS}
#root{{position:absolute;inset:0;overflow:hidden;background:{self.ground}}}
#root *{{box-sizing:border-box}}
{''.join(self.css)}
</style>
<div id="root" data-composition-id="{self.sid}" data-width="{W}" data-height="{H}">
{chr(10).join(body)}
</div>
<script>
const tl = gsap.timeline({{paused: true}});
{chr(10).join(self.js)}
window.__timelines = window.__timelines || {{}};
window.__timelines["{self.sid}"] = tl;
</script>
</template>
"""


# ===================================================================== shared type devices
def cap_positions(idx, span=(240, 1680), gaps=(110, 340), size=CAP_SIZE, ls=CAP_LS, fam='HN Medium', x0=None,
                  gap=None, texts=None):
    """The reference's spread line: words laid out once across the frame with wide gaps, centred on the span
    (or starting at x0). Returns [(text, x, width)]."""
    txts = texts or [word(i) for i in idx]
    ws = [tw(t, size, fam, ls) for t in txts]
    if gap is None:
        g = (span[1] - span[0] - sum(ws)) / max(1, len(ws) - 1)
        g = min(max(g, gaps[0]), gaps[1])
    else:
        g = gap
    total = sum(ws) + g * (len(ws) - 1)
    x = x0 if x0 is not None else (span[0] + span[1]) / 2 - total / 2
    out = []
    for t, w in zip(txts, ws):
        out.append((t, round(x), w))
        x += w + g
    return out


def cap_line(sc, prefix, idx, until, base=CAP_BASE, size=CAP_SIZE, ls=CAP_LS, fam='HN Medium', color=INK, z=20,
             lead=2, starts=None, cam=None, **kw):
    """Append a spread line word by word, each `lead` frames before it is said; all clear at `until`."""
    pos = cap_positions(idx, size=size, ls=ls, fam=fam, **kw)
    out = {}
    for k, (i, (t, x, w)) in enumerate(zip(idx, pos)):
        lf = starts[k] if starts else sc.lw(i, lead)
        if lf < until:
            sc.text(f'{prefix}{k}', lf, until - lf, t, x, base=base, size=size, font=fam, ls=ls, color=color, z=z,
                    cam=cam)
        out[i] = (x, w, lf)
    return out


def label(sc, eid, lf, n, txt, x, base, size=90, bg=BLACK, fg=INK, z=40, ls=-0.05, caret=False):
    """The black label box ("sold"): 90 px text, the box hugging the line."""
    top = base - BASEL['HN Medium'] * size - 12
    w = tw(txt, size, 'HN Medium', ls)
    car = (f'<div style="position:absolute;left:{x + w + 60 + 14:.0f}px;top:{top + 10:.0f}px;width:7px;'
           f'height:{size - 8}px;background:{fg if bg == BLACK else bg}"></div>') if caret else ''
    sc.clip(eid, lf, n,
            f'<div style="position:absolute;left:{x}px;top:{top:.0f}px;padding:12px 30px 0 30px;background:{bg};'
            f'color:{fg};font:{size}px/1 \'HN Medium\';letter-spacing:{ls}em;white-space:nowrap">{txt}</div>{car}',
            z=z)
    return x + w + 60


# the reference lockup pulling back 14 % (f70-79): scale, and the local gap between the small and big words
LOCK_SCALE = (1.0, 0.965, 0.933, 0.915, 0.898, 0.885, 0.876, 0.873, 0.872, 0.871)
LOCK_GAP = (149, 148, 147, 147, 147, 120, 85, 63, 48, 39)


def lockup(sc, eid, lf, n, left, big, right='', cy=540, s_size=CAP_SIZE, b_size=160, color=INK, z=55,
           animate=True, colors=None):
    """small BIG small, vertically centred on cy, the whole group centred on x 960."""
    wl = tw(left, s_size) if left else 0
    wr = tw(right, s_size) if right else 0
    wb = tw(big, b_size, ls=-0.05)
    g = LOCK_GAP[0]
    total = wb + (wl + g if left else 0) + (wr + g if right else 0)
    x = 960 - total / 2
    xl = x
    xb = x + (wl + g if left else 0)
    xr = xb + wb + g
    bb = cy + 0.355 * b_size
    sb = cy + 0.26 * s_size
    ox = xb + wb / 2

    def span(cls, t, xx, size, base, ls):
        return (f'<div class="{cls}" style="position:absolute;left:{xx:.1f}px;top:{base - 0.76 * size:.1f}px;'
                f'font:{size}px/1 \'HN Medium\';letter-spacing:{ls}em;color:{color};white-space:nowrap">{t}</div>')
    inner = (span(f'{eid}-l', left, xl, s_size, sb, CAP_LS) if left else '') + span(f'{eid}-b', big, xb, b_size, bb,
                                                                                     -0.05)
    inner += span(f'{eid}-r', right, xr, s_size, sb, CAP_LS) if right else ''
    sc.clip(eid, lf, n, inner, z=z, inner_style=f'transform-origin:{ox:.0f}px {cy}px')
    if animate:
        for k in range(len(LOCK_SCALE)):
            if k >= n:
                break
            sc.set(f'#{eid}-in', lf + k, {'scale': LOCK_SCALE[k]})
            d = LOCK_GAP[0] - LOCK_GAP[k]
            if left:
                sc.set(f'#{eid} .{eid}-l', lf + k, {'x': d})
            if right:
                sc.set(f'#{eid} .{eid}-r', lf + k, {'x': -d})


def lockup_final(sc, eid, lf, n, left, big, right='', color=INK, z=61, cy=540):
    """the lockup as it rests after the pull-back (for the strobe frames)"""
    lockup(sc, eid, lf, n, left, big, right, color=color, z=z, cy=cy, animate=False)
    k = len(LOCK_SCALE) - 1
    sc.set(f'#{eid}-in', lf, {'scale': LOCK_SCALE[k]})
    d = LOCK_GAP[0] - LOCK_GAP[k]
    if left:
        sc.set(f'#{eid} .{eid}-l', lf, {'x': d})
    if right:
        sc.set(f'#{eid} .{eid}-r', lf, {'x': -d})


def selbox(sc, eid, lf, n, x, y, w, h, z=42, hs=16, stroke=2, color='#ffffff', poly=None, cam=None):
    """A selection box: a thin outline with square handles at the corners (or a polygon's corners)."""
    pts = poly or [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    d = ' '.join(f'{px:.0f},{py:.0f}' for px, py in pts)
    inner = (f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0;overflow:visible">'
             f'<polygon points="{d}" fill="none" stroke="{color}" stroke-width="{stroke}"/></svg>')
    for px, py in pts:
        inner += (f'<div style="position:absolute;left:{px - hs / 2:.0f}px;top:{py - hs / 2:.0f}px;width:{hs}px;'
                  f'height:{hs}px;background:{color}"></div>')
    sc.clip(eid, lf, n, inner, z=z, cam=cam)


def hero(sc, eid, lf, n, name, z=20, origin='50% 100%', color=INK, extra='', cam=None):
    """A hero word from HEROES, as live text at its measured place; #<eid>-t is the word."""
    txt, x, base, size, fam, ls, _ = HEROES[name]
    sc.text(eid, lf, n, txt, x, base=base, size=size, font=fam, ls=ls, color=color, z=z,
            style=f'transform-origin:{origin};{extra}', cam=cam)


def hero_pixel(sc, eid, lf, name, n=1, z=20, cam=None):
    """the word's first frame: its pixel-mosaic version (tools/fx2.py)"""
    sc.img(eid, f'assets/img/px_{name}.png', lf, n, z=z, cam=cam)


# ===================================================================== S1 hook (f0-74)
def line_a():
    """S2's first spread line, "and he walks into the": S1's strobe ends on its first word, in place."""
    return cap_positions([9, 10, 11, 12, 13])


def s1():
    sc = Scene('s1', 0, 75)
    lay = json.load(open(os.path.join(ROOT, '..', 'palmer-src', 'work2', 's1_layout.json')))
    hx, hy, hw, hh = lay['img']
    sx, sy, sw, sh = lay['sil']
    hero_img = (f'<img id="{{id}}" src="assets/img/s1_hero.png" style="position:absolute;left:{hx}px;top:{hy}px;'
                f'width:{hw}px;height:{hh}px;transform-origin:50% 50%">')
    # f0-11 the mosaic resolving (baked), then the clean shot
    sc.video('s1-mos', 'assets/clips/s1_mosaic.mp4', 0, 12)
    sc.camera('s1-cam', z=2)
    sc.video('s1-a', 'assets/clips/s1_a.mp4', 12, 28, media_start=12 / FPS, cam='s1-cam')
    # DANGEROUS between the plate and the cut-out
    sc.in_cam('s1-cam', f'<div id="s1-hero" class="clip" data-start="{S(26)}" data-duration="{D(14)}" '
                        f'style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;z-index:2">'
                        + hero_img.replace('{id}', 's1-hero-t') + '</div>')
    sc.in_cam('s1-cam', f'<video id="s1-subj" class="clip" src="assets/cut/s1_a_subj.webm" '
                        f'data-start="{S(25)}" data-duration="{D(15)}" data-media-start="{25 / FPS:.5f}" '
                        f'data-hf-media-start-basis="local" muted '
                        f'playsinline style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;z-index:3">'
                        f'</video>')
    # stretch-on-entry: f25 the pixel silhouette, f26-29 2x tall (held), f30-31 1.25, f32 on 1.0
    sc.img('s1-silA', 'assets/img/s1_sil_dangerous.png', 25, 1, x=sx, y=sy, w=sw, z=2)
    sc.steps('#s1-hero-t', 26, [{'scaleY': 2.1}, {'scaleY': 2.1}, {'scaleY': 2.1}, {'scaleY': 2.1},
                                {'scaleY': 1.25}, {'scaleY': 1.25}, {'scaleY': 1.0}])
    # the hook words as the reference's "grand / theft / auto": chunky pixel letters about 230 px tall, a 3-line stack
    # on the right half (Palmer's face holds the left). "this" drops in from the top edge (black on the inverted
    # frame f2, then white, settling with no bounce), "is" enters from the right edge, "the" is appended, "most"
    # rises from below oversized and settles; the stack shrinks on f20, f22, f24 between the silhouette frames
    from PIL import Image
    sz = {wd: Image.open(os.path.join(ROOT, 'assets', 'img', f's1_pw_{wd}.png')).size
          for wd in ('this', 'is', 'the', 'most')}
    cx, gap, lead = 1455, 40, 12
    y1 = 70
    y2 = y1 + sz['this'][1] + lead
    y3 = y2 + sz['is'][1] + lead
    w2 = sz['is'][0] + gap + sz['the'][0]
    pos = {'this': (cx - sz['this'][0] // 2, y1), 'is': (cx - w2 // 2, y2),
           'the': (cx - w2 // 2 + sz['is'][0] + gap, y2), 'most': (cx - sz['most'][0] // 2, y3)}
    oy = (y1 + y3 + sz['most'][1]) // 2
    stack = [('s1-w1', 'this', 3), ('s1-w2', 'is', 10), ('s1-w3', 'the', 13), ('s1-w4', 'most', 15)]
    for eid, wd, lf in stack:
        x, y = pos[wd]
        sc.img(eid, f'assets/img/s1_pw_{wd}.png', lf, 25 - lf, x=x, y=y, z=10, inner_style=f'transform-origin:{cx}px {oy}px')
    sc.img('s1-w1k', 'assets/img/s1_pw_this_k.png', 2, 1, x=pos['this'][0], y=y1 - 150, z=11)
    sc.steps('#s1-w1-in', 3, [{'y': -60}, {'y': -20}, {'y': -6}, {'y': 0}])
    sc.steps('#s1-w2-in', 10, [{'x': 640}, {'x': 210}, {'x': 50}, {'x': 0}])
    sc.steps('#s1-w4-in', 15, [{'y': 430, 'scale': 1.6}, {'y': 190, 'scale': 1.3}, {'y': 50, 'scale': 1.08},
                               {'y': 0, 'scale': 1.0}])
    allw = ['#s1-w1-in', '#s1-w2-in', '#s1-w3-in', '#s1-w4-in']
    sc.set(allw, 20, {'scale': 0.78})
    sc.set(allw, 22, {'scale': 0.56})
    sc.set(allw, 24, {'scale': 0.38})
    sc.set(allw, 21, {'opacity': 0})
    sc.set(allw, 22, {'opacity': 1})
    sc.set(allw, 23, {'opacity': 0})
    sc.set(allw, 24, {'opacity': 1})
    # glitch blocks (1-bit copies of the picture) on f12, f14, f15-16
    sc.img('s1-g1', 'assets/img/s1_glitch_a.png', 12, 1, x=1430, y=70, z=12)
    sc.img('s1-g2', 'assets/img/s1_glitch_b.png', 14, 1, x=300, y=760, z=12)
    sc.img('s1-g3', 'assets/img/s1_glitch_c.png', 15, 2, x=1340, y=520, z=12)
    # f21, f23: the white silhouette over everything (the stack shows on f20, f22, f24)
    for f in (21, 23):
        sc.img(f's1-sil{f}', 'assets/img/s1_sil_dangerous.png', f, 1, x=sx, y=sy, w=sw, z=15)
    # "man": the label box lands left of the word (f38, like "sold"); glitch slice f37, square greyscale card f39,
    # greyscale f40, white f41, alone on black f42-43, flying away f44-45
    # the label sits where it will stay for the whole beat (the reference's "sold" never moves): left of the line
    # "in Silicon Valley", which is set like a found headline
    hl_base, hs = 610, 150
    w_in, w_sv = tw('in', hs, ls=HERO_LS), tw('Silicon Valley', hs, ls=HERO_LS)
    w_lab = tw('man', 90, ls=-0.05) + 60
    x0 = round(960 - (w_lab + 34 + w_in + 40 + w_sv) / 2)
    lab_x, lab_base = x0, hl_base - 18
    sc.clip('s1-slice', 37, 1,
            f'<div style="position:absolute;left:{lab_x - 30}px;top:{lab_base - 92}px;width:820px;height:70px;'
            f'background:#000"></div>'
            f'<div style="position:absolute;left:{lab_x + 210}px;top:{lab_base - 78}px;width:460px;height:42px;'
            f'background:#8b8f92"></div>'
            f'<div style="position:absolute;left:{lab_x + 130}px;top:{lab_base - 90}px;font:66px/1 \'HN Medium\';'
            f'color:#fff;transform:scaleX(1.7);transform-origin:0 0">man</div>', z=30)
    label(sc, 's1-lab', 38, 1, 'man', lab_x, lab_base, z=30)
    sc.img('s1-card', 'assets/img/s1_card_f39.png', 39, 1, x=520, y=150, z=40)
    label(sc, 's1-labw', 39, 2, 'man', lab_x, lab_base, bg=INK, fg='#0b0c0e', z=45)
    sc.img('s1-grey', 'assets/img/s1_grey_f40.jpg', 40, 1, z=40)
    sc.img('s1-white', 'assets/img/s1_white_f41.jpg', 41, 1, z=40)
    sc.text('s1-labk', 41, 1, 'man', lab_x + 30, base=lab_base, size=90, ls=-0.05, color='#0b0c0e', z=45)
    sc.solid('s1-blk', 42, 4, BLACK, z=35)
    sc.clip('s1-fly', 42, 4, hero_img.replace('{id}', 's1-fly-t'), z=41)
    sc.steps('#s1-fly-t', 42, [{'scale': 1.0}, {'scale': 0.93, 'rotation': -1, 'x': 12, 'y': -6},
                               {'scale': 0.46, 'rotation': -9, 'x': 160, 'y': -70},
                               {'scale': 0.1, 'rotation': -18, 'x': 280, 'y': -110}])
    label(sc, 's1-labb', 42, 4, 'man', lab_x, lab_base, z=45)
    # f46-62: the arms-crossed shot, held still; the label stays, "in" (already up on the black frames) and
    # "Silicon Valley" beside it, and the highlight sweeps across "Silicon Valley"
    sc.video('s1-b', 'assets/clips/s1_b.mp4', 46, 17, media_start=0.10, z=3)
    label(sc, 's1-man2', 46, 17, 'man', x0, hl_base - 18, z=30)
    x_in = x0 + w_lab + 34
    x_sv = x_in + w_in + 40
    sc.text('s1-in', wf(6) - 2, 63 - (wf(6) - 2), 'in', round(x_in), base=hl_base, size=hs, ls=HERO_LS, z=46)
    sc.text('s1-sv', wf(7) - 2, 63 - (wf(7) - 2), 'Silicon Valley', round(x_sv), base=hl_base, size=hs, ls=HERO_LS,
            z=30)
    hl_w = round(w_sv + 36)
    sc.clip('s1-hl', wf(7), 63 - wf(7),
            f'<div id="s1-hl-b" style="position:absolute;left:{round(x_sv) - 18}px;top:{hl_base - 128}px;'
            f'width:{hl_w}px;height:{168}px;background:#fff;transform-origin:0 50%"></div>',
            z=31, style='mix-blend-mode:difference')
    sc.steps('#s1-hl-b', wf(7), [{'scaleX': v} for v in (0.09, 0.22, 0.35, 0.48, 0.6, 0.71, 0.81, 0.9, 0.96, 1.0)])
    # f63-70: black, the lockup pulling back 14 % while the small words close in; f71-74 strobe carrying the
    # change to "and", which sits where S2's line puts it
    sc.solid('s1-blk2', 63, 12, BLACK, z=50)
    lockup(sc, 's1-lock', 63, 8, 'man in', 'Silicon Valley')
    sc.solid('s1-st1', 71, 1, PAPER, z=60)
    sc.solid('s1-st3', 73, 1, PAPER, z=60)
    lockup_final(sc, 's1-lockk', 71, 1, 'man in', 'Silicon Valley', color='#0b0c0e')
    lockup_final(sc, 's1-lockw', 72, 1, 'man in', 'Silicon Valley')
    t, x, _ = line_a()[0]
    sc.text('s1-and-k', 73, 1, t, x, base=CAP_BASE, color='#0b0c0e', z=62)
    sc.text('s1-and-w', 74, 1, t, x, base=CAP_BASE, z=62)
    return sc


def index(scenes, audio=''):
    hosts = []
    for i, sc in enumerate(scenes):
        hosts.append(f'<div id="{sc.sid}" data-composition-id="{sc.sid}" '
                     f'data-composition-src="compositions/{sc.sid}.html" data-start="{S(sc.f0)}" '
                     f'data-duration="{D(sc.n)}" data-track-index="0" data-track-kind="graphics" '
                     f'data-width="{W}" data-height="{H}"></div>')
    total = max(sc.f1 for sc in scenes)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:{BLACK}}}
#root{{position:relative;width:100%;height:100%;background:{BLACK}}}
</style>
</head>
<body>
<!-- Palmer Luckey, the first 30 s, in the GTA 6 leak reel's style. Written by tools/build.py. -->
<div id="root" data-composition-id="main" data-start="0" data-duration="{D(total)}" data-width="{W}"
     data-height="{H}" data-fps="{FPS}">
{chr(10).join(hosts)}
<audio id="vo" src="assets/audio/vo.wav" data-start="0" data-duration="{D(total)}" data-volume="1"
       data-track-index="1"></audio>
<audio id="music" src="assets/audio/music.wav" data-start="0" data-duration="{D(total)}" data-volume="1"
       data-track-index="2"></audio>
<audio id="sfx" src="assets/audio/sfx.wav" data-start="0" data-duration="{D(total)}" data-volume="1"
       data-track-index="3"></audio>
{audio}
</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
"""


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    import scenes2
    scenes = [s1] + scenes2.SCENES
    only = [a for a in sys.argv[1:]]
    os.makedirs(os.path.join(ROOT, 'compositions'), exist_ok=True)
    built = [f() for f in scenes]
    for sc in built:
        if not only or sc.sid in only:
            open(os.path.join(ROOT, 'compositions', f'{sc.sid}.html'), 'w').write(sc.html())
    audio = scenes2.audio_tags() if hasattr(scenes2, 'audio_tags') else ''
    open(os.path.join(ROOT, 'index.html'), 'w').write(index(built, audio))
    print('built', [sc.sid for sc in built])
