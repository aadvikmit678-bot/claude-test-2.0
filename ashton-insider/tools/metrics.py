#!/usr/bin/env python3
"""Lay out every line of type with HarfBuzz and Inter ExtraBold, so each sits where the brief puts it (section 5):
x is the left edge of the first glyph's ink (or the ink's centre for centred lines), y the baseline. Writes
shared/text.json: per text item its SVG origin and words; per plane the SVG layers' local rects.

Run: python3 -I tools/metrics.py
"""
import io
import json
import os

import uharfbuzz as hb
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
FONT = f"{ROOT}/assets/fonts/Inter-ExtraBold.woff2"

tt = TTFont(FONT)
buf = io.BytesIO()
tt.flavor = None
tt.save(buf)
face = hb.Face(buf.getvalue())
font = hb.Font(face)
UPM = face.upem


def shape(text, size, ls_em):
    """per glyph: (char index, pen x, ink x0, ink x1, ink top, ink bottom) in px, pen starting at 0"""
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font, b, {"liga": False, "clig": False, "dlig": False})    # letter-spacing turns these off in Chrome
    k = size / UPM
    ls = ls_em * size
    out, pen = [], 0.0
    for info, pos in zip(b.glyph_infos, b.glyph_positions):
        ext = font.get_glyph_extents(info.codepoint)
        x0 = pen + (pos.x_offset + ext.x_bearing) * k
        x1 = x0 + ext.width * k
        top, bot = -ext.y_bearing * k, -(ext.y_bearing + ext.height) * k     # y down: top < 0 above the baseline
        if ext.width:
            out.append((info.cluster, pen, x0, x1, top, bot))
        pen += pos.x_advance * k + ls
    return out


def item(id_, plane, text, size, ls_em, y, x=None, cx=None, words=None, color="red", align="left"):
    g = shape(text, size, ls_em)
    ink0, ink1 = min(q[2] for q in g), max(q[3] for q in g)
    top, bot = min(q[4] for q in g), max(q[5] for q in g)
    ox = (x - ink0) if x is not None else (cx - (ink0 + ink1) / 2)
    spans, i = [], 0
    for w in (words or text.split(" ")):
        j = text.index(w, i)
        spans.append([w, j, j + len(w)])
        i = j + len(w)
    return {"id": id_, "plane": plane, "text": text, "size": size, "ls": round(ls_em * size, 4), "x": round(ox, 3),
            "y": y, "color": color, "words": spans,
            "ink": [round(ox + ink0, 2), round(y + top, 2), round(ox + ink1, 2), round(y + bot, 2)]}


ITEMS = [
    item("cap0", "card", "he’s been so", 87, -0.03, 198.9, cx=0, color="caption"),
    item("cap1", "card", "early to", 87, -0.03, 198.9, cx=0, color="caption"),
    item("cap2", "card", "generational", 87, -0.03, 198.9, cx=0, color="caption"),
    item("cap3", "card", "companies", 87, -0.03, 198.9, cx=0, color="caption"),
    item("kick1", "skype", "it almost feels like", 76, -0.0298, -617.95, x=-326.3),
    item("kick2", "skype", "insider", 124.9, -0.0254, -511.4, x=-326.3),
    item("kick3", "skype", "trading", 128.1, -0.0321, -412.6, x=-154.6),
]
for brand in ("skype", "spotify", "uber", "airbnb"):
    ITEMS.append(item(f"label_{brand}", brand, f"{brand}.", 165.9, -0.0248, 710.3, cx=-8.55, words=[f"{brand}."]))

# one SVG layer per group of type on a plane, its rect the ink's box plus a margin
GROUPS = {("card", "captions"): ["cap0", "cap1", "cap2", "cap3"], ("skype", "kicker"): ["kick1", "kick2", "kick3"]}
for brand in ("skype", "spotify", "uber", "airbnb"):
    GROUPS[(brand, "label")] = [f"label_{brand}"]
by_id = {it["id"]: it for it in ITEMS}
layers = {}
M = 24
for (plane, key), ids in GROUPS.items():
    x0 = min(by_id[i]["ink"][0] for i in ids) - M
    y0 = min(by_id[i]["ink"][1] for i in ids) - M
    x1 = max(by_id[i]["ink"][2] for i in ids) + M
    y1 = max(by_id[i]["ink"][3] for i in ids) + M
    layers.setdefault(plane, []).append({"key": key, "rect": [round(x0, 2), round(y0, 2), round(x1 - x0, 2), round(y1 - y0, 2)],
                                         "items": ids})

json.dump({"font": {"file": "assets/fonts/Inter-ExtraBold.woff2", "family": "InterXB", "weight": 800, "upm": UPM},
           "items": ITEMS, "layers": layers}, open(f"{ROOT}/shared/text.json", "w"), indent=1)
for it in ITEMS:
    print(f"{it['id']:14s} {it['text']!r:24s} origin x {it['x']:9.2f}  ink {it['ink']}")
for p, ls in layers.items():
    for l in ls:
        print(f"layer {p}/{l['key']}: rect {l['rect']}")
