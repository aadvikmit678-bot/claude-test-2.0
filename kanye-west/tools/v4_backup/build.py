"""Writes index.html and compositions/*.html.     python3 tools/build.py
The opening (VO 0-13.8 s) in the language of reel DhLdPr3x-yJ: a 30 fps film whose pictures change 16 times a second.
Times below are steps k (1/16 s); a step's first film frame is ceil(1.875 k). Type is live text, measured off the reference:
  caption   Helvetica Neue Roman 66 px, -0.095 em, baseline 558       emphasis  Bold, skewed 12 degrees, 89 px, -0.056 em, baseline 568
  numbers   serif 900 (Wittgenstein, the nearest free face to the reference's Canela), each figure rising into place
  name      serif 600, 206 px, two lines 159 px apart, on the grid    big pair  Medium 122 px + Bold oblique 178 px, baseline 572"""
import json, math, os, sys
from PIL import ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..')); FPS, W, H = 30, 1920, 1080
INK = '#FAF9F5'
FONT = {'HR': ('HelveticaNeue-Roman.otf', 400), 'HM': ('HelveticaNeue-Medium.otf', 500), 'HB': ('HelveticaNeue-Bold.otf', 700), 'W5': ('Wittgenstein-500.ttf', 500), 'W6': ('Wittgenstein-600.ttf', 600), 'W7': ('Wittgenstein-700.ttf', 700),
        'W9': ('Wittgenstein-900.ttf', 900), 'WI': ('WittgensteinItalic-400.ttf', 400)}
FACES = ''.join(f"@font-face{{font-family:'{k}';src:url('assets/fonts/{f}') format('{'opentype' if f.endswith('otf') else 'truetype'}');font-display:block}}\n" for k, (f, _) in FONT.items())
def basel(fam):                       # the baseline in a line-height:1 box, in em (hhea ascent / descent)
    from fontTools.ttLib import TTFont
    if fam not in basel.c: t = TTFont(os.path.join(ROOT, 'assets/fonts', FONT[fam][0])); u = t['head'].unitsPerEm; a, d = t['hhea'].ascent / u, -t['hhea'].descent / u; basel.c[fam] = 0.5 + (a - d) / 2
    return basel.c[fam]
basel.c = {}
_F = {}
def tw(txt, fam, size, ls):           # the visual width of a tracked line
    k = (fam, round(size)); _F.setdefault(k, ImageFont.truetype(os.path.join(ROOT, 'assets/fonts', FONT[fam][0]), round(size)))
    return _F[k].getlength(txt) + (len(txt) - 1) * ls * size + txt.count(' ') * WS * size
WS = 0.10                              # a little air between words (the tracking is tight)
frame_of = lambda k: int(math.ceil(1.875 * k - 1e-9))


