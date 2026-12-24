"""The portraits of the opening, WORK/st/<name>.png, 1920x1080 each: professional photographs shown in the Drive films, taken out of them at full size.
usage: python3 prep_faces.py WORK [names]      raw files in kanye-src/raw
File 02 lays a print-dot screen over its photographs and stands him in front of a painted wall: the dots are a regular grid and are filtered out (lib/descreen.py), he is cut out (lib/cutout.py) and stands on a plain studio backdrop, like the lawyer in the reel.
Nothing about him is changed; the film's washed-out greenish grade is taken back to natural skin, or to black and white."""
import glob, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../lib"))
import cv2
import numpy as np
from cutout import cutout
from descreen import descreen, peaks
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + "/../../../kanye-src/raw/"; WORK = sys.argv[1]; os.makedirs(WORK + "/st", exist_ok=True)
WHITE, GREY, SAND, SKY = ((253, 251, 249), (232, 229, 226)), ((226, 223, 220), (190, 187, 184)), ((214, 228, 240), (176, 196, 214)), ((244, 232, 214), (222, 204, 178))      # the backdrop's middle and edge, BGR
# file, second, crop (left, top, right, bottom as shares), backdrop or None to keep the photograph's own, colour: warmth of the skin, saturation, contrast; "bw"
P = {"shades": ("02", 28.4, None, None, (0, 1.05, 1.04)), "white": ("02", 267.4, None, WHITE, (0, 1.08, 1.05)), "red": ("05", 178.0, (.06, 0, .94, .855), None, (0, 1.08, 1.06)), "grammy": ("13", 42.0, (.10, .0, .92, .82), None, (0, 1.05, 1.04)),
     "hood": ("03", 790.2, None, None, (0, 1.06, 1.06)), "shutter": ("06", 955.5, None, None, (0, 1.04, 1.02)), "stern": ("02", 319.7, None, GREY, "bw"), "blue": ("02", 895.4, None, WHITE, (0, 1.05, 1.04)), "smile2": ("06", 2376.0, None, None, (0, 1.06, 1.05)),
     "tux": ("05", 202.0, (.08, 0, .92, .84), None, (0, 1.04, 1.04)), "fast": ("09", 51.0, (.16, .0, .84, .80), None, (0, 1.08, 1.08)), "blond": ("02", 239.6, None, SAND, (9, 1.35, 1.06)), "pablo": ("06", 1891.5, None, None, (0, 1.05, 1.06)),
     "suit": ("02", 554.4, None, GREY, (10, 1.45, 1.05)), "stare": ("02", 481.4, None, WHITE, (9, 1.35, 1.05)), "vma": ("06", 1342.5, None, None, (0, 1.05, 1.05)), "teal": ("06", 477.0, None, None, (0, 1.05, 1.04)), "young": ("02", 149.4, None, SKY, (6, 1.25, 1.04)),
     "gold": ("06", 819.0, None, None, (0, 1.02, 1.03)), "grey": ("02", 738.6, None, WHITE, (7, 1.35, 1.05)), "leather": ("02", 215.4, None, GREY, "bw"),
     "heart808": ("01", 2200.0, None, None, (0, 1.03, 1.03)), "sky": ("11", 171.95, (.121, 0, .876, .75), None, (0, 1.0, 1.03))}


def frame(k, t):
    w, h = [int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", glob.glob(SRC + k + "_*")[0]], capture_output=True, text=True).stdout.strip().split("\n")[0].strip(",").split(",")[:2]]
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-ss", "%.3f" % t, "-i", glob.glob(SRC + k + "_*")[0], "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout[:w * h * 3], np.uint8).reshape(h, w, 3)


DUST = ((701, 487, 10), (705, 583, 15), (946, 580, 10), (950, 647, 9), (1906, 494, 14), (1803, 630, 10), (1877, 653, 14), (1480, 791, 12), (770, 48, 8), (629, 786, 12), (1896, 176, 12), (1685, 213, 9))
WALL = (((0, 0), (800, 0), (700, 190), (700, 480), (760, 640), (560, 770), (430, 930), (390, 1080), (0, 1080)), ((1705, 0), (1920, 0), (1920, 610), (1705, 610)))


