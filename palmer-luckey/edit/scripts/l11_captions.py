#!/usr/bin/env python3
"""Writes compositions/l11-l29.html: the L11-L29 words over the baked footage (assets/video/l11-l29.mp4).

Typography only from the MuhammadAli reel (notes/REFERENCE-ANALYSIS.md):
- Inter Regular 118 px, #DFDFDF, a soft white halo (two blurred thick-stroke copies plus a tight text-shadow).
- Each word enters one frame ahead of its spoken word on ONE bloom frame: a solid, overexposed white bar the size of
  the word with a wide glow (the letters are not readable in it). Then it sits sharp. That pop is the reference's
  "low-frame-rate" entrance.
- Words build a phrase in up to three slots (left / centre / right) or run on in a line; names run on with no space
  ("MuhammadAli" there; "SiliconValley", "NorthropGrumman", "PeterThiel's", "FoundersFund" here). A phrase holds
  across cuts and clears with a hard cut; connecting words sit alone on black.
- Three key words slide in as the second reference's big words: a bright horizontal streak with a red fringe that
  slides ~400 px left, sharpening, then drifts.
The name labels are the XLIDES reel's (B-roll side): black tight grotesk on pale boxes, typing in at its 18 fps.

Usage (from palmer-luckey/edit): python3 scripts/l11_captions.py

v3 (the user's notes): no punctuation in the words; every word on its spoken onset (checked against the VO's waveform,
not only the transcript); "At 21" sits on the right, on the "Mark Zuckerberg" label's line; "but Palmer didn't
care" is one line; from 66.60 s Palmer says "Northrop Grumman, Lockheed Martin, and Boeing ... We beat all of them" in
his own clip (its own logos and words on screen, so no captions there) and the VO resumes 31 frames earlier.
"""
import html
import math

from PIL import Image, ImageFont

FPS = 30
F0 = 970  # the section starts at program frame 970 (32.3333 s)
INSERT_AT, INSERT_F, RESUME_VO = 66.60, 113, 71.40  # Palmer's own words (see scripts/build_l11_l29.py)
SHIFT_F = round(RESUME_VO * FPS) - (round(INSERT_AT * FPS) + INSERT_F)  # 31
DUR_F = round(79.8 * FPS) - SHIFT_F - F0  # 1393

