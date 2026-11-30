"""Write index.html and compositions/ for the cal-ai film (Seth Sternberg / Honor).

Usage (from cal-ai/):  python3 -I tools/build.py

Everything is timed from the audio clock in tools/clock.py (film seconds). Shots and
set pieces are listed below in film time; the generator turns them into one scene file
per section plus one captions file. Edit the lists, re-run, then `npm run check`.
"""
import html, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clock import SEGMENTS, END_CARD, DURATION, film_words  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMP = os.path.join(HERE, "compositions")
os.makedirs(COMP, exist_ok=True)
F = 1 / 30  # one frame

INK = "#FBF8EC"      # warm white (house ink)
DARK = "#141414"     # ink on paper
ACCENT = "#F5B81C"   # Honor yellow, used on Honor and the highlighter only

# --- the house footage grade, copied from the Dimon edit (jpm-dimon/compositions/s01.html) ---
EFFECTS0 = {"blur": 0, "pixelate": 0, "chromaBleed": 0, "tapeDamage": 0, "tapeTracking": 0, "tapeNoise": 1,
            "tapeSpeed": 0.5, "filmArtifacts": 0, "halftone": 0, "halftoneSize": 0, "twoInkPrint": 0,
            "twoInkPrintSize": 0, "ascii": 0, "asciiSize": 0.06578947368421052, "asciiInvert": 0, "asciiStyle": 0,
            "asciiColor": 1, "asciiRotation": 0, "dither": 0, "ditherSize": 0, "bloom": 0, "bloomRadius": 8,
            "monoScreen": 0, "monoScreenSize": 0, "monoScreenAngle": 0, "monoScreenSpread": 0, "monoScreenShape": 0,
            "monoScreenInvert": 0, "scanlines": 0.08, "scanlineCount": 0.17, "scanlineSoftness": 1,
            "chromaticAberration": 0.03, "chromaticAngle": 0, "crtCurvature": 0, "digitalGlitch": 0,
            "digitalGlitchColorSplit": 0, "digitalGlitchLineTear": 0, "digitalGlitchPixelate": 0,
            "digitalGlitchBlockAmount": 0, "digitalGlitchBlockDisplacement": 0, "digitalGlitchBlockOpacity": 0,
            "digitalGlitchSpeed": 0, "engraving": 0, "engravingSpacing": 0.4117647058823529,
            "engravingMinThickness": 0.2, "engravingMaxThickness": 0.4571428571428572, "engravingAngle": 0.25,
            "engravingContrast": 0.4666666666666667, "engravingSharpness": 0.59, "engravingWave": 0.2,
            "engravingWaveFrequency": 0.2222222222222222, "crosshatch": 0, "crosshatchSpacing": 0.28,
            "crosshatchThickness": 0.25, "crosshatchAngle": 0.25, "crosshatchContrast": 0.3333333333333333,
            "crosshatchEdges": 0.5, "crosshatchLineWeight": 0, "crosshatchWave": 0.33,
            "crosshatchWaveFrequency": 0.2222222222222222, "kuwahara": 0, "kuwaharaRadius": 0.14285714285714285,
            "kuwaharaSharpness": 0.3125, "kuwaharaSaturation": 0.5}


def grade(kind="doc"):
    adjust = {"exposure": 0, "contrast": 0.16, "highlights": -0.16, "shadows": -0.02, "whites": 0, "blacks": 0.03,
              "temperature": 0.05, "tint": 0, "vibrance": 0, "saturation": -0.2}
    details = {"vignette": 0.34, "vignetteMidpoint": 0.5, "vignetteRoundness": 0, "vignetteFeather": 0.65,
               "grain": 0.07, "grainSize": 0.2, "grainRoughness": 0.6}
    effects = dict(EFFECTS0)
    if kind == "bw":
        adjust.update(contrast=0.22, saturation=-1)
        details.update(vignette=0.38)
    elif kind == "dim":      # darker plate under big type
        adjust.update(exposure=-0.22, contrast=0.12, saturation=-0.35)
        details.update(vignette=0.45)
    elif kind == "glitch":
        effects.update(digitalGlitch=0.5, digitalGlitchColorSplit=0.55, digitalGlitchLineTear=0.45,
                       digitalGlitchPixelate=0.05, digitalGlitchBlockAmount=0.22, digitalGlitchBlockDisplacement=0.4,
                       digitalGlitchBlockOpacity=0.35, digitalGlitchSpeed=0.8)
    elif kind == "card":     # photos on paper: lighter touch
        adjust.update(contrast=0.08, highlights=-0.08, saturation=-0.12)
        details.update(vignette=0.0, grain=0.05)
        effects.update(scanlines=0, chromaticAberration=0)
    g = {"preset": None, "intensity": 1, "adjust": adjust, "details": details, "effects": effects,
         "lut": None, "colorSpace": "rec709"}
    return html.escape(json.dumps(g, separators=(",", ":")), quote=True)


# ---------------------------------------------------------------- fonts / shared css
FONTS = """
  @font-face { font-family: 'TeX Gyre Heros'; src: url('assets/fonts/TeXGyreHeros-Bold.woff2') format('woff2'); font-weight: 700; font-style: normal; }
  @font-face { font-family: 'Instrument Serif'; src: url('assets/fonts/InstrumentSerif-Regular.woff2') format('woff2'); font-weight: 400; font-style: normal; }
  @font-face { font-family: 'Instrument Serif'; src: url('assets/fonts/InstrumentSerif-Italic.woff2') format('woff2'); font-weight: 400; font-style: italic; }
  @font-face { font-family: 'Inter Tight'; src: url('assets/fonts/InterTight-800.woff2') format('woff2'); font-weight: 800; font-style: normal; }
"""

GLOW_REST_SERIF = "0 0 14px rgba(255,255,255,0.62), 0 0 42px rgba(255,255,255,0.30), 0 0 90px rgba(255,255,255,0.12), 0 3px 10px rgba(0,0,0,0.35)"
GLOW_HOT_SERIF = "0 0 18px rgba(255,255,255,0.85), 0 0 50px rgba(255,255,255,0.45), 0 0 100px rgba(255,255,255,0.18), 0 3px 10px rgba(0,0,0,0.2)"
GLOW_BLOOM = "0 0 22px rgba(255,255,255,1), 0 0 60px rgba(255,255,255,0.95), 0 0 130px rgba(255,255,255,0.7), 0 3px 10px rgba(0,0,0,0)"
GLOW_REST_SANS = "0 0 12px rgba(255,255,255,0.55), 0 0 34px rgba(255,255,255,0.22), 0 3px 10px rgba(0,0,0,0.42)"
GLOW_IN_SANS = "0 0 34px rgba(255,255,255,0.95), 0 0 90px rgba(255,255,255,0.55), 0 3px 10px rgba(0,0,0,0)"


def r3(x):
    return f"{x:.3f}"


