"""The first shot's cut-outs: Kanye with the mic (reel Df2x9SEMlzt, 7.13-7.86 s, handle painted out, the reel's own zoom taken
out) and the Dropout Bear (raw 06, 9:55.8-9:57.2). usage: python3 prep_collage.py REELS_DIR RAW_DIR WORK"""
import sys
sys.argv = sys.argv[:4]
import cv2, numpy as np, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prep_open.py")).read().split("# 1. The booth")[0]; exec(src)
cv2.setNumThreads(4)
F = grab(REELS + "/Df2x9SEMlzt/video.mp4", 6.9 + 15 / 60, 42); G = [cv2.cvtColor(f, 6) for f in F]; R = 25
mk = np.zeros((1080, 1440), np.uint8); mk[40:1040, 30:300] = 255; mk[40:440, 300:700] = 255; mk[60:1000, 1080:1420] = 255   # the room, not him
p0 = cv2.goodFeaturesToTrack(G[R], 500, .01, 9, mask=mk)
for i, f in enumerate(F):
    x0, y0, x1, y1 = 620, 945, 830, 1030; b = f[y0:y1, x0:x1]; g = b.astype(np.int16); k = ((g[..., 0] - cv2.GaussianBlur(b, (0, 0), 16).astype(np.int16)[..., 0]) > 10).astype(np.uint8); k = cv2.dilate(k, np.ones((9, 9))); f[y0:y1, x0:x1] = cv2.inpaint(b, k, 6, cv2.INPAINT_TELEA)
    p1, st, _ = cv2.calcOpticalFlowPyrLK(G[R], G[i], p0, None, winSize=(41, 41), maxLevel=5); ok = st[:, 0] == 1; M, inl = cv2.estimateAffinePartial2D(p1[ok], p0[ok], ransacReprojThreshold=2.5)
    s = np.hypot(M[0, 0], M[1, 0]); f = cv2.warpAffine(f, M, (1440, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if i % 8 == 0: print(i, "scale %.3f shift %.1f %.1f inliers %d" % (s, M[0, 2], M[1, 2], inl.sum()))
    a = matte(f); cv2.imwrite("%s/ptr_%02d.png" % (W, i), f); cv2.imwrite("%s/ptr_m_%02d.png" % (W, i), (a * 255).astype(np.uint8))
B = grab(raw("06"), 595 + 24 / 30, 44, fps=30)
for i, f in enumerate(B): f = f[0:720, 112:1148]; cv2.imwrite("%s/bear_%02d.png" % (W, i), f); cv2.imwrite("%s/bear_m_%02d.png" % (W, i), (matte(f) * 255).astype(np.uint8))
print(len(F), len(B))
# straight frame pulls: the sampler's keys in front of him (raw 06), the two passes round the shoe behind the counter (raw 27)
for name, k, t, n in (("keys", "06", 516.7, 48), ("sa", "27", 6.55, 20), ("sb", "27", 16.5, 43)): subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", raw(k), "-frames:v", str(n), "-q:v", "2", "%s/%s_%%02d.jpg" % (W, name)], stdin=subprocess.DEVNULL, check=True)
