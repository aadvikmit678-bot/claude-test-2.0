"""Footage of the opening, version 2: everything moves, nothing is older than 2019, and the ground is his own black and white stadium show as it was filmed.
usage: python3 prep_v2.py WORK [name ...]      raw files in kanye-src/raw, raw2 (tools/footage/drive_get.sh); writes WORK/cl/<name>/%03d.jpg, 30 a second, and WORK/st/<name>.jpg for the wall of thumbnails
Sources: 01 the documentary, for The Download podcast (2024, from 9221 s), Drink Champs (2021 from 6375 s, 2022 from 9644.6 s) and Joe Rogan (2020, from 5937 s); 08 X17 (2022); 09 Fast Company (2019); 10 Forbes (2019); 33 his walk to the stage (2026); 16 26 28 37 38 39 the 2026 stadium shows."""
import glob, os, subprocess, sys
from multiprocessing.pool import ThreadPool
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + "/../../../kanye-src/"; WORK = sys.argv[1]; ONLY = set(sys.argv[2:])
BASE = {"dl": ("01", 9221.), "dc21": ("01", 6375.), "dc22": ("01", 9644.6), "rg": ("01", 5937.)}
path = lambda k: (glob.glob(SRC + "raw/%s*" % k) + glob.glob(SRC + "raw2/%s*" % k))[0]
F = lambda k, t, n, cx=.5, cy=.5, z=1.: (k, t, n, cx, cy, z, 1920, 1080)                              # a whole frame; cx, cy, z: which part of the picture, so that no channel mark is in it
S = lambda k, t, n, fx=.5, fy=.5, z=1.: (k, t, n, fx, fy, z, 0, 0)                                     # a picture on the wall: kept whole; fx, fy: what matters in it (his face, the shoe), z: how far in. build_v2.py puts that point into the part of the cell which can be seen
C = {  # the ground
    "bg": F("26", 28.12, 100, .5, .36), "bg2": F("26", 33.70, 100, .5, .30), "bg3": F("26", 1.40, 48, .5, .40), 
    # the card that falls: "This is THE MOST HATED MAN"
    "snarl": F("dl", 18.16, 8, .46, .5, 1.08), "point": F("09", 234.36, 6, .60, .38, 1.25), "white": F("08", 204.0, 8), "gloves": F("dc21", 55.1, 6, .39, .40, 1.28), "walk": F("33", 8.52, 8), "rogan": F("rg", 1.93, 8), "grin": F("dl", 33.9, 8), "me": F("09", 31.4, 8, .60, .42, 1.2),
    "smile": F("08", 735.7, 8), "cap24": F("dc22", 6.3, 8), "stare": F("dl", 67.92, 8, .5, .46, 1.06), "laugh": F("09", 279.9, 8, .62, .42, 1.25), "rip": F("dc21", 23.9, 8), "close": F("08", 542.72, 8), "hands": F("09", 26.93, 6, .58, .45, 1.18),
    # "music [card] industry"
    "suit": F("39", 20.87, 29),
    # "college dropout who": he walks through the crowd to his stage (posted by himself in July 2026), then talking with his hands
    "stroll": F("33", 8.05, 17), "trees": F("10", 440.95, 20, .41, .41, 1.21),
    # "built a $2 billion empire"
    "w_grin": S("dl", 33.2, 66, .42, .55, 1.35), "w_dl2": S("dl", 73.6, 50, .46, .36, 1.2), "w_sea": S("10", 124.3, 66, .45, .45, 1.12), "w_white": S("08", 199.0, 66, .46, .30, 1.5), "w_rogan": S("rg", .47, 60, .51, .36, 1.35), "w_dl": S("dl", 12.9, 66, .49, .44, 1.05), "w_dc21": S("dc21", 83.4, 66, .385, .32, 1.35),
    "w_spiral": S("10", 510.02, 60, .54, .52, 1.32), "w_close": S("08", 542.5, 60, .54, .30, 1.3), "w_laugh": S("09", 279.0, 60, .61, .30, 1.42), "w_cap": S("dc22", 5.6, 60, .46, .36, 1.2), "w_rows": S("10", 498.9, 60, .45, .5, 1.12),
    # Music: the 2026 shows in Madrid (26), Jakarta (28, 37). Reel 24 (Mexico City) is left out on purpose: its own caption says that some of its shots are AI-made
    "m_sky": S("26", 24.56, 24, .505, .30, 1.25), "m_mic": S("26", 38.80, 28, .67, .27, 1.05), "m_gold": S("28", 14.50, 40, .67, .46, 1.7), "m_bend": S("26", 17.10, 40, .46, .30, 1.2), "m_bokeh": S("26", 37.80, 26, .63, .24, 1.2), "m_screen": S("37", 23.06, 24, .52, .42, 1.25),
    "m_desk": S("26", 41.86, 60, .49, .42, 1.6), "m_mask": S("26", 13.95, 33, .59, .32, 1.1), "m_blue": S("28", 12.42, 25, .535, .33, 1.5),
    # fashion
    "f_green": S("10", 418.8, 60, .72, .50, 1.2), "f_pastel": S("10", 483.7, 60, .5, .47, 1.12), "f_studio": S("08", 578.5, 40, .455, .33, 1.45), "f_white": S("10", 494.75, 42, .605, .46, 1.06), "f_foam": S("09", 290.2, 40, .625, .42, 1.09), "f_blue": S("10", 254.2, 40, .27, .47, 1.02), "f_sea": S("10", 125.6, 40, .36, .5, 1.12), "f_rows": S("10", 499.3, 48, .42, .5, 1.15),
    # stadiums, packed
    "s_pyro": S("26", 28.2, 60, .50, .47, 1.12), "s_fire": S("39", 18.12, 60, .5, .62, 1.), "s_laser": S("39", 1.9, 36, .54, .64, 1.3), "s_dome": S("16", 12.42, 37, .5, .58, 1.3), "s_globe": S("39", 8.15, 34, .485, .55, 1.4), "s_green": S("28", 23.24, 40, .5, .52, 1.15), "s_gold": S("39", 2.95, 34, .5, .45, 1.), "s_top": S("26", 27.56, 13, .5, .42, 1.25),
    "p_hands": S("26", 18.50, 19), "p_light": S("26", 20.68, 16), "p_crowd": S("16", 13.74, 33, .5, .5), "p_red": S("39", 24.68, 14), "p_phones": S("39", 10.7, 60, .45, .5), "p_yellow": S("39", 15.74, 32), "p_spot": S("26", 16.20, 17, .5, .42), "p_sea": S("26", 15.42, 18, .5, .55),
    # "worldwide"
    "world": F("28", 24.90, 40, .5, .5)}