class Scene:
    """a sub-composition covering film frames [f0, f1); times are given in steps (sixteenths) of the film, or frames with ('f', n)"""
    def __init__(s, sid, f0, f1, ground='#000'): s.sid, s.f0, s.f1, s.els, s.js, s.ground, s.n = sid, f0, f1, [], [], ground, 0
    def fr(s, k): return (k[1] if isinstance(k, tuple) else frame_of(k)) - s.f0
    def t(s, k): return f'{max(0.0, (s.fr(k) - 0.05) / FPS):.5f}'            # the host starts 0.25 of a frame early: frame n is n + 0.25 here
    def span(s, k0, k1):
        a, b = max(0, s.fr(k0)), min(s.f1 - s.f0, s.fr(k1)); return f'data-start="{a / FPS:.5f}" data-duration="{(b - a + (0.5 if b >= s.f1 - s.f0 else 0)) / FPS:.5f}"'
    def video(s, src, z=1, k0=None, k1=None, frm=0.0): s.els.append(f'<video id="{s.sid}-v{s.n}" class="clip" src="assets/clips/{src}" {s.span(k0 if k0 is not None else ("f", s.f0), k1 if k1 is not None else ("f", s.f1))} data-media-start="{frm:.5f}" muted playsinline style="position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover;z-index:{z}"></video>'); s.n += 1
    def box(s, eid, k0, k1, inner, z=20, style=''): s.els.append(f'<div id="{s.sid}-{eid}" class="clip" {s.span(k0, k1)} data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion style="position:absolute;left:0;top:0;width:1920px;height:1080px;z-index:{z};{style}">{inner}</div>')
    def set(s, eid, k, **p): s.js.append(f'tl.set("#{s.sid}-{eid}",{{{",".join(f"{a}:{json.dumps(b)}" for a, b in p.items())}}},{s.t(k)});')

    # ---- type
    def css(s, fam, size, ls, x, base, color=INK, extra=''): return f"position:absolute;left:{x:.1f}px;top:{base - basel(fam) * size:.1f}px;font-family:'{fam}';font-size:{size}px;line-height:1;letter-spacing:{ls}em;word-spacing:{WS}em;color:{color};white-space:nowrap;{extra}"
    SH = 'text-shadow:0 1px 12px rgba(0,0,0,.34);'
    def word(s, eid, txt, k0, k1, x=None, cx=None, base=558, fam='HR', size=66, ls=-0.095, skew=False, z=20, anim=None, color=INK, sh=True, op=None):
        """one word or line; cx centres it. anim 'rise': the serif figures of the reference; ('slide', [dx...]): it comes in from the right"""
        w = tw(txt, fam, size, ls); x = cx - w / 2 if x is None else x; ex = (s.SH if sh else '') + (f'transform-origin:0 {basel(fam) * 100:.1f}%;' if skew else '')
        inner = f'<div id="{s.sid}-{eid}-t" data-layout-allow-overlap data-layout-allow-occlusion style="{s.css(fam, size, ls, x, base, color, ex)}">{txt}</div>'; s.box(eid, k0, k1, inner, z)
        if skew: s.js.append(f'gsap.set("#{s.sid}-{eid}-t",{{skewX:-12}});')
        if anim == 'rise':
            for j, (dy, o) in enumerate([(24, .35), (9, .8), (0, 1)]): s.set(eid + '-t', k0 + j, y=dy, opacity=o)
        if isinstance(anim, tuple) and anim[0] == 'slide':
            for j, dx in enumerate(anim[1]): s.set(eid + '-t', k0 + j, x=dx, opacity=(anim[2][j] if len(anim) > 2 and j < len(anim[2]) else 1))
        return x, w
    def glow(s, eid, txt, k0, k1, cx=960, base=568, fam='HB', size=89, ls=-0.056, skew=True, z=20):
        """a word born as light (the reference's "changed"): out of focus and blooming, then sharp in four pictures"""
        w = tw(txt, fam, size, ls); x = cx - w / 2; sk = f'transform-origin:0 {basel(fam) * 100:.1f}%;'
        halo = f'<div id="{s.sid}-{eid}-h" style="position:absolute;left:{cx - w * 0.95 - 160:.0f}px;top:{base - 330}px;width:{w * 1.9 + 320:.0f}px;height:600px;background:radial-gradient(closest-side,rgba(255,252,246,.62),rgba(255,252,246,.20) 45%,rgba(255,252,246,0));"></div>'
        g = f'<div id="{s.sid}-{eid}-g" aria-hidden="true" data-layout-allow-overlap data-layout-allow-occlusion style="{s.css(fam, size, ls, x, base, "#fff", sk + "text-shadow:0 0 8px #fff,0 0 18px #fff,0 0 34px rgba(255,255,255,.95),0 0 64px rgba(255,255,255,.7);")}">{txt}</div>'
        m = f'<div id="{s.sid}-{eid}-t" data-layout-allow-overlap data-layout-allow-occlusion style="{s.css(fam, size, ls, x, base, INK, sk + s.SH)}">{txt}</div>'; s.box(eid, k0, k1, halo + g + m, z)
        if skew: s.js.append(f'gsap.set(["#{s.sid}-{eid}-t","#{s.sid}-{eid}-g"],{{skewX:-12}});')
        for j, (o, b) in enumerate([(1, 6), (.8, 3), (.42, 1), (.16, 0), (0, 0)]): s.set(eid + '-h', k0 + j, opacity=o); s.set(eid + '-g', k0 + j, opacity=o); s.set(eid + '-t', k0 + j, filter=f'blur({b}px)' if b else 'none')
    def block(s, eid, txt, k0, k1, cx=960, base=568, fam='HB', size=89, ls=-0.056, skew=True, pad=64, y=(455, 625)):
        """the reference's "America": one picture as black type in a negative rectangle, then white"""
        w = tw(txt, fam, size, ls); s.els.append(f'<div id="{s.sid}-{eid}-neg" class="clip" {s.span(k0, k0 + 1)} style="position:absolute;left:{cx - w / 2 - pad:.0f}px;top:{y[0]}px;width:{w + 2 * pad:.0f}px;height:{y[1] - y[0]}px;background:#fff;mix-blend-mode:difference;z-index:18"></div>')
        s.word(eid + 'k', txt, k0, k0 + 1, cx=cx, base=base, fam=fam, size=size, ls=ls, skew=skew, color='#0a0a0a', sh=False); s.word(eid, txt, k0 + 1, k1, cx=cx, base=base, fam=fam, size=size, ls=ls, skew=skew)
    def name(s, eid, txt, k0, k1, x, base, dx, dark=1, fam='W5', size=206, ls=-0.05):
        """a line of the big serif on the grid: dark in the inverted cell, pale, then white; slides left into place; the lens splits its left end"""
        gx = max(120, 470 - x); m = 0.42; parts = ''
        for tag, col, (ox, oy) in (('r', '#ff0000', (-8, -8)), ('b', '#0000ff', (7.5, 7.5))):
            parts += f'<div id="{s.sid}-{eid}-{tag}" aria-hidden="true" data-layout-allow-overlap data-layout-allow-occlusion style="{s.css(fam, size, ls, x + ox - 40, base + oy - 40, col, f"padding:40px;mix-blend-mode:plus-lighter;-webkit-mask-image:linear-gradient(90deg,rgba(0,0,0,{m}) 40px,transparent {gx + 40:.0f}px);mask-image:linear-gradient(90deg,rgba(0,0,0,{m}) 40px,transparent {gx + 40:.0f}px);")}">{txt}</div>'
        parts += f'<div id="{s.sid}-{eid}-t" data-layout-allow-overlap data-layout-allow-occlusion style="{s.css(fam, size, ls, x - 40, base - 40, "transparent", f"padding:40px;background:linear-gradient(90deg,rgb(200,250,200) 40px,#F4F4F0 {gx + 40:.0f}px);-webkit-background-clip:text;background-clip:text;")}">{txt}</div>'
        s.box(eid, k0 + dark, k1, f'<div id="{s.sid}-{eid}-m">{parts}</div>', 20)
        if dark: s.word(eid + 'k', txt, k0, k0 + dark, x=x + dx[0], base=base, fam=fam, size=size, ls=ls, color='#232226', sh=False)
        for j, d in enumerate(dx[dark:]): s.set(eid + '-m', k0 + dark + j, x=d, opacity=.62 if j == 0 else 1)
    def html(s):
        body = '\n'.join(s.els); js = '\n'.join(s.js)
        return f'''<template>
<style>
{FACES}
#root{{position:absolute;inset:0;overflow:hidden;background:{s.ground}}}
#root *{{box-sizing:content-box}}
</style>
<div id="root" data-composition-id="{s.sid}" data-width="1920" data-height="1080">
{body}
</div>
<script>
const tl = gsap.timeline({{paused: true}});
{js}
window.__timelines = window.__timelines || {{}};
window.__timelines["{s.sid}"] = tl;
</script>
</template>
'''


