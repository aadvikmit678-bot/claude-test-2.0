"""What is on screen in 01 ("Meet The Marketing Genius Behind Cal AI"), every 0.25 s: one decode pass at 4 frames a second, 64x36,
then each frame takes the type of the nearest of ~260 frames labelled by eye from the contact sheets, smoothed over 0.75 s.
A = Alfie alone, full frame   S = split screen (both webcams on navy)   H = the host alone   D = bullet slide
R = screen recording or graphic   K = black.   Also measures burned-in captions on Alfie's shots (a bright box low in the middle).
usage: python3 -I onscreen01.py 01_marketing-genius.mp4 OUT.json"""
import json, subprocess, sys

import numpy as np

video, out = sys.argv[1], sys.argv[2]; F = 4.0
raw = subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-i", video, "-vf", "fps=4,scale=64:36:flags=area", "-an", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
X = np.frombuffer(raw, np.uint8).reshape(-1, 36, 64, 3).astype(np.float32); n = len(X)


def ts(s): m, x = s.split(":"); return int(m) * 60 + float(x)


L={'A':'0:04 1:00 4:44 4:52 5:00 5:08 5:16 5:24 5:32 5:40 6:20 6:36 6:44 6:52 7:00 7:08 7:16 7:24 8:12 8:20 8:28 8:36 8:44 8:52 9:40 9:48 9:56 12:20 12:28 14:28 14:36 14:44 14:52 16:20 16:28 16:36 16:44 16:52 17:00 17:08 17:16 17:24 18:44 18:52 19:00 19:08 19:32 19:40 19:48 20:04 20:12 20:20 20:28 20:36 20:44 21:00 21:08 21:16 24:28 24:36 24:44 24:52 25:00 25:08 25:16 32:04 32:12 32:20 32:28 32:36 32:44 34:36 34:44',
   'S':'3:40 3:48 4:04 4:12 5:48 5:56 6:04 6:12 7:32 7:40 7:48 8:04 9:00 9:08 9:16 9:24 9:32 11:16 11:24 11:32 11:40 11:48 11:56 12:04 12:12 13:32 13:40 13:48 14:04 14:12 14:20 15:00 15:08 15:16 15:24 15:32 15:40 15:48 15:56 16:04 16:12 17:32 17:40 19:16 23:56 24:04 24:12 24:20 25:24 25:32 25:40 25:48 33:48 33:56 34:04 34:12 34:20 34:28',
   'H':'1:16 1:48 2:20 2:28 3:00 33:00',
   'D':'1:08 1:24 1:32 1:40 3:16 3:24 3:32 10:04 10:12 10:20 10:28 10:36 10:44 10:52 11:00 11:08 12:36 12:44 12:52 13:00 13:08 13:16 13:24 17:48 17:56 18:04 18:12 18:20 18:28 18:36 34:52 35:00 35:08',
   'R':'0:12 0:20 0:28 0:36 0:44 0:52 1:56 2:04 2:12 2:36 2:44 2:52 3:08 3:56 4:20 4:28 4:36 6:28 7:56 13:56 19:24 19:56 20:52 21:24 21:32 21:40 21:48 21:56 22:04 22:12 22:20 22:28 22:36 22:44 22:52 23:00 23:08 23:16 23:24 23:32 23:40 23:48 25:56 26:04 26:12 26:20 26:28 26:36 26:44 26:52 27:00 27:08 27:16 27:24 27:32 27:40 27:48 27:56 28:04 28:12 28:20 28:28 28:36 28:44 28:52 29:00 29:08 29:16 29:24 29:32 29:40 29:48 29:56 30:04 30:12 30:20 30:28 30:36 30:44 30:52 31:00 31:08 31:16 31:24 31:32 31:40 31:48 31:56 32:52 33:08 33:16 33:24 33:32 33:40',
   'K':'35:16'}
ex, lab = [], []
for k, v in L.items():
    for t in v.split():
        i = int(round(ts(t) * F))
        if i < n: ex.append(X[i].ravel()); lab.append(k)
E, lab, Xf = np.array(ex), np.array(lab), X.reshape(n, -1)
dd = np.maximum((Xf ** 2).sum(1)[:, None] + (E ** 2).sum(1)[None, :] - 2 * Xf @ E.T, 0) / Xf.shape[1]; best = lab[dd.argmin(1)].copy()
for _ in range(2):
    for i in range(1, n - 1):
        if best[i] != best[i - 1] and best[i] != best[i + 1] and best[i - 1] == best[i + 1]: best[i] = best[i - 1]
cap = (X[:, 29:34, 18:46].mean(3) > 200).mean((1, 2)); runs = []
for i in range(n):
    if runs and runs[-1][2] == best[i]: runs[-1][1] = i + 1
    else: runs.append([i, i + 1, best[i]])
json.dump([dict(k=str(k), t0=a / F, t1=b / F, dur=(b - a) / F, caption=bool(k == "A" and cap[a:b].mean() > .05)) for a, b, k in runs], open(out, "w"), indent=0)
print(len(runs), "runs")