# ---------------------------------------------------------------- scenes
class Scene:
    def __init__(self, sid, t0, t1, ground="#070707"):
        self.sid, self.t0, self.t1 = sid, t0, t1
        self.ground = ground
        self.html, self.js, self.css = [], [], []
        self.z = 1
        self.n = 0

    def nid(self, p):
        self.n += 1
        return f"{self.sid}-{p}{self.n:02d}"

    def L(self, t):           # film time -> scene time
        return round(t - self.t0, 3)

    # one full-frame piece of footage (video or image) with its camera
    def shot(self, src, a, b, media_start=0.0, move=("push", 1.0, 1.05), origin="50% 50%", kind="doc",
             rate=None, fit="cover", pos="50% 50%"):
        cid = self.nid("cam")
        mid = self.nid("m")
        dur = round(b - a, 3)
        is_vid = src.endswith(".mp4")
        z = self.z
        self.z += 1
        g = f' data-color-grading="{grade(kind)}"' if kind else ""
        style = f"position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:{fit};object-position:{pos};"
        if is_vid:
            rate_a = f' data-playback-rate="{rate}"' if rate else ""
            media = (f'<video id="{mid}" class="clip" src="{src}" data-start="{r3(self.L(a))}" data-duration="{r3(dur)}" '
                     f'data-media-start="{r3(media_start)}"{rate_a} muted playsinline data-track-index="{z}"{g} style="{style}"></video>')
        else:
            media = (f'<img id="{mid}" class="clip" src="{src}" data-start="{r3(self.L(a))}" data-duration="{r3(dur)}" '
                     f'data-track-index="{z}"{g} style="{style}" alt="">')
        self.html.append(f'<div id="{cid}" class="cam" style="z-index:{z};transform-origin:{origin};">{media}</div>')
        self.cam_js(cid, a, b, move)
        return cid

    def cam_js(self, cid, a, b, move):
        if not move:
            return
        if move[0] == "push":
            s0, s1 = move[1], move[2]
            self.js.append(f'tl.fromTo("#{cid}", {{scale: {s0}}}, {{scale: {s1}, duration: {r3(b - a)}, ease: "none", immediateRender: false}}, {r3(self.L(a))});')
            self.js.append(f'tl.set("#{cid}", {{scale: {s0}}}, 0);')
        elif move[0] == "punch":   # list of (film t, scale, x, y) hard sets
            first = True
            for (t, s, x, y) in move[1]:
                tt = 0 if first else self.L(t)
                first = False
                self.js.append(f'tl.set("#{cid}", {{scale: {s}, x: {x}, y: {y}}}, {r3(tt)});')
        elif move[0] == "drift":    # push plus a lateral drift
            s0, s1, x0, x1 = move[1:]
            self.js.append(f'tl.set("#{cid}", {{scale: {s0}, x: {x0}}}, 0);')
            self.js.append(f'tl.fromTo("#{cid}", {{scale: {s0}, x: {x0}}}, {{scale: {s1}, x: {x1}, duration: {r3(b - a)}, ease: "none", immediateRender: false}}, {r3(self.L(a))});')

    def block(self, a, b, inner, cls="", style="", z=None, attrs=""):
        bid = self.nid("b")
        if z is None:
            z = self.z
            self.z += 1
        self.html.append(f'<div id="{bid}" class="clip {cls}" data-start="{r3(self.L(a))}" data-duration="{r3(b - a)}" '
                         f'data-track-index="{z}" data-layout-allow-overflow data-layout-allow-overlap {attrs} '
                         f'style="position:absolute;inset:0;z-index:{z};{style}">{inner}</div>')
        return bid

    def paper(self, a, b):
        return self.block(a, b, '<img src="assets/img/paper.jpg" alt="" style="position:absolute;left:0;top:0;width:1920px;height:1080px;">')

    def flash(self, t, frames=2, color="#ffffff"):
        self.block(t, t + frames * F, "", style=f"background:{color};", z=900)

    def write(self):
        dur = round(self.t1 - self.t0, 3)
        body = "\n    ".join(self.html)
        js = "\n    ".join(self.js)
        css = "\n".join(self.css)
        doc = f"""<template>
  <style>
{FONTS}
  #root {{ position: absolute; inset: 0; overflow: hidden; background: {self.ground}; }}
  #root .cam {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; will-change: transform; }}
  #root .card {{ position: absolute; background: #FBFAF6; padding: 14px; box-shadow: 0 18px 40px rgba(0,0,0,0.28), 0 4px 10px rgba(0,0,0,0.18); }}
  #root .card img {{ display: block; width: 100%; height: 100%; object-fit: cover; }}
  #root .sans {{ font-family: 'TeX Gyre Heros', Helvetica, sans-serif; font-weight: 700; }}
  #root .serif {{ font-family: 'Instrument Serif', serif; font-weight: 400; }}
{css}
  </style>
  <div id="root" data-composition-id="{self.sid}" data-width="1920" data-height="1080">
    {body}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: {dur} }}, 0);
    {js}
    window.__timelines["{self.sid}"] = tl;
  </script>
</template>
"""
        open(os.path.join(COMP, f"{self.sid}.html"), "w").write(doc)


def card_html(src, w, h, rot=0, kind="card"):
    return (f'<div class="card" style="left:{-w // 2}px;top:{-h // 2}px;width:{w}px;height:{h}px;transform:rotate({rot}deg);">'
            f'<img src="{src}" alt="" data-color-grading="{grade(kind)}"></div>')


SCENES = []


def scene(sid, t0, t1, ground="#070707"):
    s = Scene(sid, t0, t1, ground)
    SCENES.append(s)
    return s


# ================================================================ s01  Andreessen (0.00-10.54)
s = scene("s01", 0.00, 10.54)
# Marc at the pub booth: punch toward him, then a face box on his name
s.shot("assets/clips/andre.mp4", 0.00, 1.12, 0.0, ("push", 1.18, 1.26), origin="64% 38%")
fb = s.block(0.32, 1.12, """
  <div class="fbox" style="position:absolute;left:1130px;top:448px;width:290px;height:300px;border:2px solid rgba(255,255,255,0.9);box-shadow:0 0 12px rgba(255,255,255,0.35);"></div>
  <div class="ftag sans" style="position:absolute;left:1130px;top:404px;padding:6px 10px;background:#FBF8EC;color:#141414;font-size:28px;letter-spacing:0.08em;">MARC ANDREESSEN</div>""", z=60)
s.js.append(f'tl.fromTo("#{fb} .fbox", {{opacity: 0}}, {{opacity: 1, duration: 0.001}}, 0.32);')
s.js.append(f'tl.set("#{fb} .fbox", {{opacity: 0.25}}, {r3(0.32 + F)}); tl.set("#{fb} .fbox", {{opacity: 1}}, {r3(0.32 + 2 * F)});')
s.js.append(f'tl.fromTo("#{fb} .ftag", {{opacity: 0}}, {{opacity: 1, duration: 0.001}}, {r3(0.32 + 2 * F)});')
# young Seth (Meebo, TechCrunch) on "backed his first"
s.shot("assets/clips/meebo_tc.mp4", 1.12, 1.84, 0.4, ("push", 1.06, 1.1), origin="40% 40%")
# paper: the Meebo logo card lands on "company."
s.paper(1.84, 2.40)
mc = s.block(1.84, 2.40, f'<div class="drop" style="position:absolute;left:960px;top:560px;">{card_html("assets/img/meebo_logo.jpg", 520, 520, -3)}</div>')
s.js.append(f'tl.fromTo("#{mc} .drop", {{scale: 1.35, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.2, ease: "expo.out", immediateRender: false}}, 1.84);')
s.js.append(f'tl.set("#{mc} .drop", {{scale: 1.35, opacity: 0}}, 0);')
# Seth at TechCrunch Disrupt 2013, between companies
s.shot("assets/img/disrupt.jpg", 2.40, 3.28, move=("push", 1.04, 1.1), origin="50% 35%")
# the breakfast table
s.shot("assets/clips/andre.mp4", 3.28, 5.36, 1.2, ("punch", [(3.28, 1.0, 0, 0), (4.16, 1.22, -60, 40)]), origin="50% 60%")
# Marc again, tight
s.shot("assets/clips/andre.mp4", 5.36, 7.44, 2.6, ("push", 1.55, 1.68), origin="64% 34%")
# "Series A." on black
s.block(7.44, 8.32, "", style="background:#050505;")
s.flash(7.44, 1)
# "He said, 'We're not even raising money yet.'"  - Seth and Sandy on the couch, dimmed
s.shot("assets/clips/meebo_wide.mp4", 8.32, 10.54, 0.6, ("push", 1.08, 1.15), origin="58% 45%", kind="dim")

# ================================================================ s02  Seth: "No, no, no..." (10.54-12.50)
s = scene("s02", 10.54, 12.50)
s.shot("assets/clips/seth1.mp4", 10.54, 12.50, 4.06,
       ("punch", [(10.54, 1.0, 0, 0), (11.20, 1.14, -40, 20)]), origin="62% 36%")

