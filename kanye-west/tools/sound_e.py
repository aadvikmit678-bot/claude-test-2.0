"""Sound of the other version of part 2, and of the whole film with it.     python3 -I tools/sound_e.py
part2-alt/assets/audio/{vo,sfx}.wav (13.80-22.10 s) for the scene; film_vo.wav and film_sfx.wav (0-22.10 s) for the join.
Voice: tools/voice.py's treatment, up to "album". Effects: 0-13.80 s are the film's own (assets/audio/sfx.wav); from there recordings of the
user's pack: a lens for each focus pull, a flash and a shutter for each flash, a tick for each word, the doors, the stereo's button, paper. No music."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import sfx as S, sound_c as C
SR, FPS, T0, T1 = S.SR, 30, 13.80, 22.10; ROOT = os.path.abspath(os.path.join(HERE, '..')); A = os.path.join(ROOT, 'part2-alt/assets/audio'); os.makedirs(A, exist_ok=True)
EV = []
def ev(n, i, db, **o): EV.append((n / FPS, i, db, o))
def pull(n, g=0): ev(n, 478, -10 + g, dur=.34); ev(n, 417, -15 + g, dur=.14)                      # the lens finds the next picture
def tick(n, g=0): ev(n, 421, 6 + g); ev(n, (410, 65)[n % 2], (0, -15)[n % 2] + g, dur=.09)            # every word is heard to land
# ---- the flash, "Back", "in" (flickering), the year gliding in from the left
ev(414, 18, -14, dur=.35); ev(414, 417, -13); ev(415, 392, -15, dur=.2); tick(416, 2)
for n in (423, 425, 427): ev(n, 101, -11, dur=.05)
ev(428, 893, -13, pan=-.45); ev(428, 57, -17, dur=1.3, pan=-.2); ev(430, 1282, -12, dur=1.1)
ev(455, 12, -10, dur=.4); ev(455, 101, -9, dur=.06); ev(456, 392, -11, dur=.22); tick(456)
# ---- the walk
tick(463); pull(471); tick(473); tick(486); tick(494); pull(496); ev(498, 65, -10); ev(500, 1285, -13, dur=.9); tick(500, 1)
# ---- the doors: they slide while he says it and fall shut in the pause
pull(516); tick(517); tick(524); tick(533); ev(522, 209, -14, dur=.70, hp=120, lp=3400); ev(530, 213, -14, dur=.42, lp=3400); ev(542, 223, -7, dur=.8); ev(542, 65, -8, dur=.1); ev(542, 1276, -12, dur=.9, lp=300)
# ---- the men
pull(551, 1); tick(551); pull(561); ev(562, 499, -13, dur=1.0); tick(562, 1); tick(571, 1)
# ---- his beats: the button, and what it starts
ev(579, 411, -13, dur=.15); tick(578); tick(582); tick(586); ev(590, 66, -7, dur=.25); ev(591, 1314, -13, dur=.7); tick(591, 1)
# ---- "not him"
ev(606, 23, -9, dur=.5); ev(606, 101, -9, dur=.06); ev(607, 392, -10, dur=.2); ev(607, 1276, -13, dur=.9, lp=240); tick(613, 1)
# ---- the notebook
pull(634); tick(635); tick(639); tick(649); ev(640, 174, -17, dur=.75); tick(654, 2); ev(654, 379, -11, dur=.4)


def voice():
    vo = S.load(os.path.join(ROOT, 'assets/audio/vo_full.mp3'))[:int(T1 * SR)].mean(1).copy(); W = [w for f in ('words_open.json', 'words_2.json', 'words_album.json') for w in json.load(open(os.path.join(HERE, f))) if w['end'] < T1]; W = [w for i, w in enumerate(W) if i == 0 or w['start'] > W[i - 1]['start']]; band = S.filt(vo[:, None], 150, 5000)[:, 0]; L = []
    for w in W: a, b = int(w['start'] * SR) - 600, int(w['end'] * SR) + 1500; b = max(b, a + 2880); L.append(10 * np.log10(np.convolve(band[max(0, a):b] ** 2, np.ones(2880) / 2880, 'valid').max() + 1e-12))
    med = float(np.median(L)); g = np.zeros(len(vo), np.float32)
    for i, (w, l) in enumerate(zip(W, L)): up = float(np.clip((med - 4 - l) * .75, 0, 9)); nx = W[i + 1]['start'] if i + 1 < len(W) else T1; a, b = int((w['start'] - .02) * SR), int(min(w['end'] + .10, nx) * SR); g[max(0, a):b] = np.maximum(g[max(0, a):b], up)
    n = int(.045 * SR); h = np.hanning(2 * n + 1); vo = vo * 10 ** (np.convolve(g, h / h.sum(), 'same') / 20); raw = C.lufs(vo); vo = C.ff(vo * 10 ** ((-20 - raw) / 20), 'highpass=f=70,acompressor=threshold=-22dB:ratio=2.6:attack=7:release=130:knee=6:makeup=1')
    for _ in range(3): vo = C.limit(vo * 10 ** ((-16 - C.lufs(vo)) / 20))
    n = int(round(T1 * SR)); vo = np.pad(vo, (0, max(0, n - len(vo))))[:n]; f = int(.03 * SR); vo[-f:] *= np.linspace(1, 0, f); print('voice', round(raw, 1), '->', C.lufs(vo), 'LUFS,', len(W), 'words, last:', W[-1]['w']); return vo, W
def effects(vo):
    n = int(round(T1 * SR)); mix = np.zeros((n + SR * 4, 2), np.float32)
    for t, i, db, o in EV:
        a = S.filt(S.load(S.LIB[i]['path']), o.get('hp', {'camera': 160, 'glitch': 140, 'click': 200, 'data': 220}.get(S.LIB[i]['role'])), o.get('lp')); e = np.abs(a).max(1); p = int(np.argmax(e > e.max() * 10 ** (-26 / 20))); lead = min(p, int(.004 * SR)); a = a[p - lead:]
        if 'dur' in o: a = a[:lead + int(o['dur'] * SR)].copy(); f = min(len(a), max(int(.012 * SR), int(min(.35, o['dur'] * .45) * SR))); a[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
        s0 = int(round(t * SR)) - lead; q = float(np.clip(o.get('pan', 0), -.8, .8)); a = a * 10 ** (db / 20) * np.float32([min(1, 1 - q), min(1, 1 + q)]); m = min(len(a), len(mix) - s0); mix[s0:s0 + m] += a[:m]
    b = S.load(S.LIB[1145]['path']); r = 1.2; x = int(r * SR); f = np.linspace(0, 1, x)[:, None]; b = np.concatenate([b[SR:-x], b[-x:] * (1 - f) + b[SR:SR + x] * f, b[SR + x:]]); d = S.filt(b, 28, 170)[:n]; d = d / (np.sqrt((d ** 2).mean()) + 1e-6) * 10 ** (-29 / 20); t = np.arange(len(d)) / SR
    mix[:len(d)] += (d * np.interp(t, [13.8, 13.82, 15.16, 15.2, 18.05, 18.08, 18.36, 18.40, 20.19, 20.21, 20.6, 21.12, 21.2, T1], [0, .5, .8, 1, 1, .25, .25, 1, 1, 0, .5, .6, .9, .7])[:, None]).astype(np.float32)      # a low bed: thin under the page, gone when the doors shut and under "not"
    mix = mix[:n]; w = int(.03 * SR); v = np.sqrt(np.convolve(vo ** 2, np.ones(w) / w, 'same')); k = np.clip((20 * np.log10(v + 1e-6) + 42) / 18, 0, 1); a = np.exp(-1 / (.09 * SR))
    from scipy.signal import lfilter
    k = np.maximum(k, lfilter([1 - a], [1, -a], k)); mix *= 10 ** (-5.0 * np.clip(k, 0, 1) / 20)[:, None]; mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]; c = int(T0 * SR); old = S.load(os.path.join(ROOT, 'assets/audio/sfx.wav')); mix[:c] = old[:c]; return mix


if __name__ == '__main__':
    vo, W = voice(); fx = effects(vo); vo = vo * 2 ** -.5; C.write(os.path.join(A, 'film_vo.wav'), np.repeat(vo[:, None], 2, 1)); C.write(os.path.join(A, 'film_sfx.wav'), fx); c = int(T0 * SR); C.write(os.path.join(A, 'vo.wav'), np.repeat(vo[c:, None], 2, 1))      # -16 LUFS on two channels, as in tools/voice.py: the first part keeps its balance; C.write(os.path.join(A, 'sfx.wav'), fx[c:])
    db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); b = lambda x: S.filt(x, 300, 4000); V, F = b(vo[:, None]), b(fx.mean(1, keepdims=True)); print(len(EV), 'events; voice over effects, by word:', ', '.join(f"{w['w']} {db(V[int(w['start'] * SR):int(w['end'] * SR)]) - db(F[int(w['start'] * SR):int(w['end'] * SR)]):+.0f}" for w in W if w['start'] > 13.8))
    print('effects per 0.25 s from 13.8, dB:', ' '.join(f'{db(fx[int(t * SR):int((t + .25) * SR)]):.0f}' for t in np.arange(13.8, T1 - .25, .25)), '| peak', round(20 * np.log10(np.abs(fx[c:]).max()), 1))
