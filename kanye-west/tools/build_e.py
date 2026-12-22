"""Writes part2-alt/index.html and part2-alt/compositions/alt.html: the other version of part 2, after reel DhOLgC5NHF6.
    python3 -I tools/build_e.py            pictures: prep_e.py, sound: sound_e.py
Film frames 414-662 at 30 fps (voiceover 13.80-22.10 s); the composition starts at 0. The reel's own words, sizes and moves, measured:
"So" and the year in Helvetica Neue Bold (108 and 432 px of 1080, tracking -.02 em), captions in Roman, 52 px, -.03 em, dead centre, changed
by a hard switch; all of it a quarter larger here, since our frame is wider. The year glides in from the left on a long tail and never stops."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.abspath(os.path.join(HERE, '..', 'part2-alt')); FPS, F0, F1 = 30, 414, 663; N = F1 - F0
els, js = [], []; T = lambda n: f'{max(0.0, (n - F0 - .05) / FPS):.5f}'                                    # the host starts 0.25 of a frame early
down = lambda x: f'{math.floor(x * 1e5 + 1e-6) / 1e5:.5f}'                                                       # rounded down: 4.56667 for 4.566666... shows a clip one frame late
span = lambda a, b: f'data-start="{down((a - F0) / FPS)}" data-duration="{(b - a + (.5 if b >= F1 else 0)) / FPS:.5f}"'
FULL = 'position:absolute;left:0;top:0;width:1920px;height:1080px;'; setp = lambda sel, n, **k: js.append(f'tl.set("{sel}",{json.dumps(k)},{T(n)});')
img = lambda i, src, a, b, z=1: els.append(f'<img id="{i}" class="clip" src="assets/img/{src}" alt="" {span(a, b)} style="{FULL}z-index:{z}">')
vid = lambda i, a, b: els.append(f'<video id="{i}" class="clip" src="assets/clips/e_{i}.mp4" {span(a, b)} data-media-start="0" muted playsinline style="{FULL}object-fit:cover;z-index:2"></video>')
def blurbox(i): els.append(f'<svg width="0" height="0" style="position:absolute"><filter id="mb-{i}" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur id="mb-{i}g" stdDeviation="0 0"/></filter></svg>')
def word(i, t, a, b, size, base, fam='HNB', ls=-.02, col='#0b0c0f', z=3): els.append(f'<div id="{i}" class="clip" {span(a, b)} style="{FULL}z-index:{z}"><div id="{i}-t" class="w" style="font-family:{fam};font-size:{size}px;letter-spacing:{ls}em;text-indent:{ls}em;line-height:{size}px;top:{base - size * .853:.1f}px;color:{col}">{t}</div></div>')

# ---- 414-455   the flash, the pale page, "Back", "in" flickering, the year gliding in
img('last', 'e_last.jpg', 414, 415); img('page', 'e_page.png', 415, 456); els.append(f'<div id="lit" class="clip" {span(415, 416)} style="{FULL}z-index:4;background:linear-gradient(90deg,rgba(255,255,255,0) 33.5%,rgba(255,255,255,.62) 33.6%)"></div>')
blurbox('back'); word('back', 'Back', 416, 423, 135, 588)
for k, (y, b) in enumerate(((30, 5), (20, 3), (13, 1.6), (8, .8), (4, 0), (1.5, 0), (0, 0))): setp('#back-t', 416 + k, y=y); js.append(f'tl.set("#mb-backg",{{attr:{{stdDeviation:"0 {b}"}}}},{T(416 + k)});')
setp('#back-t', 416, filter='url(#mb-back)'); setp('#back-t', 420, filter='none')
blurbox('in')
for k, (n, y, b) in enumerate(((423, 42, 7), (425, 14, 2), (427, 2, 0))): word(f'in{k}', 'in', n, n + 1, 135, 588); setp(f'#in{k}-t', n, y=y, **({'filter': 'url(#mb-in)'} if b else {})); js.append(f'tl.set("#mb-ing",{{attr:{{stdDeviation:"0 {b}"}}}},{T(n)});')
blurbox('year'); els.append(f'<svg width="0" height="0" style="position:absolute"><filter id="soft"><feGaussianBlur stdDeviation="5"/></filter></svg>'); word('year0', '2002', 428, 429, 540, 730); word('year', '2002', 430, 455, 540, 730)
off = lambda k: -(1053 * .8937 ** k + 333 * math.exp(-k / 2))
for n in [428] + list(range(430, 455)):
    k = n - 428; v = abs(off(k + .5) - off(k - .5)); s = '#year0-t' if n == 428 else '#year-t'; setp(s, n, x=round(off(k), 1), **({'filter': 'url(#mb-year)'} if n in (428, 430) else {})); js.append(f'tl.set("#mb-yearg",{{attr:{{stdDeviation:"{v * .8 / 3.46:.1f} 0"}}}},{T(n)});')

# ---- 456-662   nine shots, in the reel's order
vid('bench', 456, 471); vid('bear', 471, 496); vid('door', 496, 517)
vid('polo', 517, 551)                          # two black doors close on him: slowly while he says it, then to a slit
for side in 'lr': els.append(f'<div id="door-{side}" class="clip" {span(517, 551)} style="{FULL}z-index:3"><div id="door-{side}-p" class="panel" style="{"right" if side == "l" else "left"}:100%"></div></div>')
slit = lambda n: 1240 - (n - 517) * 26.1 if n < 542 else 99 * math.exp(-(n - 542) / 6.0)
for n in range(517, 551): w = slit(n); setp('#door-l-p', n, x=round(960 - w / 2, 1)); setp('#door-r-p', n, x=round(-960 + w / 2, 1))
vid('crew', 551, 562); vid('trio', 562, 579); vid('stereo', 579, 607); vid('him', 607, 634); vid('note', 634, 663)
CAP = [('this', 456, 463), ('college', 463, 473), ('dropout', 473, 486), ('walks', 486, 494), ('into', 494, 500), ('Roc-A-Fella', 500, 517), ('in a', 517, 524), ('pink', 524, 533), ('polo', 533, 551), ('in front of', 551, 562), ('street', 562, 571), ('guys', 571, 578),
       ('who', 578, 582), ('want', 582, 586), ('his', 586, 591), ('beats', 591, 607), ('not', 607, 613), ('him', 613, 635), ('So', 635, 639), ('he calls', 639, 649), ('the', 649, 654), ('album', 654, 663)]
for k, (t, a, b) in enumerate(CAP): word(f'c{k:02d}', t, a, b, 64, 549, 'HNR', -.03, '#fff', 6)

# ---- the flash: for one frame the left 66 % of the old picture is its own negative
for i, x, w, bg, col in (('neg', 0, 1268, '#070708', '#f3f8fa'), ('pos', 1268, 652, 'none', '#0b0c0f')):               # the number itself: the page's negative on the left, the page on the right, one word across both
    els.append(f'<div id="{i}455" class="clip" {span(455, 456)} data-layout-allow-overflow style="position:absolute;left:{x}px;top:0;width:{w}px;height:1080px;overflow:hidden;z-index:9;background:{bg}"><div class="w" data-layout-allow-overflow style="left:{-x}px;font-family:HNB;font-size:540px;letter-spacing:-.02em;text-indent:-.02em;line-height:540px;top:{730 - 540 * .853:.1f}px;color:{col};transform:translateX({off(27):.1f}px);filter:url(#soft)">2002</div></div>')
for n in (414, 606): els.append(f'<div id="neg{n}" class="clip" {span(n, n + 1)} style="position:absolute;left:0;top:0;width:1268px;height:1080px;z-index:9;background:#fff;mix-blend-mode:difference"></div>')

nl = '\n'
open(os.path.join(P, 'compositions', 'alt.html'), 'w').write(f'''<template>
<style>
@font-face{{font-family:HNB;src:url(assets/fonts/HelveticaNeue-Bold.otf)}}
@font-face{{font-family:HNR;src:url(assets/fonts/HelveticaNeue-Roman.otf)}}
#root{{position:absolute;inset:0;overflow:hidden;background:#000}}
#root *{{box-sizing:border-box}}
.w{{position:absolute;left:0;width:1920px;text-align:center;white-space:nowrap}}
.panel{{position:absolute;top:0;width:1920px;height:1080px;background:#000;box-shadow:0 0 16px 7px #000}}
</style>
<div id="root" data-composition-id="alt" data-width="1920" data-height="1080">
{nl.join(els)}
</div>
<script>
const tl = gsap.timeline({{paused: true}});
{nl.join(js)}
window.__timelines = window.__timelines || {{}};
window.__timelines["alt"] = tl;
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
<!-- Kanye West, "Back in 2002 ... So he calls the album", the version after reel DhOLgC5NHF6. Written by tools/build_e.py; pictures by tools/prep_e.py; sound by tools/sound_e.py. -->
<div id="root" data-composition-id="main" data-start="0" data-duration="{N / FPS:.5f}" data-width="1920" data-height="1080" data-fps="30">
<div id="alt" data-composition-id="alt" data-composition-src="compositions/alt.html" data-start="-0.00833" data-duration="{(N + .25) / FPS:.5f}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080"></div>
{au}</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
''')
for f, d in (('package.json', dict(name='kanye-part2-alt', private=True, type='module', scripts={k: f'npx --yes hyperframes@0.10.43 {v}' for k, v in (('dev', 'preview'), ('check', 'check'), ('render', 'render'))})), ('meta.json', dict(id='kanye-part2-alt', name='kanye-part2-alt', createdAt='2026-12-22T22:00:00.000Z')), ('hyperframes.json', json.load(open(os.path.join(HERE, '..', 'hyperframes.json'))))): open(os.path.join(P, f), 'w').write(json.dumps(d, indent=2) + '\n')
print('written', len(js), 'timeline lines,', len(els), 'elements,', N, 'frames')