SC = []
def scene(sid, k0, k1): s = Scene(sid, k0[1] if isinstance(k0, tuple) else frame_of(k0), k1[1] if isinstance(k1, tuple) else frame_of(k1)); SC.append(s); return s

# ==== 1  "From rapping with his jaw wired shut,"
s = scene('o1', 0, 32); s.video('s1.mp4')
s.word('from', 'From', 0, 4, cx=960, base=559, fam='WI', size=74, ls=-0.05, sh=False)
s.glow('rapping', 'rapping', 5, 10)
g = 15; a = tw('with', 'HR', 66, -.095); b = tw('his', 'HR', 66, -.095); x = 960 - (a + g + b) / 2
s.word('with', 'with', 10, 15, x=x); s.word('his', 'his', 12, 15, x=x + a + g)
s.word('jaw', 'jaw', 15, 24, x=560); s.word('wired', 'wired', 19, 24, x=1180); s.block('shut', 'shut', 24, 32, cx=1106, base=676, y=(563, 733))

# ==== 2  "to beating Jay-Z for a Grammy,"
s = scene('o2', 32, 61); s.video('s2.mp4')
a, b = tw('to', 'HR', 66, -.095), tw('beating', 'HB', 66, -.056); x = 960 - (a + 17 + b) / 2
s.word('tok', 'to', 32, 33, x=x, color='#0a0a0a', sh=False); s.word('to', 'to', 33, 40, x=x); s.word('beating', 'beating', 35, 40, x=x + a + 17, fam='HB', ls=-.056, skew=True)
s.word('jayz', 'Jay-Z', 40, 47, cx=960, base=590, fam='W9', size=132, ls=-0.06, anim='rise')
s.word('for', 'for a', 47, 51, cx=960); s.glow('grammy', 'Grammy', 51, 61)

