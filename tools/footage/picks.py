"""Check picks: one labelled frame per VIDEO@SECONDS, tiled 4 across at 480x270.
usage: python3 -I picks.py OUT.jpg VIDEO@SECONDS [VIDEO@SECONDS ...]
Use it before quoting a timecode: sheet and grid times are sample times, so a pick can be a few seconds off."""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

out, items = sys.argv[1], sys.argv[2:]
TW, TH, COLS = 480, 270, 4
tmp = tempfile.mkdtemp()
tiles = []
for i, it in enumerate(items):
    video, t = it.rsplit("@", 1)
    p = os.path.join(tmp, f"{i}.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", video, "-frames:v", "1", "-vf",
                    f"scale={TW}:{TH}:force_original_aspect_ratio=decrease,pad={TW}:{TH}:(ow-iw)/2:(oh-ih)/2", p])
    im = Image.open(p).convert("RGB") if os.path.exists(p) else Image.new("RGB", (TW, TH))
    s = float(t)
    lab = f"{os.path.basename(video)[:40]} {int(s // 60)}:{s % 60:04.1f}"
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 8 + 7 * len(lab), 16], fill="black")
    d.text((4, 2), lab, fill="yellow")
    tiles.append(im)
rows = (len(tiles) + COLS - 1) // COLS
sheet = Image.new("RGB", (TW * COLS, TH * rows), "white")
for i, im in enumerate(tiles):
    sheet.paste(im, ((i % COLS) * TW, (i // COLS) * TH))
sheet.save(out, quality=82)
print(out, len(tiles), "frames")
