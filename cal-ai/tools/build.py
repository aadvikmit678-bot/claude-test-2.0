"""Write index.html and compositions/ for the cal-ai film (Seth Sternberg / Honor), v2.

Usage (from cal-ai/):  python3 -I tools/build.py

v2 is the fast cut: a picture every ~0.5-1.2 s on the spoken words (a cut lands 2 frames before
its word), the user's edit presets (name-mosaic, founder-squares, counter-roll, crisis-date-grid),
a 0 -> 100M users chart for Meebo, a 130 BPM bed and sound effects on the cuts and hits.
Every time comes from the audio clock in tools/clock.py (film seconds). v1 is in git (82caa29).
"""
import html, json, math, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clock import AUDIO, END_CARD, DURATION, film_words, seg_span  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMP = os.path.join(HERE, "compositions")
os.makedirs(COMP, exist_ok=True)
F = 1 / 30
W = film_words()

INK = "#FBF8EC"      # warm white (house ink)
DARK = "#141414"     # ink on paper
ACCENT = "#F5B81C"   # Honor yellow: the highlighter, the chart's last dot
MEEBO = "#19A7DA"    # Meebo blue: the users line


def t(i):
    return W[i]["start"]


def c(i):                       # a cut lands 2 frames before its word
    return round(W[i]["start"] - 2 * F, 3)


def r3(x):
    return f"{x:.3f}"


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
    elif kind == "dim":      # a darker plate under big type
        adjust.update(exposure=-0.25, contrast=0.12, saturation=-0.35)
        details.update(vignette=0.45)
    elif kind == "dimbw":
        adjust.update(exposure=-0.3, contrast=0.2, saturation=-1)
        details.update(vignette=0.45)
    elif kind == "blur":     # a soft plate under the location pins
        adjust.update(exposure=-0.3, saturation=-0.4)
        details.update(vignette=0.45)
        effects.update(blur=0.5)
    elif kind == "glitch":
        effects.update(digitalGlitch=0.5, digitalGlitchColorSplit=0.55, digitalGlitchLineTear=0.45,
                       digitalGlitchPixelate=0.05, digitalGlitchBlockAmount=0.22, digitalGlitchBlockDisplacement=0.4,
                       digitalGlitchBlockOpacity=0.35, digitalGlitchSpeed=0.8)
    elif kind == "card":     # photos and screens: a lighter touch
        adjust.update(contrast=0.08, highlights=-0.08, saturation=-0.12)
        details.update(vignette=0.0, grain=0.05)
        effects.update(scanlines=0, chromaticAberration=0)
    g = {"preset": None, "intensity": 1, "adjust": adjust, "details": details, "effects": effects,
         "lut": None, "colorSpace": "rec709"}
    return html.escape(json.dumps(g, separators=(",", ":")), quote=True)


FONTS = """
  @font-face { font-family: 'TeX Gyre Heros'; src: url('assets/fonts/TeXGyreHeros-Bold.woff2') format('woff2'); font-weight: 700; font-style: normal; }
  @font-face { font-family: 'Instrument Serif'; src: url('assets/fonts/InstrumentSerif-Regular.woff2') format('woff2'); font-weight: 400; font-style: normal; }
  @font-face { font-family: 'Instrument Serif'; src: url('assets/fonts/InstrumentSerif-Italic.woff2') format('woff2'); font-weight: 400; font-style: italic; }
  @font-face { font-family: 'Inter Tight'; src: url('assets/fonts/InterTight-800.woff2') format('woff2'); font-weight: 800; font-style: normal; }
"""
GLOW_REST_SERIF = "0 0 14px rgba(255,255,255,0.62), 0 0 42px rgba(255,255,255,0.30), 0 0 90px rgba(255,255,255,0.12)"
GLOW_HOT_SERIF = "0 0 18px rgba(255,255,255,0.85), 0 0 50px rgba(255,255,255,0.45), 0 0 100px rgba(255,255,255,0.18)"
GLOW_BLOOM = "0 0 22px rgba(255,255,255,1), 0 0 60px rgba(255,255,255,0.95), 0 0 130px rgba(255,255,255,0.7)"
GLOW_REST_SANS = "0 0 12px rgba(255,255,255,0.55), 0 0 34px rgba(255,255,255,0.22)"
GLOW_IN_SANS = "0 0 34px rgba(255,255,255,0.95), 0 0 90px rgba(255,255,255,0.55)"
PIN = ('<svg width="34" height="46" viewBox="0 0 34 46"><path d="M17 0C7.6 0 0 7.5 0 16.8 0 29.4 17 46 17 46s17-16.6 17-29.2C34 '
       '7.5 26.4 0 17 0zm0 23.5a6.8 6.8 0 1 1 0-13.6 6.8 6.8 0 0 1 0 13.6z" fill="#FBF8EC"/></svg>')


