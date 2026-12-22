"""Sound for the cancel scene: cancel-scene/assets/audio/vo.wav and sfx.wav.     python3 -I tools/sound_c.py
The voice is the narration 42.40-47.43 s, treated as in tools/voice.py. The effects are recordings from the user's own pack:
clicks, shutters, press flashes, a marker on the chalk drawings, one deep hit. No music.
Times are film frames of the scene (30 fps); a sound lands with its first sound on the frame, or its peak ('peak')."""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import sfx as S
SR, FPS, N, VO0 = S.SR, 30, 151, 42.40; T = N / FPS; ROOT = os.path.abspath(os.path.join(HERE, '..')); A = os.path.join(ROOT, 'cancel-scene/assets/audio'); os.makedirs(A, exist_ok=True)
EV = []
def ev(n, i, db, **o): EV.append((n / FPS, i, db, o))

# ---- the portrait comes up; its pictures: a shutter on each, a marker on the drawn ones, a tick on the negatives
ev(0, 149, -7, dur=.42); ev(9, 283, -19, align='peak', cut=9 / FPS); ev(4, 12, -21, dur=.12); ev(7, 293, -14, dur=.10); ev(8, 421, -7)
ev(9, 417, -11); ev(9, 408, -11, ss=.55, dur=.15); ev(14, 421, 2); ev(14, 392, -14, dur=.25); ev(18, 101, -11, dur=.06); ev(19, 417, -12); ev(19, 465, -11, ss=1.6, dur=.13)
ev(23, 411, -11, dur=.2); ev(23, 75, -13, dur=.42); ev(24, 313, -24, dur=.16); ev(29, 101, -11, dur=.06); ev(30, 65, -10); ev(31, 417, -11); ev(31, 408, -10, ss=3.2, dur=.16)
ev(36, 392, -9); ev(36, 1276, -17, dur=.9)
# ---- eight videos: three soft swishes, a tick as each one lands, in its place across the frame
ev(36, 851, -19, pan=.6); ev(37, 893, -18, pan=-.6); ev(39, 912, -21, pan=.2)
for n, i, g, p in ((42, 65, -8, .45), (43, 421, 0, -.45), (44, 101, -11, .7), (45, 65, -8, -.7), (46, 421, -1, .3), (47, 236, -12, -.3), (48, 416, -14, .7), (49, 65, -10, -.7)): ev(n, i, g, dur=.10, pan=p)
# ---- the press: three flashes, the last the strongest; other cameras further back
ev(51, 12, -9, dur=.40, pan=.2); ev(51, 417, -14, dur=.3, pan=.2); ev(64, 18, -11, dur=.40, pan=-.3); ev(64, 411, -15, dur=.25, pan=-.3); ev(78, 23, -5, dur=.55); ev(78, 30, -10, dur=.3); ev(78, 1282, -13, dur=.7)
for n, i, g, p in ((47, 410, -26, -.6), (55, 71, -26, .5), (58, 419, -25, -.4), (61, 54, -25, .6), (68, 417, -26, -.7), (71, 410, -26, .4), (74, 411, -25, -.5), (76, 71, -25, .6)): ev(n, i, g, dur=.25, pan=p)
# ---- "cancel Kanye": the pictures once more, then nothing
ev(79, 75, -13, dur=.40); ev(80, 313, -25, dur=.14); ev(84, 411, -12, dur=.12); ev(84, 392, -15, dur=.2); ev(87, 101, -11, dur=.06); ev(88, 417, -10); ev(88, 465, -9, ss=1.6, dur=.22); ev(95, 421, 1); ev(95, 271, -16, dur=.45)
# ---- the squares, then his own faces as shutters, a hard stop on the last
for n, i, g in ((100, 53, -13), (102, 67, -12), (103, 53, -12), (104, 67, -11), (105, 53, -11), (106, 67, -12), (107, 53, -11)): ev(n, i, g, dur=.05)
for n, i, g in ((108, 417, -9), (111, 30, -11), (114, 411, -9), (117, 417, -9), (120, 438, -11), (123, 71, -11)): ev(n, i, g, dur=.22); ev(n, 421, -4)
ev(125, 1285, -11, dur=.95); ev(125, 496, -8, dur=.75); ev(125, 392, -7); ev(125, 23, -16, dur=.5)


