"""His outline in every frame, and one still framing for the whole speech.
usage: python3 cut_cold.py WORK [mattes|centre]      WORK comes from prep_cold.py and sharpen_cold.py; writes WORK/matte, WORK/lock.npz (one matrix a frame)
The outline is only there so that words can pass behind him, as in the reel. The background is the clip's own and is not touched (the user: "I don't want you to change the background or use any B-rolls").
The broadcast camera zooms and drifts all through the speech. Nothing may move here but him (the user: "no zoom in, zoom out, bounce, panning, or anything like that"), so every frame is laid on one fixed stage."""
import os, sys
from multiprocessing import Pool
import cv2
import numpy as np
from scipy.optimize import linprog
D = sys.argv[1]; W, H = 1920, 1080; NEED = [int(x) for x in open(D + "/need.txt").read().split()]; REF = 3490; KEEP = 1212; ARM = 3655       # the Recording Academy's mark starts at row 1222 of 1440; from ARM on he lifts the Grammy


def cut(n):
    """Him: whatever is not blue. The stage's blues stand at .6-.75 on this scale, his suit, skin, hair and the microphone at .25 and below."""
    x = cv2.imread("%s/big/%04d.jpg" % (D, n)).astype(np.float32); s = cv2.GaussianBlur(x, (0, 0), 1.3); k = (s[..., 0] - s[..., 2]) / (s.max(2) + 20); a = np.clip((.47 - k) / .16, 0, 1); m = cv2.morphologyEx((a > .5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    c, l, st, _ = cv2.connectedComponentsWithStats(m); i = 1 + int(np.argmax(st[1:, 4])); m = (l == i).astype(np.uint8)
    for j in range(1, c):
        if j != i and n >= ARM - 12 and st[j, 4] > 3000 and st[j, 0] < 1000: m |= (l == j).astype(np.uint8)       # the Grammy and his hand, blurred by the swing
    b = cv2.copyMakeBorder(m, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0); cv2.floodFill(b, None, (0, 0), 2); inner = cv2.erode((b != 2)[1:-1, 1:-1].astype(np.uint8), np.ones((9, 9), np.uint8)); a = np.maximum(a * cv2.dilate(m, np.ones((7, 7), np.uint8)), inner)      # what the stage cannot reach from outside is him
    # his crown shines as blue as the stage: the dome of his head (its upper 170 rows, all of it convex) is closed with its own outline
    q = (a > .5).astype(np.uint8); mid = q[:, 760:1760]; top = int(np.where(mid.sum(1) > 60)[0][0]); hd = np.zeros_like(q); hd[top:top + 170, 760:1760] = q[top:top + 170, 760:1760]; l = cv2.connectedComponentsWithStats(hd); i = 1 + int(np.argmax(l[2][1:, 4]))
    c = max(cv2.findContours((l[1] == i).astype(np.uint8), 0, 2)[0], key=cv2.contourArea); h = np.zeros_like(q); cv2.fillConvexPoly(h, cv2.convexHull(c), 1); a = np.maximum(a, cv2.erode(h, np.ones((3, 3), np.uint8)).astype(np.float32))
    # the white light strips either side of him near the bottom are stage: below row 1100 he is no wider than just above it
    x = np.where((a[1070:1100] > .5).any(0))[0]; lo, hi = x[0], x[-1]
    for r in range(1100, 1440): e = int((r - 1100) * .30) + 6; a[r, :max(lo - e, 0)] = 0; a[r, hi + e:] = 0
    if ARM - 6 <= n <= ARM + 17: k = np.clip((980 - np.arange(2560)) / 160, 0, 1)[None].astype(np.float32); a = a * (1 - k) + cv2.GaussianBlur(cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8)), (0, 0), 13) * k                # the swing is a blur: so is its edge
    cv2.imwrite("%s/matte/%04d.png" % (D, n), (a * 255).astype(np.uint8)); return n


def small(n):
    z = (512, 288); a = cv2.imread("%s/matte/%04d.png" % (D, n), 0); k = (cv2.dilate(cv2.resize(a, z, interpolation=cv2.INTER_AREA), np.ones((19, 19))) < 30).astype(np.float32); k[:3] = 0; k[238:] = 0; k[:, :3] = k[:, -3:] = 0
    if n >= ARM: k[:, :260] = 0
    return cv2.resize(cv2.imread("%s/src/%04d.jpg" % (D, n)), z, interpolation=cv2.INTER_AREA)[..., 1].astype(np.float32), k


