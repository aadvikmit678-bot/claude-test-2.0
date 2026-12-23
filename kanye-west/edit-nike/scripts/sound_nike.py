"""Effects for "Nike said no to royalties" v2: assets/audio/sfx-nike.wav, 48 frames. Only a soft shutter on the two cuts; the line is the voiceover's.
usage: python3 sound_nike.py EARSHOT_DIR     (earshot: shutter.wav)"""
import os, subprocess, sys, wave
import numpy as np
SR, F = 48000, 1600; HERE = os.path.dirname(os.path.abspath(__file__)); mix = np.zeros((48 * F, 2))
for f, db, r in ((13, -19, 1.1), (23, -19, 1.)):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1] + "/shutter.wav", "-af", "aresample=%d,asetrate=%d,aresample=%d" % (SR, SR * r, SR), "-t", "0.2", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    x /= np.abs(x).max(); x[-1440:] *= np.linspace(1, 0, 1440)[:, None]; i = int(f * F + 960) - int(np.argmax(np.convolve((x ** 2).sum(1), np.ones(480), "same"))); mix[i:i + len(x)] += x[:len(mix) - i] * 10 ** (db / 20)
with wave.open(HERE + "/../assets/audio/sfx-nike.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
print("peak %.2f" % np.abs(mix).max())
