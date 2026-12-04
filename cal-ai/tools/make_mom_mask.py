"""The mom's silhouette in the mom shot (assets/clips/mom.mp4 at 2.6 s, the punch-in), for the white flicker
on her (the team's note: "a quick white flash / flicker on the silhouette of the mom to highlight her").

Usage (from cal-ai/):  python3 -I tools/make_mom_mask.py
Writes assets/img/mom_glow.png: her silhouette in warm white with a feathered edge, transparent elsewhere,
1920x1080 so it sits on the shot pixel for pixel (the shot is a photo on a desk: it barely moves).
"""
import os

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECT = (900, 395, 268, 525)   # around her, by hand (x, y, w, h)

cap = cv2.VideoCapture(os.path.join(HERE, "assets", "clips", "mom.mp4"))
cap.set(cv2.CAP_PROP_POS_FRAMES, 78)
ok, im = cap.read()
# hints: outside the box is background; inside it, Seth's black shirt and the bare white wall are probably
# background and her face and top are foreground
x, y, w, h = RECT
mask = np.full(im.shape[:2], cv2.GC_BGD, np.uint8)
mask[y:y + h, x:x + w] = cv2.GC_PR_FGD
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
lum, sat = hsv[..., 2].astype(int), hsv[..., 1].astype(int)
box = np.zeros(im.shape[:2], bool)
box[y:y + h, x:x + w] = True
mask[box & (lum < 70)] = cv2.GC_PR_BGD                       # the black shirt
mask[box & (lum > 225) & (sat < 25)] = cv2.GC_PR_BGD         # the white wall
cv2.ellipse(mask, (1022, 462), (52, 62), 0, 0, 360, int(cv2.GC_FGD), -1)    # her face
cv2.rectangle(mask, (950, 640), (1100, 760), int(cv2.GC_FGD), -1)          # her top
bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(im, mask, None, bgd, fgd, 10, cv2.GC_INIT_WITH_MASK)
fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
fg[(lum > 215) & (sat < 30)] = 0          # no bare wall
fg[880:] = 0                              # the flash is on her, down to her hands
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
# keep the largest piece, fill its holes, soften the edge
n, lab, stats, _ = cv2.connectedComponentsWithStats(fg)
big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
fg = np.where(lab == big, 255, 0).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
cnts, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
fg = np.zeros_like(fg)
cv2.drawContours(fg, cnts, -1, 255, -1)
alpha = cv2.GaussianBlur(fg, (0, 0), 3)
out = np.zeros((im.shape[0], im.shape[1], 4), np.uint8)
out[..., 0], out[..., 1], out[..., 2] = 236, 248, 251      # #FBF8EC in BGR
out[..., 3] = alpha
cv2.imwrite(os.path.join(HERE, "assets", "img", "mom_glow.png"), out)
print("mom_glow.png; silhouette px", int((fg > 0).sum()))
