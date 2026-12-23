"""The sound of the opening on the beat and of "From Rapping", without music: his speech and sound effects.
usage: python3 sound_beat.py EARSHOT_DIR      (shutter.wav from earshot; the rest are recorded sounds from the sound-effects and ghost-editor skill libraries)
writes assets/audio/speech.wav (his three phrases, moved like the picture), assets/audio/opening.wav (the same with the effects) and ../edit-rapping/assets/audio/sfx-rapping.wav
A muffled thump lies on each of the eighteen drum hits of the song, so the montage keeps its "dum dum dum" when no music is under it, and lies under the drums when it is. A deep hit where each passage starts and where the photo lands. No whooshes."""
import os, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); E = sys.argv[1]; S = "/root/.claude/skills/sound-effects/sfx/"; G = "/root/.claude/skills/ghost-editor/library/sfx/"; SR, F = 48000, 1600; cache = {}
sys.argv = ["x", "", "x", ""]; sys.path.insert(0, HERE + "/../../edit-cold-open/scripts"); os.environ.setdefault("COOLVETICA", HERE + "/../../edit-rapping/assets/fonts/InterDisplay-SemiBold.otf"); import build_beat as P          # the plan only: hits and phrases


def load(p, rate=1.0, lp=None, hp=None):
    k = (p, rate, lp, hp)
    if k not in cache:
        f = ["asetrate=%d" % (SR * rate), "aresample=%d" % SR] if rate != 1 else []
        if hp: f.append("highpass=f=%d" % hp)
        if lp: f.append("lowpass=f=%d" % lp)
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", ",".join(["aresample=%d" % SR] + f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy(); cache[k] = x / np.abs(x).max()
    return cache[k]


def put(mix, x, t, db, dur=None, fade=.03):                                  # its first loud moment on second t
    x = (x[:int(dur * SR)] if dur else x).copy(); n = min(int(fade * SR), len(x) // 2); x[-n:] *= np.linspace(1, 0, n)[:, None]
    e = np.convolve((x ** 2).sum(1), np.ones(240), "same"); on = int(np.argmax(e > .25 * e.max())); i = int(t * SR) - on; j = max(0, -i); i = max(i, 0); m = min(len(x) - j, len(mix) - i)
    if m > 0: mix[i:i + m] += x[j:j + m] * 10 ** (db / 20)


def save(p, x):
    with wave.open(p, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


soft, boom, hit, shut = S + "impact/kenney-impact-impactsoft-heavy-000.ogg", G + "cc0-deep-boom.wav", S + "impact/fs524817.ogg", E + "/shutter.wav"
s = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", HERE + "/../../edit-cold-open/assets/audio/speech.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
say = np.zeros((P.N * F, 2))
for a, b, n in P.HIS: x = s[b * F:(b + n) * F].copy(); k = 240; x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; say[a * F:a * F + len(x)] = x
fx = np.zeros_like(say); ten = len(P.TEN)
for i, h in enumerate(P.HITS):
    first = i in (0, ten); last = i in (ten - 1, len(P.HITS) - 1); put(fx, load(soft, (1., .93, 1.06)[i % 3]), h, -7.5 if first else -9.5 if last else -11.5)
    if first: put(fx, load(boom, 1.1, lp=260), h, -9, dur=1.2, fade=.7)
    if i in (6, 8, ten + 1, ten + 2, ten + 5, ten + 6): put(fx, load(shut, 1.1), h, -21, dur=.16)                                      # a shutter on the flips to negative and on the flashes
tail = np.ones(len(fx)); tail[-int(.05 * SR):] = np.linspace(1, 0, int(.05 * SR)); fx *= tail[:, None]
save(HERE + "/../assets/audio/speech.wav", say); mix = say + fx; print("opening: loudest %.2f" % np.abs(mix).max()); save(HERE + "/../assets/audio/opening.wav", np.tanh(mix / .95) * .95)
r = np.zeros((2 * SR, 2)); put(r, load(hit, .9), 0, -9); put(r, load(boom, 1., lp=260), .0, -8, dur=1.5, fade=.9); put(r, load(soft), 4 / 30, -12)
for f, d in ((19, -16), (27, -13.5), (35, -10)): put(r, load(soft, 1.1), f / 30, d)
print("From Rapping: loudest %.2f" % np.abs(r).max()); save(HERE + "/../../edit-rapping/assets/audio/sfx-rapping.wav", np.tanh(r / .95) * .95)
