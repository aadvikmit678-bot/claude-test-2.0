"""Effects for the two joins of build_fill.py: album/assets/audio/sfx-album.wav (28 frames) and know/assets/audio/sfx-know.wav (37 frames).
usage: python3 sound_fill.py EARSHOT_DIR     the sounds and helpers are those of ../../edit-gone/scripts/sound_gone.py"""
import os, subprocess, sys, wave
import numpy as np
E = sys.argv[1]; S = "/root/.claude/skills/sound-effects/sfx/"; G = "/root/.claude/skills/ghost-editor/library/sfx/"; SR, F = 48000, 1600; HERE = os.path.dirname(os.path.abspath(__file__))


def load(p, rate=1.0, lp=None):
    f = ["aresample=%d" % SR] + (["asetrate=%d" % (SR * rate), "aresample=%d" % SR] if rate != 1 else []) + (["lowpass=f=%d" % lp] if lp else []); x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", ",".join(f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy(); return x / np.abs(x).max()


def put(mix, x, frame, db, dur=None, fade=.03):
    x = (x[:int(dur * SR)] if dur else x).copy(); n = min(int(fade * SR), len(x) // 2); x[-n:] *= np.linspace(1, 0, n)[:, None]; e = np.convolve((x ** 2).sum(1), np.ones(480), "same"); i = int(frame * F) - int(np.argmax(e)); j = max(0, -i); i = max(i, 0); m = min(len(x) - j, len(mix) - i)
    if m > 0: mix[i:i + m] += x[j:j + m] * 10 ** (db / 20)


soft, boom, hit, tick, shut = S + "impact/kenney-impact-impactsoft-heavy-000.ogg", G + "cc0-deep-boom.wav", S + "impact/fs524817.ogg", S + "tick/fs721514.ogg", E + "/shutter.wav"
a = np.zeros((28 * F, 2)); put(a, load(shut, 1.1), .6, -17, .2); put(a, load(tick, .8), 8, -12); put(a, load(tick, 1.1), 9.5, -17); put(a, load(shut), 17.6, -15, .2); put(a, load(soft, 1.05), 17.5, -10); put(a, load(hit, 1.05), 17, -14)
k = np.zeros((37 * F, 2)); put(k, load(hit, .78), 21, -7); put(k, load(boom, 1., 210), 22, -6, .5, .35); put(k, load(soft, .8), 21.5, -9)
for n, x in (("album", a), ("know", k)):
    x[-3 * F:] *= np.linspace(1, 0, 3 * F)[:, None]; os.makedirs(HERE + "/../%s/assets/audio" % n, exist_ok=True)
    with wave.open(HERE + "/../%s/assets/audio/sfx-%s.wav" % (n, n), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(np.tanh(x / .9) * .9, -1, 1) * 32767).astype("<i2").tobytes())
    print(n, "peak %.2f" % np.abs(x).max())