# the wall of thumbnails: source, second, part of the picture
T = (("dl", 18.8, .46, .5, 1.08), ("09", 234.5, .60, .38, 1.25), ("08", 735.8, .5, .5, 1.15), ("dc21", 4.7, .39, .40, 1.28), ("10", 33.6, .45, .45, 1.12), ("rg", .5, .55, .45, 1.1), ("26", 28.9, .5, .45, 1.), ("dc22", 6.4, .44, .52, 1.14), ("09", 27.3, .62, .42, 1.25), ("39", 21.0, .5, .5, 1.),
     ("dl", 34.0, .385, .585, 1.3), ("08", 578., .5, .5, 1.), ("10", 441.4, .446, .446, 1.12), ("26", 39.1, .5, .45, 1.), ("dc21", 24.0, .39, .42, 1.2), ("10", 125.3, .45, .45, 1.12), ("09", 280.0, .60, .40, 1.25), ("26", 14.3, .5, .45, 1.), ("dl", 72.4, .5, .4, 1.2), ("08", 204., .5, .5, 1.),
     ("10", 291.9, .45, .45, 1.12), ("28", 26.4, .5, .5, 1.), ("dc21", 55.3, .39, .40, 1.28), ("09", 217.7, .63, .42, 1.25), ("08", 170., .55, .45, 1.15), ("26", 2.2, .5, .42, 1.), ("dl", 25.6, .5, .5, 1.05), ("10", 67.2, .45, .45, 1.12), ("39", 19.4, .5, .5, 1.), ("dc22", 12.8, .44, .52, 1.14),
     ("09", 31.5, .63, .42, 1.25), ("10", 510.6, .55, .45, 1.22), ("08", 754., .5, .5, 1.15), ("38", 18.4, .5, .5, 1.), ("dl", 123.2, .5, .42, 1.2))


TO = "scale=%d:%d:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp:in_color_matrix=bt709:out_color_matrix=bt601:out_range=pc,format=yuvj444p"        # so that the pictures read back in the colours they have in the film


def src(k, t): b, o = BASE.get(k, (k, 0.)); return path(b), t + o


def size(f): return [int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split(",")[:2]]


def window(f, cx, cy, z, w, h): sw, sh = size(f); ch = min(sh, sw * h / w) / z; cw = ch * w / h; return cw // 2 * 2, ch // 2 * 2, min(max(cx * sw - cw / 2, 0), sw - cw), min(max(cy * sh - ch / 2, 0), sh - ch)


def clip(n):
    k, t, m, cx, cy, z, w, h = C[n]; f, t = src(k, t); crop = "crop=%d:%d:%d:%d," % window(f, cx, cy, z, w, h) if w else ""
    if not w: w, h = size(f); w, h = min(w, 1440), min(w, 1440) * h // w
    d = "%s/cl/%s" % (WORK, n); os.makedirs(d, exist_ok=True); [os.remove(p) for p in glob.glob(d + "/*.jpg")]
    subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-ss", "%.3f" % t, "-i", f, "-an", "-vf", "fps=30:start_time=0," + crop + TO % (w, h), "-frames:v", str(m), "-start_number", "0", "-q:v", "1" if crop else "2", d + "/%03d.jpg"], check=True)
    g = [cv2.resize(cv2.imread(p, 0), (96, 54), interpolation=cv2.INTER_AREA).astype(np.float32) for p in sorted(glob.glob(d + "/*.jpg"))]; e = np.array([np.abs(a - b).mean() for a, b in zip(g, g[1:])]); s = np.median(e[e > .05]) if (e > .05).any() else 0
    j = [i + 1 for i in range(len(e)) if e[i] > max(9, 5 * s)]; return "%-9s %3d frames%s%s" % (n, len(g), "  CUT at %s" % j if j else "", "  SHORT" if len(g) < m else "")


def tile(i):
    k, t, cx, cy, z = T[i]; f, t = src(k, t); subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "1", "-ss", "%.3f" % t, "-i", f, "-frames:v", "1", "-vf", ("crop=%d:%d:%d:%d," + TO) % (*window(f, cx, cy, z, 16, 9), 1102, 620), "-q:v", "1", "%s/st/t%02d.jpg" % (WORK, i)], check=True)


if __name__ == "__main__":
    os.makedirs(WORK + "/st", exist_ok=True)
    with ThreadPool(4) as p:
        for r in p.imap_unordered(clip, [n for n in C if not ONLY or n in ONLY]): print(r, flush=True)
        if not ONLY or "tiles" in ONLY: list(p.imap_unordered(tile, range(len(T)))); print(len(T), "thumbnails")
