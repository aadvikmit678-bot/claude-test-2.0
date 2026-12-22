"""How far the voice stands above the effects, in the speech band (300-4000 Hz), word by word.   python3 tools/balance.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sfx as S
A = os.path.join(S.ROOT, 'assets/audio'); vo = S.load(os.path.join(A, 'vo.wav')); fx = S.load(os.path.join(A, 'sfx.wav')); n = min(len(vo), len(fx)); b = lambda x: S.filt(x[:n], 300, 4000)
v, f = b(vo), b(fx); W = []
for fn in ('words_open.json', 'words_2.json'):
    p = os.path.join(S.HERE, fn)
    if os.path.exists(p): W += json.load(open(p))
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); low = lambda x: S.filt(x, None, 160)
out = []
for w in W:
    a, e = int(w['start'] * S.SR), int(w['end'] * S.SR)
    if e > n: continue
    out.append((db(v[a:e]) - db(f[a:e]), w['w'], w['start']))
r = np.array([o[0] for o in out]); print(f'voice over effects: median {np.median(r):.1f} dB, 10th pct {np.percentile(r, 10):.1f} dB'); print('tightest:', ', '.join(f"{w} {t:.2f}s {d:+.0f}" for d, w, t in sorted(out)[:12]))
print('effects, dB per 0.25 s:', ' '.join(f'{db(fx[int(t * S.SR):int((t + .25) * S.SR)]):.0f}' for t in np.arange(0, n / S.SR - .25, .25)))
