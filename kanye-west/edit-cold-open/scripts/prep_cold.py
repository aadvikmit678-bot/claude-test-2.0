"""The speech for the cold open: its frames, and him cut out of the blue stage, so that words can stand behind him.
usage: python3 prep_cold.py CLIP WORK [frame,frame,...]     CLIP: the user's speech clip (reel Dfhl5Qrtsvn without music: 1440x1080, 30 fps); writes WORK/src and WORK/matte
The clip's own captions sit at rows 979-1033, so only the rows above 972 are ever used."""
import os, subprocess, sys
from multiprocessing import Pool
import cv2
import numpy as np
CLIP, D = sys.argv[1:3]; H, LAST, CUT, CROWN = 972, 636, 380, 23                               # the speech is frames 0-635; the reel itself cuts to another take at 380


def raw(n):
    """How blue a pixel is against how bright it is: 0 on the suit, below 0 on skin, .1-.3 in his hair, .3-.7 on every tone of the set."""
    s = cv2.resize(cv2.imread(D + "/src/%04d.jpg" % n)[:H], (720, 486), interpolation=cv2.INTER_AREA); s = cv2.bilateralFilter(cv2.medianBlur(s, 5), 9, 38, 7).astype(np.float32); b, g, r = cv2.split(s); top = s.max(2)
    k = (b - r) / (top + 22); warm = np.clip((r - b + 6) / 22, 0, 1); white = np.clip((top - 172) / 30, 0, 1) * np.clip((.20 - k) / .07, 0, 1); f = np.clip((.255 - k) / .09, 0, 1)
    y, x = np.mgrid[0:486, 0:720].astype(np.float32); core = ((warm > .6) & (y < 300)).astype(np.uint8); ys, xs = np.where(cv2.morphologyEx(core, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) > 0)
    if len(xs) > 400:                                                               # round his face the hair may be a little blue, as long as it is not green too, like the set
        cx, cy = np.median(xs), np.median(ys); near = np.clip((1.15 - ((x - cx) / 78) ** 2 - ((y - (cy - 36)) / 98) ** 2) / .2, 0, 1); f = np.maximum(f, near * np.clip((.36 - k) / .07, 0, 1) * np.clip((.07 - (g - r) / (top + 22)) / .05, 0, 1))
    return np.maximum(f, np.maximum(warm, white))


def solid(f):
    """One shape without holes."""
    E = lambda n: cv2.getStructuringElement(2, (n, n)); m = cv2.morphologyEx((f > .5).astype(np.uint8), cv2.MORPH_OPEN, E(7)); n, l, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return m
    m = cv2.morphologyEx((l == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8), cv2.MORPH_CLOSE, E(15)); p = cv2.copyMakeBorder(m, 1, 0, 1, 1, cv2.BORDER_CONSTANT, value=0); q = p.copy(); cv2.floodFill(q, np.zeros((q.shape[0] + 2, q.shape[1] + 2), np.uint8), (0, 0), 1)
    if m[:, 0].any(): q[-1, 1] or cv2.floodFill(q, np.zeros((q.shape[0] + 2, q.shape[1] + 2), np.uint8), (1, q.shape[0] - 1), 1)       # below the raised arm the set is still the set
    p[(q == 0)] = 1; return cv2.morphologyEx(p[1:, 1:-1], cv2.MORPH_OPEN, E(13))


def one(n):
    ms = [solid(raw(i)).astype(np.float32) for i in range(n - 2, n + 3) if 0 <= i < LAST and (i < CUT) == (n < CUT)]; m = np.median(np.array(ms if len(ms) % 2 else ms[:-1]), 0)
    top = int(np.where(m[:, 150:].any(1))[0][0]); w = [int((m[r, 150:] > .5).sum()) for r in range(top, top + 190)]; neck = top + 70 + int(np.argmin(w[70:140])); hd = (m[:neck] > .5).astype(np.uint8); hd[:, :150] = 0
    c = max(cv2.findContours(hd, 0, 2)[0], key=cv2.contourArea); h = np.zeros_like(hd); cv2.fillConvexPoly(h, cv2.convexHull(c), 1); top = int(np.where(h.any(1))[0][0])
    # the crown of his hair is lit as blue as the set, so the key stops about 24 rows short of it: from the width of his head at the forehead, close it with the round, flat-topped curve his hair has
    rows = [np.where(h[r])[0] for r in range(top + 34, top + 56)]; xl, xr = np.median([r[0] for r in rows]), np.median([r[-1] for r in rows]); y0, y1 = top - CROWN, top + 46; y, x = np.mgrid[0:neck, 0:720].astype(np.float32)
    dome = (np.abs((x - (xl + xr) / 2) / ((xr - xl) / 2 + 1)) ** 2.7 + (np.abs(y - y1) / (y1 - y0)) ** 2.3 < 1) & (y <= y1); m[:neck] = np.maximum(m[:neck], np.maximum(h, dome))
    for r in range(neck - 8, min(neck + 230, 372)): x = np.where(m[r, 150:] > .5)[0]; m[r, 150 + x[0]:150 + x[-1] + 1] = 1 if len(x) else 0                  # the shadow inside his collar is blue too: from shoulder to shoulder it is all him
    a = cv2.resize(cv2.GaussianBlur(m, (0, 0), 2.2), (1440, H), interpolation=cv2.INTER_CUBIC); cv2.imwrite(D + "/matte/%04d.png" % n, (np.clip((a - .36) / .30, 0, 1) * 255).astype(np.uint8))


if __name__ == "__main__":
    cv2.setNumThreads(1); only = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(LAST); [os.makedirs(D + "/" + s, exist_ok=True) for s in ("src", "matte")]
    if len(sys.argv) < 4: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", CLIP, "-frames:v", str(LAST), "-q:v", "2", "-start_number", "0", D + "/src/%04d.jpg"], check=True)
    with Pool(4) as p: list(p.imap_unordered(one, only, chunksize=8))
