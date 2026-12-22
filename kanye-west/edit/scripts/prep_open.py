"""Layers for the opening, from the raw footage to WORK/. Run once, then build_open.py.
usage: python3 prep_open.py REELS_DIR RAW_DIR WORK
REELS_DIR holds DhJdkIovDLi/ DdbFAtAqZXX/ Df2x9SEMlzt/ (video.mp4 each); RAW_DIR is kanye-src/raw."""
import glob, os, subprocess, sys
import cv2
import numpy as np
import onnxruntime as ort
REELS, RAW, W = sys.argv[1:4]
os.makedirs(W, exist_ok=True)
raw = lambda k: glob.glob("%s/%s_*" % (RAW, k))[0]
SEG = ort.InferenceSession(os.path.expanduser("~/.cache/hyperframes/background-removal/models/u2net_human_seg.onnx"), providers=["CPUExecutionProvider"])


def grab(f, t, n=1, vf=None, fps=None):
    c = ["ffmpeg", "-v", "error", "-ss", "%.4f" % t, "-i", f]
    v = ",".join(x for x in (("fps=%s" % fps) if fps else None, vf) if x)
    if v: c += ["-vf", v]
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split(",")
    r = subprocess.run(c + ["-frames:v", str(n), "-pix_fmt", "bgr24", "-f", "image2pipe", "-c:v", "bmp", "-"], capture_output=True).stdout
    out, i = [], 0
    while i < len(r):
        L = int.from_bytes(r[i + 2:i + 6], "little"); out.append(cv2.imdecode(np.frombuffer(r[i:i + L], np.uint8), 1)); i += L
    return out


def guided(I, p, r=10, e=1e-3):
    b = lambda x: cv2.boxFilter(x, -1, (2 * r + 1, 2 * r + 1))
    mi, mp = b(I), b(p); a = (b(I * p) - mi * mp) / (b(I * I) - mi * mi + e); c = mp - a * mi
    return np.clip(b(a) * I + b(c), 0, 1)


def matte(im):
    x = cv2.resize(im, (320, 320), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).astype(np.float32).transpose(2, 0, 1)[None]
    m = SEG.run(None, {SEG.get_inputs()[0].name: x})[0][0, 0]; m = (m - m.min()) / (np.ptp(m) + 1e-6)
    m = cv2.resize(m, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC)
    return guided(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, np.clip((m - .25) / .5, 0, 1))


def quad(im, q, w, h):
    M = cv2.getPerspectiveTransform(np.float32(q), np.float32([[0, 0], [w, 0], [w, h], [0, h]]))
    return cv2.warpPerspective(im, M, (w, h), flags=cv2.INTER_CUBIC)


# 1. The booth: 2002, rapping into the mic. 60 fps source, one shot. The reel's handle is painted out.
F = grab(REELS + "/Df2x9SEMlzt/video.mp4", 11.0, 36)
mic = np.zeros((1080, 1440), np.uint8)
cv2.fillPoly(mic, [np.int32([(395, 318), (470, 300), (520, 335), (520, 520), (560, 510), (598, 540), (612, 620), (598, 700), (560, 748), (520, 735), (495, 690), (480, 722), (415, 712), (408, 640), (345, 700), (320, 800), (300, 1000), (275, 1000), (300, 780), (325, 560), (345, 500), (375, 480)])], 255)
ref = None
for i, f in enumerate(F):
    b = f[955:1022, 628:812]; g = b.astype(np.int16).min(2)
    k = ((g - cv2.GaussianBlur(b, (0, 0), 14).astype(np.int16).min(2)) > 9).astype(np.uint8); k = cv2.dilate(k, np.ones((9, 9)))
    f[955:1022, 628:812] = cv2.inpaint(b, k, 5, cv2.INPAINT_TELEA)
    gr = cv2.cvtColor(f, 6)[280:760, 180:620].astype(np.float32)
    if ref is None: ref = gr
    (dx, dy), _ = cv2.phaseCorrelate(ref, gr, cv2.createHanningWindow(gr.shape[::-1], cv2.CV_32F))
    m = cv2.warpAffine(mic, np.float32([[1, 0, dx], [0, 1, dy]]), (1440, 1080)).astype(np.float32) / 255
    a = np.maximum(matte(f), cv2.GaussianBlur(m, (0, 0), 4))
    cv2.imwrite("%s/booth_%02d.png" % (W, i), f); cv2.imwrite("%s/booth_m_%02d.png" % (W, i), (a * 255).astype(np.uint8))

# 2. The jaw X-ray polaroid, "X-Ray Dec 02'", from the Through the Wire video
x = grab(raw("07"), 28.5)[0]
cv2.imwrite(W + "/xray.png", quad(x, [(652, 418), (1240, 128), (1472, 604), (884, 905)], 1296, 1040))
cv2.imwrite(W + "/xray_pol.png", quad(x, [(580, 378), (1254, 76), (1600, 738), (905, 1085)], 760, 760))

# 3. The hospital polaroid
h = grab(raw("06"), 527.6)[0]; cv2.imwrite(W + "/hospital.png", h)

# 4. Jay-Z, and the 2005 Grammys (crop leaves the Recording Academy line out)
for i, f in enumerate(grab(raw("06"), 451.95, 40, fps=30)): cv2.imwrite("%s/jay_%02d.jpg" % (W, i), f[0:560, 150:1146], [1, 96])
for i, f in enumerate(grab(raw("01"), 1323.70, 30, fps=30)): cv2.imwrite("%s/gram_%02d.jpg" % (W, i), f[20:850, 190:1666], [1, 96])

# 5. The Yeezy spiral
for i, f in enumerate(grab(raw("10"), 109.25, 100, fps=30)): cv2.imwrite("%s/spiral_%03d.jpg" % (W, i), f, [1, 95])
print("ok", len(F), sorted({os.path.basename(p).split("_")[0] for p in glob.glob(W + "/*")}))
