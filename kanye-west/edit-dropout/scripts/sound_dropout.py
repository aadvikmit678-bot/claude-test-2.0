"""Sound effects for the College Dropout part: assets/audio/sfx-dropout.wav, 8.14 s. Each sound's loudest moment sits on its frame.
The hits fall where the reel's own do: a tick per grid square, the polaroid's flash, the whip onto the page, the scramble, the
glitch, a tick per picture on the wall, the white burn.   usage: python3 sound_dropout.py EARSHOT_DIR"""
import os, subprocess, sys, wave
import numpy as np
E = sys.argv[1]; S = "/root/.claude/skills/sound-effects/sfx/"; G = "/root/.claude/skills/ghost-editor/library/sfx/"; SR = 48000; FR = 244; N = int(FR / 30 * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); cache = {}


def load(p, rate=1.0, a=0., b=None, lp=None, hp=None):
    k = (p, rate, a, b, lp, hp)
    if k not in cache:
        f = ["asetrate=%d" % (SR * rate), "aresample=%d" % SR] if rate != 1 else []
        if hp: f.append("highpass=f=%d" % hp)
        if lp: f.append("lowpass=f=%d" % lp)
        c = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-t", str(b - a)] if b else []) + ["-i", p, "-af", ",".join(["aresample=%d" % SR] + f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
        x = np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy(); cache[k] = x / np.abs(x).max()
    return cache[k]


mix = np.zeros((N, 2), np.float64)


def put(x, f, db, peak=True, pan=0., dur=None, fade=.03, pre=None):
    """loudest moment on frame f; dur cuts the tail, pre cuts what comes more than pre s before the peak"""
    if dur: x = x[:int(dur * SR)]
    x = x.copy(); e = np.convolve((x ** 2).sum(1), np.ones(480), "same"); p = int(np.argmax(e))
    if pre is not None and p > pre * SR: c = p - int(pre * SR); x = x[c:]; p -= c; q = min(240, len(x)); x[:q] *= np.linspace(0, 1, q)[:, None]
    n = min(int(fade * SR), len(x) // 2); x[-n:] *= np.linspace(1, 0, n)[:, None]
    i = int(f / 30 * SR) - (p if peak else 0); j = max(0, -i); i = max(i, 0); m = min(len(x) - j, N - i)
    if m > 0: mix[i:i + m] += x[j:j + m] * 10 ** (db / 20) * np.array([1 - max(pan, 0), 1 + min(pan, 0)])


swoosh, wsh, low = S + "transition/fs-786514-swoosh-v2.ogg", S + "transition/fs-683096-woosh.ogg", S + "whoosh/fs-169867-swoosh.ogg"
soft, boom, hit = S + "impact/kenney-impact-impactsoft-heavy-000.ogg", G + "cc0-deep-boom.wav", S + "impact/fs524817.ogg"
tick, tock, key, shut, glitch, tape = S + "tick/fs528561.ogg", S + "tick/fs721514.ogg", S + "kit/tick.ogg", E + "/shutter.wav", G + "cc0-glitch-hit.wav", S + "glitch/fs-339521-vhs-rewind-forward-and-eject.ogg"


def flash(f, d=0.): put(load(shut), f + .4, -11 + d); put(load(hit), f + .5, -13 + d, dur=.7, fade=.3); put(load(boom, 1.15, lp=240), f + 1, -14 + d, dur=1.0, fade=.5)


def whip(f, d=0.): put(load(low, 1.6), f, -9 + d, dur=1.2, pre=.16); put(load(wsh, 1.5), f, -13 + d, pre=.12); put(load(soft, 1.1), f + 1.5, -10 + d)


def broken(f, d=0.): put(load(glitch, 1.1), f + .6, -14 + d, dur=.12, pre=.03); put(load(tape, 1.3, a=.9, b=1.4), f, -24 + d, peak=False, dur=.075); put(load(hit, .8), f + .3, -14 + d, dur=.25)


def burn(f, d=0.): put(load(G + "cc0-whoosh-reverse.wav", 1.25), f + 1.2, -14 + d, pre=.45)


# A: the grid. one tick a square, two frames apart, climbing
put(load(boom, 1.2, lp=220), 1, -14, dur=.9, fade=.4); put(load(wsh, 1.25), 1, -16)
for j in range(9): put(load(tick if j % 2 else tock, 1 + .05 * j), 2 * j + .3, -20 + .4 * j, pan=(.5, -.5, .5, -.5, 0, .5, -.5, 0, 0)[j])
flash(18)                                                                               # B
put(load(soft, 1.2), 37, -11); put(load(shut, 1.1), 40.3, -17, dur=.16); put(load(shut, 1.2), 44.3, -13, dur=.16); put(load(soft, .95), 44.5, -10); put(load(shut, 1.05), 48.3, -15, dur=.16)   # C, D
put(load(soft, 1.1), 53.5, -10)                                                         # E; no whoosh here nor on 36: the user took both out
put(load(key, .8), 53, -19, pan=-.4); put(load(key, .9), 56, -19, pan=-.4)
for i, f in enumerate((57, 59, 61, 62, 63)): put(load(tock if i % 2 else tick, 1.15 + .06 * i), f + .2, -19, pan=.4)
put(load(soft, 1.15), 65.3, -10, pan=.2); put(load(key), 66.3, -18, pan=.4)
put(load(G + "cc0-whoosh-reverse.wav", 1.3), 91, -17, pre=.4); put(load(glitch, 1.3), 91.5, -19, dur=.09, pre=.02)
put(load(boom, 1.0, lp=200), 92.6, -11, dur=1.1, fade=.6); put(load(soft, .9), 92.6, -10)                                                                                           # F
put(load(soft, 1.2), 103.3, -17); put(load(soft, .85), 109.3, -9); put(load(hit, .95), 109.4, -17, dur=.5, fade=.3); put(load(soft, 1.2), 112.3, -17); put(load(boom, 1.25, lp=300), 116.6, -13, dur=.9, fade=.5); put(load(soft), 116.4, -12)
broken(131)                                                                             # G


def wall(f0, d=0.):
    whip(f0, d)
    for n, (k, p) in enumerate(((2, 0.), (4, -.4), (6, -.6), (8, .6), (10, .1), (12, -.6), (14, .6), (16, .5))): put(load(tick if n % 2 else tock, .95 + .04 * n), f0 + k + .2, -19 + d, pan=p); put(load(shut, 1.15 + .03 * (n % 3)), f0 + k + .3, -24 + d, dur=.12, pan=p)


wall(133); burn(175); flash(177, -1); broken(198); wall(200); put(load(boom, .95, lp=260), 222.5, -10, dur=1.2, fade=.6); put(load(soft, .85), 222.3, -11); burn(242, 1)      # H, B', H'
mix *= 10 ** (-2.5 / 20); pk = np.abs(mix).max(); mix = np.tanh(mix / .9) * .9; k = int(.05 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]
with wave.open(HERE + "/../assets/audio/sfx-dropout.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
print("sfx peak before limiting %.2f" % pk)
