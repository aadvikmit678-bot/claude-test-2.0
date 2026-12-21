"""Cut every clip in library.json out of footage/raw into footage/lib/<id>.mp4:
HLG/PQ (iPhone HDR) tone-mapped to SDR Rec.709, cover-cropped to 1080x1920, 30 fps, H.264, no audio.
usage: python3 -I tools/prep.py [--only id,id] [--jobs 2]     (run from pulkit-broll/)"""
import argparse, json, os, subprocess
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser(); ap.add_argument("--only", default=""); ap.add_argument("--jobs", type=int, default=2)
ap.add_argument("--force", action="store_true"); a = ap.parse_args()
lib = json.load(open("library.json"))["clips"]
if a.only: lib = [c for c in lib if c["id"] in a.only.split(",")]
os.makedirs("footage/lib", exist_ok=True)
TONEMAP = ("zscale=tin={tin}:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,"
           "zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")
COVER = "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,fps=30"

def trc(f):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                           "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip()

def one(c):
    src, dst = f"footage/raw/{c['src']}.mp4", f"footage/lib/{c['id']}.mp4"
    if os.path.exists(dst) and not a.force: return f"skip {c['id']}"
    t = trc(src); vf = (TONEMAP.format(tin=t) if t in ("arib-std-b67", "smpte2084") else "") + COVER
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c["in"]), "-to", str(c["out"]), "-i", src, "-vf", vf, "-an",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                        "-movflags", "+faststart", "-threads", "2", dst], capture_output=True, text=True)
    return f"{'ok  ' if r.returncode == 0 else 'FAIL'} {c['id']} ({'HDR->SDR' if t in ('arib-std-b67','smpte2084') else 'SDR'}) {r.stderr[-200:]}"

with ThreadPoolExecutor(a.jobs) as ex:
    for line in ex.map(one, lib): print(line.strip(), flush=True)
