#!/usr/bin/env python3
"""Make one B-roll text video for Pulkit Saini: his B-roll, plain white Helvetica-style text, one grade.

  python3 -I tools/make.py "first line | second line" [options]

Text: cards are separated by "|" or new lines; each card is on screen in turn. Inside a card, "//" forces a
line break. The first card is on screen from frame 0, so it is also the thumbnail.

Options
  --layout single|two|montage|auto   one clip, two clips, or a montage (auto: by the number of cards)
  --clips a,b,c                      use these selects (ids from catalogue/selects.json) in this order
  --avoid a,b                        never use these selects
  --duration S                       total length in seconds (default: from reading time)
  --grade NAME                       a look from catalogue/grades.json (default: its "default")
  --text-y PX                        centre of the text block, px from the top (default: the darkest band)
  --size PX                          text size (default 60)
  --style auto|plain|shadow          plain white text, or with a faint soft shadow (never a stroke or box);
                                     auto (default): the shadow only when the footage behind the text is bright
  --name SLUG                        file name (default: from the text)
  --seed N                           changes which clips and moments are picked (default 0)
  --no-render                        write index.html and videos/<slug>.html only
  --dry                              print the plan only

Writes index.html (the root composition), keeps a copy in videos/<slug>.html, applies the grade with
`hyperframes media-treatment`, runs `hyperframes check`, renders renders/<slug>.mp4 and logs the clips it
used in catalogue/usage.json so the next video picks different ones.
Re-render an earlier one: python3 -I tools/make.py --rerender SLUG
"""
import argparse
import hashlib
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.path.join(ROOT, 'catalogue')
HF = ['node', os.path.expanduser('~/.claude/skills/hyperframes/scripts/plugin-cli.mjs')]
if not os.path.exists(HF[1]):
    HF = ['npx', '--yes', 'hyperframes@0.10.46']
W, H, FPS = 1080, 1920, 30
BRIGHT_SKIP = 0.76  # automatic picks skip clips brighter than this in every text band (name them to use them)
SHADOW_OVER = 0.6   # with --style auto, a faint shadow goes on when the text band is brighter than this
RATING = {'A': 3.0, 'A-': 2.5, 'B+': 2.0, 'B': 1.2, 'B-': 0.5, 'C': -2}

# Words in the text -> tags in the catalogue. Kept small and literal on purpose.
WORD_TAGS = {
    'client': ['clients', 'calls', 'sales', 'business'], 'customer': ['clients', 'calls', 'business'],
    'call': ['calls', 'phone'], 'sell': ['sales', 'calls'], 'sales': ['sales', 'calls'], 'pitch': ['sales', 'calls'],
    'agency': ['agency', 'team', 'office'], 'team': ['team', 'agency'], 'hire': ['team', 'agency'], 'hiring': ['team'],
    'people': ['team'], 'talent': ['team'], 'office': ['office', 'team'],
    'money': ['money', 'luxury'], 'cash': ['money'], 'rich': ['luxury', 'money', 'car'], 'price': ['money'],
    'pricing': ['money'], 'budget': ['money'], 'revenue': ['growth', 'numbers'], 'grow': ['growth', 'strategy'],
    'growth': ['growth', 'strategy'], 'scale': ['growth', 'strategy'],
    'discipline': ['discipline', 'gym'], 'consistent': ['consistency', 'discipline'], 'gym': ['gym'],
    'health': ['health', 'gym'], 'habit': ['discipline'],
    'think': ['thinking'], 'idea': ['thinking', 'planning'], 'plan': ['planning', 'strategy'], 'strategy': ['strategy'],
    'decide': ['thinking'], 'decision': ['thinking'], 'learn': ['thinking', 'work'], 'icp': ['strategy', 'planning'],
    'stress': ['stress', 'struggle'], 'hard': ['struggle', 'grind'], 'fail': ['struggle', 'reflection'],
    'problem': ['problem', 'struggle'], 'wrong': ['struggle', 'reflection'], 'lonely': ['alone', 'reflection'],
    'alone': ['alone', 'reflection'], 'quiet': ['calm', 'reflection'], 'patience': ['patience', 'calm'],
    'wait': ['patience', 'reflection'], 'time': ['reflection', 'patience'],
    'travel': ['travel'], 'freedom': ['freedom', 'travel'], 'free': ['freedom'], 'life': ['lifestyle', 'travel'],
    'world': ['travel'], 'walk': ['walk'],
    'creative': ['content', 'creator'], 'content': ['content', 'creator', 'filming'], 'creator': ['creator', 'content'],
    'ai': ['content', 'work'], 'claude': ['work', 'content'], 'podcast': ['podcast'], 'design': ['work', 'content'],
    'start': ['start', 'morning'], 'begin': ['start'], 'first': ['start'], 'morning': ['morning', 'start'],
    'night': ['night'], 'late': ['night', 'grind'], 'grind': ['grind', 'work'], 'work': ['work', 'focus'],
    'build': ['work', 'grind'], 'focus': ['focus'], 'business': ['business', 'work', 'agency'],
    'car': ['car'], 'drive': ['drive', 'car'],
}


