"""The picture for "Nike said no to royalties": 48 frames at 30 fps, 1920x1080, voiceover from 30.1133 s to the first frame of "so he walked to Adidas" at 31.70 s.
It is the second half of that part over again, on the same clock: the brand page (the YEEZY page), one word beside his picture ("went"), the burst ("NUCLEAR").
Everything is drawn by ../edit-yeezy/scripts/build_yeezy.py; here are only this line's words, pictures, colours and times.
python3 build_nike.py WORK FONTS_DIR OUT_DIR first last [step]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../edit-yeezy/scripts")); import build_yeezy as y      # reads the same arguments
import cv2
import numpy as np
from functools import lru_cache
D, OUT = sys.argv[1], sys.argv[3]
# when each word starts, seconds into the part (measured on the voiceover: 30.25, 30.55, 30.73, 30.90, 30.97)
NIKE, SAID, NO, TO, ROY, END = .137, .433, .617, .787, .857, 48 / 30
MARK = 4 / 30                                                                    # the pieces fly for four frames, then the mark stands
RED = y.BLUE / y.BLUE.max((0, 1), keepdims=True) * np.float32([214, 18, 22])      # the red of the footage's own Nike card, with the page's shading
SWAP = {y.Y_: (242, 238, 232), y.G_: (20, 20, 22), y.O_: (250, 190, 44), y.R_: (118, 8, 14)}
y.PIECE = [[(k, box, SWAP[c]) for k, box, c in row] for row in y.PIECE]
y.SPOT = [((217, 93), 172, 14, 1) if i == 3 else v for i, v in enumerate(y.SPOT)]    # the shoe on the lower right sits lower than there: "royalties" ends where it stood
SHOES = ["<solar", "<october", "<bloodline", "lebron", "<platinum", "j6", "<j4", "concord"]


@lru_cache(1)
def mark(): return cv2.imread(D + "/mark.png", 0).astype(np.float32) / 255


def brand(t):
    img = y.lin(RED + y.FIB[..., None] * .5)
    if t < MARK: return y.pieces(img, min(2, int(t * 25)))
    a = mark(); w = 860 * (510 - (t - MARK) * 25 * 1.4) / 510; k = w / a.shape[1]; q = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    m = y.warp(q, [[w / q.shape[1], 0, (y.W - w) / 2], [0, w / q.shape[1], y.H / 2 - a.shape[0] * k / 2]])[..., None]; return img * (1 - m) + m * y.lin((246, 243, 240))


def frame(o):
    t = (o + .001) / 30
    if t < SAID: return brand(t)
    if t < NO: i = o - 13; return y.scene(11 + (t - SAID) / (NO - SAID) * 5.99, ("", "", "said_%02d" % i, ""), [("said", 0, 1)], [], [], SHOES)
    r = lambda s: 17 + (s - NO) * 23 / (END - NO); under = [("to royalties", 0)] if t >= ROY else [("to", 0)] if t >= TO else []
    return y.scene(r(t), ("", "", "", "no_%02d" % (o - 19)), [("said", 0, 1)], [("NO", 0)], under, SHOES)


if __name__ == "__main__":
    from multiprocessing import Pool
    a, b, st = int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(OUT, exist_ok=True); cv2.setNumThreads(1)

    def one(o): cv2.imwrite("%s/%04d.png" % (OUT, o), cv2.cvtColor(y.finish(frame(o), 700 + o), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return o
    with Pool(4) as p: list(p.imap_unordered(one, range(a, b, st)))
