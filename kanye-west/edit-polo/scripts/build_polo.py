"""\"in a pink polo, in front of street guys who want his beats, not him": 114 frames at 30 fps, 1920x1080, straight after "Roc-A-Fella".
Spoken at frame: in 0, a 3, pink 8, polo 16, in 36, front 38, of 43, street 44, guys 53, who 62, want 63, his 68, beats 75, not 89, him 95; 114 "So he calls the album".
usage: python3 build_polo.py WORK OUT_DIR [first last [step]]      WORK comes from prep_polo.py; writes OUT_DIR/%04d.png
Style: reel DhOLgC5NHF6 after its first section. "he managed to get / all the clients" (10.3-11.9 s): full pictures with soft edges, cut on the words, two frames out of focus after a cut, a split flash where the thought turns, one small caption that
stays in the middle. Then "His [card] name" (15.9-16.9 s): the picture falls back to a card on the pale page, a word rises on either side, the card blinks over to another picture and grows to the full frame again: the beats they want turn into him, whom they do not.
   0 on stage in the pink polo (it comes out of the strobe before it) · 21 the photo in it · 36 the three who ran Roc-A-Fella · 51 Freeway and Beanie Sigel, its rappers · 62 him at the mixing desk · 77 back to a card, "not / him" · 98 him · 108 it grows"""
import glob, os, sys
from functools import lru_cache
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../lib"))
import cv2
import numpy as np
from reel_look import *
WORK, OUT = sys.argv[1:3]; RNG = [int(x) for x in sys.argv[3:6]] or [0, 113]
F1, F2, SOFT1, SOFT2 = {35, 81, 108}, {36, 82, 109}, {22, 52, 62}, {23, 53, 63}
CAPS = ((0, "in a"), (8, "pink polo"), (36, "in front of"), (44, "street guys"), (62, "who want"), (68, "his beats"), (81, None))
# black point, white point, gamma, colour
GRADE = {"stage": (8, 226, 1.10, .96), "polo": (6, 268, 1.22, .92), "roc": (6, 262, 1.04, .96), "guys": (5, 258, 1.12, .92), "desk": (4, 212, 1.0, .96), "him": (6, 246, 1.06, .92)}


@lru_cache(12)
def pic(n, i=0):
    x = cv2.imread("%s/st/%s.png" % (WORK, n)) if os.path.exists("%s/st/%s.png" % (WORK, n)) else cv2.imread("%s/cl/%s/%03d.jpg" % (WORK, n, min(max(int(i), 0), len(glob.glob("%s/cl/%s/*.jpg" % (WORK, n))) - 1)))
    a, b, g, s = GRADE[n]; x = np.clip((x.astype(np.float32) - a) / (b - a), 0, 1) ** g * 255; l = luma(x)[..., None]; return np.clip(l + (x - l) * s, 0, 255)


SHOTS = ((0, "stage"), (21, "polo"), (36, "roc"), (51, "guys"), (62, "desk"))
SHRINK = {380: 1, 381.4: 1, 382: .983, 383: .957, 384: .92, 385: .87, 386: .838, 387: .756, 388: .640, 389: .588, 390: .567, 391: .556, 392: .551, 396.5: .551, 397: .553, 398: .555, 399: .5565, 400: .562, 401: .57,
          402: .58, 403: .594, 404: .61, 405: .657, 406: .71, 407: .885, 408: .945, 409: .98, 410: 1, 500: 1}
RISE = {-1: 150, 0: 113, 1: 90, 3: 64, 5: 48, 7: 38, 11: 20, 21: 2, 30: 0}                   # a side word comes up from below: pixels under its place, reel frames since it appeared


def side(d, text, x, k):
    if k < -.4: return
    w = word(text, REG, 54, -.02, .02); n = 9 if k < 6 else 3; o = .92 * tab(k, {-.4: .18, .4: .3, 1: .9, 3: 1}); put(d, sum(ink(w, x, 559.5 + tab(k + (i + .5) / n - .5, RISE), 1., "c") for i in range(n)) / n, DARK, o)


def back(k):
    """The mixing desk falls back to a card; the card blinks over to him."""
    n0 = 381 + (k - 77) * .8 if k < 98 else 397 + (k - 98) * .8; new = k >= 94; p = pic("him", k - 94) if new else pic("desk", k - 62)
    if k in (93, 94, 96): p = negative(p)
    if k in (95, 97): d = PAGE.copy()
    else:
        def draw(n): d = PAGE.copy(); s = tab(n, SHRINK); card(d, p, W * s, H * s, edge=1.3 if s < .99 else 0); return d
        d = shutter(draw, n0, 1., 5 if 391 < n0 < 403 else 17)
    if k < 108: side(d, "not", 214, (k - 88) * .8); side(d, "him", 1706, (k - 94) * .8)
    return d


def frame(k):
    if k < 77: a, n = [s for s in SHOTS if s[0] <= k][-1]; d = pic(n, k - a).copy()
    else: d = back(k)
    d = lens(d)
    if k in F1: d = flash1(d)
    elif k in F2: d = flash2(d)
    elif k in SOFT1: d = blur(d, 10.)
    elif k in SOFT2: d = blur(d, 18.)
    if k == 0: d = d * .35 + (255 - d) * .65                                                        # the last beat of the strobe that ends "Roc-A-Fella"
    caption(d, [t for a, t in CAPS if a <= k][-1], k in F1 | F2, tone=0.)
    cv2.imwrite("%s/%04d.png" % (OUT, k), np.clip(grain(d, 9000 + k, 1.) + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2]); return k


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); R = range(RNG[0], RNG[1] + 1, *RNG[2:])
    with Pool(4) as p:
        for f in p.imap_unordered(frame, R, 1): print(f, end=" ", flush=True)
