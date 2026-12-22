"""Sound effects for the adidas / Yeezy part: assets/audio/sfx-yeezy.wav, 3.07 s. A shutter on every picture, a whoosh and a hit on each
burst, pops as the pieces fly in, a hit on the mark.   usage: python3 sound_yeezy.py EARSHOT_DIR"""
import os, subprocess, sys, wave
import numpy as np
E = sys.argv[1]; S = "/root/.claude/skills/sound-effects/sfx/"; G = "/root/.claude/skills/ghost-editor/library/sfx/"; SR = 48000; N = int(93 / 30 * SR); HERE = os.path.dirname(os.path.abspath(__file__)); cache = {}


def load(p, rate=1.0, lp=None):
    if (p, rate, lp) not in cache:
        f = ["aresample=%d" % SR] + (["asetrate=%d" % (SR * rate), "aresample=%d" % SR] if rate != 1 else []) + (["lowpass=f=%d" % lp] if lp else [])
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", ",".join(f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy(); cache[p, rate, lp] = x / np.abs(x).max()
    return cache[p, rate, lp]


mix = np.zeros((N, 2), np.float64)


def put(x, t, db, pan=0., dur=None, fade=.03, pre=None):
    """loudest moment at t seconds"""
    if dur: x = x[:int(dur * SR)]
    x = x.copy(); p = int(np.argmax(np.convolve((x ** 2).sum(1), np.ones(480), "same")))
    if pre is not None and p > pre * SR: c = p - int(pre * SR); x = x[c:]; p -= c; q = min(240, len(x)); x[:q] *= np.linspace(0, 1, q)[:, None]
    n = min(int(fade * SR), len(x) // 2); x[-n:] *= np.linspace(1, 0, n)[:, None]; i = int(t * SR) - p; j = max(0, -i); i = max(i, 0); m = min(len(x) - j, N - i)
    if m > 0: mix[i:i + m] += x[j:j + m] * 10 ** (db / 20) * np.array([1 - max(pan, 0), 1 + min(pan, 0)])


shut, soft, hit, boom = E + "/shutter.wav", S + "impact/kenney-impact-impactsoft-heavy-000.ogg", S + "impact/fs524817.ogg", G + "cc0-deep-boom.wav"; low, wsh = S + "whoosh/fs-169867-swoosh.ogg", S + "transition/fs-683096-woosh.ogg"


def burst(t, d=0.): put(load(low, 1.45), t + .03, -8 + d, dur=1.3, pre=.12); put(load(wsh, 1.3), t + .05, -13 + d, pre=.1); put(load(hit), t + .02, -11 + d, dur=.8, fade=.3); put(load(boom, 1.05, 240), t + .05, -10 + d, dur=1.2, fade=.6)


for t, r in ((.02, 1.), (.21, 1.06), (.45, 1.12), (.69, 1.), (1.89, 1.08), (2.17, 1.)): put(load(shut, r), t, -14, dur=.2)
for t in (.17, .34, .60, 1.43): put(load(S + "tick/fs528561.ogg", .8), t, -25, pan=-.25)
burst(.68); burst(2.16, 1.5); put(load(soft, .8), 2.18, -8)
for i, (t, p) in enumerate(((1.54, -.5), (1.565, .5), (1.60, 0.))): put(load(S + "pop/fs-824189-pop-in-sfx.ogg", 1 + .12 * i), t, -17, pan=p)
put(load(wsh, 1.6), 1.60, -15, pre=.1); put(load(soft, 1.05), 1.68, -9); put(load(hit, 1.1), 1.67, -15, dur=.4, fade=.2)
mix *= 10 ** (-2.5 / 20); pk = np.abs(mix).max(); mix = np.tanh(mix / .9) * .9; k = int(.08 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]
with wave.open(HERE + "/../assets/audio/sfx-yeezy.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
print("sfx peak before limiting %.2f" % pk)
