"""Tag every shot in a shots.py JSON as real footage or a photo with a slow zoom/pan.
usage: python3 -I motion.py VIDEO SHOTS.json   (run shots.py first; adds "motion" and "kind" to each shot in place)
Between frames 0.25 s apart it undoes any zoom, pan or turn, then counts the pixels that still changed. A photo leaves
almost nothing, however it is moved; footage leaves the people in it. kind: photo (< 0.35 %), low (< 1.2 %: look before
using, it can be a locked-off or very dark shot), video, short (under 0.35 s, not measured). A photo under a grain, VHS
or fire overlay reads as video, and a drone or product shot in which nothing moves reads as photo."""
import json
import subprocess
import sys

import cv2
import numpy as np

video, path = sys.argv[1], sys.argv[2]
W, H, FPS, CAP = 480, 270, 4, 12
meta = json.load(open(path))
shots = meta["shots"]


def resid(a, b):
    g = min(4.0, 200.0 / max(20.0, float(np.percentile(a, 99))))              # lift dark shots so their motion counts
    a, b = (cv2.GaussianBlur(cv2.convertScaleAbs(x, alpha=g), (0, 0), 1.2) for x in (a, b))
    best = np.abs(a.astype(np.float32) - b)
    orb = cv2.ORB_create(500)
    ka, da = orb.detectAndCompute(a, None)
    kb, db = orb.detectAndCompute(b, None)
    if da is not None and db is not None and len(ka) > 12 and len(kb) > 12:
        m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
        if len(m) > 12:
            M, _ = cv2.estimateAffinePartial2D(np.float32([ka[x.queryIdx].pt for x in m]),
                                               np.float32([kb[x.trainIdx].pt for x in m]),
                                               method=cv2.RANSAC, ransacReprojThreshold=1.5)
            if M is not None:
                w = cv2.warpAffine(a, M, (W, H))
                ok = cv2.warpAffine(np.full((H, W), 255, np.uint8), M, (W, H)) > 250
                d = np.where(ok, np.abs(w.astype(np.float32) - b), 0)
                if ok.mean() > .7 and d.mean() < best.mean():
                    best = d
    c = best[int(H * .08):int(H * .80), int(W * .08):int(W * .92)]            # leave out corner bugs and low captions
    return float((c > 14).mean() * 100)


want = {}                                                                     # frame index -> shot, first frame of a pair
for n, s in enumerate(shots):
    ks = [k for k in range(int(s["t0"] * FPS), int(s["t1"] * FPS) + 1) if k / FPS >= s["t0"] + .04 and (k + 1) / FPS <= s["t1"] - .04]
    if len(ks) > CAP:
        ks = [ks[int(j * (len(ks) - 1) / (CAP - 1))] for j in range(CAP)]
    for k in ks:
        want[k] = n
got = [[] for _ in shots]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={FPS},scale={W}:{H}", "-an", "-pix_fmt", "gray",
                      "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
prev, k = None, 0
while True:
    raw = p.stdout.read(W * H)
    if len(raw) < W * H:
        break
    cur = np.frombuffer(raw, np.uint8).reshape(H, W)
    if prev is not None and (k - 1) in want:
        got[want[k - 1]].append(resid(prev, cur))
    prev, k = cur, k + 1
for s, g in zip(shots, got):
    s["motion"] = round(float(np.median(g)), 2) if g else None
    s["kind"] = "short" if not g else "photo" if s["motion"] < .35 else "low" if s["motion"] < 1.2 else "video"
json.dump(meta, open(path, "w"), indent=0)
c = {q: sum(s["kind"] == q for s in shots) for q in ("video", "low", "photo", "short")}
print(meta["key"], c, flush=True)
