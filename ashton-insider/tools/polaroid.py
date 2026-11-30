#!/usr/bin/env python3
"""The aged-paper polaroid frame and the clover stamp, lifted from the reference reel's landed polaroid (its frame 58)
and unwarped onto the polaroid's own plane, so the window comes out axis-aligned.

The reference shows the polaroid about 510 px wide; the frame is made at 2 px per local unit (1471 x 1775), so the
paper is re-grained at full resolution and the edges are redrawn crisp from the geometry. The clover is cut out of the
paper (and drawn back as its own layer, per the brief, in RGB(134,131,126) with a soft edge).

Run: python3 -I tools/polaroid.py <reference frame png> <boxes.json> <out dir>
"""
import json
import sys

import cv2
import numpy as np
from PIL import Image

REF, BOXES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
S = 2.0                                                   # px per local unit
FX, FY, FW, FH = -368.5, -370.4, 735.5, 887.6             # the frame rect (local)
WX, WY, WW, WH = -316.0, -322.75, 632.0, 645.5            # the window
CLX, CLY, CLW, CLH = 201.9, 366.1, 100.0, 99.0            # the clover
OW, OH = int(round(FW * S)), int(round(FH * S))           # 1471 x 1775

ref = cv2.cvtColor(cv2.imread(REF), cv2.COLOR_BGR2RGB).astype(np.float32)
gray = ref @ np.float32([0.299, 0.587, 0.114])

# 1. the window corners: start from the brief's camera at the Skype landing (scaled to the 720 px reference), then
#    move each edge onto the strongest paper->photo step along its normal and intersect the fitted lines
box = [b for b in json.load(open(BOXES))["152"] if b["id"] == "skype"][0]
guess = np.float32(box["window"]["pts"]) / 1.5            # TL, TR, BR, BL in reference pixels


