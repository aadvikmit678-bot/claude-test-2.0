"""Lewis Hamilton cut out of the user's group photo (assets/img/paddock-color.png), with the helmet in front of him,
for the Palmer edit's Zuckerberg (XLIDES) cut-out effect on "nobody had won more" (scripts/build_open.py).

The cut-out model (hyperframes remove-background) finds every driver in the photo with clean edges against the
background but cannot pick one person, so:
  - its matte of the whole photo is kept inside an outline traced around Hamilton (where he touches Norris, Sainz,
    Alonso, Verstappen and the trophy);
  - the saturated suits behind and beside him (Norris's orange, Sainz's red, Alonso's green) are taken out of that
    outline by colour, so his braids and hand keep their own edges;
  - his helmet, in front of his knees, comes from a second model pass on a crop around it and joins the shape;
  - the largest piece is kept, holes filled, edges smoothed.

Writes assets/img/paddock-ham-matte.png (8-bit alpha, the photo's size). Run from max-verstappen/edit:
    python3 scripts/ham_cutout.py --work <scratch dir>
"""
import argparse
import os
import subprocess

import cv2
import numpy as np
from PIL import Image

SRC = "assets/img/paddock-color.png"
OUT = "assets/img/paddock-ham-matte.png"
CLI = ["node", os.path.expanduser("~/.claude/skills/hyperframes/scripts/plugin-cli.mjs")]

# Hamilton's outline in the photo's pixels (1086 x 1448), clockwise from the top of his head: his hair (Norris
# behind), the face and the hand on his chin, the watch, the forearm to the elbow (Verstappen's sleeve), the
# trophy's left edge, the helmet's right side and bottom, the table top over his shin, the leg's left edge, the
# hand on the armrest, the sleeve's top edge (Alonso above it), the braids (Sainz behind).
OUTLINE = [
    (395, 600), (412, 586), (440, 579), (466, 581), (489, 591), (500, 610), (503, 640), (503, 668), (508, 690),
    (530, 701), (549, 712), (562, 735), (586, 750), (592, 792),
    (560, 800), (538, 806), (552, 840), (572, 900), (578, 990), (556, 1030), (546, 1060),
    (548, 1142), (340, 1142), (300, 1140),
    (262, 1140), (256, 1100), (256, 1000), (258, 935),
    (200, 928), (150, 928), (118, 905), (118, 830), (122, 786),
    (150, 768), (200, 742), (260, 728), (300, 718), (340, 710),
    (365, 702), (380, 690), (378, 660), (381, 628), (388, 610),
]
HELMET_BOX = (300, 960, 600, 1180)     # the crop the helmet is cut out of (x0, y0, x1, y1)


def remove_bg(src, dst):
    if not os.path.exists(dst):
        subprocess.run(CLI + ["remove-background", src, "-o", dst], check=True, capture_output=True)
    return np.asarray(Image.open(dst).convert("RGBA"))[..., 3].astype(np.float32) / 255.0


def suit_colours(img):
    """Where the neighbours' suits are: Norris's orange, Sainz's red, Alonso's green. Measured in the photo: his skin
    is hue 11-30 with chroma up to 0.55; Norris's orange is hue 11-34 with chroma ~0.76; Sainz's red is hue ~356
    with saturation ~0.92; Alonso's green is hue ~165."""
    x = img.astype(np.float32) / 255.0
    mx, mn = x.max(axis=2), x.min(axis=2)
    chroma = mx - mn
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    hue = hsv[..., 0] * 360.0 / 255.0
    sat = hsv[..., 1] / 255.0
    red = ((hue > 330) | (hue < 8)) & (sat > 0.7) & (chroma > 0.25)
    orange = (hue >= 8) & (hue < 48) & (chroma > 0.62)
    green = (hue > 95) & (hue < 200) & (chroma > 0.12)
    return red | orange, green


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--preview", help="also write an overlay of the cut-out here")
    args = ap.parse_args()
    os.makedirs(args.work, exist_ok=True)

    img = np.asarray(Image.open(SRC).convert("RGB"))
    h, w = img.shape[:2]
    people = remove_bg(SRC, os.path.join(args.work, "full_cut.png"))

    region = np.zeros((h, w), np.uint8)
    cv2.fillPoly(region, [np.array(OUTLINE, np.int32)], 1)
    warm, green = suit_colours(img)
    yy, xx = np.mgrid[0:h, 0:w]
    off = (warm & (yy < 760)) | (green & (xx < 230))              # by the head, and by the hand on the armrest
    ham = (people > 0.5) & (region > 0) & ~off

    x0, y0, x1, y1 = HELMET_BOX
    crop = os.path.join(args.work, "helmet_src.png")
    Image.fromarray(img[y0:y1, x0:x1]).save(crop)
    hel = remove_bg(crop, os.path.join(args.work, "helmet_cut.png"))
    helmet = np.zeros((h, w), bool)
    helmet[y0:y1, x0:x1] = hel > 0.5
    helmet &= yy < 1146                                           # it stops at the table top

    m = (ham | helmet).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    m = (lab == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    filled = np.zeros_like(m)
    cv2.drawContours(filled, cs, -1, 1, -1)                       # no holes
    soft = cv2.GaussianBlur(filled.astype(np.float32), (0, 0), 0.9)
    Image.fromarray((soft * 255 + 0.5).astype(np.uint8)).save(OUT)
    print("wrote", OUT, "area", int(filled.sum()), "bbox", cv2.boundingRect(filled))

    if args.preview:
        v = img.astype(np.float32)
        a = soft[..., None]
        ov = v * (0.35 + 0.65 * a) + np.array([255, 40, 160], np.float32) * (1 - a) * 0.25
        cv2.polylines(ov, [np.array(OUTLINE, np.int32)], True, (0, 255, 255), 1)
        Image.fromarray(ov.clip(0, 255).astype(np.uint8)).save(args.preview)


if __name__ == "__main__":
    main()
