"""Two short joins that close the last holes in the film, 1920x1080, 30 fps.
  album  31 frames, voiceover 20.9667 s: "So he calls the" while a hand presses play in the Roc-A-Fella office, "album" on the Dropout Bear waving into the camera; the next cut is "The College Dropout"
  know   37 frames, voiceover 80.4167 s: "I guess now we know" on black, in the simple captions of the cold open (v2), in the middle like "From" and "But" on the user's own black frames, and a fade out
usage: python3 build_fill.py FOOTAGE_DIR WORK OUT_DIR [album|know]     FOOTAGE_DIR holds 06_kanye-and-fashion-doc.mp4 and 14_jeen-yuhs-roc-a-fella.mp4; writes OUT_DIR/<name>/%04d.png
The lettering, glow, mesh and lens come from ../../edit-cold-open/scripts/look.py."""
import glob, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import cv2
import numpy as np
RAW, WORK, OUT = sys.argv[1:4]; ONLY = sys.argv[4:] or ["album", "know"]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../edit-cold-open/scripts")); import look as C
W, H = 1920, 1080
LEAD = 3; CLIPS = {"play": ("14_jeen-yuhs-roc-a-fella.mp4", 6.35, 23), "bear": ("06_kanye-and-fashion-doc.mp4", 595.72, 16)}


def prep():
    for n, (f, t, k) in CLIPS.items():
        os.makedirs("%s/%s" % (WORK, n), exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", os.path.join(RAW, f), "-vf", "fps=30", "-frames:v", str(k), "-q:v", "1", "-start_number", "0", "%s/%s/%%03d.jpg" % (WORK, n)], check=True)


@lru_cache(40)
def pic(n, i, box, k):
    """A frame of a clip, cut to `box` (x, y, width in shares of the clip) and pushed in by k."""
    F = sorted(glob.glob("%s/%s/*.jpg" % (WORK, n))); a = cv2.imread(F[min(max(i, 0), len(F) - 1)]).astype(np.float32); h, w = a.shape[:2]; x, y, bw = box; z = W / (bw * w) * k; cx, cy = (x + bw / 2) * w, y * h + bw * w * 9 / 32
    return cv2.warpAffine(a, np.float32([[z, 0, 960 - cx * z], [0, z, 540 - cy * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def tone(p, lo, hi, g, sat): p = np.clip((p - lo) / (hi - lo), 0, 1) ** g * 255; l = (p @ np.float32([.114, .587, .299]))[..., None]; return np.clip(l + (p - l) * sat, 0, 255)


def album(g):
    """v2 starts 3 frames earlier than v1: the user moved their clip before it, and two black frames had opened between the two."""
    f = g - LEAD
    if f < 17:                                                                      # So / he / calls / the: one word at a time, as before the cut and after it
        p = C.film(C.lens(tone(pic("play", g, (.165, .425, .50), 1.02 + .005 * f), 8, 285, 1.12, 1.0)), f + LEAD, True); p = C.flash(p, g - 1, (.6, .25, .08))
        for w, a, b in (("So", 2, 4), ("he", 4, 7), ("calls", 7, 11), ("the", 11, 17)):
            if a <= f < b: p = C.glow(p, C.word(w, C.GLOW, 150, 960, 594, -.045, "c", C.settle(f - a)), max(f - a, 1))
        return p
    p = C.film(C.lens(tone(pic("bear", f - 17, (.20, .02, .62), 1.10 - .010 * (f - 17)), 8, 232, .95, 1.05)), f, True); p = C.flash(p, f - 17, (.75, .35, .12))
    return C.glow(p, C.word("album", C.BIG, 330, 960, 905, -.05, "c", C.settle(f - 17)), f - 17)


def know(f):
    """One quiet line: thin Helvetica, the last word in the serif, each word fading in where it stands."""
    T, K, tr = 104, 104 * C.tall(C.THIN) / C.tall(C.HEAVY) * 1.03, -.04; w = (("I", C.THIN, T, 5), ("guess", C.THIN, T, 7), ("now", C.THIN, T, 11), ("we", C.THIN, T, 17), ("know", C.HEAVY, K, 21)); wd = [C.width(a, b, c, tr) for a, b, c, _ in w]; gap = T * .235
    x = 960 - (sum(wd) + gap * 4) / 2; m = np.zeros((H, W), np.float32)
    for (a, b, c, s), q in zip(w, wd):
        if f >= s: m = np.maximum(m, C.word(a, b, c, x, 575, tr) * C.clamp((f - s + 1) / 3))
        x += q + gap
    return C.over(C.film(np.zeros((H, W, 3), np.float32), f, False, 2.6), m) * (1 - C.smooth((f - 30) / 7))


def bake(a): n, f = a; cv2.imwrite("%s/%s/%04d.png" % (OUT, n, f), np.clip({"album": album, "know": know}[n](f), 0, 255).round().astype(np.uint8)); return 1


if __name__ == "__main__":
    prep(); [os.makedirs("%s/%s" % (OUT, n), exist_ok=True) for n in ONLY]
    with Pool(4) as p: print(sum(p.imap_unordered(bake, [(n, f) for n in ONLY for f in range({"album": 28 + LEAD, "know": 37}[n])], chunksize=2)), "frames")
