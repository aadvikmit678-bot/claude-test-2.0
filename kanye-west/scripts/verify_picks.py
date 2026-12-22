"""verify_picks.py PICKS.tsv OUT_PREFIX: three frames (first, middle, last) of every pick, labelled, 14 picks a sheet."""
import csv, glob, subprocess, sys
from PIL import Image, ImageDraw
sec = lambda s: sum(float(x) * 60 ** i for i, x in enumerate(reversed(s.split(":"))))
rows = list(csv.DictReader(open(sys.argv[1]), delimiter="\t", quoting=csv.QUOTE_NONE))
W, H, PER, COL = 300, 169, 15, 2
def grab(f, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % t, "-i", f, "-frames:v", "1", "-vf", "scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2" % (W, H, W, H), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (W, H), r) if len(r) == W * H * 3 else Image.new("RGB", (W, H), "red")
for s0 in range(0, len(rows), PER * COL):
    ch = rows[s0:s0 + PER * COL]; n = (len(ch) + COL - 1) // COL
    im = Image.new("RGB", (COL * (3 * W + 14), n * (H + 18)), "white"); d = ImageDraw.Draw(im)
    for i, r in enumerate(ch):
        f = "proxy/13_edit-i-guess-well-never-know.mp4" if r["file"] == "13" else glob.glob("raw/%s_*" % r["file"])[0]
        a, b = sec(r["in"]), sec(r["out"]); x, y = (i % COL) * (3 * W + 14), (i // COL) * (H + 18)
        for j, t in enumerate((a, (a + b) / 2, b)): im.paste(grab(f, t), (x + j * W, y + 16))
        d.text((x + 2, y + 2), "%d %s %s %s-%s %s" % (s0 + i + 1, r["line"], r["file"], r["in"], r["out"], r["what"][:86]), fill="black")
    p = "%s_%d.jpg" % (sys.argv[2], s0 // (PER * COL) + 1); im.save(p, quality=82); print(p, im.size)