# Caption groups: (VO start, VO end, style, [(slot, [(word, VO time, join), ...]), ...]); VO times from 71.40 on are
# played SHIFT_F frames earlier (fr() maps them)
# style: "glow" (centre band), "low" (lower band, in the opening), "mb" (big slide-in), "beside" (on the label's line)
# join: " " a space, "" no space (run-on name)
G = [
    # the opening: "At 21" on the right of the frame, on the "Mark Zuckerberg" label's line (the user's note)
    (32.3333, 33.30, "beside", [("B", [("At", 32.40, ""), ("21", 32.50, " ")])]),
    (33.30, 34.0667, "low", [("R", [("Zuckerberg", 33.32, ""), ("buys", 33.86, " ")])]),
    (34.0667, 34.6667, "low", [("R", [("the", 34.09, ""), ("whole", 34.23, " "), ("thing", 34.53, " ")])]),
    (34.7333, 35.00, "glow", [("C", [("for", 34.88, "")])]),
    (35.00, 36.8333, "mb", [("C", [("$2", 35.07, ""), ("billion", 35.46, " ")])]),
    (36.8333, 37.4333, "glow", [("L", [("That's", 36.86, ""), ("where", 37.05, " ")]), ("R", [("the", 37.16, ""), ("story", 37.24, " ")])]),
    (37.4333, 38.2667, "glow", [("L", [("was", 37.50, "")]), ("C", [("supposed", 37.67, "")]), ("R", [("to", 38.18, "")])]),
    (38.2667, 39.00, "glow", [("C", [("end", 38.29, "")])]),
    (39.00, 39.90, "glow", [("C", [("24", 39.04, "")])]),
    (39.90, 40.50, "glow", [("C", [("rich", 39.93, "")])]),
    (40.50, 41.7667, "glow", [("L", [("a", 40.53, ""), ("couple", 40.64, " ")]), ("R", [("of", 40.82, ""), ("Lambos", 41.00, " ")])]),
    (41.7667, 42.9667, "glow", [("L", [("never", 41.80, "")]), ("R", [("work", 42.02, ""), ("again", 42.27, " ")])]),
    (42.9667, 43.5333, "glow", [("C", [("But", 43.09, ""), ("instead", 43.16, " "), ("of", 43.42, " ")])]),
    (43.5333, 44.8667, "glow", [("L", [("retiring", 43.56, "")]), ("R", [("to", 43.96, ""), ("a", 44.18, " "), ("beach", 44.32, " ")])]),
    (44.8667, 46.10, "glow", [("L", [("Palmer", 44.97, ""), ("takes", 45.27, " "), ("his", 45.49, " ")]), ("R", [("flip-flops", 45.64, "")])]),
    (46.10, 46.9667, "glow", [("L", [("into", 46.20, "")]), ("R", [("the", 46.36, ""), ("Pentagon", 46.56, "")])]),
    (46.9667, 47.9333, "glow", [("L", [("and", 46.98, ""), ("starts", 47.29, " ")]), ("R", [("building", 47.66, "")])]),
    (47.9333, 48.8667, "mb", [("C", [("weapons", 47.92, "")])]),
    (48.8667, 49.8667, "glow", [("L", [("He", 48.99, ""), ("names", 49.08, " ")]), ("R", [("the", 49.30, ""), ("company", 49.44, " ")])]),
    (49.8667, 50.60, "glow", [("C", [("Anduril", 49.91, "")])]),
    (50.60, 51.3667, "glow", [("L", [("after", 50.65, ""), ("the", 50.86, " ")]), ("R", [("sword", 51.01, "")])]),
    (51.3667, 52.2667, "glow", [("C", [("from", 51.40, ""), ("Lord", 51.56, " "), ("of", 51.72, " "), ("the", 51.82, " "), ("Rings", 51.93, " ")])]),
    (52.2667, 52.90, "glow", [("L", [("that", 52.30, ""), ("was", 52.42, " ")]), ("R", [("broken", 52.59, "")])]),
    (52.90, 53.9667, "glow", [("L", [("and", 52.90, ""), ("forged", 53.18, " ")]), ("R", [("again", 53.56, "")])]),
    (53.9667, 54.6333, "glow", [("L", [("built", 54.35, "")]), ("R", [("drones", 54.57, "")])]),
    (54.6333, 56.30, "glow", [("L", [("that", 55.00, ""), ("hunt", 55.16, " ")]), ("R", [("on", 55.38, ""), ("their", 55.56, " "), ("own", 55.70, " ")])]),
    (56.30, 57.9333, "glow", [("L", [("towers", 56.42, "")]), ("R", [("that", 56.86, ""), ("never", 57.02, " "), ("sleep", 57.37, " ")])]),
    (57.9333, 58.9333, "glow", [("L", [("fighter", 58.26, ""), ("jets", 58.43, " ")]), ("R", [("with", 58.58, ""), ("no", 58.86, " ")])]),
    (58.9333, 60.0667, "glow", [("C", [("pilots", 59.27, "")])]),
    (60.0667, 60.5667, "glow", [("C", [("And", 60.19, ""), ("one", 60.34, " ")])]),
    (60.5667, 62.3333, "glow", [("L", [("brain", 60.58, "")]), ("C", [("running", 60.90, "")]), ("R", [("all", 61.48, ""), ("of", 61.63, " "), ("it", 61.77, " ")])]),
    (62.3333, 63.0333, "glow", [("C", [("Silicon", 62.46, ""), ("Valley", 62.74, "")])]),
    (63.0333, 63.9333, "glow", [("L", [("hated", 63.08, ""), ("it", 63.50, " ")])]),
    (63.9333, 65.40, "glow", [("C", [("but", 64.10, ""), ("Palmer", 64.24, " "), ("didn't", 64.44, " "), ("care", 64.78, " ")])]),
    (65.40, 66.60, "glow", [("L", [("He", 65.50, ""), ("goes", 65.60, " ")]), ("C", [("toe", 65.85, ""), ("to", 66.06, " "), ("toe", 66.20, " ")]), ("R", [("with", 66.44, "")])]),
    # 66.60-70.3667 (program): Palmer's own clip carries its own logos and words; no captions
    (71.40, 72.20, "glow", [("C", [("Peter", 71.63, ""), ("Thiel's", 71.88, "")])]),
    (72.20, 72.90, "glow", [("C", [("Founders", 72.22, ""), ("Fund", 72.58, "")])]),
    (72.90, 73.5667, "glow", [("L", [("backed", 72.91, "")]), ("R", [("the", 73.12, ""), ("company", 73.24, " ")])]),
    (73.5667, 74.8667, "glow", [("L", [("and", 73.58, ""), ("military", 73.76, " ")]), ("R", [("contracts", 74.24, "")])]),
    (74.8667, 76.3333, "glow", [("L", [("started", 74.86, "")]), ("R", [("rolling", 75.20, ""), ("in", 75.58, " ")])]),
    (76.3333, 77.4667, "mb", [("C", [("Zuckerberg", 76.51, "")])]),
    (77.4667, 78.30, "glow", [("L", [("He", 77.49, ""), ("came", 77.60, " "), ("back", 77.78, " ")]), ("R", [("to", 78.05, ""), ("build", 78.17, " ")])]),
    (78.30, 79.40, "glow", [("L", [("military", 78.34, "")]), ("C", [("headsets", 78.78, "")]), ("R", [("with", 79.14, "")])]),
    (79.40, 79.80, "glow", [("C", [("him", 79.42, "")])]),
]

