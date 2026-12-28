#!/usr/bin/env python3
"""Measure a finished remake against its reference: cuts, length, music sync, frozen frames.

    python3 tools/verify_reel.py 5-rules
"""
import json, os, subprocess, sys
import numpy as np
import build_reel as B


def gray(p, w=90, h=160):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"scale={w}:{h}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h, w).astype(float)


def sound(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.float32)


def main(slug):
    D = os.path.join(B.HERE, slug)
    P = json.load(open(os.path.join(D, "plan.json")))
    mine, ref = os.path.join(D, "renders", P["file"]), os.path.join(D, ".cache", "ref.mp4")
    a = gray(mine)
    d = np.abs(np.diff(a, axis=0)).mean((1, 2))
    want = P["cuts"][1:-1]
    around = lambda c: max(range(max(c - 3, 1), min(c + 4, len(a))), key=lambda f: d[f - 1])
    ok = [len(a) == P["cuts"][-1], [around(c) for c in want] == want, not (d < 0.02).any()]
    print(f"frames {len(a)} (plan {P['cuts'][-1]}); cuts land on {[around(c) for c in want]} (plan {want}); frozen frames {int((d < 0.02).sum())}")
    if os.path.exists(ref):
        x, y = sound(mine), sound(ref)
        n = min(len(x), len(y))
        c = np.fft.irfft(np.fft.rfft(x[:n], 2 * n) * np.conj(np.fft.rfft(y[:n], 2 * n)))
        k = int(np.argmax(c))
        k -= 2 * n if k > n else 0
        r = np.corrcoef(x[max(k, 0):n + min(k, 0)], y[max(-k, 0):n - max(k, 0)])[0, 1]
        ok.append(abs(k) < 160 and r > 0.95)
        print(f"music against the reference: {k / 16000:+.4f} s, correlation {r:.4f}")
    print("all good" if all(ok) else "CHECK THE LINES ABOVE")
    return 0 if all(ok) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
