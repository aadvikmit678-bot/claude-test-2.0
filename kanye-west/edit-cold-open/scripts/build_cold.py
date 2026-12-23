"""The cold open, v8: his 2005 Grammy speech with the lettering of reel DhQRUnbK9u_, 154 frames at 30 fps, 1920x1080, 5.13 s: "Everybody want to know what I would do if I didn't win / I guess we'll never know".
usage: COOLVETICA=font.otf python3 build_cold.py WORK OUT_DIR [first last [step]]      WORK comes from prep_cold.py, sharpen_cold.py and cut_cold.py; writes OUT_DIR/%04d.png
The user, on the board: "I want the exact same typography, exact same motion that is happening, the text exactly like this", "I don't want black shadows on the typography", and in the chat: "that same motion-blur
typography, that subtle glow effect on white, and how the text is coming. I don't want any zoom in, zoom out, bounce, panning, or anything like that."
So the words come and stand exactly as in the reel (glow_type.py) and nothing else moves: one locked framing of their own caption-free clip, its picture and background untouched; the big words pass behind his head, as in the reel. The silences between his phrases
are left out; across each cut the two takes are bent into each other over six frames. The reel's own camera pull-back is left out on purpose.
Where the words stand is the reel's too: a block to the left of his head and one to the right, a small line and a big word packed tight, always on the same two lines."""
import os, sys
from functools import lru_cache
from multiprocessing import Pool
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glow_type import *
WORK, OUT = sys.argv[1:3]; BEND = 3
FIRST, LAST = 238, 391                                                                                  # the user: "I want the video to start directly from everybody want to know". All frame numbers here still count from "If you had the opportunity…", so FIRST = 0 brings the whole speech back
RNG = [int(x) for x in sys.argv[3:6]] or [FIRST, LAST]
# film frame each piece of the speech starts on, and the frame of the clip (29.97 a second)
CUT = ((0, 1289), (42, 1350), (87, 1437), (145, 1543), (200, 1610), (237, 3430), (273, 3478), (299, 3515), (338, 3626))
smooth = lambda x: (lambda t: t * t * (3 - 2 * t))(clamp(x))

# ---------------------------------------------------------------- the words
# a block: (first frame gone, words); a word: (text, frame he says it on, size, x, baseline, lighter cut, how it comes). x: the left edge
SMALL, LT = 92, -.017; L, R, Y = 96, 1320, 290                                                              # one left edge on each side of him, and one line for all small words
def row(words, x, y=Y, size=SMALL, wt=0., kind="white", gap=.21):
    o = []
    for t, f in words: o.append((t, f, size, x, y, wt, kind)); x += width(t, size) + gap * size
    return o
big = lambda t, f, x, size, drop=.56, wt=0., kind="white": [(t, f, size, x, Y + drop * size, wt, kind)]            # drop: .56 of its size below the small line, .70 when a tall letter stands under it
BLOCKS = (
    (44, row((("If", 5), ("you", 8), ("had", 10), ("the", 17)), L + 14, wt=LT) + big("opportunity", 19, 960 - width("opportunity", 330) / 2, 330)),
    (89, row((("to", 44), ("play", 48), ("this", 55)), L + 14, wt=LT) + big("game", 61, L, 245) + row((("of", 68),), R + 14, wt=LT) + big("life", 71, R, 300, .70)),
    (147, row((("you", 89), ("need", 91), ("to", 97)), L + 14) + big("appreciate", 99, L, 142, .70) + row((("every", 121),), R + 14) + big("moment", 130, R, 162)),
    (184, row((("a", 147), ("lot", 149), ("of", 153)), L + 14) + big("people", 157, L, 238) + big("don't", 164, R, 255, .30, LT) + row((("appreciate", 170),), R + 8, Y + .30 * 255 + 70)),
    (204, row((("a", 147), ("lot", 149), ("of", 153)), L + 14) + big("people", 157, L, 238) + row((("their", 184),), R + 14) + big("moment", 187, R, 162)),
    (238, row((("until", 204), ("it's", 212)), L + 14) + big("past", 218, L, 310)),
    (301, row((("everybody", 238), ("want", 254), ("to", 260)), L + 14) + big("know", 263, L, 300, .70) + row((("what", 275), ("I", 278), ("would", 283)), R + 14) + big("do", 288, R, 300, .70)),
    (352, row((("if", 301), ("I", 306)), L + 14) + big("didn't", 313, L, 300) + big("win", 326, R, 330, .42, LT, "key")),
    (999, row((("I", 361), ("guess", 365), ("we'll", 371)), R + 14) + big("never", 374, R, 185) + big("know", 382, R, 185, .56 + .76)),
)


