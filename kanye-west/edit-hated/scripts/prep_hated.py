"""Footage of the opening "This is the most hated man ... stadiums packed worldwide", cut from the Drive files.
usage: python3 prep_hated.py WORK [name ...]      after prep_faces.py; raw files in kanye-src/raw, raw2 (tools/footage/drive_get.sh); writes WORK/st/<name>.png and WORK/cl/<name>/%03d.jpg, 30 a second
Every clip is looked through for a cut that should not be in it."""
import glob, os, subprocess, sys
from multiprocessing.pool import ThreadPool
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + "/../../../kanye-src/"; WORK = sys.argv[1]; ONLY = set(sys.argv[2:]); os.makedirs(WORK + "/st", exist_ok=True)
path = lambda k: (glob.glob(SRC + "proxy/13*") if k == "13" else glob.glob(SRC + "raw/%s*" % k) + glob.glob(SRC + "raw2/%s*" % k))[0]
sec = lambda t: sum(float(v) * 60 ** i for i, v in enumerate(reversed(str(t).split(":"))))
# single pictures: file, time, or the name of a portrait made by prep_faces.py (which also makes the card's own fifteen). The wall of thumbnails
TILE = ("vma", ("13", "0:38"), ("01", "54:10"), ("06", 1466.0), ("01", "60:25"), ("07", "1:40"), ("01", "58:09.6"), "shutter", ("10", "1:10"), ("26", "0:42"), "pablo", ("06", 1790.0), ("01", "3:50"), "tux", ("28", "0:10"),
        ("12", "0:46"), ("01", "28:42"), ("06", 456.0 + 11.4), "red", ("08", "9:00"), ("37", "0:03"), ("09", "1:22"), "teal", ("03", "7:43"), "smile2", "gold", "heart808", ("04", "2:51"), ("30", "0:04"), ("01", "2:07"), ("01", "15:12"), "sky", ("39", "0:21"), ("10", "5:20"), ("16", "0:06"))
STILL = {}
STILL.update({"t%02d" % i: v for i, v in enumerate(TILE)})
# moving pictures: file, start, frames (30 a second), where the window sits in the picture (middle x, middle y, zoom); then width x height, which is also its shape
C = {"bg": ("26", 20.78, 17, .62, .44, 1.3, 1920, 1080), "globe": ("28", 25.62, 40, .5, .5, 1.0, 1920, 1080), "hands": ("11", 171.87, 16, .499, .5, 1.012, 1920, 1443), "lean": ("11", 175.32, 18, .565, .0, 1.56, 1920, 1080)}
S = lambda *a: a + (960, 540)
C.update({  # "built a $2 billion empire": one film (Forbes, "Inside the Yeezy design process"), one light, him close in every second picture
          "spiral": S("10", 510.02, 54, .55, .45, 1.22), "close": S("10", 118.4, 80, .5, .45, 1.12), "smile": S("10", 11.0, 80, .42, .45, 1.1), "car": S("10", 135.0, 80, .5, .45, 1.12), "laugh": S("10", 168.5, 80, .44, .45, 1.12), "hands10": S("10", 304.5, 80, .5, .45, 1.12),
          "pine": S("10", 322.6, 80, .47, .45, 1.12), "trees": S("10", 430.5, 80, .5, .45, 1.12), "sea": S("10", 97.0, 60, .5, .45, 1.12), "wall10": S("10", 414.2, 80, .6, .45, 1.12), "desk10": S("10", 34.6, 80, .46, .45, 1.12), "rows": S("10", 230.4, 80, .5, .45, 1.12), "shoes": S("10", 123.6, 80, .5, .45, 1.12),
          # Music
          "vma": S("06", 1464.6, 80, .45, .5, 1.12), "booth": S("03", 289.2, 80, .5, .5, 1.25), "flames": S("06", 614.6, 80, .5, .5, 1.36), "heart": S("06", 1055.4, 60, .5, .5, 1.05), "robes": S("01", 3612.0, 80, .5, .5, 1.05), "neon": S("01", 2158.0, 80, .5, .5, 1.1), "keys26": S("26", 19.3, 40, .5, .42, 1.0), "spot26": S("26", 42.4, 50, .5, .45, 1.0),
          # Fashion
          "bwshow": S("06", 1776.27, 45, .5, .5, 1.0), "season1": S("06", 1788.7, 80, .5, .5, 1.05), "season5": S("06", 2029.6, 60, .3, .5, 1.4), "hoods": S("03", 80.1, 62, .5, .5, 1.12), "knit": S("27", 3.28, 30, .5, .5, 1.0), "hall": S("03", 640.0, 80, .5, .5, 1.12), "garden": S("06", 1947.2, 40, .36, .52, 1.3),
          # Stadiums packed: one reel again (39, Jakarta), the people in it as close as he is elsewhere
          "wave39": S("39", 7.06, 30, .5, .5, 1.0), "planet": S("39", 9.35, 34, .5, .5, 1.0), "gold39": S("39", 4.2, 32, .5, .5, 1.0), "phone39": S("39", 10.9, 46, .5, .5, 1.0), "hands39": S("39", 15.72, 33, .5, .5, 1.0), "arms39": S("39", 21.96, 40, .5, .5, 1.0), "fire": S("39", 18.1, 34, .5, .5, 1.0), "globe39": S("39", 1.9, 42, .5, .5, 1.0)})


