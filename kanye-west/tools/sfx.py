"""The effects (assets/audio/sfx.wav) and the voice (assets/audio/vo.wav).     python3 tools/sfx.py
Real recordings from the user's pack (ids in palmer-src/work2/v14/sfx/library_index.json, git-ignored) and one crowd
from their own Grammy clip. No music. Each event: (seconds, id, dB, options); a sound lands with its first sound on the
moment, or its peak ('peak')."""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); REPO = os.path.join(ROOT, '..'); SR = 48000
LIB = json.load(open(os.path.join(REPO, 'palmer-src/work2/v14/sfx/library_index.json')))['sounds']
F = lambda k: np.ceil(1.875 * k - 1e-9) / 30                     # a step's first frame, in seconds
_c = {}
def load(path, ss=None, t=None):
    k = (path, ss, t)
    if k not in _c:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin'] + (['-ss', str(ss)] if ss is not None else []) + ['-i', path] + (['-t', str(t)] if t else []) + ['-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], stdout=subprocess.PIPE).stdout
        _c[k] = np.frombuffer(r, np.float32).reshape(-1, 2).copy()
    return _c[k]
def filt(a, hp=None, lp=None):
    if not hp and not lp: return a
    n = len(a); X = np.fft.rfft(a, axis=0); f = np.fft.rfftfreq(n, 1 / SR)[:, None]
    if hp: X = X * (1 / np.sqrt(1 + (hp / np.maximum(f, 1e-3)) ** 6))
    if lp: X = X * (1 / np.sqrt(1 + (f / lp) ** 6))
    return np.fft.irfft(X, n, axis=0).astype(np.float32)
EV = []
def ev(t, i, db, **o): EV.append((float(t), i, db, o))

# ---- 1  rapping, the jaw
ev(0.0, 67, -15, dur=.06); ev(F(2), 12, -9); ev(F(2), 1276, -10, dur=1.1); ev(F(5), 75, -15, dur=.5)
ev(F(10), 417, -13); ev(F(10), 421, 2); ev(F(12), 65, -7); ev(F(15), 101, -8, dur=.07); ev(F(18), 305, -14, dur=.3); ev(F(19), 236, -14)
ev(F(24), 474, -7, align='peak'); ev(F(24), 23, -11, dur=.6); ev(F(24), 392, -8)
# ---- 2  Jay-Z, the Grammy
ev(F(32), 307, -19, dur=.3); ev(F(32), 18, -19); ev(F(35), 421, 3); ev(F(40), 498, -2, dur=1.4); ev(F(40), 1314, -11, dur=1.2); ev(F(47), 30, -12, dur=.4); ev(F(51), 557, -17, dur=.6); ev(F(51), 293, -14)
# ---- 3  $1.7 billion, the sneaker line
ev(F(61), 12, -11); ev(F(61), 101, -10, dur=.07); ev(F(67), 53, -9, dur=.09); ev(F(72), 67, -8, dur=.09); ev(F(82), 1282, -8, dur=1.3); ev(F(82), 309, -16, dur=.3); ev(F(82), 14, -13, align='peak', dur=.6)
ev(F(93), 417, -14); ev(F(93), 851, -20); ev(F(93), 421, 2); ev(F(98), 417, -11); ev(F(98), 65, -8); ev(F(102), 417, -11); ev(F(102), 410, 2)
# ---- 4  Kanye West had it all
ev(F(107), 53, -11, dur=.4); ev(F(109), 1320, -11, dur=1.0); ev(F(115), 392, -7); ev(F(115), 293, -14); ev(F(121), 1336, -15, align='peak', cut=F(121)); ev(F(121), 149, -3, dur=.4); ev(F(121), 1234, -16, dur=1.5)
ev(F(122), 421, 2); ev(F(126), 65, -8); ev(F(128), 1285, -15, dur=1.0)
CROWD = (F(121) - .08, os.path.join(REPO, 'kanye-src/raw/KANYE WEST FUNNIEST MOMENTS [0-725.8s].mp4'), 164.75, F(139))      # the room at the 2005 Grammys
# ---- 5  2022: the pictures pop like cameras, then go out one by one
ev(F(139), 23, -10, dur=.5)
rng = np.random.default_rng(5); pops = json.load(open(os.path.join(HERE, 's5_pops.json'))); seen = {}
for a, b, w, cx in pops:
    if a > 139 and seen.get(a, 0) < 2:
        seen[a] = seen.get(a, 0) + 1; i = [417, 410, 30, 421, 65][int(rng.integers(0, 5))]; g = {417: -21, 410: -7, 30: -23, 421: -4, 65: -15}[i]; ev(F(a) + float(rng.uniform(0, .02)), i, g + float(rng.uniform(-3, 1)), dur=.3, pan=(cx - .5) * 1.3)
    if b > 166: ev(F(b), 421, -2, pan=(cx - .5) * 1.3)
