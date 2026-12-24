"""The kit against the film: its example, set in the film's own fonts, compared with the frames the film was made of.
usage: python3 tools/test_kit.py PACK HATED_FRAMES 2002_FRAMES POLO_FRAMES OUT.jpg [step, or frames a,b,c]"""
import os, sys
from multiprocessing import Pool
import cv2
import numpy as np
P, A, B, C, OUT = sys.argv[1:6]; Q = sys.argv[6] if len(sys.argv) > 6 else "7"; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, P + "/kit")
import fx
F = HERE + "/../../edit-gone/assets/fonts/"; fx.STYLE.update({"font_regular": F + "NimbusSans-Regular.otf", "font_bold": F + "NimbusSans-Bold.otf", "font_label": F + "Roboto-Medium.ttf", "light": "#F2F8FA", "dark": "#080B0E", "accent": "#DED070"})
SET = {"This is": (0, .016), "THE": (0, .016), "MOST": (0, .010), "HATED": (-.01, .008), "MAN": (-.01, .008), "in the": (-.01, .012), "a": (-.03, 0), "music": (0, .016), "industry": (0, .016), "Kanye": (-.01, .018), "Kanye West": (-.01, .018), "$2": (-.055, 0), "billion": (-.055, 0), "empire": (-.055, 0),
       "built": (-.01, 0), "Music": (-.02, 0), "fashion": (-.02, 0), "stadiums": (-.02, 0), "packed": (-.02, 0), "worldwide": (-.03, 0), "not": (-.02, .02), "him": (-.02, .02)}                    # letter spacing and thickness: the film's own, not part of the kit
BIG = ("Back in", "2002", "Dropout", "this", "this college", "walks into", "Roc-A-Fella"); keep = fx.line; fx.line = lambda t, face, cap, tr, gr: keep(t, face, cap, *(SET.get(t) or ((-.07, 0) if t in BIG else (-.03, .012))))
import example_opening as E
film = None


def start(): global film; film = E.film()
def one(f):
    x = film.frame(f).astype(np.float32); d, n = (A, f) if f < 360 else (B, f - 360) if f < 464 else (C, f - 464); y = cv2.imread("%s/%04d.png" % (d, n)).astype(np.float32); m = np.abs(x - y).mean(2); w = cv2.boxFilter(m, -1, (96, 54))[27:-27, 48:-48].max(); small = lambda q: cv2.resize(q, (480, 270), interpolation=cv2.INTER_AREA); return f, m.mean(), w, small(y), small(x)


if __name__ == "__main__":
    start(); print(film.n, "frames")
    with Pool(4, start) as p: R = sorted(p.imap_unordered(one, [int(v) for v in Q.split(",")] if "," in Q else range(0, film.n, int(Q)), 1), key=lambda r: r[0])
    e = np.array([r[1] for r in R]); print("mean difference over %d frames: %.2f of 255; frames over 2: %s" % (len(R), e.mean(), [(r[0], round(float(r[1]), 1), round(float(r[2]))) for r in R if r[1] > 2]))
    T = []
    for r in sorted(R, key=lambda r: -r[2])[:18]: t = np.hstack([r[3], r[4], np.full((270, 8, 3), 70)]).astype(np.uint8); cv2.putText(t, "%d  film | kit  %.1f / %.0f" % (r[0], r[1], r[2]), (6, 18), 0, .5, (0, 255, 0), 1, cv2.LINE_AA); T.append(t)
    cv2.imwrite(OUT, np.vstack([np.hstack(T[i:i + 3]) for i in range(0, len(T) // 3 * 3, 3)]), [1, 86])