def load(name, default):
    p = os.path.join(CAT, name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


def slugify(text):
    s = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')
    return s[:48].rstrip('-') or 'video'


def cards_from(text):
    parts = [p.strip() for p in re.split(r'\s*\|\s*|\n+', text) if p.strip()]
    return parts


def words_of(card):
    return len(card.replace('//', ' ').split())


def hold_for(card):
    return max(2.2, 0.8 + 0.36 * words_of(card))


def jitter(*keys):
    h = hashlib.sha1('|'.join(map(str, keys)).encode()).hexdigest()
    return int(h[:8], 16) / 0xFFFFFFFF


def tags_for(text):
    want = {}
    for w in re.findall(r"[a-z0-9']+", text.lower()):
        w = w.strip("'")
        stems = [w, w.rstrip('s'), re.sub(r'(ing|ed)$', '', w)]
        for s in stems:
            for t in WORD_TAGS.get(s, []):
                want[t] = want.get(t, 0) + 1
    return want


def score(sel, want, usage, seed):
    s = RATING.get(sel['rating'], 0)
    s += 1.5 * sum(want.get(t, 0) for t in sel['tags'])
    s -= 1.6 * usage.get(sel['id'], 0)
    if 'lowres' in sel['tags']:
        s -= 2.5
    if sel.get('band_luma'):                    # darker behind the text reads better with plain white type
        s -= 3.0 * max(0.0, min(sel['band_luma'].values()) - 0.6)
    s += 0.9 * jitter(seed, sel['id'])
    return s


def length(sel):
    return sel['out'] - sel['in']


def pick(selects, want, usage, seed, n, need, avoid, prefer_fps60=False):
    """n clips from different sources, each at least `need` seconds long (after any slow-down)."""
    pool = [s for s in selects if s['id'] not in avoid and s['rating'] != 'C' and not s.get('private')
            and min((s.get('band_luma') or {'x': 0}).values()) <= BRIGHT_SKIP]
    ranked = sorted(pool, key=lambda s: -score(s, want, usage, seed))
    out, srcs = [], set()
    for s in ranked:
        if s['src'] in srcs:
            continue
        max_slow = 0.5 if s.get('fps', 30) >= 50 else 0.8
        if length(s) / max_slow < need:
            continue
        out.append(s)
        srcs.add(s['src'])
        if len(out) == n:
            break
    return out


def plan(args, selects, usage):
    cards = cards_from(args.text)
    if not cards:
        sys.exit('No text given.')
    holds = [hold_for(c) for c in cards]
    holds[-1] += 0.8
    total = sum(holds)
    if args.duration:
        k = args.duration / total
        holds = [h * k for h in holds]
        total = args.duration
    total = round(total * FPS) / FPS
    layout = args.layout
    if layout == 'auto':
        layout = 'single' if len(cards) == 1 else 'two' if len(cards) == 2 else 'montage'
    by_id = {s['id']: s for s in selects}
    want = tags_for(args.text)
    avoid = set(filter(None, (args.avoid or '').split(',')))
    if layout == 'single':
        n, seg_lens = 1, [total]
    elif layout == 'two':
        if len(cards) >= 2:
            cut = holds[0] if len(cards) == 2 else min(
                (sum(holds[:i]) for i in range(1, len(cards))), key=lambda x: abs(x - total / 2))
        else:
            cut = total / 2
        cut = round(cut * FPS) / FPS
        n, seg_lens = 2, [cut, total - cut]
    else:
        n = max(3, round(total / 1.6))
        base = total / n
        seg_lens, acc = [], 0.0
        for i in range(n):          # a gentle uneven rhythm: 0.9x, 1.1x, ...
            ln = base * (0.9 if i % 2 == 0 else 1.1)
            if i == n - 1:
                ln = total - acc
            ln = round(ln * FPS) / FPS
            seg_lens.append(ln)
            acc += ln
    if args.clips:
        chosen = [by_id[c] for c in args.clips.split(',') if c in by_id]
        missing = [c for c in args.clips.split(',') if c not in by_id]
        if missing:
            sys.exit('Unknown select id(s): ' + ', '.join(missing) + '. See catalogue/CATALOGUE.md.')
        if len(chosen) < n:      # fill the rest automatically
            chosen += pick(selects, want, usage, args.seed, n - len(chosen), max(seg_lens), avoid | {c['id'] for c in chosen})
        chosen = chosen[:n]
        if layout != 'montage':
            n = len(chosen)
    else:
        chosen = pick(selects, want, usage, args.seed, n, max(seg_lens) if layout != 'montage' else 1.2, avoid)
    if len(chosen) < n:
        sys.exit(f'Only {len(chosen)} clips are long enough for this layout; try --layout montage or shorter text.')
    segs, t = [], 0.0
    for i, (sel, ln) in enumerate(zip(chosen, seg_lens)):
        L = length(sel)
        rate = 1.0
        if L < ln:                                      # slow it down rather than run out of footage
            rate = max(0.5 if sel.get('fps', 30) >= 50 else 0.8, L / ln)
        span = ln * rate
        room = max(0.0, L - span)
        if layout == 'montage':                          # a different moment each time the clip is used
            start = room * (0.15 + 0.7 * jitter(args.seed, sel['id'], usage.get(sel['id'], 0)))
        else:
            start = room * 0.15 if room > 0 else 0.0
        segs.append({'id': sel['id'], 'start': round(t, 4), 'dur': round(ln, 4), 'media_start': round(start, 3),
                     'rate': round(rate, 3), 'bands': sel.get('band_luma') or {}})
        t += ln
    # Put the text where the footage is darkest, across every clip in the video (weighted by time on screen).
    text_y, band = args.text_y, None
    bands = sorted({b for s in segs for b in s['bands']})
    if bands:
        weighted = {b: sum(s['bands'].get(b, 1.0) * s['dur'] for s in segs) / total for b in bands}
        if text_y is None:
            band = min(weighted, key=weighted.get)
            text_y = int(band)
        else:
            band = min(bands, key=lambda b: abs(int(b) - text_y))
        for s in segs:
            s['luma'] = s['bands'].get(band)
        band_luma = weighted[band]
    else:
        band_luma = None
    if text_y is None:
        text_y = 900
    shadow = args.style == 'shadow' or (args.style == 'auto' and band_luma is not None and band_luma > SHADOW_OVER)
    card_times, t = [], 0.0
    for c, h in zip(cards, holds):
        card_times.append({'text': c, 'start': round(t, 4), 'dur': round(h, 4)})
        t += h
    return {'layout': layout, 'total': total, 'segments': segs, 'cards': card_times, 'text_y': text_y,
            'band_luma': band_luma, 'shadow': shadow}


def card_html(i, card, size):
    lines = [html.escape(x.strip()) for x in card['text'].split('//') if x.strip()]
    inner = ''.join(f'<span class="ln">{x}</span>' for x in lines)   # each forced line balances on its own
    return (f'    <div id="card{i + 1}" class="clip card" data-start="{card["start"]:.4f}" data-duration="{card["dur"]:.4f}" '
            f'data-track-index="2">\n        <p id="card{i + 1}-text" style="font-size:{size}px">{inner}</p>\n      </div>')


def build_html(p, args, slug):
    """Returns (index.html, compositions/text.html)."""
    vids = []
    for i, s in enumerate(p['segments']):
        rate = f' data-playback-rate="{s["rate"]}"' if s['rate'] != 1.0 else ''
        vids.append(f'      <video id="v{i + 1}" class="clip" src="assets/selects/{s["id"]}.mp4" data-start="{s["start"]:.4f}" '
                    f'data-duration="{s["dur"]:.4f}" data-media-start="{s["media_start"]:.3f}"{rate} data-track-index="{i % 2}" '
                    f'muted playsinline></video>')
    plain = ' | '.join(c['text'] for c in p['cards'])
    index = f'''<!doctype html>
<!-- Made by tools/make.py: {html.escape(slug)} -->
<!-- text: {html.escape(plain).replace('--', '- -')} -->
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; }}
      #ground {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; background: #000; }}
      video {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      #text {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; z-index: 10; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{p["total"]:.4f}" data-width="{W}" data-height="{H}">
      <div id="ground"></div>
{chr(10).join(vids)}
      <div id="text" data-composition-id="text" data-composition-src="compositions/text.html" data-start="0"
        data-duration="{p["total"]:.4f}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.set({{}}, {{}}, {p["total"]:.4f});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
    cards = [card_html(i, c, args.size) for i, c in enumerate(p['cards'])]
    tweens = []
    n = len(p['cards'])
    for i, c in enumerate(p['cards']):
        sel = f'#card{i + 1}-text'
        if i > 0:
            tweens.append(f'    tl.fromTo("{sel}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35, ease: "sine.out" }}, {c["start"]:.4f});')
        if i < n - 1:
            tweens.append(f'    tl.to("{sel}", {{ opacity: 0, duration: 0.2, ease: "sine.in" }}, {c["start"] + c["dur"] - 0.2:.4f});')
    text_top = p['text_y']
    shadow = ' text-shadow: 0 0 28px rgba(0, 0, 0, 0.35), 0 2px 10px rgba(0, 0, 0, 0.25);' if p['shadow'] else ''
    scene = f'''<template>
  <style>
    @font-face {{ font-family: "Heros"; src: url("assets/fonts/TeXGyreHeros-Regular.woff2") format("woff2"); font-weight: 400; }}
    @font-face {{ font-family: "Heros"; src: url("assets/fonts/TeXGyreHeros-Bold.woff2") format("woff2"); font-weight: 700; }}
    #root {{ position: absolute; inset: 0; --ink: #ffffff; --font-text: "Heros", "Helvetica Neue", Helvetica, Arial, sans-serif; }}
    #root .card {{ position: absolute; left: 0; top: {text_top - 300}px; width: {W}px; height: 600px; display: flex;
                  align-items: center; justify-content: center; }}
    #root .card p {{ width: 720px; text-align: center; color: var(--ink); font-family: var(--font-text); font-weight: 400;
                    line-height: 1.28; letter-spacing: -0.005em;{shadow} }}
    #root .card .ln {{ display: block; text-wrap: balance; }}
  </style>
  <div id="root" data-composition-id="text" data-width="{W}" data-height="{H}">
{chr(10).join(cards)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tweens)}
    tl.set({{}}, {{}}, {p["total"]:.4f});
    window.__timelines["text"] = tl;
  </script>
