"""Cut a montage's shots out of the footage, frame-exact, at the reel's own frame rate and shape.

usage (from pulkit-broll/): python3 tools/conform.py reels/<name>/shots.json [--only 4,9]
shots.json: {"fps": 25, "size": [1080,1920], "out": "reels/<name>/assets/clips", "shots": [
  {"id": "01", "src": "raw/IMG_8614_1", "t": 9.0, "n": 13, "win": [w, x, y]}, ...]}
t = source second of the first frame, n = frames the shot is on screen, win = crop as fractions of the source (width, left, top;
default is the largest centred window). Every kept source frame is used exactly once (30p -> 1:1, 60p -> every 2nd), so a 25 fps
reel plays 30p footage at 0.83x: smooth, slightly slowed, no judder. "speed": 2 takes every 2nd kept frame instead.
HDR (HLG/PQ) is tone-mapped to SDR Rec.709 and its colour noise cleaned ("clean": false turns that off). Four spare frames are added at the end of each clip. No sound."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

sp = json.load(open(sys.argv[1])); only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
W, H = sp.get("size", [1080, 1920]); FPS = sp["fps"]; out = sp["out"]; os.makedirs(out, exist_ok=True)

def one(s):
    src = f"footage/{s['src']}.mp4"
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate,color_transfer", "-of", "json", src], capture_output=True, text=True).stdout)["streams"][0]
    sw, sh = p["width"], p["height"]; a, b = map(int, p["avg_frame_rate"].split("/")); fr = a / b
    base = 30000 / 1001 if abs(fr - 59.94) < 0.2 or abs(fr - 29.97) < 0.02 else 30 if fr > 27 else fr      # the rate we keep before conforming
    base /= 1 / s.get("speed", 1) if s.get("speed", 1) < 1 else 1
    if "win" in s: w, x, y = s["win"]; cw = sw * w; ch = cw * H / W
    else: cw = min(sw, sh * W / H); ch = cw * H / W; x = (sw - cw) / 2 / sw; y = (sh - ch) / 2 / sh
    if ch > sh: ch = sh; cw = ch * W / H
    cw, ch = int(cw) // 2 * 2, int(ch) // 2 * 2; px, py = min(int(sw * x), sw - cw), min(int(sh * y), sh - ch); n = s["n"] + 4; k = int(s.get("speed", 1)) if s.get("speed", 1) >= 1 else 1
    t = p.get("color_transfer"); hdr = t in ("arib-std-b67", "smpte2084")
    tone = f",zscale=tin={t}:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv" if hdr else ""
    clean = "hqdn3d=1.2:9:2.5:9," if s.get("clean", hdr) else ""       # heavy grades lift the colour blotches phone HDR hides in flat areas
    vf = f"fps={base},crop={cw}:{ch}:{px}:{py},{clean}scale={W}:{H}:flags=lanczos,setsar=1{tone},format=yuv420p" + (f",select=not(mod(n\\,{k}))" if k > 1 else "") + f",setpts=N/{FPS}/TB"
    dst = f"{out}/{s['id']}.mp4"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-ss", f"{s['t']:.3f}", "-i", src, "-vf", vf, "-r", str(FPS), "-frames:v", str(n), "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "15",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", dst], capture_output=True, text=True)
    c = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", dst], capture_output=True, text=True).stdout.strip()
    return f"{'ok  ' if r.returncode == 0 and c == str(n) else 'CHECK'} {s['id']} {s['src']:44s} @{s['t']:<6} {c}/{n} frames  {fr:.1f}fps  crop {cw}x{ch}+{px}+{py} of {sw}x{sh}{' HDR->SDR' if hdr else ''} {r.stderr[-160:]}"

todo = [s for s in sp["shots"] if not only or s["id"] in only]
with ThreadPoolExecutor(3) as ex:
    for l in ex.map(one, todo): print(l, flush=True)