def words(d, f):
    """Everything on the lettering layer at film frame f. Words come at the reel's own speed (24 frames a second) and leave with their block, on the frame the next word lights up."""
    b = [w for k, (end, w) in enumerate(BLOCKS) if f < end and (k == 0 or f >= BLOCKS[k - 1][0])]
    if not b: return d
    for i, (t, a, size, x, y, wt, kind) in reversed(list(enumerate(b[0]))):                                     # the newest word lies lowest: words that stand stay white on top of its red patch
        u = (f - a) * .8                                                                                      # first light on the frame he starts the word, as in the reel, readable two frames later
        if u < 0: continue
        d = lay(d, (t, size, round(x, 1), round(y, 1), -.032, wt), u, kind, unrest(f, i % 5) if u >= 3 else 1.)
    return d


# ---------------------------------------------------------------- him
@lru_cache(None)
def lock(): q = np.load(WORK + "/lock.npz"); return {int(n): m for n, m in zip(q["n"], q["m"])}


@lru_cache(8)
def take(n):
    """Clip frame n on the locked framing, as it is, and his outline (only for the words that pass behind him)."""
    m = lock()[n]; x = cv2.warpAffine(cv2.imread("%s/big/%04d.jpg" % (WORK, n)).astype(np.float32), m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
    a = cv2.warpAffine(cv2.imread("%s/matte/%04d.png" % (WORK, n), 0).astype(np.float32) / 255, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return np.clip(x, 0, 255), np.clip((cv2.GaussianBlur(a, (0, 0), 2.2) - .72) / .26, 0, 1)


def flow(a, b):
    g = [cv2.cvtColor(np.clip(cv2.GaussianBlur(cv2.resize(x, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 1.8), 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY) for x in (a, b)]; d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1)
    return cv2.resize(cv2.GaussianBlur(d.calc(g[0], g[1], None), (0, 0), 8), (W, H), interpolation=cv2.INTER_LINEAR) * 2


def pull(x, v, t): y, q = np.mgrid[0:H, 0:W].astype(np.float32); return cv2.remap(x, q - v[..., 0] * t, y - v[..., 1] * t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def him(f):
    """Round a cut both takes run on, and one is bent into the other: the stage already lies still, so only he moves."""
    i = max(k for k, (a, _) in enumerate(CUT) if a <= f); at = lambda k: CUT[k][1] + f - CUT[k][0]; j = i + 1 if i + 1 < len(CUT) and CUT[i + 1][0] - f <= BEND else i if i and f - CUT[i][0] < BEND else 0
    if not j or CUT[j][0] <= FIRST: return take(at(i))                                                      # nothing to bend into where the scene starts
    t = (f - CUT[j][0] + BEND + 1) / (2 * BEND + 1); (A, p), (B, q) = take(at(j - 1)), take(at(j)); u, v = flow(A, B), flow(B, A); w = smooth(t)
    return pull(A, u, t) * (1 - w) + pull(B, v, 1 - t) * w, pull(p, u, t) * (1 - w) + pull(q, v, 1 - t) * w


def draw(f):
    x, a = him(f)                                                                                           # no fades: it starts on his first word and ends in a hard cut on his last ("I want a direct cut … I don't want this fade-out")
    d = words(x, f); return d * (1 - a[..., None]) + x * a[..., None]


def bake(f): cv2.imwrite("%s/%04d.png" % (OUT, f - FIRST), np.clip(draw(f), 0, 255).round().astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2]); return f


if __name__ == "__main__":
    cv2.setNumThreads(1); os.makedirs(OUT, exist_ok=True)
    with Pool(4) as p: print(sum(1 for _ in p.imap_unordered(bake, range(RNG[0], RNG[1] + 1, *RNG[2:]), chunksize=2)), "frames")
