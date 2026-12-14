"""Shot list + contact sheets for one video.
usage: python3 -I shots.py VIDEO OUTDIR KEY [scene_threshold]
Writes OUTDIR/KEY.json (probe + shots [{i,t0,t1}] + kept thumbs) and OUTDIR/KEY_sheetNN.jpg: one thumbnail per shot at
its middle, labelled 'mm:ss.s (len)'; a shot that looks like one of the last 6 kept thumbnails is folded into it
(its time added to that thumbnail's label count) so repeated interview angles do not fill the sheets."""
import json
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

video, outdir, key = sys.argv[1], sys.argv[2], sys.argv[3]
thr = float(sys.argv[4]) if len(sys.argv) > 4 else 0.30
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", video],
                               capture_output=True, text=True).stdout)
dur = float(pr["format"]["duration"])
vs = next(s for s in pr["streams"] if s["codec_type"] == "video")
has_audio = any(s["codec_type"] == "audio" for s in pr["streams"])
num, den = vs["r_frame_rate"].split("/")
fps = float(num) / float(den)
# cuts: scene score on a small, fast decode
r = subprocess.run(["ffmpeg", "-v", "info", "-i", video, "-vf", f"scale=320:-2,select='gt(scene,{thr})',showinfo",
                    "-an", "-f", "null", "-"], capture_output=True, text=True)
cuts = []
for line in r.stderr.splitlines():
    if "pts_time:" in line:
        t = float(line.split("pts_time:")[1].split()[0])
        if not cuts or t - cuts[-1] > 0.15:
            cuts.append(t)
bounds = [0.0] + cuts + [dur]
shots = [dict(i=k, t0=round(a, 2), t1=round(b, 2)) for k, (a, b) in enumerate(zip(bounds[:-1], bounds[1:])) if b - a > 0.05]
# thumbnails at each shot's middle (one ffmpeg call: select those frames)
TW, TH = 256, 144
mids = [(s["t0"] + s["t1"]) / 2 for s in shots]
frames = []
for m in mids:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{m:.3f}", "-i", video, "-frames:v", "1", "-vf",
                          f"scale={TW}:{TH}:force_original_aspect_ratio=decrease,pad={TW}:{TH}:(ow-iw)/2:(oh-ih)/2",
                          "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    frames.append(np.frombuffer(raw, np.uint8).reshape(TH, TW, 3) if len(raw) == TW * TH * 3 else np.zeros((TH, TW, 3), np.uint8))
kept = []          # [shot index, frame, small, folded count, folded seconds]
for k, f in enumerate(frames):
    small = np.asarray(Image.fromarray(f).convert("L").resize((32, 18)), np.float32)
    hit = None
    for j in range(len(kept) - 1, max(-1, len(kept) - 7), -1):
        if np.abs(kept[j][2] - small).mean() < 9.0:
            hit = j
            break
    if hit is None:
        kept.append([k, f, small, 0, 0.0])
    else:
        kept[hit][3] += 1
        kept[hit][4] += shots[k]["t1"] - shots[k]["t0"]
COLS, ROWS = 6, 8
per = COLS * ROWS


def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


sheets = []
for s0 in range(0, len(kept), per):
    chunk = kept[s0:s0 + per]
    im = Image.new("RGB", (COLS * (TW + 4), ((len(chunk) + COLS - 1) // COLS) * (TH + 16)), "white")
    d = ImageDraw.Draw(im)
    for n, (k, f, _, cnt, extra) in enumerate(chunk):
        x, y = (n % COLS) * (TW + 4), (n // COLS) * (TH + 16)
        im.paste(Image.fromarray(f), (x, y + 16))
        s = shots[k]
        lab = f"#{k} {mmss(s['t0'])} ({s['t1'] - s['t0']:.1f}s)" + (f" +{cnt} like it" if cnt else "")
        d.text((x + 2, y + 2), lab, fill="black")
    p = f"{outdir}/{key}_sheet{s0 // per + 1:02d}.jpg"
    im.save(p, quality=80)
    sheets.append(p)
meta = dict(key=key, video=video, duration=round(dur, 2), width=vs["width"], height=vs["height"], fps=round(fps, 3),
            audio=has_audio, n_shots=len(shots), n_kept=len(kept), shots=shots, kept=[k for k, *_ in kept], sheets=sheets)
json.dump(meta, open(f"{outdir}/{key}.json", "w"), indent=0)
print(f"{key}: {dur:.1f}s {vs['width']}x{vs['height']} {fps:.2f}fps audio={has_audio} shots={len(shots)} "
      f"thumbs={len(kept)} sheets={len(sheets)}")
