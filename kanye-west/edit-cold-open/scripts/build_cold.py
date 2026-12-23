"""The cold open: his speech before "From rapping ...", 396 frames at 30 fps, 1920x1080, 13.2 s.
usage: python3 build_cold.py WORK OUT_DIR [first last [step]]     WORK comes from prep_cold.py and steady_cold.py; writes OUT_DIR/%04d.png
v3, after the user's notes on v1 ("I want the same font, but more simple captions", no zooms, no panning): one shot of him from the first frame to the last. The silences are still cut out;
across each cut the two takes are bent into each other over six frames, and steady_cold.py keeps the stage behind him from ever jolting, so it does not show. One caption line, always centred
on the same baseline: every word fades in where it stands, on the frame he says it, and nothing moves, grows, glows or flashes. Thin Helvetica, one word of each line in the heavy serif.
"opportunity" behind him is v1's: the user kept it."""
import os, sys
from functools import lru_cache
from multiprocessing import Pool
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from look import *
WORK, OUT = sys.argv[1:3]
RNG = [int(x) for x in sys.argv[3:6]] or [0, 395]
ROWS, TAKE2 = 972, 380                                                              # the clip's own captions start below row 972; the reel changes to another take at 380
# where each piece of the speech starts in the film and in the clip: only the silences between his phrases are left out
CUT = ((0, 3), (42, 64), (87, 152), (145, 258), (200, 325), (237, 389), (273, 437), (299, 475), (338, 586)); LAST = 635; BEND = 3
# the caption line: (word, the frame he says it on); * is the word in the serif. "opportunity" stands behind him instead
CAPS = ((("If", 5), ("you", 8), ("had", 10), ("the", 17)), (("to", 44), ("play", 48), ("this", 55), ("game", 61), ("of", 68), ("*life", 71)), (("you", 89), ("need", 91), ("to", 97), ("*appreciate", 99)),
        (("every", 121), ("*moment", 130)), (("a", 147), ("lot", 149), ("of", 153), ("*people", 157), ("don't", 164), ("appreciate", 170)), (("their", 184), ("*moment", 187)), (("until", 204), ("it's", 212), ("*past", 218)),
        (("*everybody", 239), ("want", 254), ("to", 260), ("know", 263)), (("what", 275), ("I", 278), ("would", 283), ("*do", 288)), (("if", 301), ("I", 306), ("didn't", 313), ("*win", 326)), (("I", 361), ("guess", 365), ("we'll", 371), ("*never", 374), ("know", 383)))
ENDS = {9: 351}                                                            # the line before his silence leaves on its own
BASE, SIZE, TR = 966, 104, -.04


# ---------------------------------------------------------------- him
@lru_cache(14)
def matte(n): return cv2.imread("%s/matte/%04d.png" % (WORK, n), 0).astype(np.float32) / 255


@lru_cache(None)
def match():
    """The second take is a deeper blue: what brings its stage to the first one's, measured either side of the change."""
    s = []
    for n in (361, 389): x, k = cv2.imread("%s/src/%04d.jpg" % (WORK, n))[:ROWS].astype(np.float32), cv2.dilate(matte(n), np.ones((25, 25))) < .02; s.append((x[k].mean(0), x[k].std(0)))
    return s[0][1] / s[1][1], s[0][0] - s[1][0] * s[0][1] / s[1][1]


@lru_cache(14)
def speech(n):
    x = cv2.imread("%s/src/%04d.jpg" % (WORK, n))[:ROWS]; x = cv2.bilateralFilter(x, 7, 26, 3).astype(np.float32)
    if n >= TAKE2: g, o = match(); k = 1 - cv2.GaussianBlur(matte(n), (0, 0), 3)[..., None]; x = x + (np.clip(x * g + o, 0, 255) - x) * k
    return x


@lru_cache(None)
def steady(): return dict(np.load(WORK + "/steady.npz"))


