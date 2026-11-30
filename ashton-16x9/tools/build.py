#!/usr/bin/env python3
"""Write index.html and compositions/*.html for the 16:9 Ashton edit (HyperFrames, 1920x1080, 30 fps, 42 s).

v5 (the user's notes on v4). 0-17.77 s follows reel DfMw6OWiKAF: a line of type stays while the pictures under it keep
changing (clean interviews, That '70s Show on video, his films), hard cuts and one-frame negatives, no zooms, no
bouncing, no wiggle, plain white type over footage. 17.77-25.8 s and 38.9-42 s are Remotion motion graphics played as
clips (ashton-insider/remotion/src/mg16), rendered with real motion blur after reel DAUZEZkvW5R: the full-frame
interview that closes into a rounded card, the polaroid wall, the camera swooping onto Skype, Spotify, Uber, Airbnb;
the logos for "backed the ideas everyone else called stupid". 25.8-38.9 s: several pictures or videos under every line.
Type: Inter Display, upright, tracking -0.015 to -0.035 em (no double letters touching).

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
.t{font-family:"ID",sans-serif;line-height:1;white-space:nowrap;letter-spacing:-0.02em;color:#EDEDED;}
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

# ================================================================ MG1: 533-774 "he's been so early to generational companies / it almost
# feels like insider trading / Skype, Spotify, Uber, Airbnb": the Remotion motion graphic (ashton-insider/remotion/
# src/mg16/MG1.tsx) after reel DAUZEZkvW5R, rendered with real motion blur: the full-frame CNBC interview closes into a
# rounded card, the card whips back into a wall of polaroids, the camera swoops onto each company as it is named
mg1 = comp("c_mg1", 533, 774, "#F1F0EB")
mg1.video("assets/clips/mg1.mp4", 0, 241, 1)


exec(open(os.path.join(ROOT, "tools", "scenes_next.py")).read())   # 25.8-42 s


# ================================================================ write
def host(c, z):
    return (f'<div id="h-{c.id}" data-composition-id="{c.id}" data-composition-src="compositions/{c.id}.html" '
            f'data-start="{(c.f0 - 0.5) / FPS if c.f0 else 0:.4f}" data-duration="{(c.f1 - c.f0 + (0.5 if c.f0 else 0)) / FPS:.4f}" '
            f'data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080" '
            f'style="position:absolute;inset:0;z-index:{z};"></div>')


os.makedirs(f"{ROOT}/compositions", exist_ok=True)
for c in COMPS:
    open(f"{ROOT}/compositions/{c.id}.html", "w").write(c.html())
hosts = "\n      ".join(host(c, 10 + i) for i, c in enumerate(COMPS))
index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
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
