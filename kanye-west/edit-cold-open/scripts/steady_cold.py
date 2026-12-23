"""One calm camera for the cold open. The broadcast camera zooms and drifts while he speaks, and the reel changes to another take at frame 380, so with a plain crop the stage behind him
jumps by up to 66 px inside a cut. This measures where the stage stands in every frame of the clip and lays one smooth path for it through the whole speech.
usage: python3 steady_cold.py WORK        WORK comes from prep_cold.py; writes WORK/steady.npz, which build_cold.py uses"""
import sys
from multiprocessing import Pool
import cv2
import numpy as np
from scipy import sparse
from scipy.optimize import linprog
WORK = sys.argv[1]; REF, ROWS, W, H, N, ARM = 110, 972, 1920, 1080, 396, 616        # from ARM on he lifts the Grammy in front of the left half of the stage
CUT = ((0, 3), (42, 64), (87, 152), (145, 258), (200, 325), (237, 389), (273, 437), (299, 475), (338, 586)); LAST, BEND = 635, 3       # as in build_cold.py


def shown():
    """(film frame, piece, clip frame) for everything on screen, the run-on frames round the cuts included."""
    r = []
    for i, (a, s) in enumerate(CUT):
        z = CUT[i + 1][0] + BEND if i + 1 < len(CUT) else N
        for f in range(max(0, a - BEND), min(z, N)): r.append((f, i, min(max(s + f - a, 0), LAST)))
    return r