def put(f, n):
    """Clip frame n, laid on screen so that the stage behind him stands where the calm path of steady_cold.py has it at film frame f; and his outline with it."""
    q = steady(); k = int(np.searchsorted(q["n"], n)); S, X, Y = q["path"][f]; a = S / q["s"][k]; m = np.float32([[a, 0, X - a * q["x"][k]], [0, a, Y - a * q["y"][k]]])
    return cv2.warpAffine(speech(n), m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101), cv2.warpAffine(matte(n), m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def flow(a, b):
    """How every point of one take moves to the other: found on small, soft copies, then smoothed, so the grain does not pull at it. The stage already lies still, so only he moves."""
    g = [cv2.cvtColor(np.clip(cv2.GaussianBlur(cv2.resize(x, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 2.1), 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY) for x in (a, b)]; d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1)
    v = cv2.GaussianBlur(d.calc(g[0], g[1], None), (0, 0), 9); return cv2.resize(v, (W, H), interpolation=cv2.INTER_LINEAR) * 2


def pull(x, v, t): y, q = np.mgrid[0:H, 0:W].astype(np.float32); return cv2.remap(x, q - v[..., 0] * t, y - v[..., 1] * t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def him(f):
    """The clip at film frame f, and his outline. Round a cut both takes run on, and one is bent into the other."""
    i = max(k for k, (a, _) in enumerate(CUT) if a <= f); at = lambda k: min(max(CUT[k][1] + f - CUT[k][0], 0), LAST)
    j = i + 1 if i + 1 < len(CUT) and CUT[i + 1][0] - f <= BEND else i if i and f - CUT[i][0] < BEND else 0
    if not j: return put(f, at(i))
    t = (f - CUT[j][0] + BEND + 1) / (2 * BEND + 1); (A, p), (B, q) = put(f, at(j - 1)), put(f, at(j)); u, v = flow(A, B), flow(B, A); w = smooth(t)
    return pull(A, u, t) * (1 - w) + pull(B, v, 1 - t) * w, pull(p, u, t) * (1 - w) + pull(q, v, 1 - t) * w


def grade(x):
    """The clip's stage is a hard blue and his suit is pure white: towards the teal, softer whites of the user's own Grammy shot, so that white letters read on the suit."""
    x = x / 255; b, g, r = cv2.split(x); w = np.clip((b - r) * 1.6, 0, 1); g = g + w * .30 * (b - g); b = b * (1 - .18 * w); r = r + .02 * w; x = cv2.merge([b, g, r]); l = (x @ np.float32([.114, .587, .299]))[..., None]
    x = l + (x - l) * .92; return np.clip(x / (1 + .86 * np.maximum(l, 0) ** 2.6) * 255, 0, 255)


def frame(f): p, a = him(f); p = p + .45 * (p - cv2.GaussianBlur(p, (0, 0), 2.6)); return grade(np.clip(p, 0, 255)), a


# ---------------------------------------------------------------- the words
def line(i):
    """Where the words of a line stand: one baseline, the whole line centred, the serif as tall as the Helvetica."""
    k = SIZE * tall(THIN) / tall(HEAVY) * 1.03; w = [(t.lstrip("*"), HEAVY if t[0] == "*" else THIN, k if t[0] == "*" else SIZE, s) for t, s in CAPS[i]]; wd = [width(t, n, z, TR) for t, n, z, _ in w]; gap = SIZE * .235; x = 960 - (sum(wd) + gap * (len(w) - 1)) / 2; out = []
    for (t, n, z, s), q in zip(w, wd): out.append((t, n, z, s, x)); x += q + gap
    return out


def caption(p, f):
    i = max([k for k, c in enumerate(CAPS) if c[0][1] <= f], default=-1)
    if i < 0: return p
    end = ENDS.get(i, CAPS[i + 1][0][1] if i + 1 < len(CAPS) else 396); out = clamp((end - f) / 3); m = np.zeros((H, W), np.float32)
    if out <= 0: return p
    for t, n, z, s, x in line(i):
        if f >= s: m = np.maximum(m, word(t, n, z, x, BASE, TR) * clamp((f - s + 1) / 3))
    m = m * out; return over(p * (1 - .42 * soft(m, 20) - .30 * soft(m, 5))[..., None], m)


def draw(f):
    p, a = frame(f); t = f - 19
    if 0 <= t and f < 47:                                                           # "opportunity", exactly as in v1: it slides in behind him and stands; then it fades
        q = lambda u: 1500 * np.exp(-u / 1.75) - 1.6 * u; v = q(t - .5) - q(t + .5) if t else 900; o = clamp((47 - f) / 6); m = drag(word("opportunity", HEAVY, fit("opportunity", HEAVY, 1790), 962 + q(t), 520, at="c"), v * .8) * o
        p = np.clip(over(light(p, soft(m, 30) * .35 * np.exp(-t / 5)), m), 0, 255) * (1 - a[..., None]) + p * a[..., None]
    p = film(lens(p), f) * (1 - smooth((f - 387) / 8)); return caption(p, f)


def bake(f): cv2.imwrite("%s/%04d.png" % (OUT, f), np.clip(draw(f), 0, 255).round().astype(np.uint8)); return f


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); L = list(range(RNG[0], RNG[1] + 1, RNG[2] if len(RNG) > 2 else 1))
    with Pool(4) as p: n = sum(1 for _ in p.imap_unordered(bake, L, chunksize=2))
    print(n, "frames")
