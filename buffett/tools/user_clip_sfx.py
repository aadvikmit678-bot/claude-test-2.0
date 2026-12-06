"""The sound effects inside the user's Berkshire Hathaway clip, lifted out so version A's SFX cut can play them exactly
as the clip has them (the user on A r6: "the Berkshire Hathaway click, click, click ... as in the original video that I
gave you ... I want that SFX to be the same").

The clip's audio is A r3's film sound (from r3 34.999 s; the clip was cut from the r3 render) with the editor's effects
laid over it: a click on every photo card, clicks on the stepped frame, the "Same" glitch and the rest. Subtracting the
r3 sound (aligned to the sample, at its least-squares gain) leaves those effects; a high-pass and a slow downward
expander then take out the r3 music and the codec's residue between them. The level is set so the effects stand
against r6's voice as they stood against r3's in the clip.

usage: python3 -I tools/user_clip_sfx.py CLIP.mp4 R3.mp4 R6_VOICE.wav FILM_AT OUT.wav
  FILM_AT: where the clip starts on the r6 film (33.316667)"""
import subprocess
import sys

import numpy as np

SR = 48000
clip_p, r3_p, voice_p, film_at, out = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5]


def rd(path, ss=None, t=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", f"{ss:.4f}"] if ss is not None else []) + \
          (["-t", f"{t:.4f}"] if t else []) + ["-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


clip = rd(clip_p)
n = len(clip)
r3 = rd(r3_p, 34.90, n / SR + 0.25)
cm, rm = clip.mean(1), r3.mean(1)
best = (-2.0, 0)
for off in range(0, len(rm) - n):                                   # sample-exact alignment
    seg = rm[off: off + n]
    c = float(np.dot(seg, cm) / (np.linalg.norm(seg) * np.linalg.norm(cm) + 1e-12))
    if c > best[0]:
        best = (c, off)
corr, off = best
seg = r3[off: off + n]
g = float((seg * clip).sum() / ((seg * seg).sum() + 1e-12))
res = clip - g * seg
print(f"r3 at {34.90 + off / SR:.4f} s, correlation {corr:.3f}, its gain in the clip {g:.3f}")

# the music r3 had under the voice sits mostly below 150 Hz in what is left: a 4th-order high-pass at 120 Hz
from scipy.signal import butter, sosfiltfilt                         # noqa: E402
res = sosfiltfilt(butter(4, 120, "hp", fs=SR, output="sos"), res, axis=0).astype(np.float32)

# downward expander on a 2 ms / 60 ms envelope: below the floor (the codec's residue between the effects) down by up
# to 18 dB, the effects themselves untouched
env = np.abs(res).max(axis=1)
att, rel = np.exp(-1 / (0.002 * SR)), np.exp(-1 / (0.060 * SR))
e = np.zeros_like(env)
acc = 0.0
for i, v in enumerate(env):
    acc = att * acc + (1 - att) * v if v > acc else rel * acc + (1 - rel) * v
    e[i] = acc
floor = float(np.percentile(e, 30))
thr = floor * 10 ** (9 / 20)                                         # 9 dB over the residue's floor opens it
gain = np.clip((e / thr) ** 2, 10 ** (-18 / 20), 1.0)
res = res * gain[:, None]

# level: against the voice. The clip's voice is r3's at gain g; r6's voice over the same words is measured here
W = int(0.02 * SR)                                                  # r6's voice can sit a millisecond off the clip
voice = rd(voice_p, film_at - W / SR, n / SR + 2 * W / SR + 0.05).mean(1)
seg3 = rm[off: off + n]
best_v = max(range(0, 2 * W), key=lambda j: float(np.dot(seg3[: len(voice) - j], voice[j: j + n][: len(seg3)])))
vm = voice[best_v: best_v + n]
m = min(len(vm), len(seg3))
k = float(np.dot(seg3[:m], vm[:m]) / (np.dot(vm[:m], vm[:m]) + 1e-12))   # r3's sound projected on r6's voice
print(f"r6's voice sits {(best_v - W) / SR * 1000:+.1f} ms from the clip")
scale = 1.0 / (g * k) if g * k > 0 else 1.0
res *= scale
print(f"r3's voice is {20 * np.log10(abs(k)):+.1f} dB against r6's: the effects scaled {20 * np.log10(scale):+.1f} dB")
peak = float(np.abs(res).max())
print(f"effects layer: {n / SR:.3f} s, peak {20 * np.log10(peak):.1f} dBFS, RMS "
      f"{20 * np.log10(np.sqrt(np.mean(res ** 2)) + 1e-12):.1f} dBFS")
tmp = out + ".f32"
res.astype(np.float32).tofile(tmp)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp,
                "-c:a", "pcm_s24le", out], check=True)
subprocess.run(["rm", "-f", tmp])
print("->", out)