# ================================================================ s03  This is Seth Sternberg (12.50-21.03)
s = scene("s03", 12.50, 21.03, ground="#E7E4DD")
s.paper(12.50, 14.20)
name = "Seth Sternberg"
letters = "".join(f'<span class="lt">{html.escape(c) if c != " " else "&nbsp;"}</span>' for c in name)
nc = s.block(12.50, 14.20, f"""
  <div class="echo" style="position:absolute;left:0;right:0;top:250px;text-align:center;font-family:'Inter Tight';font-weight:800;font-size:300px;letter-spacing:-0.02em;color:transparent;-webkit-text-stroke:2px rgba(20,20,20,0.13);white-space:nowrap;">STERNBERG</div>
  <img class="cut" src="assets/img/seth_cutout.png" alt="" style="position:absolute;left:980px;top:150px;width:930px;height:930px;object-fit:contain;">
  <div class="this sans" style="position:absolute;left:170px;top:430px;font-size:46px;color:#141414;">This is</div>
  <div class="nm serif" style="position:absolute;left:160px;top:480px;font-size:170px;line-height:1;color:#141414;white-space:nowrap;">{letters}</div>""")
s.flash(12.50, 1)
s.js.append(f'tl.fromTo("#{nc} .cut", {{scale: 1.14, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.36, ease: "expo.out", immediateRender: false}}, 0.0);')
s.js.append(f'tl.set("#{nc} .cut", {{scale: 1.14, opacity: 0}}, 0);')
s.js.append(f'tl.fromTo("#{nc} .echo", {{opacity: 0}}, {{opacity: 1, duration: 0.3, ease: "power2.out", immediateRender: false}}, 0.05);')
s.js.append(f'tl.set("#{nc} .echo", {{opacity: 0}}, 0);')
s.js.append(f'tl.fromTo("#{nc} .this", {{opacity: 0, filter: "blur(10px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "expo.out", immediateRender: false}}, {r3(12.52 - 12.50)});')
s.js.append(f'tl.set("#{nc} .this", {{opacity: 0}}, 0);')
order = [0, 5, 2, 9, 12, 3, 7, 1, 10, 4, 13, 6, 11, 8]   # shuffled decode, as in the Dimon name card
for k, i in enumerate(order):
    t = round(12.92 - 12.50 + k * 0.032, 3)
    s.js.append(f'tl.set("#{nc} .lt:nth-child({i + 1})", {{opacity: 0.18, color: "#8a8780"}}, 0);')
    s.js.append(f'tl.set("#{nc} .lt:nth-child({i + 1})", {{opacity: 0.55, color: "#6f6c66"}}, {t});')
    s.js.append(f'tl.set("#{nc} .lt:nth-child({i + 1})", {{opacity: 1, color: "#141414"}}, {r3(t + 2 * F)});')
# Meebo on paper: the old web client, then the buddy list, then the counter
s.paper(14.20, 17.48)
cc = s.block(14.20, 17.48, f"""
  <div class="c1" style="position:absolute;left:880px;top:560px;">{card_html("assets/img/meebo_ui.jpg", 900, 747, -2.5)}</div>
  <div class="c2" style="position:absolute;left:1240px;top:620px;">{card_html("assets/img/meebo_app.jpg", 760, 473, 3)}</div>
  <div class="c3" style="position:absolute;left:560px;top:640px;">{card_html("assets/img/meebo_signin.jpg", 620, 507, -6)}</div>""")
for cls_, t in ((".c1", 14.20), (".c2", 14.84), (".c3", 15.16)):
    s.js.append(f'tl.set("#{cc} {cls_}", {{scale: 1.3, opacity: 0}}, 0);')
    s.js.append(f'tl.fromTo("#{cc} {cls_}", {{scale: 1.3, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.2, ease: "expo.out", immediateRender: false}}, {r3(t - 14.20)});')
s.js.append(f'tl.fromTo("#{cc}", {{scale: 1, opacity: 1}}, {{scale: 0.92, opacity: 0.35, duration: 0.3, ease: "power2.out", immediateRender: false}}, {r3(15.48 - 12.50)});')
cnt = s.block(15.48, 17.48, """
  <div class="n sans" style="position:absolute;left:0;right:0;top:330px;text-align:center;font-size:230px;letter-spacing:-0.03em;color:#141414;line-height:1;">
    <span class="k k1" style="position:absolute;left:0;right:0;">100</span>
    <span class="k k2" style="position:absolute;left:0;right:0;">100,000</span>
    <span class="k k3" style="position:absolute;left:0;right:0;">100,000,000</span>
  </div>""", z=80)
for k, t in ((1, 15.72), (2, 16.04), (3, 16.36)):
    s.js.append(f'tl.set("#{cnt} .k{k}", {{opacity: 0}}, 0);')
    s.js.append(f'tl.set("#{cnt} .k{k}", {{opacity: 1}}, {r3(t - 12.50)});')
    if k < 3:
        nxt = {1: 16.04, 2: 16.36}[k]
        s.js.append(f'tl.set("#{cnt} .k{k}", {{opacity: 0}}, {r3(nxt - 12.50)});')
# sold it to Google: young Seth in front of the Google wall
s.shot("assets/clips/snapyt.mp4", 17.48, 18.60, 3.0, ("push", 1.1, 1.16), origin="40% 40%")
s.flash(17.48, 1)
# then walked out: Seth at Google I/O 2013
s.shot("assets/clips/gio.mp4", 18.60, 19.80, 0.0, ("push", 1.05, 1.1), origin="45% 40%")
# 18 months later: the months roll on a dimmed I/O frame
s.shot("assets/clips/gio.mp4", 19.80, 21.03, 3.0, ("push", 1.2, 1.24), origin="45% 40%", kind="dim")
roll = "".join(f'<span class="m m{i}" style="position:absolute;left:0;right:0;">{i}</span>' for i in range(1, 19))
rl = s.block(19.80, 21.03, f'<div class="serif" style="position:absolute;left:0;right:0;top:250px;height:420px;text-align:center;font-size:400px;line-height:1;color:{INK};text-shadow:{GLOW_REST_SERIF};">{roll}</div>', z=80)
for i in range(1, 19):
    t = 19.80 + (i - 1) * 0.022 if i < 18 else 19.80 + 17 * 0.022 + 0.03
    s.js.append(f'tl.set("#{rl} .m{i}", {{opacity: 0}}, 0);')
    s.js.append(f'tl.set("#{rl} .m{i}", {{opacity: 1}}, {r3(t - 12.50)});')
    if i < 18:
        s.js.append(f'tl.set("#{rl} .m{i}", {{opacity: 0}}, {r3(t + 0.022 - 12.50)});')

# ================================================================ s04  Seth: Google, jealous (21.03-33.31)
s = scene("s04", 21.03, 33.31)
s.shot("assets/clips/seth2.mp4", 21.03, 23.06, 0.05, ("punch", [(21.03, 1.0, 0, 0)]), origin="62% 36%")
s.shot("assets/clips/gio.mp4", 23.06, 24.06, 6.0, ("push", 1.06, 1.1), origin="45% 40%")
s.shot("assets/clips/seth2.mp4", 24.06, 26.30, 3.08,
       ("punch", [(24.06, 1.06, -20, 10), (25.38, 1.18, -60, 30)]), origin="62% 36%")
s.shot("assets/clips/seth3.mp4", 26.30, 27.48, 0.0, ("punch", [(26.30, 1.0, 0, 0)]), origin="62% 36%")
s.shot("assets/clips/tctv.mp4", 27.48, 28.68, 0.4, ("push", 1.0, 1.05), kind="dim")
s.shot("assets/clips/seth3.mp4", 28.68, 31.16, 2.32, ("punch", [(28.68, 1.08, -30, 10)]), origin="62% 36%")
s.shot("assets/clips/seth3.mp4", 31.16, 33.31, 4.80, ("punch", [(31.16, 1.18, -60, 40), (31.88, 1.32, -110, 70)]), origin="62% 36%")

