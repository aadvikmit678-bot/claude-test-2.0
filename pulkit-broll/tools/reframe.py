"""Cut horizontal 1920x1080 shots out of the vertical footage, keeping the subject centred.

usage (from pulkit-broll/): python3 -I tools/reframe.py reels/<name>/shots.json [--only s01,s02]
shots.json: {"out": "reels/<name>/assets/clips", "shots": [
  {"id": "s01", "src": "raw4k/FOR_SURE_USE_THIS_2", "t": 21.8, "dur": 1.1, "w": 0.75, "cx": 0.38, "cy": 0.42,
   "keys": [[0.0, 0.38, 0.42], [1.1, 0.40, 0.44]]}  ... ]}
src is under footage/ (raw = Frame.io 1080p copy, raw4k = its 4K copy). The crop window is w x (w * 9/16 * width)
in source pixels, centred at (cx, cy) as fractions of the source frame; "keys" ([seconds, cx, cy]) pans it linearly.
HDR (HLG/PQ) sources are tone-mapped to SDR Rec.709. Output: 30 fps H.264, no sound."""
import json, os, subprocess, sys

spec_path = sys.argv[1]
only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
spec = json.load(open(spec_path)); out = spec["out"]; os.makedirs(out, exist_ok=True)
TONE = ("zscale=tin={tin}:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,"
        "zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")

def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,color_transfer",
                        "-of", "json", f], capture_output=True, text=True)
    s = json.loads(r.stdout)["streams"][0]; return s["width"], s["height"], s.get("color_transfer", "")

def piecewise(keys, idx, scale, lo, hi):
    """ffmpeg expression in t: linear interpolation of keys[i][idx]*scale, clamped to [lo, hi]."""
    pts = [(k[0], k[idx] * scale) for k in keys]
    expr = f"{pts[-1][1]:.2f}"
    for (t0, v0), (t1, v1) in reversed(list(zip(pts[:-1], pts[1:]))):
        expr = f"if(lt(t\\,{t1:.4f})\\,{v0:.2f}+({v1 - v0:.2f})*(t-{t0:.4f})/{max(t1 - t0, 1e-3):.4f}\\,{expr})"
    expr = f"if(lt(t\\,{pts[0][0]:.4f})\\,{pts[0][1]:.2f}\\,{expr})"
    return f"max({lo}\\,min({hi}\\,{expr}))"

for s in spec["shots"]:
    if only and s["id"] not in only: continue
    src = f"footage/{s['src']}.mp4"; W, H, trc = probe(src)
    cw = int(round(s["w"] * W / 2) * 2); ch = int(round(cw * 9 / 16 / 2) * 2)
    if ch > H: ch = H - H % 2; cw = int(round(ch * 16 / 9 / 2) * 2)
    keys = s.get("keys") or [[0.0, s["cx"], s["cy"]]]
    # clamp the window's centre so the window stays inside the frame, then convert to its top-left corner
    x = piecewise(keys, 1, W, cw / 2, W - cw / 2) + f"-{cw / 2:.1f}"
    y = piecewise(keys, 2, H, ch / 2, H - ch / 2) + f"-{ch / 2:.1f}"
    x = f"max(0\\,min({W - cw}\\,{x}))"; y = f"max(0\\,min({H - ch}\\,{y}))"
    vf = (TONE.format(tin=trc) if trc in ("arib-std-b67", "smpte2084") else "") + \
         f"crop={cw}:{ch}:{x}:{y},scale=1920:1080:flags=lanczos,setsar=1,fps=30"
    dst = f"{out}/{s['id']}.mp4"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s["t"]), "-t", str(s["dur"]), "-i", src, "-vf", vf, "-an",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", dst],
                       capture_output=True, text=True)
    print(f"{'ok  ' if r.returncode == 0 else 'FAIL'} {s['id']} {src} crop {cw}x{ch} of {W}x{H} {'HDR->SDR' if trc in ('arib-std-b67','smpte2084') else 'SDR'} {r.stderr[-300:]}", flush=True)
