"""Footage of the opening, version 3: the best shots of the whole Drive folder, picked at full size (24 December: "source good clips of Kanye West … look at the Drive again").
usage: python3 prep_v3.py WORK [name ...]      raw files in kanye-src/raw, raw2 (tools/footage/drive_get.sh); writes WORK/cl/<name>/%03d.jpg, 30 a second, and WORK/st/t%02d.jpg for the wall of thumbnails
Sources: 03 the 2025 documentary (recent portraits, a fashion show, talk shows), 05 talk shows (Kimmel, the white sofa), 11 a scene pack, 13 and 17 two 4K edits, 08 X17, 09 Fast Company, 10 Forbes, 25 27 two shoe films, 16 26 28 37 39 the 2026 stadium shows,
33 his walk to the stage (posted by himself, July 2026; after 8.45 s, where a camera strobe breaks the picture up), 01 the long documentary for The Download (2024), Drink Champs (2021) and Joe Rogan (2020).
Every shot on a wall runs on calmly: no strobe, no colour effect, no cut inside (checked by numbers; the user: "remove the glitch effects").
Left out on purpose: 24 (Mexico City: its caption says that some shots are AI-made) and 30 (a fan-made trailer: masked figure, swirls on the globe, not certain to be footage)."""
import glob, os, subprocess, sys
from multiprocessing.pool import ThreadPool
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + "/../../../kanye-src/"; WORK = sys.argv[1]; ONLY = set(sys.argv[2:])
BASE = {"dl": ("01", 9221.), "dc21": ("01", 6375.), "rg": ("01", 5937.)}
FILM = {"01", "09", "10", "16", "26", "27", "28", "39"}                                               # filmed at 24: every picture is shown once at 30, a little faster than life, so nothing stutters
path = lambda k: (glob.glob(SRC + "raw/%s*" % k) + glob.glob(SRC + "raw2/%s*" % k))[0]
F = lambda k, t, n, cx=.5, cy=.5, z=1., slow=0.: ("F", k, t, n, cx, cy, z, slow)                       # fills the frame: the part of the picture around (cx, cy), z times in; past its edge the rim is drawn on. slow: how many filmed pictures a frame of ours moves on (.8 is life for 24 a second), the ones in between made from their flow
S = lambda k, t, n, fx=.5, fy=.5, z=1.: ("S", k, t, n, fx, fy, z, 0.)                                  # a picture on the wall, kept whole; (fx, fy) what matters in it, z how far in: build_v3.py puts that point into the part of the cell which can be seen
C = {  # the concert behind the card, playing; and behind "music [card] industry"
    "bg": F("26", 38.79, 54, .482, .385, 1.04, .6), "bg_b": F("26", 28.30, 38, .5, .40), "bg_c": F("39", 11.0, 30),
    # the card: "This is THE MOST HATED MAN". The face is in the middle of the crop, so that the frame closes on it
    "hood": F("03", 790.12, 8, .335, .5), "smile": F("05", 177.02, 8, .43, .413, 1.21), "shades": F("03", 770.4, 10, .475, .435, 1.15), "kimmel": F("05", 22.1, 8, .495, .455, 1.1), "smoke": F("03", 624.6, 8, .51, .425, 1.2), "sofa": F("05", 183.2, 8, .455, .40, 1.25), "dark": F("11", 250.2, 8, .50, .455, 1.15),
    "laugh": F("09", 280.15, 8, .612, .3125, 1.6), "dc22": F("03", 441.0, 8, .605, .485, 1.27), "studio": F("11", 228.75, 8, .565, .46, 1.12), "down": F("dl", 18.0, 8, .63, .5, 1.05), "rip": F("dc21", 23.9, 8, .385, .5), "mist": F("17", 16.92, 8, .475, .334, 1.5), "orange": F("13", 55.42, 4, .578, .47, 1.7), "season": F("03", 638.3, 8, .435, .43, 1.2),
    # "music [card] industry"
    "suit": F("39", 20.87, 30, .5, .5, 1., .77),
    # "college dropout who": he walks through the crowd to his stage, then talks with his hands
    "stroll": F("33", 8.49, 21), "trees": F("10", 440.95, 20, .41, .41, 1.21),
    # "built a $2 billion empire"
    "w_kimmel": S("05", 20.9, 80, .49, .30, 1.1), "w_season": S("03", 637.5, 66, .43, .38, 1.15), "w_down": S("dl", 17.7, 50, .58, .42, 1.05), "w_dark": S("11", 249.2, 60, .50, .42, 1.12), "w_sofa": S("05", 182.75, 60, .46, .30, 1.3), "w_dc22": S("03", 440.3, 80, .60, .42, 1.2), "w_shoes": S("10", 124.3, 25, .45, .5, 1.12), "w_sea": S("10", 125.38, 28, .45, .45, 1.12),
    "w_shades": S("03", 769.5, 90, .475, .37, 1.15), "w_cinder": S("27", 14.0, 60), "w_fc": S("09", 279.0, 60, .61, .30, 1.42), "w_piers": S("03", 52.2, 90, .53, .40, 1.05), "w_gold": S("11", 291.9, 50, .20, .42, 1.1),
    # Music
    "m_arms": S("17", 12.68, 34, .37, .38, 1.25), "m_ear": S("16", 5.36, 21, .42, .33, 1.3), "m_purple": S("17", 15.72, 24, .56, .45, 1.5), "m_bokeh": S("26", 37.80, 20, .63, .24, 1.2), "m_mask": S("17", 14.15, 25, .40, .40, 1.15), "m_desk": S("26", 40.31, 21, .49, .42, 1.6), "m_smoke": S("26", 13.80, 30, .59, .32, 1.1), "m_beam": S("28", 14.50, 32, .67, .46, 1.7),
    # fashion
    "f_models": S("03", 640.2, 66, .5, .5, 1.1), "f_pastel": S("10", 483.7, 60, .5, .47, 1.12), "f_cinder": S("27", 24.0, 50), "f_white": S("10", 494.75, 42, .605, .46, 1.06), "f_foam": S("09", 290.2, 40, .625, .42, 1.09), "f_him": S("03", 637.6, 60, .44, .43, 1.), "f_rows": S("10", 499.3, 48, .42, .5, 1.15), "f_blue": S("10", 254.2, 40, .27, .47, 1.02),
    # stadiums, packed
    "s_pyro": S("26", 28.2, 60, .50, .47, 1.12), "s_fire": S("39", 18.12, 48, .5, .62, 1.), "s_stage": S("39", 9.36, 28, .5, .55, 1.1), "s_dome": S("16", 12.42, 29, .5, .58, 1.3), "s_globe": S("39", 8.15, 28, .485, .55, 1.4), "s_wide": S("17", 10.34, 25, .54, .45, 1.3), "s_gold": S("39", 3.40, 18, .5, .5, 1.), "s_beam": S("28", 24.90, 32, .53, .30, 1.6),
    "p_fans": S("39", 7.08, 14, .42, .5), "p_light": S("26", 20.68, 14), "p_crowd": S("16", 13.76, 25, .5, .5), "p_red": S("39", 23.96, 17), "p_phones": S("39", 10.7, 60, .45, .5), "p_yellow": S("39", 15.74, 28), "p_spot": S("26", 16.48, 8, .5, .42), "p_sea": S("37", 18.95, 15, .5, .6),
    # "worldwide"
    "world": F("26", 30.15, 30, .5, .655, 1.15)}
