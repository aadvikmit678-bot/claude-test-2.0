#!/usr/bin/env python3
"""Write CATALOG.md (every usable moment, grouped by theme) and catalog/segments.jpg (one labelled frame each).

    python3 tools/catalog_sheet.py
"""
import json, os, subprocess
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cat = json.load(open(os.path.join(ROOT, "catalog", "segments.json")))
segs = cat["segments"]
skipped = cat.get("skipped", [])

THEMES = [("work", "Work: desk, laptop, planning"), ("call", "Calls and clients"), ("podcast", "Podcast and content"),
          ("team", "Team"), ("gym", "Gym"), ("night", "Night"), ("travel", "Travel (Japan, Dehradun)"),
          ("reflect", "Quiet, reflective moments"), ("home", "Home and founder houses")]

lines = ["# Pulkit's B-roll: every usable moment", "",
         f"{len(segs)} moments from the Frame.io share *B roll + Text vid assets* (62 clips). Ids go to "
         "`tools/make_video.py --shots`. Times are seconds in the library clip. q = quality 1-5. "
         "**FOR SURE USE THIS** clips rank first. Flash = 1-2 s, montage only. Low-res = WhatsApp-size source "
         "(fine in a montage, soft on its own). See `catalog/segments.jpg` for one frame of each.", ""]
for tag, title in THEMES:
    rows = [s for s in segs if s.get("tags", [None])[0] == tag]
    if not rows:
        continue
    lines += [f"## {title}", "", "| id | moment | in-out | q | notes |", "|---|---|---|---|---|"]
    for s in sorted(rows, key=lambda s: (-s.get("quality", 3), s["id"])):
        notes = []
        if s.get("priority"): notes.append("**FOR SURE USE THIS**")
        if s.get("montage_only"): notes.append("flash")
        if s.get("lowres"): notes.append("low-res")
        if s.get("framed"): notes.append("landscape, shown whole")
        if s.get("talking"): notes.append("he is talking (muted video)")
        if "60 fps" in s["desc"]: notes.append("slow-mo ok")
        d = s["desc"].replace("FOR SURE USE THIS: ", "").replace(" (4K, 60 fps: slow motion)", "").replace(" (60 fps: slow motion)", "")
        lines.append(f"| `{s['id']}` | {d} | {s['in']:g}-{s['out']:g} s | {s.get('quality', 3)} | {', '.join(notes)} |")
    lines.append("")
if skipped:
    lines += ["## Not used, and why", "", "| clip | why |", "|---|---|"]
    lines += [f"| {k['clip']} | {k['why']} |" for k in skipped]
    lines.append("")
open(os.path.join(ROOT, "CATALOG.md"), "w").write("\n".join(lines))

# contact sheet
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 13)
tw, th, cols = 150, 267, 10
tiles = []
for s in segs:
    path = os.path.join(ROOT, "assets", "clips", s["clip"])
    t = s["in"] + (s["out"] - s["in"]) * 0.5
    fit = "decrease,pad=1080:1920:-1:-1:black" if s.get("framed") else "increase,crop=1080:1920"
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", "-vf",
                        f"scale=1080:1920:force_original_aspect_ratio={fit},scale={tw}:{th}", "-f", "image2pipe",
                        "-vcodec", "png", "-"], capture_output=True)
    try:
        im = Image.open(BytesIO(p.stdout)).convert("RGB")
    except Exception:
        im = Image.new("RGB", (tw, th), (60, 0, 0))
    c = Image.new("RGB", (tw, th + 34), "white")
    c.paste(im, (0, 34))
    d = ImageDraw.Draw(c)
    name = s["id"] if len(s["id"]) <= 21 else s["id"][:20] + "~"
    d.text((2, 1), name, fill="black", font=font)
    flags = ("*" if s.get("priority") else "") + (" flash" if s.get("montage_only") else "") + (" lo-res" if s.get("lowres") else "")
    d.text((2, 17), f"q{s.get('quality', 3)} {s['out'] - s['in']:.1f}s{flags}", fill="#444", font=font)
    tiles.append(c)
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (tw + 4) + 4, rows * (th + 38) + 4), "white")
for i, c in enumerate(tiles):
    sheet.paste(c, (4 + (i % cols) * (tw + 4), 4 + (i // cols) * (th + 38)))
sheet.save(os.path.join(ROOT, "catalog", "segments.jpg"), quality=82)
print("CATALOG.md and catalog/segments.jpg:", len(segs), "moments")
