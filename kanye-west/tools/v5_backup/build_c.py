"""Writes cancel-scene/index.html and cancel-scene/compositions/cancel.html.     python3 -I tools/build_c.py
"At that point, the only person who could ever cancel Kanye was Kanye himself."  Voiceover 42.40-47.43 s, 151 frames at 30 fps.
v3, the user's notes on v2: the opening pictures faster and with more motion blur; then fewer clips, so that it feels like a video.

frame    voice                      picture
0-35     At that point, (pause)     c_open: the user's five pictures on one fast blurred pan, each sharp for a frame or two, a negative between them
36-57    the only person            c_takes: a man walks alone, turning to his negative and back | one take
58-76    who could ever             he turns, a hand to his ear | one take
77-107   cancel Kanye (pause)       his face over the stadium, hand over his mouth, flickering to its negative, which holds on "Kanye"
100-107                             the squares open (12 x 7, the reel's own order)
100-150  was Kanye himself          c_himself: laughing, 2022 | the light comes up on him, 2026

v4: the picture as it was, and the words on it, in the type of the film's opening (tools/build.py): captions in Helvetica Neue Roman, the word
that counts in bold and skewed, the long phrase in the heavy serif rising word by word, the name in the large serif with the split of the lens.
They keep off his eyes: under them, beside him, on both sides of his face. Where the picture turns to its negative, the type turns black.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.abspath(os.path.join(HERE, '..', 'cancel-scene')); FPS, N = 30, 151
els, js = {'cam': [], 'top': []}, []
T = lambda n: f'{max(0.0, (n - 0.05) / FPS):.5f}'                                    # the host starts 0.25 of a frame early
span = lambda a, b: f'data-start="{a / FPS:.5f}" data-duration="{(b - a + (0.5 if b >= N else 0)) / FPS:.5f}"'
FULL = 'position:absolute;left:0;top:0;width:1920px;height:1080px;'
setp = lambda sel, n, **k: js.append(f'tl.set("{sel}",{json.dumps(k)},{T(n)});')
def img(layer, eid, src, a, b, extra=''): els[layer].append(f'<img id="{eid}" class="clip" src="assets/img/{src}" alt="" {span(a, b)} style="{FULL}{extra}">')

# ==== the pictures, the takes
for i, f, a, b in (('open', 'c_open', 0, 36), ('takes', 'c_takes', 36, 108)): els['cam'].append(f'<video id="{i}" class="clip" src="assets/clips/{f}.mp4" {span(a, b)} data-media-start="0" muted playsinline style="{FULL}object-fit:cover"></video>')

# ==== the squares (12 x 7; the reference's own order, frames 50-55), then the two videos
GRID = {50: ['............', '............', '............', '......W.....', '............', '............', '............'],
        51: ['............', '............', '....W.W.....', '.....WgW....', '............', '............', '............'],
        52: ['......W.....', '....W..W....', '....gWgW....', '....Wgnn....', '...WWWWW....', '....W.WW....', '......W.....'],
        53: ['....WWgW....', '..WWgWWg....', '..WWnnnnW...', '..WWnnnnWW..', '...ngnngW...', '..WWgWngW...', '...WW.g.....'],
        54: ['...WngngW...', '.WggnnnnWWW.', '.WnnnnnngWW.', '..nnnnnnnn..', '.WWnnnnnnW..', '.WgnnnnngW..', '..WggWnWWW..'],
        55: ['.WWgnnnnnW..', 'WgnnnnnnnngW', 'Wgnnnnnnnng.', 'gWnnnnnnnnWW', 'WnnnnnnnnnW.', '.gnnnnnnnnW.', 'WWnnnnnnggW.']}
CW, CH = 160, 1080 / 7
els['top'].append(f'<video id="himself" class="clip" src="assets/clips/c_himself.mp4" {span(100, N)} data-media-start="0" muted playsinline style="{FULL}object-fit:cover;z-index:14"></video>')
for n in range(100, 108):
    g = GRID[50 + int((n - 100) * .8 + 1e-6)]; cell = lambda r, c, col: f'<rect x="{c * CW}" y="{r * CH:.2f}" width="{CW}" height="{CH:.2f}" fill="{col}"/>'
    open_ = ''.join(f'M{c * CW} {r * CH:.2f}h{CW}v{CH:.2f}h-{CW}Z' for r in range(7) for c in range(12) if g[r][c] in 'ng') or 'M0 0h0v0h0Z'; js.append(f'tl.set("#himself",{{clipPath:"path(\'{open_}\')"}},{T(n)});')
    body = ''.join(cell(r, c, '#FDFAF3' if g[r][c] == 'W' else 'rgba(255,250,243,.20)') for r in range(7) for c in range(12) if g[r][c] in 'Wg') + ''.join(f'<path d="M{c * CW} 0V1080" />' for c in range(1, 12)) + ''.join(f'<path d="M0 {r * CH:.2f}H1920" />' for r in range(1, 7))
    els['top'].append(f'<svg id="sq{n}" class="clip" {span(n, n + 1)} viewBox="0 0 1920 1080" style="{FULL}z-index:15" stroke="rgba(236,232,240,.42)" stroke-width="1.6" fill="none">{body}</svg>')
setp('#himself', 108, clipPath='none')

# ==== the words
import sys
sys.path.insert(0, HERE); import build as B
Q = B.Scene('w', 0, N); f = lambda n: ('f', n); INKB, SHB = '#0b0b0b', 'none'; SHW = '0 1px 13px rgba(0,0,0,.55)'
def turn(t, n0, n1, black, big=False):                          # black on the frames whose picture is light behind it
    was = False
    for n in range(n0, n1):
        b = n in black
        if b == was: continue
        if big: Q.set(t + '-t', f(n), backgroundImage='linear-gradient(#0b0b0b,#0b0b0b)' if b else big); Q.set(t + '-r', f(n), opacity=0 if b else 1); Q.set(t + '-b', f(n), opacity=0 if b else 1)
        else: Q.set(t + '-t', f(n), color=INKB if b else B.INK, textShadow=SHB if b else SHW)
        was = b
def small(eid, txt, n0, n1, x, base, fam='HR', size=66, ls=-.095, skew=False, z=12, rise=False, black=()):
    Q.word(eid, txt, f(n0), f(n1), x=x, base=base, fam=fam, size=size, ls=ls, skew=skew, z=z); turn(eid, n0, n1, black)
    if rise:
        for j, (dy, o) in enumerate([(26, .35), (13, .7), (5, .92), (1.5, 1), (0, 1)]): Q.set(eid + '-t', f(n0 + j), y=dy, opacity=o)
def large(eid, txt, n0, n1, x, base, side, z, black=(), size=184, ls=-.05):
    """the opening's "Kanye / West": the large serif slides into place; the lens splits the end that is nearer to the edge of the frame"""
    w = B.tw(txt, 'W5', size, ls); L = side == 'l'; ang = 90 if L else 270; gx = max(120, 470 - x if L else x + w - 1450); parts = ''; grad = f'linear-gradient({ang}deg,rgb(200,250,200) 40px,#F4F4F0 {gx + 40:.0f}px)'; mask = f'linear-gradient({ang}deg,rgba(0,0,0,.42) 40px,transparent {gx + 40:.0f}px)'
    for tag, col, (ox, oy) in (('r', '#ff0000', (-8 if L else 8, -8)), ('b', '#0000ff', (7.5 if L else -7.5, 7.5))):
        parts += f'<div id="w-{eid}-{tag}" aria-hidden="true" data-layout-allow-overlap data-layout-allow-occlusion style="{Q.css("W5", size, ls, x + ox - 40, base + oy - 40, col, f"padding:40px;mix-blend-mode:plus-lighter;-webkit-mask-image:{mask};mask-image:{mask};")}">{txt}</div>'
    parts += f'<div id="w-{eid}-t" data-layout-allow-overlap data-layout-allow-occlusion style="{Q.css("W5", size, ls, x - 40, base - 40, "transparent", f"padding:40px;background-image:{grad};-webkit-background-clip:text;background-clip:text;")}">{txt}</div>'
    Q.box(eid, f(n0), f(n1), f'<div id="w-{eid}-m">{parts}</div>', z); turn(eid, n0, n1, black, grad)
    for k in range(14): Q.set(eid + '-m', f(n0 + k), x=round(24 * .74 ** k, 2) if k < 13 else 0, **({'opacity': 1 if n0 + k in black else {0: .62, 1: .8, 2: 1}[k]} if k < 3 else {}))