def ff(x, af):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=x.astype(np.float32).tobytes(), stdout=subprocess.PIPE, check=True).stdout; return np.frombuffer(r, np.float32).copy()
def lufs(x):
    p = subprocess.run(['ffmpeg', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), stderr=subprocess.PIPE).stderr.decode(); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', p)[-1])
def limit(x, c=10 ** (-1.6 / 20), look=.004, rel=.05):
    n = int(look * SR); m = np.lib.stride_tricks.sliding_window_view(np.pad(np.abs(x), (n, n)), 2 * n + 1).max(1); g = np.minimum(1, c / np.maximum(m, 1e-9)); r = 1 / (rel * SR); o = np.empty_like(g); y = 1.0
    for i, v in enumerate(g): y = v if v < y else min(v, y + r * (1 - y) + 1e-7); o[i] = y
    h = np.hanning(2 * (n // 2) + 1); return x * np.convolve(o, h / h.sum(), 'same')


def voice():
    vo = S.load(os.path.join(ROOT, 'assets/audio/vo_full.mp3'))[int(VO0 * SR):int((VO0 + T) * SR)].mean(1).copy(); W = [w for w in json.load(open(os.path.join(HERE, 'words_cancel.json'))) if w['end'] < VO0 + T]; band = S.filt(vo[:, None], 150, 5000)[:, 0]; L = []
    for w in W: a, b = int((w['start'] - VO0) * SR) - 600, int((w['end'] - VO0) * SR) + 1500; b = max(b, a + 2880); seg = band[max(0, a):b]; L.append(10 * np.log10(np.convolve(seg ** 2, np.ones(2880) / 2880, 'valid').max() + 1e-12))
    med = float(np.median(L)); g = np.zeros(len(vo), np.float32); out = []
    for i, (w, l) in enumerate(zip(W, L)):
        up = float(np.clip((med - 4 - l) * .75, 0, 9)); nx = W[i + 1]['start'] if i + 1 < len(W) else VO0 + T; a, b = int((w['start'] - .02 - VO0) * SR), int((min(w['end'] + .10, nx) - VO0) * SR); g[max(0, a):b] = np.maximum(g[max(0, a):b], up)
        if up > .5: out.append(f"{w['w']} +{up:.1f}")
    n = int(.045 * SR); h = np.hanning(2 * n + 1); vo = vo * 10 ** (np.convolve(g, h / h.sum(), 'same') / 20); raw = lufs(vo); vo = ff(vo * 10 ** ((-20 - raw) / 20), 'highpass=f=70,acompressor=threshold=-22dB:ratio=2.6:attack=7:release=130:knee=6:makeup=1')
    for _ in range(3): vo = limit(vo * 10 ** ((-16 - lufs(vo)) / 20))
    n = int(round(T * SR)); vo = np.pad(vo, (0, max(0, n - len(vo))))[:n]; f = int(.03 * SR); vo[-f:] *= np.linspace(1, 0, f)                      # "And" starts 20 ms later
    write(os.path.join(A, 'vo.wav'), np.repeat(vo[:, None], 2, 1)); print('voice', round(raw, 1), '->', lufs(vo), 'LUFS; lifted:', ', '.join(out) or 'nothing'); return vo


def write(p, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', p], input=np.clip(x, -1, 1).astype(np.float32).tobytes(), check=True)


def effects(vo):
    n = int(round(T * SR)); mix = np.zeros((n + SR * 4, 2), np.float32)
    for t, i, db, o in EV:
        a = S.load(S.LIB[i]['path']); a = a[int(o.get('ss', 0) * SR):]; a = S.filt(a, o.get('hp', {'camera': 160, 'glitch': 140, 'click': 200, 'data': 220}.get(S.LIB[i]['role'])), o.get('lp')); e = np.abs(a).max(1)
        if o.get('hard'):                                                        # noise: starts and stops dead
            a = a[:int(o['dur'] * SR)].copy(); a = a / (np.sqrt((a ** 2).mean()) + 1e-6) * .16; f = int(.0015 * SR); a[:f] *= np.linspace(0, 1, f)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]; lead = 0
        else:
            p = int(np.argmax(e)) if o.get('align') == 'peak' else int(np.argmax(e > e.max() * 10 ** (-26 / 20))); lead = p if o.get('align') == 'peak' else min(p, int(.004 * SR)); a = a[p - lead:]
            if 'dur' in o: a = a[:lead + int(o['dur'] * SR)].copy(); f = min(len(a), max(int(.012 * SR), int(min(.35, o['dur'] * .45) * SR))); a[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
        s0 = int(round(t * SR)) - lead
        if s0 < 0: a = a[-s0:]; s0 = 0
        if 'cut' in o: a = a[:max(0, int(o['cut'] * SR) - s0)].copy(); f = min(len(a), int(.012 * SR)); a[len(a) - f:] *= np.linspace(1, 0, f)[:, None]
        p = float(np.clip(o.get('pan', 0), -.8, .8)); a = a * 10 ** (db / 20) * np.float32([min(1, 1 - p), min(1, 1 + p)]); m = min(len(a), len(mix) - s0)
        if m > 0: mix[s0:s0 + m] += a[:m]
    # the low bed: out when he is alone, back on "himself"
    b = S.load(S.LIB[1145]['path'])[SR * 3:SR * 3 + n]; b = S.filt(b, 28, 170); b = b / (np.sqrt((b ** 2).mean()) + 1e-6) * 10 ** (-28 / 20); tt = np.arange(len(b)) / SR; f = lambda q: q / FPS
    mix[:len(b)] += (b * np.interp(tt, [0, f(9), f(36), f(76), f(88), f(94.6), f(95), f(124.8), f(125.4), T - .1, T], [.15, .7, 1, 1.2, 1.2, 1.2, 0, 0, 1, .8, .5])[:, None]).astype(np.float32)
    mix = mix[:n]; w = int(.03 * SR); v = np.sqrt(np.convolve(vo ** 2, np.ones(w) / w, 'same')); k = np.clip((20 * np.log10(v + 1e-6) + 42) / 18, 0, 1); a = np.exp(-1 / (.09 * SR))
    from scipy.signal import lfilter
    k = np.maximum(k, lfilter([1 - a], [1, -a], k)); mix *= 10 ** (-4.5 * np.clip(k, 0, 1) / 20)[:, None]; pk = np.abs(mix).max(); mix = np.tanh(mix) if pk > .95 else mix; fo = int(.05 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    write(os.path.join(A, 'sfx.wav'), mix); return mix


if __name__ == '__main__':
    vo = voice(); fx = effects(vo); db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); b = lambda x: S.filt(x, 300, 4000); V, F = b(vo[:, None]), b(fx.mean(1, keepdims=True)); out = []
    for w in json.load(open(os.path.join(HERE, 'words_cancel.json'))):
        a, e = int((w['start'] - VO0) * SR), int((w['end'] - VO0) * SR)
        if e < len(V): out.append((db(V[a:e]) - db(F[a:e]), w['w']))
    print(len(EV), 'events; voice over effects in the speech band, by word:', ', '.join(f'{w} {d:+.0f}' for d, w in out)); print('effects per 0.1 s, dB:', ' '.join(f'{db(fx[int(t * SR):int((t + .1) * SR)]):.0f}' for t in np.arange(0, T - .1, .1)), '| peak', round(20 * np.log10(np.abs(fx).max()), 1))