for k, i in ((140, 101), (144, 53), (146, 67), (149, 53), (152, 293)): ev(F(k), i, -9 if i != 101 else -10, dur=.08)
ev(F(162), 421, 2); ev(F(164), 65, -8); ev(F(166), 496, -5); ev(F(166), 307, -14, dur=.35); ev(F(174), 101, -11, dur=.07); ev(F(177), 421, -3); ev(F(181), 421, 0); ev(F(187), 236, -14)
# ---- 6  the contact sheet: the projector, the big flash, the grid, him
ev(F(190), 149, -4, dur=.5); ev(F(190), 851, -17); ev(F(191), 101, -10, dur=.07); ev(F(195), 421, 2); ev(F(196), 149, -9, dur=.5); ev(F(197), 65, -8); ev(F(201), 14, -9, align='peak'); ev(F(202), 236, -17)
ev(F(203), 53, -20, dur=.16); ev(F(205), 393, -20, align='peak', cut=F(205)); ev(F(205), 1276, -20, dur=.5, lp=260); ev(13.20, 1234, -6, dur=.60, lp=700); ev(13.20, 392, -13)


def main():
    sys.path.insert(0, HERE); import build; T = build.TOTAL / 30; n = int(round(T * SR)); mix = np.zeros((n + SR * 4, 2), np.float32)
    if hasattr(build, 'SFX_B') and not any(t > 13.81 for t, *_ in EV): build.SFX_B(ev, F)
    for t, i, db, o in EV:
        a = filt(load(LIB[i]['path']), o.get('hp', {'camera': 160, 'glitch': 140, 'click': 200, 'data': 220}.get(LIB[i]['role'])), o.get('lp')); e = np.abs(a).max(1)
        p = int(np.argmax(e)) if o.get('align') == 'peak' else int(np.argmax(e > e.max() * 10 ** (-26 / 20)))
        a = a[max(0, p - (int(6 * SR) if o.get('align') == 'peak' else int(.004 * SR))):]; lead = p if o.get('align') == 'peak' else min(p, int(.004 * SR))
        if o.get('align') == 'peak': lead = min(p, int(6 * SR))
        if 'dur' in o: a = a[:lead + int(o['dur'] * SR)].copy(); f = min(len(a), max(int(.02 * SR), int(min(.35, o['dur'] * .45) * SR))); a[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
        s0 = int(round(t * SR)) - lead
        if s0 < 0: a = a[-s0:]; s0 = 0
        if 'cut' in o: a = a[:max(0, int(o['cut'] * SR) - s0)].copy(); f = min(len(a), int(.012 * SR)); a[len(a) - f:] *= np.linspace(1, 0, f)[:, None]
        g = 10 ** (db / 20); pan = float(np.clip(o.get('pan', 0), -.8, .8)); a = a * g * np.float32([min(1, 1 - pan), min(1, 1 + pan)]); m = min(len(a), len(mix) - s0)
        if m > 0: mix[s0:s0 + m] += a[:m]
    # the room at the Grammys under "had it all", cut dead at "until"
    t0, path, ss, t1 = CROWD; c = filt(load(path, ss, t1 - t0 + .1), 180, 9000)[:int((t1 - t0) * SR)]; r = np.sqrt((c ** 2).mean()) + 1e-6; env = np.clip(np.arange(len(c)) / (.30 * SR), 0, 1)[:, None] ** 1.3; tail = np.clip((len(c) - np.arange(len(c))) / (.05 * SR), 0, 1)[:, None]
    s0 = int(t0 * SR); mix[s0:s0 + len(c)] += c / r * 10 ** (-29 / 20) * env * tail
    # a low bed that drops out when he loses it all, comes back with the contact sheet, and goes out again under "not"
    b_ = load(LIB[1145]['path']); x_ = int(1.2 * SR); f_ = np.linspace(0, 1, x_)[:, None]; b_ = np.concatenate([b_[SR:-x_], b_[-x_:] * (1 - f_) + b_[SR:SR + x_] * f_, b_[SR + x_:]]); d = filt(b_, 28, 170)[:n]; d = d / (np.sqrt((d ** 2).mean()) + 1e-6) * 10 ** (-29 / 20); tt = np.arange(len(d)) / SR
    env = np.interp(tt, [0, .13, 10.35, 10.75, 11.85, 11.95, 13.5, 13.78, 13.785, 13.81, 20.10, 20.16, 20.40, 20.46, 20.8, T], [.3, 1, 1, 0, 0, 1, 1, 0, 0, .9, .9, 0, 0, 1, .8, 0]); mix[:len(d)] += (d * env[:, None]).astype(np.float32)
    mix = mix[:n]; vo = load(os.path.join(ROOT, 'assets/audio/vo.wav'))[:n].mean(1); w = int(.03 * SR); v = np.sqrt(np.convolve(vo ** 2, np.ones(w) / w, 'same')); k = np.clip((20 * np.log10(v + 1e-6) + 42) / 18, 0, 1); a = np.exp(-1 / (.09 * SR))
    try:
        from scipy.signal import lfilter; k = np.maximum(k, lfilter([1 - a], [1, -a], k))
    except ImportError: pass
    mix *= 10 ** (-5.0 * np.clip(k, 0, 1) / 20)[:len(mix), None]; pk = np.abs(mix).max(); mix = np.tanh(mix * 1.0) if pk > .95 else mix
    if len(mix) < n: mix = np.pad(mix, ((0, n - len(mix)), (0, 0)))
    f = int(.05 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', os.path.join(ROOT, 'assets/audio/sfx.wav')], input=mix.astype(np.float32).tobytes(), check=True)
    rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(f'{len(EV)} events, {T:.2f} s, sfx rms {rms(mix):.1f} dB, peak {20*np.log10(np.abs(mix).max()):.1f} dB, voice rms {rms(vo[np.abs(vo) > .01]):.1f} dB')
if __name__ == '__main__': main()