def shade(eid, n0, n1, cx, cy, rx, ry, a, z): Q.els.append(f'<div id="w-{eid}" class="clip" {Q.span(f(n0), f(n1))} style="{FULL}z-index:{z};background:radial-gradient({rx}px {ry}px at {cx}px {cy}px,rgba(0,0,0,{a}),rgba(0,0,0,{a * .55:.2f}) 45%,transparent)"></div>')

# "At that point"   under his eyes, still, while the pictures fly past
CB = 640; shade('sh1', 10, 31, 960, CB - 22, 330, 130, .50, 11); shade('sh2', 32, 36, 960, CB - 22, 330, 130, .42, 11)
g = 16; a, b = B.tw('At', 'HR', 66, -.095), B.tw('that', 'HR', 66, -.095); x = 960 - (a + g + b) / 2; small('at', 'At', 10, 19, x, CB); small('that', 'that', 13, 19, x + a + g, CB)
Q.glow('point', 'point', 19 / 1.875, f(36), cx=960, base=CB + 8, z=12); turn('point', 19, 36, (31,))
# "the only person | who could ever"   a column beside him
CX = 1470; WB = [36, 37] + list(range(45, 51)); small('the', 'the', 36, 58, CX + 3, 330, black=WB); small('only', 'only', 44, 58, CX + 3 + B.tw('the', 'HR', 66, -.095) + 17, 330, fam='HB', ls=-.056, skew=True, black=WB)
HV = dict(fam='W9', size=112, ls=-.06, rise=True); small('person', 'person', 51, 58, CX, 448, **HV)
for i, (t, n) in enumerate((('who', 60), ('could', 63), ('ever', 68))): small(t, t, n, 77, CX, 336 + 116 * i, black=(76,), **HV)
# "cancel | Kanye"   on both sides of his face; the squares wipe them away
NG = (77, 80, 83, 88, 89, 90, 92, 93, 94); LE, RS, LB = 640, 1280, 432; at = lambda t: LE - B.tw(t, 'W5', 184, -.05)
large('cancel', 'cancel', 77, 108, at('cancel'), LB, 'l', 10, NG); large('kanye', 'Kanye', 88, 108, RS, LB, 'r', 10, NG)
# "was Kanye | himself"   the same two places: the name changes sides
shade('sh3', 108, 125, 420, 372, 470, 230, .52, 19); small('was', 'was', 108, 114, LE - B.tw('was', 'HR', 66, -.095), LB, z=20)
large('kanye2', 'Kanye', 114, N, at('Kanye'), LB, 'l', 20); large('himself', 'himself', 125, N, RS, LB, 'r', 20)

