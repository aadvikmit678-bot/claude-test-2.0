"""Scene C, v3 (the user on v2: "at that point ... a bit faster or with more blur motion ... it's just pictures"; "use one less video so that
feels like a video, not just panning").     python3 -I tools/prep_c3.py opening | takes | himself
opening  0-35    the user's five pictures and their negatives on one fast pan, 1-4 frames each, blurred by it, his eyes on one spot whenever it rests
takes    36-107  three videos instead of twelve shots, each played through, no pan: a man walking alone (issa_rho 24.3 s) | hand to his ear (r01 5.2 s) |
                 his face over the stadium (issa_rho 9 s, the user's pick). Played 1.45 times faster, every frame the sum of the source frames in it.
himself  100-150 two videos: laughing in 2022, the light coming up on him in 2026
Scene frame n = voiceover 42.40 s + n / 30."""
import math, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
cv2.setNumThreads(1)
import look as L, prep_c as C, prep_c2 as Q
W, H = 1920, 1080; EY = (955, 452); IMG = os.path.join(os.path.dirname(C.CLIPS), 'img')


# ---- the opening
def dragc(g, v, ang=.05):                                       # a colour picture through a long shutter: averaged along its way, its lights drawn out
    if abs(v) < 3: return g
    q = 1 if abs(v) < 50 else 2 if abs(v) < 240 else 4; w, h = W // q, H // q; a = g if q == 1 else cv2.resize(g, (w, h), interpolation=cv2.INTER_AREA); hi = cv2.GaussianBlur(np.clip((a - .50) / .50, 0, 1) ** 1.4, (0, 0), 1.6); k = int(np.clip(abs(v) / q / .9, 9, 170)); av, tr = np.zeros_like(a), np.zeros_like(a)
    for i in range(k): t = i / (k - 1) - .5; m = np.float32([[1, 0, v / q * t], [0, 1, ang * v / q * t]]); av += cv2.warpAffine(a, m, (w, h), borderMode=cv2.BORDER_REFLECT); tr = np.maximum(tr, cv2.warpAffine(hi, m, (w, h), borderMode=cv2.BORDER_REFLECT) * (1 - .5 * abs(2 * t)))
    o = np.clip(np.maximum(av / k, .70 * tr), 0, 1); return o if q == 1 else cv2.resize(o, (W, H), interpolation=cv2.INTER_CUBIC)