# the wall of thumbnails: source, second, middle and size of the part
T = (("03", 790.6, .46, .5, 1.), ("05", 177.4, .43, .413, 1.21), ("03", 771., .475, .435, 1.15), ("05", 22.2, .495, .455, 1.1), ("26", 39.1, .5, .45, 1.), ("03", 731.6, .49, .447, 1.12), ("11", 250.4, .50, .455, 1.15), ("03", 441.2, .55, .48, 1.1), ("17", 17.0, .475, .42, 1.2), ("39", 21.3, .5, .5, 1.),
     ("03", 625., .51, .47, 1.1), ("05", 183.4, .455, .40, 1.25), ("10", 441.4, .446, .446, 1.12), ("17", 13.1, .40, .45, 1.3), ("dc21", 24.0, .39, .42, 1.2), ("10", 125.3, .45, .45, 1.12), ("09", 280., .60, .40, 1.3), ("28", 25.0, .5, .5, 1.), ("dl", 18.2, .46, .5, 1.08), ("33", 8.35, .5, .5, 1.),
     ("11", 292.1, .45, .42, 1.2), ("13", 55.4, .5, .5, 1.), ("dc21", 55.3, .39, .40, 1.28), ("03", 53.4, .53, .5, 1.02), ("08", 542.8, .55, .45, 1.1), ("17", 16.2, .5, .45, 1.1), ("dl", 33.9, .42, .52, 1.25), ("27", 15., .5, .5, 1.), ("39", 19.4, .5, .5, 1.), ("03", 803.5, .45, .48, 1.05),
     ("09", 31.5, .63, .42, 1.25), ("10", 510.6, .55, .45, 1.22), ("17", 14.4, .45, .5, 1.05), ("11", 89.6, .55, .45, 1.45), ("03", 638.5, .5, .5, 1.05))


