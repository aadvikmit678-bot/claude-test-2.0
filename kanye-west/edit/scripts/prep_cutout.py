"""Kanye West cut out of the photo of "From Rapping" (prep_photo.py), v8.   usage: python3 prep_cutout.py WORK      reads WORK/kanye2026.png, writes WORK/kanye2026-cut.png (1440x1560, with alpha)
The photo stands on real black, so where light falls on him his outline is simply where the light begins. Where he sinks into the black (the back of the head, the beard, under the arm, the dark side of the sleeve)
the outline is drawn by hand on the photo with its shadows lifted. Everything inside is solid, so nothing of the show shines through his face. His jacket is continued below the photo's edge, running into the dark."""
import sys
import cv2
import numpy as np
W, H, DOWN = 1440, 1080, 480
im = cv2.imread(sys.argv[1] + "/kanye2026.png").astype(np.float32); g = im.mean(2)
P = lambda *p: np.int32([p])
# lit: where the photo is brighter than its black; loose specks and the stray cloth behind the elbow stay out
lit = (cv2.GaussianBlur(g, (0, 0), .9) > 7).astype(np.uint8); cv2.fillPoly(lit, P((1202, 760), (1300, 700), (1300, 1000), (1120, 1000), (1150, 926), (1184, 906), (1200, 872), (1198, 836)), 0)
# drawn: the parts that lie in the black but are him
dark = np.zeros((H, W), np.uint8)
for p in (((505, 320), (545, 318), (577, 326), (601, 340), (618, 356), (630, 376), (640, 430), (690, 545), (735, 615), (735, 700), (560, 700), (470, 664), (430, 560), (430, 400), (460, 340)),      # skull, ear, neck, collar
          ((394, 560), (396, 596), (402, 622), (413, 644), (428, 661), (446, 671), (464, 676), (520, 660), (520, 560)),                                                                          # beard
          ((826, 690), (870, 706), (905, 800), (930, 850), (976, 918), (991, 930), (984, 968), (975, 1012), (972, 1046), (970, 1080), (700, 1080), (700, 900), (800, 800)),                     # his side under the arm
          ((940, 612), (985, 628), (1041, 655), (1088, 700), (1136, 758), (1180, 814), (1198, 838), (1199, 868), (1186, 902), (1150, 922), (1000, 920), (930, 800), (905, 700)),                 # the dark side of the sleeve
          ((290, 760), (420, 890), (420, 1080), (200, 1080), (260, 1000)), ((560, 690), (620, 690), (620, 1080), (590, 1080)), ((600, 430), (700, 540), (640, 560), (585, 520))): cv2.fillPoly(dark, P(*p), 1)
m = lit | dark; n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); m = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
gap = np.zeros((H, W), np.uint8); cv2.fillPoly(gap, P((952, 584), (915, 594), (880, 606), (857, 623), (842, 646), (841, 668), (849, 685), (861, 696), (880, 697), (892, 689), (899, 660), (907, 632), (916, 612), (952, 604)), 1)      # through the crook of the arm one sees the show
holes = 1 - m; n, lab, st, _ = cv2.connectedComponentsWithStats(holes, connectivity=4); keep = lab == lab[5, 5]; m[~keep & (gap == 0)] = 1; m[(gap == 1) & (cv2.GaussianBlur(g, (0, 0), .9) < 40)] = 0
# below the photo: the same cloth mirrored down, sides straight on
x = np.vstack([im, im[::-1][1:DOWN + 1]]); m = np.vstack([m, np.repeat(m[-1:], DOWN, 0)]); x[H:][np.arange(DOWN) > H] = 0
# a clean edge: the outline smoothed, drawn in by a pixel; the last pixels take their colour from inside, so no dark line of the old black goes round him
ell = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d)); s = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.6) > .5).astype(np.float32); s = cv2.erode(s, ell(3)); a = cv2.GaussianBlur(s, (0, 0), 1.05)
inner = cv2.erode(s, ell(7)); w = cv2.GaussianBlur(inner, (0, 0), 3)[..., None]; rim = np.clip(1 - cv2.GaussianBlur(inner, (0, 0), 1.2), 0, 1)[..., None]; x = x * (1 - rim * .75) + cv2.GaussianBlur(x * inner[..., None], (0, 0), 3) / np.maximum(w, 1e-3) * rim * .75
cv2.imwrite(sys.argv[1] + "/kanye2026-cut.png", np.dstack([np.clip(x, 0, 255), a * 255]).round().astype(np.uint8)); print("wrote kanye2026-cut.png, he covers %.1f%% of the photo" % (100 * a[:H].mean()))
