"""The cold open, version B: his speech cut with footage from the Drive folder, 154 frames at 30 fps, 1920x1080. The same voice, the same lettering, the same places as build_cold.py; only the pictures change under the words.
usage: COOLVETICA=font.otf python3 build_montage.py WORK OUT_DIR [first last [step]]      WORK comes from prep_cold.py ... cut_cold.py and prep_montage.py; frames count from 0 here
The user: "part of montages, from my drive with this typography only and then like a montage of his speech clip + b rolls. guess we'll never know has to be kanye's clip though."
So: hard cuts on his words, no two neighbours the same length, no effects, words behind the people. The pictures tell the quote: everybody (the audience, the paparazzi) want to know / what I would do (the 2009 VMAs: she lifts
the award, he is at her microphone, his close-up, Beyoncé gasps) / if I (him) didn't (both hands to his head) win (the Grammy in his hand) / his silence and the last line in his own clip."""
import os, sys
from multiprocessing import Pool
import cv2
import numpy as np
ARGS = sys.argv[1:]; sys.argv = sys.argv[:3]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import build_cold as B
WORK, OUT = ARGS[:2]; N = B.LAST - B.FIRST + 1; RNG = [int(x) for x in ARGS[2:5]] or [0, N - 1]
# first frame, shot of prep_montage.py (None: his speech clip, as in version A), the shot's own first frame
SEQ = ((0, None, 0), (9, "aud", 0), (16, "sc1", 0), (25, "sc2", 0), (37, "ty", 0), (43, "v1", 0), (50, "v2", 0), (58, "by", 0), (63, None, 0), (75, "tux", 0), (88, "win", 0), (102, None, 0))


# with the pictures changing this fast only one block stands at a time, on the left: "what I would do" takes the place of "everybody want to know". The rest is version A's
_d = B.BLOCKS
B.BLOCKS = _d[:-3] + ((275, B.row((("everybody", 238), ("want", 254), ("to", 260)), B.L + 14) + B.big("know", 263, B.L, 300, .70)),
                      (301, B.row((("what", 275), ("I", 278), ("would", 283)), B.L + 14) + B.big("do", 288, B.L, 300, .70))) + _d[-2:]


def draw(f):
    a, n, k = max((s for s in SEQ if s[0] <= f), key=lambda s: s[0])
    if n is None: return B.draw(f + B.FIRST)
    x = cv2.imread("%s/mont/%s/%03d.png" % (WORK, n, f - a + k)).astype(np.float32); d = B.words(x, f + B.FIRST); m = cv2.imread("%s/mont/%s-m/%03d.png" % (WORK, n, f - a + k), 0)
    if m is None: return d
    m = m.astype(np.float32)[..., None] / 255; return d * (1 - m) + x * m


def bake(f): cv2.imwrite("%s/%04d.png" % (OUT, f), np.clip(draw(f), 0, 255).round().astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2]); return f


if __name__ == "__main__":
    cv2.setNumThreads(1); os.makedirs(OUT, exist_ok=True)
    with Pool(4) as p: print(sum(1 for _ in p.imap_unordered(bake, range(RNG[0], RNG[1] + 1, *RNG[2:]), chunksize=2)), "frames")
