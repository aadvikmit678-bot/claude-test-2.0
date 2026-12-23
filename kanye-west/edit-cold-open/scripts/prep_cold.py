"""The speech for the cold open: the frames of the user's caption-free clip, and the same moments in the Drive folder's 4K film, from which sharpen_cold.py learns.
usage: python3 prep_cold.py CLIP FILM13 WORK
CLIP: "2005 Kanye West Wins Grammy Best Rap Album …" (the user's Drive link), 1280x720, 29.97 fps, the whole speech, no captions; only the Recording Academy's mark at the bottom, which the crop leaves out.
FILM13: kanye-src/raw/13_edit-i-guess-well-never-know.mp4, the same recording enlarged to 4K, without "you need to appreciate every moment" and "until it's past".
Writes WORK/src/NNNN.jpg (NNNN: frame of the clip, from 0), WORK/need.txt (the frames the scene uses), WORK/twin/{a,b,c}/NNNN.jpg (2560x1440, 30 a second), WORK/pairs.json ([part, twin frame, clip frame, difference])."""
import glob, json, os, subprocess, sys
from multiprocessing import Pool
import cv2
import numpy as np
CLIP, FILM, W = sys.argv[1:4]
CUT = ((0, 1289), (42, 1350), (87, 1437), (145, 1543), (200, 1610), (237, 3430), (273, 3478), (299, 3515), (338, 3626)); END = 396                          # as in build_cold.py; every piece runs 4 frames on at both ends, for the bends
TWIN = {"a": (18.80, 3.80, 24.05), "b": (29.20, 2.30, 22.12), "c": (36.60, 8.90, 77.65)}                     # where the 4K film shows the speech (s), for how long, and how much later the clip has it
grey = lambda p: cv2.resize(cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2GRAY).astype(np.float32), (640, 360), interpolation=cv2.INTER_AREA)[:300]


def need(): return sorted({n for (f, s), g in zip(CUT, [c[0] for c in CUT[1:]] + [END]) for n in range(s - 4, s + g - f + 4)})


def pair(q):
    """The clip frame that shows the same moment as frame n of the film's part p."""
    p, n = q; t, _, off = TWIN[p]; a = grey("%s/twin/%s/%04d.jpg" % (W, p, n)); c = round((t + n / 30 + off) * 30000 / 1001); r = [(float(np.abs(a - grey("%s/src/%04d.jpg" % (W, k))).mean()), k) for k in range(c - 4, c + 5) if os.path.exists("%s/src/%04d.jpg" % (W, k))]
    return [p, n, min(r)[1], min(r)[0]] if r else None


if __name__ == "__main__":
    N = need(); os.makedirs(W + "/src", exist_ok=True); open(W + "/need.txt", "w").write(" ".join(map(str, N)))
    for a, b in ((1276, 1672), (3412, 3706)): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", CLIP, "-vf", "select=between(n\\,%d\\,%d)" % (a, b), "-fps_mode", "passthrough", "-q:v", "1", "-qmin", "1", "-start_number", str(a), W + "/src/%04d.jpg"], check=True)
    for p, (t, d, _) in TWIN.items(): os.makedirs("%s/twin/%s" % (W, p), exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-t", str(d), "-i", FILM, "-vf", "fps=30,scale=2560:1440:flags=area", "-q:v", "1", "-qmin", "1", "-start_number", "0", "%s/twin/%s/%%04d.jpg" % (W, p)], check=True)
    with Pool(4) as p: R = [x for x in p.map(pair, [(k, n) for k in TWIN for n in range(len(glob.glob("%s/twin/%s/*.jpg" % (W, k))))], chunksize=8) if x]
    json.dump(R, open(W + "/pairs.json", "w")); print(len(N), "frames needed;", len(R), "pairs, %.2f apart on average" % np.mean([x[3] for x in R]))
