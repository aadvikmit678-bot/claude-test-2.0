"""The cold open, version C, on the beat: his line, the reel on the drums, his line, the reel on the drums, his last line, and the cut to "From Rapping" on the drop. 230 frames at 30 fps, 7.667 s, 1920x1080.
usage: COOLVETICA=font.otf python3 build_beat.py WORK REEL.mp4 OUT_DIR [first last [step]]      WORK as for build_cold.py; REEL: instagram DUPi_x3Dpu2 (1440x1080, 25 fps); writes OUT_DIR/%04d.png
The user: "it will be like everybody want to know then dum, dum, dum, and then the edit clip of Instagram video playing, then want to know what I am doing, dun, dun, dun, dun dun, I guess we'll never know … matching the beat with the audio music".
The reel is cut to the same song (Black Skinhead), so its first two passages lie here on the same drums as there: the ten hits from its frame 3, then four and four from its frame 50, a new picture or a flip to negative on every hit.
One grid holds it all: 130 beats a minute, fourteen beats from the first hit to the drop. His own clip is version A's to the pixel, sharpening, framing and lettering; "what I would do" stands where "everybody want to know" stood."""
import os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import cv2
import numpy as np
ARGS = sys.argv[1:]; sys.argv = [sys.argv[0], ARGS[0], ARGS[2]] if len(ARGS) > 2 else [sys.argv[0], "", ""]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import build_cold as B
N, FPS, BEAT = 230, 30, 60 / 130; T1 = N / FPS - 14 * BEAT                                                  # the first hit; the last beat of the grid is the cut to "From Rapping"
TEN = (0, .138, .295, .459, .598, .754, .919, 1.058, 1.216, 1.383); EIGHT = (0, .140, .296, .463, .922, 1.063, 1.219, 1.387)            # the drum hits of the two passages, seconds after the first (measured on the song)
HITS = [T1 + t for t in TEN] + [T1 + 8 * BEAT + t for t in EIGHT]
# his clip: first frame here, first frame in version A, frames
HIS = ((0, 0, 36), (83, 36, 64), (197, 121, 33))
# what the reel shows from each hit on, frame by frame (its own frames, 25 a second: some stand for two of ours); the last picture of a passage runs until he is back
SHOW = ((3, 4, 5, 5), (6, 6, 7, 8, 8), (9, 10, 11, 12, 13), (14, 15, 16, 17), (19, 19, 20, 21, 22), (23, 24, 24, 25, 26), (27, 28, 29, 29), (30, 30, 31, 31, 31), (32, 33, 34, 35, 36), (37, 38, 39, 40, 41),
        (50, 51, 52, 52), (53, 54, 54, 55, 56), (57, 57, 58, 59, 59), tuple(range(60, 74)), (74, 75, 76, 77), (78, 78, 79, 80), (81, 81, 82, 83, 84, 84), tuple(range(85, 93)))
CROP = ((3, 135), (9, 100), (14, 100), (19, 80), (23, 112), (37, 135), (50, 130), (53, 170), (60, 205), (69, 150), (74, 130), (77, 150), (85, 175))   # the reel is 4:3: which 810 of its 1080 rows we see, from this frame on
PLAN = {}
for h, s in zip(HITS, SHOW):
    a = round(h * FPS)
    for i, k in enumerate(s): PLAN[a + i] = k
for a, _, n in HIS:
    for f in range(a, a + n): PLAN.pop(f, None)
assert sorted(list(PLAN) + [f for a, _, n in HIS for f in range(a, a + n)]) == list(range(N)), "a frame without a picture"
# one block of words at a time, always on the left, "win" and the last line on the right, as in version A
_d = B.BLOCKS
B.BLOCKS = _d[:-3] + ((274, B.row((("everybody", 238), ("want", 254), ("to", 260)), B.L + 14) + B.big("know", 263, B.L, 300, .70)),
                      (301, B.row((("what", 275), ("I", 278), ("would", 283)), B.L + 14) + B.big("do", 288, B.L, 300, .70))) + _d[-2:]


@lru_cache(None)
def reel():
    k = sorted(set(PLAN.values())); r = subprocess.run(["ffmpeg", "-v", "error", "-i", ARGS[1], "-vf", "select='%s',format=bgr24" % "+".join("eq(n\\,%d)" % n for n in k), "-fps_mode", "passthrough", "-frames:v", str(len(k)), "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return dict(zip(k, np.frombuffer(r, np.uint8).reshape(-1, 1080, 1440, 3)))


def draw(f):
    for a, s, n in HIS:
        if a <= f < a + n: return B.draw(B.FIRST + s + f - a)
    k = PLAN[f]; y = [c for a, c in CROP if a <= k][-1]; x = cv2.resize(reel()[k][y:y + 810], (B.W, B.H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32); return x + (x - cv2.GaussianBlur(x, (0, 0), 1.6)) * .35


def bake(f): cv2.imwrite("%s/%04d.png" % (ARGS[2], f), np.clip(draw(f), 0, 255).round().astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2]); return f


if __name__ == "__main__":
    if "--plan" in ARGS: print("hits on frames", [round(h * FPS, 2) for h in HITS], "| first hit %.4f s, second passage %.4f s, drop %.4f s" % (T1, T1 + 8 * BEAT, N / FPS)); print([(f, PLAN.get(f, "him")) for f in range(N) if f in PLAN]); sys.exit()
    R = [int(x) for x in ARGS[3:6]] or [0, N - 1]; cv2.setNumThreads(1); os.makedirs(ARGS[2], exist_ok=True); reel()
    with Pool(4) as p: print(sum(1 for _ in p.imap_unordered(bake, range(R[0], R[1] + 1, *R[2:]), chunksize=2)), "frames")