# The XLIDES name labels (the B-roll side): (VO start, VO end, name, role). They type in from the shot's second frame
# (its first two frames are the white-silhouette flash, baked into the footage).
LABELS = [
    (44.8667, 45.6333, "Palmer Luckey", "Founder of Anduril"),
    (71.40, 72.20, "Peter Thiel", "Founders Fund"),
]

# The opening's "Mark Zuckerberg" label, baked into the footage by scripts/build_l11_l29.py (Intro.label): its name
# box rides with the picture's pull-back, at the reference's 18 fps. "At 21" is laid on the same line, right of it.
W, H = 1920, 1080
LABEL_FONT = "assets/fonts/Inter-Variable.ttf"
ZUCK_IMG = "assets/img/l11-zuck-source.png"


def name_box(j):
    """(k, right edge, vertical centre) of the label's name box at the opening's 18 fps step j (j <= 24)."""
    iw, ih = Image.open(ZUCK_IMG).size
    base = max(W / iw, H / ih)
    s = base * (1 + 0.709 * math.exp(-(j / 18.0) / 0.28))
    tx, ty = W / 2 - s * iw / 2, H / 2 - s * ih / 2
    k = s / 1.407
    x0, y0 = s * 260 + tx, s * 470 + ty
    f = ImageFont.truetype(LABEL_FONT, max(8, int(70 * k)))
    try:
        f.set_variation_by_axes([32, 500])
    except Exception:
        pass
    name = "Mark Zuckerberg"
    tw = sum(f.getlength(c) for c in name) - 0.045 * f.size * (len(name) - 1)
    return k, x0 + tw + 2 * 10 * k, y0 + 88 * k / 2


def fr(t):
    """VO seconds -> section frame (VO times from RESUME_VO on play SHIFT_F frames earlier)."""
    k = int(round(t * FPS)) - F0
    return k - SHIFT_F if t >= RESUME_VO - 1e-6 else k


def esc(s):
    return html.escape(s, quote=False)


def word_html(wid, text, style, join):
    tight = ' style="margin-left:0.03em"' if join == "" else ""
    t = esc(text)
    return (f'<span class="w" id="{wid}"{tight}><span class="g2" aria-hidden="true">{t}</span>'
            f'<span class="g" aria-hidden="true">{t}</span><span class="t">{t}</span>'
            f'<span class="f" aria-hidden="true"><span class="fg2">{t}</span><span class="fg">{t}</span>'
            f'<span class="ft">{t}</span><span class="ft">{t}</span></span></span>')