def small(n):
    """A quarter-size grey copy, and where the stage shows in it (everything but him)."""
    g = cv2.resize(cv2.cvtColor(cv2.imread("%s/src/%04d.jpg" % (WORK, n))[:ROWS], 6), (360, ROWS // 4), interpolation=cv2.INTER_AREA).astype(np.float32); a = cv2.imread("%s/matte/%04d.png" % (WORK, n), 0)[:ROWS]
    top = np.nonzero((a[:, 400:1040] > 128).sum(1) > 28)[0]; k = (cv2.dilate(cv2.resize(a, (360, ROWS // 4), interpolation=cv2.INTER_AREA), np.ones((17, 17))) < 40).astype(np.float32); k[:2] = k[-2:] = 0; k[:, :2] = k[:, -2:] = 0; k[:, :170 if n >= ARM else 0] = 0; return g, k, top[0] if len(top) else 0


def locate(r, rk, g, gk, p, blurs):
    """Size and shift that lay the reference stage r on this frame g: least squares on the brightness, the light free to differ, whatever does not fit weighted down."""
    v, u = np.mgrid[0:ROWS // 4, 0:360].astype(np.float32); u0, v0 = 180., ROWS / 8; s, x, y = p; c = 0
    for b in blurs:
        R, G = cv2.GaussianBlur(r, (0, 0), b), cv2.GaussianBlur(g, (0, 0), b); gx, gy = cv2.Sobel(G, 5, 1, 0, scale=1 / 8), cv2.Sobel(G, 5, 0, 1, scale=1 / 8)
        for _ in range(40):
            M = np.float32([[s, 0, x + u0 - s * u0], [0, s, y + v0 - s * v0]]); w = lambda q: cv2.warpAffine(q, M, (360, ROWS // 4), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); k = (w(gk) * rk) > .99
            if k.sum() < 2500 or not .9 < s < 1.16: return (s, x, y), 0
            I, X, Y, Q, U, V = w(G)[k], w(gx)[k], w(gy)[k], R[k], u[k] - u0, v[k] - v0; e = np.ones_like(I); J = np.stack([X * U + Y * V, X, Y, -Q, -np.ones_like(Q)], 1).astype(np.float64)
            for _ in range(3): d = np.linalg.lstsq(J * e[:, None], -I * e, rcond=None)[0]; z = np.abs(J @ d + I); e = np.sqrt(1 / np.maximum(1, z / (1.5 * np.median(z) + 1e-3)))
            s, x, y = s + d[0], x + d[1], y + d[2]
            if abs(d[0]) * 180 + abs(d[1]) + abs(d[2]) < .004: break
        c = np.corrcoef(I, Q)[0, 1]
    return (s, x, y), c


def piece(ns):
    """Where the stage of the reference frame stands in each of these frames, in clip pixels."""
    r, rk, _ = small(REF); out = []; p = None
    for n in ns:
        g, gk, top = small(n)
        if p is None: p, _ = locate(r, rk, g, gk, (1., 0., 0.), (6, 3))
        q, c = locate(r, rk, g, gk, p, (3, 1.5)); q = q if c > .9 and abs(q[0] - p[0]) * 180 + abs(q[1] - p[1]) + abs(q[2] - p[2]) < 4 else p; p = q; s, x, y = p; f = lambda t, o: 4 * (t + o - s * o) + 1.5 * (1 - s); out.append((n, s, f(x, 180.), f(y, ROWS / 8), top, c))
    return out


def path(st):
    """The calmest camera that still fills the frame: for every film frame the stage's size S and place X, Y on screen, with as little speed, change of speed and jerk of the picture's four
    edges as possible (a linear program, the way video stabilisers do it). Whatever is on screen must cover the frame, and his head must stay inside it."""
    D = shown(); at = {n: k for k, n in enumerate(st["n"])}; A, b = [], []; K = 700.                     # the unknowns are S * K, X and Y of each frame, all in pixels

    def limit(f, cs, cx, cy, top):                                                                       # cs * S + cx * X + cy * Y <= top
        row = np.zeros(3 * N); row[3 * f:3 * f + 3] = cs / K, cx, cy; A.append(row); b.append(top)
    for f, _, n in D:
        k = at[n]; s, x, y = st["s"][k], st["x"][k], st["y"][k]; head = st["top"][at[min(n, ARM - 4)]]
        limit(f, (2 - x) / s, 1, 0, -4); limit(f, -(1438 - x) / s, -1, 0, -1924); limit(f, (1 - y) / s, 0, 1, -4); limit(f, -(970 - y) / s, 0, -1, -1084); limit(f, -(head - y) / s, 0, -1, -8)
        limit(f, 1 / s, 0, 0, 1.345 * (1.09 if f < 48 else 1.07))                                         # never more than this much tighter than the plain crop: his chin stays clear of the caption
    E = np.array([[0 / K, 1, 0], [1440 / K, 1, 0], [0 / K, 0, 1], [900 / K, 0, 1]]); T = sparse.kron(sparse.eye(N), E).tocsr(); d = lambda o: sparse.csr_matrix(np.diff(np.eye(N), o, axis=0)); cost, eq = [np.tile([.002, 0, 0], N)], []
    for o, w in ((1, 2.), (2, 20.), (3, 200.)): M = sparse.kron(d(o), sparse.eye(4)) @ T; eq.append(M); cost.append(np.full(M.shape[0], w))
    M = sparse.vstack(eq); z = M.shape[0]; I = sparse.eye(z); U = sparse.vstack([sparse.hstack([sparse.csr_matrix(np.array(A)), sparse.csr_matrix((len(b), z))]), sparse.hstack([M, -I]), sparse.hstack([-M, -I])]); q = linprog(np.concatenate(cost), U, np.concatenate([b, np.zeros(2 * z)]), bounds=[(None, None)] * (3 * N) + [(0, None)] * z, method="highs")
    assert q.status == 0, q.message
    return q.x[:3 * N].reshape(N, 3) / [K, 1, 1]


if __name__ == "__main__":
    S = sorted({n for _, _, n in shown()}); G = [S[0:1]]
    for n in S[1:]:
        if n - G[-1][-1] > 6: G.append([])
        G[-1].append(n)
    with Pool(4) as p: R = np.array([x for g in p.imap(piece, G) for x in g])
    st = dict(n=R[:, 0].astype(int), s=R[:, 1], x=R[:, 2], y=R[:, 3], top=R[:, 4]); print("%d frames matched to the stage: match %.3f on average, lowest %.3f at frame %d" % (len(R), R[:, 5].mean(), R[:, 5].min(), R[R[:, 5].argmin(), 0])); np.savez(WORK + "/stage.npz", **st)
    P = path(st); np.savez(WORK + "/steady.npz", path=P, **st)
    for f in range(0, N, 22): print("film %3d  size %.3f  left edge %+7.1f  top %+7.1f" % (f, P[f, 0], P[f, 1], P[f, 2]))
