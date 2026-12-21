"""Contact sheets of a folder of photos, each tile labelled with its file name (wrapped). usage: DIR OUTPREFIX"""
import glob
import os
import sys
import textwrap

from PIL import Image, ImageDraw, ImageOps

d, pre = sys.argv[1], sys.argv[2]
fs = sorted(f for f in glob.glob(f"{d}/*") if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))
TW, TH, COLS, ROWS = 300, 220, 6, 4
per = COLS * ROWS
for s in range(0, len(fs), per):
    chunk = fs[s:s + per]
    im = Image.new("RGB", (COLS * (TW + 6), ((len(chunk) + COLS - 1) // COLS) * (TH + 40)), "white")
    dr = ImageDraw.Draw(im)
    for n, f in enumerate(chunk):
        x, y = (n % COLS) * (TW + 6), (n // COLS) * (TH + 40)
        try:
            t = Image.open(f).convert("RGB")
            w, h = t.size
            t.thumbnail((TW, TH))
            im.paste(t, (x + (TW - t.size[0]) // 2, y + 40 + (TH - t.size[1]) // 2))
            lab = f"{os.path.basename(f)[:110]} [{w}x{h}]"
        except Exception as e:
            lab = f"{os.path.basename(f)} UNREADABLE"
        dr.multiline_text((x + 2, y + 2), "\n".join(textwrap.wrap(lab, 50)[:3]), fill="black", spacing=1)
    im.save(f"{pre}_{s // per + 1:02d}.jpg", quality=80)
    print(f"{pre}_{s // per + 1:02d}.jpg", len(chunk))