def still(n):
    if isinstance(STILL[n], str): x = cv2.imread("%s/st/%s.png" % (WORK, STILL[n])); cv2.imwrite("%s/st/%s.png" % (WORK, n), cv2.resize(x, (1102, 620), interpolation=cv2.INTER_AREA)); return n
    k, t = STILL[n]; b = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-ss", "%.3f" % sec(t), "-i", path(k), "-frames:v", "1", "-f", "image2pipe", "-c:v", "bmp", "-"], capture_output=True).stdout; x = cv2.imdecode(np.frombuffer(b, np.uint8), 1)
    if n[0] == "t": x = cv2.resize(x, (round(x.shape[1] * 620 / x.shape[0]), 620), interpolation=cv2.INTER_AREA)
    cv2.imwrite("%s/st/%s.png" % (WORK, n), x); return n


def clip(n):
    k, t, m, cx, cy, z, w, h = C[n]; f = path(k); sw, sh = [int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split("\n")[0].strip(",").split(",")[:2]]
    ch = min(sh / z, sw * h / w); cw = ch * w / h; x = min(max(cx * sw - cw / 2, 0), sw - cw); y = min(max(cy * sh - ch / 2, 0), sh - ch); d = "%s/cl/%s" % (WORK, n); os.makedirs(d, exist_ok=True); [os.remove(p) for p in glob.glob(d + "/*.jpg")]
    subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-ss", "%.3f" % t, "-i", f, "-vf", "fps=30:start_time=0,crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos" % (cw // 2 * 2, ch // 2 * 2, x, y, w, h), "-frames:v", str(m), "-start_number", "0", "-q:v", "2", d + "/%03d.jpg"], check=True)
    g = [cv2.resize(cv2.imread(p, 0), (96, 54), interpolation=cv2.INTER_AREA).astype(np.float32) for p in sorted(glob.glob(d + "/*.jpg"))]; e = np.array([np.abs(a - b).mean() for a, b in zip(g, g[1:])]); s = np.median(e[e > .05]) if (e > .05).any() else 0
    j = [i + 1 for i in range(len(e)) if e[i] > max(9, 5 * s)]; return "%-8s %d frames%s" % (n, len(g), "  CUT at %s (%s, usual %.1f)" % (j, ["%.0f" % e[i - 1] for i in j], s) if j else "") + ("  SHORT" if len(g) < m else "")


if __name__ == "__main__":
    with ThreadPool(4) as p:
        a = [n for n in STILL if not ONLY or n in ONLY]; list(p.imap_unordered(still, a)); print(len(a), "stills")
        for r in p.imap_unordered(clip, [n for n in C if not ONLY or n in ONLY]): print(r, flush=True)