def refine_edge(p, q, inside, search=10):
    pts = []
    d = (q - p) / np.linalg.norm(q - p)
    n = np.float32([-d[1], d[0]])
    if np.dot(inside - (p + q) / 2, n) < 0:
        n = -n
    for t in np.linspace(0.08, 0.92, 60):
        c = p + (q - p) * t
        prof = []
        for k in range(-search, search + 1):
            x, y = c + n * k
            prof.append(cv2.getRectSubPix(gray, (1, 1), (float(x), float(y)))[0, 0])
        g = np.abs(np.diff(np.float32(prof)))
        k = int(np.argmax(g)) - search + 0.5
        pts.append(c + n * k)
    pts = np.float32(pts)
    line = cv2.fitLine(pts, cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
    return line                                            # vx, vy, x0, y0


def intersect(l1, l2):
    (a1, b1, x1, y1), (a2, b2, x2, y2) = l1, l2
    A = np.float32([[a1, -a2], [b1, -b2]])
    t = np.linalg.solve(A, np.float32([x2 - x1, y2 - y1]))
    return np.float32([x1 + a1 * t[0], y1 + b1 * t[0]])


ctr = guess.mean(axis=0)
edges = [refine_edge(guess[i], guess[(i + 1) % 4], ctr) for i in range(4)]       # top, right, bottom, left
corners = np.float32([intersect(edges[3], edges[0]), intersect(edges[0], edges[1]),
                      intersect(edges[1], edges[2]), intersect(edges[2], edges[3])])
print("window corners (reference px):", np.round(corners, 2).tolist(), " moved by",
      np.round(np.linalg.norm(corners - guess, axis=1), 2).tolist())

# 2. local plane -> reference image
loc = np.float32([[WX, WY], [WX + WW, WY], [WX + WW, WY + WH], [WX, WY + WH]])
Hl = cv2.getPerspectiveTransform(loc, corners)
# rectify a margin wider than the frame, find where the reference's paper really ends on each side
EX0, EY0, EX1, EY1 = -430.0, -430.0, 430.0, 580.0
EW, EH = int((EX1 - EX0) * S), int((EY1 - EY0) * S)
Ae = np.float32([[1 / S, 0, EX0], [0, 1 / S, EY0], [0, 0, 1]])
rect = cv2.warpPerspective(ref, Hl @ Ae, (EW, EH), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_CUBIC,
                           borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
rl = rect @ np.float32([0.299, 0.587, 0.114])
col = lambda x: int((x - EX0) * S)
row = lambda y: int((y - EY0) * S)


def edge(profile, coords, outward):
    """walking out from the window: the last coordinate before the first white run (the page, not the text beyond)"""
    pairs = list(zip(profile, coords))
    if outward < 0:
        pairs = pairs[::-1]
    last = pairs[0][1]
    for v, c in pairs:
        if v >= 240:
            break
        last = c
    return last


xs = np.arange(EX0, WX, 0.5); prof = [np.median(rl[row(-250):row(250), col(x)]) for x in xs]; xL = edge(prof, xs, -1)
xs = np.arange(WX + WW, EX1, 0.5); prof = [np.median(rl[row(-250):row(250), col(x)]) for x in xs]; xR = edge(prof, xs, 1)
ys = np.arange(EY0, WY, 0.5); prof = [np.median(rl[row(y), col(-250):col(250)]) for y in ys]; yT = edge(prof, ys, -1)
ys = np.arange(WY + WH, EY1, 0.5); prof = [np.median(rl[row(y), col(-250):col(250)]) for y in ys]; yB = edge(prof, ys, 1)
print(f"reference paper edges (local): x {xL:.1f} .. {xR:.1f}, y {yT:.1f} .. {yB:.1f}; brief's frame: x {FX} .. {FX + FW:.1f}, "
      f"y {FY} .. {FY + FH:.1f}")
inset = 1.5                                               # sample just inside the soft edge
xL, xR, yT, yB = xL + inset, xR - inset, yT + inset, yB - inset


def stretch(v, lo_out, lo_ref, w0, w1, hi_out, hi_ref):
    """piecewise linear: the window [w0, w1] unchanged, each border stretched to the brief's edge"""
    return np.where(v < w0, w0 + (v - w0) * (lo_ref - w0) / (lo_out - w0),
           np.where(v > w1, w1 + (v - w1) * (hi_ref - w1) / (hi_out - w1), v))


oy, ox = np.mgrid[0:OH, 0:OW].astype(np.float32)
lx_o, ly_o = ox / S + FX, oy / S + FY
mx = stretch(lx_o, FX, xL, WX, WX + WW, FX + FW, xR)
my = stretch(ly_o, FY, yT, WY, WY + WH, FY + FH, yB)
paper = cv2.remap(rect, ((mx - EX0) * S).astype(np.float32), ((my - EY0) * S).astype(np.float32),
                  cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

for name, sl in (("top", paper[2:14, 200:-200]), ("bottom", paper[-14:-2, 200:-200]),
                 ("left", paper[200:-200, 2:14]), ("right", paper[200:-200, -14:-2])):
    print(f"   paper just inside the {name} edge: mean {sl.mean():.1f}")

# 3. masks in output pixels
yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
lx, ly = xx / S + FX, yy / S + FY
inwin = (lx > WX) & (lx < WX + WW) & (ly > WY) & (ly < WY + WH)
cl = (lx > CLX - 12) & (lx < CLX + CLW + 12) & (ly > CLY - 12) & (ly < CLY + CLH + 12)

# 4. the clover: darker than the paper around it, inside its box
lum = paper @ np.float32([0.299, 0.587, 0.114])
ring = cl & ~((lx > CLX - 2) & (lx < CLX + CLW + 2) & (ly > CLY - 2) & (ly < CLY + CLH + 2))
p_lum = float(np.median(lum[ring]))
c_lum = 131.4                                              # RGB(134,131,126)
a = np.clip((p_lum - lum) / (p_lum - c_lum), 0, 1) * cl
a = cv2.GaussianBlur(a, (0, 0), 1.2)
x0, y0 = int((CLX - FX) * S), int((CLY - FY) * S)
x1, y1 = int(round((CLX + CLW - FX) * S)), int(round((CLY + CLH - FY) * S))
cw_, ch_ = x1 - x0, y1 - y0
# the reference's stamp: four heart-shaped leaves in a cross, notches outward, turned about 12 degrees clockwise
from PIL import ImageDraw
Q = 4
big = Image.new("L", (cw_ * Q, ch_ * Q), 0)
dr = ImageDraw.Draw(big)
R = min(cw_, ch_) * Q / 2 * 0.98
cxq, cyq = cw_ * Q / 2, ch_ * Q / 2
rot = np.deg2rad(12)
tt = np.linspace(0, 2 * np.pi, 400)
hx = 16 * np.sin(tt) ** 3                                 # the classic heart: lobes up, point at (0, -17)
hy = 13 * np.cos(tt) - 5 * np.cos(2 * tt) - 2 * np.cos(3 * tt) - np.cos(4 * tt)
L = 0.96 * R / 29.0                                       # leaf length: point at the centre, lobes near the edge
for k in range(4):
    ang = rot + k * np.pi / 2
    ax, ay = np.sin(ang), -np.cos(ang)                    # the leaf's axis, outward
    px, py = np.cos(ang), np.sin(ang)                     # across it
    u = (hy + 17 - 1.5) * L                               # distance out from the centre (point slightly past it)
    v = hx * L * 0.88                                     # across
    pts = [(cxq + ax * a_ + px * b_, cyq + ay * a_ + py * b_) for a_, b_ in zip(u, v)]
    dr.polygon(pts, fill=255)
dr.ellipse([cxq - 0.30 * R, cyq - 0.30 * R, cxq + 0.30 * R, cyq + 0.30 * R], fill=255)
keep = np.asarray(big.resize((cw_, ch_), Image.LANCZOS)).astype(np.float32) / 255
soft = cv2.GaussianBlur(keep, (0, 0), 2.2)
clover = np.zeros((ch_, cw_, 4), np.uint8)
clover[..., 0], clover[..., 1], clover[..., 2] = 134, 131, 126
clover[..., 3] = np.clip(soft * 255, 0, 255).astype(np.uint8)
Image.fromarray(clover, "RGBA").save(f"{OUT}/clover.png")
print(f"clover: {clover.shape[1]} x {clover.shape[0]}, ink {keep.mean():.3f} of its box, paper lum {p_lum:.1f}")

# 5. the paper without the clover: fill the clover's box from the paper around it
dil = cv2.dilate((a > 0.06).astype(np.uint8), np.ones((9, 9), np.uint8))
paper_u8 = np.clip(paper, 0, 255).astype(np.uint8)
paper_u8 = cv2.inpaint(paper_u8, dil, 9, cv2.INPAINT_TELEA)
paper = paper_u8.astype(np.float32)

# 6. re-grain at full resolution: the upscaled reference carries the colour and the wear; add fine fibre grain
rng = np.random.default_rng(20261130)
g1 = cv2.GaussianBlur(rng.normal(0, 1, (OH, OW)).astype(np.float32), (0, 0), 0.7) * 2.6
g2 = cv2.GaussianBlur(rng.normal(0, 1, (OH, OW)).astype(np.float32), (0, 0), 2.5) * 1.6
paper = np.clip(paper + (g1 + g2)[..., None], 0, 255)

# 7. alpha: crisp outer edge (2 px soft, tiny corner round) and a crisp window
def rounded_rect(x0, y0, x1, y1, r):
    dx = np.maximum(np.maximum(x0 + r - lx, lx - (x1 - r)), 0)
    dy = np.maximum(np.maximum(y0 + r - ly, ly - (y1 - r)), 0)
    d = np.sqrt(dx * dx + dy * dy) - r
    inside = np.minimum(np.minimum(lx - x0, x1 - lx), np.minimum(ly - y0, y1 - ly))
    return np.where((dx > 0) | (dy > 0), -d, inside)       # signed distance, positive inside


sd_out = rounded_rect(FX, FY, FX + FW, FY + FH, 3.0)
sd_win = rounded_rect(WX, WY, WX + WW, WY + WH, 0.5)
alpha = np.clip(sd_out * S / 1.4 + 0.5, 0, 1) * np.clip(-sd_win * S / 1.0 + 0.5, 0, 1)
# the window's own thin dark edge (the reference shows one): 1.2 units, 35 %
edge = np.clip(1 - np.abs(-sd_win - 0.6) / 0.9, 0, 1) * (sd_win < 0)
paper = paper * (1 - 0.35 * edge[..., None]) + np.float32([62, 56, 50]) * 0.35 * edge[..., None]

out = np.dstack([np.clip(paper, 0, 255).astype(np.uint8), np.clip(alpha * 255, 0, 255).astype(np.uint8)])
Image.fromarray(out, "RGBA").save(f"{OUT}/polaroid_frame.png", optimize=True)
print(f"frame: {OW} x {OH}, paper mean {paper[alpha > 0.99].mean(axis=0).round(1).tolist()}")
