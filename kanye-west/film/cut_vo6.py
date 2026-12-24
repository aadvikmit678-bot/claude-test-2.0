"""The film's voiceover from v14 on: like cut_vo5.py, and the three pauses inside the new opening lines are cut ("industry" | "Kanye", "West" | "A college", "empire" | "Music": 13, 11 and 12 frames), so that the opening runs as fast as the reel.
All in whole frames: everything after the opening is 36 frames earlier than in v13; film time = time in the first recording - .2667 s from "Back" on.
usage: python3 cut_vo6.py      reads ../edit-hated/assets/audio/vo-new.mp3 (12.12 s) and ../edit-yeezy/assets/audio/vo.mp3 (81.63 s); writes vo-v6.flac and ../edit-hated/assets/audio/vo-v2.wav (the new lines at the film's level)
The new recording is 4.8 dB quieter and duller than the first (up to 6 dB less above 5 kHz): a gentle equaliser and the same loudness bring them together."""
import os, re, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SR, F = 48000, 1600; NEW, OLD = HERE + "/../edit-hated/assets/audio/vo-new.mp3", HERE + "/../edit-yeezy/assets/audio/vo.mp3"
EQ = "highshelf=f=5200:g=4.2:t=s:w=.7,lowshelf=f=190:g=1.6:t=s:w=.7,equalizer=f=2100:t=q:w=.8:g=-1.2"


def load(p, af=None): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p] + (["-af", af] if af else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()


def lufs(x, name="/tmp/_l.wav"):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])


new, old = load(NEW, EQ), load(OLD); gain = lufs(old) - lufs(new); new = new * 10 ** (gain / 20); pk = np.abs(new).max()
if pk > .89: new = np.where(np.abs(new) > .7, np.sign(new) * (.7 + .19 * np.tanh((np.abs(new) - .7) / .19)), new)                              # round off the few peaks above -1 dB
# the pauses of the new lines: from (s), how many frames go
Y = 384; q = np.linspace(0, 1, Y, dtype=np.float32); line, at = [], 0
for t, n in ((3.010, 13), (4.420, 11), (8.190, 12)):
    i = round(t * SR); j = i + n * F; line += [new[at:i], new[i:i + Y] * (1 - q) + new[j:j + Y] * q]; at = j + Y
    print("pause at %.2f s: %d frames out, loudest around the joint %.1f dB" % (t, n, 20 * np.log10(max(np.abs(new[i - 480:i + Y]).max(), np.abs(new[j - 480:j + Y]).max()) + 1e-9)))
new = np.concatenate(line + [new[at:]]); CUT = 36
#          film frame, sound, from (s), to (s), fade in, fade out (ms)
PARTS = ((0, new, 0., 11.985 - CUT / 30, 0, 30), (360 - CUT, old, 8.62, 11.262, 12, 14), (439 - CUT + 4, old, 14.6333 + 4 / 30 - .9333333, 53.141, 12, 0))
N = (2555 - CUT) * F; out = np.zeros(N, np.float32)
fade = lambda x, a, b: x * np.concatenate([np.linspace(0, 1, a), np.ones(len(x) - a - b), np.linspace(1, 0, b)]).astype(np.float32)
for f, x, a, b, i, o in PARTS[:2]: s = fade(x[round(a * SR):round(b * SR)].copy(), i * SR // 1000, o * SR // 1000); out[f * F:f * F + len(s)] += s
# from here on the cuts of vo-v4: "drop him" | "Within a week" 12 frames shorter, "anywhere near him" | "But" 3 shorter with 93 frames of room for the user's concert shots
X = 480; w = np.linspace(0, 1, X, dtype=np.float32); f0, _, a, *_ = PARTS[2]; seg = []; at = round(a * SR)
for t, n, room in ((53.141, 12, 0), (63.6667, 3, 93)):
    i = round(t * SR); j = i + n * F; seg.append(old[at:i]); seg.append(np.concatenate([old[i:i + X] * (1 - w), np.zeros(room * F - X, np.float32), old[j:j + X] * w]) if room else old[i:i + X] * (1 - w) + old[j:j + X] * w); at = j + X
s = np.concatenate(seg + [old[at:]]); s[:X] *= w; m = min(len(s), N - f0 * F); out[f0 * F:f0 * F + m] += s[:m]
save = lambda p, x, c: subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-"] + c + [p], input=x.astype(np.float32).tobytes(), check=True)
save(HERE + "/vo-v6.flac", out, ["-c:a", "flac", "-sample_fmt", "s32"]); save(HERE + "/../edit-hated/assets/audio/vo-v2.wav", out[:(360 - CUT) * F], ["-c:a", "pcm_s16le"])
print("gain %.2f dB, peak of the new lines before rounding %.2f; vo-v6.flac %.4f s" % (gain, pk, len(out) / SR))