def src(k, t): b, o = BASE.get(k, (k, 0.)); return path(b), t + o, b in FILM


def size(f): return [int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split(",")[:2]]


def frames(k, t, n, wide, slow=0.):
    """n pictures from second t on, at most `wide` pixels across."""
    f, t, film = src(k, t); w, h = size(f); w, h = min(w, wide), round(h * min(w, wide) / w / 2) * 2; vf = "scale=%d:%d:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709" % (w, h); m = int(np.ceil(n * slow)) + 2 if slow else n
    r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-ss", "%.3f" % t, "-i", f, "-an", "-vf", vf if film else "fps=30:start_time=0," + vf, "-fps_mode", "passthrough", "-frames:v", str(m), "-pix_fmt", "bgr24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    X = np.frombuffer(r, np.uint8).reshape(-1, h, w, 3); return X if not slow else [between(X, min(i * slow, len(X) - 1.001)) for i in range(n)]


def between(X, t, memo={}):
    """The picture at time t between two filmed ones: both moved along their flow, then mixed."""
    i = int(t); u = t - i
    if u < .02: return X[i]
    a, b = X[i], X[i + 1]; h, w = a.shape[:2]; k = (id(X), i)
    if k not in memo:
        g = [cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (w // 2, h // 2), interpolation=cv2.INTER_AREA) for x in (a, b)]; d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); memo[k] = [cv2.GaussianBlur(cv2.resize(d.calc(p, q, None), (w, h)) * 2, (0, 0), 3) for p, q in (g, g[::-1])]
    y, x = np.mgrid[:h, :w].astype(np.float32); f, r = memo[k]; m = lambda p, v, c: cv2.remap(p, x + v[..., 0] * c, y + v[..., 1] * c, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); return np.clip(m(a, f, -u) * (1 - u) + m(b, r, -(1 - u)) * u + .5, 0, 255).astype(np.uint8)


def crop(x, cx, cy, z, w, h):
    H, W = x.shape[:2]; ch = min(H, W * h / w) / z; cw = ch * w / h; x0, y0, cw, ch = (int(round(v)) for v in (cx * W - cw / 2, cy * H - ch / 2, cw, ch)); p = [max(-y0, 0), max(y0 + ch - H, 0), max(-x0, 0), max(x0 + cw - W, 0)]
    if any(p): x = cv2.copyMakeBorder(x, *p, cv2.BORDER_REPLICATE); x0, y0 = x0 + p[2], y0 + p[0]
    return cv2.resize(x[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_AREA if cw > w else cv2.INTER_LANCZOS4)


J = [cv2.IMWRITE_JPEG_QUALITY, 93]


def clip(n):
    kind, k, t, m, a, b, z, slow = C[n]; d = "%s/cl/%s" % (WORK, n); os.makedirs(d, exist_ok=True); [os.remove(p) for p in glob.glob(d + "/*.jpg")]; X = frames(k, t, m, 1920 if kind == "F" else 1280, slow)
    for i, x in enumerate(X): cv2.imwrite("%s/%03d.jpg" % (d, i), crop(x, a, b, z, 1920, 1080) if kind == "F" else x, J)
    g = [cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (96, 54), interpolation=cv2.INTER_AREA).astype(np.float32) for x in X]; e = np.array([np.abs(p - q).mean() for p, q in zip(g, g[1:])]); s = np.median(e[e > .05]) if (e > .05).any() else 0
    j = [i + 1 for i in range(len(e)) if e[i] > max(9, 5 * s)]; return "%-9s %3d frames%s%s" % (n, len(X), "  CUT at %s" % j if j else "", "  SHORT" if len(X) < m else "")


def tile(i): k, t, cx, cy, z = T[i]; cv2.imwrite("%s/st/t%02d.jpg" % (WORK, i), crop(frames(k, t, 1, 1920)[0], cx, cy, z, 960, 540), J)


if __name__ == "__main__":
    with ThreadPool(4) as p:
        for r in p.imap_unordered(clip, [n for n in C if not ONLY or n in ONLY]): print(r, flush=True)
        if not ONLY or "tiles" in ONLY: os.makedirs(WORK + "/st", exist_ok=True); p.map(tile, range(len(T))); print(len(T), "thumbnails")