body = ''
body += f'<div id="cam" style="{FULL}z-index:1">\n' + '\n'.join(els['cam']) + '\n</div>\n'
body += '\n'.join(els['top'] + Q.els) + '\n'
js += Q.js; FACE = ''.join(f"@font-face{{font-family:'{k}';src:url('assets/fonts/{B.FONT[k][0]}');font-display:block}}\n" for k in ('HR', 'HB', 'W5', 'W9'))
nl = '\n'
open(os.path.join(P, 'compositions', 'cancel.html'), 'w').write(f'''<template>
<style>
{FACE}#root{{position:absolute;inset:0;overflow:hidden;background:#000}}
#root *{{box-sizing:content-box}}
</style>
<div id="root" data-composition-id="cancel" data-width="1920" data-height="1080">
{body}</div>
<script>
const tl = gsap.timeline({{paused: true}});
{nl.join(js)}
window.__timelines = window.__timelines || {{}};
window.__timelines["cancel"] = tl;
</script>
</template>
''')
au = ''.join(f'<audio id="{i}" src="assets/audio/{f}" data-start="0" data-duration="{N / FPS:.5f}" data-volume="1" data-track-index="{t}"></audio>\n' for i, f, t in (('vo', 'vo.wav', 1), ('sfx', 'sfx.wav', 2)) if os.path.exists(os.path.join(P, 'assets/audio', f)))
open(os.path.join(P, 'index.html'), 'w').write(f'''<!doctype html>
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
<!-- Kanye West, "the only person who could ever cancel Kanye was Kanye himself". Written by tools/build_c.py; pictures by tools/prep_c.py, prep_c2.py and prep_c3.py; sound by tools/sound_c.py. -->
<div id="root" data-composition-id="main" data-start="0" data-duration="{N / FPS:.5f}" data-width="1920" data-height="1080" data-fps="30">
<div id="cancel" data-composition-id="cancel" data-composition-src="compositions/cancel.html" data-start="-0.00833" data-duration="{(N + .25) / FPS:.5f}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080"></div>
{au}</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
''')
for f, d in (('package.json', dict(name='kanye-cancel', private=True, type='module', scripts={k: f'npx --yes hyperframes@0.10.43 {v}' for k, v in (('dev', 'preview'), ('check', 'check'), ('render', 'render'))})), ('meta.json', dict(id='kanye-cancel', name='kanye-cancel', createdAt='2026-12-22T19:00:00.000Z')),
             ('hyperframes.json', json.load(open(os.path.join(HERE, '..', 'hyperframes.json'))))): open(os.path.join(P, f), 'w').write(json.dumps(d, indent=2) + '\n')
print('written', len(js), 'timeline lines,', sum(len(v) for v in els.values()), 'elements,', N, 'frames')
