#!/usr/bin/env python3
"""Writes compositions/l11-l29.html: the L11-L29 captions over the baked footage (assets/video/l11-l29.mp4).

The caption system, measured on the reference reel (notes/L11-L29.md):
- Inter Regular 118 px, #DFDFDF, a soft white halo (a blurred thick-stroke copy plus a tight text-shadow).
- Each word enters on its spoken word with ONE frame of an overexposed bloom (the word blurred ~12 px inside a very
  bright halo), then sits sharp. Words build a phrase in up to three slots (left / centre / right) or run on in a
  line; names run on with no space ("MuhammadAli" in the reference: here "SiliconValley", "NorthropGrumman"...).
  A phrase holds across cuts and clears with a hard cut.
- Light cards (cream) carry small black words and one big black word, cut on with no bloom.
- Three key words slide in from the right with a horizontal motion blur, heavier and bigger (the second reference).

Usage (from palmer-luckey/edit): python3 scripts/l11_captions.py
"""
import html

FPS = 30
F0 = 970  # the section starts at VO frame 970 (32.3333 s)
DUR_F = 1424

# Caption groups: (VO start, VO end, style, [(slot, [(word, VO time, join), ...]), ...])
# style: "glow" (default), "card" (black on the cream card), "cardbig", "mb" (motion-blur slide, big)
# join: " " normal space, "" no space (run-on name), "\n" not used
G = [
    (32.40, 33.40, "glow", [("L", [("At", 32.40, ""), ("21,", 32.48, " ")])]),  # on the black stage, clear of Palmer
    (33.40, 34.00, "glow", [("L", [("Zuckerberg", 33.44, "")]), ("R", [("buys", 33.64, "")])]),
    (34.00, 34.733, "glow", [("C", [("the", 34.02, ""), ("whole", 34.24, " "), ("thing", 34.50, " ")])]),
    (34.733, 35.00, "glow", [("C", [("for", 34.78, "")])]),
    (35.00, 36.60, "mb", [("C", [("$2", 35.00, ""), ("billion", 35.42, " ")])]),
    (36.60, 37.433, "gal", [("C", [("That's", 36.68, ""), ("where", 37.04, " "), ("the", 37.16, " "), ("story", 37.30, " ")])]),
    (37.433, 38.30, "card", [("L", [("was", 37.50, "")]), ("C", [("supposed", 37.70, "")]), ("R", [("to", 38.08, "")])]),
    (38.30, 38.967, "cardbig", [("C", [("end.", 38.32, "")])]),
    (38.967, 39.867, "glow", [("C", [("24,", 39.44, "")])]),
    (39.867, 40.567, "glow", [("C", [("rich,", 39.88, "")])]),
    (40.567, 41.767, "glow", [("L", [("a", 40.58, ""), ("couple", 40.64, " ")]), ("R", [("of", 40.82, ""), ("Lambos,", 40.98, " ")])]),
    (41.767, 42.967, "glow", [("L", [("never", 41.78, "")]), ("R", [("work", 42.02, ""), ("again.", 42.26, " ")])]),
    (42.967, 43.533, "glow", [("C", [("But", 43.08, ""), ("instead", 43.16, " "), ("of", 43.42, " ")])]),
    (43.533, 44.867, "glow", [("L", [("retiring", 43.56, "")]), ("R", [("to", 43.96, ""), ("a", 44.18, " "), ("beach,", 44.32, " ")])]),
    (44.867, 46.10, "glow", [("L", [("Palmer", 45.10, ""), ("takes", 45.30, " "), ("his", 45.44, " ")]), ("R", [("flip-flops", 45.68, "")])]),
    (46.10, 46.967, "glow", [("L", [("into", 46.12, "")]), ("R", [("the", 46.36, ""), ("Pentagon", 46.56, "")])]),
    (46.967, 47.933, "glow", [("C", [("and", 46.98, ""), ("starts", 47.30, " "), ("building", 47.58, " ")])]),
    (47.933, 48.867, "mb", [("C", [("weapons.", 47.92, "")])]),
    (48.867, 49.733, "glow", [("L", [("He", 48.98, ""), ("names", 49.08, " ")]), ("R", [("the", 49.26, ""), ("company,", 49.44, " ")])]),
    (50.60, 51.30, "glow", [("L", [("after", 50.66, "")]), ("R", [("the", 50.88, ""), ("sword", 51.06, " ")])]),
    (51.30, 52.133, "glow", [("L", [("from", 51.32, "")]), ("R", [("Lord", 51.56, ""), ("of", 51.72, " "), ("the", 51.82, " "), ("Rings", 51.92, " ")])]),
    (52.133, 52.90, "glow", [("C", [("that", 52.14, ""), ("was", 52.38, " "), ("broken", 52.52, " ")])]),
    (52.90, 54.267, "glow", [("C", [("and", 52.90, ""), ("forged", 53.20, " "), ("again,", 53.50, " ")])]),
    (54.267, 54.933, "glow", [("L", [("built", 54.34, "")]), ("R", [("drones", 54.52, "")])]),
    (54.933, 56.30, "glow", [("L", [("that", 54.94, ""), ("hunt", 55.16, " ")]), ("R", [("on", 55.38, ""), ("their", 55.56, " "), ("own,", 55.70, " ")])]),
    (56.30, 57.933, "glow", [("L", [("towers", 56.44, "")]), ("R", [("that", 56.78, ""), ("never", 57.02, " "), ("sleep,", 57.34, " ")])]),
    (57.933, 59.233, "glow", [("L", [("fighter", 58.08, ""), ("jets", 58.42, " ")]), ("R", [("with", 58.72, ""), ("no", 58.96, " ")])]),
    (59.233, 60.067, "glow", [("C", [("pilots,", 59.24, "")])]),
    (60.067, 60.567, "glow", [("C", [("And", 60.20, ""), ("one", 60.34, " ")])]),
    (60.567, 62.333, "glow", [("L", [("brain", 60.58, "")]), ("C", [("running", 60.90, "")]), ("R", [("all", 61.28, ""), ("of", 61.64, " "), ("it.", 61.78, " ")])]),
    (62.333, 63.033, "glow", [("C", [("Silicon", 62.58, ""), ("Valley", 62.74, "")])]),
    (63.033, 63.633, "glow", [("L", [("hated", 63.08, ""), ("it,", 63.50, " ")])]),  # then the protest sign alone
    (63.933, 65.40, "glow", [("L", [("but", 64.06, ""), ("Palmer", 64.24, " ")]), ("R", [("didn't", 64.44, ""), ("care.", 64.78, " ")])]),
    (65.40, 66.533, "glow", [("L", [("He", 65.48, ""), ("goes", 65.58, " ")]), ("C", [("toe", 65.76, ""), ("to", 66.06, " "), ("toe", 66.18, " ")]), ("R", [("with", 66.42, "")])]),
    # Lockheed, Boeing, Northrop Grumman: their own logos fill the frame (as the reference's brand card), no caption
    (68.30, 68.967, "glow", [("C", [("Northrop", 68.30, ""), ("Grumman.", 68.33, "")])]),
    (68.967, 69.933, "glow", [("L", [("And", 69.12, ""), ("guess", 69.20, " ")]), ("R", [("what?", 69.32, "")])]),
    (69.933, 71.433, "glow", [("L", [("He", 69.98, ""), ("beats", 70.16, " ")]), ("R", [("all", 70.38, ""), ("of", 70.76, " "), ("them.", 70.92, " ")])]),
    (71.433, 72.20, "glow", [("C", [("Peter", 71.68, ""), ("Thiel's", 71.84, "")])]),
    (72.20, 72.90, "glow", [("C", [("Founders", 72.22, ""), ("Fund", 72.50, "")])]),
    (72.90, 73.567, "glow", [("L", [("backed", 72.90, "")]), ("R", [("the", 73.08, ""), ("company", 73.24, " ")])]),
    (73.567, 74.733, "glow", [("L", [("and", 73.58, ""), ("military", 73.84, " ")]), ("R", [("contracts", 74.28, "")])]),
    (74.733, 75.167, "glow", [("C", [("started", 74.86, "")])]),
    (75.167, 76.333, "glow", [("C", [("rolling", 75.20, ""), ("in.", 75.58, " ")])]),
    (76.333, 77.333, "mb", [("C", [("Zuckerberg?", 76.52, "")])]),
    (77.333, 78.30, "glow", [("L", [("He", 77.38, ""), ("came", 77.58, " "), ("back", 77.76, " ")]), ("R", [("to", 78.00, ""), ("build", 78.16, " ")])]),
    (78.30, 79.40, "glow", [("L", [("military", 78.34, "")]), ("C", [("headsets", 78.78, "")]), ("R", [("with", 79.14, "")])]),
    (79.40, 79.80, "glow", [("C", [("him.", 79.42, "")])]),
]


