#!/usr/bin/env python3
"""Cut Pulkit's shots for one reel from the camera originals. Plain footage only.

    python3 -I tools/cut.py REEL_FOLDER ORIGINALS [--only s03,s06] [--tone-only]

Reads REEL_FOLDER/shots.json. For each shot:
  1. cut   work/raw/ID.mp4      the reel's own size and fps, Rec.709, silent, a few spare frames at the end
  2. tone  assets/clips/ID.mp4  the same picture with its "tone" {level, gamma}: brightness and contrast, nothing else
           (tools/tone.py works the numbers out from the reel, or set them by hand). This is what index.html plays.

A shot's keys: id, from, to (frames of the finished video, "to" not included), src, in (second in the source),
step (1 plays every source frame, 2 every second one), cx and cy (centre of the crop, 0 to 1), zoom (1 = as wide as possible).
Never cut a person out, relight, mirror or repaint a shot: the user wants normal B-roll.
"""
import argparse, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SPARE = 6
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "12", "-g", "12", "-color_range", "tv", "-colorspace", "bt709",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart"]


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    return json.loads(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                          "stream=color_transfer,nb_read_packets", "-of", "json", str(path)]).stdout)["streams"][0]


def cut(shot, cfg, src_dir, reel):
    src = src_dir / f"{shot['src']}.mp4"
    if not src.exists():
        return f"{shot['id']}: {src} is missing (fetch it with pulkit-broll/tools/fetch.cjs --original)"
    w, h = cfg["size"]; n = shot["to"] - shot["from"] + SPARE; step = shot.get("step", 1); chain = []
    if probe(src).get("color_transfer") == "arib-std-b67":          # iPhone HDR, brought to Rec.709 as in pulkit-broll
        chain.append("colorspace=all=bt709:iall=bt2020:itrc=bt709:fast=1")
    if step > 1:
        chain.append(f"select='not(mod(n\\,{step}))'")
    cw = f"(min(iw\\,ih*{w}/{h})/{shot.get('zoom', 1)})"; ch = f"({cw}*{h}/{w})"
    chain += [f"setpts=N/{cfg['fps']}/TB",
              f"crop='{cw}':'{ch}':'min(max(iw*{shot.get('cx', .5)}-{cw}/2\\,0)\\,iw-{cw})':'min(max(ih*{shot.get('cy', .5)}-{ch}/2\\,0)\\,ih-{ch})'",
              f"scale={w}:{h}:flags=lanczos", "format=yuv420p"]
    dst = reel / "work" / "raw" / f"{shot['id']}.mp4"
    r = sh(["ffmpeg", "-v", "error", "-y", "-ss", str(shot["in"]), "-i", str(src), "-an", "-vf", ",".join(chain),
            "-r", str(cfg["fps"]), "-frames:v", str(n), *ENC, str(dst)])
    if r.returncode:
        return f"{shot['id']}: {r.stderr.strip()[:300]}"
    got = int(probe(dst)["nb_read_packets"])
    return None if got >= n - SPARE else f"{shot['id']}: only {got} frames, needs {n - SPARE}"


def tone(shot, reel):
    t = shot.get("tone") or {"level": 1, "gamma": 1}
    curve = f"clip({t['level']}*pow(val/maxval,{t['gamma']})*maxval,0,maxval)"
    # worked out in 16 bits and dithered on the way back, or dark coats and car seats break into patches
    vf = f"format=gbrp16le,lutrgb=r='{curve}':g='{curve}':b='{curve}',scale=out_color_matrix=bt709:out_range=tv:sws_dither=ed,format=yuv420p"
    r = sh(["ffmpeg", "-v", "error", "-y", "-i", str(reel / "work/raw" / f"{shot['id']}.mp4"), "-vf", vf, *ENC,
            str(reel / "assets/clips" / f"{shot['id']}.mp4")])
    return f"{shot['id']}: {r.stderr.strip()[:300]}" if r.returncode else None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("reel", type=Path); ap.add_argument("originals", type=Path)
    ap.add_argument("--only", default=""); ap.add_argument("--tone-only", action="store_true"); a = ap.parse_args()
    reel = a.reel.resolve(); cfg = json.loads((reel / "shots.json").read_text()); only = {x for x in a.only.split(",") if x}
    shots = [s for s in cfg["shots"] if not only or s["id"] in only]; bad = []
    for d in ("work/raw", "assets/clips"):
        (reel / d).mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        if not a.tone_only:
            bad += [p for p in ex.map(lambda s: cut(s, cfg, a.originals, reel), shots) if p]
        good = [s for s in shots if not any(b.startswith(s["id"] + ":") for b in bad)]
        bad += [p for p in ex.map(lambda s: tone(s, reel), good) if p]
    print(json.dumps({"ok": not bad, "shots": len(shots), "problems": bad}))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
