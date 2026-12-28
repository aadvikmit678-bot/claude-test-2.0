#!/usr/bin/env python3
"""Match every shot's light to the same shot in the reference: its average brightness and its highlights.

    python3 -I tools/tone.py REEL_FOLDER REFERENCE.mp4 [--only a02,a07] [--floor 38]

Needs work/raw (tools/cut.py first). Writes "tone": {level, gamma} into shots.json for each shot that is not relit;
then run tools/cut.py --relight-only to apply it. --floor keeps a shot from going darker than this (0-255) and highlights stay at 125 or more, so faces stay readable.
A shot with "tone_lock": true is left alone.
"""
import argparse, json, subprocess
from pathlib import Path
import numpy as np


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", "scale=120:88:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 88, 120, 3) / 255


def save(path, c):
    row = lambda v: json.dumps(v, ensure_ascii=False)
    out = []
    for k, v in c.items():
        if k == "shots": out.append('  "shots": [\n' + ",\n".join("    " + row(s) for s in v) + "\n  ]")
        elif k == "looks": out.append('  "looks": {\n' + ",\n".join(f"    {json.dumps(n)}: {row(g)}" for n, g in v.items()) + "\n  }")
        else: out.append(f"  {json.dumps(k)}: {row(v)}")
    Path(path).write_text("{\n" + ",\n".join(out) + "\n}\n")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("reel", type=Path); ap.add_argument("reference")
    ap.add_argument("--only", default=""); ap.add_argument("--floor", type=float, default=38); a = ap.parse_args()
    c = json.loads((a.reel / "shots.json").read_text()); ref = load(a.reference); W = np.array([.2126, .7152, .0722]); only = {x for x in a.only.split(",") if x}
    for s in c["shots"]:
        if s.get("relight") or s.get("tone_lock") or (only and s["id"] not in only): continue
        r = ref[s["from"]:s["to"]] @ W; mean = max(float(r.mean()), a.floor / 255); top = max(float(np.percentile(r, 97)), 125 / 255)
        v = load(a.reel / "work/raw" / f"{s['id']}.mp4")[:s["to"] - s["from"]] @ W
        look = s.get("look") or (s.get("looks") or [[0, "night"]])[0][1]; pts = c["looks"][look].get("curves", {}).get("master", [[0, 0], [1, 1]])
        film = lambda x: np.interp(x, [p[0] for p in pts], [p[1] for p in pts]); best = None
        for gamma in np.arange(0.85, 2.05, 0.05):
            for level in np.arange(0.5, 1.75, 0.05):
                o = film(np.clip(level * v ** gamma, 0, 1)); e = 1.6 * abs(o.mean() - mean) + 0.8 * abs(np.percentile(o, 97) - top) + 0.015 * abs(gamma - 1)
                if best is None or e < best[0]: best = (e, level, gamma, o.mean(), np.percentile(o, 97))
        s["tone"] = {"level": round(float(best[1]), 2), "gamma": round(float(best[2]), 2)}; s.pop("gain", None)
        print(f"{s['id']} {s['src']} reel {mean * 255:.0f}/{top * 255:.0f} -> {best[3] * 255:.0f}/{best[4] * 255:.0f} {s['tone']}")
    save(a.reel / "shots.json", c)


if __name__ == "__main__":
    main()
