#!/usr/bin/env python3
"""Write index.html and compositions/*.html for the Palmer Luckey / Anduril film (1920x1080, 30 fps, 391 frames).

The pictures are baked per scene by tools/prep.py (assets/bg/<scene>.mp4). Everything drawn over them is here, as
HTML and SVG, frame-exact to the reference (positions measured on its 736x414 frames, x2.6087): the reticle, the
doodles, the code, the seal ring and the map letters, the file text and its dotted bracket, the focus brackets, the
blueprint lines, the beam's numbers, the face-tracking circle, the targeting HUDs, the halftone grid, the CCTV labels,
the jet marks, the document viewer, the X-ray call-outs, the drone's REC screen, the targets on white, the device HUD
with its running timecode, ANDURIL.COM, the billing line, the ID panel and the fingerprint marks.

Every HUD layer is one timed clip per frame range: a negative frame gets its own dark copy, so nothing is filtered.
The only animation is the tracking circle (122-144), set frame by frame on the scene's GSAP timeline.

usage: python3 tools/build.py [--variant color]
  --variant color writes the same film into ../palmer-anduril-color, whose assets/bg holds the colour backgrounds
"""
import math
import os
import random
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
FPS = 30
VARIANT = sys.argv[sys.argv.index("--variant") + 1] if "--variant" in sys.argv else "bw"
if VARIANT == "color":              # the colour film keeps v1's shot table (the stage photo at 122-144)
    from shots_color import SCENES, TOTAL  # noqa: E402
else:
    from shots import SCENES, TOTAL  # noqa: E402
OUT = ROOT if VARIANT == "bw" else os.path.join(os.path.dirname(ROOT), "palmer-anduril-color")
WHITE, DARK, CC = "#F1F3F7", "#0A0D14", "currentColor"
FONTS = {"mono": "'IBM Plex Mono', monospace", "jet": "'JetBrains Mono', monospace", "cond": "'Oswald', sans-serif",
         "sans": "'Inter', sans-serif", "geo": "'Montserrat', sans-serif", "serif": "'EB Garamond', serif"}


def sec(k):
    return f"{k / FPS:.4f}"


# ------------------------------------------------------------------ SVG pieces, 1920x1080 user units, in currentColor
def line(x1, y1, x2, y2, w=3, c=CC, dash=None, op=1.0):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{c}" stroke-width="{w}" opacity="{op}"{d}/>'