def typed_counts(n):
    """letters visible at each 18 fps step, as the reference's label (about two a frame, then one)"""
    base = [4, 7, 10, 12, 14]
    return [min(n, c) for c in base] + [n]


def label_html(li, a, name, role):
    def letters(txt, cls):
        out = []
        for c in txt:
            out.append(f'<i class="{cls}">{"&nbsp;" if c == " " else esc(c)}</i>')
        return "".join(out)
    js = []
    for cls, txt in (("n", name), ("r", role)):
        counts = typed_counts(len(txt))
        for ci in range(len(txt)):
            step = next(j for j, c in enumerate(counts, start=1) if c > ci)
            f = a + 1 + round((step - 1) * 30 / 18)
            js.append(f'  tl.set("#lb{li} .{cls}:nth-child({ci + 1})", {{ opacity: 1 }}, F({f}));')
    body = (f'<div class="ln">{letters(name, "n")}</div><div class="lr">{letters(role, "r")}</div>')
    return body, js


def build():
    groups_html, js, mbs = [], [], []
    for gi, (t0, t1, style, slots) in enumerate(G):
        gid = f"cg{gi:02d}"
        a, b = fr(t0), fr(t1)
        parts = []
        for si, (slot, words) in enumerate(slots):
            ws = []
            for wi, (text, t, join) in enumerate(words):
                wid = f"{gid}w{si}{wi}"
                sep = "" if wi == 0 or join == "" else " "
                ws.append(sep + word_html(wid, text, style, join if wi > 0 else " "))
                f = max(a, fr(t) - 1)  # the bloom frame: one frame ahead of the word, as in the reference
                if style == "mb":
                    js.append(f'  slide("#{wid}", {f}, {b}, "mb{wid}");')
                    mbs.append(f"mb{wid}")
                else:
                    js.append(f'  bloom("#{wid}", {f});')
            parts.append(f'<div class="slot {slot}">{"".join(ws)}</div>')
        if style == "beside":  # on the label's line: its height follows the name box, at the footage's 18 fps steps
            last = None
            for k in range(a, b):
                kl, right, yc = name_box(int(math.floor(k * 18 / 30 + 1e-6)))
                y = round(yc - 59, 1)  # 118 px type, line-height 1: the capitals' middle is 59 px down
                if y != last:
                    js.append(f'  tl.set("#{gid} .slot", {{ y: {y} }}, {max(0.0, k / FPS - 0.001):.4f});')
                    last = y
        groups_html.append(
            f'    <div id="{gid}" class="cap {style} clip" data-start="{a / FPS:.4f}" data-duration="{(b - a) / FPS:.4f}" '
            f'data-track-index="{2 + gi % 2}" data-layout-allow-overlap=""'
            + (' data-motion-blur="off"' if style == "mb" else "") + '>'
            f'{"".join(parts)}</div>')
    for li, (t0, t1, name, role) in enumerate(LABELS):
        a, b = fr(t0), fr(t1)
        body, ljs = label_html(li, a, name, role)
        groups_html.append(
            f'    <div id="lb{li}" class="lab clip" data-start="{a / FPS:.4f}" data-duration="{(b - a) / FPS:.4f}" '
            f'data-track-index="4" data-layout-allow-overlap="">{body}</div>')
        js.extend(ljs)
    filters = "".join(
        f'<filter id="{m}" x="-300%" y="-60%" width="700%" height="220%" color-interpolation-filters="sRGB">'
        f'<feGaussianBlur in="SourceGraphic" stdDeviation="0 0" result="b"/>'
        f'<feComponentTransfer in="b" result="w"><feFuncA class="gain" type="linear" slope="1"/></feComponentTransfer>'
        f'<feColorMatrix in="w" type="matrix" values="1 0 0 0 0  0 0.12 0 0 0  0 0 0.12 0 0  0 0 0 1 0" result="r"/>'
        f'<feOffset in="r" dx="0" dy="9" result="ro"/>'
        f'<feComponentTransfer in="ro" result="rf"><feFuncA class="fringe" type="linear" slope="0"/></feComponentTransfer>'
        f'<feMerge><feMergeNode in="rf"/><feMergeNode in="w"/></feMerge></filter>'
        for m in mbs)
    return groups_html, js, filters


