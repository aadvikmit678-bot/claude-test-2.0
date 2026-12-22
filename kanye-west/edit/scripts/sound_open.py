"""Sound effects for the opening: assets/audio/sfx-open.wav, 10 s, placed so each sound's loudest moment sits on its frame.
usage: python3 sound_open.py EARSHOT_DIR   (earshot: shutter pencil page thump .wav; the rest are recorded sounds from the
sound-effects and ghost-editor skill libraries)"""
import os, subprocess, sys, wave
import numpy as np
E = sys.argv[1]; S = "/root/.claude/skills/sound-effects/sfx/"; G = "/root/.claude/skills/ghost-editor/library/sfx/"; SR = 48000; N = 10 * SR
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


def put(x, at, db, peak=True, pan=0., dur=None, fade=.03):
    if dur: x = x[:int(dur * SR)].copy()
    x = x.copy(); n = min(int(fade * SR), len(x) // 2); x[-n:] *= np.linspace(1, 0, n)[:, None]
    e = np.convolve((x ** 2).sum(1), np.ones(480), "same"); i = int(at * SR) - (int(np.argmax(e)) if peak else 0); j = max(0, -i); i = max(i, 0); m = min(len(x) - j, N - i)
    if m > 0: mix[i:i + m] += x[j:j + m] * 10 ** (db / 20) * np.array([1 - max(pan, 0), 1 + min(pan, 0)])


swoosh, wsh, low = S + "transition/fs-786514-swoosh-v2.ogg", S + "transition/fs-683096-woosh.ogg", S + "whoosh/fs-169867-swoosh.ogg"
soft, boom, hit = S + "impact/kenney-impact-impactsoft-heavy-000.ogg", G + "cc0-deep-boom.wav", S + "impact/fs524817.ogg"
# A: the pull-out, the words, the polaroid, the arrow, the whip
put(load(wsh, 1.15), .10, -11); put(load(soft), .13, -9); put(load(boom, 1.2, lp=220), .30, -13, dur=1.2)
for t in (.40, .50, .63): put(load(S + "tick/fs528561.ogg", .8), t, -25)                                      # "Rapping" coming up, a step at a time
put(load(G + "cc0-paper-flip.wav"), .53, -15, pan=.35); put(load(soft, 1.25), .60, -17, pan=.3)
put(load(E + "/pencil.wav", 1.1, a=2.3, b=2.95), 1.05, -17, peak=False, pan=.25, dur=.62, fade=.08)
for t, d in ((.82, -16), (1.08, -13), (1.34, -9.5)): put(load(soft, 1.1), t, d)
put(load(low, 1.35), 2.03, -8, dur=1.5); put(load(swoosh, .95), 2.06, -10)
# B: the card lands; Kanye wins it
put(load(soft, .9), 2.25, -12); put(load(E + "/shutter.wav"), 3.11, -14); put(load(hit), 3.12, -11); put(load(S + "ding/fs-349504-triangle-open-04.ogg", .75), 3.12, -30, dur=1.4, fade=.6)
# C: the counter
for i in range(34):
    p = i / 33; put(load(S + "tick/fs%s.ogg" % ("721514" if i % 2 else "528561"), 1 + .35 * p), 3.74 + 1.12 * p, -25 + 5 * p, pan=(-1) ** i * .15)
put(load(S + "riser/fs-685256-riser-sound-effect-short-wav.ogg", 1.5), 4.86, -21); put(load(hit, .9), 4.88, -7.5); put(load(boom, 1.05, lp=260), 4.96, -11, dur=1.6, fade=.6)
put(load(wsh, 1.35), 4.60, -13); put(load(low, 1.5), 6.44, -8, dur=1.4); put(load(wsh, 1.3), 6.46, -11)
# D: a shutter on every portrait, a hit under "Kanye", "all", then the burn
import re
src = open(HERE + "/build_open.py").read(); hold = eval(re.search(r"HOLD = (\[.*?\])", src).group(1)); st = 195 + np.r_[0, np.cumsum(hold)][:-1]
for i, f in enumerate(st): put(load(E + "/shutter.wav", 1.12 + .06 * ((i * 7) % 5 - 2) / 2), f / 30 + .012, -19 + (3 if i % 3 == 0 else 0), pan=((i * 5) % 7 - 3) / 9., dur=.16)
put(load(soft), 6.86, -9); put(load(soft, 1.05), 7.82, -8); put(load(hit, .85), 7.82, -12)
put(load(G + "cc0-whoosh-reverse.wav", .9), 8.52, -13); put(load(S + "glitch/fs-339521-vhs-rewind-forward-and-eject.ogg", 1.2, a=.9, b=1.4), 8.50, -27, peak=False, dur=.14)
put(load(soft, .85), 8.68, -8); put(load(boom, .95, lp=240), 9.02, -8, dur=1.0, fade=.4); put(load(hit, .8), 8.98, -9)
mix *= 10 ** (-2.5 / 20); pk = np.abs(mix).max(); mix = np.tanh(mix / .9) * .9; k = int(.12 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]
o = HERE + "/../assets/audio/sfx-open.wav"
with wave.open(o, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
print("sfx peak before limiting %.2f" % pk)