# ==== 3  "to a $1.7 billion"
s = scene('o3', 61, 93); s.video('s3.mp4')
s.word('toa', 'to a', 61, 93, cx=960, base=474, size=62)
size, ls = 172, -0.058; parts = ['$1', '.7', 'billion']; wsp = 34; ws = [tw(p, 'W9', size, ls) for p in parts]; x = 960 - (ws[0] + ls * size + ws[1] + wsp + ws[2]) / 2
s.word('n1', '$1', 67, 93, x=x, base=622, fam='W9', size=size, ls=ls, anim='rise'); s.word('n2', '.7', 72, 93, x=x + ws[0] + ls * size, base=622, fam='W9', size=size, ls=ls, anim='rise')
s.word('n3', 'billion', 82, 93, x=x + ws[0] + ls * size + ws[1] + wsp, base=622, fam='W9', size=size, ls=ls, anim='rise')

# ==== 3c  "sneaker line,"  the white card and the strip that turns what it crosses negative
s = scene('o3c', 93, 107); s.video('s3c.mp4')
# black over the paper, negative over the photograph; its two ends out of focus under the lens
s.els.append(f'<div id="o3c-strip" class="clip" {s.span(93, 107)} style="position:absolute;left:0;top:0;width:1920px;height:1080px;z-index:10"><div id="o3c-strip-in" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><div style="position:absolute;left:-60px;top:489px;width:340px;height:102px;background:#060606;filter:blur(9px)"></div><div style="position:absolute;left:110px;top:489px;width:607px;height:102px;background:#060606;-webkit-mask-image:linear-gradient(90deg,transparent,#000 110px);mask-image:linear-gradient(90deg,transparent,#000 110px)"></div><div style="position:absolute;left:1203px;top:489px;width:610px;height:102px;background:#060606;-webkit-mask-image:linear-gradient(270deg,transparent,#000 110px);mask-image:linear-gradient(270deg,transparent,#000 110px)"></div><div style="position:absolute;left:1640px;top:489px;width:340px;height:102px;background:#060606;filter:blur(9px)"></div></div></div>')
s.els.append(f'<div id="o3c-neg" class="clip" {s.span(93, 107)} style="position:absolute;left:717px;top:489px;width:486px;height:102px;z-index:10;background:#fff;mix-blend-mode:difference"></div>')
for j in range(14):
    x = min(1920, 250 + 190 * j); s.js.append(f'tl.set("#o3c-strip-in",{{clipPath:"inset(0px {1920 - x}px 0px 0px)"}},{s.t(93 + j)});'); s.js.append(f'tl.set("#o3c-neg",{{clipPath:"inset(0px {min(486, max(0, 1203 - x))}px 0px 0px)"}},{s.t(93 + j)});')
for eid, txt, k, x, dy in (('sn', 'sneaker', 93, 388, 0), ('ln', 'line', 98, 1268, 0)):
    s.els.append(f'<div id="o3c-{eid}" class="clip" {s.span(k, 107)} data-layout-allow-overlap data-layout-allow-occlusion style="{s.css("HR", 66, -.095, x, 562, "#fff", "mix-blend-mode:difference;z-index:12;")}"><span id="o3c-{eid}-t" style="display:inline-block">{txt}</span></div>')
    for j, (yy, o) in enumerate([(24, .4), (7, .8), (0, 1)]): s.set(eid + '-t', k + j, y=yy, opacity=o)

# ==== 4  "Kanye West had it all,"
s = scene('o4', 107, 139); s.video('s4.mp4')
GRID = lambda s, k0, k1: s.els.append(f'<img id="{s.sid}-grid" class="clip" src="assets/img/grid.png" alt="" {s.span(k0, k1)} style="position:absolute;left:0;top:0;width:1920px;height:1080px;mix-blend-mode:screen;z-index:8">')
GRID(s, 107, 121); GRID_SL = [21, 15, 8, 3, 2, 1, 0]
s.name('kanye', 'Kanye', 109, 121, 288, 514, GRID_SL); s.name('west', 'West', 115, 121, 296, 673, [30, 13, 8, 5, 3])
s.word('had', 'had', 122, 139, x=1036, base=572, fam='HM', size=122, ls=-.1); hw = tw('had', 'HM', 122, -.1)
s.word('it', 'it', 126, 139, x=1036 + hw + 15, base=572, fam='HM', size=122, ls=-.1); iw = tw('it', 'HM', 122, -.1)
s.word('all', 'all', 128, 139, x=1036 + hw + 15 + iw + 24, base=572, fam='HB', size=178, ls=-.034, skew=True, anim=('slide', [120, 78, 52, 36, 26, 18, 12, 8, 5, 3, 1], [.62, .74, .82, .88, .92, .95, .97, 1]))

