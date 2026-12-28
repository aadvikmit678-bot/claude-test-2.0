#!/usr/bin/env python3
"""Lift a static white title out of a reference reel as a vector, so a remake carries the same lettering and place.

    python3 tools/lift_title.py ref.mp4 0,22,49,82,114,169,222 340,1210,760,160 5-rules/title.svg "5 rules I run my agency by"

Needs a title that never moves over at least three different shots. Arguments: the video, the cut frames, the box
that holds the title (x,y,w,h in the video's own pixels), the SVG to write and the title's words. The letters are
bright in every shot and the picture behind them is not, so each pixel's opacity is read from the shots where the
background is darkest there, then traced (pip install potracer). The SVG's viewBox is the reference frame, so laid
full-frame at any size the title lands exactly where it was.
"""
import subprocess, sys
import numpy as np
import potrace
from PIL import Image, ImageFilter

UP = 6                                                          # trace at 6x
LEVEL = 0.6                                                     # opacity taken as the letter's edge
ALPHAMAX = 0.8                                                  # lower keeps corners sharper


def main(video, cuts, box, out, words):
    cuts = [int(c) for c in cuts.split(",")]
    X, Y, W, H = (int(v) for v in box.split(","))
    size = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0",
                           video], capture_output=True, text=True).stdout.strip().split(",")
    FW, FH = int(size[0]), int(size[1])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"crop={W}:{H}:{X}:{Y},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    M = np.stack([F[a + 2:b - 2].mean(0) for a, b in zip(cuts, cuts[1:])])       # one clean still per shot
    white = np.percentile(M.min(0), 99.5)
    ink = M.min(0) > 0.4 * white
    near = np.asarray(Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 127

    def under(img, r=9):                                        # the picture behind the letters: mean of the clean pixels around them
        k, w = np.ones(2 * r + 1), (~near).astype(float)
        blur = lambda z: np.apply_along_axis(np.convolve, 1, np.apply_along_axis(np.convolve, 0, z, k, "same"), k, "same")
        return np.where(near, blur(img * w) / np.maximum(blur(w), 1e-3), img)
    A = np.stack([(m - b) / np.maximum(white - b, 40) for m, b in ((m, under(m)) for m in M)])
    a = np.clip(np.sort(A, 0)[:max(2, len(A) // 2)].mean(0), 0, 1)               # a window frame or a lamp shows in one or two shots only
    a[~near] = 0
    a = np.clip((a - 0.06) / 0.9, 0, 1)
    big = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((W * UP, H * UP), Image.BICUBIC)) > 255 * LEVEL
    curves = potrace.Bitmap(~big).trace(turdsize=60 * UP, alphamax=ALPHAMAX, opttolerance=0.2)     # potracer traces the False pixels
    p = lambda q: f"{q.x / UP + X:.2f} {q.y / UP + Y:.2f}"
    d, n = [], 0
    for c in curves:
        n += 1
        d.append("M" + p(c.start_point))
        for s in c.segments:
            d.append(f"L{p(s.c)}L{p(s.end_point)}" if s.is_corner else f"C{p(s.c1)} {p(s.c2)} {p(s.end_point)}")
        d.append("Z")
    ys, xs = np.where(big)
    open(out, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {FW} {FH}" role="img" aria-label="{words}">'
                         f'<path fill="#fff" fill-rule="evenodd" d="{"".join(d)}"/></svg>\n')
    print(f"{out}: {n} outlines, {sum(map(len, d))} bytes; ink x {X + xs.min() / UP:.1f}-{X + (xs.max() + 1) / UP:.1f}, "
          f"y {Y + ys.min() / UP:.1f}-{Y + (ys.max() + 1) / UP:.1f} of {FW}x{FH}")


if __name__ == "__main__":
    main(*sys.argv[1:6])
