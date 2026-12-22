"""Sound effects for "And he does ... anywhere near him": assets/audio/sfx-gone.wav, 16.5333 s, each sound's loudest moment on its frame.
usage: python3 sound_gone.py EARSHOT_DIR   (earshot: shutter thump .wav; the rest are recorded sounds from the sound-effects and ghost-editor skill libraries)
The reel is sparing: a shutter on its flashes, air on its moves, ticks where something blinks. So is this. Times are frames of build_gone.py."""
import os, subprocess, sys, wave
import numpy as np
E = sys.argv[1]; S = "/root/.claude/skills/sound-effects/sfx/"; G = "/root/.claude/skills/ghost-editor/library/sfx/"; SR = 48000; N = 496 * SR // 30
HERE = os.path.dirname(os.path.abspath(__file__)); cache = {}


def load(p, rate=1.0, a=0., b=None, lp=None, hp=None, rev=False):
    k = (p, rate, a, b, lp, hp, rev)
    if k not in cache:
        f = ["asetrate=%d" % (SR * rate), "aresample=%d" % SR] if rate != 1 else []
        if hp: f.append("highpass=f=%d" % hp)
        if lp: f.append("lowpass=f=%d" % lp)
        c = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-t", str(b - a)] if b else []) + ["-i", p, "-af", ",".join(["aresample=%d" % SR] + f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
        x = np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy(); x = x[::-1].copy() if rev else x; cache[k] = x / np.abs(x).max()
    return cache[k]


mix = np.zeros((N, 2), np.float64)


def put(x, frame, db, peak=True, pan=0., dur=None, fade=.03):
    """`frame`: where the loudest 10 ms land (peak) or where the sound starts."""
    if dur: x = x[:int(dur * SR)].copy()
    x = x.copy(); n = min(int(fade * SR), len(x) // 2); x[-n:] *= np.linspace(1, 0, n)[:, None]
    e = np.convolve((x ** 2).sum(1), np.ones(480), "same"); i = int(frame / 30 * SR) - (int(np.argmax(e)) if peak else 0); j = max(0, -i); i = max(i, 0); m = min(len(x) - j, N - i)
    if m > 0: mix[i:i + m] += x[j:j + m] * 10 ** (db / 20) * np.array([1 - max(pan, 0), 1 + min(pan, 0)])


swoosh, wsh, low, quick, chop = S + "transition/fs-786514-swoosh-v2.ogg", S + "transition/fs-683096-woosh.ogg", S + "whoosh/fs-169867-swoosh.ogg", S + "whoosh/fs-683101-quick-woosh.ogg", S + "whoosh/fs-127197-fast-simple-chop-5-aif.ogg"
soft, boom, hit = S + "impact/kenney-impact-impactsoft-heavy-000.ogg", G + "cc0-deep-boom.wav", S + "impact/fs524817.ogg"; tick, tock, shut, back = S + "tick/fs528561.ogg", S + "tick/fs721514.ogg", E + "/shutter.wav", G + "cc0-whoosh-reverse.wav"
flash = lambda f, db=-14, r=1.: put(load(shut, r), f + .8, db, dur=.22)                       # a shutter on the split flash

flash(3, -12); put(load(soft, .9), 4, -8); put(load(boom, 1.15, lp=220), 8, -15, dur=1.1, fade=.5)
for f, d, r in ((33, -18, 1.15), (48, -17, 1.3), (57, -18, 1.2), (66, -16, 1.35)): put(load(quick, r), f, d)
put(load(soft, 1.1), 66, -12); flash(76); put(load(wsh, 1.2), 78, -17)
put(load(low, 1.15), 103, -11, dur=1.7); put(load(wsh, 1.05), 105, -15)                                    # the push into the wall
put(load(swoosh, .85), 116, -11); put(load(soft, .85), 116, -7); put(load(hit, .8), 117, -13)               # the sign
put(load(shut, .8), 125, -12, dur=.25); flash(126, -16, 1.1)
for f, d in ((138, -24), (141, -20), (144, -15)): put(load(chop, 1.5), f, d)                                # the word winds up
put(load(wsh, 1.45), 145, -14)
put(load(hit), 156, -9); put(load(tock, .9), 156, -18); put(load(swoosh, .8), 158, -10); put(load(boom, 1.05, lp=230), 160, -11, dur=1.3, fade=.5)
put(load(back, 1.25), 188, -16); flash(186); put(load(soft, 1.2), 191, -14)
for f, r in ((196, 1.), (197, 1.15), (199, .95), (201, 1.1)): put(load(tick, r), f, -19)                   # the card blinks to the next clip
put(load(wsh, 1.3), 211, -14); flash(212, -13); put(load(hit, .9), 213, -11)
for f, r in ((233, 1.1), (235, 1.0), (237, .9)): put(load(tick, r), f, -19)
put(load(soft, .8), 237, -10)
flash(247)
for f, r in ((252, 1.12), (256, 1.0)): put(load(shut, r), f, -17, dur=.18)
for f, r in ((260, .8), (261, .95), (262, .7)): put(load(tick, r), f, -16)                                               # the store card blinks away
put(load(boom, .9, lp=170), 264, -13, dur=1.0, fade=.6); flash(273)
v = 280
for i in range(12):                                                                                          # the number
    put(load(tick if i % 2 else tock, 1 + .04 * i), v + i * 1.25, -20 + .5 * i, pan=(-1) ** i * .15)
for f in (283, 285, 288, 290, 293, 295): put(load(shut, 1.25), f, -24, dur=.12)
put(load(hit, .85), 294, -9); put(load(soft, .9), 294, -9); put(load(S + "ding/fs-349504-triangle-open-04.ogg", .75), 294, -33, dur=1.3, fade=.6)
put(load(quick, .95), 311, -16); flash(341)
put(load(low, 1.45), 351, -10, dur=1.4); put(load(swoosh, .9), 351, -11); put(load(soft, .85), 357, -13)   # "3 years"
flash(367); put(load(soft, 1.05), 368, -13); put(load(quick, 1.2), 380, -18); put(load(quick, 1.05), 392, -17); put(load(hit, .75), 400, -10); put(load(boom, .85, lp=200), 402, -10, dur=1.3, fade=.6)
put(load(back, 1.1), 420, -15); put(load(wsh, 1.1), 418, -14); put(load(soft, 1.15), 428, -16)              # it shrinks onto the wall of brands
for f, r in ((433, .9), (434, 1.05), (435, .8)): put(load(tick, r), f, -15)
flash(444, -12, .9); put(load(soft, .8), 445, -11); flash(455, -15)
put(load(quick, .85), 473, -17); put(load(boom, .8, lp=180), 474, -8, dur=1.0, fade=.6); put(load(hit, .7), 473, -13)

mix *= 10 ** (-2.0 / 20); pk = np.abs(mix).max(); mix = np.tanh(mix / .9) * .9; k = int(.15 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]
with wave.open(HERE + "/../assets/audio/sfx-gone.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
print("%.4f s, peak before limiting %.2f" % (N / SR, pk))
