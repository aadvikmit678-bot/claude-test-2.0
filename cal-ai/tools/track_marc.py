"""Track Marc Andreessen's head through the hook shot (assets/clips/andre.mp4, frames 0-36) so the name box
can follow him (the team's note: "motion tracked to his head").

Usage (from cal-ai/):  python3 -I tools/track_marc.py
Writes tools/data/marc_track.json: one entry per frame, the head box (x, y, w, h) in the clip's 1920x1080
pixels, smoothed. The first box is set by hand on frame 0; each next frame is found by template matching
in a window around the last position, with the template refreshed every frame (blended, so it does not drift).
"""
import json, os

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIP = os.path.join(HERE, "assets", "clips", "andre.mp4")
OUT = os.path.join(HERE, "tools", "data", "marc_track.json")
N = 37                           # 1.2 s at 30 fps: past the end of the hook shot (0.90 s)
BOX0 = (1318, 430, 178, 208)     # frame 0: his head, by hand (x, y, w, h)
SEARCH = 48                      # px the head may move between two frames


def main():
    cap = cv2.VideoCapture(CLIP)
    frames = []
    for _ in range(N):
        ok, im = cap.read()
        if not ok:
            break
        frames.append(cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (3, 3), 0))
    x, y, w, h = BOX0
    tpl = frames[0][y:y + h, x:x + w].astype(np.float32)
    boxes = [(x, y)]
    for f in frames[1:]:
        x0, y0 = max(0, x - SEARCH), max(0, y - SEARCH)
        win = f[y0:y + h + SEARCH, x0:x + w + SEARCH].astype(np.float32)
        res = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED)
        _, score, _, (mx, my) = cv2.minMaxLoc(res)
        x, y = x0 + mx, y0 + my
        boxes.append((x, y))
        tpl = 0.6 * tpl + 0.4 * f[y:y + h, x:x + w].astype(np.float32)
        print(f"frame {len(boxes) - 1:2d}  x {x:4d}  y {y:4d}  score {score:.3f}")
    # smooth (centred 5-frame mean, ends held) so the box glides with him instead of jittering
    xs = np.array([b[0] for b in boxes], float)
    ys = np.array([b[1] for b in boxes], float)
    k = 2
    pad = lambda a: np.concatenate([[a[0]] * k, a, [a[-1]] * k])
    xs_s = np.convolve(pad(xs), np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
    ys_s = np.convolve(pad(ys), np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
    track = [{"f": i, "x": round(float(a), 1), "y": round(float(b), 1), "w": w, "h": h} for i, (a, b) in enumerate(zip(xs_s, ys_s))]
    json.dump(track, open(OUT, "w"), indent=0)
    print("wrote", OUT, len(track), "frames")


if __name__ == "__main__":
    main()