def locate(r, rk, g, gk, p, blurs):
    """Size and shift that lay the reference stage r on this frame g (least squares on the brightness, light free to differ, misfits weighted down)."""
    h, w = r.shape; gh, gw = g.shape; v, u = np.mgrid[0:h, 0:w].astype(np.float32); u0, v0, x0, y0 = w / 2, h / 2, gw / 2, gh / 2; s, x, y = p; c = 0
    for b in blurs:
        R, G = cv2.GaussianBlur(r, (0, 0), b), cv2.GaussianBlur(g, (0, 0), b); gx, gy = cv2.Sobel(G, 5, 1, 0, scale=1 / 8), cv2.Sobel(G, 5, 0, 1, scale=1 / 8)
        for _ in range(50):
            M = np.float32([[s, 0, x + x0 - s * u0], [0, s, y + y0 - s * v0]]); t = lambda q: cv2.warpAffine(q, M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); k = (t(gk) * rk) > .99
            if k.sum() < 3000: return (s, x, y), 0
            I, X, Y, Q, U, V = t(G)[k], t(gx)[k], t(gy)[k], R[k], u[k] - u0, v[k] - v0; e = np.ones_like(I); J = np.stack([X * U + Y * V, X, Y, -Q, -np.ones_like(Q)], 1).astype(np.float64)
            for _ in range(3): d = np.linalg.lstsq(J * e[:, None], -I * e, rcond=None)[0]; z = np.abs(J @ d + I); e = np.sqrt(1 / np.maximum(1, z / (1.5 * np.median(z) + 1e-3)))
            s, x, y = s + d[0], x + d[1], y + d[2]
            if abs(d[0]) * 200 + abs(d[1]) + abs(d[2]) < .003: break
        c = np.corrcoef(I, Q)[0, 1]
    return (s, x, y), c


def where(ns):
    """For a run of frames: the matrix from the reference frame's picture to each, in pixels of the 2560x1440 frame."""
    r, rk = small(REF); out = []; st = None
    for n in ns:
        g, gk = small(n)
        if st is None: st = max((locate(r, rk, g, gk, (s, x, 0.), (5, 2.5)) for s in (.88, .95, 1.) for x in (-15., 0., 15.)), key=lambda t: t[1])[0]
        t, c = locate(r, rk, g, gk, st, (2.5, 1.2)); st = t if c > .9 else st; s, x, y = st; f = lambda q, o: 5 * (q + o - s * o) + 2 * (1 - s); out.append((n, s, f(x, 256), f(y, 144), c))
    return out


def lock(st):
    """The one framing for the whole film: the smallest enlargement of the fixed stage at which every frame still fills the picture down to its bottom edge, with him in the middle."""
    A, b = [], []
    for n, s, x, y, c in st: A += [[(8 - x) / s, 1, 0], [-(2552 - x) / s, -1, 0], [(4 - y) / s, 0, 1], [-(KEEP - y) / s, 0, -1]]; b += [0, -W, 0, -H]
    q = linprog([1, 0, 0], np.array(A), np.array(b), bounds=[(None, None)] * 3); assert q.status == 0, q.message; return q.x


def span(job):
    """The left and right edge of his head in the picture, on the rows the words stand on."""
    n, m = job; a = cv2.warpAffine(cv2.imread("%s/matte/%04d.png" % (D, n), 0), m, (W, H))[60:470] > 128; c, l, st, ce = cv2.connectedComponentsWithStats(a.astype(np.uint8)); h = l == 1 + int(np.argmax([s[4] if 300 < x[0] < 1500 else 0 for s, x in zip(st[1:], ce[1:])]))
    b = [np.where(r)[0] for r in h[90:340] if r.any()]; return np.percentile([x[0] for x in b], 4), np.percentile([x[-1] for x in b], 96)


def centre(p):
    """Every frame has picture to spare on one side: the framing is slid along the stage until his head stands in the middle on average. Doing it twice changes nothing."""
    q = np.load(D + "/lock.npz"); n, m = q["n"], q["m"].copy(); k = n < ARM; e = np.array(p.map(span, list(zip(n[k][::2], m[k][::2])))); d = 960 - e.mean(); lo, hi = (W - (m[:, 0, 0] * 2552 + m[:, 0, 2])).max(), -(m[:, 0, 2] + 8 * m[:, 0, 0]).max(); d = min(max(d, lo), hi); m[:, 0, 2] += d; np.savez(D + "/lock.npz", n=n, m=m); print("slid by %.0f px (room for %.0f to %.0f): his head from %.0f to %.0f" % (d, lo, hi, e[:, 0].min() + d, e[:, 1].max() + d))


if __name__ == "__main__":
    if sys.argv[2:] == ["mattes"]:
        with Pool(4) as p: sys.exit(print(len(list(p.imap_unordered(cut, NEED, chunksize=6))), "cut-outs"))
    if sys.argv[2:] == ["centre"]:
        with Pool(4) as p: sys.exit(centre(p))
    cv2.setNumThreads(1); os.makedirs(D + "/matte", exist_ok=True); G = [NEED[:1]]
    for n in NEED[1:]:
        if n - G[-1][-1] > 3: G.append([])
        G[-1].append(n)
    with Pool(4) as p:
        list(p.imap_unordered(cut, NEED, chunksize=6)); st = [x for g in p.imap(where, G, chunksize=1) for x in g]; c = np.array([x[4] for x in st]); print(len(st), "frames matched to the stage: %.3f on average, lowest %.3f at %d; the camera's zoom %.3f-%.3f" % (c.mean(), c.min(), st[int(c.argmin())][0], min(x[1] for x in st), max(x[1] for x in st)))
        S, X, Y = lock(st); a = {n: S / s for n, s, *_ in st}; M = {n: np.float32([[S / s, 0, X - S * x / s], [0, S / s, Y - S * y / s]]) for n, s, x, y, _ in st}; np.savez(D + "/lock.npz", n=np.array(list(M)), m=np.array(list(M.values()))); print("one framing for all of it: the clip enlarged %.3f-%.3f times" % (min(a.values()) * 2, max(a.values()) * 2)); centre(p)
