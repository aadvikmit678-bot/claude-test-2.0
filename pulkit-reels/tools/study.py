#!/usr/bin/env python3
"""Study a reel frame by frame before remaking it. One command per link.

    python3 -I tools/study.py https://www.instagram.com/reel/CODE/ [--work DIR]

Downloads the reel for private study (never commit it), then writes into DIR/CODE:
  source.mp4, source.info.json   the reel and its post text
  sheet_1.jpg ...                every frame, labelled with its number and time (every 2nd-4th frame on long reels)
  audio.wav, transcript.txt      the sound, and any words sung or spoken
  study.json                     size, fps, every cut, black gaps, flashes, music hits, each cut against the nearest hit
"""
import argparse, json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, **kw)


def onsets(path):
    w = wave.open(str(path)); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).mean(axis=1) / 32768
    hop, win = 220, 1024
    fr = np.lib.stride_tricks.sliding_window_view(np.pad(x, (win // 2, win // 2)), win)[::hop] * np.hanning(win)
    spec = np.abs(np.fft.rfft(fr, axis=1)); f = np.fft.rfftfreq(win, 1 / sr); t = np.arange(len(spec)) * hop / sr
    def peaks(lo, hi, th):
        b = np.log1p(200 * spec[:, (f >= lo) & (f < hi)])
        d = np.maximum(0, np.diff(b, axis=0, prepend=b[:1])).sum(axis=1); d /= d.max() + 1e-9
        out = []
        for i in range(2, len(d) - 2):
            if d[i] > th and d[i] >= d[i - 2:i + 3].max() and (not out or t[i] - out[-1] > 0.06):
                out.append(float(t[i]))
        return out
    low, full = peaks(20, 160, 0.25), peaks(20, 14000, 0.28)
    d = np.log1p(200 * spec).sum(axis=1); d = np.maximum(0, np.diff(d, prepend=d[:1])); d -= d.mean()
    ac = np.correlate(d, d, "full")[len(d) - 1:]; lag = np.arange(len(ac)) * hop / sr
    ok = (lag > 0.3) & (lag < 1.0)
    bpm = 60 / lag[ok][ac[ok].argmax()] if ok.any() and ac[0] > 0 else None
    return len(x) / sr, [round(v, 3) for v in low], [round(v, 3) for v in full], bpm and round(float(bpm), 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("url")
    ap.add_argument("--work", default=str(Path(__file__).resolve().parent.parent / "work")); a = ap.parse_args()
    code = re.search(r"/(?:reel|reels|p|tv)/([\w-]+)", a.url); code = code.group(1) if code else re.sub(r"\W+", "-", a.url)[-20:]
    D = Path(a.work) / code; D.mkdir(parents=True, exist_ok=True); src = D / "source.mp4"
    if not src.exists():
        r = run(["yt-dlp", "--no-playlist", "--no-warnings", "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b", "--merge-output-format", "mp4",
                 "-o", str(D / "source.%(ext)s"), "--write-info-json", a.url.split("?")[0]], text=True, timeout=150)
        if not src.exists():
            sys.exit("Could not download it: " + (r.stderr or r.stdout)[-500:])
    info = json.loads((D / "source.info.json").read_text()) if (D / "source.info.json").exists() else {}
    st = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,avg_frame_rate,duration,color_transfer", "-of", "json", str(src)], text=True).stdout)["streams"]
    v = next(s for s in st if s["codec_type"] == "video"); n_, d_ = map(int, v["avg_frame_rate"].split("/")); fps = n_ / d_
    talk = None
    if any(s["codec_type"] == "audio" for s in st):
        run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ar", "44100", "-ac", "2", str(D / "audio.wav")])
        talk = subprocess.Popen(["whisper", str(D / "audio.wav"), "--model", "small.en", "--language", "en", "--output_format", "txt",
                                 "--output_dir", str(D), "--fp16", "False"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    W = 240 if v["width"] >= v["height"] else 150; H = round(W * v["height"] / v["width"] / 2) * 2
    raw = run(["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"scale={W}:{H}", "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); n = len(fr)
    g = fr.astype(np.int16); luma = fr.mean(axis=(1, 2, 3))
    diff = np.array([0.0] + [float(np.abs(g[i] - g[i - 1]).mean()) for i in range(1, n)])
    z = fr.mean(axis=3); z = (z - z.mean(axis=(1, 2), keepdims=True)) / (z.std(axis=(1, 2), keepdims=True) + 1e-6)
    same = np.array([1.0] + [float((z[i] * z[i - 1]).mean()) for i in range(1, n)])      # 1 = the same picture, whatever its brightness
    cuts = []
    for i in range(1, n):
        near = [same[j] for j in range(max(1, i - 2), min(n, i + 3)) if j != i]
        around = np.concatenate([diff[max(1, i - 4):i], diff[i + 1:i + 5]]); base = np.median(around) if len(around) else 0
        if (diff[i] > 6 and diff[i] > 2.2 * base + 3) or (diff[i] > 4 and same[i] < 0.5 and same[i] < min(near, default=1) - 0.08):
            cuts.append({"frame": i, "t": round(i / fps, 3), "change": round(float(diff[i]), 1), "luma": [round(float(luma[i - 1]), 1), round(float(luma[i]), 1)]})
    black = [i for i in range(n) if luma[i] < 3]; white = [i for i in range(n) if luma[i] > 235]
    def spans(ix):
        out = []
        for i in ix:
            if out and i == out[-1][1] + 1: out[-1][1] = i
            else: out.append([i, i])
        return out
    step = 1 if n <= 400 else 2 if n <= 900 else 3 if n <= 1500 else 4
    cols = 10 if W == 240 else 16; rows = 9 if W == 240 else 6; font = ImageFont.truetype(FONT, 13 if W == 240 else 11)
    marks = {c["frame"] for c in cuts}; idx = list(range(0, n, step))
    for p in range(0, len(idx), cols * rows):
        im = Image.new("RGB", (cols * (W + 3), rows * (H + 3)), "white")
        for k, i in enumerate(idx[p:p + cols * rows]):
            t = Image.fromarray(fr[i]); d = ImageDraw.Draw(t); lab = f"{i} {i / fps:.2f}"
            d.rectangle([0, 0, 8 * len(lab) + 4, 15], fill="red" if any(j in marks for j in range(i, i + step)) else "black"); d.text((2, 1), lab, fill="white", font=font)
            im.paste(t, ((k % cols) * (W + 3), (k // cols) * (H + 3)))
        im.save(D / f"sheet_{p // (cols * rows) + 1}.jpg", quality=80)
    res = {"code": code, "by": info.get("channel"), "post": info.get("description"), "size": [v["width"], v["height"]], "fps": round(fps, 3), "frames": n, "seconds": round(n / fps, 3),
           "colour": v.get("color_transfer"), "cuts": cuts, "black": spans(black), "white": spans(white), "sheets": -(-len(idx) // (cols * rows)), "every": step}
    if talk:
        dur, low, full, bpm = onsets(D / "audio.wav"); hits = sorted(set(low + full))
        res.update(audio_seconds=round(dur, 3), bpm_guess=bpm, bass_hits=low, hits=full)
        for c in cuts:
            if hits: c["nearest_hit"] = min(hits, key=lambda h: abs(h - c["t"])); c["off_frames"] = round((c["nearest_hit"] - c["t"]) * fps, 1)
        talk.wait(); res["words"] = (D / "audio.txt").read_text().strip() if (D / "audio.txt").exists() else ""
        if (D / "audio.txt").exists(): (D / "audio.txt").rename(D / "transcript.txt")
    (D / "study.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps({k: res[k] for k in res if k not in ("cuts", "hits", "bass_hits")}, ensure_ascii=False))
    for c in cuts: print(c)


if __name__ == "__main__":
    main()