def specks(x):
    """The film's floating dust on the first picture: the dots on him and at edges by hand (x, y, radius), those on the plain walls beside him found against their surroundings; all filled in."""
    l = x[..., :3].astype(np.uint8).max(2); m = np.zeros(l.shape, np.uint8); [cv2.fillPoly(m, [np.int32(w)], 1) for w in WALL]; d = cv2.GaussianBlur(l, (0, 0), 1.2).astype(np.float32) - cv2.medianBlur(l, 41)
    m = cv2.dilate(m * (d > 3.2).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))); [cv2.circle(m, (a, b), c, 1, -1) for a, b, c in DUST]; return cv2.inpaint(x, m, 6, cv2.INPAINT_TELEA)


def colour(x, c, a=None):
    x = x.astype(np.float32)
    if c == "bw": l = cv2.cvtColor(x / 255, cv2.COLOR_BGR2GRAY); l = np.clip((l - .02) / .92, 0, 1); l = l + (l * l * (3 - 2 * l) - l) * .45; return np.repeat(l[..., None], 3, 2) * np.float32([255, 253, 250])
    warm, sat, con = c; q = cv2.cvtColor(np.clip(x, 0, 255) / 255, cv2.COLOR_BGR2LAB); L = q[..., 0]; w = np.exp(-((L - 46) / 26) ** 2)
    if warm: ch = q[..., 1] * .6 + q[..., 2] * .8; w = w * np.clip((ch + 1.5) / 5, 0, 1); w = cv2.GaussianBlur(w, (0, 0), 3); q[..., 1] += warm * .75 * w; q[..., 2] += warm * 1.25 * w                              # only what is skin coloured already
    q[..., 1:] *= sat; q[..., 0] = np.clip(50 + (L - 50) * con, 0, 100); return np.clip(cv2.cvtColor(q, cv2.COLOR_LAB2BGR), 0, 1) * 255


def backdrop(b):
    y, x = np.mgrid[:1080, :1920].astype(np.float32); r = np.clip(np.hypot((x - 860) / 1250, (y - 380) / 900), 0, 1)[..., None]; r = r * r * (3 - 2 * r); return np.float32(b[0]) * (1 - r) + np.float32(b[1]) * r


def make(n):
    k, t, box, b, c = P[n]; x = frame(k, t)
    if n == "shades": x = specks(x)
    if box: h, w = x.shape[:2]; x = x[int(box[1] * h):int(box[3] * h), int(box[0] * w):int(box[2] * w)]
    if k == "02" and n not in ("shades", "white", "blue"): x = np.clip(descreen(x, peaks(cv2.cvtColor(x, 6).astype(np.float32))), 0, 255).astype(np.uint8)
    h, w = x.shape[:2]; s = max(1920 / w, 1080 / h); x = cv2.resize(x, (int(round(w * s)), int(round(h * s))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4); y0, x0 = (x.shape[0] - 1080) // 2, (x.shape[1] - 1920) // 2; x = x[max(y0, 0) * (box is None):][:1080, x0:x0 + 1920]
    if s > 1.2: f = x.astype(np.float32); x = np.clip(f + (f - cv2.GaussianBlur(f, (0, 0), 1.7)) * .45, 0, 255).astype(np.uint8)
    y = colour(x, c)
    if b:
        a = cutout(x, shrink=1.9 if n == "young" else 1.25); i = (a > .97).astype(np.float32)[..., None]; f = cv2.GaussianBlur(y * i, (0, 0), 5) / np.maximum(cv2.GaussianBlur(i[..., 0], (0, 0), 5)[..., None], 1e-3); a = a[..., None]; e = np.clip((1 - a) * 1.6, 0, 1); y = y * (1 - e) + f * e                                      # the edge takes its colour from inside him, not from the old wall
        if os.path.isdir(WORK + "/cut"): cv2.imwrite("%s/cut/%s.png" % (WORK, n), np.clip(np.dstack([y, a * 255]) + .5, 0, 255).astype(np.uint8))                                              # him alone, on nothing
        y = backdrop(b) * (1 - a) + y * a
    cv2.imwrite("%s/st/%s.png" % (WORK, n), np.clip(y + .5, 0, 255).astype(np.uint8)); return n


if __name__ == "__main__":
    for n in (sys.argv[2:] or P): print(make(n), end=" ", flush=True)
    print()
