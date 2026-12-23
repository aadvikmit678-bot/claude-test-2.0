"""The sound of the cold open: assets/audio/speech.wav (his words, cut like the picture), 5.13 s, from "Everybody" (0.05 s before it) to 0.1 s after "know". No music and, since v4, no effects.
usage: python3 sound_cold.py CLIP   (CLIP: the user's first upload of the speech, reel Dfhl5Qrtsvn without music, 30 fps. The caption-free clip the picture comes from now is the same recording with the hall in it)
The speech comes gated: between his lines there is no sound at all, so cutting those gaps out leaves no trace. Its level is brought to the voiceover's (-20.9 LUFS), a shade over it."""
import os, re, subprocess, sys, wave
import numpy as np
CLIP = sys.argv[1]; SR, F = 48000, 1600; N = 392 * F; FIRST = 238
HERE = os.path.dirname(os.path.abspath(__file__))
CUT = ((0, 3), (42, 64), (87, 152), (145, 258), (200, 325), (237, 389), (273, 437), (299, 475), (338, 586))                                   # the same cuts as in build_cold.py, in frames of this upload


def write(name, x):
    p = os.path.join(HERE, "../assets/audio", name)
    with wave.open(p, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).round().astype("<i2").tobytes())
    return p


def lufs(p): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])


a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", CLIP, "-t", "22", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64); talk = np.zeros((N, 2)); r = 240
for (f, s), nxt in zip(CUT, [c[0] for c in CUT[1:]] + [392]): x = a[s * F:(s + nxt - f) * F].copy(); x[:r] *= np.linspace(0, 1, r)[:, None]; x[-r:] *= np.linspace(1, 0, r)[:, None]; talk[f * F:nxt * F] = x
write("speech.wav", talk); talk *= 10 ** ((-20.3 - lufs(write("speech.wav", talk))) / 20)                    # the level is set on the whole speech
talk = talk[FIRST * F:]; talk[:192] *= np.linspace(0, 1, 192)[:, None]; p = write("speech.wav", talk); print("speech %.4f s, %.1f LUFS, peak %.2f" % (len(talk) / SR, lufs(p), np.abs(talk).max()))