# ================================================================ s05  The rules (33.31-43.97)
s = scene("s05", 33.31, 43.97, ground="#E7E4DD")
s.paper(33.31, 43.97)
def typed(text):
    return "".join(f'<span class="ch">{html.escape(c) if c != " " else "&nbsp;"}</span>' for c in text)
items = [("1.  Make people's lives better.", 38.13, 39.45),
         ("2.  Millions of people, not one.", 40.93, 41.45),
         ("3.  A hard problem.", 42.75, 43.22)]
rows = "".join(f'<div class="it it{i}" style="position:absolute;left:110px;top:{330 + i * 120}px;font-family:\'IBM Plex Mono\',monospace;font-size:50px;color:#1d1c1a;white-space:nowrap;">{typed(t)}</div>'
               for i, (t, a, b) in enumerate(items))
doc = s.block(33.31, 43.97, f"""
  <div class="sheet" style="position:absolute;left:330px;top:120px;width:1260px;height:860px;background:#FBFAF6;box-shadow:0 22px 50px rgba(0,0,0,0.22),0 4px 12px rgba(0,0,0,0.12);transform:rotate(-1deg);">
    <div class="hd sans" style="position:absolute;left:110px;top:86px;font-size:30px;letter-spacing:0.28em;color:#6d6a63;">COMPANY&nbsp;Nº&nbsp;2</div>
    <div class="ttl serif" style="position:absolute;left:104px;top:138px;font-size:132px;line-height:1;color:#141414;"><span class="hl" style="position:absolute;left:-10px;right:-14px;top:62px;height:52px;background:{ACCENT};opacity:0.85;transform-origin:0 50%;"></span><span style="position:relative;">The rules</span></div>
    {rows}
    <div class="mk" style="position:absolute;left:250px;top:610px;width:470px;height:50px;background:{ACCENT};opacity:0.55;transform-origin:0 50%;"></div>
  </div>""")
s.js.append(f'tl.fromTo("#{doc} .sheet", {{scale: 1, x: 0, y: 0}}, {{scale: 1.07, x: -20, y: -10, duration: {r3(43.97 - 33.31)}, ease: "none", immediateRender: false}}, 0);')
s.js.append(f'tl.set("#{doc} .hd", {{opacity: 0}}, 0); tl.set("#{doc} .hd", {{opacity: 1}}, {r3(34.13 - 33.31)});')
s.js.append(f'tl.set("#{doc} .ttl", {{opacity: 0}}, 0);')
s.js.append(f'tl.fromTo("#{doc} .ttl", {{opacity: 0, filter: "blur(8px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.18, ease: "expo.out", immediateRender: false}}, {r3(36.21 - 33.31)});')
s.js.append(f'tl.set("#{doc} .hl", {{scaleX: 0}}, 0);')
s.js.append(f'tl.fromTo("#{doc} .hl", {{scaleX: 0}}, {{scaleX: 1, duration: 0.3, ease: "power2.out", immediateRender: false}}, {r3(36.35 - 33.31)});')
for i, (t, a, b) in enumerate(items):
    n = len(t)
    for k in range(n):
        tk = a + (b - a) * k / max(1, n - 1)
        s.js.append(f'tl.set("#{doc} .it{i} .ch:nth-child({k + 1})", {{opacity: 0}}, 0); tl.set("#{doc} .it{i} .ch:nth-child({k + 1})", {{opacity: 1}}, {r3(tk - 33.31)});')
s.js.append(f'tl.set("#{doc} .mk", {{scaleX: 0}}, 0);')
s.js.append(f'tl.fromTo("#{doc} .mk", {{scaleX: 0}}, {{scaleX: 1, duration: 0.32, ease: "power2.out", immediateRender: false}}, {r3(43.05 - 33.31)});')
# "Millions of people": the SV100 wall of faces cuts in
s.shot("assets/clips/sv_mosaic.mp4", 39.81, 40.93, 0.3, ("push", 1.0, 1.08), kind="bw")

# ================================================================ s06  Mom (43.97-48.61)
s = scene("s06", 43.97, 48.61)
s.shot("assets/clips/mom.mp4", 43.97, 45.81, 0.5, ("push", 1.08, 1.16), origin="42% 50%", kind="card")
s.shot("assets/clips/senior_tab.mp4", 45.81, 46.85, 0.2, ("push", 1.04, 1.09), origin="50% 45%")
s.shot("assets/clips/mom.mp4", 46.85, 48.61, 3.6, ("push", 1.22, 1.28), origin="50% 55%", kind="dim")
pin = '<svg width="34" height="46" viewBox="0 0 34 46"><path d="M17 0C7.6 0 0 7.5 0 16.8 0 29.4 17 46 17 46s17-16.6 17-29.2C34 7.5 26.4 0 17 0zm0 23.5a6.8 6.8 0 1 1 0-13.6 6.8 6.8 0 0 1 0 13.6z" fill="#FBF8EC"/></svg>'
loc = s.block(46.85, 48.61, f"""
  <svg class="arc" style="position:absolute;left:0;top:0;" width="1920" height="1080" viewBox="0 0 1920 1080">
    <path d="M1500 470 Q 960 170 420 470" fill="none" stroke="#FBF8EC" stroke-width="3" stroke-dasharray="14 12" pathLength="100" style="stroke-dasharray:3 2.4;"/>
  </svg>
  <div class="cover" style="position:absolute;left:0;top:0;width:1920px;height:1080px;"></div>
  <div data-layout-ignore style="position:absolute;left:1240px;top:400px;width:520px;height:300px;background:url(assets/img/scrim.png) center / 100% 100% no-repeat;"></div>
  <div data-layout-ignore style="position:absolute;left:160px;top:400px;width:520px;height:300px;background:url(assets/img/scrim.png) center / 100% 100% no-repeat;"></div>
  <div data-layout-ignore style="position:absolute;left:700px;top:250px;width:520px;height:140px;background:url(assets/img/scrim.png) center / 100% 100% no-repeat;"></div>
  <div class="pE" style="position:absolute;left:1483px;top:420px;">{pin}</div>
  <div class="pW" style="position:absolute;left:403px;top:420px;">{pin}</div>
  <div class="lE" style="position:absolute;left:1330px;top:500px;width:340px;text-align:center;color:{INK};">
    <div class="sans" style="font-size:28px;letter-spacing:0.22em;opacity:0.85;">CONNECTICUT</div>
    <div class="serif" style="font-size:72px;line-height:1.05;text-shadow:{GLOW_REST_SERIF};">Mom</div></div>
  <div class="lW" style="position:absolute;left:250px;top:500px;width:340px;text-align:center;color:{INK};">
    <div class="sans" style="font-size:28px;letter-spacing:0.22em;opacity:0.85;">SAN FRANCISCO</div>
    <div class="serif" style="font-size:72px;line-height:1.05;text-shadow:{GLOW_REST_SERIF};">Seth</div></div>
  <div class="mi sans" style="position:absolute;left:0;right:0;top:300px;text-align:center;font-size:30px;letter-spacing:0.28em;color:{INK};opacity:0.9;">2,600&nbsp;MILES</div>""", z=80)
for sel, t in ((".pE", 46.85), (".lE", 46.92), (".pW", 47.41), (".lW", 47.48), (".mi", 47.20)):
    s.js.append(f'tl.set("#{loc} {sel}", {{opacity: 0}}, 0);')
    s.js.append(f'tl.fromTo("#{loc} {sel}", {{opacity: 0, y: -14}}, {{opacity: 1, y: 0, duration: 0.22, ease: "expo.out", immediateRender: false}}, {r3(t - 43.97)});')
s.js.append(f'tl.set("#{loc} .arc path", {{strokeDashoffset: 100, strokeDasharray: "100 120"}}, 0);')
s.js.append(f'tl.fromTo("#{loc} .arc path", {{strokeDashoffset: 100}}, {{strokeDashoffset: 0, duration: 0.5, ease: "power2.inOut", immediateRender: false}}, {r3(46.95 - 43.97)});')

