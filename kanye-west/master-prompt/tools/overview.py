"""One picture of everything in the pack: assets/overview-*.jpg, every file by its name.   usage: python3 tools/overview.py PACK"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np
P = sys.argv[1] + "/assets/"; W, H = 256, 144


def one(f):
    if f.endswith((".mp4", ".webm")):
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip() or 0); b = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-ss", "%.3f" % (d * .45), *(["-c:v", "libvpx-vp9"] if f.endswith("webm") else []), "-i", f, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout; x = cv2.imdecode(np.frombuffer(b, np.uint8), -1)
    else: x = cv2.imread(f, -1)
    x = np.repeat(x[..., None], 3, 2) if x.ndim == 2 else x
    if x.shape[2] == 4: a = x[..., 3:] / 255.; c = ((np.add.outer(np.arange(x.shape[0]) // 40, np.arange(x.shape[1]) // 40) % 2) * 22 + 120)[..., None]; x = (x[..., :3] * a + c * (1 - a)).astype(np.uint8)
    k = min(W / x.shape[1], H / x.shape[0]); x = cv2.resize(x[..., :3], (max(int(x.shape[1] * k), 1), max(int(x.shape[0] * k), 1)), interpolation=cv2.INTER_AREA); c = np.full((H + 20, W + 4, 3), 26, np.uint8); c[(H - x.shape[0]) // 2:(H - x.shape[0]) // 2 + x.shape[0], (W - x.shape[1]) // 2:(W - x.shape[1]) // 2 + x.shape[1]] = x
    cv2.putText(c, os.path.basename(f)[:34], (3, H + 14), 0, .37, (120, 255, 120), 1, cv2.LINE_AA); return c


def sheet(out, folders, cols=9):
    R = []
    for d in folders:
        F = [f for f in sorted(glob.glob(P + d + "/*")) if f.lower().endswith((".mp4", ".webm", ".jpg", ".png")) and "overview" not in f]
        with ThreadPoolExecutor(4) as p: T = list(p.map(one, F))
        while len(T) % cols: T.append(np.full_like(T[0], 26))
        h = np.full((26, cols * (W + 4), 3), 60, np.uint8); cv2.putText(h, "assets/%s   (%d)" % (d, len(F)), (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); R += [h] + [np.hstack(T[i:i + cols]) for i in range(0, len(T), cols)]
    cv2.imwrite(P + out, np.vstack(R), [1, 84]); print(out)


sheet("overview-1-stills.jpg", ["backgrounds", "photos", "photos/square", "photos/spare", "cutouts", "cutouts/shoes", "thumbnails"]); sheet("overview-2-clips.jpg", ["clips/opening", "clips/back-in-2002", "clips/pink-polo", "clips/album", "clips/college-dropout", "clips/nike"]); sheet("overview-3-clips.jpg", ["clips/and-he-does"])
