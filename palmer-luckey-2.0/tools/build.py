"""Write index.html and compositions/s*.html for the 30 s Palmer Luckey edit (GTA 6 leak reel style).

The film renders at 60 fps. It is laid out on the reference's 24 fps grid: every time is a design frame at 24 fps,
local to its scene (lf). Hosts and clips start a quarter of a design frame early, and sets 0.3 early, so a set and
the clip it belongs to switch on the same 60 fps frame. Cuts, cut-ins and held steps stay on the 24 fps grid (each
lasts 2 or 3 frames at 60 fps); everything that moves gets a value on every 60 fps frame (Scene.path), interpolated
through the reference's own per-frame positions, so motion is smooth.

Type is measured from the reference reel (Helvetica Neue Medium throughout, tracked tight):
    captions      78 px, -0.06 em, baseline y 568, a centred line with wide gaps (x 240-1680)
    label box     90 px in a black box, padding 12/30
    lockup        78 px small words + 160 px big word, vertically centred on y 540
    hero words    -0.068 em; "first" 470 px, "4.7 billion" 450 px, "the Multibillion" 273 px
    colour        #F7F8F3 (measured 247, 248, 243)

    python3 -I tools/build.py
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
FPS = 24                         # the design grid (the reference's frame rate)
RFPS = 24                        # the render rate: the reference's own (the user: the 60 fps version felt too fast)
W, H = 1920, 1080
sys.path.insert(0, HERE)
import timeline  # noqa: E402
TOTAL = timeline.TOTAL            # 1517 frames after the v13 edits to the voice (tools/timeline.py)
BLACK, PAPER, YELLOW, CYAN = '#08090B', '#F0EFEB', '#EDCA17', '#1794C6'
INK = '#F7F8F3'
DARK = '#0b0c0e'
WORDS = json.load(open(os.path.join(HERE, 'words.json')))

CAP_SIZE, CAP_LS, CAP_BASE = 78, -0.06, 568
HERO_LS = -0.068
# baseline below the top of a line-height:1 box, in em (measured in Chromium)
BASEL = {'HN Medium': 0.76, 'HN Bold': 0.75, 'HN Heavy': 0.76, 'HN Black': 0.77, 'Coolvetica': 1.10, 'HN Roman': 0.76}
FONT_FILES = {'HN Medium': 'HelveticaNeue-Medium.otf', 'HN Bold': 'HelveticaNeue-Bold.otf',
              'HN Heavy': 'HelveticaNeue-Heavy.otf', 'HN Black': 'HelveticaNeue-Black.otf',
              'Coolvetica': 'Coolvetica-HvComp.otf', 'HN Roman': 'HelveticaNeue-Roman.otf'}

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
    return f'{(f - 0.3) / FPS:.5f}'


def pchip(ys, s, end0=None, end1=None):
    """Monotone cubic (Fritsch-Carlson) through ys at 0, 1, ..., m, at s (clamped). end0/end1 override the end
    slopes (0 = arrive at rest)."""
    m = len(ys) - 1
    if m <= 0:
        return ys[0]
    s = min(max(s, 0.0), float(m))
    k = min(int(s), m - 1)
    t = s - k
    d = [ys[i + 1] - ys[i] for i in range(m)]
    tan = [0.0] * (m + 1)
    tan[0] = d[0] if end0 is None else end0
    tan[m] = d[m - 1] if end1 is None else end1
    for i in range(1, m):
        tan[i] = 0.0 if d[i - 1] * d[i] <= 0 else 2.0 / (1.0 / d[i - 1] + 1.0 / d[i])
    y0, y1, m0, m1 = ys[k], ys[k + 1], tan[k], tan[k + 1]
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * y0 + (t ** 3 - 2 * t ** 2 + t) * m0 + (-2 * t ** 3 + 3 * t ** 2) * y1
            + (t ** 3 - t ** 2) * m1)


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


# "At 17" (the user's note on v5): "17" a centred hero word, resolving from pixel blocks like the reference's "first"
HEROES['seventeen'] = ('17', round(960 - tw('17', 470, 'HN Medium', HERO_LS) / 2), 800, 470, 'HN Medium', HERO_LS, 22)


FONTS = """
@font-face{font-family:'HN Medium';src:url('assets/fonts/HelveticaNeue-Medium.otf') format('opentype');font-display:block}
@font-face{font-family:'HN Roman';src:url('assets/fonts/HelveticaNeue-Roman.otf') format('opentype');font-display:block}
@font-face{font-family:'HN Bold';src:url('assets/fonts/HelveticaNeue-Bold.otf') format('opentype');font-display:block}
@font-face{font-family:'HN Heavy';src:url('assets/fonts/HelveticaNeue-Heavy.otf') format('opentype');font-display:block}
@font-face{font-family:'HN Black';src:url('assets/fonts/HelveticaNeue-Black.otf') format('opentype');font-display:block}
@font-face{font-family:'Coolvetica';src:url('assets/fonts/Coolvetica-HvComp.otf') format('opentype');font-display:block}
@font-face{font-family:'Instrument Serif';src:url('assets/fonts/InstrumentSerif-Regular.ttf') format('truetype');font-display:block}
"""


class Scene:
    def __init__(self, sid, f0, f1, ground=BLACK):
        self.sid, self.f0, self.f1, self.n = sid, f0, f1, f1 - f0
        self.shift = timeline.SHIFT.get(sid, 0)           # new start = f0 + shift (tools/timeline.py)
        self.els, self.css, self.js = [], [], []
        self.ground = ground
        self.cam_children = {}

    def dur(self, lf, n):
        """a clip's duration; one that runs to the scene's end reaches half a frame past it (the host cuts it)"""
        n = min(n, self.n - lf)
        return D(n + 0.5) if lf + n >= self.n else D(n)

    def lw(self, i, lead=2):
        """local frame a word's caption appears: `lead` frames before it is said"""
        return max(0, wf(i) - self.f0 - lead)

    # ---- elements (lf = frame local to the scene, n = frames shown)
    def clip(self, eid, lf, n, inner, style='', z=1, cls='', inner_style='', cam=None, attrs=''):
        """A timed box (full frame by default) with an inner wrapper #<eid>-in that GSAP may move."""
        html = (f'<div id="{eid}" class="clip {cls}" data-start="{S(lf)}" data-duration="{self.dur(lf, n)}" {attrs} '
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
        v = (f'<video id="{eid}" class="clip" src="{src}" data-start="{S(lf)}" data-duration="{self.dur(lf, n)}" '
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
        # never before 0: a negative position shifts the scene's whole GSAP timeline (measured: 2 frames late)
        self.js.append(f'tl.set({json.dumps(sel)}, {json.dumps(props)}, {max(0.0, float(T(lf))):.5f});')

    def tween(self, sel, lf, n, frm, to, ease='expo.out'):
        to = dict(to, duration=n / FPS, ease=ease)
        self.js.append(f'tl.fromTo({json.dumps(sel)}, {json.dumps(frm)}, {json.dumps(to)}, {max(0.0, float(T(lf))):.5f});')

    def steps(self, sel, lf, vals, every=1):
        """Hold-and-snap keys (graphics on twos when every=2): vals = [props, props, ...] one per step."""
        for k, p in enumerate(vals):
            self.set(sel, lf + k * every, p)

    # ---- 60 fps motion
    def ticks(self, lf0, lf1):
        """The 60 fps frames inside design frames lf0 .. lf1-1, as [(x, t)]: x is the design time (x = lf exactly
        where a 24 fps render would sample frame lf; one 60 fps frame is 0.4), t the local time a set sits at to
        land on that frame."""
        out = []
        j = math.ceil((self.f0 + lf0 - 0.5) / 0.4 - 1e-9)
        while True:
            x = 0.4 * j - self.f0
            if x >= lf1 - 0.5 - 1e-9:
                break
            out.append((x, (x + 0.2) / FPS))
            j += 1
        return out

    def set_at(self, sel, t, props):
        self.js.append(f'tl.set({json.dumps(sel)}, {json.dumps(props)}, {max(0.0, t):.5f});')

    def path(self, sel, lf, keys, settle=True, blur=None, kblur=0.08, nd=3):
        """Smooth motion through per-frame keys (one dict per design frame from lf, the reference's positions): every
        60 fps frame gets the value of a monotone cubic through them, arriving at rest when settle. blur = the id of
        a smear_filter: its stdDeviation follows the speed (px per 60 fps frame, x and y)."""
        m = len(keys) - 1
        props = list(keys[0].keys())
        ser = {p: [float(k[p]) for k in keys] for p in props}
        prev = None
        for x, t in self.ticks(lf, lf + m + 1):
            s = x - lf
            v = {p: round(pchip(ser[p], s, end1=0.0 if settle else None), nd) for p in props}
            self.set_at(sel, t, v)
            if blur:
                if prev is None:
                    vx = (pchip(ser['x'], s + 0.4) - pchip(ser['x'], s)) if 'x' in ser else 0
                    vy = (pchip(ser['y'], s + 0.4) - pchip(ser['y'], s)) if 'y' in ser else 0
                else:
                    vx = v.get('x', 0) - prev.get('x', 0)
                    vy = v.get('y', 0) - prev.get('y', 0)
                self.set_at(f'#{blur}-g', t, {'attr': {'stdDeviation': f'{min(abs(vx) * kblur, 16):.1f} {min(abs(vy) * kblur, 16):.1f}'}})
            prev = v
        if blur:
            self.set_at(f'#{blur}-g', (lf + m + 0.7) / FPS, {'attr': {'stdDeviation': '0 0'}})

    def each(self, sel, lf0, lf1, fn, nd=3):
        """A set on every 60 fps frame of lf0 .. lf1-1 with fn(x) -> props (x = design time)."""
        for x, t in self.ticks(lf0, lf1):
            p = fn(x)
            if p is not None:
                self.set_at(sel, t, {k: (round(v, nd) if isinstance(v, float) else v) for k, v in p.items()})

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


# the reference lockup (f70-79): the group pulls back to 87.1 % while the small words close in on the big one, from
# gaps of 150 (left) and 121 (right) to about 28 px on screen. One move, eased out, on every 60 fps frame: the big
# word holds its centre, the small words come in from both sides (no second push, nothing jitters)
LOCK_END_SCALE = 0.871
LOCK_END_GAP = 32                # before the scale: 28 px on screen
LOCK_DUR = 12                    # design frames


def lock_p(k, dur=LOCK_DUR):
    s = min(max(k / dur, 0.0), 1.0)
    return 1 - (1 - s) ** 3


def lockup(sc, eid, lf, n, left, big, right='', cy=540, s_size=CAP_SIZE, b_size=160, color=INK, z=55,
           animate=True, gaps=(150, 121), center_big=False, final=False, dur=LOCK_DUR):
    """small BIG small, vertically centred on cy; the group (or, center_big, the big word) centred on x 960"""
    wl = tw(left, s_size) if left else 0
    wr = tw(right, s_size) if right else 0
    wb = tw(big, b_size, ls=-0.05)
    gl, gr = gaps
    if center_big:
        xb = 960 - wb / 2
    else:
        total = wb + (wl + gl if left else 0) + (wr + gr if right else 0)
        xb = 960 - total / 2 + (wl + gl if left else 0)
    xl = xb - gl - wl
    xr = xb + wb + gr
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

    def state(p):
        return ({'scale': 1 - (1 - LOCK_END_SCALE) * p}, (gl - LOCK_END_GAP) * p, -(gr - LOCK_END_GAP) * p)
    if final:
        g, dl, dr = state(1.0)
        sc.set(f'#{eid}-in', lf, g)
        if left:
            sc.set(f'#{eid} .{eid}-l', lf, {'x': round(dl, 2)})
        if right:
            sc.set(f'#{eid} .{eid}-r', lf, {'x': round(dr, 2)})
    elif animate:
        ks = [state(lock_p(k, dur)) for k in range(min(dur, n - 1) + 1)]
        sc.path(f'#{eid}-in', lf, [k[0] for k in ks], nd=5)
        if left:
            sc.path(f'#{eid} .{eid}-l', lf, [{'x': k[1]} for k in ks], nd=2)
        if right:
            sc.path(f'#{eid} .{eid}-r', lf, [{'x': k[2]} for k in ks], nd=2)
    return xl, xb, xr, wl, wb, wr


def lockup_final(sc, eid, lf, n, left, big, right='', color=INK, z=61, cy=540, **kw):
    """the lockup as it rests after the pull-back (for the strobe frames)"""
    return lockup(sc, eid, lf, n, left, big, right, color=color, z=z, cy=cy, final=True, **kw)


def smear_filter(sc, fid):
    """an SVG blur whose x/y spread is keyed per frame: the smear of a fast move along its direction"""
    sc.els.append(f'<svg width="0" height="0" style="position:absolute;left:0;top:0"><filter id="{fid}" '
                  f'x="-40%" y="-40%" width="180%" height="180%" color-interpolation-filters="sRGB">'
                  f'<feGaussianBlur id="{fid}-g" stdDeviation="0 0"/></filter></svg>')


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


def selbox_live(sc, eid, lf, n, corners_fn, z=42, hs=16, stroke=2, color='#ffffff'):
    """a selection box whose four corners move on every 60 fps frame: corners_fn(x) -> [(px, py)] * 4"""
    inner = (f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0;overflow:visible">'
             f'<polygon id="{eid}-poly" points="0,0 0,0 0,0 0,0" fill="none" stroke="{color}" '
             f'stroke-width="{stroke}"/></svg>')
    for i in range(4):
        inner += (f'<div id="{eid}-h{i}" style="position:absolute;left:{-hs / 2:.0f}px;top:{-hs / 2:.0f}px;'
                  f'width:{hs}px;height:{hs}px;background:{color}"></div>')
    sc.clip(eid, lf, n, inner, z=z)
    last = None
    for x, t in sc.ticks(lf, lf + n):
        pts = [(round(px, 1), round(py, 1)) for px, py in corners_fn(x)]
        if pts == last:
            continue
        sc.set_at(f'#{eid}-poly', t, {'attr': {'points': ' '.join(f'{px},{py}' for px, py in pts)}})
        for i, (px, py) in enumerate(pts):
            sc.set_at(f'#{eid}-h{i}', t, {'x': px, 'y': py})
        last = pts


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
    """S2's first spread line, "and he walks into the Pentagon": S1's strobe ends on its first word, in place."""
    return cap_positions([9, 10, 11, 12, 13, 14])


def s1():
    sc = Scene('s1', 0, 75)
    lay = json.load(open(os.path.join(ROOT, '..', 'palmer-src', 'work2', 's1_layout.json')))
    hx, hy, hw, hh = lay['img']
    sx, sy, sw, sh = lay['sil']
    hero_img = (f'<img id="{{id}}" src="assets/img/s1_hero.png" style="position:absolute;left:{hx}px;top:{hy}px;'
                f'width:{hw}px;height:{hh}px;transform-origin:50% 50%">')
    # f0-6 the mosaic resolving (baked; the user: the glitch on Palmer ends early), the clean shot from f7
    sc.video('s1-mos', 'assets/clips/s1_mosaic.mp4', 0, 7)
    sc.camera('s1-cam', z=2)
    sc.video('s1-a', 'assets/clips/s1_a.mp4', 7, 35, media_start=7 / FPS, cam='s1-cam')
    # DANGEROUS between the plate and the cut-out, until the cut at f42 (no fly-away: a plain cut)
    sc.in_cam('s1-cam', f'<div id="s1-hero" class="clip" data-start="{S(26)}" data-duration="{D(16)}" '
                        f'style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;z-index:2">'
                        + hero_img.replace('{id}', 's1-hero-t') + '</div>')
    sc.in_cam('s1-cam', f'<video id="s1-subj" class="clip" src="assets/cut/s1_a_subj.webm" '
                        f'data-start="{S(25)}" data-duration="{D(17)}" data-media-start="{25 / FPS:.5f}" '
                        f'data-hf-media-start-basis="local" muted '
                        f'playsinline style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;z-index:3">'
                        f'</video>')
    # stretch-on-entry: f25 the pixel silhouette, f26-29 2x tall (held), f30-31 1.25, f32 on 1.0
    sc.img('s1-silA', 'assets/img/s1_sil_dangerous.png', 25, 1, x=sx, y=sy, w=sw, z=2)
    sc.steps('#s1-hero-t', 26, [{'scaleY': 2.1}, {'scaleY': 2.1}, {'scaleY': 2.1}, {'scaleY': 2.1},
                                {'scaleY': 1.25}, {'scaleY': 1.25}, {'scaleY': 1.0}])
    # the hook words as the reference's "grand / theft / auto": chunky pixel letters, a 3-line stack on the right
    # half. "this" drops in from the top edge (black on the inverted frame f2), "is" enters from the right edge, "the"
    # is appended, "most" rises from below oversized and settles. The stack holds still and is gone at f21 (the
    # user: no zoom-out, and it does not come back between the DANGEROUS frames)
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
        smear_filter(sc, f'{eid}-mb')
        sc.img(eid, f'assets/img/s1_pw_{wd}.png', lf, 21 - lf, x=x, y=y, z=10,
               inner_style=f'transform-origin:{cx}px {oy}px', style=f'filter:url(#{eid}-mb)')
    sc.img('s1-w1k', 'assets/img/s1_pw_this_k.png', 2, 1, x=pos['this'][0], y=y1 - 150, z=11)
    # the moves pass through the reference's own per-frame positions ("grand" f3-6, "theft" f8-11, "auto" f13-16),
    # smooth at 60 fps, smeared along their speed
    sc.path('#s1-w1-in', 3, [{'y': -60}, {'y': -20}, {'y': -6}, {'y': 0}], blur='s1-w1-mb')
    sc.path('#s1-w2-in', 10, [{'x': 640}, {'x': 210}, {'x': 50}, {'x': 0}], blur='s1-w2-mb')
    sc.path('#s1-w4-in', 15, [{'y': 430, 'scale': 1.6}, {'y': 190, 'scale': 1.3}, {'y': 50, 'scale': 1.08},
                              {'y': 0, 'scale': 1.0}], blur='s1-w4-mb')
    # the reference's glitch panels (f12 grey with a white dot cluster, f13 near-white with "auto" rising, f14 white),
    # one frame each at its sizes (tools/fx3.py), clear of the words and the face
    sc.img('s1-g1', 'assets/img/s1_glitch_a.png', 12, 1, x=1440, y=820, z=12)
    sc.img('s1-g2', 'assets/img/s1_glitch_b.png', 15, 1, x=224, y=800, z=12)
    sc.img('s1-g3', 'assets/img/s1_glitch_c.png', 16, 1, x=70, y=90, z=12)
    # f21, f23: the white DANGEROUS silhouette flashes over the shot
    for f in (21, 23):
        sc.img(f's1-sil{f}', 'assets/img/s1_sil_dangerous.png', f, 1, x=sx, y=sy, w=sw, z=15)
    # "man": the glitch slice f37, the label f38, square greyscale card f39, greyscale f40, overexposed white f41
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
    # f42-70: a plain cut to the arms-crossed shot, which stays behind the type (the user: no black). "man", "in",
    # "Silicon Valley" are written on it, held still (the user: no zoom-out at all), and the difference rectangle
    # sweeps across "Silicon Valley" (black on the picture's light parts, white on its dark ones)
    sc.video('s1-b', 'assets/clips/s1_b.mp4', 42, 29, media_start=0.10, z=3)
    x_in = x0 + w_lab + 34
    x_sv = x_in + w_in + 40
    label(sc, 's1-man2', 42, 29, 'man', x0, lab_base, z=30)
    l_in = wf(6) - 2
    sc.text('s1-in', l_in, 71 - l_in, 'in', round(x_in), base=hl_base, size=hs, ls=HERO_LS, z=46)
    l_sv = wf(7) - 2
    sc.text('s1-sv', l_sv, 71 - l_sv, 'Silicon Valley', round(x_sv), base=hl_base, size=hs, ls=HERO_LS, z=30)
    hl_w = round(w_sv + 36)
    sc.clip('s1-hl', wf(7), 71 - wf(7),
            f'<div id="s1-hl-b" style="position:absolute;left:{round(x_sv) - 18}px;top:{hl_base - 128}px;'
            f'width:{hl_w}px;height:168px;background:#fff;transform-origin:0 50%"></div>',
            z=31, style='mix-blend-mode:difference', attrs='data-layout-allow-occlusion')
    sc.steps('#s1-hl-b', wf(7), [{'scaleX': v} for v in (0.09, 0.22, 0.35, 0.48, 0.6, 0.71, 0.81, 0.9, 0.96, 1.0)])
    # f71-74 strobe on plain paper and black (the user: no video under the flashes): the line dark on paper, white
    # on black, then "and" where S2's line puts it

    def line_final(eid, lf, dark):
        fg, bx_bg, bx_fg = (DARK, DARK, PAPER) if dark else (INK, INK, DARK)
        top = lab_base - BASEL['HN Medium'] * 90 - 12
        html = (f'<div style="position:absolute;left:{x0}px;top:{top:.1f}px;padding:12px 30px 0 30px;'
                f'background:{bx_bg};color:{bx_fg};font:90px/1 \'HN Medium\';letter-spacing:-0.05em;'
                f'white-space:nowrap">man</div>'
                f'<div style="position:absolute;left:{x_in:.1f}px;top:{hl_base - 0.76 * hs:.1f}px;'
                f'font:{hs}px/1 \'HN Medium\';letter-spacing:{HERO_LS}em;color:{fg};white-space:nowrap">in</div>'
                f'<div style="position:absolute;left:{x_sv:.1f}px;top:{hl_base - 0.76 * hs:.1f}px;'
                f'font:{hs}px/1 \'HN Medium\';letter-spacing:{HERO_LS}em;color:{fg};white-space:nowrap">'
                f'Silicon Valley</div>')
        sc.clip(eid, lf, 1, html, z=62)
    sc.solid('s1-st1', 71, 1, PAPER, z=60)
    sc.solid('s1-st2', 72, 1, BLACK, z=60)
    sc.solid('s1-st3', 73, 1, PAPER, z=60)
    sc.solid('s1-st4', 74, 1, BLACK, z=60)
    line_final('s1-lnk', 71, True)
    line_final('s1-lnw', 72, False)
    t, x, _ = line_a()[0]
    sc.text('s1-and-k', 73, 1, t, x, base=CAP_BASE, color='#0b0c0e', z=62)
    sc.text('s1-and-w', 74, 1, t, x, base=CAP_BASE, z=62)
    return sc


def index(scenes, audio=''):
    hosts = []
    for i, sc in enumerate(scenes):
        hosts.append(f'<div id="{sc.sid}" data-composition-id="{sc.sid}" '
                     f'data-composition-src="compositions/{sc.sid}.html" data-start="{S(sc.f0 + sc.shift)}" '
                     f'data-duration="{D(sc.n)}" data-track-index="0" data-track-kind="graphics" '
                     f'data-width="{W}" data-height="{H}"></div>')
    total = TOTAL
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
     data-height="{H}" data-fps="{RFPS}">
{chr(10).join(hosts)}
<audio id="vo" src="assets/audio/vo.wav" data-start="0" data-duration="{D(total)}" data-volume="1"
       data-track-index="1"></audio>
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
    import scenes2, scenes3
    scenes = [s1] + scenes2.SCENES + scenes3.SCENES
    only = [a for a in sys.argv[1:]]
    os.makedirs(os.path.join(ROOT, 'compositions'), exist_ok=True)
    built = [f() for f in scenes]
    for sc in built:
        if not only or sc.sid in only:
            open(os.path.join(ROOT, 'compositions', f'{sc.sid}.html'), 'w').write(sc.html())
    audio = scenes2.audio_tags() if hasattr(scenes2, 'audio_tags') else ''
    open(os.path.join(ROOT, 'index.html'), 'w').write(index(built, audio))
    print('built', [sc.sid for sc in built])
