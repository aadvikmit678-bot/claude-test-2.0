"""Finds the good pictures in long footage: goes through every video, looks for large, sharp, well lit faces, and lays the best on one sheet with their times.
usage: python3 pick_frames.py OUT_FOLDER VIDEO_OR_FOLDER... [--every S] [--top 48] [--gap 6]
Writes OUT_FOLDER/best.jpg (look at it before you choose), best.tsv (file, time, score, and where the face is, ready for Face(...) in scenes.py) and the frames at full size.
It looks at key frames only: they are the cleanest pictures in a video, one every two to five seconds, and hours of footage take minutes. For a short clip use --every 0.2: a frame every .2 seconds.
The score is how fine the detail in the face is, times how much of the frame it fills, less for faces that are too dark, burnt out or cut off. It finds faces that look at the camera; it cannot judge an expression, a logo or a caption: that is for your eyes.
Needs OpenCV 4 (pip install "opencv-python<5"): version 5 no longer brings the face finder."""
import argparse, glob, os, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
import cv2
import numpy as np

EXT = (".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi")


def ask(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "default=nw=1", path], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout
    v = dict(l.split("=", 1) for l in r.split() if "=" in l); return int(v.get("width", 0)), int(v.get("height", 0)), float(v.get("duration", 0) or 0)


def scan(job):
    path, w, h, every, a, b = job; cv2.setNumThreads(1); face, eye = (cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_%s.xml" % n) for n in ("frontalface_default", "eye")); out = []
    k = min(1280 / w, 1.); tw, th = int(w * k) // 2 * 2, int(h * k) // 2 * 2; pick = [] if every else ["-skip_frame", "nokey"]; f = ("fps=1/%g," % every if every else "") + "scale=%d:%d:flags=area,showinfo,format=bgr24" % (tw, th); X = []
    with tempfile.TemporaryFile() as log:
        p = subprocess.Popen(["ffmpeg", "-hide_banner", "-nostats", "-threads", "1", *pick, "-ss", str(a), "-t", str(b - a), "-i", path, "-an", "-vf", f, "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=log)
        while True:
            r = p.stdout.read(tw * th * 3)
            if len(r) < tw * th * 3: break
            x = np.frombuffer(r, np.uint8).reshape(th, tw, 3); g = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY); s = cv2.resize(g, (tw // 2, th // 2), interpolation=cv2.INTER_AREA)
            X.append((g, cv2.resize(x, (64, 36), interpolation=cv2.INTER_AREA), face.detectMultiScale(s, 1.1, 6, minSize=(th // 9, th // 9))) if s.std() > 12 else None)
            if X[-1] is not None and not len(X[-1][2]): X[-1] = None
        p.wait(); log.seek(0); T = [float(v) for v in re.findall(r"pts_time:\s*(-?[\d.]+)", log.read().decode("utf-8", "replace"))]
    for t, q in zip(T, X):
        if q is None: continue
        g, small, F = q
        for u, v, U, V in F:
            u, v, U, V = u * 2, v * 2, U * 2, V * 2; f = cv2.resize(g[v:v + V, u:u + U], (200, 200), interpolation=cv2.INTER_AREA if U > 200 else cv2.INTER_LINEAR); m = f[30:170, 30:170].astype(np.float32); e = len(eye.detectMultiScale(f[20:120], 1.1, 4))
            fine = (cv2.GaussianBlur(m, (0, 0), 1.) - cv2.GaussianBlur(m, (0, 0), 2.2)).std() / (m.std() + 12) * 100; share = V / th
            score = fine * min(share / .35, 1.6) * np.interp(m.mean(), [25, 60, 165, 215], [.35, 1, 1, .4]) * (1 if e else .5) * (.6 if v < th * .02 or u < tw * .02 or u + U > tw * .98 else 1)
            out.append((float(score), path, round(a + t, 2), (u + U / 2) / tw, (v + V * .52) / th, V * 1.12 / th, small))
    return out


if __name__ == "__main__":
    if not hasattr(cv2, "CascadeClassifier"): sys.exit('This tool needs OpenCV 4:  pip install "opencv-python<5"   (the rest of the kit runs on 4 and 5)')
    a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("src", nargs="+"); a.add_argument("--every", type=float, default=0.); a.add_argument("--top", type=int, default=48); a.add_argument("--gap", type=float, default=6.); a = a.parse_args(); os.makedirs(a.out, exist_ok=True)
    V = [f for s in a.src for f in (sorted(q for q in glob.glob(os.path.join(glob.escape(s), "**", "*"), recursive=True) if q.lower().endswith(EXT)) if os.path.isdir(s) else [s])]; J = []
    for f in V: w, h, d = ask(f); J += [(f, w, h, a.every, t, min(t + 300, d)) for t in range(0, int(d) + 1, 300) if w and d - t > .2]
    R = []
    with ProcessPoolExecutor(max(min(os.cpu_count() or 2, 6), 1)) as p:
        for i, q in enumerate(as_completed([p.submit(scan, j) for j in J])): R += q.result(); print("\r%d of %d parts" % (i + 1, len(J)), end="", flush=True)
    R.sort(key=lambda r: -r[0]); B = []
    for r in R:                                                                           # not the same moment, not the same picture twice
        if any(q[1] == r[1] and abs(q[2] - r[2]) < a.gap for q in B) or any(np.abs(q[6].astype(int) - r[6]).mean() < 9 for q in B): continue
        B.append(r)
        if len(B) == a.top: break
    T = []
    with open(a.out + "/best.tsv", "w", encoding="utf-8") as o:
        o.write("number\tfile\ttime\tscore\tface x\tface y\tface height\n")
        for i, (s, f, t, x, y, h, _) in enumerate(B):
            n = "%s/%02d.png" % (a.out, i + 1); subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(max(t - .01, 0)), "-i", f, "-frames:v", "1", n], check=True, stdin=subprocess.DEVNULL); o.write("%d\t%s\t%.2f\t%.1f\t%.3f\t%.3f\t%.3f\n" % (i + 1, f, t, s, x, y, h)); q = cv2.imread(n); k = min(384 / q.shape[1], 216 / q.shape[0]); q = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
            c = np.full((240, 388, 3), 24, np.uint8); c[:q.shape[0], :q.shape[1]] = q; cv2.putText(c, "%d  %s  %d:%05.2f  %.0f" % (i + 1, os.path.basename(f)[:26], t // 60, t % 60, s), (4, 234), 0, .42, (80, 255, 80), 1, cv2.LINE_AA); T.append(c)
    while T and len(T) % 6: T.append(np.zeros_like(T[0]))
    if T: cv2.imwrite(a.out + "/best.jpg", np.vstack([np.hstack(T[i:i + 6]) for i in range(0, len(T), 6)]), [1, 88])
    print("\n%d videos, %d faces, %d kept -> %s" % (len(V), len(R), len(B), a.out + "/best.jpg"))
