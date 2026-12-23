"""The sound of the cold open: assets/audio/speech.wav (his words, cut like the picture) and assets/audio/sfx-cold.wav, 13.2 s each. No music.
usage: python3 sound_cold.py CLIP   (CLIP: the user's speech clip; the two effects are recorded sounds from the sound-effects skill library)
The speech comes gated: between his lines there is no sound at all, so cutting those gaps out leaves no trace. Its level is brought to the voiceover's (-20.9 LUFS), a shade over it."""
import os, re, subprocess, sys, wave
import numpy as np
CLIP = sys.argv[1]; S = "/root/.claude/skills/sound-effects/sfx/"; SR, F = 48000, 1600; N = 396 * F
HERE = os.path.dirname(os.path.abspath(__file__)); cache = {}
CUT = ((0, 3), (42, 64), (87, 152), (145, 258), (200, 325), (237, 389), (273, 437), (299, 475), (338, 586))                                   # as in build_cold.py


def write(name, x):
    p = os.path.join(HERE, "../assets/audio", name)
    with wave.open(p, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).round().astype("<i2").tobytes())
    return p


def lufs(p): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])


a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", CLIP, "-t", "22", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64); talk = np.zeros((N, 2)); r = 240
for (f, s), nxt in zip(CUT, [c[0] for c in CUT[1:]] + [396]): x = a[s * F:(s + nxt - f) * F].copy(); x[:r] *= np.linspace(0, 1, r)[:, None]; x[-r:] *= np.linspace(1, 0, r)[:, None]; talk[f * F:nxt * F] = x
write("speech.wav", talk); talk *= 10 ** ((-20.3 - lufs(write("speech.wav", talk))) / 20); print("speech", lufs(write("speech.wav", talk)), "LUFS, peak %.2f" % np.abs(talk).max())


def load(p, rate=1.0, a=0., b=None, lp=None, hp=None):
    k = (p, rate, a, b, lp, hp)
    if k not in cache:
        f = ["aresample=%d" % SR] + (["asetrate=%d" % (SR * rate), "aresample=%d" % SR] if rate != 1 else []) + (["highpass=f=%d" % hp] if hp else []) + (["lowpass=f=%d" % lp] if lp else [])
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a)] + (["-t", str(b - a)] if b else []) + ["-i", p, "-af", ",".join(f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy(); cache[k] = x / np.abs(x).max()
    return cache[k]


mix = np.zeros((N, 2))


def put(x, frame, db, peak=True, pan=0., dur=None, fade=.03):
    """`frame`: where the loudest 10 ms land (peak) or where the sound starts."""
    x = (x[:int(dur * SR)] if dur else x).copy(); n = min(int(fade * SR), len(x) // 2); x[-n:] *= np.linspace(1, 0, n)[:, None]
    e = np.convolve((x ** 2).sum(1), np.ones(480), "same"); i = int(frame * F) - (int(np.argmax(e)) if peak else 0); j = max(0, -i); i = max(i, 0); m = min(len(x) - j, N - i)
    if m > 0: mix[i:i + m] += x[j:j + m] * 10 ** (db / 20) * np.array([1 - max(pan, 0), 1 + min(pan, 0)])


wsh = S + "transition/fs-683096-woosh.ogg"
soft = S + "impact/kenney-impact-impactsoft-heavy-000.ogg"
# v2: the captions only fade in, so nothing else makes a sound. "opportunity" keeps its slide and the soft knock it stops on
put(load(wsh, 1.15), 21, -17); put(load(soft, .95), 24.5, -16)
mix[-4 * F:] *= np.linspace(1, 0, 4 * F)[:, None] ** 1.5; peak = np.abs(mix).max(); mix = np.tanh(mix / .72) * .72 if peak > .72 else mix
p = write("sfx-cold.wav", mix); print("effects", lufs(p), "LUFS, peak before limiting %.2f" % peak)
