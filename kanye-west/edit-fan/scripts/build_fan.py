"""The user's concert shots ("If you're a Kanye West fan, you're not a fan of me, you're a fan of yourself"), taken out of their own video and brought to 1920x1080.
usage: python3 build_fan.py UPLOAD.mp4 WORK OUT.mp4      WORK/net.pt: the sharpening network of the cold open (sharpen_cold.py)
93 frames from frame 2294 of a 1024x576 WhatsApp copy: the only source there is. The network gives the edges (brightness only), the colours are the copy's own, with its lifted blacks put back; the faint grain hides the copy's blocks."""
import os, subprocess, sys
import cv2
import numpy as np
import torch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../edit-cold-open/scripts")); from sharpen_cold import Net, T
UP, WORK, OUT = sys.argv[1:4]; torch.set_num_threads(int(os.environ.get("THREADS", 3))); FIRST, N, W, H = 2294, 93, 1920, 1080
r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.5f" % ((FIRST - 90) / 30), "-i", UP, "-vf", "select='between(n,90,%d)',scale=in_color_matrix=bt709,format=bgr24" % (90 + N - 1), "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
X = np.frombuffer(r, np.uint8).reshape(-1, 576, 1024, 3); assert len(X) == N, len(X)
net = Net(); net.load_state_dict(torch.load(WORK + "/net.pt")); net.eval(); rng = np.random.default_rng(11); K, O = np.float32([1.0076, 1.0041, 1.0121]), np.float32([-1.97, .36, -2.04])   # master against copy, fitted on seven frames of the same film
v = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H), "-r", "30", "-i", "-", "-ss", "%.5f" % (FIRST / 30), "-t", "%.5f" % (N / 30), "-i", UP, "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-g", "15", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
Y = lambda a: a @ np.float32([.0722, .7152, .2126])
for x in X:
    x = np.clip(x.astype(np.float32) * K + O, 0, 255); big = cv2.resize(x, (W, H), interpolation=cv2.INTER_CUBIC); g = np.repeat(Y(x)[..., None], 3, 2)
    with torch.no_grad(): s = net(T(g)[None])[0].numpy().transpose(1, 2, 0) * 255
    s = Y(cv2.resize(s.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)); y = Y(big); s += cv2.GaussianBlur(y - s, (0, 0), 5)                           # the network's edges on the copy's own light
    n = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), .7) * 3.2; v.stdin.write(np.clip(big + (s - y + n)[..., None], 0, 255).round().astype(np.uint8).tobytes())
v.stdin.close(); assert v.wait() == 0; print("wrote", OUT, len(X), "frames")
