"""Assets for "so he walked to Adidas and Yeezy went nuclear": shoe cut-outs, square portraits, the logo card.
python3 prep_yeezy.py SHOES_DIR PORTRAITS_DIR FOOTAGE_03 ADIDAS_SVG OUT"""
import sys, os, glob, re, subprocess, numpy as np, cv2
SH, POR, F03, SVG, OUT = sys.argv[1:6]; os.makedirs(OUT, exist_ok=True)
for p in sorted(glob.glob(SH + "/*.jpg")):                                          # white studio shots: flood the background from the border
    im = cv2.imread(p); im = cv2.resize(im, None, fx=1200 / im.shape[1], fy=1200 / im.shape[1], interpolation=cv2.INTER_AREA); h, w = im.shape[:2]
    near = (im.min(2) >= 249).astype(np.uint8); near = cv2.copyMakeBorder(near, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1); n, lab = cv2.connectedComponents(near, connectivity=4); bg = (lab == lab[0, 0])[1:-1, 1:-1]
    m = (~bg).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = (lab == 1 + st[1:, 4].argmax()).astype(np.uint8)
    lo = np.zeros(w, int); on = m.any(0); bot = h - 1 - m[::-1].argmax(0)                  # the studio floor's soft shadow under the sole: pale, no edge, at most 40 px
    for x in np.where(on)[0]:
        c = im[max(bot[x] - 40, 0):bot[x] + 1, x].min(1)[::-1]; d = np.where(c < 196)[0]; lo[x] = d[0] if len(d) else 10
    k = np.array([np.median(lo[max(x - 14, 0):x + 15]) for x in range(w)])
    for x in np.where(on)[0]: m[int(bot[x] - max(k[x], min(lo[x], k[x] + 6))) + 1:, x] = 0
    m = cv2.erode(m, np.ones((3, 3), np.uint8)); a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.1); a = np.clip((a - .35) / .5, 0, 1)
    x0, y0, bw, bh = cv2.boundingRect((a > .02).astype(np.uint8)); s = slice(max(y0 - 6, 0), y0 + bh + 6), slice(max(x0 - 6, 0), x0 + bw + 6); o = np.dstack([im, (a * 255).astype(np.uint8)])[s]
    name = re.sub(r"^adidas-|-Product\.jpg$", "", os.path.basename(p), flags=re.I); cv2.imwrite("%s/shoe_%s.png" % (OUT, name), o)
for i, (cx, cy, r) in {22: (705, 505, 335), 15: (722, 520, 335), 12: (706, 520, 335), 17: (708, 500, 335), 13: (668, 470, 440), 23: (708, 520, 335)}.items():
    im = cv2.imread("%s/%02d.png" % (POR, i)); cv2.imwrite("%s/pic_%02d.png" % (OUT, i), cv2.resize(im[cy - r:cy + r, cx - r:cx + r], (670, 670), interpolation=cv2.INTER_AREA))
# the wordmark, letter by letter, from the frame where E, Z and Y stand clear of him; then the card: the reel's white tile with the mark cut out
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "697.7", "-i", F03, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout; fr = cv2.imdecode(np.frombuffer(raw, np.uint8), 1); cv2.imwrite(OUT + "/f03.png", fr)