# ==== 5  "until 2022, when he lost all of it to the only"
s = scene('o5', 139, 190); s.video('s5.mp4')
s.word('until', 'until', 140, 162, cx=960, base=474, size=62)
size, ls = 172, -0.075; dg = list('2022'); ws = [tw(c, 'W9', size, ls) for c in dg]; x = 960 - (sum(ws) + 3 * ls * size) / 2
for j, (c, k) in enumerate(zip(dg, (144, 146, 149, 152))): s.word(f'd{j}', c, k, 162, x=x, base=622, fam='W9', size=size, ls=ls, anim='rise'); x += ws[j] + ls * size
a, b = tw('when', 'HR', 66, -.095), tw('he', 'HR', 66, -.095); x = 960 - (a + 15 + b) / 2; s.word('when', 'when', 162, 166, x=x); s.word('he', 'he', 164, 166, x=x + a + 15)
s.block('lost', 'lost', 166, 174)
s.word('all', 'all', 174, 181, x=520); s.word('of', 'of', 177, 181, x=800); s.word('it', 'it', 179, 181, x=1060)
a, b = tw('to the', 'HR', 66, -.095), tw('only', 'HB', 66, -.056); x = 960 - (a + 17 + b) / 2; s.word('tothe', 'to the', 181, 190, x=x); s.word('only', 'only', 187, 190, x=x + a + 17, fam='HB', ls=-.056, skew=True)

# ==== 6  "man who could ever beat him."  the contact sheet, the flash, the grid
s = scene('o6', 190, ('f', 414)); s.video('s6.mp4')
size, ls = 104, -0.06; ws = [tw(w, 'W9', size, ls) for w in ('man', 'who', 'could', 'ever')]; gp = 24; x = 960 - (sum(ws) + 3 * gp) / 2
for w, k, wd in zip(('man', 'who', 'could', 'ever'), (191, 195, 197, 202), ws): s.word(w, w, k, 205, x=x, base=576, fam='W9', size=size, ls=ls, anim=None); x += wd + gp
GRID(s, 203, ('f', 414)); s.name('beat', 'beat', 205, ('f', 414), 288, 514, GRID_SL); s.name('him', 'him', 208, ('f', 414), 296, 673, [30, 13, 8, 5, 3, 1, 0])

if os.path.exists(os.path.join(HERE, 'build_b.py')): exec(open(os.path.join(HERE, 'build_b.py')).read())

TOTAL = SC[-1].f1
def main():
    os.makedirs(os.path.join(ROOT, 'compositions'), exist_ok=True); hosts = []
    for s in SC:
        open(os.path.join(ROOT, 'compositions', s.sid + '.html'), 'w').write(s.html())
        hosts.append(f'<div id="{s.sid}" data-composition-id="{s.sid}" data-composition-src="compositions/{s.sid}.html" data-start="{(s.f0 - 0.25) / FPS:.5f}" data-duration="{(s.f1 - s.f0) / FPS:.5f}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
    au = ''.join(f'<audio id="{i}" src="assets/audio/{f}" data-start="0" data-duration="{TOTAL / FPS:.5f}" data-volume="1" data-track-index="{n}"></audio>\n' for i, f, n in (('vo', 'vo.wav', 1), ('sfx', 'sfx.wav', 2)) if os.path.exists(os.path.join(ROOT, 'assets/audio', f)))
    open(os.path.join(ROOT, 'index.html'), 'w').write(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{margin:0;width:1920px;height:1080px;overflow:hidden;background:#000}}
#root{{position:relative;width:100%;height:100%;background:#000}}
</style>
</head>
<body>
<!-- Kanye West. Written by tools/build.py; the footage by tools/prep_*.py. -->
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL / FPS:.5f}" data-width="1920" data-height="1080" data-fps="30">
{chr(10).join(hosts)}
{au}</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
'''); print('scenes', [(s.sid, s.f0, s.f1) for s in SC], 'total', TOTAL, f'{TOTAL / FPS:.3f} s')
if __name__ == '__main__': main()
