"""Footage of "Back in 2002, this college dropout walks into Roc-A-Fella": the cards, and the two moving shots with a matte of him, so that the big word can stand behind him.
usage: python3 prep_2002.py WORK [still|shots|mattes ...]       raw files in kanye-src/raw; the matte net is HyperFrames' own (background removal, u2net_human_seg)
Writes WORK/st/<name>.png (cards), WORK/a, WORK/b (frames), WORK/am, WORK/bm (mattes 0-255), all in the pictures' own pixels."""
import glob, os, subprocess, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + "/../../../kanye-src/raw/"; WORK = sys.argv[1]; DO = set(sys.argv[2:]) or {"still", "shots", "mattes"}; os.makedirs(WORK + "/st", exist_ok=True)
path = lambda k: glob.glob(SRC + k + "*")[0]
# cards: file, time, the window in the picture (x0, y0, x1, y1 as shares), all from his first years in New York and Chicago
CARD = {"ML": ("14", 9.4, .30, .16, .74, .84), "TR": ("06", 439.2, .10, .02, .92, 1.), "BL": ("07", 160.0, .10, .06, .86, .90), "TC": ("06", 519.0, .17, .02, .83, .98), "TL": ("03", 95.8, .16, .10, .86, .96), "BC": ("03", 94.5, .06, .04, .84, 1.), "BR": ("11", 61.5, .20, .06, .84, .96)}
SHOTS = {"a": ("11", 56.83, 38), "b": ("14", 76.86, 23)}                                             # at the microphone in his home studio; down the corridor of the Roc-A-Fella office, his back to us
BOX = {"a": (330, 60, 900, 720), "b": (420, 240, 1240, 1080)}                                         # what the net looks at


def guided(I, p, r, e):
    b = lambda x: cv2.blur(x, (2 * r + 1, 2 * r + 1)); mI, mp = b(I), b(p); a = (b(I * p) - mI * mp) / (b(I * I) - mI * mI + e); return b(a) * I + b(mp - a * mI)