def poly(pts, w=3, c=CC, op=1.0, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    p = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    return f'<polyline points="{p}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{op}"{d}/>'


def circle(cx, cy, r, w=3, c=CC, op=1.0, dash=None, fill="none"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="{fill}" stroke="{c}" stroke-width="{w}" opacity="{op}"{d}/>'


def dot(cx, cy, r=6, c=CC, op=1.0):
    return f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="{c}" opacity="{op}"/>'


def rect(x, y, w, h, sw=2, c=CC, fill="none", op=1.0):
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{fill}" stroke="{c}" stroke-width="{sw}" opacity="{op}"/>'


def box(x, y, w, h, c=CC, op=1.0):
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{c}" opacity="{op}"/>'


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=18, font="mono", c=CC, anchor="start", ls=0.06, op=1.0, weight=400, extra=""):
    return (f'<text x="{x:.0f}" y="{y:.0f}" class="f-{font}" style="font-size:{size}px;font-weight:{weight};letter-spacing:{ls}em" '
            f'fill="{c}" text-anchor="{anchor}" opacity="{op}" {extra}>{esc(s)}</text>')


def plus(x, y, s=20, w=3, c=CC, op=1.0):
    return line(x - s, y, x + s, y, w, c, op=op) + line(x, y - s, x, y + s, w, c, op=op)


def corners(x0, y0, x1, y1, arm=52, w=4, c=CC, op=1.0, which="tl tr bl br"):
    out = []
    if "tl" in which:
        out.append(poly([(x0, y0 + arm), (x0, y0), (x0 + arm, y0)], w, c, op))
    if "tr" in which:
        out.append(poly([(x1 - arm, y0), (x1, y0), (x1, y0 + arm)], w, c, op))
    if "bl" in which:
        out.append(poly([(x0, y1 - arm), (x0, y1), (x0 + arm, y1)], w, c, op))
    if "br" in which:
        out.append(poly([(x1 - arm, y1), (x1, y1), (x1, y1 - arm)], w, c, op))
    return "".join(out)


def arcs(cx, cy, r, w=4, c=CC, op=1.0, spans=((20, 70), (110, 160), (200, 250), (290, 340))):
    out = []
    for a0, a1 in spans:
        x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
        x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
        out.append(f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 0 1 {x1:.1f},{y1:.1f}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{op}"/>')
    return "".join(out)


# ------------------------------------------------------------------ a scene
CSS = ("#root{position:absolute;inset:0;overflow:hidden;background:#05070C;}"
       ".full{position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover;}"
       ".hud{position:absolute;left:0;top:0;width:1920px;height:1080px;}"
       ".hud svg{position:absolute;left:0;top:0;overflow:visible;}"
       ".diff{mix-blend-mode:difference;}"
       + "".join(f".f-{k}{{font-family:{v};}}" for k, v in FONTS.items()))


class Comp:
    def __init__(self, cid, f0, f1):
        self.id, self.f0, self.f1 = cid, f0, f1
        self.body, self.sets, self.n = [], [], 0

    def uid(self, p):
        self.n += 1
        return f"{self.id.replace('c_', '')}-{p}{self.n}"

    def svg(self, k0, k1, inner, color=WHITE, z=20, style="", cls="", sid=None):
        """an SVG layer over the picture for global frames [k0, k1)"""
        i = self.uid("h")
        self.body.append(f'<div id="{i}" class="clip hud {cls}" data-start="{sec(k0 - self.f0)}" data-duration="{sec(k1 - k0)}" '
                         f'data-track-index="2" data-layout-allow-overflow data-layout-allow-overlap data-layout-ignore style="z-index:{z};{style}">'
                         f'<svg id="{sid or i + "s"}" viewBox="0 0 1920 1080" width="1920" height="1080" style="color:{color};">'
                         f'{inner}</svg></div>')
        return i

    def img(self, k0, k1, src, style, z=21):
        i = self.uid("i")
        self.body.append(f'<img id="{i}" class="clip" src="{src}" alt="" data-start="{sec(k0 - self.f0)}" data-duration="{sec(k1 - k0)}" '
                         f'data-track-index="3" data-layout-allow-overflow style="position:absolute;z-index:{z};{style}">')
        return i

    def set(self, sel, props, k):
        self.sets.append((k, f'tl.set("{sel}", {props}, {sec(k - self.f0)});'))

    def html(self):
        dur = self.f1 - self.f0
        bg = (f'<video id="{self.id.replace("c_", "")}-bg" class="clip full" src="assets/bg/{self.id}.mp4" data-start="0" '
              f'data-duration="{sec(dur)}" data-media-start="0" data-track-index="1" muted playsinline style="z-index:1;"></video>')
        out = [f"<template>\n<style>{CSS}</style>",
               f'<div id="root" data-composition-id="{self.id}" data-width="1920" data-height="1080" data-duration="{sec(dur)}">',
               bg] + self.body + ["</div>", "<script>", "(function () {", "  const tl = gsap.timeline({ paused: true });"]
        out += ["  " + s for _, s in sorted(self.sets, key=lambda x: x[0])]
        out += [f'  tl.set({{}}, {{}}, {sec(dur)});', f'  window.__timelines = window.__timelines || {{}};',
                f'  window.__timelines["{self.id}"] = tl;', "})();", "</script>", "</template>"]
        return "\n".join(out) + "\n"


C = {cid: Comp(cid, f0, f1) for cid, f0, f1 in SCENES}


def hud(k0, k1, inner, **kw):
    """a layer for global frames [k0, k1), split at scene boundaries"""
    ids = [c.svg(max(k0, c.f0), min(k1, c.f1), inner, **kw) for c in C.values() if max(k0, c.f0) < min(k1, c.f1)]
    return ids[0]


def flips(k0, k1, inner, dark=(), hidden=()):
    """one layer per run of frames: white, dark on the negative frames, nothing on the hidden ones"""
    run, kind = k0, None
    for k in range(k0, k1 + 1):
        kk = None if k == k1 else "hide" if k in hidden else DARK if k in dark else WHITE
        if k == k0:
            kind = kk
            continue
        if kk != kind:
            if kind != "hide":
                hud(run, k, inner, color=kind)
            run, kind = k, kk


def watermark(k0, k1):
    hud(k0, k1, text(960, 1052, "anduril.com", 14, "sans", CC, "middle", 0.04, 0.55))


# ================================================================== 0-37
# 0-1 the reticle: a ring 853 px round centred below the frame, two ticks, a cross
hud(0, 2, circle(1010, 861, 853, 5) + line(78, 762, 209, 762, 5) + line(1743, 762, 1873, 762, 5) + plus(973, 749, 47, 5))
# 9 the sketched doodles over the silhouette (difference: white on the dark parts, dark on the light)
_r = random.Random(9)
dood = [poly([(39 + i * 9, 62 + 14 * math.sin(i * 1.3) + _r.uniform(-4, 4)) for i in range(28)], 4)]
dood.append("".join(f'<ellipse cx="1772" cy="{120 + j * 28}" rx="{90 - j * 3}" ry="22" fill="none" stroke="{CC}" stroke-width="3" '
                    f'transform="rotate(-18 1772 {120 + j * 28})"/>' for j in range(10)))
dood.append("".join(line(1426 + (j % 2) * 30, 60 + j * 24, 1456 - (j % 2) * 30, 84 + j * 24, 3) for j in range(30)))
dood.append(line(1426, 60, 1426, 790, 3) + line(1456, 60, 1456, 790, 3))
dood.append("".join(line(391 + j * 22 + _r.uniform(-4, 4), 783, 391 + j * 22 + _r.uniform(-4, 4), 1070, 4) for j in range(17)))
for (x0, y0, x1, y1) in ((0, 313, 209, 783), (1670, 417, 1920, 783)):
    dood.append(rect(x0, y0, x1 - x0, y1 - y0, 3) + "".join(line(x0, y0 + j * 52, x1, y0 + j * 52, 3) for j in range(1, 9))
                + "".join(line(x0 + j * 60, y0, x0 + j * 60, y1, 3) for j in range(1, 4)))
dood.append(f'<ellipse cx="58" cy="235" rx="40" ry="52" fill="none" stroke="{CC}" stroke-width="3"/>')
hud(9, 10, "".join(dood), cls="diff")
# 17-18 the code on the cloud, the cross, the dotted rule, "180°  T2.0", the little waveform
code = ["var lattice = new Lattice.Mesh(assets);", "lattice.fuse(sensors, ['EO/IR', 'RADAR']);",
        "track.classify(target, 0.97);", "var effector = lattice.task('ROADRUNNER');"]
hud(17, 19, "".join(text(900, 430 + i * 30, s, 16, op=0.85) for i, s in enumerate(code)) + plus(965, 560, 18, 2)
    + line(1278, 313, 1278, 730, 3, dash="3 12") + text(235, 861, "180°", 17, weight=700) + text(330, 861, "T2.0", 17, weight=700)
    + poly([(1552 + i * 8, 913 - 18 * math.exp(-((i - 9) / 3) ** 2) * math.sin(i)) for i in range(22)], 2)
    + line(1474, 91, 1722, 91, 2))
watermark(19, 32)

# ================================================================== 37-87
# 37-39 the seal, centred as the reference's: Anduril's mark (baked) in a ring with its name; map lines and the
# state letters where the reference has its letters (AX, BA, CE, AP, BE, 3, 5, 8, 7, 702); 39 adds a big 8
def ring(pid):
    return (circle(965, 545, 352, 7) + circle(965, 545, 290, 3)
            + f'<defs><path id="{pid}" d="M965,545 m-322,0 a322,322 0 1,1 644,0 a322,322 0 1,1 -644,0"/></defs>'
            + f'<text class="f-geo" style="font-size:34px;font-weight:700;letter-spacing:0.3em" fill="{CC}">'
              f'<textPath href="#{pid}" startOffset="2%">ANDURIL INDUSTRIES • COSTA MESA • CALIFORNIA •</textPath></text>')



mapl = (poly([(1200, 0), (1260, 40), (1330, 30), (1400, 90), (1520, 60), (1600, 150), (1690, 120), (1760, 240), (1820, 300)], 2, op=0.6)
        + poly([(0, 470), (60, 420), (150, 400)], 2, op=0.6) + line(1250, 1040, 1570, 930, 2, op=0.7) + line(1700, 900, 1740, 1040, 2, op=0.7)
        + line(1730, 900, 1830, 1000, 2, op=0.7) + line(1730, 900, 1900, 960, 2, op=0.5) + line(110, 960, 270, 870, 2, op=0.6)
        + rect(560, 600, 160, 170, 2, op=0.35) + rect(600, 640, 90, 100, 2, op=0.3) + rect(1860, 470, 60, 80, 2, op=0.5))
letters = (text(-20, 710, "CA", 110, "sans") + text(1730, 540, "TX", 82, "sans") + text(1790, 280, "OH", 110, "sans")
           + text(1800, 890, "VA", 96, "sans") + text(1170, 990, "DC", 96, "sans") + text(250, 960, "3", 82, "sans")
           + text(1570, 950, "5", 69, "sans") + text(1760, 880, "7", 82, "sans") + text(1676, 890, "8", 69, "sans")
           + text(1676, 780, "8", 40, "sans", op=0.8) + text(580, 340, "702", 40))
hud(37, 39, ring("ringp1") + mapl + letters)
hud(39, 40, ring("ringp2") + mapl + letters + text(1560, 790, "8", 315, "sans", op=0.85) + text(1690, 790, "9", 46, "sans"))
# 47-61 the mark huge (baked) with "Program / File No." (the reference's "Bureau / File No."), the dotted bracket, two dots
hud(47, 62, text(536, 280, "Program", 42, "serif", weight=700, ls=0) + text(536, 326, "File No.", 42, "serif", weight=700, ls=0)
    + line(99, 360, 99, 962, 3, dash="2 9") + line(99, 962, 743, 962, 3, dash="2 9")
    + "".join(circle(x, y, 6, 2) for x, y in ((99, 360), (99, 660), (99, 962), (420, 962), (743, 962)))
    + dot(1072, 946, 8) + dot(1104, 946, 8))
# 80-81 focus brackets on the pilot; 84 the whip with brackets, the broken ring and the file line
hud(80, 82, corners(154, 76, 1763, 963, 52, 4) + corners(532, 271, 1388, 910, 52, 4))
hud(84, 85, corners(151, 89, 1767, 989, 117, 5) + corners(522, 292, 1396, 783, 70, 5) + arcs(960, 535, 149, 5)
    + text(960, 527, "COSTA MESA FIELD OFFICE DEFENSE", 36, "sans", CC, "middle", 0.12, 0.8)
    + text(960, 581, "AND AUTONOMOUS SYSTEMS FILES", 36, "sans", CC, "middle", 0.12, 0.8))

# ================================================================== 87-122
# 87-96 the blueprint over Palmer in his workshop: boxes, leaders, labels (faint over the two smeared frames)
_r = random.Random(87)
bp, boxes = [], []
for _ in range(64):
    side = _r.random()
    x = _r.uniform(0, 600) if side < 0.45 else _r.uniform(1300, 1880) if side < 0.9 else _r.uniform(600, 1300)
    y = _r.uniform(20, 1040)
    w, h = _r.choice([(52, 31), (40, 24), (66, 38), (30, 18)])
    boxes.append((x, y, w, h))
    bp.append(rect(x, y, w, h, 2))
    if _r.random() < 0.6:
        bp.append(rect(x + 6, y + 6, w * 0.4, h * 0.35, 1.5))
    if _r.random() < 0.5:
        bp.append(text(x, y - 6, f"{_r.randint(1, 99):02d}-{_r.randint(100, 999)}", 11, op=0.9))
for i in range(0, len(boxes) - 1, 2):
    (x0, y0, w0, h0), (x1, y1, w1, h1) = boxes[i], boxes[i + 1]
    bp.append(poly([(x0 + w0, y0 + h0 / 2), (x0 + w0 + 30, y0 + h0 / 2), (x0 + w0 + 30, y1 + h1 / 2), (x1, y1 + h1 / 2)], 2, op=0.85))
for x in (210, 470, 1360, 1610, 1830):
    bp.append(line(x, 0, x, 1080, 2, op=0.7))
hud(87, 89, "".join(bp), style="opacity:0.35;")
hud(89, 97, "".join(bp))
# 105-109 the beam's numbers, wide and ghosted (the reference's "<2067-4566/12>"), the file tag, the arrow; 107-109 a rule
num = "<2017-0606/14>"
hud(105, 110, f'<rect x="262" y="652" width="44" height="34" rx="7" fill="none" stroke="{CC}" stroke-width="4"/>'
    + text(318, 690, ">", 40, "jet", op=0.9)
    + text(414, 720, num, 72, "jet", op=0.2, ls=0.36) + text(400, 720, num, 72, "jet", op=0.5, ls=0.36)
    + f'<rect x="1490" y="660" width="26" height="20" rx="4" fill="none" stroke="{CC}" stroke-width="3"/>'
    + text(1528, 680, ":CONT.0606-2017", 22, op=0.85) + text(1600, 732, "2017", 46, "jet", op=0.25, ls=0.2)
    + text(1528, 806, ">", 40, op=0.9))
hud(107, 110, line(365, 0, 365, 1080, 2, op=0.45))
# 117-118 the striped tab, the top rule with its marks, the ticks at the bottom; the site address
hud(117, 119, "".join(line(112 + i * 16, 294, 124 + i * 16, 260, 3) for i in range(20))
    + line(202, 110, 1452, 110, 2, op=0.55) + line(272, 86, 312, 86, 2, op=0.7) + text(1142, 146, "g", 16, op=0.7)
    + "".join(box(1452 + i * 12, 80, 8, 10, op=0.8) for i in range(4)) + text(1632, 92, "c", 16, op=0.7)
    + text(1832, 90, "0617", 14, op=0.7) + box(1566, 170, 8, 8, op=0.8)
    + "".join(plus(x, 958, 7, 2, op=0.7) for x in (1432, 1530, 1700, 1812)) + line(1600, 958, 1620, 958, 2, op=0.7))
watermark(117, 122)

# ================================================================== 122-169
# 122-144 the tracking HUD on a Bolt drone crossing the ridge, as the reference's on its subject: 122-134 the ring with the
# two sayings on its line and the file number (124, the negative, has it dark); 135-136 only the number; 137-144 the
# targeting ring with the side labels and dots, the number half wiped. The rings follow the drone: its silhouette found
# frame by frame on the baked picture (dark blob clear of the ridge), the frames where it crosses the ridge interpolated.
tr = C["c_track"]
TRACK = {122: (1106, 645), 123: (1106, 645), 124: (1113, 650), 125: (1120, 654), 126: (1128, 659), 127: (1135, 664),
         128: (1142, 668), 129: (1149, 673), 130: (1156, 678), 131: (1164, 682), 132: (1171, 687), 133: (1178, 692),
         134: (1164, 696), 135: (1147, 701), 136: (1147, 701), 137: (1128, 705), 138: (1102, 709), 139: (1054, 713),
         140: (1029, 713), 141: (1029, 713), 142: (1030, 710), 143: (1035, 705), 144: (1040, 700)}


# the colour film (v1): the stage photo, the rings on Palmer's face as the photograph pushes in, drawn plainly
FACE_V1 = [(122, 835, 525), (133, 855, 540), (137, 862, 545), (144, 875, 552)]
RINGS = "" if VARIANT == "color" else "diff"


def face(k):
    if VARIANT != "color":
        return TRACK[k]
    for (k0, x0, y0), (k1, x1, y1) in zip(FACE_V1, FACE_V1[1:]):
        if k0 <= k <= k1:
            p = (k - k0) / (k1 - k0)
            return x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    return FACE_V1[-1][1:]


ID = "199209190"
tr.svg(122, 135, f'<g id="trkA">{circle(0, 0, 750, 2, op=0.45, dash="2 9")}{circle(0, 0, 200, 2, op=0.85)}{dot(0, 0, 9)}'
       f'{text(-766, 7, "MASTERY IN HARDWARE", 20, "sans", op=0.9, ls=0.08)}{text(470, 7, "PATIENCE   IS   KEY", 20, "sans", op=0.9, ls=0.08)}'
       f'{poly([(-60, 300), (40, 540), (-170, 540), (-60, 300)], 2, op=0.35)}</g>'
       f'{text(60, 984, ID, 34, "sans", weight=700, ls=0.02)}', sid="trkA-svg", cls=RINGS)
tr.svg(135, 137, text(60, 984, ID, 34, "sans", weight=700, ls=0.02), cls=RINGS)
tr.svg(137, 145, f'<g id="trkB">{circle(0, 0, 630, 2, op=0.5, dash="8 10")}{circle(0, 0, 200, 2, op=0.85)}{dot(0, 0, 9)}</g>'
       f'{text(432, 46, "ORIGIN", 18, "sans", op=0.85)}{text(432, 126, "OCULUS", 18, "sans", op=0.85)}'
       f'{text(1836, 126, "ANDURIL", 18, "sans", op=0.85)}{dot(436, 652, 9)}{dot(436, 766, 9)}'
       f'<text x="60" y="984" class="f-sans" style="font-size:34px;font-weight:700;letter-spacing:0.02em" fill="{CC}">'
       f'<tspan opacity="0">{ID[:5]}</tspan>{ID[5:]}</text>', cls=RINGS)
for k in range(122, 145):
    if k in (135, 136):
        continue
    x, y = face(k)
    tr.set("#trkA" if k < 135 else "#trkB", f'{{ attr: {{ transform: "translate({x:.1f} {y:.1f})" }} }}', k)
# (the rings are drawn in difference: dark over the bright sky, white over the ridge, inverted on the negative frame;
# the colour film's photo is dark, so there they are plain white, dark on its negative frame)
if VARIANT == "color":
    tr.set("#trkA-svg", f"{{ color: '{DARK}' }}", 124)
    tr.set("#trkA-svg", f"{{ color: '{WHITE}' }}", 125)
# 147-156 the targeting HUD over the Ghost drone (dark on the two negative frames); 154 the scope
ghost = (circle(1000, 420, 631, 2, op=0.55) + circle(1000, 420, 196, 3) + dot(1000, 420, 8) + dot(428, 647, 6) + dot(428, 762, 6)
         + text(727, 37, "ANDURIL GHOST-X", 16) + text(433, 47, "ROTOR", 15, op=0.8) + text(433, 125, "LINK", 15, op=0.8)
         + text(976, 37, "▶ 17", 16) + corners(1745, 99, 1824, 991, 79, 4, which="tr br") + line(417, 824, 1920, 824, 2, op=0.5))
flips(147, 157, ghost, dark=(152, 153), hidden=(154,))
hud(154, 155, circle(918, 600, 697, 2, op=0.75) + circle(918, 1290, 700, 2, op=0.6) + circle(918, 188, 156, 2) + line(918, 78, 918, 991, 2)
    + dot(918, 188, 9) + dot(918, 600, 9)
    + "".join(text(918, 832 + i * 30, s, 24, anchor="middle") for i, s in
              enumerate(["FROM A GARAGE", "IN LONG BEACH", "TO THE ARSENAL", "OF DEMOCRACY"]))
    + text(18, 496, "LAT 33.64", 15) + text(1900, 496, "LON -117.92", 15, anchor="end")
    + text(1900, 180, "THE FUTURE", 14, anchor="end", op=0.8) + text(18, 790, "MACHINE & MAN", 14, op=0.8))
# 157-158 the halftone picture's grid, C / D / E (in difference, so it reads over the pale sky)
hud(157, 159, line(501, 0, 501, 1080, 3) + line(1396, 0, 1396, 1080, 3) + line(0, 527, 1920, 527, 3)
    + text(595, 80, "C", 40, "sans") + text(1500, 80, "D", 40, "sans") + text(1500, 650, "E", 40, "sans")
    + box(1396, 527, 66, 10) + line(490, 495, 490, 527, 3) + dot(780, 860, 5) + dot(1500, 300, 4), cls=RINGS)
# 159-168 the CCTV label, cut by the frame's edge
hud(159, 169, text(1600, 70, "ARSENAL-1 WEST", 48, ls=0.02) + text(1600, 134, "COLUMBUS OH", 48, ls=0.02) + text(-8, 134, "E", 48))

# ================================================================== 169-222
# 169-181 the camera tag on its black box, cut by the frame's edge
hud(169, 182, box(1752, 770, 200, 280, "#05070C", 0.9)
    + "".join(text(1772, 834 + i * 66, s, 54, ls=0.04) for i, s in enumerate(["EYE-04", "COSTA M", "10:24:16", "06/17/24"])))
# 182-184 the jet: corner crosses, PLAY, the brackets
hud(182, 185, "".join(plus(x, y, 17, 3) for x, y in ((183, 57), (960, 57), (183, 1012), (960, 1012), (1730, 1012)))
    + text(177, 112, "▶ PLAY", 16) + poly([(423, 281), (423, 261), (757, 261), (757, 281)], 3)
    + poly([(1179, 261), (1500, 261), (1500, 281)], 3))
# 185-191 the document viewer's side panel; 190-191 a stamp
hud(185, 192, box(1696, 0, 224, 1080, DARK, 0.93) + line(1696, 0, 1696, 1080, 2, op=0.6)
    + "".join(f'<rect x="{x}" y="900" width="44" height="40" rx="6" fill="none" stroke="#8A93A3" stroke-width="2"/>'
              + text(x + 22, 928, t, 20, "mono", "#8A93A3", "middle") for x, t in ((1734, "V"), (1796, "X")))
    + "".join(rect(1734, 120 + i * 70, 106, 44, 2, "#4A5262") for i in range(5)))
hud(190, 192, text(1180, 250, "FILE COPY", 118, "cond", "#20242C", "middle", 0.04, 0.6, 700, 'transform="rotate(-14 1180 250)"'))


# 199-204 the X-rays' call-outs (dark on the film; white on the negative)
def callouts():
    return (poly([(735, 362), (930, 334), (1513, 334)], 3) + text(939, 318, "MOD. 2939 - 2/23", 31, "cond", weight=700, ls=0.02)
            + text(939, 376, "527 - 2", 27, "cond", ls=0.02) + text(939, 444, "loc. 41/83", 27, "cond", ls=0.02)
            + poly([(1122, 704), (1300, 474), (1830, 474)], 3) + text(1539, 458, "MOD. 2223 - 3/38", 31, "cond", weight=700, ls=0.02)
            + text(1539, 512, "247 - 2 - 28", 27, "cond", ls=0.02) + text(1539, 574, "loc. 45/2", 27, "cond", ls=0.02))


def redact():
    """202-203: the leader to the ringed joint, the blacked-out lines of its label"""
    return (poly([(100, 490), (755, 420), (845, 325), (1195, 290)], 5) + box(130, 424, 180, 32) + box(320, 424, 90, 32)
            + box(156, 516, 44, 16) + box(156, 564, 40, 20) + box(160, 600, 160, 36)
            + circle(1185, 255, 110, 3, op=0.6) + circle(1185, 255, 140, 3, op=0.6))


def callout204():
    """204, the negative: the same leader in white with its label, slightly rotated as the reference's"""
    return (poly([(108, 490), (762, 420), (852, 320), (1192, 290)], 4) + circle(1202, 290, 110, 3, op=0.7)
            + circle(1202, 290, 150, 3, op=0.55)
            + '<g transform="rotate(-6 152 466)">' + text(152, 466, "MOD. 0617 - 3/2", 36, "cond", weight=700, ls=0.02)
            + text(162, 535, "17", 32, "cond") + text(166, 585, "2", 32, "cond") + text(172, 632, "loc. 33/1", 32, "cond") + "</g>")


hud(199, 202, callouts(), color=DARK)
hud(202, 204, redact(), color=DARK)
hud(204, 205, callout204(), color=WHITE)
# 215-218 the drone's REC screen (the reference's sizes and places), its waveform redrawn each frame
rec = (text(1214, 110, "[REC]", 48, ls=0.12) + text(690, 390, "[REC]", 22, op=0.8) + text(690, 410, "ANDURIL GHOST 4", 11, op=0.7)
       + text(690, 424, "VTOL / ISR", 11, op=0.7)
       + f'<rect x="1760" y="30" width="170" height="60" fill="none" stroke="{CC}" stroke-width="2"/>'
       + "".join(line(1760 + i * 14, 90, 1774 + i * 14, 30, 2, op=0.5) for i in range(12)) + text(1790, 72, "RECORD", 24, weight=700)
       + "".join(text(x, y, s, 24, "sans", op=0.95) for x, y, s in ((-70, 160, "PALMER LUCKEY"), (-30, 230, "IN COSTA MESA"),
                                                                  (-60, 266, "FOUNDER, ANDURIL"), (-40, 374, "CONNECTION WITH THE"),
                                                                  (-30, 410, "ARSENAL TOOK PLACE")))
       + f'<rect x="360" y="720" width="776" height="260" fill="#05070C" fill-opacity="0.45" stroke="{CC}" stroke-width="2"/>'
       + text(374, 762, "CH.1 RMS W", 30, "sans") + box(286, 750, 70, 230)
       + "".join(plus(x, y, 10, 2, op=0.8) for x, y in ((470, 520), (1240, 300), (900, 260), (1500, 900), (60, 1004)))
       + text(1320, 1004, "V1 CAR PHONE", 11, op=0.7) + text(620, 860, "V2 CAR PHONE", 11, op=0.7))
hud(215, 219, rec)
_r = random.Random(215)
for k in range(215, 219):
    pts = [(380 + i * 7.5, 880 + _r.uniform(-1, 1) * 70 * math.exp(-((i - 30 - (k - 215) * 8) / 16) ** 2)) for i in range(100)]
    hud(k, k + 1, poly(pts, 2))
# 219-221 the targets on white
_pos = [(175, 65), (452, 62), (580, 66), (0, 103), (175, 178), (262, 200), (357, 210), (505, 226), (0, 222), (70, 240), (232, 240),
        (370, 270), (473, 262), (660, 262), (175, 297), (490, 298), (548, 305), (660, 292), (355, 330), (430, 320), (622, 383),
        (190, 395), (340, 395), (720, 168)]
_r = random.Random(219)
tg = []
for (x, y) in _pos:
    X, Y = x * 2.6087, y * 2.6087
    tg.append(rect(X, Y, 104, 39, 2))
    tg.append(f'<g transform="translate({X + 52:.0f} {Y + 20:.0f})" fill="{CC}"><rect x="-26" y="-4" width="52" height="8"/>'
              f'<rect x="-6" y="-14" width="12" height="28"/><circle cx="-22" cy="-9" r="7"/><circle cx="22" cy="-9" r="7"/>'
              f'<circle cx="-22" cy="9" r="7"/><circle cx="22" cy="9" r="7"/></g>')
    tg.append(text(X, Y - 7, f"x: {_r.randint(100, 1900)}  y: {_r.randint(60, 1040)}", 13, op=0.9))
hud(219, 222, "".join(tg), color=DARK)

# ================================================================== 222-279
# 222-251 the device HUD: the running timecode (the reference's own, counted at 18 a second), PERSONAL IDENTITY, the
# dashes; 242-244 the full HUD; 239 nothing; 245-246 dark on the negative
TC = {222: "07:07", 223: "07:07", 224: "07:08", 225: "07:09", 226: "07:09", 227: "07:10", 228: "07:10", 229: "07:11", 230: "07:12",
      231: "07:12", 232: "07:13", 233: "07:13", 234: "07:14", 235: "07:15", 236: "07:15", 237: "07:16", 238: "07:16",
      240: "08:00", 241: "08:00", 242: "08:01", 243: "08:01", 244: "08:02", 245: "08:03", 246: "08:03", 247: "08:04", 248: "08:04",
      249: "08:05", 250: "08:06", 251: "08:06"}
NEG = (245, 246)
flips(222, 252, line(183, 391, 861, 391, 2, dash="6 10", op=0.7) + line(741, 52, 741, 261, 2, dash="4 8", op=0.7)
      + plus(991, 535, 16, 2) + line(1409, 600, 1722, 600, 2, dash="2 5", op=0.8) + text(158, 1000, "PERSONAL IDENTITY|", 25)
      + line(172, 160, 492, 160, 2, dash="14 10", op=0.6),
      dark=NEG, hidden=(239,))
k = 222
while k < 252:
    if k not in TC:
        k += 1
        continue
    k1 = k + 1
    while k1 in TC and TC[k1] == TC[k] and (k1 in NEG) == (k in NEG):
        k1 += 1
    hud(k, k1, text(208, 134, "00:00:" + TC[k], 28), color=DARK if k in NEG else WHITE)
    k = k1
full = (text(13, 52, "A 103 RM      89 DEG", 20) + text(170, 125, "CON 1", 18)
        + "".join(line(783 + i * 26, 52, 783 + i * 26, 62 if i % 2 else 72, 2) for i in range(17))
        + text(990, 36, "HEADING", 14, anchor="middle") + text(990, 190, "^", 30, anchor="middle") + text(1643, 52, "57 -80:01:16    361 M", 20)
        + poly([(330, 430), (287, 430), (287, 678), (330, 678)], 3) + poly([(1600, 430), (1643, 430), (1643, 678), (1600, 678)], 3)
        + line(313, 580, 1617, 580, 3, dash="2 7") + circle(920, 580, 47, 3) + plus(920, 580, 62, 2) + text(990, 586, "TARGET", 16)
        + line(950, 552, 1122, 404, 2) + text(955, 1004, "1 ACTIVE", 16, anchor="middle")
        + "".join(box(945 + (i % 3) * 8, 1020 + (i // 3) * 8, 6, 6) for i in range(9))
        + text(1696, 1030, "DRM (M)    REL", 16) + "".join(text(20, 600 + i * 40, s, 16) for i, s in enumerate(["9 6.31", "7 5.04", "9 8.45"]))
        + text(1800, 800, "FR", 16) + text(1800, 861, "03/28", 16))
hud(242, 245, full)
watermark(265, 307)

# ================================================================== 279-329
# 309 ANDURIL.COM, pale, over the blurred machine (the reference's CIA.GOV); 312-314 the same words dark over the next
# shot, the first letter wiped away and the end fading out frame by frame
def site(fid, parts, fill, op=1.0, soft=0.0):
    """the address, its letters' opacities per part; soft: a slight blur, as the reference's letters sit in the picture"""
    spans = "".join(f'<tspan opacity="{o}">{t}</tspan>' for t, o in parts)
    flt = (f'<defs><filter id="{fid}" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="{soft}"/></filter></defs>'
           if soft else "")
    return (flt + f'<text x="1000" y="940" class="f-geo" style="font-size:180px;font-weight:400;letter-spacing:0" fill="{fill}" '
            f'opacity="{op}" text-anchor="middle"{f' filter="url(#{fid})"' if soft else ""}>{spans}</text>')


hud(309, 310, site("site309", [("ANDURIL.COM", 1)], "#D5DAE3", 0.55, 1.0))
hud(312, 313, site("site312", [("A", 0), ("NDURIL.C", 0.85), ("OM", 0.32)], "#14171E", 0.5, 1.6))
hud(313, 314, site("site313", [("A", 0), ("NDURIL.", 0.8), ("COM", 0.25)], "#14171E", 0.5, 1.6))
hud(314, 315, site("site314", [("A", 0), ("NDURIL", 0.5), (".COM", 0)], "#14171E", 0.5, 1.8))
# 319-326 the billing line and the hazard tab
bill = (text(689, 978, "ANDURIL", 18, "geo", weight=700) + rect(897, 952, 44, 34, 2) + text(919, 977, "17", 18, anchor="middle")
        + text(1015, 978, "JUNE 2017", 16) + text(1210, 978, "anduril.com", 16, "sans") + text(1380, 978, "LATTICE", 16, "geo", weight=700)
        + '<defs><pattern id="hz" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
          f'<rect width="11" height="22" fill="{WHITE}"/></pattern></defs>'
        + f'<rect x="1523" y="887" width="235" height="31" fill="url(#hz)" stroke="{CC}" stroke-width="2"/>'
        + "".join(line(1523, 940 + i * 12, 1523 + w, 940 + i * 12, 3, op=0.7) for i, w in enumerate((200, 150, 180))))
hud(319, 327, bill)
C["c_files"].img(319, 327, "assets/img/anduril_mark.png", "left:640px;top:952px;width:36px;height:34px;")
watermark(279, 307)

# ================================================================== 329-391
# 335-338 the ID panel beside Palmer: the glowing print in its bracket, the file lines
en = C["c_end"]
hud(335, 339, corners(219, 170, 362, 313, 34, 3) + text(76, 117, "PALMER LUCKEY", 16) + text(330, 117, "PERSONAL DATA", 16, op=0.45)
    + text(500, 117, "COSTA MESA OFFICE", 16) + circle(76, 391, 9, 2) + line(656, 98, 656, 574, 2, op=0.6)
    + "".join(text(76 + (i % 3) * 190, 495 + (i // 3) * 32, s, 14, op=0.9)
              for i, s in enumerate(["PALMER LUCKEY", "B. 1992", "LONG BEACH", "OCULUS VR", "2012", "FACEBOOK", "ANDURIL", "2017", "COSTA MESA"])))
en.img(335, 339, "assets/img/fp_small.png", "left:242px;top:179px;width:96px;height:125px;")
watermark(329, 359)
# 359-366 and 372-373 the print in its bracket on the back of the soldier's neck; 374-378 it fades out with the picture
for k0, k1, (cx, cy), op in ((359, 367, (700, 390), 1), (372, 374, (684, 396), 1), (374, 375, (684, 396), 0.8),
                             (375, 376, (684, 396), 0.65), (376, 377, (684, 396), 0.5), (377, 378, (684, 396), 0.35),
                             (378, 379, (684, 396), 0.22)):
    hud(k0, k1, corners(cx - 79, cy - 79, cx + 79, cy + 79, 30, 3), style=f"opacity:{op};")
    en.img(k0, k1, "assets/img/fp_small.png", f"left:{cx - 52}px;top:{cy - 67}px;width:104px;height:135px;opacity:{op};")


# ------------------------------------------------------------------ write
def host(c, z):
    st = (c.f0 - 0.5) / FPS if c.f0 else 0
    du = (c.f1 - c.f0 + (0.5 if c.f0 else 0)) / FPS
    return (f'<div id="h-{c.id.replace("c_", "")}" data-composition-id="{c.id}" data-composition-src="compositions/{c.id}.html" '
            f'data-start="{st:.4f}" data-duration="{du:.4f}" data-track-index="1" data-track-kind="graphics" '
            f'data-width="1920" data-height="1080" style="position:absolute;inset:0;z-index:{z};"></div>')


os.makedirs(f"{OUT}/compositions", exist_ok=True)
for c in C.values():
    open(f"{OUT}/compositions/{c.id}.html", "w").write(c.html())
hosts = "\n      ".join(host(c, 10 + i) for i, c in enumerate(C.values()))
title = "Palmer Luckey / Anduril" + (" (colour)" if VARIANT == "color" else "")
index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>{title}</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #05070C; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL / FPS:.4f}" data-width="1920" data-height="1080"
         style="position:absolute;inset:0;background:#05070C;">
      {hosts}
      <audio id="score" src="assets/audio/score.wav" data-start="0" data-duration="{TOTAL / FPS:.4f}" data-track-index="9" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(f"{OUT}/index.html", "w").write(index)
print(f"wrote {OUT}/index.html and {len(C)} compositions ({VARIANT})")
