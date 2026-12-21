#!/usr/bin/env python3
"""Make an SDR Rec.709 H.264 library copy of one source clip.

iPhone HLG (BT.2020 / arib-std-b67) is tone-mapped explicitly (zscale -> linear, npl 203 = HLG reference
white, mobius curve, BT.709 primaries). SDR sources are only scaled. Portrait sources are scaled to 1920 px
tall (never upscaled), landscape to 1080 px tall. Native frame rate is kept (60 fps clips stay 60 for slow
motion), one keyframe per second so HyperFrames can seek exactly, no audio (B-roll text videos are silent).

usage: make_proxy.py SRC DST [--until SECONDS]   (--until: convert only the first SECONDS)
"""
import json, subprocess, sys

src, dst = sys.argv[1], sys.argv[2]
until = float(sys.argv[sys.argv.index("--until") + 1]) if "--until" in sys.argv else None
p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", src],
                              capture_output=True, text=True).stdout)
v = next(s for s in p["streams"] if s["codec_type"] == "video")
w, h = v["width"], v["height"]
rot = 0
for sd in v.get("side_data_list", []):
    rot = sd.get("rotation", rot)
if abs(rot) in (90, 270):
    w, h = h, w                      # ffmpeg auto-rotates before the filters
n, d = v["avg_frame_rate"].split("/")
fps = float(n) / float(d)
out_fps = 60 if fps >= 45 else 30      # constant rate: phone clips are often variable-rate
gop = out_fps
hlg = v.get("color_transfer") in ("arib-std-b67", "smpte2084")
full = v.get("pix_fmt", "").startswith("yuvj") or v.get("color_range") == "pc"

portrait = h >= w
target_h = 1920 if portrait else 1080
if h > target_h:
    out_h = target_h
    out_w = int(round(w * target_h / h / 2)) * 2
else:                                 # low-res source: keep native size, the render scales it
    out_w, out_h = w - w % 2, h - h % 2

if hlg:
    tin = "arib-std-b67" if v.get("color_transfer") == "arib-std-b67" else "smpte2084"
    vf = (f"scale={out_w}:{out_h}:flags=lanczos,"
          f"zscale=tin={tin}:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,"
          f"format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,"
          f"zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
else:
    vf = (f"scale={out_w}:{out_h}:flags=lanczos:in_range={'full' if full else 'tv'}:out_range=tv,"
          f"format=yuv420p")

cmd = ["ffmpeg", "-v", "error", "-y", "-i", src] + (["-t", f"{until:.3f}"] if until else []) + [
       "-map", "0:v:0", "-an", "-sn", "-dn", "-vf", vf,
       "-c:v", "libx264", "-preset", "faster", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p",
       "-fps_mode", "cfr", "-r", str(out_fps), "-g", str(gop), "-keyint_min", str(gop), "-sc_threshold", "0",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
       "-movflags", "+faststart", "-map_metadata", "-1", dst + ".part.mp4"]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode:
    print("FAIL", src, r.stderr[-400:], flush=True)
    sys.exit(1)
import os
os.replace(dst + ".part.mp4", dst)
print(json.dumps({"src": os.path.basename(src), "dst": os.path.basename(dst), "w": out_w, "h": out_h,
                  "fps": out_fps, "src_fps": round(fps, 2), "hlg": hlg, "full_range_in": full}), flush=True)