# ================================================================ s07  Not an app: an agency (48.61-58.85)
s = scene("s07", 48.61, 58.85)
s.shot("assets/clips/app_ui.mp4", 48.61, 50.37, 0.3, ("push", 1.02, 1.08), kind="card")
s.shot("assets/clips/office.mp4", 50.37, 53.65, 0.0, ("push", 1.04, 1.14), origin="50% 50%")
bay = s.block(52.69, 53.65, f"""
  <div data-layout-ignore style="position:absolute;left:160px;top:200px;width:1600px;height:720px;background:url(assets/img/scrim.png) center / 100% 100% no-repeat;"></div>
  <div style="position:absolute;left:0;right:0;top:330px;text-align:center;color:{INK};">
    <div class="pn" style="display:inline-block;">{pin}</div>
    <div class="sans" style="font-size:30px;letter-spacing:0.28em;margin-top:10px;">SAN&nbsp;FRANCISCO,&nbsp;CA</div>
    <div class="nm serif" style="font-size:190px;line-height:1;margin-top:6px;text-shadow:{GLOW_REST_SERIF};">Bay Area</div>
  </div>""", z=80)
s.js.append(f'tl.set("#{bay} .nm", {{opacity: 0}}, 0);')
s.js.append(f'tl.set("#{bay} .nm", {{opacity: 1, scale: 1.04, filter: "blur(14px)"}}, {r3(52.85 - 48.61)});')
s.js.append(f'tl.set("#{bay} .nm", {{scale: 1.015, filter: "blur(5px)"}}, {r3(52.85 + F - 48.61)});')
s.js.append(f'tl.set("#{bay} .nm", {{scale: 1, filter: "blur(0px)"}}, {r3(52.85 + 4 * F - 48.61)});')
# real caregivers, real homes
cp = s.block(53.65, 54.93, f'<div class="drop" style="position:absolute;left:960px;top:545px;">{card_html("assets/img/care_portrait.jpg", 570, 720, -2)}</div>', style="background:#0c0b0a;")
s.js.append(f'tl.set("#{cp} .drop", {{scale: 1.25, opacity: 0}}, 0);')
s.js.append(f'tl.fromTo("#{cp} .drop", {{scale: 1.25, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.2, ease: "expo.out", immediateRender: false}}, {r3(53.65 - 48.61)});')
s.js.append(f'tl.fromTo("#{cp} .drop", {{y: 0}}, {{y: -16, duration: 1.1, ease: "none", immediateRender: false}}, {r3(53.85 - 48.61)});')
hg = s.block(54.93, 55.81, f'<div class="drop" style="position:absolute;left:960px;top:545px;">{card_html("assets/img/hug.jpg", 600, 815, 2.5)}</div>', style="background:#0c0b0a;")
s.js.append(f'tl.set("#{hg} .drop", {{scale: 1.25, opacity: 0}}, 0);')
s.js.append(f'tl.fromTo("#{hg} .drop", {{scale: 1.25, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.2, ease: "expo.out", immediateRender: false}}, {r3(54.93 - 48.61)});')
s.shot("assets/img/human_service.jpg", 55.81, 56.69, move=("push", 1.04, 1.1), origin="40% 50%")
# so broken
s.shot("assets/clips/office.mp4", 56.69, 57.73, 2.0, ("punch", [(56.69, 1.1, 0, 0), (57.09, 1.22, 40, -20)]), kind="glitch")
s.flash(57.09, 1)
s.shot("assets/clips/nfx2.mp4", 57.73, 58.85, 0.5, ("push", 1.1, 1.14), origin="50% 40%", kind="bw")

# ================================================================ s08  Seth: shut it down (58.85-62.18)
s = scene("s08", 58.85, 62.18)
s.shot("assets/clips/seth4.mp4", 58.85, 62.18, 0.0,
       ("punch", [(58.85, 1.0, 0, 0), (59.81, 1.16, -50, 30)]), origin="62% 36%")

# ================================================================ s09  COVID (62.18-69.43)
s = scene("s09", 62.18, 69.43)
s.shot("assets/clips/nfx.mp4", 62.18, 63.08, 0.2, ("push", 1.06, 1.1), origin="50% 40%")
s.shot("assets/img/covid_mask.jpg", 63.08, 64.20, move=("punch", [(63.08, 1.04, 0, 0), (63.80, 1.16, 0, 30)]), origin="50% 40%", kind="bw")
s.flash(63.80, 2)
s.shot("assets/img/covid_help.jpg", 64.20, 66.52, move=("push", 1.03, 1.1), origin="40% 40%")
s.shot("assets/img/covid_walker.jpg", 66.52, 69.43, move=("push", 1.05, 1.16), origin="50% 50%", kind="bw")

# ================================================================ s10  Seth: are we killing people (69.43-77.88)
s = scene("s10", 69.43, 77.88)
s.shot("assets/clips/seth5.mp4", 69.43, 74.53, 0.10,
       ("punch", [(69.43, 1.0, 0, 0), (71.25, 1.16, -50, 30), (72.85, 1.04, -10, 5)]), origin="62% 36%")
s.shot("assets/img/covid_vax.jpg", 74.53, 75.81, move=("push", 1.04, 1.1), origin="60% 40%")
s.shot("assets/clips/seth5.mp4", 75.81, 77.88, 6.48,
       ("punch", [(75.81, 1.1, -30, 20), (76.61, 1.24, -80, 50)]), origin="62% 36%")

# ================================================================ s11  85% (77.88-83.99)
s = scene("s11", 77.88, 83.99)
s.shot("assets/clips/woman_ph.mp4", 77.88, 79.88, 0.2, ("push", 1.04, 1.1), origin="55% 45%", kind="dim")
nums = list(range(0, 85, 5)) + [85]
pc = "".join(f'<span class="p p{i}" style="position:absolute;left:0;right:0;">{n}%</span>' for i, n in enumerate(nums))
pct = s.block(77.88, 79.88, f'<div class="sans" style="position:absolute;left:0;right:0;top:300px;height:330px;text-align:center;font-size:300px;letter-spacing:-0.03em;line-height:1;color:{INK};text-shadow:{GLOW_REST_SANS};">{pc}</div>', z=80)
for i, n in enumerate(nums):
    t = 77.96 + i * 0.05
    s.js.append(f'tl.set("#{pct} .p{i}", {{opacity: 0}}, 0); tl.set("#{pct} .p{i}", {{opacity: 1}}, {r3(t - 77.88)});')
    if i < len(nums) - 1:
        s.js.append(f'tl.set("#{pct} .p{i}", {{opacity: 0}}, {r3(t + 0.05 - 77.88)});')
s.shot("assets/clips/phone.mp4", 79.88, 80.95, 0.5, ("push", 1.04, 1.1), origin="50% 50%")
s.shot("assets/clips/stars.mp4", 80.95, 82.31, 3.5, ("push", 1.06, 1.14), origin="50% 50%")
s.shot("assets/img/covid_help.jpg", 82.31, 83.99, move=("push", 1.1, 1.18), origin="60% 45%")

