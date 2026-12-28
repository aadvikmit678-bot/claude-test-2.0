#!/usr/bin/env python3
"""Put the reel and Pulkit's version side by side, on the same frame numbers.

    python3 -I tools/compare.py REEL_FOLDER REFERENCE.mp4 RENDER.mp4 OUT.jpg [frame,frame,...]
    python3 -I tools/compare.py REEL_FOLDER REFERENCE.mp4 clips OUT.jpg [frame,frame,...]       before the first render

Without frames: the first, middle and last frame of every shot. Reference on top, Pulkit below.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

reel, ref, ren, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
c = json.loads((reel / "shots.json").read_text()); W = 330; H = round(W * c["size"][1] / c["size"][0] / 2) * 2
pick = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else sorted({f for s in c["shots"] for f in (s["from"], (s["from"] + s["to"] - 1) // 2, s["to"] - 1)})


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


a = load(ref)
if ren == "clips":
    b = np.zeros((c["frames"], H, W, 3), np.uint8)
    for s in c["shots"]: b[s["from"]:s["to"]] = load(reel / "assets/clips" / f"{s['id']}.mp4")[:s["to"] - s["from"]]
else:
    b = load(ren)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13); cols = 6
print("frames: reference", len(a), "| Pulkit", len(b))
im = Image.new("RGB", (cols * (W + 3), -(-len(pick) // cols) * (2 * H + 24)), "white"); d = ImageDraw.Draw(im)
for k, f in enumerate(pick):
    x, y = (k % cols) * (W + 3), (k // cols) * (2 * H + 24); name = next((s["id"] for s in c["shots"] if s["from"] <= f < s["to"]), "gap")
    d.text((x + 3, y + 2), f"f{f}  {f / c['fps']:.2f}s  {name}", fill="black", font=font)
    for j, v in enumerate((a, b)):
        if f < len(v): im.paste(Image.fromarray(v[f]), (x, y + 18 + j * (H + 1)))
im.save(out, quality=86)
