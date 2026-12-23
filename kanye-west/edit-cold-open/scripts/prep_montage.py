"""Footage for the montage version of the cold open: eight moments from the Drive folder at 30 fps, cropped clear of channel marks, 1920x1080, and the outlines of the people in them.
usage: python3 prep_montage.py FOOTAGE_DIR CLIP WORK [name ...]     FOOTAGE_DIR is kanye-src/raw, CLIP the user's caption-free Grammy clip, WORK the folder of prep_cold.py (its net.pt sharpens the 720p sources); writes WORK/mont/<name>/NNN.png, WORK/mont/<name>-m/NNN.png"""
import glob, os, subprocess, sys
import cv2
import numpy as np
RAW, CLIP, WORK = sys.argv[1:4]; ONLY = sys.argv[4:]; W, H = 1920, 1080
# name: file, start (s), frames to skip there, frames, crop (left, top, width in shares of the picture), levels (black, white, gamma, colour), outline of people
SHOTS = {
    "aud": (CLIP, 18.9, 15, 9, (.00, .00, .83), (6, 236, 1.10, 1.02), False),                               # the 2005 Grammy audience; the Recording Academy's mark is below the crop
    "sc1": ("04", 301.3, 42, 10, (.10, .115, .80), (3, 200, .78, 1.0), False),                              # paparazzi scrum at night, the stretch where the left side stays dark for the words (CNBC's mark is above the crop)
    "sc2": ("04", 301.3, 52, 12, (.27, .115, .66), (3, 215, .82, 1.0), False),
    "ty": ("23", 2.2, 9, 8, (.09, .00, .80), (6, 240, 1.12, 1.02), True),                                   # 2009 VMAs: Taylor Swift lifts the award (MTV's mark is right below the crop)
    "v1": ("23", 6.7, 7, 9, (.075, .02, .79), (6, 250, 1.35, 1.04), True),                                  # he stands beside her with the microphone
    "v2": ("23", 12.8, 28, 10, (.17, .00, .80), (6, 236, 1.05, 1.04), True),                                # his close-up, sunglasses, pointing
    "by": ("23", 15.8, 7, 7, (.20, .00, .80), (6, 240, 1.12, 1.02), True),                                  # Beyoncé gasps
    "tux": ("05", 227.0, 84, 15, (.06, .00, .81), (8, 305, 1.10, .96), True),                               # an interview, tuxedo: both hands to his head (Dripped TV's marks are below the crop)
    "win": (CLIP, 9.5, 17, 16, (.02, .00, .83), (6, 244, 1.10, 1.02), True),                                # the 2005 Grammys, the award in his hand
}


def grab(n):
    f, t, skip, k, *_ = SHOTS[n]; d = "%s/mont/raw-%s" % (WORK, n); os.makedirs(d, exist_ok=True); src = f if f == CLIP else sorted(glob.glob("%s/%s_*" % (RAW, f)))[0]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-vf", "fps=30,select=gte(n\\,%d)" % skip, "-frames:v", str(k), "-fps_mode", "passthrough", "-start_number", "0", d + "/%03d.png"], check=True); return [cv2.imread(p) for p in sorted(glob.glob(d + "/*.png"))[:k]]


def tone(p, lo, hi, g, sat): p = np.clip((p - lo) / (hi - lo), 0, 1) ** g * 255; l = (p @ np.float32([.114, .587, .299]))[..., None]; return np.clip(l + (p - l) * sat, 0, 255)


def crop(a, box): h, w = a.shape[:2]; x, y, b = box; z = W / (b * w); return cv2.warpAffine(a, np.float32([[z, 0, -x * w * z], [0, z, -y * h * z]]), (W, H), flags=cv2.INTER_LANCZOS4 if z > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)


def guided(g, p, r, e):
    """The rough outline p pulled onto the edges of the picture g."""
    b = lambda x: cv2.boxFilter(x, -1, (2 * r + 1, 2 * r + 1)); mg, mp = b(g), b(p); a = (b(g * p) - mg * mp) / (b(g * g) - mg * mg + e); return b(a) * g + b(mp - a * mg)


if __name__ == "__main__":
    import onnxruntime as ort, torch
    sys.argv = ["x", "none"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sharpen_cold as Z
    torch.set_num_threads(4); net = Z.Net(); net.load_state_dict(torch.load(WORK + "/net.pt")); net.eval(); o = ort.SessionOptions(); o.intra_op_num_threads = 4
    seg = ort.InferenceSession(os.path.expanduser("~/.cache/hyperframes/background-removal/models/u2net_human_seg.onnx"), o)          # comes with `hyperframes remove-background`
    for n in ONLY or SHOTS:
        *_, box, lv, people = SHOTS[n]; os.makedirs("%s/mont/%s" % (WORK, n), exist_ok=True); os.makedirs("%s/mont/%s-m" % (WORK, n), exist_ok=True); F = grab(n); prev = None
        for i, a in enumerate(F):
            if a.shape[0] == 720:                                                                             # only what the crop shows goes through the network
                h, w = a.shape[:2]; x, y, b = box; x0, y0 = int(x * w) // 2 * 2, int(y * h) // 2 * 2; q = a[y0:min(int(y * h + b * w * 9 / 16) + 4, h), x0:min(int((x + b) * w) + 4, w)]
                with torch.no_grad(): r = np.clip(net(Z.T(q)[None])[0].numpy().transpose(1, 2, 0) * 255, 0, 255).astype(np.uint8)
                z = W / (b * w) / 2; p = cv2.warpAffine(r, np.float32([[z, 0, -(x * w - x0) * 2 * z], [0, z, -(y * h - y0) * 2 * z]]), (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
            else: p = crop(a, box)
            p = np.clip(p.astype(np.float32), 0, 255); p = np.clip(p + .30 * (p - cv2.GaussianBlur(p, (0, 0), 2.0)), 0, 255); cv2.imwrite("%s/mont/%s/%03d.png" % (WORK, n, i), tone(p, *lv).round().astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2])
            if people:
                x = cv2.resize(p.astype(np.uint8), (320, 320), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32); x = (x / max(x.max(), 1) - (.485, .456, .406)) / (.229, .224, .225); m = seg.run(None, {seg.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]
                m = cv2.resize((m - m.min()) / (m.max() - m.min() + 1e-6), (960, 540), interpolation=cv2.INTER_CUBIC); g = cv2.cvtColor(cv2.resize(p.astype(np.uint8), (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; m = np.clip((guided(g, m.astype(np.float32), 8, 1e-3) - .25) / .5, 0, 1)
                prev = m if prev is None else .6 * m + .4 * prev; cv2.imwrite("%s/mont/%s-m/%03d.png" % (WORK, n, i), (cv2.resize(prev, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1) * 255).round().astype(np.uint8))
        print(n, len(F), "frames", flush=True)
