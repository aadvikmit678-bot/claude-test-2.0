"""Turns a wide shot of your own (a crowd, a stage, a skyline, a factory hall) into the kind of ground the film has behind its cards: black and white, out of focus, only a faint picture in a dark plate that is lit in the middle and almost black in the corners, in slow motion, looping.
usage: python3 make_ground.py VIDEO START_SECOND OUT.mp4 [frames, 17] [strength, 1.0] [speed, .155]
Pick a shot with one clear light and many small shapes, without a face to look at, and without a cut in those frames. It must stay a ground: if you notice it before the card, go down with the strength."""
import subprocess, sys
import cv2
import numpy as np
import fx
from fx import DX, DY, H, W, blur, luma

LIT = np.interp(np.hypot(DX / 960, DY / 540), [0, .55, .65, .75, .85, .95, 1.05, 1.15, 1.25, 1.35, 1.5], [38, 36.5, 35, 32.5, 29.5, 25.5, 20.5, 15.5, 11.5, 9, 8]).astype(np.float32)      # the plate: grey 38 of 255 in the middle, 8 in the corners


def faint(x):
    """What of a frame is left: small shapes by their own contrast, big lights only as a glow. A lamp's hard outline would draw the eye, so it goes."""
    l = luma(x); q = np.log(cv2.GaussianBlur(l, (0, 0), 2.6) + 16); a = q - blur(q, 34.); lamp = cv2.dilate((blur(l, 6.) > 176).astype(np.float32), np.ones((35, 35), np.uint8)); a = a * (1 - cv2.GaussianBlur(lamp, (0, 0), 20)); b = blur(l, 110.)
    n = lambda v, k: (v - v.mean()) / (v.std() + k); return np.clip(.66 * n(a, .02) + .40 * n(b, 6), -1.4, 2.2)


def noise(i): g = cv2.GaussianBlur(np.random.default_rng(900 + i).normal(0, 1, (H, W)).astype(np.float32), (0, 0), .85); return g / g.std()


if __name__ == "__main__":
    v, t, out = sys.argv[1:4]; n, k, speed = (type(d)(a) for a, d in zip(sys.argv[4:] + ["17", "1.0", ".155"][len(sys.argv) - 4:], (17, 1., .155)))
    c = fx.Clip(v, float(t)); n = min(n, c.n); F = [faint(cv2.resize(fx.window(c(i), W, H), (W, H), interpolation=cv2.INTER_AREA)) for i in range(n)]; half = int((n - 1) / speed); N = 2 * half
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H), "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p", "-c:v", "libx264", "-crf", "21", "-g", "10", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for g in range(N):                                                                    # there and back, so that it loops; the grain runs on
        s = (g if g <= half else N - g) * speed; i = min(int(s), n - 2); q = F[i] + (F[i + 1] - F[i]) * (s - i); l = LIT * (1 + .46 * k * q); x = np.clip(l + noise(g) * (1.0 + l * .045), 0, 255)[..., None] * np.float32([1.01, 1., .99]); p.stdin.write(np.clip(x + .5, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print("%s: %d frames, loops" % (out, N))