TEMPLATE = """<template>
  <style>
    /* L11-L29 ("At 21 Zuckerberg buys the whole thing..." to "...military headsets with him").
       Mounted at 32.3333 s; here 0 s = program frame 970 (VO times from 71.40 s play 31 frames earlier). Footage: scripts/build_l11_l29.py. Words generated by
       scripts/l11_captions.py from its tables (edit the tables and re-run, or edit here). */
    #root {{
      position: absolute;
      inset: 0;
      overflow: hidden;
      background: #000000;
      font-family: "Inter HF", sans-serif;
    }}
    #l11-footage {{
      position: absolute;
      left: 0;
      top: 0;
      width: 1920px;
      height: 1080px;
      object-fit: cover;
      display: block;
    }}
    .cap, .lab {{
      position: absolute;
      left: 0;
      top: 0;
      width: 1920px;
      height: 1080px;
    }}
    .slot {{
      position: absolute;
      top: 485px;
      white-space: nowrap;
      font-weight: 400;
      font-size: 118px;
      line-height: 1;
      font-variation-settings: "opsz" 14;
      font-optical-sizing: none;
    }}
    .slot.L {{ left: 190px; }}
    .slot.C {{ left: 960px; transform: translateX(-50%); }}
    .slot.R {{ right: 190px; }}
    .low .slot {{ top: 760px; }}
    /* "At 21": on the right, on the opening label's line ("Mark Zuckerberg"); its height follows the label */
    .beside .slot {{ right: 190px; top: 0; }}
    .w {{
      position: relative;
      display: inline-block;
    }}
    /* the settled word: #DFDFDF with a soft white halo (measured falloff 59, 40, 27, 15, 6 at 4-124 px) */
    .w .t {{
      position: relative;
      color: #dfdfdf;
      text-shadow: 0 0 4px rgba(255, 255, 255, 0.4), 0 0 12px rgba(255, 255, 255, 0.22);
      opacity: 0;
    }}
    .w .g, .w .g2 {{
      position: absolute;
      left: 0;
      top: 0;
      color: #ffffff;
      opacity: 0;
    }}
    .w .g {{ -webkit-text-stroke: 26px #ffffff; filter: blur(48px); }}
    .w .g2 {{ -webkit-text-stroke: 36px #ffffff; filter: blur(90px); }}
    /* the one bloom frame: a solid overexposed white bar the size of the word, inside a wide glow */
    .w .f {{
      position: absolute;
      left: 0;
      top: 0;
      opacity: 0;
    }}
    .w .f > span {{
      position: absolute;
      left: 0;
      top: 0;
      color: #ffffff;
    }}
    .w .ft {{ -webkit-text-stroke: 18px #ffffff; filter: blur(7px); }}
    .w .fg {{ -webkit-text-stroke: 42px #ffffff; filter: blur(36px); }}
    .w .fg2 {{ -webkit-text-stroke: 64px #ffffff; filter: blur(100px); opacity: 0.95; }}
    /* the big slide-in words (the second reference: cap height ~200 px, so ~250 px type), a stronger glow */
    .mb .slot {{ font-size: 250px; font-weight: 600; top: 395px; letter-spacing: -0.01em; }}
    .mb .w .t {{ color: #f2f2f2; text-shadow: 0 0 6px rgba(255, 255, 255, 0.55), 0 0 20px rgba(255, 255, 255, 0.3); }}
    /* the XLIDES name label: black tight grotesk on pale boxes, typing in */
    .lab .ln, .lab .lr {{
      position: absolute;
      left: 150px;
      white-space: nowrap;
      line-height: 1;
      font-variation-settings: "opsz" 32;
    }}
    .lab .ln {{ top: 770px; font-size: 64px; font-weight: 500; letter-spacing: -0.045em; }}
    .lab .lr {{ top: 852px; font-size: 32px; font-weight: 450; letter-spacing: -0.03em; }}
    .lab i {{
      font-style: normal;
      display: inline-block;
      background: #e2e2e0;
      color: #121212;
      opacity: 0;
    }}
    .lab .ln i {{ padding: 9px 0 9px; }}
    .lab .lr i {{ padding: 5px 0 5px; }}
    .lab .ln i:first-child {{ padding-left: 12px; }}
    .lab .ln i:last-child {{ padding-right: 12px; }}
    .lab .lr i:first-child {{ padding-left: 8px; }}
    .lab .lr i:last-child {{ padding-right: 8px; }}
  </style>

  <div id="root" data-composition-id="l11-l29" data-width="1920" data-height="1080">
    <video id="l11-footage" class="clip" src="assets/video/l11-l29.mp4" muted playsinline data-start="0" data-duration="{dur:.4f}" data-track-index="1"></video>
    <svg width="0" height="0" style="position:absolute" aria-hidden="true">{filters}</svg>
{groups}
  </div>

  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      const F = (f) => f / 30 - 0.001; // section frame -> seconds, a hair early so the set lands on its frame
      // the reference's word entrance: one bloom frame, then the settled word
      const bloom = (w, f) => {{
        tl.set(w + " .f", {{ opacity: 1 }}, F(f));
        tl.set(w + " .f", {{ opacity: 0 }}, F(f + 1));
        tl.set(w + " .t", {{ opacity: 1 }}, F(f + 1));
        tl.set(w + " .g", {{ opacity: 0.26 }}, F(f + 1));
        tl.set(w + " .g2", {{ opacity: 0.17 }}, F(f + 1));
      }};
      // the second reference's entrance (measured frame by frame on "September"): the first frame is a bright
      // horizontal streak with a red fringe under it; the word slides ~400 px left, decelerating, sharpening over
      // ~7 frames, then keeps drifting slowly
      const slide = (w, f, end, fid) => {{
        const el = document.querySelector(w);
        el.style.filter = "url(#" + fid + ")";
        const blur = document.querySelector("#" + fid + " feGaussianBlur");
        const gain = document.querySelector("#" + fid + " .gain");
        const fringe = document.querySelector("#" + fid + " .fringe");
        tl.set(w + " .t", {{ opacity: 1 }}, F(f));
        tl.set(w + " .g", {{ opacity: 0.34 }}, F(f));
        tl.set(w + " .g2", {{ opacity: 0.22 }}, F(f));
        tl.fromTo(w, {{ x: 420 }}, {{ x: 24, duration: 8 / 30, ease: "power3.out" }}, F(f));
        tl.fromTo(blur, {{ attr: {{ stdDeviation: "160 0" }} }}, {{ attr: {{ stdDeviation: "0 0" }}, duration: 7 / 30, ease: "power2.out" }}, F(f));
        tl.fromTo(gain, {{ attr: {{ slope: 3.5 }} }}, {{ attr: {{ slope: 1 }}, duration: 4 / 30, ease: "power1.out" }}, F(f));
        tl.fromTo(fringe, {{ attr: {{ slope: 0.9 }} }}, {{ attr: {{ slope: 0 }}, duration: 3 / 30, ease: "power1.out" }}, F(f));
        tl.to(w, {{ x: -16, duration: Math.max(0.1, (end - f - 8) / 30), ease: "none" }}, F(f + 8));
      }};
{js}
      window.__timelines["l11-l29"] = tl;
    }})();
  </script>
</template>
"""


def main():
    groups_html, js, filters = build()
    out = TEMPLATE.format(dur=DUR_F / FPS, filters=filters, groups="\n".join(groups_html), js="\n".join(js))
    open("compositions/l11-l29.html", "w").write(out)
    print("wrote compositions/l11-l29.html:", len(G), "groups,", len(LABELS), "labels")


if __name__ == "__main__":
    main()