# ================================================================ s12  Today, Honor (83.99-88.35)
s = scene("s12", 83.99, 88.35)
s.shot("assets/clips/stage_wide.mp4", 83.99, 84.47, 0.2, ("push", 1.0, 1.03))
s.shot("assets/clips/honor_sign.mp4", 84.47, 85.11, 4.6, ("push", 1.0, 1.04))
s.flash(84.47, 1)
s.shot("assets/clips/stage.mp4", 85.11, 86.47, 0.5, ("push", 1.06, 1.12), origin="45% 35%")
grid = s.block(86.47, 88.35, f"""
  <div class="g" style="position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:50% 50%;">
    <div class="q q1" style="position:absolute;left:150px;top:60px;width:800px;height:450px;overflow:hidden;"><img src="assets/img/hug.jpg" alt="" style="width:100%;height:100%;object-fit:cover;object-position:50% 30%;" data-color-grading="{grade()}"></div>
    <div class="q q2" style="position:absolute;left:970px;top:60px;width:800px;height:450px;overflow:hidden;"><img src="assets/img/human_service.jpg" alt="" style="width:100%;height:100%;object-fit:cover;" data-color-grading="{grade()}"></div>
    <div class="q q3" style="position:absolute;left:150px;top:530px;width:800px;height:450px;overflow:hidden;"><img src="assets/img/covid_help.jpg" alt="" style="width:100%;height:100%;object-fit:cover;" data-color-grading="{grade()}"></div>
    <div class="q q4" style="position:absolute;left:970px;top:530px;width:800px;height:450px;overflow:hidden;"><img src="assets/img/care_portrait.jpg" alt="" style="width:100%;height:100%;object-fit:cover;object-position:50% 25%;" data-color-grading="{grade()}"></div>
  </div>""", style="background:#070707;")
s.js.append(f'tl.fromTo("#{grid} .g", {{scale: 1.22}}, {{scale: 0.97, duration: {r3(88.35 - 86.47)}, ease: "power2.out", immediateRender: false}}, {r3(86.47 - 83.99)});')
s.js.append(f'tl.set("#{grid} .g", {{scale: 1.22}}, 0);')
for k, t in enumerate((86.47, 86.55, 86.63, 86.71)):
    s.js.append(f'tl.set("#{grid} .q{k + 1}", {{opacity: 0}}, 0); tl.set("#{grid} .q{k + 1}", {{opacity: 1}}, {r3(t - 83.99)});')

# ================================================================ s13  The last word (88.35-95.00)
s = scene("s13", END_CARD, DURATION, ground="#0b0a09")
s.shot("assets/img/stage_red.jpg", END_CARD, DURATION, move=("drift", 1.36, 1.42, 330, 300), origin="47% 30%", kind="dim")
quote = [("I", 88.70), ("somehow", 88.86), ("left", 89.10), ("the", 89.26), ("world", 89.38), ("/", 0),
         ("in", 89.78), ("a", 89.90), ("better", 90.00), ("place…", 90.24), ("/", 0),
         ("that", 90.90), ("was", 91.08), ("a", 91.22), ("life", 91.34), ("/", 0),
         ("worth", 91.74), ("living.", 91.98)]
lines, cur = [], []
for w, t in quote:
    if w == "/":
        lines.append(cur); cur = []
    else:
        cur.append((w, t))
lines.append(cur)
qh = ""
k = 0
for li, ln in enumerate(lines):
    ws = ""
    for (w, t) in ln:
        k += 1
        if li == 0 and w == "I":
            w = "“I"
        if w == "living.":
            w = "living.”"
        ws += f'<span class="qw qw{k}" style="display:inline-block;margin-right:0.22em;">{html.escape(w)}</span>'
    qh += f'<div style="white-space:nowrap;">{ws}</div>'
qq = s.block(END_CARD, DURATION, f"""
  <div data-layout-ignore style="position:absolute;left:-260px;top:80px;width:1700px;height:920px;background:url(assets/img/scrim.png) center / 100% 100% no-repeat;"></div>
  <div class="qt serif" style="position:absolute;left:150px;width:1000px;top:250px;text-align:left;font-style:italic;font-size:96px;line-height:1.12;color:{INK};text-shadow:{GLOW_REST_SERIF};">{qh}</div>
  <div class="by sans" style="position:absolute;left:156px;top:770px;text-align:left;font-size:30px;letter-spacing:0.32em;color:{INK};">SETH&nbsp;STERNBERG</div>""",
            style="background:rgba(6,5,4,0.18);", z=80)
k = 0
for (w, t) in [x for x in quote if x[0] != "/"]:
    k += 1
    lt = r3(t - END_CARD)
    s.js.append(f'tl.set("#{qq} .qw{k}", {{opacity: 0}}, 0);')
    s.js.append(f'tl.fromTo("#{qq} .qw{k}", {{opacity: 0, filter: "blur(12px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.3, ease: "expo.out", immediateRender: false}}, {lt});')
s.js.append(f'tl.set("#{qq} .by", {{opacity: 0}}, 0);')
s.js.append(f'tl.fromTo("#{qq} .by", {{opacity: 0}}, {{opacity: 0.8, duration: 0.5, ease: "power2.out", immediateRender: false}}, {r3(92.6 - END_CARD)});')
s.js.append(f'tl.to("#{qq}", {{opacity: 0, duration: 0.9, ease: "power2.in"}}, {r3(DURATION - 1.0 - END_CARD)});')

# ================================================================ captions
# token syntax:  word (sans)  *word (serif glow)  **word (hero serif)  _word (italic serif)
#                ~ (consume a spoken word, show nothing)   / (new line)   word=Shown (display text)
# group: (tokens, options)   options: pos (mid|low|up|top), ink (light|dark), quote (bool), size
GROUPS = [
    # v1
    ("Mark=Marc / *Andreessen", dict(pos="left")),
    ("backed his first", dict(pos="mid")),
    ("*company.", dict(pos="up", ink="dark")),
    ("So when he went to / *breakfast", dict(pos="low")),
    ("to ask advice / on his *second,", dict(pos="mid")),
    ("*Andreessen / told him they were", dict(pos="mid")),
    ("doing his / **series=Series **A.", dict(pos="mid", hero_size=260)),
    ("He said,", dict(pos="mid")),
    ("_We're _not _even / _raising _money _yet.", dict(pos="mid", quotes=True)),
    # s1
    ("No, no, no, / we are doing your *series=Series *A.", dict(pos="low", quote=True)),
    # v2
    ("~ ~ ~ ~", {}),
    ("He'd built a / *chat *app", dict(pos="up", ink="dark")),
    ("with ~ ~ users,", dict(pos="low", ink="dark")),
    ("sold it to / *Google,", dict(pos="mid")),
    ("then walked out", dict(pos="mid")),
    ("~ / months later.", dict(pos="lower")),
    # s2/s3
    ("By the time I was at kind of / eighteen=18 months at *Google,", dict(pos="low", quote=True)),
    ("I was like, I just have to get back / on the *playing *field, right?", dict(pos="low", quote=True)),
    ("I'm reading these stories / in *TechCrunch", dict(pos="low", quote=True)),
    ("of what everybody else is doing / and talking to my friends,", dict(pos="low", quote=True)),
    ("and I'm just like / **jealous.", dict(pos="low", quote=True, hero_size=200)),
    # v3
    ("~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~", {}),
    ("~ ~ ~ ~ ~ ~ ~ ~ ~ ~", {}),
    ("**Millions ~ ~", dict(pos="mid", hero_size=260)),
    ("~ ~ ~ ~ ~ ~ ~ ~ ~ ~", {}),
    ("Then he watched / his own *mom", dict(pos="low")),
    ("start to / *need *help", dict(pos="mid")),
    ("from the other side / of the *country.", dict(pos="low")),
    ("So they didn't build / an *app.", dict(pos="mid", strike="app.")),
    ("They opened an actual / *home *care *agency", dict(pos="mid")),
    ("in the ~ ~", dict(pos="up2")),
    ("with real / *caregivers", dict(pos="low")),
    ("going into / real *homes.", dict(pos="low")),
    ("And it was so / **broken,", dict(pos="mid", hero_size=240)),
    ("they nearly quit.", dict(pos="mid")),
    # s4
    ("We actually thought we might have to / *shut *the *company *down", dict(pos="low", quote=True)),
    ("because it was just too messed up.", dict(pos="low", quote=True)),
    # v4
    ("They / *stayed.", dict(pos="mid")),
    ("Then / **COVID / hit,", dict(pos="mid", hero_size=280)),
    ("and the whole business / was sending a *person", dict(pos="low")),
    ("into the homes / of the people", dict(pos="low")),
    ("most likely / to *die from it.", dict(pos="mid")),
    # s5
    ("Oh my god, are we potentially / *killing=k^lling *people? Right?", dict(pos="low", quote=True)),
    ("Like you could kill=k^ll someone by sending / a personal carry=care it=aide into their home.", dict(pos="low", quote=True)),
    ("However, / you will *kill=k^ll them if you don't.", dict(pos="low", quote=True)),
    # v5
    ("~ ~ / of their customers", dict(pos="lower")),
    ("*kept the service.", dict(pos="mid")),
    ("They couldn't / *switch *it *off.", dict(pos="mid")),
    ("They needed it / to get *out *of *bed.", dict(pos="mid")),
    ("**Today,", dict(pos="mid", hero_size=300)),
    ("~", {}),
    ("is the *largest / in-home care network", dict(pos="mid")),
    ("in the **world.", dict(pos="mid", hero_size=250)),
]

