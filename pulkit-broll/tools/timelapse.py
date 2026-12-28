"""Turn a locked-off clip into a phone-style time-lapse at 1080x1920 (or --size WxH), 30 fps.

A phone time-lapse keeps one sharp frame every half second, so people jump from pose to pose and nothing is blended. Our clips
are 10-40 s long, not 5 minutes, so this walks back and forth through the source in big steps (never repeating a fixed loop),
rests for a few frames now and then as real time-lapses do, and can play a one-off "event" (a list of source times) once.

usage (from pulkit-broll/): python3 tools/timelapse.py SPEC.json
SPEC: {"src": "footage/raw4k/19.mp4", "window": [w, x, y], "take": [t0, t1], "work": [a, b], "out": "...mp4", "frames": 468,
       "step": [3, 10], "rest": 0.22, "seed": 5, "event": {"at": 250, "times": [[29.9, 31.1, 8], [15.2, 16.6, 8]]}, "patch": [...]}
window = crop as fractions of the source (width, left, top; the height follows the output shape). HDR is tone-mapped to SDR."""
import json, os, random, subprocess, sys
import numpy as np

sp = json.load(open(sys.argv[1])); W, H = sp.get("size", [1080, 1920]); FPS = 30
src = sp["src"]; t0, t1 = sp["take"]; cache = os.path.join("footage", "tl"); os.makedirs(cache, exist_ok=True)
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,color_transfer", "-of", "json", src], capture_output=True, text=True).stdout)["streams"][0]
sw, sh = pr["width"], pr["height"]; w, x, y = sp["window"]
cw = int(sw * w) // 2 * 2; ch = int(cw * H / W) // 2 * 2; ch = min(ch, sh)
hdr = pr.get("color_transfer") in ("arib-std-b67", "smpte2084")
tone = (f",zscale=tin={pr['color_transfer']}:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv" if hdr else "")
key = f"{os.path.basename(src)[:-4]}_{t0}_{t1}_{cw}x{ch}_{x}_{y}_{W}x{H}.yuv"; raw = os.path.join(cache, key); fsz = W * H * 3 // 2
want = int(round((t1 - t0) * FPS))
if not (os.path.exists(raw) and os.path.getsize(raw) >= fsz * (want - 2)):
    parts = []; n = 3; seg = (t1 - t0) / n       # three pieces side by side keeps this under a minute on 4 cores
    for i in range(n):
        p = f"{raw}.{i}"; parts.append(p)
        vf = f"crop={cw}:{ch}:{int(sw * x)}:{int(sh * y)},scale={W}:{H}:flags=lanczos{tone},fps={FPS},format=yuv420p"
        parts[-1] = (p, subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0 + i * seg:.4f}", "-t", f"{seg:.4f}", "-i", src, "-vf", vf, "-f", "rawvideo", p]))
    for _, pp in parts: assert pp.wait() == 0
    with open(raw, "wb") as f:
        for p, _ in parts:
            with open(p, "rb") as g:
                while b := g.read(1 << 26): f.write(b)
            os.remove(p)
F = np.memmap(raw, np.uint8, "r").reshape(-1, fsz); N = len(F); print(f"{N} source frames cached ({'HDR->SDR' if hdr else 'SDR'}, crop {cw}x{ch})")
if len(sys.argv) > 2 and sys.argv[2] == "--extract": sys.exit()
idx = lambda t: max(0, min(N - 1, int(round((t - t0) * FPS))))

rnd = random.Random(sp.get("seed", 5)); lo, hi = idx(sp["work"][0]), idx(sp["work"][1]); smin, smax = sp.get("step", [3, 10])
pos = float(idx(sp.get("start", sp["work"][0]))); dirn = 1; speed = (smin + smax) / 2; seq = []; ev = sp.get("event"); rest = 0; used = False
while len(seq) < sp["frames"]:
    if ev and not used and len(seq) >= ev["at"]:
        used = True
        for a, b, st in ev["times"]: seq += list(range(idx(a), idx(b) + 1, st))
        pos = float(idx(ev["times"][-1][1])); dirn = 1; continue
    if rest > 0: rest -= 1; seq.append(int(pos)); continue
    if rnd.random() < sp.get("rest", 0.2) / 6: rest = rnd.randint(2, 7)
    speed += rnd.uniform(-2.2, 2.2); speed = max(smin, min(smax, speed)); pos += dirn * speed
    if pos >= hi: pos = hi - (pos - hi); dirn = -1
    elif pos <= lo: pos = lo + (lo - pos); dirn = 1
    elif rnd.random() < 0.012: dirn = -dirn
    seq.append(int(max(lo, min(hi, pos))))
seq = seq[:sp["frames"]]

def patch(fr):
    """Static clean-ups on a locked-off frame: paint a box with the colour around it (feathered). [x0,y0,x1,y1,[Y,U,V],feather]"""
    if not sp.get("patch"): return fr
    fr = np.array(fr); Yp = fr[:W * H].reshape(H, W); U = fr[W * H:W * H * 5 // 4].reshape(H // 2, W // 2); V = fr[W * H * 5 // 4:].reshape(H // 2, W // 2)
    for A, (cy, cu, cv) in MASKS:
        Yp[:] = (Yp * (1 - A) + cy * A).astype(np.uint8); a2 = A[::2, ::2]; U[:] = (U * (1 - a2) + cu * a2).astype(np.uint8); V[:] = (V * (1 - a2) + cv * a2).astype(np.uint8)
    return fr
MASKS = []
if sp.get("patch"):
    from PIL import Image, ImageDraw, ImageFilter
    for p in sp["patch"]:
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([tuple(q) for q in p["poly"]], fill=255); m = m.filter(ImageFilter.GaussianBlur(p.get("feather", 3)))
        MASKS.append((np.asarray(m, np.float32) / 255, p["yuv"]))
os.makedirs(os.path.dirname(sp["out"]), exist_ok=True)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-movflags", "+faststart", sp["out"]], stdin=subprocess.PIPE)
for i in seq: enc.stdin.write(patch(F[i]).tobytes())
enc.stdin.close(); assert enc.wait() == 0
json.dump(seq, open(sp["out"] + ".path.json", "w")); d = np.abs(np.diff(seq)); print(f"{sp['out']}: {len(seq)} frames, average speed {d[d > 0].mean():.1f}x, {int((d == 0).sum())} rests, {len(set(seq))} different source frames")
