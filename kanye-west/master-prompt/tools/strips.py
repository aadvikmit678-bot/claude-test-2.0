"""One sheet of consecutive frames per effect, out of the finished film, numbered as in the prompt.   usage: python3 tools/strips.py FILM.mp4 OUT_DIR [numbers]"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np
F, O = sys.argv[1:3]; ONLY = {int(v) for v in sys.argv[3:]}
R = lambda a, b, s=1: list(range(a, b + 1, s))
S = {0: ("joins", R(96, 99) + R(178, 181) + R(257, 259) + [543] + R(563, 567) + R(603, 607) + R(538, 542)), 1: ("falling-card", R(0, 20) + R(28, 34) + R(43, 46)), 2: ("word-picture-word", R(52, 61) + R(70, 91)), 3: ("thumbnail-wall", R(97, 120)), 4: ("shot-swells-in", R(149, 166) + R(177, 180)), 5: ("wall-of-nine-arrives", R(180, 211)),
     6: ("push-into-the-wall", R(254, 268) + R(280, 287) + R(317, 332)), 7: ("last-word", R(332, 338) + R(340, 359, 2)), 8: ("memories-vanish", R(360, 438, 2)), 9: ("white-page", R(439, 462) + R(472, 484)), 10: ("word-behind", R(484, 507)), 11: ("tile-spiral", R(505, 517) + R(524, 543)), 12: ("full-shots", R(543, 547) + R(562, 568) + R(577, 581) + R(593, 598) + R(604, 608)), 13: ("card-on-pale-page", R(619, 658)),
     14: ("grid-and-polaroid", R(688, 716)), 15: ("scrambled-word", R(738, 760)), 16: ("picture-wall", R(819, 850)), 17: ("object-burst", R(979, 1013, 2) + R(1041, 1056)), 18: ("letters-assemble", R(1072, 1107)), 19: ("highlight-box", R(1215, 1244)), 20: ("hero-object", R(1274, 1299)), 21: ("same-pose-new-treatment", R(1300, 1335)), 22: ("light-turns-over", R(1336, 1362)),
     23: ("mosaic", R(1384, 1411)), 24: ("tilted-wall", R(1525, 1547)), 25: ("spinning-word", R(1574, 1606)), 26: ("changing-number", R(1708, 1736)), 27: ("huge-word", R(1778, 1802)), 28: ("shrinks-onto-a-wall", R(1862, 1893)), 29: ("band-wipe", R(2136, 2160)), 30: ("pan-and-circle", R(2160, 2215, 2)), 31: ("page-box-paper", R(2210, 2276, 2)), 32: ("giant-word", R(2296, 2316) + R(2332, 2346, 2)), 33: ("glass", R(2409, 2425)), 34: ("last-line", R(2519, 2554, 2))}


def one(k):
    n, q = S[k]; W, H = 304, 171; a = min(q); x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-ss", "%.5f" % max(a / 30 - 1 / 120, 0), "-i", F, "-vf", "select='%s',scale=%d:%d:flags=area,format=bgr24" % ("+".join("eq(n\\,%d)" % (v - a) for v in sorted(q)), W, H), "-fps_mode", "passthrough", "-frames:v", str(len(q)), "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, H, W, 3)
    assert len(x) == len(q), (n, len(x), len(q)); T = []
    for v, p in zip(sorted(q), x): p = p.copy(); cv2.rectangle(p, (0, 0), (74, 14), (0, 0, 0), -1); cv2.putText(p, "%d %.2fs" % (v, v / 30), (3, 11), 0, .36, (90, 255, 90), 1, cv2.LINE_AA); T.append(cv2.copyMakeBorder(p, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=(70, 70, 70)))
    while len(T) % 8: T.append(np.zeros_like(T[0]))
    cv2.imwrite("%s/%02d-%s.jpg" % (O, k, n), np.vstack([np.hstack(T[i:i + 8]) for i in range(0, len(T), 8)]), [1, 86]); return n


with ThreadPoolExecutor(2) as p: print(len(list(p.map(one, [k for k in S if not ONLY or k in ONLY]))), "strips")
