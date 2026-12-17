#!/usr/bin/env python3
"""Put a part of a reference beside the same moment of our cut, for a frame-by-frame look.

    python3 compare.py REF.mp4 0,2.33 OURS.mp4 1.33,2.63 --out compare.mp4 [--sheet compare.jpg]

The reference is on the left and ours on the right, both 720 px tall, each labelled. Both play at their own speed from
the first frame; the shorter one holds its last frame. --sheet also writes a contact sheet: reference frames in the top
row, ours below, a frame every 1/6 s.
"""
import argparse
import os
import subprocess
import sys

FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
         "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        sys.exit("failed: %s\n%s" % (" ".join(cmd[:6]), p.stderr[-1200:]))


def sheet(path, rows, cell_h=200, per_second=6):
    """Reference frames in the top row, ours below: each row is its own range, a frame every 1/6 s, with its time."""
    import glob
    import shutil
    import tempfile
    from PIL import Image, ImageDraw
    strips = []
    for src, t0, t1, name in rows:
        tmp = tempfile.mkdtemp()
        run(["ffmpeg", "-v", "error", "-y", "-ss", "%.4f" % t0, "-t", "%.4f" % (t1 - t0), "-i", src, "-vf",
             "fps=%d,scale=-2:%d" % (per_second, cell_h), "-q:v", "4", os.path.join(tmp, "f_%04d.jpg")])
        frames = [Image.open(f).convert("RGB") for f in sorted(glob.glob(os.path.join(tmp, "f_*.jpg")))]
        w = sum(f.width + 4 for f in frames) + 4
        strip = Image.new("RGB", (w, cell_h + 26), (255, 255, 255))
        d = ImageDraw.Draw(strip)
        d.text((6, 6), "%s  %.2f-%.2f s" % (name, t0, t1), fill=(0, 0, 0))
        x = 4
        for k, f in enumerate(frames):
            strip.paste(f, (x, 22))
            d.rectangle([x, 22, x + 34, 34], fill=(0, 0, 0))
            d.text((x + 2, 22), "%.2f" % (t0 + k / float(per_second)), fill=(255, 230, 80))
            x += f.width + 4
        strips.append(strip)
        shutil.rmtree(tmp)
    out = Image.new("RGB", (max(s.width for s in strips), sum(s.height for s in strips) + 6), (255, 255, 255))
    y = 0
    for s in strips:
        out.paste(s, (0, y))
        y += s.height + 6
    out.save(path, quality=85)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ref"); ap.add_argument("ref_range")
    ap.add_argument("ours"); ap.add_argument("ours_range")
    ap.add_argument("--out", required=True)
    ap.add_argument("--sheet")
    ap.add_argument("--height", type=int, default=720)
    a = ap.parse_args()
    r0, r1 = [float(x) for x in a.ref_range.split(",")]
    o0, o1 = [float(x) for x in a.ours_range.split(",")]
    dur = max(r1 - r0, o1 - o0)
    font = next((f for f in FONTS if os.path.isfile(f)), None)

    def side(i, text, t0, t1):
        label = (",drawtext=fontfile='%s':text='%s':x=18:y=16:fontsize=26:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=8" % (font, text)) if font else ""
        return ("[%d:v]trim=start=%.4f:end=%.4f,setpts=PTS-STARTPTS,fps=30,scale=-2:%d,tpad=stop_mode=clone:stop_duration=%.3f%s[v%d]"
                % (i, t0, t1, a.height, max(0.0, dur - (t1 - t0)), label, i))

    fc = side(0, "REFERENCE", r0, r1) + ";" + side(1, "OURS", o0, o1) + ";[v0][v1]hstack=inputs=2,format=yuv420p[v]"
    run(["ffmpeg", "-v", "error", "-y", "-i", a.ref, "-i", a.ours, "-filter_complex", fc, "-map", "[v]", "-t", "%.3f" % dur,
         "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-movflags", "+faststart", "-an", a.out])
    if a.sheet:
        sheet(a.sheet, ((a.ref, r0, r1, "REFERENCE"), (a.ours, o0, o1, "OURS")))
    print(a.out)


if __name__ == "__main__":
    main()