def nets(d):
    import onnxruntime as ort
    o = ort.SessionOptions(); o.intra_op_num_threads = 4; s = ort.InferenceSession("/root/.cache/hyperframes/background-removal/models/u2net_human_seg.onnx", o, providers=["CPUExecutionProvider"]); x0, y0, x1, y1 = BOX[d]; out = []
    for f in sorted(glob.glob("%s/%s/*.png" % (WORK, d))):
        x = cv2.imread(f); c = x[y0:y1, x0:x1]; t = cv2.resize(c, (320, 320), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32); t = (t / t.max() - [.485, .456, .406]) / [.229, .224, .225]
        m = s.run(None, {s.get_inputs()[0].name: t.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]; m = np.clip(cv2.resize((m - m.min()) / (m.max() - m.min() + 1e-6), (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC), 0, 1)
        g = cv2.cvtColor(c, 6).astype(np.float32) / 255; m = np.clip((guided(g, m, max((x1 - x0) // 110, 4), 1e-3) - .28) / .5, 0, 1); a = np.zeros(x.shape[:2], np.float32); a[y0:y1, x0:x1] = m; out.append((x, a))
    return out


def mic(F):
    """The microphone and its round screen stand in front of him: they are found by their place (followed from frame to frame) and by being darker than the wall and his shirt."""
    g = [cv2.cvtColor(x, 6) for x, _ in F]; k = 12; x0, y0, w, h = MIC; T = g[k][y0:y0 + h, x0:x0 + w]; out = []
    for i, (x, a) in enumerate(F):
        r = cv2.matchTemplate(g[i][y0 - 70:y0 + h + 70, x0 - 70:x0 + w + 70], T, cv2.TM_CCOEFF_NORMED); _, v, _, (u, t) = cv2.minMaxLoc(r); dx, dy = u - 70, t - 70; l = cv2.GaussianBlur(g[i].astype(np.float32), (0, 0), .8); q = np.zeros_like(l)
        for (cx, cy), (rx, ry) in PARTS: cv2.ellipse(q, (int(cx + dx), int(cy + dy)), (rx, ry), 0, 0, 360, 1., -1, cv2.LINE_AA)
        solid = np.zeros_like(l); (cx, cy), (rx, ry) = SCREEN; cv2.ellipse(solid, (int((cx + dx) * 16), int((cy + dy) * 16)), (int(rx * 16), int(ry * 16)), 0, 0, 360, 1., -1, cv2.LINE_AA, 4); cv2.ellipse(solid, (int((cx + dx + 5) * 16), int((cy + dy + 2) * 16)), (int((rx + 1.5) * 16), int((ry + 2) * 16)), 0, 0, 360, 1., -1, cv2.LINE_AA, 4)            # and a little over on to his shirt: no gap between the two
        x1, y1, x2, y2 = BODY; cv2.rectangle(solid, (int((x1 + dx) * 16), int((y1 + dy) * 16)), (int((x2 + dx) * 16), int((y2 + dy) * 16)), 1., -1, cv2.LINE_AA, 4)
        x1, y1, x2, y2 = ARM; arm = np.zeros_like(l); cv2.rectangle(arm, (int(x1 + dx), int(y1 + dy)), (int(x2 + dx), int(y2 + dy)), 1., -1); solid = np.maximum(solid, cv2.GaussianBlur(arm, (0, 0), 2.) * (cv2.GaussianBlur(arm, (0, 0), 2.) > .1))
        d = np.clip((150 - l) / 45, 0, 1) * cv2.GaussianBlur(q, (0, 0), 1.5); out.append(np.maximum(np.maximum(a, d), cv2.GaussianBlur(solid, (0, 0), .7)))
    return out


def neck(F):
    """The pale lining of his hood is missed by the net: close the gap between head and shoulders."""
    out = []
    for x, a in F:
        b = (a > .5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(b); big = np.isin(lab, [j for j in range(1, n) if st[j, 4] > 2500]).astype(np.uint8); top = np.where(big.any(1))[0][0]; c = cv2.morphologyEx(big, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (75, 75))); c[:top + 60] = big[:top + 60]; c[top + 330:] = 0
        hx = np.where(big[top:top + 60].any(0))[0].mean(); far = np.clip((np.abs(np.arange(a.shape[1]) - hx - 4) - 178) / 14, 0, 1)[None]; a = a * (1 - far); c = (c * (far[0] < .5)).astype(np.uint8)           # nothing further out than his arms: a coat hangs on the wall
        out.append(np.maximum(a, cv2.GaussianBlur(cv2.erode(c, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 2.2)))
    return out


MIC = (380, 318, 90, 160); PARTS = (((404, 333), (25, 17)), ((376, 388), (13, 66)), ((407, 370), (23, 54))); SCREEN = ((427, 437), (40.5, 41.5)); BODY = (389.5, 340, 423.5, 480); ARM = (394, 470, 455, 585)                       # in frame 12 of the shot
if __name__ == "__main__":
    if "still" in DO:
        for n, (k, t, x0, y0, x1, y1) in CARD.items():
            b = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-ss", "%.3f" % t, "-i", path(k), "-frames:v", "1", "-f", "image2pipe", "-c:v", "bmp", "-"], capture_output=True).stdout; x = cv2.imdecode(np.frombuffer(b, np.uint8), 1); h, w = x.shape[:2]; cv2.imwrite("%s/st/%s.png" % (WORK, n), x[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)])
    if "shots" in DO:
        for d, (k, t, n) in SHOTS.items(): os.makedirs("%s/%s" % (WORK, d), exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "1", "-ss", "%.3f" % t, "-i", path(k), "-frames:v", str(n), "-start_number", "0", "%s/%s/%%03d.png" % (WORK, d)], check=True)
    if "mattes" in DO:
        for d, f in (("a", mic), ("b", neck)):
            F = nets(d); os.makedirs("%s/%sm" % (WORK, d), exist_ok=True)
            for i, m in enumerate(f(F)): cv2.imwrite("%s/%sm/%03d.png" % (WORK, d, i), (np.clip(m, 0, 1) * 255).astype(np.uint8))
            print(d, len(F), "mattes")
