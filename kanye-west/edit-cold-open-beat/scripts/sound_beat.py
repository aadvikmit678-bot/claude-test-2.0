"""The sound of the opening on the beat: his three phrases, moved like the picture. Nothing else: the user had the thumps on the drum hits taken out ("remove the dun dun sfx from beginning") and lays the music in their own editor.
usage: python3 sound_beat.py      reads ../../edit-cold-open/assets/audio/speech.wav, writes ../assets/audio/speech.wav"""
import os, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SR, F = 48000, 1600; sys.argv = ["x", "", "x", ""]; sys.path.insert(0, HERE + "/../../edit-cold-open/scripts"); os.environ.setdefault("COOLVETICA", HERE + "/../../edit/assets/fonts/InterDisplay-SemiBold.otf"); import build_beat as P          # the plan only: where his phrases lie (any font will do)
s = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", HERE + "/../../edit-cold-open/assets/audio/speech.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); say = np.zeros((P.N * F, 2))
for a, b, n in P.HIS: x = s[b * F:(b + n) * F].copy(); k = 240; x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; say[a * F:a * F + len(x)] = x
with wave.open(HERE + "/../assets/audio/speech.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(say, -1, 1) * 32767).astype("<i2").tobytes())
print("speech.wav: %.3f s" % (P.N / 30))
