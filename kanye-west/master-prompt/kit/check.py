"""Looks a finished video over, and lays it beside a reference.
    python3 check.py VIDEO                                   length, pace, black or frozen frames, loudness, and a sheet of every half second (VIDEO.sheet.jpg)
    python3 check.py VIDEO REFERENCE                         the same for both, side by side: is ours as fast, as long, as loud?
    python3 check.py strip OUT.jpg VIDEO 120-150 [REFERENCE 96-120] [--cols 8]          consecutive frames, the reference above, ours below: the only way to see whether a move is right"""
import os, re, subprocess, sys
import cv2
import numpy as np


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration", "-of", "default=nw=1", p], capture_output=True, text=True).stdout; g = lambda k: re.search(k + r"=(\S+)", r).group(1); a, b = g("r_frame_rate").split("/"); return int(g("width")), int(g("height")), float(a) / float(b), float(g("duration"))


def frames(p, w, h, vf=""): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", vf + "scale=%d:%d:flags=area,format=bgr24" % (w, h), "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, h, w, 3)


def look(p, sheet=True):
    w, h, fps, dur = probe(p); x = frames(p, 160, round(160 * h / w)).astype(np.float32); g = x.mean(3); d = np.abs(g[1:] - g[:-1]).mean((1, 2)); med = lambda i: np.median(d[max(0, i - 6):i + 7]); cut = [i + 1 for i in range(len(d)) if d[i] > 14 and d[i] > 2.2 * med(i)]; gaps = np.diff([0] + cut + [len(g)]) / fps; runs, r = [], 0
    for i in range(len(d) + 1):
        if i < len(d) and d[i] < .05: r += 1
        else:
            if r >= 12: runs.append("%.2f-%.2f" % ((i - r) / fps, i / fps))
            r = 0
    black = [i for i in range(len(g)) if g[i].max() < 24]; same = max((sum(1 for _ in q) for q in [[v for v in gaps if abs(v - u) < .5 / fps] for u in set(gaps.round(3))]), default=0)
    a = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary")[-1]; v = lambda k: (re.search(k + r":\s+(-?[\d.]+|-inf)", a) or [0, "none"])[1]
    print("\n%s\n  %dx%d, %.3f fps, %.2f s, %d frames" % (p, w, h, fps, dur, len(g))); print("  hard changes: %d, one every %.2f s; longest stretch without one %.2f s at %.2f s; lengths that repeat: %d of %d" % (len(cut), dur / max(len(cut), 1), gaps.max(), ([0] + cut)[int(gaps.argmax())] / fps, same, len(gaps)))
    print("  black frames: %s" % (", ".join("%.2f" % (i / fps) for i in black[:20]) or "none") + (" ... %d in all" % len(black) if len(black) > 20 else "")); print("  frozen for 12 frames or more: %s" % (", ".join(runs) or "none")); print("  sound: %s LUFS, peak %s dBFS   (aim: -14 LUFS, peak under -1)" % (v("I"), v("Peak")))
    if sheet:
        n = max(int(dur * 2), 1); W = 320; H = round(W * h / w); y = frames(p, W, H, "fps=2,"); T = [cv2.putText(q.copy(), "%.1f" % (i / 2), (5, 16), 0, .5, (0, 255, 0), 1, cv2.LINE_AA) for i, q in enumerate(y[:n])]; c = 8
        while len(T) % c: T.append(T[0] * 0)
        cv2.imwrite(p + ".sheet.jpg", np.vstack([np.hstack(T[i:i + c]) for i in range(0, len(T), c)]), [1, 85]); print("  sheet:", p + ".sheet.jpg")


def strip(out, *a):
    cols = int(a[a.index("--cols") + 1]) if "--cols" in a else 8; a = [v for i, v in enumerate(a) if v != "--cols" and (i == 0 or a[i - 1] != "--cols")]; S = []
    for p, r in list(zip(a[::2], a[1::2]))[::-1]:
        n0, n1 = (int(v) for v in r.split("-")); w, h, fps, _ = probe(p); W = 2240 // cols; H = round(W * h / w); x = frames(p, W, H, "select=between(n\\,%d\\,%d),setpts=N/TB/%g," % (n0, n1, fps)); T = [cv2.putText(q.copy(), "%s %d" % (os.path.basename(p)[:12], n0 + i), (4, 15), 0, .42, (0, 255, 0), 1, cv2.LINE_AA) for i, q in enumerate(x)]
        while len(T) % cols: T.append(T[0] * 0)
        S.append(np.vstack([np.hstack(T[i:i + cols]) for i in range(0, len(T), cols)])); S.append(np.full((8, S[-1].shape[1], 3), (0, 0, 120), np.uint8))
    cv2.imwrite(out, np.vstack(S[:-1]), [1, 88]); print(out)


if __name__ == "__main__":
    if sys.argv[1] == "strip": strip(*sys.argv[2:])
    else: [look(p) for p in sys.argv[1:3]]