def bloom(g, a=.55): q = cv2.resize(np.clip((g - .45) / .55, 0, 1) ** 1.3, (W // 4, H // 4), interpolation=cv2.INTER_AREA); b = .5 * cv2.GaussianBlur(q, (0, 0), 5) + .4 * cv2.GaussianBlur(q, (0, 0), 16); return 1 - (1 - g) * (1 - np.clip(a * cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1))
# picture, from, to, close-up on his eyes, comes in on the pan, blur of a frame that does not, negative.
# v5 (the user: "too many of the same pictures ... reduce one or two of them"): the portrait and four of the user's pictures, each once and each a
# different look (colour, chalk, silhouette, X-ray, the white disc with his name); the second chalk board, the close-ups of the same ones and five
# of the six flashes are gone. Each has a longer way in and out and creeps on while it stands, so that the pan never stops
OPEN = [('c_in1', 0, 1, 1.00, 0, 330, 0), ('c_in2', 1, 2, 1.00, 0, 130, 0), ('c_in3', 2, 5, 1.00, 0, 0, 0), ('c_in5', 5, 6, 1.00, 0, 26, 0), ('c_in5', 6, 7, 1.00, 0, 190, 0),
        ('c_blueprints', 7, 13, 1.00, 1, 0, 0), ('c_moon', 13, 18, 1.00, 1, 0, 0), ('c_neg1', 18, 19, 1.00, 0, 200, 0), ('c_xray', 19, 27, 1.00, 1, 0, 0), ('c_halo', 27, 36, 1.00, 1, 0, 0)]
WAY = {0: (165, 350), 1: (38, 96), 2: (9, 20)}                    # in from the right: how far still to go, and the blur
LEAVE = {33: (-34, 62), 34: (-160, 260), 35: (-520, 660)}          # the pan runs away with the last picture, into the first video
_I = {}
def _open(n):
    name, a, b, z, pan, blur, neg = next(s for s in OPEN if s[1] <= n < s[2]); g = _I[name]; k, r = n - a, b - 1 - n; dx, v = 0.0, float(blur)
    if pan:
        j = k + (a in (13, 19))                                                                                    # the moon is there on "that", the X-ray on "point"
        dx, v = (-9, 20) if r == 1 and b < 36 else (-48, 130) if r == 0 and b < 36 else WAY.get(j, (2.4 - 1.5 * (j - 3), 0))
    if n in LEAVE: dx, v = LEAVE[n]
    if z != 1 or dx: g = cv2.warpAffine(g, np.float32([[z, 0, EY[0] * (1 - z) + dx], [0, z, EY[1] * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    g = dragc(np.clip(g, 0, 1), -v); g = 1 - g if neg else g
    if pan and v > 40: g = np.clip(g * (1.9 if name in ('c_blueprints', 'c_handwriting') else 1.25) + .02, 0, 1)       # chalk lines would drown in the blur
    g = bloom(g); q = np.random.default_rng(700 + n).normal(0, 1, (H, W, 1)).astype(np.float32); return np.clip((g + q * .014) * 255, 0, 255).astype(np.uint8)
def opening():
    for s in OPEN: _I[s[0]] = cv2.resize(cv2.imread(os.path.join(IMG, s[0] + '.jpg')), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    with mp.get_context('fork').Pool(4) as pool: print(C.film(os.path.join(C.CLIPS, 'c_open.mp4'), pool.imap(_open, range(36)), W, H, 12), 'frames')


# ---- the videos: film frames, source, first and last second, middle and zoom of the crop, exposure, contrast
TAKES = [(36, 58, 'issarho', 24.28, 25.50, .528, .563, 1.06, 1.00, 1.10), (58, 77, 'r01', 5.21, 6.26, .47, .43, 1.10, 1.12, 1.18)]
_T = {}
def _take(n):
    if n >= 77: return Q._shot(n)                                   # his face: as it was
    a, b, key, t0, t1, cx, cy, z, ex, co = next(s for s in TAKES if s[0] <= n < s[1]); F, V = _T[a]; sp = (len(F) - 1) / (b - a - 1); c = (n - a) * sp; acc, ws = 0, 0
    for u in np.linspace(-.5, .5, 9 if V else 3):                                                                   # the shutter: open for the whole step between two frames
        t = float(np.clip(c + u * sp, 0, len(F) - 1)); i = min(int(t), len(F) - 2); f = t - i; w = 1.0
        if V: X, Y, fw, bw = V[0], V[1], *V[2][i]; g = cv2.remap(F[i], X - f * fw[..., 0], Y - f * fw[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * (1 - f) + cv2.remap(F[i + 1], X - (1 - f) * bw[..., 0], Y - (1 - f) * bw[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * f
        else: g = F[int(round(t))]
        acc = acc + w * g; ws += w
    g = np.clip((np.clip(acc / ws * ex, 0, 1.4) - .42) * co + .42, 0, 1); g = Q.put(g, cx, cy, z, 0)
    if n == 36: g = Q.drag(g, 260)                                                       # the opening's pan ends here
    if n == 37: g = Q.drag(g, 70)
    if n == 58: g = np.clip(g * 1.9 + .16, 0, 1)
    if n == 76: g = 1 - g                                                                                           # one negative before his face
    g = Q.glow(g, .75); return np.clip(Q.ink(g, 900 + n), 0, 255).astype(np.uint8)
def takes():
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    for a, b, key, t0, t1, *_ in TAKES:
        F = [Q.lum(f) for f in (Q.by_frame if key == 'issarho' else L.grab)(key, t0, t1)[1]]; V = None
        while key == 'r01' and len(F) > 26: F.pop()                                                                 # the source's own cut
        if key == 'r01':                                                                                            # his movement from picture to picture, for a true blur (the other take changes from positive to negative all the time)
            h, w = F[0].shape; g = [cv2.resize(cv2.GaussianBlur((f * 255).astype(np.uint8), (0, 0), 2.0), (w // 2, h // 2)) for f in F]; up = lambda f: cv2.resize(f, (w, h), interpolation=cv2.INTER_LINEAR) * 2; V = (*np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)), [(up(dis.calc(p, q, None)), up(dis.calc(q, p, None))) for p, q in zip(g, g[1:])])
        _T[a] = (F, V); print(key, len(F), 'source frames for', b - a)
    Q._SRC[77] = Q.by_frame('issarho', 8.9, 9.6)
    with mp.get_context('fork').Pool(4) as pool: print(C.film(os.path.join(C.CLIPS, 'c_takes.mp4'), pool.imap(_take, range(36, 108)), W, H, 12), 'frames')


def himself():
    Q.VID[:] = [('2022', 'x17', 35.72, (100, 125), (716, 150), (955, 298), 2.02, .78, .62), ('2026', 'rawvision', 20.66, (125, 152), (962, 398), (955, 300), 2.30, 1.10, .92)]; Q.math = type('m', (), {'exp': staticmethod(lambda x: 0.0)}); Q.himself()       # no pan on the cut


if __name__ == '__main__': globals()[sys.argv[1]]()