POS_Y = {"top": 96, "up": 150, "up2": 230, "mid": 540, "low": 875, "lower": 760, "left": 540}


def norm(w):
    return "".join(c for c in w.lower() if c.isalnum())


def build_captions():
    words = film_words()
    wi = 0
    groups = []
    for toks, opt in GROUPS:
        lines = [[]]
        for tok in toks.split():
            if tok == "/":
                lines.append([])
                continue
            if wi >= len(words):
                raise SystemExit(f"ran out of words at {toks}")
            w = words[wi]
            wi += 1
            if tok == "~":
                continue
            style = "sans"
            if tok.startswith("**"):
                style, tok = "hero", tok[2:]
            elif tok.startswith("*"):
                style, tok = "serif", tok[1:]
            elif tok.startswith("_"):
                style, tok = "ital", tok[1:]
            src, _, shown = tok.partition("=")
            shown = shown or src
            if norm(src) != norm(w["text"]):
                print(f"  ! token '{src}' vs spoken '{w['text']}' at {w['start']}")
            lines[-1].append({"text": shown, "style": style, "t": w["start"], "end": w["end"]})
        lines = [ln for ln in lines if ln]
        if lines:
            groups.append((lines, opt))
    if wi != len(words):
        print(f"  ! {len(words) - wi} spoken words left without a caption token")
    # timing: open on the first word, close at the next group's open or 0.35 s after the last word
    out = []
    for gi, (lines, opt) in enumerate(groups):
        t0 = min(w["t"] for ln in lines for w in ln) - 0.04
        t_last = max(w["end"] for ln in lines for w in ln)
        nxt = groups[gi + 1][0][0][0]["t"] - 0.04 if gi + 1 < len(groups) else t_last + 0.6
        t1 = min(nxt, t_last + 0.45)
        # never let a group run across a segment boundary into the next speaker
        out.append((lines, opt, round(t0, 3), round(max(t1, t0 + 0.3), 3)))
    return out


