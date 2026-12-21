"""Frames every STEP s across a video (fast seeks, parallel), as labelled sheets of 8x6.
usage: VIDEO OUTPREFIX STEP [t0] [t1]"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

video, pre, step = sys.argv[1], sys.argv[2], float(sys.argv[3])
dur = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json",
                                       video], capture_output=True, text=True).stdout)["format"]["duration"])
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
t1 = float(sys.argv[5]) if len(sys.argv) > 5 else dur
TW, TH, COLS, ROWS = 256, 144, 8, 6
ts = list(np.arange(t0 + step / 2, t1, step))


def grab(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-vf",
                          f"scale={TW}:{TH}:force_original_aspect_ratio=decrease,pad={TW}:{TH}:(ow-iw)/2:(oh-ih)/2",
                          "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(TH, TW, 3) if len(raw) == TW * TH * 3 else np.zeros((TH, TW, 3), np.uint8)


with ThreadPoolExecutor(4) as ex:
    frames = list(ex.map(grab, ts))
per = COLS * ROWS
for s in range(0, len(ts), per):
    im = Image.new("RGB", (COLS * (TW + 4), ROWS * (TH + 16)), "white")
    d = ImageDraw.Draw(im)
    for n, (t, f) in enumerate(zip(ts[s:s + per], frames[s:s + per])):
        x, y = (n % COLS) * (TW + 4), (n // COLS) * (TH + 16)
        im.paste(Image.fromarray(f), (x, y + 16))
        d.text((x + 2, y + 2), f"{int(t // 60)}:{t % 60:04.1f}", fill="black")
    im.save(f"{pre}_{s // per + 1:02d}.jpg", quality=80)
print(pre, len(ts), "frames,", (len(ts) + per - 1) // per, "sheets")
