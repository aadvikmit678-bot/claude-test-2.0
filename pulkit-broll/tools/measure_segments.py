#!/usr/bin/env python3
"""Fill each catalog segment's measured brightness (luma) and motion from its library clip.

    python3 tools/measure_segments.py          (run after editing catalog/segments.json or rebuilding the library)
"""
import json, os, subprocess
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "catalog", "segments.json")
cat = json.load(open(P))
cache = {}
for s in cat["segments"]:
    path = os.path.join(ROOT, "assets", "clips", s["clip"])
    if not os.path.exists(path):
        s.pop("luma", None)
        print("missing", s["clip"])
        continue
    if s["clip"] not in cache:
        j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", path],
                                      capture_output=True, text=True).stdout)["streams"][0]
        pw, ph = (90, 160) if j["height"] >= j["width"] else (160, 90)
        n_, d_ = j["avg_frame_rate"].split("/")
        cache[s["clip"] + "#fps"] = round(float(n_) / float(d_), 2)
        # decode only the stretch the catalogue uses from this clip (padded with blank frames before it)
        lo = max(0.0, min(x["in"] for x in cat["segments"] if x["clip"] == s["clip"]) - 0.2)
        hi = max(x["out"] for x in cat["segments"] if x["clip"] == s["clip"]) + 0.2
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{lo:.2f}", "-t", f"{hi - lo:.2f}", "-i", path,
                              "-vf", f"fps=5,scale={pw}:{ph}:flags=area,format=gray", "-f", "rawvideo", "-"],
                             capture_output=True).stdout
        arr = np.frombuffer(raw, np.uint8).reshape(-1, ph, pw).astype(np.float32)
        pad = np.zeros((int(round(lo * 5)), ph, pw), np.float32)
        cache[s["clip"]] = np.concatenate([pad, arr]) if len(pad) else arr
    fr = cache[s["clip"]]
    s["fps"] = cache[s["clip"] + "#fps"]
    a, b = int(s["in"] * 5), max(int(s["in"] * 5) + 1, int(s["out"] * 5))
    seg = fr[a:b]
    s["luma"] = round(float(seg.mean()), 1)
    s["motion"] = round(float(np.abs(np.diff(seg, axis=0)).mean()) if len(seg) > 1 else 0.0, 1)
    # how bright and how busy the band behind the words is, per text zone (portrait frames, 9:16 cover crop)
    if fr.shape[1] > fr.shape[2] and not s.get("framed"):
        hh = fr.shape[1]
        zl, zb = {}, {}
        for z, yc in (("top", 540), ("middle", 820), ("low", 1120)):
            a0, a1 = int((yc - 150) / 1920 * hh), int((yc + 150) / 1920 * hh)
            band = seg[:, a0:a1, 8:-8]
            zl[z] = round(float(band.mean()), 1)
            zb[z] = round(float(np.abs(np.diff(band, axis=2)).mean() + np.abs(np.diff(band, axis=1)).mean()), 1)
        s["zone_luma"], s["zone_busy"] = zl, zb
json.dump(cat, open(P, "w"), indent=1)
print("measured", sum(1 for s in cat["segments"] if "luma" in s), "of", len(cat["segments"]))