def captions_html():
    groups = build_captions()
    body, js = [], []
    for gi, (lines, opt, t0, t1) in enumerate(groups):
        gid = f"cg{gi:03d}"
        pos = opt.get("pos", "mid")
        ink = opt.get("ink", "light")
        quote = opt.get("quote", False)
        color = DARK if ink == "dark" else INK
        y = POS_Y[pos]
        n_lines = len(lines)
        lh = []
        for ln in lines:
            st = {w["style"] for w in ln}
            if "hero" in st:
                lh.append(opt.get("hero_size", 240))
            elif "serif" in st:
                lh.append(150 if not quote else 104)
            elif "ital" in st:
                lh.append(110)
            else:
                lh.append(58 if not quote else 52)
        total = sum(h * 1.08 for h in lh)
        if pos in ("mid", "left"):
            anchor = "top:540px;transform:translateY(-50%);"
            top = 540 - total / 2
        elif pos == "low":
            anchor = "bottom:118px;"
            top = 1080 - 118 - total
        elif pos == "lower":
            anchor = "bottom:250px;"
            top = 1080 - 250 - total
        else:
            anchor = f"top:{y}px;"
            top = y
        scrim = ""
        if ink == "light":
            sw, sh = (1500, total + 170)
            scrim = (f'<div class="scrim" data-layout-ignore style="position:absolute;left:{960 - sw // 2 if pos != "left" else -200}px;top:{top - 85:.0f}px;width:{sw}px;height:{sh:.0f}px;'
                     f'background:url(assets/img/scrim.png) center / 100% 100% no-repeat;"></div>')
        col = (f'<div class="col" style="position:absolute;{"left:80px;right:auto;align-items:flex-start;" if pos == "left" else "left:0;right:0;align-items:center;"}{anchor}'
               f'display:flex;flex-direction:column;row-gap:{8 if quote else 4}px;">')
        line_html = ""
        yy = top
        wk = 0
        for li, ln in enumerate(lines):
            spans = ""
            for w in ln:
                wid = f"{gid}-w{wk:02d}"
                wk += 1
                txt = html.escape(w["text"])
                stl = w["style"]
                if stl == "sans":
                    fs = 52 if quote else 58
                    css = f"font-family:'TeX Gyre Heros',Helvetica,sans-serif;font-weight:700;font-size:{fs}px;letter-spacing:-0.005em;"
                    shadow = "none" if ink == "dark" else GLOW_REST_SANS
                    spans += f'<span id="{wid}" class="w ws" style="{css}margin:0 0.13em;color:{color};text-shadow:{shadow};opacity:0;">{txt}</span>'
                    js.append(("sans", wid, w["t"], ink))
                elif stl in ("serif", "hero", "ital"):
                    fs = {"serif": 104 if quote else 150, "hero": opt.get("hero_size", 240), "ital": 110}[stl]
                    it = "italic" if stl == "ital" else "normal"
                    css = f"font-family:'Instrument Serif',serif;font-weight:400;font-style:{it};font-size:{fs}px;letter-spacing:-0.01em;line-height:1;"
                    shadow = "none" if ink == "dark" else GLOW_REST_SERIF
                    fl_bg = DARK if ink == "dark" else "#ffffff"
                    strike = ""
                    if opt.get("strike") and w["text"] == opt["strike"]:
                        strike = f'<span id="{wid}-x" class="x" style="position:absolute;left:-6%;right:-6%;top:52%;height:9px;background:#E2412F;transform-origin:0 50%;"></span>'
                    spans += (f'<span id="{wid}" class="w wf" style="{css}margin:0 0.11em;color:{color};position:relative;display:inline-block;">'
                              f'<span id="{wid}-f" class="fl" style="position:absolute;left:-0.03em;right:-0.03em;top:0.22em;bottom:0.10em;opacity:0;background:{fl_bg};box-shadow:0 0 16px rgba(255,255,255,0.9), 0 0 44px rgba(255,255,255,0.45);"></span>'
                              f'<span id="{wid}-t" class="wt" style="display:inline-block;position:relative;opacity:0;text-shadow:{shadow};">{txt}</span>{strike}</span>')
                    js.append((stl, wid, w["t"], ink))
                    if strike:
                        js.append(("strike", wid, w["t"] + 0.3, ink))
            h = lh[li]
            ql = qr = ""
            if quote and li == 0:
                ql = f'<span class="qm" style="font-family:\'Instrument Serif\',serif;font-size:130px;line-height:0.6;color:{INK};opacity:0.92;position:relative;top:0.22em;margin-right:0.06em;text-shadow:{GLOW_REST_SERIF};">“</span>'
            if quote and li == len(lines) - 1:
                qr = f'<span class="qm qmR" style="font-family:\'Instrument Serif\',serif;font-size:130px;line-height:0.6;color:{INK};opacity:0.92;position:relative;top:0.22em;margin-left:0.02em;text-shadow:{GLOW_REST_SERIF};">”</span>'
            if opt.get("quotes") and li == 0:
                ql = f'<span class="qm" style="font-family:\'Instrument Serif\',serif;font-style:italic;font-size:110px;color:{INK};text-shadow:{GLOW_REST_SERIF};">“</span>'
            if opt.get("quotes") and li == len(lines) - 1:
                qr = f'<span class="qm qmR" style="font-family:\'Instrument Serif\',serif;font-style:italic;font-size:110px;color:{INK};text-shadow:{GLOW_REST_SERIF};">”</span>'
            line_html += (f'<div class="ln" style="display:flex;justify-content:{"flex-start" if pos == "left" else "center"};'
                          f'align-items:baseline;white-space:nowrap;line-height:1.04;">{ql}{spans}{qr}</div>')
        body.append(f'<div id="{gid}" class="clip cg" data-start="{r3(t0)}" data-duration="{r3(t1 - t0)}" data-track-index="1" '
                    f'data-layout-allow-overflow data-layout-allow-overlap>{scrim}{col}{line_html}</div></div>')
        # quote marks come with the group
        if quote or opt.get("quotes"):
            js.append(("qm", gid, t0 + 0.02, ink))
            last_t = max(w["t"] for ln in lines for w in ln)
            js.append(("qmR", gid, last_t + 0.06, ink))
        js.append(("exit", gid, t1, wk))
    # ---- timeline
    out = []
    for kind, wid, t, extra in js:
        t = round(t - F, 3)  # land a frame before the spoken word
        if kind == "sans":
            if extra == "dark":
                out.append(f'tl.fromTo("#{wid}", {{opacity: 0, filter: "blur(12px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.24, ease: "expo.out", immediateRender: false}}, {r3(t)});')
            else:
                out.append(f'tl.fromTo("#{wid}", {{opacity: 0, filter: "blur(16px)", textShadow: "{GLOW_IN_SANS}"}}, {{opacity: 1, filter: "blur(0px)", textShadow: "{GLOW_REST_SANS}", duration: 0.24, ease: "expo.out", immediateRender: false}}, {r3(t)});')
        elif kind in ("serif", "ital"):
            hot = "none" if extra == "dark" else GLOW_HOT_SERIF
            rest = "none" if extra == "dark" else GLOW_REST_SERIF
            out.append(f'tl.set("#{wid}-f", {{opacity: 1}}, {r3(t)}); tl.set("#{wid}-f", {{opacity: 0}}, {r3(t + 2 * F)});')
            out.append(f'tl.set("#{wid}-t", {{opacity: 0.5, filter: "blur(1.5px)", textShadow: "{hot}"}}, {r3(t + 2 * F)});')
            out.append(f'tl.set("#{wid}-t", {{opacity: 1, filter: "blur(0px)", textShadow: "{rest}"}}, {r3(t + 3 * F)});')
        elif kind == "hero":
            out.append(f'tl.set("#{wid}-t", {{opacity: 1, scale: 1.04, filter: "blur(14px)", textShadow: "{GLOW_BLOOM}"}}, {r3(t)});')
            out.append(f'tl.set("#{wid}-t", {{scale: 1.015, filter: "blur(5px)", textShadow: "{GLOW_HOT_SERIF}"}}, {r3(t + F)});')
            out.append(f'tl.set("#{wid}-t", {{scale: 1.005, filter: "blur(2.5px)"}}, {r3(t + 3 * F)});')
            out.append(f'tl.set("#{wid}-t", {{scale: 1, filter: "blur(0px)", textShadow: "{GLOW_REST_SERIF}"}}, {r3(t + 4 * F)});')
        elif kind == "strike":
            out.append(f'tl.set("#{wid}-x", {{scaleX: 0}}, 0); tl.fromTo("#{wid}-x", {{scaleX: 0}}, {{scaleX: 1, duration: 0.16, ease: "power3.out", immediateRender: false}}, {r3(t)});')
        elif kind == "qm":
            out.append(f'tl.fromTo("#{wid} .qm:not(.qmR)", {{opacity: 0}}, {{opacity: 0.92, duration: 0.18, ease: "power2.out", immediateRender: false}}, {r3(t)});')
            out.append(f'tl.set("#{wid} .qm", {{opacity: 0}}, 0);')
        elif kind == "qmR":
            out.append(f'tl.fromTo("#{wid} .qmR", {{opacity: 0}}, {{opacity: 0.92, duration: 0.18, ease: "power2.out", immediateRender: false}}, {r3(t)});')
        elif kind == "exit":
            end = round(t + F, 3)
            for k in range(extra):
                tk = round(end - 0.16 + k * 0.025, 3)
                tk = min(tk, round(end - 0.02, 3))
                out.append(f'tl.set("#{wid}-w{k:02d}", {{opacity: 0}}, {r3(tk)});')
    body_s = "\n    ".join(body)
    js_s = "\n    ".join(out)
    return f"""<template>
  <style>
{FONTS}
  #root {{ position: absolute; inset: 0; overflow: visible; pointer-events: none; }}
  #root .cg {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1920" data-height="1080">
    {body_s}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: {r3(END_CARD)} }}, 0);
    {js_s}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


# ================================================================ index.html
def index_html():
    hosts = []
    for i, sc in enumerate(SCENES):
        hosts.append(f'<div id="{sc.sid}" data-composition-id="{sc.sid}" data-composition-src="compositions/{sc.sid}.html" '
                     f'data-start="{r3(sc.t0)}" data-duration="{r3(sc.t1 - sc.t0)}" data-track-index="{i % 2 + 1}" '
                     f'data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:{10 + i};"></div>')
    hosts.append(f'<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" '
                 f'data-start="0" data-duration="{r3(END_CARD)}" data-track-index="5" data-track-kind="captions" '
                 f'data-width="1920" data-height="1080" style="z-index:100;"></div>')
    audio = []
    for sid, src, a, b, f0 in SEGMENTS:
        file = "vo.wav" if src == "vo" else f"{src}.wav"
        vol = "1" if src == "vo" else "1.25"
        audio.append(f'<audio id="a-{sid}" class="clip" src="assets/audio/{file}" data-start="{r3(f0)}" data-duration="{r3(b - a)}" '
                     f'data-media-start="{r3(a)}" data-volume="{vol}" data-fade-in="0.01" data-fade-out="0.03" data-track-index="{8 if src == "vo" else 9}"></audio>')
    lane = {"version": 1, "lanes": [{"target": "volume", "points": [
        {"t": 0, "v": 0.22}, {"t": 83.6, "v": 0.22}, {"t": 84.4, "v": 0.32}, {"t": 87.9, "v": 0.32},
        {"t": 88.7, "v": 0.85}, {"t": DURATION, "v": 0.85}]}]}
    audio.append(f'<audio id="music" class="clip" src="assets/audio/music_origin.mp3" data-start="0" data-duration="{r3(DURATION)}" '
                 f'data-media-start="36.4" data-volume="1" data-fade-in="0.4" data-fade-out="2.2" data-track-index="10" '
                 f"data-automation='{json.dumps(lane, separators=(',', ':'))}'></audio>")
    hosts_s = "\n      ".join(hosts)
    audio_s = "\n      ".join(audio)
    return f"""<!doctype html>
<html lang="en" data-resolution="landscape"
  data-composition-variables='[{{"id":"color-ink","type":"color","label":"Text","default":"{INK}"}},{{"id":"color-accent","type":"color","label":"Accent","default":"{ACCENT}"}}]'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>Seth Sternberg: a life worth living</title>
    <script src="vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #070707; }}
      #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; }}
      #ground {{ position: absolute; inset: 0; background: #070707; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{r3(DURATION)}" data-width="1920" data-height="1080">
      <div id="ground"></div>
      {hosts_s}
      {audio_s}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.to({{}}, {{ duration: {r3(DURATION)} }}, 0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


if __name__ == "__main__":
    for sc in SCENES:
        sc.write()
    open(os.path.join(COMP, "captions.html"), "w").write(captions_html())
    open(os.path.join(HERE, "index.html"), "w").write(index_html())
    print(f"wrote {len(SCENES)} scenes + captions + index.html")
