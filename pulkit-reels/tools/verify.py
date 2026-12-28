#!/usr/bin/env python3
"""Prove a finished render matches its reel: same frames, same cuts, same sound.

    python3 -I tools/verify.py REEL_FOLDER REFERENCE.mp4 [RENDER.mp4]
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

reel, ref = Path(sys.argv[1]), sys.argv[2]
ren = sys.argv[3] if len(sys.argv) > 3 else str(reel / "renders" / f"{reel.resolve().name}.mp4")
c = json.loads((reel / "shots.json").read_text())
bad = []


def out(cmd):
    return subprocess.run(cmd, capture_output=True).stdout


def pix(p):
    raw = out(["ffmpeg", "-v", "error", "-i", p, "-vf", "scale=160:120,format=gray", "-f", "rawvideo", "-"])
    return np.frombuffer(raw, np.uint8).reshape(-1, 120, 160).astype(float)


def snd(p):
    return np.frombuffer(out(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "44100", "-f", "s16le", "-"]), np.int16).astype(float)


a, b = pix(ref), pix(ren)
if not len(a) == len(b) == c["frames"]:
    bad.append(f"frames: reel {len(a)}, render {len(b)}, planned {c['frames']}")


def change(v):
    q = (v - v.mean((1, 2), keepdims=True)) / (v.std((1, 2), keepdims=True) + 1)
    return [1.0] + [float((q[i] * q[i - 1]).mean()) for i in range(1, len(v))]


# every planned cut must be a real change of picture, in the reel and in the render, on the same frame
for name, v in (("reel", a), ("render", b)):
    ch = change(v)
    for s in c["shots"]:
        f = s["from"]
        if f and f < len(v) and ch[f] > 0.8 and abs(v[f].mean() - v[f - 1].mean()) < 8:
            bad.append(f"no visible cut in the {name} at frame {f} ({s['id']})")

used = {f for s in c["shots"] for f in range(s["from"], s["to"])}
gaps = [f for f in range(c["frames"]) if f not in used]
for f in gaps:
    if b[f].mean() > 18 or a[f].mean() > 18:
        bad.append(f"frame {f} should be black in both")

x, y = snd(ren), snd(ref)
n = min(len(x), len(y))
x, y = x[:n], y[:n]
k = np.fft.irfft(np.fft.rfft(x, 2 * n) * np.conj(np.fft.rfft(y, 2 * n)))
i = int(k.argmax())
i = i if i < n else i - 2 * n
off, match = i / 44.1, float(k.max() / np.sqrt((x ** 2).sum() * (y ** 2).sum()))
if abs(off) > 5 or match < 0.95:
    bad.append(f"sound: {off:.1f} ms off, match {match:.2f}")
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", ren, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
loud = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
size = out(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate,color_transfer",
            "-of", "csv=p=0", ren]).decode().strip()
print(json.dumps({"ok": not bad, "file": ren, "video": size, "frames": len(b), "cuts_checked": len(c["shots"]) - 1,
                  "black_frames": len(gaps), "sound_offset_ms": round(off, 1), "sound_match": round(match, 3),
                  "lufs": float(loud[-1]) if loud else None, "problems": bad}))
sys.exit(1 if bad else 0)
