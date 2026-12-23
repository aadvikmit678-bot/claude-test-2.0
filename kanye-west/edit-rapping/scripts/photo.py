"""The photo of "From Rapping": Kanye West at his 2026 stadium show, hand to his ear, from reel 16 of the Drive folder (0:05.40-0:06.35).
usage: python3 photo.py RAW_DIR OUT.png
The reel lays heavy grain on the shot. Eleven frames are bent onto one along the optical flow and averaged, which takes the grain off and leaves him: a clean 1920x1080 picture on real black, he on the right, the words' side empty."""
import glob, subprocess, sys
import cv2
import numpy as np
r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "5.40", "-t", "0.95", "-i", glob.glob(sys.argv[1] + "/16_*")[0], "-vf", "format=bgr24", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
X = np.frombuffer(r, np.uint8).reshape(-1, 1080, 1440, 3); R, K, Z, FACE, AT = 12, 5, 1.28, (445, 500), (1196, 430)          # the frame, how many on each side, how much larger, his face in the shot and in ours
g = [cv2.GaussianBlur(cv2.cvtColor(x, 6), (0, 0), 3) for x in X]; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); yy, xx = np.mgrid[:1080, :1440].astype(np.float32)
ref = X[R].astype(np.float32); base = cv2.GaussianBlur(ref, (0, 0), 2.2); acc, ws = np.zeros_like(ref), np.zeros(ref.shape[:2], np.float32)
for j in range(R - K, min(len(X), R + K + 1)):
    f = cv2.GaussianBlur(dis.calc(g[R], g[j], None), (0, 0), 4) if j != R else np.zeros((1080, 1440, 2), np.float32)
    w = cv2.remap(X[j].astype(np.float32), xx + f[..., 0], yy + f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); d = np.abs(cv2.GaussianBlur(w, (0, 0), 2.2) - base).mean(2); q = np.exp(-(d / 14) ** 2) + 1e-3; acc += w * q[..., None]; ws += q
x = (acc / ws[..., None]).mean(2); x = np.clip((x - 7) * 1.03, 0, 255); x = cv2.warpAffine(x, np.float32([[Z, 0, AT[0] - FACE[0] * Z], [0, Z, AT[1] - FACE[1] * Z]]), (1920, 1080), flags=cv2.INTER_LANCZOS4)
x += (x - cv2.GaussianBlur(x, (0, 0), 1.8)) * .5; cv2.imwrite(sys.argv[2], np.clip(x, 0, 255).round().astype(np.uint8)); print("wrote", sys.argv[2])
