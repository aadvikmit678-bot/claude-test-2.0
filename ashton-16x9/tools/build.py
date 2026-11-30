#!/usr/bin/env python3
"""Write index.html and compositions/*.html for the 16:9 Ashton edit (HyperFrames, 1920x1080, 30 fps, 25.8 s).

0-17.77 s follows reel DfMw6OWiKAF's opening beat for beat (its cuts, photo-negative patches, smoke, flashes, the
dotted card, the logo on white, black-and-white cinema with flipping money, teal film clips, the typed line, the
spaced small caps, the dot-matrix finale), in its type (a tight neo-grotesque: Inter Display) and in Raw Canvas
colours (the reel's red pages are black, its teal accent is mint). 17.77-25.8 s is the earlier edit, re-laid for
16:9: the CNBC card, the trading floor (new type), the polaroid wall.

Every time is a frame of the voice file (30 fps). A scene host starts half a frame early, so frame k of a scene is
sampled at local time (k + 0.5)/30 and every cut and word lands on its frame exactly.

Run: python3 tools/build.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FPS = 30
TOTAL = 1260   # 42.0 s: through "...the ideas everyone else called stupid"
INK, MINT, WHITE, SOFT = "#080808", "#C9F9B8", "#FFFFFF", "#EDEDED"

# word onsets in the voice file (s), force-aligned; a word shows from on(t), one frame before it is heard
T = dict(this=0.10, hollywood=0.32, actor=0.80, just=1.121, turned=1.341, a=1.641, four=1.801, million=3.242,
         bet=3.942, on=4.202, anthropic=4.302, into=5.183, seven=5.503, billion=6.744, dollars=7.224,
         his=8.245, name=8.425, is_=8.845, ashton=9.085, kutcher=9.385,
         you=10.246, might=10.366, know=10.546, him=10.686, as_=10.806, michael=10.966, kelso=11.326,
         the1=11.967, dim=12.187, guy=12.667, from_=12.907, that=13.067, seventy=13.267, show=13.668,
         but=14.428, in1=14.568, real=14.688, life=14.908,
         hes1=15.369, one=15.549, of=15.649, the2=15.729, smartest=15.929, investors=16.389, in2=16.890, tech=17.010,
         hes2=17.821, been=17.962, so=18.242, early=18.543, to=18.803, generational=18.944, companies=19.545,
         it=20.147, almost=20.367, feels=20.668, like=20.888, insider=21.069, trading=21.530,
         skype=22.432, spotify=23.133, uber=24.176, airbnb=24.777)


def on(w):
    return round((T[w] - 0.03) * FPS)


FADE = (0.38, 0.72, 1.0)   # a word's opacity on its first three frames (the reel's entrance)

# the minimal shake of reel DcbRA_hhCVE: After Effects' wiggle(3, 12) on a Transform adjustment layer. A pure function
# of film time (seeded), scaled 1.03 so no edge shows, and only on a scene's still frames (Comp.wig ranges)
WIGGLE_JS = """
function wiggleLayer(tl, sel, ranges, f0, dur) {
  const FREQ = 3, AMP = 12, SCALE = 1.03, FPS = 30;
  const rnd = (s) => () => { s |= 0; s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const knots = (seed, n) => { const r = rnd(seed); return Array.from({length: n}, () => r() * 2 - 1); };
  const kx = knots(7, 400), ky = knots(19, 400);
  const cr = (k, x) => { const i = Math.floor(x), f = x - i, p = (j) => k[Math.max(0, Math.min(k.length - 1, j))];
    const a = p(i - 1), b = p(i), c = p(i + 1), d = p(i + 2);
    return 0.5 * (2 * b + (-a + c) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (-a + 3 * b - 3 * c + d) * f * f * f); };
  const st = {k: 0};
  const apply = () => {
    const k = st.k, kf = Math.floor(k);
    if (!ranges.some(([a, b]) => kf >= a && kf < b)) { gsap.set(sel, {x: 0, y: 0, scale: 1}); return; }
    const t = (f0 + k) / FPS;
    gsap.set(sel, {x: AMP * cr(kx, t * FREQ + 1), y: AMP * cr(ky, t * FREQ + 1), scale: SCALE});
  };
  tl.set(st, {k: 0, onUpdate: apply}, 0);
  tl.to(st, {k: dur, duration: dur / FPS, ease: "none", onUpdate: apply}, 0);
}
"""


FONTS = """
@font-face{font-family:"ID";src:url("assets/fonts/InterDisplay-Light.otf") format("opentype");font-weight:300;}
@font-face{font-family:"ID";src:url("assets/fonts/InterDisplay-Regular.otf") format("opentype");font-weight:400;}
@font-face{font-family:"ID";src:url("assets/fonts/InterDisplay-Medium.otf") format("opentype");font-weight:500;}
@font-face{font-family:"ID";src:url("assets/fonts/InterDisplay-SemiBold.otf") format("opentype");font-weight:600;}
@font-face{font-family:"ID";src:url("assets/fonts/InterDisplay-Bold.otf") format("opentype");font-weight:700;}
@font-face{font-family:"IXB";src:url("assets/fonts/Inter-ExtraBold.woff2") format("woff2");font-weight:800;}
"""
BASE_CSS = """
#root{position:absolute;inset:0;overflow:hidden;}
.full{position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover;}
.layer{position:absolute;inset:0;}
.neg{position:absolute;backdrop-filter:invert(1);-webkit-backdrop-filter:invert(1);}
.t{font-family:"ID",sans-serif;line-height:1;white-space:nowrap;letter-spacing:-0.055em;color:#EDEDED;}
.w{position:relative;display:inline-block;}
.w>.bx{position:absolute;left:-0.06em;right:-0.06em;top:0.08em;bottom:-0.04em;opacity:0;}
.w>.tx{position:relative;opacity:0;}
.row{position:absolute;left:0;width:1920px;display:flex;justify-content:center;align-items:baseline;}
"""


def sec(k):
    return f"{k / FPS:.4f}"


class Comp:
    """one scene: frame k is local (0 = the scene's first frame)"""

    def __init__(self, cid, f0, f1, bg="transparent", css=""):
        self.id, self.f0, self.f1, self.bg, self.css = cid, f0, f1, bg, css
        self.body, self.sets, self.tweens, self.n = [], [], [], 0

    def uid(self, p):
        self.n += 1
        return f"{self.id}-{p}{self.n}"

    def lf(self, f):
        return f - self.f0

    def clip(self, inner_tag, k0, k1, attrs="", style="", track=1, cls="full"):
        """a timed element shown on local frames k0..k1-1"""
        i = self.uid("c")
        self.body.append(f'<{inner_tag} id="{i}" class="clip {cls}" data-start="{sec(k0)}" data-duration="{sec(k1 - k0)}" '
                         f'data-track-index="{track}" {attrs} style="{style}"></{inner_tag}>')
        return i

    def video(self, src, k0, k1, z=1, style="", media_start=0.0, look=""):
        return self.clip("video", k0, k1, f'src="{src}" data-media-start="{media_start:.4f}" muted playsinline',
                         f"z-index:{z};{style}", cls=f"full {look}".strip())

    def img(self, src, k0, k1, z=1, style="", cls="full"):  # cls may add a look class
        i = self.uid("i")
        pos = "" if "full" in cls else "position:absolute;"
        self.body.append(f'<img id="{i}" class="clip {cls}" src="{src}" data-start="{sec(k0)}" data-duration="{sec(k1 - k0)}" '
                         f'data-track-index="1" style="{pos}z-index:{z};{style}">')
        return i

    def box(self, k0, k1, style, z=50, track=4, cls=""):
        return self.clip("div", k0, k1, "", f"position:absolute;z-index:{z};{style}", track, cls)

    def neg(self, k0, k1, left, top, w, h, z=80):
        return self.box(k0, k1, f"left:{left}px;top:{top}px;width:{w}px;height:{h}px;", z, 5, "neg")

    def words(self, k0, k1, words, style, row_style, z=60, wrap="row", blend=False, fade=True):
        """a line of words in one timed container; each word (text, frame, extra-style) fades in over three frames
        from its frame (the reel's entrance; fade=False shows it whole). blend: white type in difference mode (the
        reel's: light over dark, black over its white card). Returns {word: id, "@row": container, "@blend": blend}."""
        cont = self.uid("l")
        ids = {"@row": cont, "@blend": blend}
        spans = []
        for item in words:
            text, k = item[0], item[1]
            extra = item[2] if len(item) > 2 else ""
            wid = self.uid("w")
            ids[text] = wid
            spans.append(f'<span class="w" id="{wid}" style="{extra}"><span class="bx" id="{wid}b"></span>'
                         f'<span class="tx" id="{wid}t">{text}</span></span>')
            ids.setdefault("@words", []).append(wid)
            for j, o in enumerate(FADE if fade else (1.0,)):
                self.set(f"#{wid}t", f"{{opacity:{o}}}", k + j)
        bl = "mix-blend-mode:difference;" if blend else ""
        self.body.append(f'<div id="{cont}" class="clip {wrap}" data-start="{sec(k0)}" data-duration="{sec(k1 - k0)}" '
                         f'data-track-index="3" style="z-index:{z};{bl}{row_style}"><div class="t" style="position:relative;{style}">'
                         f'<span id="{cont}lb" style="position:absolute;left:-0.05em;right:-0.14em;top:0.12em;bottom:-0.03em;opacity:0;"></span>'
                         + "".join(spans) + "</div></div>")
        return ids

    def typed(self, k0, k1, chars, style, row_style, z=60, blend=False):
        """characters [(char, frame)] typed into one line, each fading in over three frames; returns the line's id"""
        cont = self.uid("y")
        spans = []
        for ch, k in chars:
            sid = self.uid("ch")
            spans.append(f'<span id="{sid}" style="opacity:0;">{"&nbsp;" if ch == " " else ch}</span>')
            for j, o in enumerate(FADE):
                self.set(f"#{sid}", f"{{opacity:{o}}}", k + j)
        bl = "mix-blend-mode:difference;" if blend else ""
        self.body.append(f'<div id="{cont}" class="clip row" data-start="{sec(k0)}" data-duration="{sec(k1 - k0)}" '
                         f'data-track-index="3" style="z-index:{z};{bl}{row_style}"><div class="t" id="{cont}t" style="position:relative;{style}">'
                         f'<span id="{cont}b" style="position:absolute;left:-0.05em;right:-0.03em;top:0.12em;bottom:-0.04em;opacity:0;"></span>'
                         '<span style="position:relative;">' + "".join(spans) + "</span></div></div>")
        return cont

    def typed_flash(self, cont, k, n, box, text, back, blend=True):
        """the reel's box over a line being typed ("No warnin"), n frames"""
        if blend:
            self.set(f"#{cont}", "{mixBlendMode:'normal'}", k)
            self.set(f"#{cont}", "{mixBlendMode:'difference'}", k + n)
        self.set(f"#{cont}b", f"{{opacity:1,backgroundColor:'{box}'}}", k)
        self.set(f"#{cont}t", f"{{color:'{text}'}}", k)
        self.set(f"#{cont}b", "{opacity:0}", k + n)
        self.set(f"#{cont}t", f"{{color:'{back}'}}", k + n)

    def row_flash(self, ids, k, n, box, text, back=""):
        """one box behind a whole line for n frames (the reel's white box behind "in AI")"""
        row = ids["@row"]
        if ids.get("@blend"):
            self.set(f"#{row}", "{mixBlendMode:'normal'}", k)
            self.set(f"#{row}", "{mixBlendMode:'difference'}", k + n)
        self.set(f"#{row}lb", f"{{opacity:1,backgroundColor:'{box}'}}", k)
        self.set(f"#{row}lb", "{opacity:0}", k + n)
        for wid in ids["@words"]:
            self.set(f"#{wid}t", f"{{color:'{text}'}}", k)
            self.set(f"#{wid}t", f"{{color:'{back}'}}", k + n)
            for i in range(n):
                self.set(f"#{wid}t", "{opacity:1}", k + i)

    def flash(self, ids, keys, k, n, box, text, back=""):
        """the reel's highlight on a line: boxes behind the words for n frames, the words whole meanwhile
        (the blend is switched off so the box keeps its colour)"""
        if ids.get("@blend"):
            self.set(f"#{ids['@row']}", "{mixBlendMode:'normal'}", k)
            self.set(f"#{ids['@row']}", "{mixBlendMode:'difference'}", k + n)
        for key in keys:
            self.flash_box(ids[key], k, n, box, text, back)
            for i in range(n):
                self.set(f"#{ids[key]}t", "{opacity:1}", k + i)

    def flash_box(self, wid, k, n, box_color, text_color, back_color=None):
        """the reel's highlight: a coloured box behind a word for n frames, the word recoloured"""
        self.set(f"#{wid}b", f"{{opacity:1,backgroundColor:'{box_color}'}}", k)
        self.set(f"#{wid}t", f"{{color:'{text_color}'}}", k)
        self.set(f"#{wid}b", "{opacity:0}", k + n)
        self.set(f"#{wid}t", f"{{color:'{back_color or ''}'}}", k + n)

    def set(self, sel, props, k):
        self.sets.append((k, f'tl.set("{sel}",{props},{sec(k)});'))

    def tween(self, js):
        self.tweens.append(js)

    def html(self, extra_head=""):
        dur = self.f1 - self.f0
        wig = getattr(self, "wig", None)
        lines = [f"<template>{extra_head}<style>{FONTS}{BASE_CSS}#root{{background:{self.bg};}}{self.css}</style>",
                 f'<div id="root" data-composition-id="{self.id}" data-width="1920" data-height="1080" data-duration="{sec(dur)}">']
        if wig:
            # the scene's ground inside the floating layer: its blend-mode type and negative patches need it as backdrop
            lines.append(f'<div id="{self.id}-wg" class="layer" data-motion-blur="off" data-layout-allow-overflow><div class="layer" style="background:{self.bg};"></div>')
        lines += self.body
        if wig:
            lines.append("</div>")
        lines.append("</div>")
        lines.append("<script>(function(){")
        lines.append("const tl = gsap.timeline({ paused: true });")
        lines.append(f"tl.set({{}}, {{}}, {sec(dur)});")
        lines += [s for _, s in sorted(self.sets, key=lambda x: x[0])]
        lines += self.tweens
        if wig:
            lines.append(WIGGLE_JS)
            lines.append(f'wiggleLayer(tl, "#{self.id}-wg", {json.dumps(wig)}, {self.f0}, {dur});')
        lines.append(f'window.__timelines["{self.id}"] = tl;')
        lines.append("})();</script></template>")
        return "\n".join(lines)


COMPS = []


def comp(*a, **k):
    c = Comp(*a, **k)
    COMPS.append(c)
    return c


exec(open(os.path.join(ROOT, "tools", "scenes_open.py")).read())   # A-J: the reel's opening (SHOTLIST.md)

# ================================================================ K: 533-611 "he's been so early to generational companies"
# kept from the earlier edit (the user likes its type): the CNBC card, captions in it, then the card whips away
k = comp("c_k", 533, 611, "transparent", """
.card{position:absolute;left:495.645px;top:141.99px;width:928.71px;height:796.02px;border-radius:46px;overflow:hidden;background:#111;}
.cap{position:absolute;left:0;width:928.71px;top:521.7px;text-align:center;font-family:"IXB";font-weight:800;font-size:87px;
 line-height:1;letter-spacing:-0.03em;color:#fff;text-shadow:0 0 22px rgba(0,0,0,0.38),0 3px 8px rgba(0,0,0,0.28);white-space:pre;}
.cap span{opacity:0;}
""")
L = k.lf
cardid = k.uid("card")
chunks = [[("he’s", "hes2"), ("been", "been"), ("so", "so")], [("early", "early"), ("to", "to")], [("generational", "generational")], [("companies", "companies")]]
caps_html = []
for ci, ch in enumerate(chunks):
    start = L(on(ch[0][1]))
    end = L(on(chunks[ci + 1][0][1])) if ci + 1 < len(chunks) else 78
    sp = []
    for wi, (wtext, wk) in enumerate(ch):
        sid = k.uid("cw")
        sp.append(f'<span id="{sid}">{wtext}{" " if wi < len(ch) - 1 else ""}</span>')
        k.set(f"#{sid}", "{opacity:1}", L(on(wk)))
    caps_html.append(f'<div id="c_k-cap{ci}" class="clip cap" data-start="{sec(start)}" data-duration="{sec(end - start)}" data-track-index="3" style="position:absolute;">{"".join(sp)}</div>')
k.body.append(f'<div id="{cardid}" class="card" style="transform-origin:50% 50%;"><video id="c_k-video" class="clip" src="assets/clips/k_card.mp4" '
              f'data-start="0" data-duration="{sec(78)}" data-track-index="1" muted playsinline style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;"></video>'
              + "".join(caps_html) + "</div>")
k.css += "#root{perspective:1800px;}"
k.tween(f'tl.fromTo("#{cardid}",{{scale:1}},{{scale:1.025,ease:"sine.inOut",duration:{sec(63)}}},0);')
k.tween(f'tl.to("#{cardid}",{{y:-430,rotationX:12,rotationZ:-4,scale:0.123,ease:"power3.in",duration:{sec(15)}}},{sec(63)});')
k.tween(f'tl.to("#{cardid}",{{opacity:0,ease:"none",duration:{sec(3)}}},{sec(75)});')

# ================================================================ L: 599-673 "it almost feels like insider trading"
# the trading floor in mint, a ticker of his companies; the words now in the reel's type (no italics): a small light
# line and a large regular line, each word arriving in a mint highlight box; the floor then shrinks into the wall
l = comp("c_l", 599, 673, "transparent", f"""
.tick{{position:absolute;left:-210px;top:842px;width:2340px;height:92px;transform:rotate(-3deg);background:rgba(8,8,8,0.9);
 border-top:2px solid rgba(201,249,184,0.5);border-bottom:2px solid rgba(201,249,184,0.5);overflow:hidden;}}
.tickrow{{position:absolute;left:0;top:0;height:88px;display:flex;align-items:center;white-space:pre;font-family:"IXB";font-weight:800;
 font-size:44px;letter-spacing:0.02em;color:{MINT};}}
.tickrow span{{display:inline-flex;align-items:center;gap:14px;margin-right:38px;}}
.tri{{width:0;height:0;border-left:14px solid transparent;border-right:14px solid transparent;border-bottom:24px solid {MINT};display:inline-block;}}
""")
L = l.lf
l.body.append(f'<div id="c_l-clip" class="layer"><div id="c_l-floor" class="layer" style="transform-origin:960px 540px;">'
              f'<div id="c_l-push" class="layer" style="transform-origin:960px 540px;"><img class="full" src="assets/img/l_nyse.jpg" style="width:1920px;height:1080px;">'
              f'<div id="c_l-shade" class="layer" style="background:radial-gradient(70% 60% at 50% 45%, rgba(8,8,8,0.62) 0%, rgba(8,8,8,0.28) 60%, rgba(8,8,8,0.1) 100%);"></div></div>'
              f'<div id="c_l-tick" class="tick"><div id="c_l-tickrow" class="tickrow">'
              + "".join(f'<span>{n}<i class="tri"></i></span>' for n in ["SKYPE", "SPOTIFY", "UBER", "AIRBNB", "ANTHROPIC"] * 5)
              + "</div></div></div></div>")
l.body.append('<div id="c_l-type" class="layer" style="z-index:60;">')
small = l.words(0, 74, [("it", L(on("it"))), (" almost", L(on("almost"))), (" feels", L(on("feels"))), (" like", L(on("like")))],
                "font-size:54px;font-weight:300;color:#F0F0F0;letter-spacing:-0.035em;white-space:pre;text-shadow:0 2px 14px rgba(0,0,0,0.5);",
                "top:388px;", 61)
big = l.words(L(on("insider")), 74, [("insider", L(on("insider")), "margin-right:40px;"), ("trading", L(on("trading")))],
              "font-size:160px;font-weight:400;color:#F6F6F6;letter-spacing:-0.06em;text-shadow:0 3px 24px rgba(0,0,0,0.45);",
              "top:470px;", 62)
l.flash_box(big["insider"], L(on("insider")), 2, MINT, INK, "#F6F6F6")
l.flash_box(big["trading"], L(on("trading")), 2, MINT, INK, "#F6F6F6")
l.body.append("</div>")
SHRINK0, SHRINK1 = 647 - 599, 661 - 599
l.tween(f"""
(function(){{
  const W = window.AKWALL;
  const cam = W.cameraAt(127.5), o = W.OBJECTS[0], r = W.CARD.rect;
  const p = [[r[0], r[1]], [r[0] + r[2], r[1]], [r[0] + r[2], r[1] + r[3]], [r[0], r[1] + r[3]]].map(c => W.project(cam, o, c));
  const d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
  const Q = {{cx: (p[0][0] + p[1][0] + p[2][0] + p[3][0]) / 4, cy: (p[0][1] + p[1][1] + p[2][1] + p[3][1]) / 4,
             w: (d(p[0], p[1]) + d(p[3], p[2])) / 2, h: (d(p[0], p[3]) + d(p[1], p[2])) / 2}};
  // the floor arrives pulled back (the card in front recedes faster), drifts in, then shrinks into the wall's card
  tl.fromTo("#c_l-push", {{scale: 1.5}}, {{scale: 1.06, ease: "power3.out", duration: {sec(16)}}}, 0);
  tl.to("#c_l-push", {{scale: 1.10, ease: "none", duration: {sec(SHRINK0 - 16)}}}, {sec(16)});
  tl.fromTo("#c_l-clip", {{opacity: 0}}, {{opacity: 1, ease: "none", duration: {sec(4)}}}, 0);
  tl.fromTo("#c_l-tickrow", {{x: 0}}, {{x: -660, ease: "none", duration: {sec(74)}}}, 0);
  const st = {{u: 0}};
  const kEnd = Q.w / (1920 * 1.10);   // the photo's width ends as the card's
  const apply = () => {{
    const u = st.u, k = Math.pow(kEnd, u);
    const cx = 960 + (Q.cx - 960) * u, cy = 540 + (Q.cy - 540) * u;
    const cw = Math.min(1920, 1920 * 1.10 * k), ch = 1080 * Math.pow(Q.h / 1080, u);
    const rr = 46 * cw / 928.71 * Math.min(1, u / 0.3);
    const ins = [Math.max(0, cy - ch / 2), Math.max(0, 1920 - cx - cw / 2), Math.max(0, 1080 - cy - ch / 2), Math.max(0, cx - cw / 2)];
    document.getElementById("c_l-clip").style.clipPath = `inset(${{ins[0]}}px ${{ins[1]}}px ${{ins[2]}}px ${{ins[3]}}px round ${{rr}}px)`;
    document.getElementById("c_l-floor").style.transform = `translate(${{cx - 960}}px, ${{cy - 540}}px) scale(${{k}})`;
    document.getElementById("c_l-shade").style.opacity = String(1 - u);
    document.getElementById("c_l-tick").style.opacity = String(Math.max(0, 1 - u / 0.6));
    document.getElementById("c_l-clip").style.visibility = u >= 0.999 ? "hidden" : "visible";
  }};
  tl.set(st, {{u: 0, onUpdate: apply}}, 0);
  tl.to(st, {{u: 1, ease: "power3.inOut", duration: {sec(SHRINK1 - SHRINK0)}, onUpdate: apply}}, {sec(SHRINK0)});
  // the words hang on, then leave upwards with the camera's dive
  tl.to("#c_l-type", {{y: -620, ease: "power3.in", duration: {sec(11)}}}, {sec(SHRINK1)});
  tl.to("#c_l-type", {{opacity: 0, ease: "none", duration: {sec(8)}}}, {sec(SHRINK1 + 3)});
}})();""")

# ================================================================ M: 648-774 "Skype, Spotify, Uber, Airbnb"
# the polaroid wall (scene.js at 16:9): the floor is the card it pulled back into; the camera swoops onto each
# company's polaroid as it is named, the name set beside it in mint
m = comp("c_m", 648, 774, INK, """
.ly{position:absolute;left:0;top:0;transform-origin:0 0;backface-visibility:visible;}
.ly img{display:block;width:100%;height:100%;}
""")
PHOTO = dict(pTL="wall_boards.jpg", pTR="wall_tc50.jpg", pR="wall_bill.jpg", pBR="wall_office.jpg", skype="tile_skype.png",
             spotify="tile_spotify.png", uber="tile_uber.png", airbnb="tile_airbnb.png", pass1="tile_sv.png",
             pass2="wall_battlefield.jpg", pass3="wall_oseary.jpg")
LABEL_AT = {b: on(b) for b in ("skype", "spotify", "uber", "airbnb")}
LABEL_RECT = [420, -110, 700, 230]                       # beside the polaroid, in its plane (local px)
m_layers = []
for oid, ph in PHOTO.items():
    m_layers.append(f'<div class="ly" id="m-{oid}-photo" style="width:644px;height:657.5px;"><img src="assets/img/{ph}" style="object-fit:cover;"></div>')
    m_layers.append(f'<div class="ly" id="m-{oid}-frame" style="width:735.5px;height:887.6px;"><img src="assets/img/polaroid_frame.png"></div>')
    m_layers.append(f'<div class="ly" id="m-{oid}-clover" style="width:100px;height:99px;"><img src="assets/img/clover.png"></div>')
    if oid in LABEL_AT:
        x0, y0, w, h_ = LABEL_RECT
        m_layers.append(f'<div class="ly" id="m-{oid}-label" style="width:{w}px;height:{h_}px;opacity:0;"><svg width="{w}" height="{h_}" '
                        f'viewBox="{x0} {y0} {w} {h_}" style="display:block;overflow:visible;"><text x="440" y="45" '
                        f'font-family="IXB" font-weight="800" font-size="165.9" letter-spacing="-4.11" fill="{MINT}">{oid}</text></svg></div>')
m_layers.append('<div class="ly" id="m-card-card" style="width:928.71px;height:796.02px;border-radius:46px;overflow:hidden;">'
                '<img src="assets/img/l_nyse.jpg" style="object-fit:cover;"></div>')
m.body.append('<div id="m-world" class="layer">' + "".join(m_layers) + "</div>")
m.tween(f"""
(function(){{
  const W = window.AKWALL;
  const OFFSET = 533.4;                 // film frame of the brief's frame 0
  const LABEL_AT = {json.dumps(LABEL_AT)};
  const labels = {{}};
  for (const b of Object.keys(LABEL_AT)) labels[b] = [{{key: "label", rect: {json.dumps(LABEL_RECT)}}}];
  const el = {{}};
  document.querySelectorAll("#m-world .ly").forEach(n => {{ el[n.id] = n; }});
  const st = {{f: 647.5}};
  const render = () => {{
    const f = st.f;
    const s = W.sampleAt(f - OFFSET, labels);
    s.order.forEach((id, rank) => {{
      const o = s.objs.find(x => x.id === id);
      for (const [k, m] of Object.entries(o.layers)) {{
        const n = el[`m-${{id}}-${{k}}`];
        if (!n) continue;
        n.style.transform = W.css(m);
        n.style.zIndex = k === "label" ? "1000" : String(rank * 4 + ({{photo: 0, frame: 1, clover: 2, card: 0}})[k]);
        n.style.visibility = o.visible ? "visible" : "hidden";
        if (k === "label") n.style.opacity = f >= LABEL_AT[id] - 0.5 ? "1" : "0";
      }}
    }});
  }};
  tl.set(st, {{f: 647.5, onUpdate: render}}, 0);
  tl.to(st, {{f: 773.5, ease: "none", duration: {sec(126)}, onUpdate: render}}, 0);
}})();""")


exec(open(os.path.join(ROOT, "tools", "scenes_next.py")).read())   # 25.8-42 s


# ================================================================ write
def host(c, z):
    return (f'<div id="h-{c.id}" data-composition-id="{c.id}" data-composition-src="compositions/{c.id}.html" '
            f'data-start="{(c.f0 - 0.5) / FPS if c.f0 else 0:.4f}" data-duration="{(c.f1 - c.f0 + (0.5 if c.f0 else 0)) / FPS:.4f}" '
            f'data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080" '
            f'style="position:absolute;inset:0;z-index:{z};"></div>')


os.makedirs(f"{ROOT}/compositions", exist_ok=True)
for c in COMPS:
    head = '<script src="assets/js/wall.js"></script>' if c.id in ("c_l", "c_m") else ""
    open(f"{ROOT}/compositions/{c.id}.html", "w").write(c.html(head))
Z = {"c_m": 1, "c_l": 2, "c_k": 3}
hosts = "\n      ".join(host(c, Z.get(c.id, 10 + i)) for i, c in enumerate(COMPS))
index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script src="assets/js/wall.js"></script>
    <style>
      :root {{ --ground: {INK}; --ink: #ffffff; --mint: {MINT}; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: var(--ground); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL / FPS:.4f}" data-width="1920" data-height="1080"
         data-motion-blur="on" data-motion-blur-events="on" data-motion-blur-shutter="300" style="position:absolute;inset:0;background:var(--ground);">
      {hosts}
      <audio id="vo" src="assets/audio/vo.wav" data-start="0" data-duration="{TOTAL / FPS:.4f}" data-track-index="9" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(f"{ROOT}/index.html", "w").write(index)
LOOKS = {
    "pop": {"preset": "deep-contrast", "intensity": 0.55, "adjust": {"vibrance": 0.15}, "details": {"grain": 0.18}},
    "bw": {"preset": "mono-clean", "intensity": 1, "adjust": {"contrast": 0.28, "blacks": -0.12}, "details": {"grain": 0.32, "vignette": 0.3}},
    "bwn": {"preset": "mono-clean", "intensity": 1, "adjust": {"exposure": -0.75, "contrast": 0.36, "blacks": -0.18}, "details": {"grain": 0.32, "vignette": 0.45}},
    "bwd": {"preset": "mono-clean", "intensity": 1, "adjust": {"exposure": -0.45, "contrast": 0.32, "blacks": -0.15}, "details": {"grain": 0.32, "vignette": 0.4}},
    "teal": {"adjust": {"exposure": -0.28, "contrast": 0.22, "temperature": -0.48, "tint": -0.22, "saturation": -0.32, "shadows": -0.1},
             "details": {"vignette": 0.5, "grain": 0.28}},
    "fade": {"preset": "mono-fade", "intensity": 1, "adjust": {"exposure": 0.12}, "details": {"grain": 0.2}},
}
import subprocess
HF = ["node", "/root/.claude/skills/hyperframes/scripts/plugin-cli.mjs"]
env = dict(os.environ)
env.pop("HYPERFRAMES_BROWSER_PATH", None)
for look, grading in LOOKS.items():
    for c in COMPS:
        f = f"compositions/{c.id}.html"
        if f'full {look}"' not in open(f"{ROOT}/{f}").read():
            continue
        r = subprocess.run(HF + ["media-treatment", "--file", f, "--selector", f"video.{look}, img.{look}", "--grading", json.dumps(grading),
                                 "--apply", "--json"], cwd=ROOT, env=env, capture_output=True, text=True)
        try:
            out = json.loads(r.stdout)
            print(f"  look {look}: {out.get('count', out.get('ok'))} in {f}" + ("" if out.get("ok", True) else f" {out.get('error')}"))
        except Exception:
            print(f"  look {look}: {r.stdout[-300:]} {r.stderr[-300:]}")
print("wrote index.html and", len(COMPS), "compositions:", ", ".join(f"{c.id} {c.f0}-{c.f1}" for c in COMPS))
