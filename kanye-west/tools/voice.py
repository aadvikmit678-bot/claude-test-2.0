"""assets/audio/vo.wav: the narration, -16 LUFS, with its soft words brought up.     python3 tools/voice.py
The narrator lets the ends of lines fall (\"beat him\" is 12 dB under the rest); each word more than 4 dB under the median is
lifted by 75 % of what is missing, 9 dB at most, on 45 ms ramps. Then a -1.5 dB ceiling."""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import sfx as S, build
T = build.TOTAL / 30; A = os.path.join(S.ROOT, 'assets/audio'); vo = S.load(os.path.join(A, 'vo_full.mp3'))[:int(T * S.SR)].mean(1).copy(); W = json.load(open(os.path.join(HERE, 'words_open.json'))) + json.load(open(os.path.join(HERE, 'words_2.json')))
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); band = S.filt(vo[:, None], 150, 5000)[:, 0]; L = []
for i, w in enumerate(W):                                    # a word's own level: its loudest 60 ms
    a, b = int(w['start'] * S.SR) - 600, int(w['end'] * S.SR) + 1500; b = max(b, a + 2880); seg = band[max(0, a):b]; n = 2880; e = np.convolve(seg ** 2, np.ones(n) / n, 'valid'); L.append(10 * np.log10(e.max() + 1e-12))
med = float(np.median(L)); g = np.zeros(len(vo), np.float32); k = np.zeros(len(vo), np.float32); out = []
for i, (w, l) in enumerate(zip(W, L)):
    up = float(np.clip((med - 4 - l) * .75, 0, 9)); nx = W[i + 1]['start'] if i + 1 < len(W) else T; a, b = int((w['start'] - .02) * S.SR), int(min(w['end'] + .10, nx) * S.SR); g[max(0, a):b] = np.maximum(g[max(0, a):b], up)
    if up > .5: out.append(f"{w['w']} {w['start']:.2f}s +{up:.1f}")
n = int(.045 * S.SR); h = np.hanning(2 * n + 1); g = np.convolve(g, h / h.sum(), 'same'); vo = vo * 10 ** (g / 20); print('lifted:', ', '.join(out))
def ff(x, af):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(S.SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-ar', str(S.SR), '-ac', '1', '-'], input=x.astype(np.float32).tobytes(), stdout=subprocess.PIPE, check=True).stdout; return np.frombuffer(r, np.float32).copy()
def lufs(x):
    p = subprocess.run(['ffmpeg', '-nostats', '-f', 'f32le', '-ar', str(S.SR), '-ac', '1', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), stderr=subprocess.PIPE).stderr.decode(); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', p)[-1])
def limit(x, c=10 ** (-1.6 / 20), look=.004, rel=.05):       # look-ahead: the gain is down before the peak arrives, and comes back over 50 ms
    n = int(look * S.SR); e = np.abs(x); m = np.lib.stride_tricks.sliding_window_view(np.pad(e, (n, n)), 2 * n + 1)[::1].max(1); g = np.minimum(1, c / np.maximum(m, 1e-9)); r = 1 / (rel * S.SR); o = np.empty_like(g); y = 1.0
    for i, v in enumerate(g): y = v if v < y else min(v, y + r * (1 - y) + 1e-7); o[i] = y
    h = np.hanning(2 * (n // 2) + 1); return x * np.convolve(o, h / h.sum(), 'same')
raw = lufs(vo); vo = ff(vo * 10 ** ((-20 - raw) / 20), 'highpass=f=70,acompressor=threshold=-22dB:ratio=2.6:attack=7:release=130:knee=6:makeup=1')
for _ in range(3): vo = vo * 10 ** ((-16 - lufs(vo)) / 20); pk = np.abs(vo).max(); vo = limit(vo)
vo = np.pad(vo, (0, max(0, int(T * S.SR) - len(vo))))[:int(T * S.SR)]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(S.SR), '-ac', '1', '-i', '-', '-ac', '2', '-c:a', 'pcm_s16le', os.path.join(A, 'vo.wav')], input=vo.astype(np.float32).tobytes(), check=True); print(f'{raw:.1f} -> {lufs(vo):.1f} LUFS, peak {20*np.log10(np.abs(vo).max()):.1f} dB, last limiter pass took {max(0, 20*np.log10(pk)+1.6):.1f} dB')
