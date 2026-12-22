"""Writes cancel-scene/index.html and cancel-scene/compositions/cancel.html.     python3 -I tools/build_c.py
"At that point, the only person who could ever cancel Kanye was Kanye himself."  Voiceover 42.40-47.43 s, 151 frames at 30 fps.
v2, the user's notes on v1: the flips stay to the end of "At that point"; the floating screens and the second run of pictures are gone; from
there to "cancel Kanye" a fast black and white montage of the Drive's concert edits, like issa_rho's at 8-9.6 s; the white squares stay;
"Kanye himself" is three videos, no pictures.

frame    voice                      picture
0-8                                 the portrait comes up through light, a leak, a black and white smear
9-35     At that point, (pause)     the user's five pictures, 4-6 frames each (reel DhN2cd6ty4N)
36-76    the only person who        c_montage: ten shots, 2-5 frames each, on one pan, with a long shutter, glow, negatives
         could ever
77-107   cancel Kanye (pause)       his face over the stadium, hand over his mouth, flickering to its negative, which holds on "Kanye"
100-107                             the squares open (12 x 7, the reel's own order)
100-150  was Kanye himself          c_himself: 2002 | 2022 | 2026
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.abspath(os.path.join(HERE, '..', 'cancel-scene')); FPS, N = 30, 151
els, js = {'cam': [], 'top': []}, []
T = lambda n: f'{max(0.0, (n - 0.05) / FPS):.5f}'                                    # the host starts 0.25 of a frame early
span = lambda a, b: f'data-start="{a / FPS:.5f}" data-duration="{(b - a + (0.5 if b >= N else 0)) / FPS:.5f}"'
FULL = 'position:absolute;left:0;top:0;width:1920px;height:1080px;'
setp = lambda sel, n, **k: js.append(f'tl.set("{sel}",{json.dumps(k)},{T(n)});')
def img(layer, eid, src, a, b, extra=''): els[layer].append(f'<img id="{eid}" class="clip" src="assets/img/{src}" alt="" {span(a, b)} style="{FULL}{extra}">')

# ==== the portrait and its looks
for i in range(7): img('cam', f'in{i}', f'c_in{i}.jpg', i, i + 1)
LOOKS = [('smear', 'c_bw_smear.jpg', 7, 8), ('smear2', 'c_bw_smear2.jpg', 8, 9), ('blueprints', 'c_blueprints.jpg', 9, 14), ('moon', 'c_moon.jpg', 14, 18), ('neg1', 'c_neg1.jpg', 18, 19),
         ('halo', 'c_halo.jpg', 19, 23), ('xray', 'c_xray.jpg', 23, 29), ('neg2', 'c_neg2.jpg', 29, 30), ('ghost', 'c_bw_ghost.jpg', 30, 31), ('handwriting', 'c_handwriting.jpg', 31, 36)]
for eid, src, a, b in LOOKS: img('cam', eid, src, a, b)
els['cam'].append(f'<video id="montage" class="clip" src="assets/clips/c_montage.mp4" {span(36, 108)} data-media-start="0" muted playsinline style="{FULL}object-fit:cover"></video>')

# ==== the squares (12 x 7; the reference's own order, frames 50-55), then the three videos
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

body = ''
body += f'<div id="cam" style="{FULL}z-index:1">\n' + '\n'.join(els['cam']) + '\n</div>\n'
body += '\n'.join(els['top']) + '\n'
nl = '\n'
open(os.path.join(P, 'compositions', 'cancel.html'), 'w').write(f'''<template>
<style>
#root{{position:absolute;inset:0;overflow:hidden;background:#000}}
#root *{{box-sizing:border-box}}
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
<!-- Kanye West, "the only person who could ever cancel Kanye was Kanye himself". Written by tools/build_c.py; pictures by tools/prep_c.py and prep_c2.py; sound by tools/sound_c.py. -->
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
