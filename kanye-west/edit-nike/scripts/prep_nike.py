"""What "Nike said no to royalties" is made of, all out of the footage: Nike shoes cut free of their white (or red out of its window), the Nike mark, and two
moving portraits. python3 prep_nike.py FOOTAGE_DIR WORK        FOOTAGE_DIR is kanye-src/raw"""
import glob, os, subprocess, sys
import cv2
import numpy as np
R, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); m = lambda a, b: a * 60 + b


def grab(k, t, n=1, vf=""):
    p = glob.glob("%s/%s_*" % (R, k))[0]; r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.4f" % t, "-i", p, "-vf", vf + "scale=in_color_matrix=bt709:out_range=pc,format=bgr24", "-frames:v", str(n), "-f", "image2pipe", "-c:v", "bmp", "-"], capture_output=True).stdout; out, i = [], 0
    while i < len(r): L = int.from_bytes(r[i + 2:i + 6], "little"); out.append(cv2.imdecode(np.frombuffer(r[i:i + L], np.uint8), 1)); i += L
    return out


def save(name, im, mask, erode=3, soft=1.1):
    mask = cv2.erode(mask.astype(np.uint8), np.ones((erode, erode), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(mask); mask = (lab == 1 + st[1:, 4].argmax()).astype(np.uint8)
    a = np.clip((cv2.GaussianBlur(mask.astype(np.float32), (0, 0), soft) - .35) / .5, 0, 1); x, y, w, h = cv2.boundingRect((a > .02).astype(np.uint8)); s = slice(max(y - 6, 0), y + h + 6), slice(max(x - 6, 0), x + w + 6)
    cv2.imwrite("%s/shoe_%s.png" % (O, name), np.dstack([im, (a * 255).astype(np.uint8)])[s]); print(name, im[s].shape[:2], end="  ")


def off_white(im, level=247):
    """Everything the white of the page does not reach from the edge of the picture, without the soft grey shadow under the sole."""
    near = (im.min(2) >= level).astype(np.uint8); near = cv2.copyMakeBorder(near, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1); _, lab = cv2.connectedComponents(near, connectivity=4); k = (lab != lab[0, 0])[1:-1, 1:-1].astype(np.uint8); k = cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(k); k = (lab == 1 + st[1:, 4].argmax()).astype(np.uint8); hi = im.astype(int); flat = (hi.max(2) - hi.min(2) < 12) & (hi.min(2) > 190)
    for x in np.where(k.any(0))[0]:                                                              # the shadow: pale, colourless, at the very bottom of a column
        b = np.where(k[:, x])[0][-1]
        while b > 0 and k[b, x] and flat[b, x] and np.where(k[:, x])[0][-1] - b < 26: k[b, x] = 0; b -= 1
    return k


big = lambda im, w=1200: cv2.resize(im, None, fx=w / im.shape[1], fy=w / im.shape[1], interpolation=cv2.INTER_CUBIC)
for name, k, t, box in (("solar", "06", m(26, 28.6), None), ("unc", "06", m(2, 57.6), None), ("lebron", "06", m(25, 24), None), ("platinum", "06", m(26, 10), (0, 0, 640, 720)), ("concord", "06", m(2, 49.6), None),
                        ("bloodline", "06", m(2, 54.4), (20, 262, 310, 470)), ("j6", "06", m(2, 54.4), (335, 262, 615, 470)), ("j4", "06", m(2, 54.4), (648, 262, 925, 470))):
    im = grab(k, t)[0]; im = im[box[1]:box[3], box[0]:box[2]] if box else im; im = big(im); save(name, im, off_white(im, 240 if box and box[1] else 247))
im = grab("04", m(4, 57.36))[0]; h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); k = (((h[..., 0] < 8) | (h[..., 0] > 172)) & (h[..., 1] > 130) & (h[..., 2] > 60)).astype(np.uint8); k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8)); save("october", im, k, 5)      # the Red October, by its red
im = grab("06", m(1, 20.6))[0]; a = im[..., 1].astype(np.float32) / 255; a = np.clip((a - .06) / .88, 0, 1); n, lab, st, _ = cv2.connectedComponentsWithStats((a > .4).astype(np.uint8)); big_ = [j for j in range(1, n) if st[j, 4] > 6000]       # the mark: white on red; the two small registration signs left out
keep = cv2.dilate(np.isin(lab, big_).astype(np.uint8), np.ones((5, 5), np.uint8)); a = a * keep; x, y, w, h = cv2.boundingRect((a > .1).astype(np.uint8)); a = a[y - 4:y + h + 4, x - 4:x + w + 4]; a = cv2.resize(a, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); cv2.imwrite(O + "/mark.png", (np.clip((a - .5) * 2.2 + .5, 0, 1) * 255).astype(np.uint8)); print("mark", a.shape)
for name, k, t, n, (x, y, s) in (("said", "12", m(2, 56.95), 12, (206, 14, 246)), ("no", "05", m(5, 11.4), 34, (164, 6, 292))):       # portraits: left, top and side in 640ths of the width
    for i, im in enumerate(grab(k, t, n, "fps=30,")): q = im.shape[1] / 640; cv2.imwrite("%s/pic_%s_%02d.png" % (O, name, i), cv2.resize(im[round(y * q):round((y + s) * q), round(x * q):round((x + s) * q)], (670, 670), interpolation=cv2.INTER_AREA if s * q > 670 else cv2.INTER_CUBIC))