def fr(t):
    return int(round(t * FPS)) - F0


def esc(s):
    return html.escape(s, quote=False)


def word_html(wid, text, style, join):
    tight = ' style="margin-left:0.03em"' if join == "" else ""
    t = esc(text)
    if style in ("card", "cardbig"):
        return f'<span class="w" id="{wid}"{tight}><span class="t">{t}</span></span>'
    return (f'<span class="w" id="{wid}"{tight}><span class="g2" aria-hidden="true">{t}</span>'
            f'<span class="g" aria-hidden="true">{t}</span><span class="t">{t}</span>'
            f'<span class="f" aria-hidden="true"><span class="fg2">{t}</span><span class="fg">{t}</span>'
            f'<span class="ft">{t}</span></span></span>')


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
                if style in ("card", "cardbig"):
                    js.append(f'  cut("#{wid} .t", {f});')
                elif style == "mb":
                    js.append(f'  slide("#{wid}", {f}, {b}, "mb{wid}");')
                    mbs.append(f"mb{wid}")
                else:
                    js.append(f'  bloom("#{wid}", {f});')
            parts.append(f'<div class="slot {slot}">{"".join(ws)}</div>')
        groups_html.append(
            f'    <div id="{gid}" class="cap {style} clip" data-start="{a / FPS:.4f}" data-duration="{(b - a) / FPS:.4f}" '
            f'data-track-index="{2 + gi % 2}" data-layout-allow-overlap=""'
            + (' data-motion-blur="off"' if style == "mb" else "") + '>'
            f'{"".join(parts)}</div>')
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
    /* L11-L29 ("At 21, Zuckerberg buys the whole thing..." to "...military headsets with him.").
       Mounted at VO 32.3333 s; here 0 s = VO frame 970. Footage: scripts/build_l11_l29.py. Captions generated by
       scripts/l11_captions.py from its table (edit the table and re-run, or edit here). */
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
    .cap {{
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
    .w {{
      position: relative;
      display: inline-block;
    }}
    /* the settled word: #DFDFDF with a soft white halo (measured: a wide glow of ~40 px plus a tight one) */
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
    /* the one-frame bloom: the word blurred ~12 px inside a very bright halo */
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
    .w .ft {{ -webkit-text-stroke: 6px #ffffff; filter: blur(12px); }}
    .w .fg {{ -webkit-text-stroke: 34px #ffffff; filter: blur(50px); }}
    .w .fg2 {{ -webkit-text-stroke: 50px #ffffff; filter: blur(110px); opacity: 0.9; }}
    /* light card: small black words, then one big black word; cut on, no glow */
    .card .slot {{ font-size: 72px; top: 516px; }}
    .card .slot.L {{ left: 300px; }}
    .card .slot.R {{ right: 300px; }}
    .card .w .t, .cardbig .w .t {{ color: #141414; text-shadow: none; }}
    .cardbig .slot {{ font-size: 240px; font-weight: 500; top: 400px; letter-spacing: -0.01em; }}
    /* the gallery: the reference's 'it was the' measures Inter 100 px, over the framed shot */
    .gal .slot {{ font-size: 100px; top: 496px; }}
    /* motion-blur slide-ins (the second reference's big words: cap height ~200 px, so ~250 px type), a stronger glow */
    .mb .slot {{ font-size: 250px; font-weight: 600; top: 395px; letter-spacing: -0.01em; }}
    .mb .w .t {{ color: #f2f2f2; text-shadow: 0 0 6px rgba(255, 255, 255, 0.55), 0 0 20px rgba(255, 255, 255, 0.3); }}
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
      const cut = (sel, f) => tl.set(sel, {{ opacity: 1 }}, F(f));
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
    print("wrote compositions/l11-l29.html:", len(G), "groups,", len(js), "words")


if __name__ == "__main__":
    main()
