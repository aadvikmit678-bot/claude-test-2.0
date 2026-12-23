"""The background of "From Rapping", v7: Kanye West at his stadium show, hand to his ear, from reel 16 of the Drive folder (0:05.40-0:06.35).
usage: python3 prep_photo.py RAW_DIR WORK      writes WORK/kanye2026.png, 1440x1080
The reel lays heavy grain on the shot. Eleven frames are bent onto one along the optical flow and averaged, which takes the grain off and leaves a clean, sharp photo on real black."""
import glob, subprocess, sys
import cv2
import numpy as np
r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "5.40", "-t", "0.95", "-i", glob.glob(sys.argv[1] + "/16_*")[0], "-vf", "format=bgr24", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
X = np.frombuffer(r, np.uint8).reshape(-1, 1080, 1440, 3); R, K = 12, 5                                                             # the frame, how many on each side
g = [cv2.GaussianBlur(cv2.cvtColor(x, 6), (0, 0), 3) for x in X]; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); yy, xx = np.mgrid[:1080, :1440].astype(np.float32)
ref = X[R].astype(np.float32); base = cv2.GaussianBlur(ref, (0, 0), 2.2); acc, ws = np.zeros_like(ref), np.zeros(ref.shape[:2], np.float32)
for j in range(R - K, min(len(X), R + K + 1)):
    f = cv2.GaussianBlur(dis.calc(g[R], g[j], None), (0, 0), 4) if j != R else np.zeros((1080, 1440, 2), np.float32)
    w = cv2.remap(X[j].astype(np.float32), xx + f[..., 0], yy + f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); d = np.abs(cv2.GaussianBlur(w, (0, 0), 2.2) - base).mean(2); q = np.exp(-(d / 14) ** 2) + 1e-3; acc += w * q[..., None]; ws += q
cv2.imwrite(sys.argv[2] + "/kanye2026.png", np.clip(acc / ws[..., None], 0, 255).round().astype(np.uint8)); print("wrote kanye2026.png")
