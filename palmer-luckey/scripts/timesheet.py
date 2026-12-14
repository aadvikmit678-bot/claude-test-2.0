"""Frames every STEP seconds (default: duration/48, at least 1 s) as a labelled sheet: for long single takes.
usage: VIDEO OUT.jpg [step] [t0] [t1]"""
import json
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

video, out = sys.argv[1], sys.argv[2]
dur = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json",
                                       video], capture_output=True, text=True).stdout)["format"]["duration"])
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
t1 = float(sys.argv[5]) if len(sys.argv) > 5 else dur
step = float(sys.argv[3]) if len(sys.argv) > 3 and float(sys.argv[3]) > 0 else max(1.0, (t1 - t0) / 48)
TW, TH, COLS = 256, 144, 8
ts = list(np.arange(t0 + step / 2, t1, step))
rows = (len(ts) + COLS - 1) // COLS
im = Image.new("RGB", (COLS * (TW + 4), rows * (TH + 16)), "white")
d = ImageDraw.Draw(im)
for n, t in enumerate(ts):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-vf",
                          f"scale={TW}:{TH}:force_original_aspect_ratio=decrease,pad={TW}:{TH}:(ow-iw)/2:(oh-ih)/2",
                          "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) != TW * TH * 3:
        continue
    x, y = (n % COLS) * (TW + 4), (n // COLS) * (TH + 16)
    im.paste(Image.fromarray(np.frombuffer(raw, np.uint8).reshape(TH, TW, 3)), (x, y + 16))
    d.text((x + 2, y + 2), f"{int(t // 60)}:{t % 60:04.1f}", fill="black")
im.save(out, quality=80)
print(out, len(ts), "frames, step", round(step, 2))