</template>
'''
    return index, scene


def run(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kw)


def apply_grade(p, grade_name):
    grades = load('grades.json', {})
    name = grade_name or grades.get('default')
    g = grades.get('looks', {}).get(name)
    if not g:
        print(f'(no grade "{name}" in catalogue/grades.json; leaving the footage as it is)')
        return name
    bright = grades.get('bright_fix', {})
    lo, hi = bright.get('from_luma', 2), bright.get('full_at_luma', 3)
    for i, s in enumerate(p['segments']):
        look = json.loads(json.dumps(g))
        k = 0.0 if s.get('luma') is None else min(1.0, max(0.0, (s['luma'] - lo) / max(1e-6, hi - lo)))
        if k > 0:   # bright behind the text (white walls, sand, grey sky): pull the clip down in proportion
            adj = look.setdefault('adjust', {})
            for key, v in bright.get('adjust', {}).items():
                adj[key] = round(adj.get(key, 0) + v * k, 3)
        r = run(HF + ['media-treatment', '--selector', f'#v{i + 1}', '--grading', json.dumps(look), '--apply', '--json'])
        if r.returncode != 0 or '"ok":false' in r.stdout.replace(' ', ''):
            print('media-treatment failed on', s['id'], (r.stdout + r.stderr)[-400:])
    return name


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('text', nargs='?', default='')
    ap.add_argument('--layout', default='auto', choices=['auto', 'single', 'two', 'montage'])
    ap.add_argument('--clips')
    ap.add_argument('--avoid')
    ap.add_argument('--duration', type=float)
    ap.add_argument('--grade')
    ap.add_argument('--text-y', type=int, default=None)
    ap.add_argument('--size', type=int, default=60)
    ap.add_argument('--style', dest='style', default='auto', choices=['auto', 'plain', 'shadow'],
                    help='plain white; or a faint soft shadow; auto: the shadow only where the footage is bright')
    ap.add_argument('--name')
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--no-render', action='store_true')
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--rerender')
    args = ap.parse_args()
    os.makedirs(os.path.join(ROOT, 'videos'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'renders'), exist_ok=True)
    if args.rerender:
        src = os.path.join(ROOT, 'videos', args.rerender + '.html')
        shutil.copy(src, os.path.join(ROOT, 'index.html'))
        os.makedirs(os.path.join(ROOT, 'compositions'), exist_ok=True)
        shutil.copy(os.path.join(ROOT, 'videos', args.rerender + '.text.html'), os.path.join(ROOT, 'compositions', 'text.html'))
        slug = args.rerender
    else:
        selects = load('selects.json', [])
        usage = load('usage.json', {})
        p = plan(args, selects, usage)
        slug = args.name or slugify(p['cards'][0]['text'])
        print(json.dumps({'slug': slug, 'layout': p['layout'], 'seconds': p['total'],
                          'clips': [(s['id'], s['dur'], s['media_start'], s['rate']) for s in p['segments']],
                          'text_y': p['text_y'], 'band_luma': p['band_luma'] and round(p['band_luma'], 2), 'shadow': p['shadow'],
                          'cards': [(c['text'], c['start'], c['dur']) for c in p['cards']]}, indent=1))
        if args.dry:
            return 0
        page, scene = build_html(p, args, slug)
        os.makedirs(os.path.join(ROOT, 'compositions'), exist_ok=True)
        open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(page)
        open(os.path.join(ROOT, 'compositions', 'text.html'), 'w', encoding='utf-8').write(scene)
        grade = apply_grade(p, args.grade)
        shutil.copy(os.path.join(ROOT, 'index.html'), os.path.join(ROOT, 'videos', slug + '.html'))
        shutil.copy(os.path.join(ROOT, 'compositions', 'text.html'), os.path.join(ROOT, 'videos', slug + '.text.html'))
        for s in p['segments']:
            usage[s['id']] = usage.get(s['id'], 0) + 1
        log = load('made.json', [])
        log.append({'slug': slug, 'layout': p['layout'], 'seconds': p['total'], 'grade': grade,
                    'clips': [s['id'] for s in p['segments']], 'text': [c['text'] for c in p['cards']]})
        json.dump(usage, open(os.path.join(CAT, 'usage.json'), 'w'), indent=1)
        json.dump(log, open(os.path.join(CAT, 'made.json'), 'w'), indent=1, ensure_ascii=False)
    r = run(HF + ['check', '--json', '--safe-zone', 'reels'])
    try:
        rep, _ = json.JSONDecoder().raw_decode(r.stdout, r.stdout.index('{'))
    except ValueError:
        print('Could not read the check report:', (r.stdout + r.stderr)[-600:])
        return 1
    findings = [f for v in rep.values() if isinstance(v, dict) for f in v.get('findings', []) or []]
    errors = [f for f in findings if f.get('severity') == 'error']
    warns = [f for f in findings if f.get('severity') == 'warning']
    for f in errors + warns:
        print(f"check {f.get('severity')}: {f.get('code')} {f.get('message', '')[:160]}")
    if errors or rep.get('ok') is False:
        print('Not rendering: fix the check errors above.')
        return 1
    if any(f.get('code') == 'contrast_aa_failure' for f in warns):
        print('NOTE: the text is hard to read on part of this video (contrast under 3:1). Try other footage '
              '(--avoid <id> or --clips), or --style shadow if it was plain.')
    if args.no_render:
        print('Wrote index.html and videos/%s.html' % slug)
        return 0
    out = os.path.join('renders', slug + '.mp4')
    r = run(HF + ['render', '--output', out, '--fps', str(FPS), '--quality', 'high'], timeout=1800)
    if r.returncode != 0 or not os.path.exists(os.path.join(ROOT, out)):
        print('render failed:', (r.stdout + r.stderr)[-1200:])
        return 1
    print(json.dumps({'ok': True, 'video': os.path.join(ROOT, out)}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