# ---------------------------------------------------------------- scenes
class Scene:
    def __init__(self, sid, t0, t1, ground="#070707"):
        self.sid, self.t0, self.t1 = sid, round(t0, 3), round(t1, 3)
        self.ground = ground
        self.html, self.js = [], []
        self.z = 1
        self.n = 0

    def nid(self, p):
        self.n += 1
        return f"{self.sid}-{p}{self.n:02d}"

    def L(self, tt):            # film time -> scene time
        return round(tt - self.t0, 3)

    def shot(self, src, a, b, media_start=0.0, move=("push", 1.0, 1.05), origin="50% 50%", kind="doc",
             fit="cover", pos="50% 50%"):
        cid, mid = self.nid("cam"), self.nid("m")
        a, b = round(a, 3), round(b, 3)
        z = self.z
        self.z += 1
        g = f' data-color-grading="{grade(kind)}"' if kind else ""
        style = f"position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:{fit};object-position:{pos};"
        if src.endswith(".mp4"):
            media = (f'<video id="{mid}" class="clip" src="{src}" data-start="{r3(self.L(a))}" data-duration="{r3(b - a)}" '
                     f'data-media-start="{r3(media_start)}" muted playsinline data-track-index="{z}"{g} style="{style}"></video>')
        else:
            media = (f'<img id="{mid}" class="clip" src="{src}" data-start="{r3(self.L(a))}" data-duration="{r3(b - a)}" '
                     f'data-track-index="{z}"{g} style="{style}" alt="">')
        self.html.append(f'<div id="{cid}" class="cam" style="z-index:{z};transform-origin:{origin};">{media}</div>')
        self.cam(cid, a, b, move)
        return cid

    def cam(self, cid, a, b, move):
        if not move:
            return
        if move[0] == "push":
            s0, s1 = move[1], move[2]
            self.js.append(f'tl.set("#{cid}", {{scale: {s0}}}, 0);')
            self.js.append(f'tl.fromTo("#{cid}", {{scale: {s0}}}, {{scale: {s1}, duration: {r3(b - a)}, ease: "none", immediateRender: false}}, {r3(self.L(a))});')
        elif move[0] == "punch":    # hard sets (film t, scale, x, y), each followed by a slow drift so nothing sits dead
            for k, (tt, s, x, y) in enumerate(move[1]):
                self.js.append(f'tl.set("#{cid}", {{scale: {s}, x: {x}, y: {y}}}, {r3(0 if k == 0 else self.L(tt))});')
                nxt = move[1][k + 1][0] if k + 1 < len(move[1]) else b
                self.js.append(f'tl.to("#{cid}", {{scale: {round(s * 1.02, 4)}, duration: {r3(max(0.05, nxt - tt - 0.01))}, ease: "none"}}, {r3(self.L(tt) + 0.001)});')
        elif move[0] == "drift":
            s0, s1, x0, x1 = move[1:]
            self.js.append(f'tl.set("#{cid}", {{scale: {s0}, x: {x0}}}, 0);')
            self.js.append(f'tl.fromTo("#{cid}", {{scale: {s0}, x: {x0}}}, {{scale: {s1}, x: {x1}, duration: {r3(b - a)}, ease: "none", immediateRender: false}}, {r3(self.L(a))});')

    def block(self, a, b, inner, style="", z=None, cls=""):
        bid = self.nid("b")
        if z is None:
            z = self.z
            self.z += 1
        self.html.append(f'<div id="{bid}" class="clip {cls}" data-start="{r3(self.L(a))}" data-duration="{r3(b - a)}" '
                         f'data-track-index="{z}" data-layout-allow-overflow data-layout-allow-overlap '
                         f'style="position:absolute;inset:0;z-index:{z};{style}">{inner}</div>')
        return bid

    def paper(self, a, b):
        # a CSS background, not an <img>: a static ground is not media for the compiler to discover
        return self.block(a, b, "", style="background:url(assets/img/paper.jpg) center / 1920px 1080px no-repeat;")

    def flash(self, tt, frames=1, color="#ffffff"):
        self.block(tt, tt + frames * F, "", style=f"background:{color};", z=900)

    def neg(self, tt, frames=1):     # a negative frame: white in difference blend over everything below
        self.block(tt, tt + frames * F, "", style="background:#ffffff;mix-blend-mode:difference;", z=890)

    def slam(self, a, b, src, w, h, rot=0, ground="#0c0b0a", drift=-14, cy=545):
        """A photo card that lands from 1.3x (house card drop) and keeps drifting."""
        bid = self.block(a, b, f'<div class="drop" style="position:absolute;left:960px;top:{cy}px;">{card_html(src, w, h, rot)}</div>',
                         style=f"background:{ground};")
        self.js.append(f'tl.set("#{bid} .drop", {{scale: 1.3, opacity: 0}}, 0);')
        self.js.append(f'tl.fromTo("#{bid} .drop", {{scale: 1.3, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.2, ease: "expo.out", immediateRender: false}}, {r3(self.L(a))});')
        self.js.append(f'tl.to("#{bid} .drop", {{y: {drift}, duration: {r3(max(0.1, b - a - 0.2))}, ease: "none"}}, {r3(self.L(a) + 0.2)});')
        return bid

    def squares(self, end, next_img):
        """The user's preset founder-squares: a 3x3 grid of current (C), white (W), black (B) and next-shot (N)
        cells over the last 8 frames before the cut, 2 frames per pattern."""
        pats = ["CWCCBCCWC", "WCBNCWBCN", "NWNBNNWNB", "NNWNNBNNN"]
        a = round(end - 8 * F, 3)
        cells = ""
        for k in range(9):
            x, y = (k % 3) * 643, (k // 3) * 363
            cells += (f'<div class="q q{k}" style="position:absolute;left:{x}px;top:{y}px;width:634px;height:354px;opacity:0;'
                      f'background:url({next_img}) {-x}px {-y}px / 1920px 1080px no-repeat;"></div>')
        bid = self.block(a, end, f'<div style="position:absolute;inset:0;">{cells}</div>', z=880)
        for k in range(9):
            self.js.append(f'tl.set("#{bid} .q{k}", {{opacity: 0}}, 0);')
        for p_i, pat in enumerate(pats):
            tt = self.L(a + p_i * 2 * F)
            for k, ch in enumerate(pat):
                if ch == "C":
                    self.js.append(f'tl.set("#{bid} .q{k}", {{opacity: 0}}, {r3(tt)});')
                elif ch == "W":
                    self.js.append(f'tl.set("#{bid} .q{k}", {{opacity: 1, backgroundImage: "none", backgroundColor: "#f6f6f6"}}, {r3(tt)});')
                elif ch == "B":
                    self.js.append(f'tl.set("#{bid} .q{k}", {{opacity: 1, backgroundImage: "none", backgroundColor: "#060606"}}, {r3(tt)});')
                else:
                    self.js.append(f'tl.set("#{bid} .q{k}", {{opacity: 1, backgroundImage: "url({next_img})", backgroundColor: "transparent"}}, {r3(tt)});')

    def write(self):
        dur = round(self.t1 - self.t0, 3)
        body = "\n    ".join(self.html)
        js = "\n    ".join(self.js)
        doc = f"""<template>
  <style>
{FONTS}
  #root {{ position: absolute; inset: 0; overflow: hidden; background: {self.ground}; }}
  #root .cam {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }}
  #root .card {{ position: absolute; background: #FBFAF6; padding: 14px; box-shadow: 0 18px 40px rgba(0,0,0,0.28), 0 4px 10px rgba(0,0,0,0.18); }}
  #root .card img {{ display: block; width: 100%; height: 100%; object-fit: cover; }}
  #root .sans {{ font-family: 'TeX Gyre Heros', Helvetica, sans-serif; font-weight: 700; }}
  #root .serif {{ font-family: 'Instrument Serif', serif; font-weight: 400; }}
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
SFX = []   # (file, hit time, volume or None, duration or None)


def scene(sid, t0, t1, ground="#070707"):
    s_ = Scene(sid, t0, t1, ground)
    SCENES.append(s_)
    return s_


def sfx(name, hit, vol=None, dur=None):
    SFX.append((name, hit, vol, dur))


def seth_start(seg):
    return seg_span(seg)[0]


def drop_in(s_, bid, tt, scale=1.3):
    s_.js.append(f'tl.set("#{bid} .drop", {{scale: {scale}, opacity: 0}}, 0);')
    s_.js.append(f'tl.fromTo("#{bid} .drop", {{scale: {scale}, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.18, ease: "expo.out", immediateRender: false}}, {r3(s_.L(tt))});')


# =============================================================== s01: Marc Andreessen backed his first company
S1_END = seth_start("s1")
s = scene("s01", 0.0, S1_END)
s.shot("assets/clips/andre.mp4", 0.0, c(2), 0.0, ("push", 1.18, 1.27), origin="64% 38%")
fb = s.block(t(1) - F, c(2), """
  <div class="fbox" style="position:absolute;left:1130px;top:448px;width:290px;height:300px;border:2px solid rgba(255,255,255,0.9);box-shadow:0 0 12px rgba(255,255,255,0.35);"></div>
  <div class="ftag sans" style="position:absolute;left:1130px;top:404px;padding:6px 10px;background:#FBF8EC;color:#141414;font-size:28px;letter-spacing:0.08em;">MARC ANDREESSEN</div>""", z=60)
s.js.append(f'tl.set("#{fb} .fbox", {{opacity: 0.3}}, 0); tl.set("#{fb} .fbox", {{opacity: 1}}, {r3(F)});')
s.js.append(f'tl.set("#{fb} .ftag", {{opacity: 0}}, 0); tl.set("#{fb} .ftag", {{opacity: 1}}, {r3(s.L(t(1)) + 2 * F)});')
s.flash(0.0, 1)
sfx("boom_metal", 0.03, 0.55)
sfx("shutter_sony", t(1))
s.shot("assets/clips/meebo_tc.mp4", c(2), c(4), 0.4, ("push", 1.06, 1.1), origin="40% 40%")
sfx("whoosh_dry", c(2))
s.paper(c(4), c(6))
cu = s.block(c(4), c(5), f'<div class="drop" style="position:absolute;left:960px;top:560px;">{card_html("assets/img/meebo_ui.jpg", 960, 797, -2.5)}</div>')
drop_in(s, cu, c(4))
cl = s.block(c(5), c(6), f'<div class="drop" style="position:absolute;left:960px;top:600px;">{card_html("assets/img/meebo_logo.jpg", 520, 520, 3)}</div>')
drop_in(s, cl, c(5), 1.35)
sfx("shutter_canon", c(4))
sfx("shutter_sony", c(5))
s.shot("assets/img/disrupt.jpg", c(6), c(9), move=("push", 1.04, 1.1), origin="50% 35%")
sfx("whoosh_dark", c(6))
s.shot("assets/clips/sch_b.mp4", c(9), c(11), 0.4, ("push", 1.08, 1.12), origin="30% 35%")
s.shot("assets/clips/andre.mp4", c(11), c(14), 1.2, ("push", 1.0, 1.05), origin="50% 60%")
sfx("swish_bright", c(11))
s.shot("assets/clips/andre.mp4", c(14), c(17), 2.1, ("push", 1.3, 1.36), origin="52% 62%")
s.shot("assets/clips/snap_b.mp4", c(17), c(18), 0.5, ("push", 1.1, 1.14), origin="35% 40%", kind="dim")
sfx("whoosh_tech", c(17))
s.shot("assets/clips/andre.mp4", c(18), c(21), 2.85, ("push", 1.55, 1.66), origin="64% 34%")
s.shot("assets/clips/sch_d.mp4", c(21), c(25), 0.4, ("push", 1.04, 1.08), origin="50% 45%")
sfx("whoosh_dry", c(21))
# "Series A" on black with an echo of the words above and below (the Dimon reel's BIGGER)
ser = s.block(c(25), c(27), """
  <div class="echo serif" style="position:absolute;left:0;right:0;top:40px;text-align:center;font-size:250px;line-height:1;color:transparent;-webkit-text-stroke:1.5px rgba(251,248,236,0.22);white-space:nowrap;opacity:0;">Series A</div>
  <div class="echo serif" style="position:absolute;left:0;right:0;top:790px;text-align:center;font-size:250px;line-height:1;color:transparent;-webkit-text-stroke:1.5px rgba(251,248,236,0.22);white-space:nowrap;opacity:0;">Series A</div>""",
            style="background:#050505;")
s.js.append(f'tl.set("#{ser} .echo", {{opacity: 1}}, {r3(s.L(t(25)) + 2 * F)});')
s.flash(c(25), 1)
sfx("boom_deep", t(25), 0.4)
s.shot("assets/clips/snap_c.mp4", c(27), c(29), 0.3, ("push", 1.12, 1.16), origin="35% 40%")   # "He said" sits on it in dark ink
s.shot("assets/clips/sch_c.mp4", c(29), S1_END, 0.3, ("punch", [(c(29), 1.06, 0, 0), (c(32), 1.18, -40, 10)]), origin="30% 35%", kind="dim")
sfx("whoosh_dry", c(29))

# =============================================================== s02: Seth: "No, no, no, we are doing your Series A"
S2_END = round(seg_span("v2")[0] - 2 * F, 3)
s = scene("s02", S1_END, S2_END)
a1 = seg_span("s1")[0]
s.shot("assets/clips/seth1.mp4", a1, S2_END, 4.16,
       ("punch", [(a1, 1.0, 0, 0), (c(38), 1.14, -40, 20), (c(42), 1.3, -90, 50)]), origin="62% 36%")
s.neg(a1 + F)
s.neg(a1 + 3 * F)
s.squares(S2_END, "assets/img/next_mosaic.jpg")
sfx("whoosh_dark", a1)
sfx("glitch_harsh", S2_END - 8 * F)

# =============================================================== s03: This is Seth Sternberg ... 18 months later
S3_END = seth_start("s2a")
s = scene("s03", S2_END, S3_END)
s.shot("assets/clips/mosaic.mp4", S2_END, c(48), 0.0, ("push", 1.0, 1.03), kind="doc")
wash = s.block(t(46) - 2 * F, t(46) + F, "", style="background:#ffffff;", z=70)
s.js.append(f'tl.set("#{wash}", {{opacity: 0.55}}, {r3(s.L(t(46)) - 2 * F)}); tl.set("#{wash}", {{opacity: 0.85}}, {r3(s.L(t(46)) - F)}); tl.set("#{wash}", {{opacity: 0.35}}, {r3(s.L(t(46)))});')
nm = s.block(t(44) - F, c(48), f"""
  <div class="this sans" style="position:absolute;left:0;right:0;top:330px;text-align:center;font-size:58px;color:{INK};text-shadow:{GLOW_REST_SANS};opacity:0;">This is</div>
  <div style="position:absolute;left:0;right:0;top:430px;text-align:center;white-space:nowrap;">
    <span class="w1 serif" style="display:inline-block;font-size:230px;line-height:1;color:{INK};text-shadow:{GLOW_REST_SERIF};margin-right:0.18em;opacity:0;">Seth</span><span class="w2 serif" style="display:inline-block;font-size:230px;line-height:1;color:{INK};text-shadow:{GLOW_REST_SERIF};opacity:0;">Sternberg</span>
  </div>""", z=80)
s.js.append(f'tl.fromTo("#{nm} .this", {{opacity: 0, filter: "blur(14px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.24, ease: "expo.out", immediateRender: false}}, {r3(s.L(t(44)) - F)});')
for cls_, wi in ((".w1", 46), (".w2", 47)):
    tt = s.L(t(wi)) - F
    s.js.append(f'tl.set("#{nm} {cls_}", {{opacity: 1, scale: 1.04, filter: "blur(14px)", textShadow: "{GLOW_BLOOM}"}}, {r3(tt)});')
    s.js.append(f'tl.set("#{nm} {cls_}", {{scale: 1.015, filter: "blur(5px)", textShadow: "{GLOW_HOT_SERIF}"}}, {r3(tt + F)});')
    s.js.append(f'tl.set("#{nm} {cls_}", {{scale: 1, filter: "blur(0px)", textShadow: "{GLOW_REST_SERIF}"}}, {r3(tt + 4 * F)});')
sfx("shutter_sony", S2_END + 0.02)
sfx("shutter_canon", S2_END + 0.15)
sfx("shutter_sony", S2_END + 0.30)
sfx("boom_metal", t(46), 0.4)
# Meebo on paper
s.paper(c(48), c(53))
m1 = s.block(c(48), c(53), f'<div class="drop" style="position:absolute;left:900px;top:640px;">{card_html("assets/img/meebo_signin.jpg", 900, 737, -2.5)}</div>')
m2 = s.block(c(51), c(53), f'<div class="drop" style="position:absolute;left:1180px;top:690px;">{card_html("assets/img/meebo_app.jpg", 880, 548, 3)}</div>')
for bid, tt in ((m1, c(48)), (m2, c(51))):
    drop_in(s, bid, tt)
    s.js.append(f'tl.to("#{bid} .drop", {{y: -12, duration: 0.5, ease: "none"}}, {r3(s.L(tt) + 0.18)});')
sfx("shutter_canon", c(48))
sfx("shutter_sony", c(51))

# --- the users chart: 0 -> 100M, Meebo 2005 -> 2012, drawn on as "with 100 million users" is said
CH_A, CH_B = c(53), c(57)
PX, PY, PW, PH = 300, 250, 1340, 600       # the plot box on screen
K = 2.8                                      # curve shape (illustrative growth; only 0 and 100M are figures)


def curve(p):
    return (math.exp(K * p) - 1) / (math.exp(K) - 1)


def ease_io(x):
    return 4 * x * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


pts = [(PX + PW * i / 60, PY + PH - PH * curve(i / 60)) for i in range(61)]
path_d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
area_d = path_d + f" L{PX + PW:.1f} {PY + PH:.1f} L{PX:.1f} {PY + PH:.1f} Z"
grid = "".join(f'<line x1="{PX}" x2="{PX + PW}" y1="{PY + PH - PH * k / 4:.0f}" y2="{PY + PH - PH * k / 4:.0f}" stroke="rgba(20,20,20,0.14)" stroke-width="2" stroke-dasharray="6 8"/>' for k in range(1, 5))
ylabels = "".join(f'<div class="sans" style="position:absolute;left:{PX - 130}px;width:110px;top:{PY + PH - PH * k / 4 - 18:.0f}px;text-align:right;font-size:30px;color:#6d6a63;">{k * 25}M</div>' for k in range(1, 5))
draw_a, draw_b = t(53), t(56)
n_steps = max(2, int(round((draw_b - draw_a) / (3 * F))))
counter_spans = ""
for k in range(n_steps + 1):
    p = ease_io(k / n_steps)
    v = int(round(100_000_000 * curve(p) / 1000)) * 1000 if k < n_steps else 100_000_000
    counter_spans += f'<span class="cv cv{k}" style="position:absolute;left:0;top:0;opacity:0;white-space:nowrap;">{v:,}</span>'
chart = s.block(CH_A, CH_B, f"""
  <div style="position:absolute;left:0;top:0;width:1920px;height:1080px;background:url(assets/img/paper.jpg) center / 1920px 1080px no-repeat;"></div>
  <div class="cw" style="position:absolute;inset:0;transform-origin:50% 55%;">
    <div class="sans" style="position:absolute;left:{PX}px;top:120px;font-size:30px;letter-spacing:0.28em;color:#6d6a63;">MEEBO&nbsp;USERS</div>
    <svg style="position:absolute;left:0;top:0;" width="1920" height="1080" viewBox="0 0 1920 1080">
      <defs><linearGradient id="chgrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{MEEBO}" stop-opacity="0.28"/><stop offset="1" stop-color="{MEEBO}" stop-opacity="0"/></linearGradient></defs>
      {grid}
      <line x1="{PX}" x2="{PX + PW}" y1="{PY + PH}" y2="{PY + PH}" stroke="#141414" stroke-width="3"/>
      <path class="area" d="{area_d}" fill="url(#chgrad)" opacity="0"/>
      <path class="line" d="{path_d}" fill="none" stroke="{MEEBO}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="100 120" stroke-dashoffset="100"/>
      <circle class="dot" cx="{PX}" cy="{PY + PH}" r="16" fill="{ACCENT}" stroke="#141414" stroke-width="4"/>
      <circle class="ring" cx="{PX + PW}" cy="{PY}" r="16" fill="none" stroke="{ACCENT}" stroke-width="6" opacity="0"/>
    </svg>
    {ylabels}
    <div class="sans" style="position:absolute;left:{PX - 20}px;top:{PY + PH + 22}px;font-size:32px;color:#6d6a63;">2005</div>
    <div class="sans" style="position:absolute;left:{PX + PW - 60}px;top:{PY + PH + 22}px;font-size:32px;color:#6d6a63;">2012</div>
    <div class="cnt sans" style="position:absolute;left:{PX + 40}px;top:{PY + 10}px;width:900px;height:150px;font-size:132px;letter-spacing:-0.03em;line-height:1;color:#141414;font-variant-numeric:tabular-nums;">{counter_spans}</div>
    <div class="usr serif" style="position:absolute;left:{PX + 50}px;top:{PY + 160}px;font-size:96px;line-height:1;color:#141414;opacity:0;">users</div>
  </div>""")
lA = s.L(draw_a) - F
s.js.append(f'tl.fromTo("#{chart} .cw", {{scale: 1.0}}, {{scale: 1.05, duration: {r3(CH_B - CH_A)}, ease: "none", immediateRender: false}}, {r3(s.L(CH_A))});')
s.js.append(f'tl.fromTo("#{chart} .line", {{attr: {{"stroke-dashoffset": 100}}}}, {{attr: {{"stroke-dashoffset": 0}}, duration: {r3(draw_b - draw_a)}, ease: "power3.inOut", immediateRender: false}}, {r3(lA)});')
s.js.append(f'tl.fromTo("#{chart} .area", {{opacity: 0}}, {{opacity: 1, duration: {r3(draw_b - draw_a)}, ease: "power1.in", immediateRender: false}}, {r3(lA)});')
for k in range(n_steps + 1):
    p = ease_io(k / n_steps)
    x, y = PX + PW * p, PY + PH - PH * curve(p)
    tt = lA + k * (draw_b - draw_a) / n_steps
    s.js.append(f'tl.set("#{chart} .dot", {{attr: {{cx: {x:.1f}, cy: {y:.1f}}}}}, {r3(tt)});')
    if k > 0:
        s.js.append(f'tl.set("#{chart} .cv{k - 1}", {{opacity: 0}}, {r3(tt)});')
    s.js.append(f'tl.set("#{chart} .cv{k}", {{opacity: 1}}, {r3(tt)});')
s.js.append(f'tl.fromTo("#{chart} .usr", {{opacity: 0, filter: "blur(10px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.22, ease: "expo.out", immediateRender: false}}, {r3(s.L(t(56)) - F)});')
s.js.append(f'tl.fromTo("#{chart} .ring", {{opacity: 1, attr: {{r: 16}}}}, {{opacity: 0, attr: {{r: 70}}, duration: 0.45, ease: "power2.out", immediateRender: false}}, {r3(s.L(draw_b))});')
sfx("whoosh_tech", CH_A)
sfx("counter_ramp", draw_a - 0.03, 1.4, round(draw_b - draw_a + 0.1, 3))
sfx("swish_bright", draw_b)
# Google
s.shot("assets/clips/snapyt.mp4", c(57), c(60), 1.0, ("push", 1.08, 1.13), origin="40% 40%")
sfx("whoosh_dry", c(57))
s.shot("assets/clips/gio_wide.mp4", c(60), c(61), 0.4, ("push", 1.04, 1.08), origin="50% 45%")
s.flash(c(60), 1)
s.shot("assets/clips/gio.mp4", c(61), c(62), 0.2, ("push", 1.06, 1.1), origin="45% 40%")
s.shot("assets/clips/nfx.mp4", c(62), c(64), 0.3, ("push", 1.08, 1.12), origin="50% 40%")
sfx("whoosh_dark", c(62))
# 18 months: the months roll on a dimmed I/O close-up
s.shot("assets/clips/gio_c.mp4", c(64), S3_END, 0.3, ("push", 1.18, 1.24), origin="45% 40%", kind="dim")
roll = "".join(f'<span class="m m{i}" style="position:absolute;left:0;right:0;opacity:0;">{i}</span>' for i in range(1, 19))
rl = s.block(c(64), S3_END, f'<div class="serif" style="position:absolute;left:0;right:0;top:250px;height:420px;text-align:center;font-size:400px;line-height:1;color:{INK};text-shadow:{GLOW_REST_SERIF};">{roll}</div>', z=80)
for i in range(1, 19):
    tt = c(64) + (i - 1) * 0.022 if i < 18 else c(64) + 17 * 0.022 + 0.03
    s.js.append(f'tl.set("#{rl} .m{i}", {{opacity: 1}}, {r3(s.L(tt))});')
    if i < 18:
        s.js.append(f'tl.set("#{rl} .m{i}", {{opacity: 0}}, {r3(s.L(tt + 0.022))});')
sfx("clock_fast", c(64), 1.6, 0.55)

# =============================================================== s04: Seth: 18 months at Google ... jealous ... the playing field
S4_END = c(93)
s = scene("s04", S3_END, S4_END)
a2 = seg_span("s2a")[0]
s.shot("assets/clips/seth2.mp4", a2, c(78), 0.04, ("punch", [(a2, 1.0, 0, 0), (c(73), 1.12, -40, 20)]), origin="62% 36%")
s.neg(a2 + F)
s.shot("assets/clips/gio_b.mp4", c(78), seg_span("s2b")[0], 0.3, ("push", 1.06, 1.1), origin="40% 40%")
a3 = seg_span("s2b")[0]
s.shot("assets/clips/seth3.mp4", a3, seg_span("s2c")[0], 4.26, ("punch", [(a3, 1.1, -30, 15), (c(82), 1.32, -110, 70)]), origin="62% 36%")
a4 = seg_span("s2c")[0]
s.shot("assets/clips/seth2.mp4", a4, S4_END, 3.18, ("punch", [(a4, 1.04, 0, 0), (c(91), 1.22, -70, 40)]), origin="62% 36%")
s.squares(S4_END, "assets/img/next_rbwide2.jpg")
sfx("whoosh_dry", a2)
sfx("swish_bright", c(78))
sfx("boom_low", t(82), 0.7)
sfx("glitch_harsh", S4_END - 8 * F)

# =============================================================== s05: company number two, the rules
S5_END = c(127)
s = scene("s05", S4_END, S5_END, ground="#E7E4DD")
s.shot("assets/clips/rb_wide2.mp4", c(93), c(97), 0.2, ("push", 1.0, 1.05))
sfx("whoosh_tech", c(93))


def typed(text):
    # word by word (a span per word keeps the page light enough for the layout check)
    return " ".join(f'<span class="ch" style="opacity:0;">{html.escape(wd)}</span>' for wd in text.split())


ITEMS = [("1.  Make people's lives better", t(110), t(112) + 0.2),
         ("2.  Millions of people, not one", c(117) + 0.05, t(118) + 0.15),
         ("3.  A hard problem", t(124), t(126) + 0.1)]
DOC_SHOTS = [(c(97), c(104)), (c(110), c(112)), (c(117), c(119)), (c(125), c(127))]
HEADER = "COMPANY Nº 2"


def doc_html():
    rows = "".join(f'<div class="it it{i}" style="position:absolute;left:110px;top:{330 + i * 120}px;font-family:\'IBM Plex Mono\',monospace;font-size:52px;color:#1d1c1a;white-space:nowrap;">{typed(tx)}</div>'
                   for i, (tx, a, b) in enumerate(ITEMS))
    return f"""
  <div style="position:absolute;left:0;top:0;width:1920px;height:1080px;background:url(assets/img/paper.jpg) center / 1920px 1080px no-repeat;"></div>
  <div class="sheet" style="position:absolute;left:330px;top:110px;width:1260px;height:860px;background:#FBFAF6;box-shadow:0 22px 50px rgba(0,0,0,0.22),0 4px 12px rgba(0,0,0,0.12);transform-origin:50% 50%;">
    <div class="hd sans" style="position:absolute;left:110px;top:86px;font-size:32px;letter-spacing:0.28em;color:#6d6a63;">{typed(HEADER)}</div>
    <div class="mk" style="position:absolute;left:196px;top:588px;width:452px;height:50px;background:{ACCENT};opacity:0.6;transform-origin:0 50%;"></div>
    <div class="ttl serif" style="position:absolute;left:104px;top:138px;font-size:132px;line-height:1;color:#141414;opacity:0;"><span class="hl" style="position:absolute;left:-10px;right:-14px;top:62px;height:52px;background:{ACCENT};opacity:0.85;transform-origin:0 50%;"></span><span style="position:relative;">The rules</span></div>
    {rows}
  </div>"""


for k, (a, b) in enumerate(DOC_SHOTS):
    did = s.block(a, b, doc_html())
    # the page's state is a function of film time: everything typed before this visit shows at once
    hw = HEADER.split()
    for j in range(len(hw)):
        tj = t(97) + (t(99) + 0.1 - t(97)) * j / max(1, len(hw) - 1)
        s.js.append(f'tl.set("#{did} .hd .ch:nth-child({j + 1})", {{opacity: 1}}, {r3(max(s.L(a), s.L(tj)))});')
    s.js.append(f'tl.set("#{did} .ttl", {{opacity: 1}}, {r3(max(s.L(a), s.L(t(103)) - F))});')
    s.js.append(f'tl.set("#{did} .hl", {{scaleX: 0}}, 0);')
    if a <= t(103) + 0.1:
        s.js.append(f'tl.fromTo("#{did} .hl", {{scaleX: 0}}, {{scaleX: 1, duration: 0.3, ease: "power2.out", immediateRender: false}}, {r3(s.L(t(103)) + 0.1)});')
    else:
        s.js.append(f'tl.set("#{did} .hl", {{scaleX: 1}}, {r3(s.L(a))});')
    for i, (tx, ia, ib) in enumerate(ITEMS):
        n = len(tx.split())
        for j in range(n):
            tj = ia + (ib - ia) * j / max(1, n - 1)
            if tj < b:
                s.js.append(f'tl.set("#{did} .it{i} .ch:nth-child({j + 1})", {{opacity: 1}}, {r3(max(s.L(a), s.L(tj)))});')
    s.js.append(f'tl.set("#{did} .mk", {{scaleX: 0}}, 0);')
    if k == 3:
        s.js.append(f'tl.fromTo("#{did} .mk", {{scaleX: 0}}, {{scaleX: 1, duration: 0.3, ease: "power2.out", immediateRender: false}}, {r3(s.L(t(125)) + 0.1)});')
    # the camera: each visit frames the line being typed
    sc, fx, fy = [(1.0, 0, 120), (1.12, 60, 30), (1.12, 60, -90), (1.12, 60, -200)][k]
    s.js.append(f'tl.fromTo("#{did} .sheet", {{scale: {sc}, x: {fx}, y: {fy}}}, {{scale: {sc + 0.04}, x: {fx}, y: {fy - 10}, duration: {r3(b - a)}, ease: "none", immediateRender: false}}, {r3(s.L(a))});')
    sfx("typewriter", a + 0.05, 0.7, round(min(1.1, b - a - 0.05), 3))
sfx("swish_bright", t(103) + 0.1)
sfx("swish_bright", t(125) + 0.1)
s.shot("assets/clips/sv_int_b.mp4", c(104), c(110), 0.9, ("push", 1.05, 1.1), origin="50% 40%")   # after the source's dissolve
sfx("whoosh_dry", c(104))
s.slam(c(112), c(114), "assets/img/hug.jpg", 420, 570, -2, cy=470)
sfx("shutter_canon", c(112))
s.shot("assets/clips/sv_mosaic.mp4", c(114), c(115), 0.4, ("push", 1.0, 1.06), kind="bw")
sfx("boom_metal", t(114), 0.45)
s.shot("assets/clips/nfx_aud.mp4", c(115), c(117), 0.9, ("push", 1.04, 1.08))   # after the dissolve from the photo that plays at 57 s
sfx("whoosh_dark", c(115))
s.shot("assets/clips/nfx_c.mp4", c(119), c(125), 0.3, ("push", 1.06, 1.1), origin="40% 40%")
sfx("whoosh_dry", c(119))

# =============================================================== s06: his own mom, from the other side of the country
S6_END = c(144)
s = scene("s06", S5_END, S6_END)
s.shot("assets/clips/mom.mp4", c(127), c(132), 0.5, ("push", 1.06, 1.14), origin="42% 50%", kind="card")
sfx("whoosh_dark", c(127))
s.shot("assets/clips/mom.mp4", c(132), c(133), 2.6, ("push", 1.5, 1.56), origin="44% 46%", kind="card")
sfx("shutter_sony", c(132))
s.shot("assets/clips/senior_tab.mp4", c(133), c(137), 0.2, ("push", 1.04, 1.09), origin="50% 45%")
sfx("whoosh_dry", c(133))
s.shot("assets/clips/sv_int_c.mp4", c(137), S6_END, 0.3, ("push", 1.1, 1.15), origin="50% 45%", kind="blur")
loc = s.block(c(137), S6_END, f"""
  <svg class="arc" style="position:absolute;left:0;top:0;" width="1920" height="1080" viewBox="0 0 1920 1080">
    <path d="M1500 470 Q 960 170 420 470" fill="none" stroke="#FBF8EC" stroke-width="3" pathLength="100" stroke-dasharray="100 120" stroke-dashoffset="100"/>
  </svg>
  <div class="pE" style="position:absolute;left:1483px;top:420px;opacity:0;">{PIN}</div>
  <div class="pW" style="position:absolute;left:403px;top:420px;opacity:0;">{PIN}</div>
  <div class="lE" style="position:absolute;left:1300px;top:500px;width:400px;text-align:center;color:{INK};opacity:0;">
    <div class="sans" style="font-size:30px;letter-spacing:0.22em;">CONNECTICUT</div>
    <div class="serif" style="font-size:84px;line-height:1.05;text-shadow:{GLOW_REST_SERIF};">Mom</div></div>
  <div class="lW" style="position:absolute;left:220px;top:500px;width:400px;text-align:center;color:{INK};opacity:0;">
    <div class="sans" style="font-size:30px;letter-spacing:0.22em;">SAN FRANCISCO</div>
    <div class="serif" style="font-size:84px;line-height:1.05;text-shadow:{GLOW_REST_SERIF};">Seth</div></div>
  <div class="mi sans" style="position:absolute;left:0;right:0;top:300px;text-align:center;font-size:30px;letter-spacing:0.28em;color:{INK};opacity:0;">2,600&nbsp;MILES</div>""", z=80)
for sel, tt in ((".pE", c(137)), (".lE", c(137) + 0.07), (".mi", c(137) + 0.35), (".pW", c(137) + 0.56), (".lW", c(137) + 0.63)):
    s.js.append(f'tl.fromTo("#{loc} {sel}", {{opacity: 0, y: -14}}, {{opacity: 1, y: 0, duration: 0.22, ease: "expo.out", immediateRender: false}}, {r3(s.L(tt))});')
s.js.append(f'tl.fromTo("#{loc} .arc path", {{attr: {{"stroke-dashoffset": 100}}}}, {{attr: {{"stroke-dashoffset": 0}}, duration: 0.5, ease: "power2.inOut", immediateRender: false}}, {r3(s.L(c(137)) + 0.1)});')
sfx("whoosh_tech", c(137))

# =============================================================== s07: not an app; an agency; caregivers; broken
S7_END = seth_start("s3")
s = scene("s07", S6_END, S7_END)
s.shot("assets/clips/app_ui.mp4", c(144), c(147), 0.2, ("push", 1.4, 1.45), origin="50% 45%", kind="card")
sfx("whoosh_dark", c(144))
s.shot("assets/clips/app_ui.mp4", c(147), c(150), 2.6, ("push", 1.62, 1.68), origin="36% 45%", kind="card")
sfx("glitch_harsh", t(149) + 0.3)
s.shot("assets/clips/office.mp4", c(150), c(153), 0.0, ("push", 1.04, 1.1))
sfx("whoosh_dry", c(150))
s.shot("assets/clips/honor_sign.mp4", c(153), c(157), 4.4, ("push", 1.0, 1.06))
sfx("swish_bright", c(153))
s.shot("assets/clips/office.mp4", c(157), c(161), 2.3, ("push", 1.45, 1.5), origin="50% 92%", kind="blur")
bay = s.block(c(157), c(161), f"""
  <div style="position:absolute;left:0;right:0;top:420px;text-align:center;color:{INK};">
    <div style="display:inline-block;">{PIN}</div>
    <div class="sans" style="font-size:30px;letter-spacing:0.28em;margin-top:10px;">SAN&nbsp;FRANCISCO,&nbsp;CA</div>
    <div class="nm serif" style="font-size:190px;line-height:1;margin-top:6px;text-shadow:{GLOW_REST_SERIF};opacity:0;">Bay Area</div>
  </div>""", z=80)
bt = s.L(t(159)) - F
s.js.append(f'tl.set("#{bay} .nm", {{opacity: 1, scale: 1.04, filter: "blur(14px)"}}, {r3(bt)}); tl.set("#{bay} .nm", {{scale: 1.015, filter: "blur(5px)"}}, {r3(bt + F)}); tl.set("#{bay} .nm", {{scale: 1, filter: "blur(0px)"}}, {r3(bt + 4 * F)});')
sfx("whoosh_tech", c(157))
s.slam(c(161), c(164), "assets/img/care_portrait.jpg", 440, 556, -2, cy=440)
sfx("shutter_canon", c(161))
s.shot("assets/img/covid_help.jpg", c(164), c(166), move=("push", 1.04, 1.1), origin="40% 40%")
sfx("shutter_sony", c(164))
s.shot("assets/img/human_service.jpg", c(166), c(168), move=("push", 1.04, 1.1), origin="40% 50%")
sfx("whoosh_dry", c(166))
s.shot("assets/clips/sv_int_a.mp4", c(168), c(173), 2.05, ("punch", [(c(168), 1.1, 0, 0), (t(172) - F, 1.22, 40, -20)]), kind="glitch")
s.neg(t(172) - F)
sfx("static_burst", t(172), 0.45)
sfx("boom_low", t(172), 0.8)
s.shot("assets/clips/nfx2.mp4", c(173), S7_END, 0.5, ("push", 1.1, 1.15), origin="50% 40%", kind="bw")
sfx("whoosh_dark", c(173))

# =============================================================== s08: Seth: we might have to shut the company down
S8_END = round(seg_span("v4")[0] - 2 * F, 3)
s = scene("s08", S7_END, S8_END)
a5 = seg_span("s3")[0]
s.shot("assets/clips/seth4.mp4", a5, S8_END, 0.0, ("punch", [(a5, 1.0, 0, 0), (c(183), 1.2, -60, 30)]), origin="62% 36%")
s.neg(a5 + F)
s.squares(S8_END, "assets/img/next_rba.jpg")
sfx("whoosh_dry", a5)
sfx("glitch_harsh", S8_END - 8 * F)

# =============================================================== s09: they stayed; then COVID hit
S9_END = seth_start("s4a")
s = scene("s09", S8_END, S9_END)
s.shot("assets/clips/rb_a.mp4", S8_END, c(189), 2.1, ("push", 1.04, 1.08), origin="60% 40%")
sfx("whoosh_tech", S8_END + 0.05)
# the year frame (preset crisis-date-grid): a curved white frame, the years count back to 2020
s.shot("assets/img/covid_mask.jpg", c(189), c(191), move=("push", 1.0, 1.045), origin="50% 40%", kind="dimbw")
yr = s.block(c(189), c(191), f"""
  <svg style="position:absolute;left:0;top:0;" width="1920" height="1080" viewBox="0 0 1920 1080">
    <path fill="#f4f4f4" fill-rule="evenodd" d="M0 0 H1920 V1080 H0 Z M0 60 Q960 114 1920 60 V1023 Q960 963 0 1023 Z"/>
  </svg>
  <div class="yr sans" style="position:absolute;left:0;right:0;top:485px;height:130px;text-align:center;font-size:112px;line-height:1;color:{INK};text-shadow:{GLOW_REST_SANS};">
    <span class="y y0" style="position:absolute;left:0;right:0;opacity:0;filter:blur(4px);">2020</span><span class="y y1" style="position:absolute;left:0;right:0;opacity:0;color:#bdbdbd;">2023</span><span class="y y2" style="position:absolute;left:0;right:0;opacity:0;">2022</span><span class="y y3" style="position:absolute;left:0;right:0;opacity:0;">2021</span><span class="y y4" style="position:absolute;left:0;right:0;opacity:0;">2020</span>
  </div>""", z=70)
y0 = s.L(c(189))
for k, (a, b) in enumerate([(0, 2), (2, 5), (5, 7), (7, 9), (9, 99)]):
    s.js.append(f'tl.set("#{yr} .y{k}", {{opacity: 1}}, {r3(y0 + a * F)});')
    if b < 99:
        s.js.append(f'tl.set("#{yr} .y{k}", {{opacity: 0}}, {r3(y0 + b * F)});')
s.neg(c(189))
s.neg(c(189) + F)
sfx("clock_fast", c(189), 1.6, round(c(191) - c(189), 3))
# the grid: three tiles and an LED tile, a white light chasing across them
GT = [("TL", (0, 0, 560, 538), "assets/img/covid_nurse.jpg", "40% 40%", 1.0),
      ("LED", (0, 542, 560, 538), "assets/img/led_2020.png", "50% 50%", 1.0),
      ("C", (564, 0, 792, 1080), "assets/img/covid_vax.jpg", "62% 50%", 0.7),
      ("R", (1360, 0, 560, 1080), "assets/img/covid_walker.jpg", "50% 50%", 0.82)]
tiles = ""
for name, (x, y, w, h), src, opos, br in GT:
    gr = "" if name == "LED" else f' data-color-grading="{grade("bw")}"'
    shade = "" if br >= 1 else f'<div style="position:absolute;inset:0;background:rgba(0,0,0,{1 - br:.2f});"></div>'
    tiles += (f'<div class="g g{name}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden;background:#000;">'
              f'<img src="{src}" alt=""{gr} style="width:100%;height:100%;object-fit:cover;object-position:{opos};">{shade}'
              f'<div class="wt" style="position:absolute;inset:0;background:#fafafa;opacity:0;"></div></div>')
gid = s.block(c(191), c(194), tiles, style="background:#000;")
g0 = s.L(c(191))
for k, name in enumerate(["TL", "LED", "R"]):   # the light skips C, where the caption sits
    s.js.append(f'tl.set("#{gid} .g{name} .wt", {{opacity: 1}}, {r3(g0 + (3 + 2 * k) * F)}); tl.set("#{gid} .g{name} .wt", {{opacity: 0}}, {r3(g0 + (5 + 2 * k) * F)});')
s.flash(c(191), 1)
sfx("boom_deep", t(191), 0.4)
sfx("static_burst", c(191) + 0.02, 0.3)
# "sending a person into the homes": Seth's own slide from 2015 ("Old world: Sick caregivers sent into homes
# of our elderly."), trimmed so the caption sits on its white in dark ink; the line is highlighted on "sending"
sl = s.shot("assets/img/slide_top.jpg", c(194), c(200), move=("push", 1.02, 1.06), origin="50% 30%", kind="card")
assert s.html[-1].endswith("</div>")
s.html[-1] = s.html[-1][:-6] + (
    f'<div id="{sl}-hl" class="clip" data-start="{r3(s.L(c(194)))}" data-duration="{r3(c(200) - c(194))}" data-track-index="60" '
    f'style="position:absolute;inset:0;"><div class="hlb" style="position:absolute;left:186px;top:463px;width:1640px;height:52px;'
    f'background:{ACCENT};opacity:0.45;mix-blend-mode:multiply;transform-origin:0 50%;"></div></div></div>')
s.js.append(f'tl.set("#{sl} .hlb", {{scaleX: 0}}, 0); tl.fromTo("#{sl} .hlb", {{scaleX: 0}}, {{scaleX: 1, duration: 0.45, ease: "power2.out", immediateRender: false}}, {r3(s.L(t(197)))});')
sfx("whoosh_dry", c(194))
sfx("swish_bright", t(197))
s.shot("assets/clips/gran.mp4", c(200), c(206), 1.0, ("push", 1.1, 1.17), origin="45% 45%", kind="bw")
sfx("whoosh_dark", c(200))
s.block(c(206), S9_END, "", style="background:#050505;")
sfx("boom_low", t(209), 0.8)

# =============================================================== s10: Seth: are we potentially k^lling people
S10_END = round(seg_span("v5")[0] - 2 * F, 3)
s = scene("s10", S9_END, S10_END)
a6 = seg_span("s4a")[0]
s.shot("assets/clips/seth5.mp4", a6, seg_span("s4b")[0], 0.40, ("punch", [(a6, 1.0, 0, 0), (c(218), 1.2, -60, 30)]), origin="62% 36%")
a7 = seg_span("s4b")[0]
s.shot("assets/clips/seth5.mp4", a7, S10_END, 4.46,
       ("punch", [(a7, 1.08, 30, 10), (c(225), 1.16, -40, 20), (c(232), 1.0, 0, 0), (c(235), 1.32, -100, 60)]), origin="62% 36%")
s.neg(a6 + F)
s.squares(S10_END, "assets/img/next_phone.jpg")
sfx("whoosh_dry", a6)
sfx("boom_metal", t(218), 0.35)
sfx("glitch_harsh", S10_END - 8 * F)

# =============================================================== s11: 85% kept it; they needed it to get out of bed
S11_END = c(261)
s = scene("s11", S10_END, S11_END)
s.shot("assets/clips/phone.mp4", S10_END, c(242), 0.3, ("push", 1.1, 1.15), kind="dim")
# counter-roll (the user's preset): the figure streams up on 15 fps steps and slows into place on "percent"
vals = ["1%", "7%", "18%", "31%", "46%", "60%", "70%", "78%", "83%", "85%"]
LINE = 270
colm = "".join(f'<div style="height:{LINE}px;line-height:{LINE}px;">{v}</div>' for v in vals)
cr = s.block(S10_END, c(242), f"""
  <div style="position:absolute;left:0;right:0;top:{540 - LINE // 2 - 30}px;height:{LINE}px;overflow:hidden;-webkit-mask-image:linear-gradient(180deg, transparent 0, #000 18px, #000 {LINE - 18}px, transparent {LINE}px);">
    <div class="colm serif" style="position:absolute;left:0;right:0;top:0;text-align:center;font-size:250px;letter-spacing:-0.045em;color:#FAF7F0;text-shadow:{GLOW_REST_SERIF};">{colm}</div>
  </div>""", z=80)
ra, rb_ = S10_END + 2 * F, t(241)
steps = max(2, int(round((rb_ - ra) / (2 * F))))
prev = 0.0
for k in range(steps + 1):
    p = 1 - (1 - k / steps) ** 3
    pos = (len(vals) - 1) * p
    blur = min(14, abs(pos - prev) * LINE * 0.045)
    prev = pos
    s.js.append(f'tl.set("#{cr} .colm", {{y: {-pos * LINE:.1f}, filter: "blur({blur:.1f}px)"}}, {r3(s.L(ra + k * (rb_ - ra) / steps))});')
s.js.append(f'tl.set("#{cr} .colm", {{y: 0, filter: "blur(0px)"}}, 0);')
sfx("counter_ramp", ra, 1.4, round(rb_ - ra + 0.05, 3))
sfx("swish_bright", rb_)
s.shot("assets/clips/woman_ph.mp4", c(242), c(245), 0.3, ("push", 1.04, 1.09), origin="55% 45%")
sfx("whoosh_dry", c(242))
s.shot("assets/clips/stars.mp4", c(245), c(248), 3.4, ("push", 1.06, 1.12))
sfx("whoosh_dark", c(245))
s.shot("assets/clips/phone_txt.mp4", c(248), c(253), 0.4, ("push", 1.04, 1.1))
sfx("whoosh_tech", c(248))
s.shot("assets/clips/feet.mp4", c(253), S11_END, 0.0, ("punch", [(c(253), 1.04, 0, 0), (c(257), 1.16, 0, -40)]), origin="50% 60%")
sfx("whoosh_dry", c(253))
sfx("riser_reverse", t(262) - 0.04, 1.0)

# =============================================================== s12: Today, Honor is the largest in-home care network in the world
s = scene("s12", S11_END, END_CARD)
s.shot("assets/clips/stage_wide.mp4", c(261), c(262), 0.3, ("push", 1.0, 1.04))
sfx("swish_bright", c(261))
s.shot("assets/img/honor_logo.jpg", c(262), c(264), move=("push", 1.0, 1.06), kind="card")
s.flash(c(262), 2)
sfx("boom_deep", t(262), 0.45)
s.shot("assets/clips/stage.mp4", c(264), c(267), 0.5, ("push", 1.06, 1.12), origin="45% 35%")
sfx("whoosh_dark", c(264))
s.shot("assets/clips/cg_hands.mp4", c(267), c(269), 0.05, ("push", 1.04, 1.09), origin="55% 45%")
sfx("whoosh_dry", c(267))
s.shot("assets/img/stage_red.jpg", c(269), END_CARD, move=("push", 1.1, 1.16), origin="47% 30%")
sfx("whoosh_tech", c(269))

# =============================================================== s13: the last word
s = scene("s13", END_CARD, DURATION, ground="#0b0a09")
s.block(END_CARD, DURATION, "", style="background:#0b0a09;")
cut = s.block(END_CARD, DURATION, '<img class="por" src="assets/img/seth_cutout.png" alt="" style="position:absolute;left:1000px;top:150px;width:930px;height:930px;object-fit:contain;opacity:0;">')
s.js.append(f'tl.fromTo("#{cut} .por", {{scale: 1.06, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.6, ease: "expo.out", immediateRender: false}}, 0.05);')
s.js.append(f'tl.to("#{cut} .por", {{scale: 1.03, duration: {r3(DURATION - END_CARD - 0.7)}, ease: "none"}}, 0.65);')
quote = [("I", 0.30), ("somehow", 0.46), ("left", 0.70), ("the", 0.86), ("world", 0.98), ("/", 0),
         ("in", 1.38), ("a", 1.50), ("better", 1.60), ("place", 1.84), ("/", 0),
         ("that", 2.40), ("was", 2.58), ("a", 2.72), ("life", 2.84), ("/", 0),
         ("worth", 3.20), ("living", 3.44)]
lines, cur = [], []
for w_, tt in quote:
    if w_ == "/":
        lines.append(cur)
        cur = []
    else:
        cur.append((w_, tt))
lines.append(cur)
qh, k = "", 0
for li, ln in enumerate(lines):
    ws = ""
    for (w_, tt) in ln:
        k += 1
        disp = "“I" if (li == 0 and w_ == "I") else (w_ + "”" if w_ == "living" else w_)
        ws += f'<span class="qw qw{k}" style="display:inline-block;margin-right:0.22em;opacity:0;">{html.escape(disp)}</span>'
    qh += f'<div style="white-space:nowrap;">{ws}</div>'
qq = s.block(END_CARD, DURATION, f"""
  <div class="qt serif" style="position:absolute;left:150px;width:1000px;top:250px;text-align:left;font-style:italic;font-size:100px;line-height:1.12;color:{INK};text-shadow:{GLOW_REST_SERIF};">{qh}</div>
  <div class="by sans" style="position:absolute;left:156px;top:780px;font-size:30px;letter-spacing:0.32em;color:{INK};opacity:0;">SETH&nbsp;STERNBERG</div>""", z=80)
k = 0
for (w_, tt) in [x for x in quote if x[0] != "/"]:
    k += 1
    s.js.append(f'tl.fromTo("#{qq} .qw{k}", {{opacity: 0, filter: "blur(12px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.3, ease: "expo.out", immediateRender: false}}, {r3(tt)});')
s.js.append(f'tl.fromTo("#{qq} .by", {{opacity: 0}}, {{opacity: 0.8, duration: 0.5, ease: "power2.out", immediateRender: false}}, 3.9);')
s.js.append(f'tl.to("#{qq}", {{opacity: 0, duration: 0.8, ease: "power2.in"}}, {r3(DURATION - END_CARD - 0.85)});')
s.js.append(f'tl.to("#{cut}", {{opacity: 0, duration: 0.8, ease: "power2.in"}}, {r3(DURATION - END_CARD - 0.85)});')
sfx("boom_low", END_CARD + 0.05, 0.6)


# ================================================================ captions
# token syntax:  word (sans)  *word (serif glow)  **word (hero serif)  _word (italic serif)
#                ~ (a spoken word with no caption)  / (new line)  word=Shown (display text; "_" in Shown is a space)
# The user's caption rules: no commas or full stops, never serif and sans in one line.
GROUPS = [
    # v1
    ("Mark=Marc / *Andreessen", dict(pos="left")),
    ("backed his", dict()),
    ("first", dict(pos="top", ink="dark")),
    ("*company.", dict(pos="up", ink="dark")),
    ("So when he", dict(ink="dark", cx=330)),   # the light band of the Disrupt backdrop, left of Seth
    ("went to / *breakfast", dict(pos="low", cx=440)),   # on the dark shirts, off the papers on the table
    ("to ask advice on his", dict()),
    ("**second,", dict(hero_size=260)),
    ("*Andreessen / told him they were", dict()),
    ("doing his", dict()),
    ("**series=Series **A.", dict(hero_size=250)),
    ("He said", dict(pos="low", ink="dark")),
    ("_We're _not _even / _raising _money _yet.", dict(quotes=True)),
    # s1
    ("No,=No no,=no w=no / we are doing your / *series=Series *A.", dict(pos="low", quote=True)),
    # v2
    ("~ ~ ~ ~", {}),
    ("He'd built a / *chat *app", dict(pos="top", ink="dark")),
    ("~ ~ ~ ~", {}),
    ("sold it to / *Google,", dict()),
    ("then walked out", dict(pos="lower", cx=1150)),   # on Seth's sweater, off the light NFX letters
    ("~ / months later.", dict(pos="lower")),
    # s2a / s2b / s2c
    ("By the time I was at kind of / eighteen=18 months at Google", dict(pos="low", quote=True)),
    ("I'm just like / **jealous.", dict(pos="low", quote=True, hero_size=200, cx=1400)),   # off his face, onto the dark shelves
    ("I just have to get back on the / *playing *field.", dict(pos="low", quote=True)),
    # v3
    ("So when he picked", dict(pos="up2", ink="dark")),
    ("~ ~ ~", {}),
    ("he gave himself", dict(pos="top", ink="dark")),
    ("~", {}),
    ("You had to know you were", dict(pos="low")),
    ("~ ~", {}),
    ("*lives *better.", dict(pos="low")),
    ("**Millions", dict(hero_size=260)),
    ("of people,", dict()),
    ("~ ~", {}),
    ("And it had to be", dict(pos="lower", cx=680)),   # on Seth's sweater, off the light G
    ("~ ~ ~", {}),
    ("Then he watched his own / *mom", dict(pos="up", ink="dark", cx=1150)),
    ("start to / *need *help", dict()),
    ("from the other side of the / *country.", dict(pos="low")),
    ("So they didn't build an / *app.", dict(strike="app", ink="dark")),
    ("They opened an", dict(pos="up2", ink="dark")),   # over the bright windows
    ("actual / *home *care *agency", dict(ink="dark")),
    ("~ ~ ~ ~", {}),   # "in the Bay Area": the location card carries it
    ("with real / *caregivers", dict(pos="low")),
    ("going into real / *homes.", dict(pos="up", ink="dark", cx=470)),
    ("And it was so / **broken,", dict(hero_size=240)),
    ("they nearly / quit.", dict(cx=780)),
    # s3
    ("We actually thought we might have to / *shut *the *company *down.", dict(pos="low", quote=True)),
    # v4
    ("They / *stayed.", dict(ink="dark", cx=1500)),
    ("Then", dict(pos="lower")),
    ("*COVID *hit,", dict(pos="lower")),
    ("and the", dict(pos="lower")),
    ("whole business / was sending a person", dict(pos="low", ink="dark")),
    ("into the / homes of / the people", dict(pos="left")),   # clear of the photo's border
    ("most likely to / **die / from it.", dict(hero_size=280)),
    # s4a / s4b
    ("Oh my God are we potentially / *killing=k^lling *people?", dict(pos="low", quote=True)),
    ("You could / *kill=k^ll *someone", dict(pos="low", quote=True)),
    ("by sending a personal / carried=care_aide into their home.", dict(pos="low", quote=True)),
    ("However, you will / *kill=k^ll *them *if *you *don't.", dict(pos="low", quote=True)),
    # v5
    ("~ ~ / of their customers", dict(pos="low")),
    ("*kept *the *service.", dict(pos="up2", ink="dark")),
    ("They couldn't / *switch *it *off.", dict(ink="dark")),
    ("They needed it to / *get *out *of *bed.", dict()),
    ("**Today,", dict(hero_size=300, ink="dark")),
    ("~", {}),
    ("is the / *largest", dict(pos="low", ink="dark", cx=1480)),
    ("in-home", dict(pos="low", ink="dark", cx=1480)),   # still on the stage
    ("care network", dict()),
    ("in the / **world.", dict(hero_size=250)),
]
POS_Y = {"top": 70, "up": 150, "up2": 230}


def norm(w):
    return "".join(ch for ch in w.lower() if ch.isalnum())


def shown_text(s_):
    return re.sub(r"[.,]+$", "", s_.replace("_", " "))


def build_captions():
    wi = 0
    groups = []
    for toks, opt in GROUPS:
        lines = [[]]
        for tok in toks.split():
            if tok == "/":
                lines.append([])
                continue
            if wi >= len(W):
                raise SystemExit(f"ran out of words at {toks}")
            w = W[wi]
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
            shown = shown_text(shown or src)
            if norm(src) != norm(w["text"]):
                print(f"  ! token '{src}' vs spoken '{w['text']}' at {w['start']}")
            lines[-1].append({"text": shown, "style": style, "t": w["start"], "end": w["end"]})
        lines = [ln for ln in lines if ln]
        for ln in lines:   # never serif and sans in one line
            if len({"sans" if x["style"] == "sans" else "serif" for x in ln}) > 1:
                raise SystemExit(f"mixed line in group {toks}")
        if lines:
            nxt_word = W[wi]["start"] if wi < len(W) else END_CARD
            groups.append((lines, opt, nxt_word))
    if wi != len(W):
        print(f"  ! {len(W) - wi} spoken words left without a caption token")
    out = []
    for gi, (lines, opt, nxt_word) in enumerate(groups):
        t0 = max(0.0, min(w["t"] for ln in lines for w in ln) - 0.04)   # the film's first word is at 0.0
        t_last = max(w["end"] for ln in lines for w in ln)
        t1 = min(nxt_word - 0.06, t_last + 0.4, END_CARD)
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
        lh = [{"hero": opt.get("hero_size", 240), "serif": 104 if quote else 150, "ital": 110}.get(ln[0]["style"], 52 if quote else 58) for ln in lines]
        total = sum(h * 1.08 for h in lh)
        if pos in ("mid", "left"):
            anchor, top = "top:540px;transform:translateY(-50%);", 540 - total / 2
        elif pos == "low":
            anchor, top = "bottom:118px;", 1080 - 118 - total
        elif pos == "lower":
            anchor, top = "bottom:250px;", 1080 - 250 - total
        else:
            anchor, top = f"top:{POS_Y[pos]}px;", POS_Y[pos]
        cx = opt.get("cx", 960)
        col = (f'<div class="col" style="position:absolute;{"left:80px;align-items:flex-start;" if pos == "left" else f"left:{cx - 960}px;right:{960 - cx}px;align-items:center;"}{anchor}'
               f'display:flex;flex-direction:column;row-gap:{8 if quote else 4}px;">')
        line_html = ""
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
                    shadow = "none" if ink == "dark" else GLOW_REST_SANS
                    spans += (f'<span id="{wid}" class="w ws" style="font-family:\'TeX Gyre Heros\',Helvetica,sans-serif;font-weight:700;font-size:{fs}px;'
                              f'letter-spacing:-0.005em;margin:0 0.13em;color:{color};text-shadow:{shadow};opacity:0;">{txt}</span>')
                    js.append(("sans", wid, w["t"], ink))
                else:
                    fs = {"serif": 104 if quote else 150, "hero": opt.get("hero_size", 240), "ital": 110}[stl]
                    it = "italic" if stl == "ital" else "normal"
                    shadow = "none" if ink == "dark" else GLOW_REST_SERIF
                    fl_bg = DARK if ink == "dark" else "#ffffff"
                    strike = ""
                    if opt.get("strike") and w["text"] == opt["strike"]:
                        strike = f'<span id="{wid}-x" style="position:absolute;left:-6%;right:-6%;top:52%;height:9px;background:#E2412F;transform-origin:0 50%;"></span>'
                    spans += (f'<span id="{wid}" class="w wf" style="font-family:\'Instrument Serif\',serif;font-weight:400;font-style:{it};font-size:{fs}px;'
                              f'letter-spacing:-0.01em;line-height:1;margin:0 0.11em;color:{color};position:relative;display:inline-block;">'
                              f'<span id="{wid}-f" style="position:absolute;left:-0.03em;right:-0.03em;top:0.22em;bottom:0.10em;opacity:0;background:{fl_bg};box-shadow:0 0 16px rgba(255,255,255,0.9), 0 0 44px rgba(255,255,255,0.45);"></span>'
                              f'<span id="{wid}-t" style="display:inline-block;position:relative;opacity:0;text-shadow:{shadow};">{txt}</span>{strike}</span>')
                    js.append((stl, wid, w["t"], ink))
                    if strike:
                        js.append(("strike", wid, w["t"] + 0.3, ink))
            ql = qr = ""
            qcss = f"font-family:'Instrument Serif',serif;font-size:130px;line-height:0.6;color:{INK};opacity:0;position:relative;top:0.22em;text-shadow:{GLOW_REST_SERIF};"
            if quote and li == 0:
                ql = f'<span class="qm" style="{qcss}margin-right:0.06em;">“</span>'
            if quote and li == len(lines) - 1:
                qr = f'<span class="qm qmR" style="{qcss}margin-left:0.02em;">”</span>'
            if opt.get("quotes") and li == 0:
                ql = f'<span class="qm" style="font-family:\'Instrument Serif\',serif;font-style:italic;font-size:110px;color:{INK};opacity:0;text-shadow:{GLOW_REST_SERIF};">“</span>'
            if opt.get("quotes") and li == len(lines) - 1:
                qr = f'<span class="qm qmR" style="font-family:\'Instrument Serif\',serif;font-style:italic;font-size:110px;color:{INK};opacity:0;text-shadow:{GLOW_REST_SERIF};">”</span>'
            line_html += (f'<div class="ln" style="display:flex;justify-content:{"flex-start" if pos == "left" else "center"};'
                          f'align-items:baseline;white-space:nowrap;line-height:1.04;">{ql}{spans}{qr}</div>')
        body.append(f'<div id="{gid}" class="clip cg" data-start="{r3(t0)}" data-duration="{r3(t1 - t0)}" data-track-index="1" '
                    f'data-layout-allow-overflow data-layout-allow-overlap>{col}{line_html}</div></div>')
        if quote or opt.get("quotes"):
            js.append(("qm", gid, t0 + 0.02, ink))
            js.append(("qmR", gid, max(w["t"] for ln in lines for w in ln) + 0.06, ink))
        js.append(("exit", gid, t1, [w["t"] for ln in lines for w in ln]))
    out = []
    for kind, wid, tt, extra in js:
        tt = max(0.0, round(tt - F, 3))   # land a frame before the spoken word
        if kind == "sans":
            if extra == "dark":
                out.append(f'tl.fromTo("#{wid}", {{opacity: 0, filter: "blur(12px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.24, ease: "expo.out", immediateRender: false}}, {r3(tt)});')
            else:
                out.append(f'tl.fromTo("#{wid}", {{opacity: 0, filter: "blur(16px)", textShadow: "{GLOW_IN_SANS}"}}, {{opacity: 1, filter: "blur(0px)", textShadow: "{GLOW_REST_SANS}", duration: 0.24, ease: "expo.out", immediateRender: false}}, {r3(tt)});')
        elif kind in ("serif", "ital"):
            hot = "none" if extra == "dark" else GLOW_HOT_SERIF
            rest = "none" if extra == "dark" else GLOW_REST_SERIF
            out.append(f'tl.set("#{wid}-f", {{opacity: 1}}, {r3(tt)}); tl.set("#{wid}-f", {{opacity: 0}}, {r3(tt + 2 * F)});')
            out.append(f'tl.set("#{wid}-t", {{opacity: 0.5, filter: "blur(1.5px)", textShadow: "{hot}"}}, {r3(tt + 2 * F)});')
            out.append(f'tl.set("#{wid}-t", {{opacity: 1, filter: "blur(0px)", textShadow: "{rest}"}}, {r3(tt + 3 * F)});')
        elif kind == "hero":
            bloom, hot, rest = ("none", "none", "none") if extra == "dark" else (GLOW_BLOOM, GLOW_HOT_SERIF, GLOW_REST_SERIF)
            out.append(f'tl.set("#{wid}-t", {{opacity: 1, scale: 1.04, filter: "blur(14px)", textShadow: "{bloom}"}}, {r3(tt)});')
            out.append(f'tl.set("#{wid}-t", {{scale: 1.015, filter: "blur(5px)", textShadow: "{hot}"}}, {r3(tt + F)});')
            out.append(f'tl.set("#{wid}-t", {{scale: 1.005, filter: "blur(2.5px)"}}, {r3(tt + 3 * F)});')
            out.append(f'tl.set("#{wid}-t", {{scale: 1, filter: "blur(0px)", textShadow: "{rest}"}}, {r3(tt + 4 * F)});')
        elif kind == "strike":
            out.append(f'tl.set("#{wid}-x", {{scaleX: 0}}, 0); tl.fromTo("#{wid}-x", {{scaleX: 0}}, {{scaleX: 1, duration: 0.16, ease: "power3.out", immediateRender: false}}, {r3(tt)});')
        elif kind == "qm":
            out.append(f'tl.fromTo("#{wid} .qm:not(.qmR)", {{opacity: 0}}, {{opacity: 0.92, duration: 0.18, ease: "power2.out", immediateRender: false}}, {r3(tt)});')
        elif kind == "qmR":
            out.append(f'tl.fromTo("#{wid} .qmR", {{opacity: 0}}, {{opacity: 0.92, duration: 0.18, ease: "power2.out", immediateRender: false}}, {r3(tt)});')
        elif kind == "exit":     # a short cascade out, but every word stays up at least 0.3 s after it lands
            end = round(tt + F, 3)
            for k, onset in enumerate(extra):
                at = end - 0.02 if len(extra) == 1 else min(end - 0.02, max(end - 0.16 + k * 0.025, onset - F + 0.3))
                out.append(f'tl.set("#{wid}-w{k:02d}", {{opacity: 0}}, {r3(at)});')
    body_s = "\n    ".join(body)
    out_s = "\n    ".join(out)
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
    {out_s}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


# ================================================================ index.html
SFX_PEAK = {"boom_deep": 0.132, "boom_low": 0.759, "boom_metal": 0.096, "clock_fast": 0.0, "counter_ramp": 0.0,
            "glitch_harsh": 0.194, "riser_reverse": 3.434, "shutter_canon": 0.48, "shutter_sony": 0.238,
            "static_burst": 0.13, "swish_bright": 0.511, "typewriter": 0.03, "whoosh_dark": 0.366,
            "whoosh_dry": 0.489, "whoosh_tech": 0.51}
SFX_LEN = {"boom_deep": 2.83, "boom_low": 4.34, "boom_metal": 4.44, "clock_fast": 2.21, "counter_ramp": 3.70,
           "glitch_harsh": 0.77, "riser_reverse": 3.77, "shutter_canon": 0.86, "shutter_sony": 0.41,
           "static_burst": 1.15, "swish_bright": 1.03, "typewriter": 4.46, "whoosh_dark": 1.46,
           "whoosh_dry": 1.10, "whoosh_tech": 1.58}
SFX_VOL = {"boom_deep": 0.38, "boom_low": 1.0, "boom_metal": 0.6, "clock_fast": 2.0, "counter_ramp": 1.6,
           "glitch_harsh": 1.0, "riser_reverse": 1.0, "shutter_canon": 1.8, "shutter_sony": 0.7,
           "static_burst": 0.4, "swish_bright": 0.7, "typewriter": 0.7, "whoosh_dark": 0.48,
           "whoosh_dry": 0.58, "whoosh_tech": 2.0}
MUSIC_IN = 6.9   # the track's climax (section G at 78.9 s) lands on "Today" (72.0 s in the film)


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
    for a in AUDIO:
        vol = "1" if a["src"] == "vo.wav" else "1.25"
        audio.append(f'<audio id="a-{a["id"]}" class="clip" src="assets/audio/{a["src"]}" data-start="{r3(a["film"])}" '
                     f'data-duration="{r3(a["out"] - a["in"])}" data-media-start="{r3(a["in"])}" data-volume="{vol}" '
                     f'data-fade-in="0.012" data-fade-out="0.02" data-track-index="{8 if a["src"] == "vo.wav" else 9}"></audio>')
    lanes = []   # Studio lanes for the effects: each effect takes the first lane that is free at its start
    for k, (name, hit, vol, dur) in enumerate(sorted(SFX, key=lambda x: x[1])):
        start = max(0.0, round(hit - SFX_PEAK[name] + F, 3))
        length = round(min(dur if dur else SFX_LEN[name], DURATION - start), 3)
        v = vol if vol is not None else SFX_VOL[name]
        fade = ' data-fade-out="0.25"' if dur else ""
        lane = next((i for i, end in enumerate(lanes) if end <= start), None)
        if lane is None:
            lanes.append(0.0)
            lane = len(lanes) - 1
        lanes[lane] = start + length
        audio.append(f'<audio id="fx{k:03d}" class="clip" src="assets/sfx/{name}.mp3" data-start="{r3(start)}" data-duration="{r3(length)}" '
                     f'data-media-start="0" data-volume="{v}"{fade} data-track-index="{11 + lane}"></audio>')
    lane = {"version": 1, "lanes": [{"target": "volume", "points": [
        {"t": 0, "v": 0.2}, {"t": round(END_CARD - 0.4, 3), "v": 0.2}, {"t": round(END_CARD + 0.4, 3), "v": 0.75}, {"t": DURATION, "v": 0.75}]}]}
    audio.append(f'<audio id="music" class="clip" src="assets/audio/music_powerpulse.mp3" data-start="0" data-duration="{r3(DURATION)}" '
                 f'data-media-start="{MUSIC_IN}" data-volume="1" data-fade-in="0.2" data-fade-out="1.8" data-track-index="10" '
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
    print(f"wrote {len(SCENES)} scenes + captions + index.html; {len(SFX)} sound effects; film {DURATION} s")
