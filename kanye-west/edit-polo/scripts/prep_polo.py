"""Footage of "in a pink polo, in front of street guys who want his beats, not him".
usage: python3 prep_polo.py WORK        raw files in kanye-src/raw; writes WORK/st/<name>.png and WORK/cl/<name>/%03d.jpg, 30 a second"""
import glob, os, subprocess, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + "/../../../kanye-src/raw/"; WORK = sys.argv[1]; os.makedirs(WORK + "/st", exist_ok=True); path = lambda k: glob.glob(SRC + k + "*")[0]
# file, start, frames, the 16:9 window (middle x, middle y, zoom)
CLIP = {"stage": ("03", 67.10, 24, .46, .47, 1.09), "roc": ("03", 248.10, 18, .5, .46, 1.04), "guys": ("03", 235.75, 14, .468, .60, 1.24), "desk": ("03", 213.60, 40, .5, .50, 1.36), "him": ("01", 934.05, 24, .43, .5, 1.0)}
# a photo the documentary tilts over: put together again from its frames, then a 16:9 window (its top edge, in the photo's pixels)
PHOTO = {"polo": ("06", 467.08, 468.95, 62)}


def photo(n):
    k, a, b, top = PHOTO[n]; F = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-ss", "%.3f" % a, "-t", "%.3f" % (b - a), "-i", path(k), "-vf", "fps=15", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 720, 1280, 3)
    G = [cv2.cvtColor(x, 6).astype(np.float32) for x in F]; w = cv2.createHanningWindow((1280, 720), cv2.CV_32F); y = np.cumsum([0.] + [-cv2.phaseCorrelate(p, q, w)[0][1] for p, q in zip(G, G[1:])]); y -= y.min(); h = int(y.max()) + 721; s, m = np.zeros((h, 1280, 3), np.float32), np.zeros((h, 1280, 1), np.float32); r = np.minimum(np.arange(720), 719 - np.arange(720)).astype(np.float32).clip(1, 60)[:, None, None]
    for x, t in zip(F, y): M = np.float32([[1, 0, 0], [0, 1, t]]); s += cv2.warpAffine(x * r, M, (1280, h)); m += cv2.warpAffine(np.repeat(r, 1280, 1), M, (1280, h))[..., None]
    x = np.clip(s / np.maximum(m, 1e-3), 0, 255)[top:top + 720]; x = cv2.resize(x, (1920, 1080), interpolation=cv2.INTER_LANCZOS4); x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.6)) * .45; cv2.imwrite("%s/st/%s.png" % (WORK, n), np.clip(x, 0, 255).astype(np.uint8)); print(n, "photo", h, "px high")


for n in PHOTO: photo(n)
for n, (k, t, m, cx, cy, z) in CLIP.items():
    f = path(k); sw, sh = [int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split("\n")[0].strip(",").split(",")[:2]]
    ch = min(sh / z, sw * 9 / 16); cw = ch * 16 / 9; x = min(max(cx * sw - cw / 2, 0), sw - cw); y = min(max(cy * sh - ch / 2, 0), sh - ch); d = "%s/cl/%s" % (WORK, n); os.makedirs(d, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "1", "-ss", "%.3f" % t, "-i", f, "-vf", "fps=30:start_time=0,crop=%d:%d:%d:%d,scale=1920:1080:flags=lanczos" % (cw // 2 * 2, ch // 2 * 2, x, y), "-frames:v", str(m), "-start_number", "0", "-q:v", "2", d + "/%03d.jpg"], check=True)
    g = [cv2.resize(cv2.imread(p, 0), (96, 54), interpolation=cv2.INTER_AREA).astype(np.float32) for p in sorted(glob.glob(d + "/*.jpg"))]; e = [np.abs(a - b).mean() for a, b in zip(g, g[1:])]; print(n, len(g), "frames, largest step %.1f, usual %.1f" % (max(e), np.median(e)))
