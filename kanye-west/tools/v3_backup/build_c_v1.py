"""Writes cancel-scene/index.html and cancel-scene/compositions/cancel.html.     python3 -I tools/build_c.py
"At that point, the only person who could ever cancel Kanye was Kanye himself."  Voiceover 42.40-47.43 s, 151 frames at 30 fps.
Only what reel DhN2cd6ty4N does in 0:00-0:02 (24 fps): one portrait whose look flips through drawn and X-ray versions with a negative
between them, things rushing in from the edges, press flashes one frame long, a 12 x 7 grid whose squares go white, grey, then open on
a closer picture of the same man. No static, no glitch (the user, 22 Dec).

frame    voice                      picture
0-8                                 the portrait comes up through light, a leak, a black and white smear
9-35     At that point, (pause)     the user's five pictures, 4-6 frames each, in the reel's order
36-77    the only person who        the portrait; eight videos of Kanye rush in where the reel has hands with microphones
51 64    person, could              press flashes: the whole room, then its lower half
78       cancel                     the third flash; the videos are gone after it
79-94    cancel Kanye               the user's pictures again: X-ray, the moon, his name
95-107   (pause)                    the portrait alone, then the squares open
108-124  was Kanye                  2004, 2008, 2010, 2015, 2018, 2020: his eyes never move
125-150  himself                    the last stare
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.abspath(os.path.join(HERE, '..', 'cancel-scene')); FPS, N = 30, 151
SHADOW = '0 26px 80px rgba(0,0,0,.80),0 0 70px rgba(150,178,220,.16)'
els, js = {'cam': [], 'behind': [], 'man': [], 'front': [], 'top': []}, []
T = lambda n: f'{max(0.0, (n - 0.05) / FPS):.5f}'                                    # the host starts 0.25 of a frame early
span = lambda a, b: f'data-start="{a / FPS:.5f}" data-duration="{(b - a + (0.5 if b >= N else 0)) / FPS:.5f}"'
FULL = 'position:absolute;left:0;top:0;width:1920px;height:1080px;'
setp = lambda sel, n, **k: js.append(f'tl.set("{sel}",{json.dumps(k)},{T(n)});')
def img(layer, eid, src, a, b, extra=''): els[layer].append(f'<img id="{eid}" class="clip" src="assets/img/{src}" alt="" {span(a, b)} style="{FULL}{extra}">')

# ==== the portrait and its looks
for i in range(7): img('cam', f'in{i}', f'c_in{i}.jpg', i, i + 1)
LOOKS = [('smear', 'c_bw_smear.jpg', 7, 8), ('smear2', 'c_bw_smear2.jpg', 8, 9), ('blueprints', 'c_blueprints.jpg', 9, 14), ('moon', 'c_moon.jpg', 14, 18), ('neg1', 'c_neg1.jpg', 18, 19),
         ('halo', 'c_halo.jpg', 19, 23), ('xray', 'c_xray.jpg', 23, 29), ('neg2', 'c_neg2.jpg', 29, 30), ('ghost', 'c_bw_ghost.jpg', 30, 31), ('handwriting', 'c_handwriting.jpg', 31, 36),
         ('xray-b', 'c_xray.jpg', 79, 84), ('moon-b', 'c_moon.jpg', 84, 87), ('neg2-b', 'c_neg2.jpg', 87, 88), ('halo-b', 'c_halo.jpg', 88, 95)]
for eid, src, a, b in LOOKS: img('cam', eid, src, a, b)
img('cam', 'base', 'c_base.jpg', 36, 79); img('cam', 'base-b', 'c_base.jpg', 95, 108)
FLASH = [(51, 'late'), (64, 'half'), (78, 'full')]
for n, k in FLASH: img('cam', f'fl-{k}', f'c_flash_{k}.jpg', n, n + 1)
# he stands in front of the screens behind him: the same picture, cut out, through every state
spans = [(36, 51, 'base'), (51, 52, 'flash_late'), (52, 64, 'base'), (64, 65, 'flash_half'), (65, 78, 'base'), (78, 79, 'flash_full')]
for i, (a, b, k) in enumerate(spans): img('man', f'man{i}', f'c_man_{k}.png', a, b)

# ==== the screens: name, layer, centre, size, turn, tilt, comes from, in, dies, blur, where the half flash finds it
CARDS = [('shop', 'behind', (268, 146), (272, 170), 18, -4.0, (-620, -260), 41, 79, 1.5, 0), ('telethon', 'behind', (612, 226), (356, 344), 12, 2.4, (-190, -660), 39, 79, .5, 0),
         ('surface', 'behind', (1668, 150), (292, 170), -18, 3.6, (620, -260), 40, 79, 1.5, 0), ('tmz', 'behind', (1322, 212), (462, 289), -13, -2.2, (220, -660), 39, 79, .5, 0),
         ('sway', 'front', (262, 560), (640, 400), 27, -2.6, (-980, 60), 38, 79, 0, .55), ('drink', 'front', (520, 916), (560, 350), 16, 3.4, (-640, 640), 37, 79, 0, 1),
         ('vma', 'front', (1636, 548), (690, 432), -27, 2.4, (980, 60), 37, 79, 0, .55), ('x17', 'front', (1402, 918), (590, 369), -16, -3.4, (640, 640), 36, 79, 0, 1)]
for name, layer, (cx, cy), (w, h), ry, rz, (dx, dy), n0, n1, bl, hf in CARDS:
    f = f'mb-{name}'; off = n1
    fl = ''.join(f'<div id="{name}-f{n}" class="clip" {span(n, n + 1)} style="position:absolute;inset:0;z-index:2;background:{"linear-gradient(180deg,rgba(240,236,255,0) " + str(int((1 - hf) * 78)) + "%,rgba(240,236,255,.80) " + str(int((1 - hf) * 78) + 22) + "%)" if k == "half" else "rgba(240,236,255," + (".74" if k == "full" else ".58") + ")"}"></div>' for n, k in FLASH if not (k == 'half' and hf == 0))
    els[layer].append(f'''<svg width="0" height="0" style="position:absolute"><filter id="{f}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur id="{f}g" stdDeviation="0 0"/></filter></svg>
<div id="{name}-go" style="position:absolute;left:{cx - w / 2:.0f}px;top:{cy - h / 2:.0f}px;width:{w}px;height:{h}px;opacity:0"><div id="{name}-mb" style="position:absolute;inset:0"><div id="{name}-card" class="screen" style="{f"filter:blur({bl}px);" if bl else ""}">
<video id="{name}" class="clip" src="assets/clips/c_{name}.mp4" {span(n0, off)} data-media-start="0" muted playsinline style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:1"></video>{fl}<div class="rim"></div></div></div></div>''')
    js.append(f'gsap.set("#{name}-card",{{transformPerspective:1250,rotationY:{ry},rotationZ:{rz}}});')
    js.append(f'tl.fromTo("#{name}-go",{{x:{dx},y:{dy}}},{{x:0,y:0,duration:{17 / FPS:.4f},ease:"expo.out",immediateRender:false}},{T(n0)});')
    sx, sy = (1 if cx < 960 else -1), (1 if cy < 480 else -1); m = 1.0 if layer == 'front' else .55
    js.append(f'tl.fromTo("#{name}-mb",{{x:0,y:0,scale:1}},{{x:{sx * 9 * m:.0f},y:{sy * 5 * m:.0f},scale:1,duration:{(off - n0) / FPS:.4f},ease:"none",immediateRender:false}},{T(n0)});')
    setp(f'#{name}-go', n0, opacity=1); setp(f'#{name}-go', off, opacity=0)
    for k in range(11):                                                              # the shutter: half of the distance covered in the frame
        v = (1 - 2 ** (-10 / 17)) * 2 ** (-10 * k / 17); bx, by = abs(dx) * v * .145, abs(dy) * v * .145; bx, by = (bx, by) if k < 10 else (0, 0)
        js.append(f'tl.set("#{f}g",{{attr:{{stdDeviation:"{bx:.1f} {by:.1f}"}}}},{T(n0 + k)});')
        if k == 0: js.append(f'tl.set("#{name}-mb",{{filter:"url(#{f})"}},{T(n0)});')
        if k == 10: js.append(f'tl.set("#{name}-mb",{{filter:"none"}},{T(n0 + 10)});')

# ==== the light the screens throw on the room; the film grain
els['top'].append(f'<div id="spill" class="clip" {span(36, 79)} style="{FULL}z-index:11;opacity:0;mix-blend-mode:screen;background:radial-gradient(620px 520px at 16% 58%,rgba(120,146,190,.34),transparent 70%),radial-gradient(620px 520px at 84% 58%,rgba(120,146,190,.34),transparent 70%)"></div>')
js.append(f'tl.fromTo("#spill",{{opacity:0}},{{opacity:.55,duration:{12 / FPS:.4f},ease:"power2.out"}},{T(39)});')
els['top'].append(f'<div id="grain-w" class="clip" {span(36, 108)} style="{FULL}z-index:13;overflow:hidden;mix-blend-mode:overlay;opacity:.30"><img id="grain" src="assets/img/c_grain.png" alt="" data-layout-allow-overflow style="position:absolute;left:-160px;top:-120px;width:2240px;height:1320px;max-width:none"></div>')
for n, k in FLASH: setp('.screen', n, boxShadow='0 0 0 rgba(0,0,0,0)'); setp('.screen', n + 1, boxShadow=SHADOW)      # a flash leaves no soft shadows
for n in range(36, 108): setp('#grain', n, x=(n * 73) % 157 - 78, y=(n * 131) % 113 - 56)

# ==== the squares (12 x 7; the reference's own order, frames 50-55), then the years
GRID = {50: ['............', '............', '............', '......W.....', '............', '............', '............'],
        51: ['............', '............', '....W.W.....', '.....WgW....', '............', '............', '............'],
        52: ['......W.....', '....W..W....', '....gWgW....', '....Wgnn....', '...WWWWW....', '....W.WW....', '......W.....'],
        53: ['....WWgW....', '..WWgWWg....', '..WWnnnnW...', '..WWnnnnWW..', '...ngnngW...', '..WWgWngW...', '...WW.g.....'],
        54: ['...WngngW...', '.WggnnnnWWW.', '.WnnnnnngWW.', '..nnnnnnnn..', '.WWnnnnnnW..', '.WgnnnnngW..', '..WggWnWWW..'],
        55: ['.WWgnnnnnW..', 'WgnnnnnnnngW', 'Wgnnnnnnnng.', 'gWnnnnnnnnWW', 'WnnnnnnnnnW.', '.gnnnnnnnnW.', 'WWnnnnnnggW.']}
CW, CH = 160, 1080 / 7
els['top'].append(f'<video id="years" class="clip" src="assets/clips/c_years.mp4" {span(100, N)} data-media-start="0" muted playsinline style="{FULL}object-fit:cover;z-index:14"></video>')
for n in range(100, 108):
    g = GRID[50 + int((n - 100) * .8 + 1e-6)]; cell = lambda r, c, col: f'<rect x="{c * CW}" y="{r * CH:.2f}" width="{CW}" height="{CH:.2f}" fill="{col}"/>'
    open_ = ''.join(f'M{c * CW} {r * CH:.2f}h{CW}v{CH:.2f}h-{CW}Z' for r in range(7) for c in range(12) if g[r][c] in 'ng') or 'M0 0h0v0h0Z'; js.append(f'tl.set("#years",{{clipPath:"path(\'{open_}\')"}},{T(n)});')
    body = ''.join(cell(r, c, '#FBF9FD' if g[r][c] == 'W' else 'rgba(255,250,255,.20)') for r in range(7) for c in range(12) if g[r][c] in 'Wg') + ''.join(f'<path d="M{c * CW} 0V1080" />' for c in range(1, 12)) + ''.join(f'<path d="M0 {r * CH:.2f}H1920" />' for r in range(1, 7))
    els['top'].append(f'<svg id="sq{n}" class="clip" {span(n, n + 1)} viewBox="0 0 1920 1080" style="{FULL}z-index:15" stroke="rgba(236,232,240,.42)" stroke-width="1.6" fill="none">{body}</svg>')
setp('#years', 108, clipPath='none')
# the portrait does not move: no push, no zoom (the reference's holds still too; the user dislikes a constant zoom)

org = 'transform-origin:49.4% 41.9%;'; body = ''
for k, z in (('cam', 1), ('behind', 2), ('man', 3), ('front', 4)): body += f'<div id="{k}" data-layout-allow-overflow style="{FULL}z-index:{z};{org if k in ("cam", "man") else ""}">\n' + '\n'.join(els[k]) + '\n</div>\n'
body += '\n'.join(els['top']) + '\n'
nl = '\n'
open(os.path.join(P, 'compositions', 'cancel.html'), 'w').write(f'''<template>
<style>
#root{{position:absolute;inset:0;overflow:hidden;background:#000}}
#root *{{box-sizing:border-box}}
.screen{{position:absolute;inset:0;overflow:hidden;background:#050506;box-shadow:{SHADOW}}}
.rim{{position:absolute;inset:0;z-index:4;border:1px solid rgba(255,255,255,.13);background:radial-gradient(120% 120% at 50% 46%,rgba(0,0,0,0) 52%,rgba(2,4,8,.62) 100%)}}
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
<!-- Kanye West, "the only person who could ever cancel Kanye was Kanye himself". Written by tools/build_c.py; pictures by tools/prep_c.py; sound by tools/sound_c.py. -->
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
