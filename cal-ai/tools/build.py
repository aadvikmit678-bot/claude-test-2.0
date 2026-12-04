"""Write index.html and compositions/ for the cal-ai film (Seth Sternberg / Honor), v7.

Usage (from cal-ai/):  python3 -I tools/build.py

v3 answers the team's 51 Frame.io notes on v2 (numbers like #14 below are theirs):
  - no photo cards ("polaroids") anywhere: real video in their place (#14 #22 #38 #49 #34 #36 #6 #37);
  - every caption white with the soft glow, bigger, tighter lines, no quote marks, and layouts that change
    with the beat instead of one centred quote style (#20 #45 #2 #5 #17 #18 #19 #44 #26 #27 #51 #3 #10 #9);
  - the hook: a box tracked to Marc Andreessen's head, one name tag, an eased push-in (#11 #12 #13);
  - the chart in the film's own look (#50), the rules page as a handwritten page that writes itself
    (#21 #24), faces in a fisheye grid (#23), a globe with a brush-drawn arc (#29-#33), a textured ground
    in place of flat black (#41 #8), one glitch from colour to black and white (#38), the Honor sign as video
    with the logo centred (#46), the team's own sound effects (#39), k*ll censored with an asterisk (#42 #43);
  - the narrator at 115% with the gaps cut (#48, in tools/clock.py).
v3.2 answers the team's 10 notes on the v3 render and the user's: no transition sounds at all, no pen and no hit
on "Series A", "Seth", "broken" or "die", a cash register on "Google", an ambulance on "die", and the user's track
"Every Living Breathing Moment" as the music.
v4 answers the team's notes on the v3.2 render: the narrator back at normal speed (tools/clock.py), young Seth at
7 s in a medium shot instead of the enlarged close-up, a camera click on the flash that introduces Seth, the paper
sound out, a digital camera click on the flicker that picks out his mom, a plane taking off (very low) under the
globe in place of its two pops, the Bay Area's landmarks (Golden Gate Bridge, Alcatraz, Transamerica Pyramid) in
place of the map and its pop, people in masks walking in London, Hong Kong and Nara in place of the 2015 slide,
and the music cut so the film ends on the track's own final hit.
v5 answers the user's notes on v4: the music plays straight through (no jump in the track at 1:12), the film ends on
a riser that peaks on its last frame, and a pass of quiet, literal sounds for what is on screen or said (a cup on
"breakfast", office walla and a phone, a foghorn under the Golden Gate Bridge, a front door on "going into real homes",
a city street under the masked crowds, a siren under the ambulance, a bed creak and a footstep on "get out of bed"). Still no transition sounds, pens, papers, pops or clicks, and nothing on "Series A" or "broken".
v6 answers the user's notes on v5 and the team's 16 Frame.io notes on v4.1: the riser is gone (the music hits its next
downbeat after "in the world" and fades out with the film); the end card is the B-roll full frame with the line centred
in big bold letters; the captions the team marked are centred, moved left or right, set bigger, or put in one line, the
quote gets its quote marks, and the breakfast shot is reframed so Seth sits right with room on the left for the text.
v7 answers the user's note on v6 ("remove the weird music shift at the end, keep it normal"): the music no longer
jumps up 10 dB as the voice ends and fades out fast; it keeps the level it has under the last words and fades out
smoothly over the film's last 2.2 s. The picture and the length are v6's.
Every time comes from the audio clock in tools/clock.py (film seconds). v2, v3, v3.2, v4, v5 and v6 are in git.
"""
import html, json, math, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clock import AUDIO, DURATION as VOICE_DURATION, VOICE_END, film_words, seg_span  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMP = os.path.join(HERE, "compositions")
DATA = os.path.join(HERE, "tools", "data")
os.makedirs(COMP, exist_ok=True)
F = 1 / 30
W = film_words()

INK = "#FBF8EC"      # warm white: every caption (#20 #45: no black text)
ACCENT = "#F5B81C"   # Honor yellow: the underline on the slide
MEEBO = "#19A7DA"    # Meebo blue: the users line (the user: "let the green color be")


def t(i):
    return W[i]["start"]


def c(i):                       # a cut lands 2 frames before its word
    return round(W[i]["start"] - 2 * F, 3)


def r3(x):
    return f"{x:.3f}"


# --- the music (index.html) and the film's length. "Every Living Breathing Moment" (the user's upload, v3.2): its
# biggest re-entry (83.42 s in the track) lands on "Today". v5 (the user: "at 1:12 play the BGM normally"): one
# clip plays the track straight through, with no cut in it (v4 jumped from 84.91 to 97.42 s in the track at 1:12 to
# end on its final hit). v5 stopped in the track's short breath before its next downbeat, under a riser. v6 (the
# user: "remove the riser"): the film runs on past that downbeat (89.03 s in the track, film 76.83 s) to 0.92 s after
# it, so the end card holds 2.7 s after "world". v7 (the user: "remove the weird music shift at the end, keep it
# normal"): v6 also lifted the music 10 dB the moment the voice ended and faded it out fast from the downbeat's peak;
# now the music keeps the level it has under the last words and only fades out, over the last MUSIC_FADE s.
MUSIC_SRC = "assets/audio/music_elbm.mp3"
MUSIC_CLIMAX = 83.42
MUSIC_IN = round(MUSIC_CLIMAX - W[261]["start"], 3)        # track time at film 0
MUSIC_DOWNBEAT = 89.03                                     # the track's next downbeat after "in the world"
MUSIC_TAIL = 0.92                                          # the film ends this long after the downbeat (v6's length)
MUSIC_FADE = 2.2                                           # v7: the music's fade-out, the film's last 2.2 s
DURATION = round(math.floor((MUSIC_DOWNBEAT + MUSIC_TAIL - MUSIC_IN) * 30) / 30, 3)
assert DURATION >= VOICE_DURATION, (DURATION, VOICE_DURATION)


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
    elif kind == "dim":      # a bright shot under white type: the whole frame a stop down, no plate
        adjust.update(exposure=-0.3, contrast=0.12, highlights=-0.3, saturation=-0.3)
        details.update(vignette=0.5)
    elif kind == "dark":     # the brightest shots (white walls, stage screens) under white type
        adjust.update(exposure=-0.48, contrast=0.1, highlights=-0.42, saturation=-0.32)
        details.update(vignette=0.55)
    elif kind == "dimbw":
        adjust.update(exposure=-0.3, contrast=0.2, saturation=-1)
        details.update(vignette=0.45)
    elif kind == "darkbw":
        adjust.update(exposure=-0.45, contrast=0.2, highlights=-0.35, saturation=-1)
        details.update(vignette=0.5)
    elif kind == "mom":      # the punch-in on his mom: a heavy vignette steers the eye to her (#28)
        adjust.update(exposure=-0.06)
        details.update(vignette=0.72, vignetteMidpoint=0.38, vignetteFeather=0.75)
    elif kind == "glitch":
        effects.update(digitalGlitch=0.55, digitalGlitchColorSplit=0.6, digitalGlitchLineTear=0.5,
                       digitalGlitchPixelate=0.06, digitalGlitchBlockAmount=0.26, digitalGlitchBlockDisplacement=0.45,
                       digitalGlitchBlockOpacity=0.4, digitalGlitchSpeed=0.9, chromaticAberration=0.2)
    g = {"preset": None, "intensity": 1, "adjust": adjust, "details": details, "effects": effects,
         "lut": None, "colorSpace": "rec709"}
    return html.escape(json.dumps(g, separators=(",", ":")), quote=True)


FONTS = """
  @font-face { font-family: 'TeX Gyre Heros'; src: url('assets/fonts/TeXGyreHeros-Bold.woff2') format('woff2'); font-weight: 700; font-style: normal; }
  @font-face { font-family: 'Instrument Serif'; src: url('assets/fonts/InstrumentSerif-Regular.woff2') format('woff2'); font-weight: 400; font-style: normal; }
  @font-face { font-family: 'Instrument Serif'; src: url('assets/fonts/InstrumentSerif-Italic.woff2') format('woff2'); font-weight: 400; font-style: italic; }
"""
GLOW_REST_SERIF = "0 0 14px rgba(255,255,255,0.62), 0 0 42px rgba(255,255,255,0.30), 0 0 90px rgba(255,255,255,0.12)"
GLOW_HOT_SERIF = "0 0 18px rgba(255,255,255,0.85), 0 0 50px rgba(255,255,255,0.45), 0 0 100px rgba(255,255,255,0.18)"
GLOW_BLOOM = "0 0 22px rgba(255,255,255,1), 0 0 60px rgba(255,255,255,0.95), 0 0 130px rgba(255,255,255,0.7)"
GLOW_REST_SANS = "0 0 12px rgba(255,255,255,0.55), 0 0 34px rgba(255,255,255,0.22)"
GLOW_IN_SANS = "0 0 34px rgba(255,255,255,0.95), 0 0 90px rgba(255,255,255,0.55)"
SANS = "font-family:'TeX Gyre Heros',Helvetica,sans-serif;font-weight:700;"
SERIF = "font-family:'Instrument Serif',serif;font-weight:400;"
# a bigger location pin (#32): 64 x 88, tip at the bottom centre
PIN = ('<svg width="64" height="88" viewBox="0 0 34 46"><path d="M17 0C7.6 0 0 7.5 0 16.8 0 29.4 17 46 17 46s17-16.6 17-29.2C34 '
       '7.5 26.4 0 17 0zm0 23.5a6.8 6.8 0 1 1 0-13.6 6.8 6.8 0 0 1 0 13.6z" fill="#FBF8EC"/></svg>')
# cubic-bezier(0.22, 1, 0.36, 1) as a GSAP ease (the team's note #33: an eased line, not a linear one).
# Solved for x with Newton steps, then bisection, as browsers do for CSS cubic-bezier().
BEZIER_JS = """const bez = (x1, y1, x2, y2) => {
      const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
      const X = (u) => ((ax * u + bx) * u + cx) * u, Y = (u) => ((ay * u + by) * u + cy) * u, dX = (u) => (3 * ax * u + 2 * bx) * u + cx;
      return (p) => {
        if (p <= 0) return 0; if (p >= 1) return 1;
        let u = p;
        for (let i = 0; i < 8; i++) { const e = X(u) - p; const d = dX(u); if (Math.abs(e) < 1e-6) return Y(u); if (Math.abs(d) < 1e-6) break; u -= e / d; }
        let lo = 0, hi = 1; u = p;
        while (hi - lo > 1e-6) { if (X(u) < p) lo = u; else hi = u; u = (lo + hi) / 2; }
        return Y(u);
      };
    };
    const easeDraw = bez(0.22, 1, 0.36, 1);"""


# ---------------------------------------------------------------- scenes
class Scene:
    def __init__(self, sid, t0, t1, ground="#0d0c0b"):
        self.sid, self.t0, self.t1 = sid, round(t0, 3), round(t1, 3)
        self.ground = ground
        self.html, self.js = [], []
        self.z = 1
        self.n = 0
        self.bezier = False

    def nid(self, p):
        self.n += 1
        return f"{self.sid}-{p}{self.n:02d}"

    def L(self, tt):            # film time -> scene time
        return round(tt - self.t0, 3)

    def shot(self, src, a, b, media_start=0.0, move=("push", 1.0, 1.05), origin="50% 50%", kind="doc",
             fit="cover", pos="50% 50%", extra="", panel=None):
        """A clip or a still, cut in at a and out at b (film time), inside a camera div that carries the move.
        panel=(left, width, shift): the shot fills only that column of the frame (the end card), the source
        moved left by `shift` px inside it."""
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
        cam = f'<div id="{cid}" class="cam" style="z-index:{z};transform-origin:{origin};">{media}{extra}</div>'
        if panel:
            left, width, shift = panel
            cam = cam.replace('class="cam" style="', f'class="cam" style="left:{-shift}px;', 1)
            cam = (f'<div class="panel" style="position:absolute;left:{left}px;top:0;width:{width}px;height:1080px;'
                   f'overflow:hidden;z-index:{z};">{cam}</div>')
        self.html.append(cam)
        self.cam(cid, a, b, move)
        return cid

    def cam(self, cid, a, b, move):
        if not move:
            return
        if move[0] == "push":       # one slow linear push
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
        elif move[0] == "ease":     # an eased move: ("ease", from-props, to-props, GSAP ease)
            p0 = ", ".join(f"{k}: {v}" for k, v in move[1].items())
            p1 = ", ".join(f"{k}: {v}" for k, v in move[2].items())
            self.js.append(f'tl.set("#{cid}", {{{p0}}}, 0);')
            self.js.append(f'tl.fromTo("#{cid}", {{{p0}}}, {{{p1}, duration: {r3(b - a)}, ease: "{move[3]}", immediateRender: false}}, {r3(self.L(a))});')

    def block(self, a, b, inner, style="", z=None, cls=""):
        bid = self.nid("b")
        if z is None:
            z = self.z
            self.z += 1
        self.html.append(f'<div id="{bid}" class="clip {cls}" data-start="{r3(self.L(a))}" data-duration="{r3(b - a)}" '
                         f'data-track-index="{z}" data-layout-allow-overflow data-layout-allow-overlap '
                         f'style="position:absolute;inset:0;z-index:{z};{style}">{inner}</div>')
        return bid

    def ground_block(self, a, b, img="ground_b", inner="", push=(1.0, 1.04)):
        """The textured near-black ground (Higgsfield plates; #41 #8: never flat #000), pushing slowly."""
        bid = self.block(a, b, f'<div class="gp" style="position:absolute;inset:0;background:url(assets/img/{img}.jpg) center / 1920px 1080px no-repeat;"></div>{inner}',
                         style="background:#141312;")
        self.js.append(f'tl.fromTo("#{bid} .gp", {{scale: {push[0]}}}, {{scale: {push[1]}, duration: {r3(b - a)}, ease: "none", immediateRender: false}}, {r3(self.L(a))});')
        return bid

    def flash(self, tt, frames=1, color="#ffffff"):
        self.block(tt, tt + frames * F, "", style=f"background:{color};", z=900)

    def neg(self, tt, frames=1):     # a negative frame: white in difference blend over everything below
        self.block(tt, tt + frames * F, "", style="background:#ffffff;mix-blend-mode:difference;", z=890)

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
                    self.js.append(f'tl.set("#{bid} .q{k}", {{opacity: 1, backgroundImage: "none", backgroundColor: "#0e0d0c"}}, {r3(tt)});')
                else:
                    self.js.append(f'tl.set("#{bid} .q{k}", {{opacity: 1, backgroundImage: "url({next_img})", backgroundColor: "transparent"}}, {r3(tt)});')

    def write(self):
        dur = round(self.t1 - self.t0, 3)
        body = "\n    ".join(self.html)
        js = "\n    ".join(self.js)
        bez = ("    " + BEZIER_JS + "\n") if self.bezier else ""
        doc = f"""<template>
  <style>
{FONTS}
  #root {{ position: absolute; inset: 0; overflow: hidden; background: {self.ground}; }}
  #root .cam {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }}
  #root .sans {{ {SANS} }}
  #root .serif {{ {SERIF} }}
  </style>
  <div id="root" data-composition-id="{self.sid}" data-width="1920" data-height="1080">
    {body}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
{bez}    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: {dur} }}, 0);
    {js}
    window.__timelines["{self.sid}"] = tl;
  </script>
</template>
"""
        open(os.path.join(COMP, f"{self.sid}.html"), "w").write(doc)


SCENES = []
SFX = []   # (name, start time, volume or None, duration or None)


def scene(sid, t0, t1, ground="#0d0c0b"):
    s_ = Scene(sid, t0, t1, ground)
    SCENES.append(s_)
    return s_


def sfx(name, hit, vol=None, dur=None):
    """A sound placed so its peak lands one frame after `hit` (a cut or a word)."""
    SFX.append((name, max(0.0, round(hit - (SFX_PEAK[name] - SFX_SKIP.get(name, 0)) + F, 3)), vol, dur))


def sfx_at(name, start, vol=None, dur=None):
    """A sound that starts at `start` (the pen, the clock, the counters: sounds that run under an action)."""
    SFX.append((name, max(0.0, round(start, 3)), vol, dur))


def seth_start(seg):
    return seg_span(seg)[0]


def pop_in(s_, sel, tt, dy=-36, dur=0.32):
    s_.js.append(f'tl.set("{sel}", {{opacity: 0, y: {dy}}}, 0);')
    s_.js.append(f'tl.fromTo("{sel}", {{opacity: 0, y: {dy}}}, {{opacity: 1, y: 0, duration: {dur}, ease: "expo.out", immediateRender: false}}, {r3(s_.L(tt))});')


def blur_in(s_, sel, tt, dur=0.24):
    s_.js.append(f'tl.set("{sel}", {{opacity: 0}}, 0);')
    s_.js.append(f'tl.fromTo("{sel}", {{opacity: 0, filter: "blur(14px)"}}, {{opacity: 1, filter: "blur(0px)", duration: {dur}, ease: "expo.out", immediateRender: false}}, {r3(s_.L(tt))});')


# sound effects: the team's library (Drive "SFX" folder; #39), plus Epidemic Sound. v3.2 (the team's notes on v3 and
# the user's): no transition sounds at all (whooshes, swings, flashes, the riser, the glitch, sub drops), no pen, and
# no hit on "Series A", "Seth", "broken" or "die"; a cash register on "Google". v4: the paper and the pops are gone; a
# camera click (the team's shutter) on the flash that introduces Seth, a digital camera click (Epidemic Sound,
# "Digital, Take Picture, Shutter 02", its first shot) on his mom, and a Boeing 737 taking off (Epidemic Sound,
# 6.2-8.6 s of the recording, faded) very low under the globe. v5 (the user: "add SFX to this video"): seven more, cut
# by tools/prep_sfx.py from Epidemic Sound. They are literal sounds for what is on screen or said, set low, about 12 dB
# (the cup, the door, the bed) to 18-22 dB (the ambiences) under the voice; none is a transition sound, and nothing
# lands on "Series A", "broken" or "die". v6 (the user: "remove the riser"): the two risers at the end are gone.
# Peak = seconds from the file's start to its transient, so a sound's hit lands on its word; volumes level them.
SFX_PEAK = {"hit_cine": 0.05, "impact": 0.03, "hit_low": 0.05, "digital": 0.0, "clock": 0.0, "cash": 0.30,
            "shutter": 0.11, "digicam": 0.04, "plane": 0.0,
            "cup": 0.0, "door": 0.20, "bed": 0.16, "foghorn": 0.0, "office": 0.0, "street": 0.0, "siren": 0.0}
SFX_LEN = {"hit_cine": 3.5, "impact": 3.0, "hit_low": 2.64, "digital": 1.72, "clock": 3.26, "cash": 2.25,
           "shutter": 1.0, "digicam": 0.5, "plane": 2.4,
           "cup": 0.495, "door": 1.038, "bed": 1.65, "foghorn": 1.471, "office": 1.52, "street": 1.7, "siren": 1.8}
SFX_VOL = {"hit_cine": 0.38, "impact": 0.4, "hit_low": 0.8, "digital": 0.3, "clock": 0.5, "cash": 0.9,
           "shutter": 0.45, "digicam": 0.6, "plane": 0.25,
           "cup": 0.55, "door": 0.28, "bed": 0.38, "foghorn": 0.12, "office": 0.9, "street": 0.24, "siren": 0.55}
SFX_SKIP = {}   # seconds of silence at the head of a file: played from there


# =============================================================== s01: Marc Andreessen backed his first company
S1_END = seth_start("s1")
s = scene("s01", 0.0, S1_END)
# the hook (#11 #12 #13): a box tracked to Marc's head (tools/track_marc.py), one name tag under it, and a quick
# push-in that starts fast and settles (expo.out). Box and tag sit inside the camera, so the push carries them.
TRACK = json.load(open(os.path.join(DATA, "marc_track.json")))
BW_, BH_ = TRACK[0]["w"], TRACK[0]["h"]
hook_extra = f"""
  <div class="trk" style="position:absolute;left:0;top:0;width:{BW_}px;height:{BH_}px;">
    <div class="fbox" style="position:absolute;inset:0;border:2px solid rgba(251,248,236,0.95);box-shadow:0 0 14px rgba(255,255,255,0.45), inset 0 0 12px rgba(255,255,255,0.16);opacity:0;"></div>
    <div class="tag serif" style="position:absolute;left:-2px;top:{BH_ + 18}px;white-space:nowrap;font-size:70px;line-height:1;color:{INK};text-shadow:{GLOW_REST_SERIF};">
      <span class="n1" style="display:inline-block;opacity:0;">Marc</span> <span class="n2" style="display:inline-block;opacity:0;">Andreessen</span>
    </div>
  </div>"""
hk = s.shot("assets/clips/andre.mp4", 0.0, c(2), 0.0, ("ease", {"scale": 1.04}, {"scale": 1.22}, "expo.out"),
            origin="1290px 545px", extra=hook_extra)
for k in range(int(round(c(2) / F)) + 1):
    p = TRACK[min(k, len(TRACK) - 1)]
    s.js.append(f'tl.set("#{hk} .trk", {{x: {p["x"]}, y: {p["y"]}}}, {r3(k * F)});')
s.js.append(f'tl.fromTo("#{hk} .fbox", {{opacity: 0, scale: 1.25}}, {{opacity: 1, scale: 1, duration: 0.2, ease: "expo.out", immediateRender: false}}, {r3(F)});')
blur_in(s, f"#{hk} .n1", F)
blur_in(s, f"#{hk} .n2", t(1) - F)
s.js.append(f'tl.set("#{hk} .trk", {{opacity: 0}}, {r3(c(2))});')   # the box and tag leave with the shot
s.flash(0.0, 1)
sfx("impact", F, 0.45)
s.shot("assets/clips/meebo_tc.mp4", c(2), c(6), 0.4, ("punch", [(c(2), 1.06, 0, 0), (c(4), 1.3, 120, 60)]), origin="40% 38%")
s.shot("assets/clips/sch_b.mp4", c(6), c(11), 0.4, ("punch", [(c(6), 1.06, 0, 0), (c(9), 1.2, 60, 30)]), origin="30% 35%")
# v6 (the team's note at 3.5 s: room on the left so the text never meets his face): the reframed shot
# (tools/prep_media.py, sf3_right): his face at x ~870-1470, a soft wall on the left. The punch-in on "advice" grows
# from his face, so the left stays clear.
s.shot("assets/clips/sf3_right.mp4", c(11), c(17), 0.0, ("punch", [(c(11), 1.0, 0, 0), (c(14), 1.1, 0, 0)]), origin="1170px 420px", kind="dim")
# "second" as a type beat on the textured ground
s.ground_block(c(17), c(18), "ground_a")
sfx("hit_low", t(17), 0.7)
sfx("cup", t(11))   # v5: "breakfast": a cup set down on its saucer
s.shot("assets/clips/andre.mp4", c(18), c(21), 3.55, ("push", 1.06, 1.12), origin="70% 35%", kind="bw")
s.shot("assets/clips/sch_d.mp4", c(21), c(25), 0.4, ("push", 1.04, 1.08), origin="50% 45%")
# "Series A" on the textured ground, with an outline echo above and below
ser = s.ground_block(c(25), c(27), "ground_b", f"""
  <div class="echo serif" style="position:absolute;left:0;right:0;top:36px;text-align:center;font-size:250px;line-height:1;color:transparent;-webkit-text-stroke:1.5px rgba(251,248,236,0.22);white-space:nowrap;opacity:0;">Series A</div>
  <div class="echo serif" style="position:absolute;left:0;right:0;top:796px;text-align:center;font-size:250px;line-height:1;color:transparent;-webkit-text-stroke:1.5px rgba(251,248,236,0.22);white-space:nowrap;opacity:0;">Series A</div>""")
s.js.append(f'tl.set("#{ser} .echo", {{opacity: 1}}, {r3(s.L(t(25)) + 2 * F)});')
s.flash(c(25), 1)
# "He said, We're not even raising money yet": one take of young Seth talking, his co-founder Sandy Jen beside him
# (v4: the user asked why his face was so zoomed in at 7 s; that close-up came from a vertical reel enlarged 1.8x.
# This is the interview's own framing, and Seth is the one speaking while his line is quoted; v3.2 cut to a shot of
# Sandy talking here, and a second two-shot from the same interview would have made a jump cut)
s.shot("assets/clips/sch_e.mp4", c(27), S1_END, 0.05, ("push", 1.0, 1.06), origin="33% 25%", kind="dim")

# =============================================================== s02: Seth: "No, no, no, we are doing your Series A"
S2_END = round(seg_span("v2")[0] - 2 * F, 3)
s = scene("s02", S1_END, S2_END)
a1 = seg_span("s1")[0]
# Seth's face sits near x 1000, y 470 in every interview clip (x 820 in seth3); each punch-in is centred on it and
# moves it right, so the captions at the left never cover him
s.shot("assets/clips/seth1.mp4", a1, S2_END, 4.16,
       ("punch", [(a1, 1.0, 0, 0), (c(38), 1.14, 110, 0), (c(42), 1.28, 180, 20)]), origin="1060px 470px")
s.neg(a1 + F)
s.neg(a1 + 3 * F)
s.squares(S2_END, "assets/img/next_mosaic.jpg")

# =============================================================== s03: This is Seth Sternberg ... 18 months later
S3_END = seth_start("s2a")
s = scene("s03", S2_END, S3_END)
s.shot("assets/clips/mosaic.mp4", S2_END, c(48), 0.0, ("push", 1.0, 1.03), kind="doc")
wash = s.block(t(46) - 2 * F, t(46) + F, "", style="background:#ffffff;", z=70)
s.js.append(f'tl.set("#{wash}", {{opacity: 0.55}}, {r3(s.L(t(46)) - 2 * F)}); tl.set("#{wash}", {{opacity: 0.85}}, {r3(s.L(t(46)) - F)}); tl.set("#{wash}", {{opacity: 0.35}}, {r3(s.L(t(46)))});')
sfx("shutter", t(46) - 2 * F)   # v4: a camera click on the flash that introduces "Seth" (its click on the brightest frame)
nm = s.block(t(44) - F, c(48), f"""
  <div class="this sans" style="position:absolute;left:0;right:0;top:318px;text-align:center;font-size:80px;line-height:1;color:{INK};text-shadow:{GLOW_REST_SANS};opacity:0;">This is</div>
  <div style="position:absolute;left:0;right:0;top:410px;text-align:center;white-space:nowrap;">
    <span class="w1 serif" style="display:inline-block;font-size:240px;line-height:1;color:{INK};text-shadow:{GLOW_REST_SERIF};margin-right:0.18em;opacity:0;">Seth</span><span class="w2 serif" style="display:inline-block;font-size:240px;line-height:1;color:{INK};text-shadow:{GLOW_REST_SERIF};opacity:0;">Sternberg</span>
  </div>""", z=80)
s.js.append(f'tl.fromTo("#{nm} .this", {{opacity: 0, filter: "blur(14px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.24, ease: "expo.out", immediateRender: false}}, {r3(s.L(t(44)) - F)});')
for cls_, wi in ((".w1", 46), (".w2", 47)):
    tt = s.L(t(wi)) - F
    s.js.append(f'tl.set("#{nm} {cls_}", {{opacity: 1, scale: 1.04, filter: "blur(14px)", textShadow: "{GLOW_BLOOM}"}}, {r3(tt)});')
    s.js.append(f'tl.set("#{nm} {cls_}", {{scale: 1.015, filter: "blur(5px)", textShadow: "{GLOW_HOT_SERIF}"}}, {r3(tt + F)});')
    s.js.append(f'tl.set("#{nm} {cls_}", {{scale: 1, filter: "blur(0px)", textShadow: "{GLOW_REST_SERIF}"}}, {r3(tt + 4 * F)});')
# Meebo: young Seth in front of the Meebo screens (video in place of the paper cards, #49), punch-in on "chat app"
s.shot("assets/clips/sf3_meebo.mp4", c(48), c(53), 0.0, ("punch", [(c(48), 1.04, 0, 0), (c(51), 1.24, 90, 40)]), origin="35% 45%")

# --- the users chart (#50: in the film's look: the textured ground, white type, a thinner line, a small white
# head, no label in wide tracking). 0 -> 100M, Meebo 2005 -> 2012, drawn on as "with 100 million users" is said.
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
grid = "".join(f'<line x1="{PX}" x2="{PX + PW}" y1="{PY + PH - PH * k / 4:.0f}" y2="{PY + PH - PH * k / 4:.0f}" stroke="rgba(251,248,236,0.10)" stroke-width="1.5" stroke-dasharray="5 9"/>' for k in range(1, 5))
ylabels = "".join(f'<div class="sans" style="position:absolute;left:{PX - 140}px;width:116px;top:{PY + PH - PH * k / 4 - 17:.0f}px;text-align:right;font-size:28px;color:rgba(251,248,236,0.5);">{k * 25}M</div>' for k in range(1, 5))
draw_a, draw_b = t(53), t(56)
n_steps = max(2, int(round((draw_b - draw_a) / (3 * F))))
counter_spans = ""
for k in range(n_steps + 1):
    p = ease_io(k / n_steps)
    v = int(round(100_000_000 * curve(p) / 1000)) * 1000 if k < n_steps else 100_000_000
    counter_spans += f'<span class="cv cv{k}" style="position:absolute;left:0;top:0;opacity:0;white-space:nowrap;">{v:,}</span>'
chart = s.ground_block(CH_A, CH_B, "ground_b", f"""
  <div class="cw" style="position:absolute;inset:0;transform-origin:50% 55%;">
    <svg style="position:absolute;left:0;top:0;overflow:visible;" width="1920" height="1080" viewBox="0 0 1920 1080">
      <defs>
        <linearGradient id="chgrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{MEEBO}" stop-opacity="0.30"/><stop offset="1" stop-color="{MEEBO}" stop-opacity="0"/></linearGradient>
        <filter id="lglow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="7"/></filter>
      </defs>
      {grid}
      <line x1="{PX}" x2="{PX + PW}" y1="{PY + PH}" y2="{PY + PH}" stroke="rgba(251,248,236,0.4)" stroke-width="2"/>
      <path class="area" d="{area_d}" fill="url(#chgrad)" opacity="0"/>
      <path class="line lg" d="{path_d}" fill="none" stroke="{MEEBO}" stroke-opacity="0.55" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="100 120" stroke-dashoffset="100" filter="url(#lglow)"/>
      <path class="line" d="{path_d}" fill="none" stroke="{MEEBO}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="100 120" stroke-dashoffset="100"/>
      <circle class="dot" cx="{PX}" cy="{PY + PH}" r="8" fill="{INK}"/>
      <circle class="ring" cx="{PX + PW}" cy="{PY}" r="8" fill="none" stroke="{INK}" stroke-width="2" opacity="0"/>
    </svg>
    {ylabels}
    <div class="sans" style="position:absolute;left:{PX - 20}px;top:{PY + PH + 20}px;font-size:30px;color:rgba(251,248,236,0.5);">2005</div>
    <div class="sans" style="position:absolute;left:{PX + PW - 62}px;top:{PY + PH + 20}px;font-size:30px;color:rgba(251,248,236,0.5);">2012</div>
    <div class="cnt sans" style="position:absolute;left:{PX + 40}px;top:{PY + 6}px;width:900px;height:150px;font-size:136px;letter-spacing:-0.03em;line-height:1;color:{INK};text-shadow:{GLOW_REST_SANS};font-variant-numeric:tabular-nums;">{counter_spans}</div>
    <div class="usr serif" style="position:absolute;left:{PX + 46}px;top:{PY + 152}px;font-size:110px;line-height:1;color:{INK};text-shadow:{GLOW_REST_SERIF};opacity:0;">users</div>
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
s.js.append(f'tl.fromTo("#{chart} .ring", {{opacity: 0.9, attr: {{r: 8}}}}, {{opacity: 0, attr: {{r: 46}}, duration: 0.5, ease: "power2.out", immediateRender: false}}, {r3(s.L(draw_b))});')
sfx_at("digital", draw_a - 0.02, 0.3, round(draw_b - draw_a + 0.1, 3))
# Google
# "Google" lands on the Google backdrop (the wide Google I/O shot put the word on a white table)
s.shot("assets/clips/snapyt.mp4", c(57), c(61), 1.0, ("punch", [(c(57), 1.08, 0, 0), (c(60), 1.17, 30, 20)]), origin="40% 40%", kind="dim")
sfx("cash", t(60))   # "sold it to Google": the register's drawer, then its bell on "Google"
s.shot("assets/clips/gio.mp4", c(61), c(62), 0.2, ("push", 1.06, 1.1), origin="45% 40%")
s.flash(c(61), 1)
s.shot("assets/clips/nfx.mp4", c(62), c(64), 0.3, ("push", 1.08, 1.12), origin="50% 40%", kind="dim")
# "18 months later" (#1 #16): one lockup, the months rolling 1 -> 18 with "months / later" set tight beside them
s.shot("assets/clips/gio_c.mp4", c(64), S3_END, 0.3, ("push", 1.18, 1.24), origin="45% 40%", kind="dim")
roll = "".join(f'<span class="m m{i}" style="position:absolute;right:0;top:0;opacity:0;">{i}</span>' for i in range(1, 19))
rl = s.block(c(64), S3_END, f"""
  <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;">
    <div style="display:flex;align-items:center;column-gap:30px;margin-top:-20px;">
      <div class="serif" style="position:relative;width:400px;height:340px;font-size:400px;line-height:340px;color:{INK};text-shadow:{GLOW_REST_SERIF};">{roll}</div>
      <div class="sans" style="display:flex;flex-direction:column;font-size:96px;line-height:0.96;color:{INK};text-shadow:{GLOW_REST_SANS};margin-top:18px;">
        <span class="ml1" style="opacity:0;">months</span><span class="ml2" style="opacity:0;">later</span>
      </div>
    </div>
  </div>""", z=80)
for i in range(1, 19):
    tt = c(64) + (i - 1) * 0.022 if i < 18 else c(64) + 17 * 0.022 + 0.03
    s.js.append(f'tl.set("#{rl} .m{i}", {{opacity: 1}}, {r3(s.L(tt))});')
    if i < 18:
        s.js.append(f'tl.set("#{rl} .m{i}", {{opacity: 0}}, {r3(s.L(tt + 0.022))});')
blur_in(s, f"#{rl} .ml1", t(65) - F)
blur_in(s, f"#{rl} .ml2", t(66) - F)
sfx_at("clock", c(64), 0.5, 0.5)

# =============================================================== s04: Seth: 18 months at Google ... jealous ... the playing field
S4_END = c(93)
s = scene("s04", S3_END, S4_END)
a2 = seg_span("s2a")[0]
s.shot("assets/clips/seth2.mp4", a2, c(78), 0.04, ("punch", [(a2, 1.0, 0, 0), (c(73), 1.12, 100, 0)]), origin="960px 470px")
s.neg(a2 + F)
s.shot("assets/clips/gio_b.mp4", c(78), seg_span("s2b")[0], 0.3, ("push", 1.06, 1.1), origin="40% 40%")
a3 = seg_span("s2b")[0]
s.shot("assets/clips/seth3.mp4", a3, seg_span("s2c")[0], 4.26, ("punch", [(a3, 1.08, -40, 0), (c(82), 1.3, -150, 30)]), origin="820px 470px")
a4 = seg_span("s2c")[0]
s.shot("assets/clips/seth2.mp4", a4, S4_END, 3.18, ("punch", [(a4, 1.06, 50, 0), (c(91), 1.22, 170, 10)]), origin="1010px 470px")
s.squares(S4_END, "assets/img/next_rbwide3.jpg")
sfx("hit_low", t(82), 0.6)

# =============================================================== s05: company number two, the rules
S5_END = c(127)
s = scene("s05", S4_END, S5_END)
# v6 (#1: "So when he picked" centred and bigger): the same stage wide 4.8 s earlier in the take (tools/prep_media.py,
# rb_wide3), Seth at the left third, so the line sits in the middle beside him; a stop down for the white type
s.shot("assets/clips/rb_wide3.mp4", c(93), c(97), 0.0, ("push", 1.0, 1.05), kind="dim")

# The rules (#21 #24): a handwritten page (Higgsfield, GPT Image 2.6; prompt in README.md) and the same page with
# its ink lifted out (tools/make_plates.py). Each line is the inked page clipped to its band and uncovered left to
# right behind a soft edge while it is said: the page writes itself. The camera visits it five times.
LN = json.load(open(os.path.join(DATA, "rules_lines.json")))
WRITE = {"company": (t(97) + 0.03, t(99) + 0.30), "rules": (t(103) - 0.02, t(103) + 0.45),
         "r1": (t(110) - 0.02, t(113) + 0.22), "r2": (t(114), t(118) + 0.12), "r3": (t(124) + 0.05, c(127) - 0.08)}
EDGE = 34   # px of soft edge on the uncovering


def page_html():
    lines = "".join(
        f'<div class="ln ln-{k}" style="position:absolute;left:0;top:0;width:1920px;height:1080px;'
        f'background:url(assets/img/rules_page.jpg) 0 0 / 1920px 1080px no-repeat;'
        f'clip-path:inset({b["y0"]}px 0 {1080 - b["y1"]}px 0);'
        f'-webkit-mask-image:linear-gradient(90deg, #000 0, #000 calc(var(--p) - {EDGE}px), transparent var(--p));'
        f'mask-image:linear-gradient(90deg, #000 0, #000 calc(var(--p) - {EDGE}px), transparent var(--p));--p:{b["x0"]}px;"></div>'
        for k, b in LN.items())
    return (f'<div class="page" style="position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0;">'
            f'<div style="position:absolute;inset:0;background:url(assets/img/rules_blank.jpg) 0 0 / 1920px 1080px no-repeat;"></div>'
            f'{lines}</div>')


def frame_on(cx, cy, sc):
    """x, y for a 0 0 origin so the plate point (cx, cy) sits mid-frame at scale sc, kept inside the plate."""
    x = min(0.0, max(1920 - 1920 * sc, 960 - sc * cx))
    y = min(0.0, max(1080 - 1080 * sc, 540 - sc * cy))
    return round(x, 1), round(y, 1)


PAGE_VISITS = [   # (in, out, the point to centre, scale in, scale out)
    (c(97), c(100), (760, 430), 1.06, 1.11),
    (c(100), c(104), (655, 330), 1.55, 1.62),
    (c(110), c(114), (874, 471), 1.42, 1.52),   # holds through "better": the first rule is read, not flashed
    (c(117), c(119), (878, 604), 1.42, 1.49),
    (c(125), c(127), (854, 747), 1.42, 1.49),
]
for a, b, (cx, cy), sc0, sc1 in PAGE_VISITS:
    pid = s.block(a, b, page_html(), style="background:#141312;")
    x0, y0 = frame_on(cx, cy, sc0)
    x1, y1 = frame_on(cx, cy, sc1)
    s.js.append(f'tl.fromTo("#{pid} .page", {{scale: {sc0}, x: {x0}, y: {y0}}}, {{scale: {sc1}, x: {x1}, y: {y1}, duration: {r3(b - a)}, ease: "none", immediateRender: false}}, {r3(s.L(a))});')
    # the page's state is a function of film time: what was written before this visit shows written
    for k, bnd in LN.items():
        wa, wb = WRITE[k]
        if wb <= a:
            s.js.append(f'tl.set("#{pid} .ln-{k}", {{"--p": "{bnd["x1"] + EDGE}px"}}, 0);')
        elif wa >= b:
            s.js.append(f'tl.set("#{pid} .ln-{k}", {{"--p": "{bnd["x0"]}px"}}, 0);')
        else:
            p_a = bnd["x0"] + (bnd["x1"] + EDGE - bnd["x0"]) * max(0.0, (a - wa) / (wb - wa))
            st = max(a, wa)
            s.js.append(f'tl.set("#{pid} .ln-{k}", {{"--p": "{p_a:.1f}px"}}, 0);')
            s.js.append(f'tl.fromTo("#{pid} .ln-{k}", {{"--p": "{p_a:.1f}px"}}, {{"--p": "{bnd["x1"] + EDGE}px", duration: {r3(wb - st)}, ease: "none", immediateRender: false}}, {r3(s.L(st))});')
s.shot("assets/clips/sv_int_b.mp4", c(104), c(110), 0.9, ("push", 1.05, 1.1), origin="50% 40%", kind="dark")   # after the source's dissolve
# "Millions of people, not one" (#23): a grid of square portraits through a fisheye, one face out to sixty
s.shot("assets/clips/faces.mp4", c(114), c(117), 0.0, None, kind="dim")
sfx("hit_cine", t(114), 0.3)
s.shot("assets/clips/nfx_c.mp4", c(119), c(125), 0.3, ("push", 1.06, 1.1), origin="40% 40%", kind="dim")

# =============================================================== s06: his own mom, from the other side of the country
S6_END = c(144)
s = scene("s06", S5_END, S6_END)
s.shot("assets/clips/mom.mp4", c(127), c(132), 0.5, ("push", 1.04, 1.1), origin="48% 50%", kind="dim")
# the punch-in on her (#28): a heavy vignette, and her silhouette (tools/make_mom_mask.py) flickers white
MOM_C = (1030, 650)
mom_extra = '<img class="mg" src="assets/img/mom_glow.png" alt="" style="position:absolute;left:0;top:0;width:1920px;height:1080px;opacity:0;">'
mp = s.shot("assets/clips/mom.mp4", c(132), c(135), 2.6, ("punch", [(c(132), 1.62, 1280 - MOM_C[0], 540 - MOM_C[1])]),   # she sits right of the caption
            origin=f"{MOM_C[0]}px {MOM_C[1]}px", kind="mom", extra=mom_extra)
for k, op in enumerate([0.0, 0.9, 0.0, 0.55, 0.0]):
    s.js.append(f'tl.set("#{mp} .mg", {{opacity: {op}}}, {r3(s.L(c(132)) + (k + 2) * F)});')
sfx("digicam", c(132) + 2 * F)   # v4: a digital camera click on her first, brightest flicker
s.shot("assets/clips/senior_tab.mp4", c(135), c(137), 0.2, ("push", 1.04, 1.09), origin="50% 45%", kind="dim")
# the globe (#29 #30 #31 #32 #33): a plain textured ground, the US on an orthographic globe (tools/make_globe.mjs),
# bigger pins, labels clear of the line, and the line itself drawn with p5.brush (tools/make_arc.cjs), uncovered
# along its length with cubic-bezier(0.22, 1, 0.36, 1)
G = json.load(open(os.path.join(DATA, "globe.json")))
sfx_, sfy = G["us"]["sf"]
ctx_, cty = G["us"]["ct"]
qx, qy = G["us"]["ctrl"]
arc_d = f"M{sfx_} {sfy} Q{qx} {qy} {ctx_} {cty}"
tq = 0.546   # the curve's peak
apx = (1 - tq) ** 2 * sfx_ + 2 * (1 - tq) * tq * qx + tq ** 2 * ctx_
apy = (1 - tq) ** 2 * sfy + 2 * (1 - tq) * tq * qy + tq ** 2 * cty
GA, GB = c(137), S6_END
ZOOM = 0.55                     # the camera comes in from the whole globe to the US
ARC_A, ARC_B = GA + 0.32, GA + 0.97
gbx, gby, gbw, gbh = G["us"]["box"]
s.bezier = True
gl = s.ground_block(GA, GB, "ground_b", f"""
  <div class="gw" style="position:absolute;inset:0;transform-origin:{(sfx_ + ctx_) / 2:.0f}px {apy + 120:.0f}px;">
    <img src="assets/img/globe_us.svg" alt="" style="position:absolute;left:{gbx}px;top:{gby}px;width:{gbw}px;height:{gbh}px;">
    <svg style="position:absolute;left:0;top:0;" width="1920" height="1080" viewBox="0 0 1920 1080">
      <defs><mask id="arcm" maskUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080">
        <path class="am" d="{arc_d}" fill="none" stroke="#fff" stroke-width="46" stroke-linecap="round" pathLength="100" stroke-dasharray="100 130" stroke-dashoffset="100"/>
      </mask></defs>
      <image href="assets/img/arc_brush.png" x="0" y="0" width="1920" height="1080" mask="url(#arcm)"/>
    </svg>
    <div class="pS" style="position:absolute;left:{sfx_ - 32:.0f}px;top:{sfy - 86:.0f}px;opacity:0;">{PIN}</div>
    <div class="pC" style="position:absolute;left:{ctx_ - 32:.0f}px;top:{cty - 86:.0f}px;opacity:0;">{PIN}</div>
    <div class="lS" style="position:absolute;right:{1920 - sfx_ + 54:.0f}px;top:{sfy - 112:.0f}px;text-align:right;color:{INK};opacity:0;">
      <div class="serif" style="font-size:92px;line-height:0.95;text-shadow:{GLOW_REST_SERIF};">Seth</div>
      <div class="sans" style="font-size:34px;line-height:1.1;color:rgba(251,248,236,0.8);">San Francisco</div></div>
    <div class="lC" style="position:absolute;left:{ctx_ + 54:.0f}px;top:{cty - 112:.0f}px;text-align:left;color:{INK};opacity:0;">
      <div class="serif" style="font-size:92px;line-height:0.95;text-shadow:{GLOW_REST_SERIF};">Mom</div>
      <div class="sans" style="font-size:34px;line-height:1.1;color:rgba(251,248,236,0.8);">Connecticut</div></div>
    <div class="mi sans" style="position:absolute;left:{apx - 300:.0f}px;width:600px;top:{apy - 92:.0f}px;text-align:center;font-size:44px;line-height:1;color:{INK};text-shadow:{GLOW_REST_SANS};opacity:0;">2,600 miles</div>
  </div>""")
s.js.append(f'tl.fromTo("#{gl} .gw", {{scale: 0.5}}, {{scale: 1.0, duration: {ZOOM}, ease: "expo.out", immediateRender: false}}, {r3(s.L(GA))});')
s.js.append(f'tl.fromTo("#{gl} .gw", {{scale: 1.0}}, {{scale: 1.05, duration: {r3(GB - GA - ZOOM)}, ease: "none", immediateRender: false}}, {r3(s.L(GA) + ZOOM)});')
pop_in(s, f"#{gl} .pS", GA + 0.2)
blur_in(s, f"#{gl} .lS", GA + 0.25)
s.js.append(f'tl.fromTo("#{gl} .am", {{attr: {{"stroke-dashoffset": 100}}}}, {{attr: {{"stroke-dashoffset": 0}}, duration: {r3(ARC_B - ARC_A)}, ease: easeDraw, immediateRender: false}}, {r3(s.L(ARC_A))});')
blur_in(s, f"#{gl} .mi", ARC_A + 0.22)
pop_in(s, f"#{gl} .pC", ARC_A + 0.4)
blur_in(s, f"#{gl} .lC", ARC_A + 0.45)
# v4: no pops on the pins; a plane taking off, very low, from just before the globe until the next shot
sfx_at("plane", GA - 0.2, None, round(GB - GA + 0.45, 3))

# =============================================================== s07: not an app; an agency; caregivers; broken
S7_END = seth_start("s3")
s = scene("s07", S6_END, S7_END)
s.shot("assets/clips/phone2.mp4", c(144), c(150), 0.0, ("punch", [(c(144), 1.04, 0, 0), (c(147), 1.22, -60, -40)]), origin="45% 60%", kind="dim")   # v6: dimmed under the centred line (#10)
s.shot("assets/clips/sv_int_c.mp4", c(150), c(153), 0.3, ("push", 1.1, 1.15), origin="50% 45%", kind="dark")
s.shot("assets/clips/office.mp4", c(153), c(157), 0.0, ("push", 1.04, 1.1), kind="dim")
sfx_at("office", c(153), None, round(c(157) - c(153), 3))   # v5: the office: walla, and a phone rings
# "in the Bay Area" (v4: the team asked for the Bay Area's world-famous landmarks in place of the map and its pop):
# the Golden Gate Bridge, Alcatraz and the Transamerica Pyramid (Pexels footage), cut fast, "Bay Area" over them
BA, BB = c(157), c(161)
BX1, BX2 = round(BA + 0.36, 3), round(BA + 0.66, 3)
s.shot("assets/clips/bay_gg.mp4", BA, BX1, 0.0, ("push", 1.04, 1.08), origin="30% 30%", kind="dim")
s.shot("assets/clips/bay_alc.mp4", BX1, BX2, 0.0, ("push", 1.04, 1.08), origin="50% 52%", kind="dim")
s.shot("assets/clips/bay_tp.mp4", BX2, BB, 0.0, ("push", 1.04, 1.08), origin="62% 40%", kind="dim")
bay = s.block(BA, BB, f"""
  <div class="nm serif" style="position:absolute;left:0;right:0;top:690px;text-align:center;font-size:200px;line-height:1;color:{INK};text-shadow:{GLOW_REST_SERIF};white-space:nowrap;opacity:0;">Bay Area</div>""", z=80)
sfx_at("foghorn", BA - 0.05)   # v5: one foghorn blast under the bridge, on the music's F, its tail under the caregivers
bt = s.L(t(159)) - F
s.js.append(f'tl.set("#{bay} .nm", {{opacity: 1, scale: 1.04, filter: "blur(14px)", textShadow: "{GLOW_BLOOM}"}}, {r3(bt)}); tl.set("#{bay} .nm", {{scale: 1.015, filter: "blur(5px)", textShadow: "{GLOW_HOT_SERIF}"}}, {r3(bt + F)}); tl.set("#{bay} .nm", {{scale: 1, filter: "blur(0px)", textShadow: "{GLOW_REST_SERIF}"}}, {r3(bt + 4 * F)});')
# "with real caregivers" (#36 #6 #37): three caregivers in quick succession, all video
B1, B2 = round(c(161) + 0.29, 3), round(c(161) + 0.72, 3)
s.shot("assets/clips/cg_a.mp4", c(161), B1, 0.0, ("push", 1.04, 1.07), origin="40% 40%", kind="dim")
s.shot("assets/clips/cg_b.mp4", B1, B2, 0.0, ("push", 1.04, 1.07), origin="60% 40%", kind="dim")
s.shot("assets/clips/cg_c.mp4", B2, c(164), 0.0, ("push", 1.04, 1.07), origin="40% 40%", kind="dim")
# "going into real homes": the house, then the hug
HG = round(c(164) + 0.52, 3)     # the house's whole 0.53 s (0.27 s of source, slowed 2x), then the hug
s.shot("assets/clips/house.mp4", c(164), HG, 0.0, ("push", 1.04, 1.08), kind="dim")
sfx("door", c(164))   # v5: "going into real homes": the front door's latch on the house, then it swings open
s.shot("assets/clips/hug_v.mp4", HG, c(168), 0.22, ("push", 1.08, 1.13), origin="45% 40%", kind="dim")   # after its cut at 0.15 s
# "And it was so broken, they nearly quit" (#38): one take, plain colour -> a 4-frame glitch -> black and white
GL = round(t(172) - F, 3)
s.shot("assets/clips/sv_int_a.mp4", c(168), GL, 0.9, ("push", 1.06, 1.1), origin="50% 40%", kind="dark")
s.shot("assets/clips/sv_int_a.mp4", GL, GL + 4 * F, 0.9 + GL - c(168), ("push", 1.1, 1.12), origin="50% 40%", kind="glitch")
s.shot("assets/clips/sv_int_a.mp4", GL + 4 * F, S7_END, 0.9 + GL + 4 * F - c(168),
       ("punch", [(GL + 4 * F, 1.12, 0, 0), (c(173), 1.3, 0, -60)]), origin="50% 40%", kind="darkbw")

# =============================================================== s08: Seth: we might have to shut the company down
S8_END = round(seg_span("v4")[0] - 2 * F, 3)
s = scene("s08", S7_END, S8_END)
a5 = seg_span("s3")[0]
s.shot("assets/clips/seth4.mp4", a5, S8_END, 0.0, ("punch", [(a5, 1.2, 200, 0), (c(183), 1.32, 300, 20)]), origin="1010px 470px")
s.neg(a5 + F)
s.squares(S8_END, "assets/img/next_rba.jpg")

# =============================================================== s09: they stayed; then COVID hit
S9_END = seth_start("s4a")
s = scene("s09", S8_END, S9_END)
s.shot("assets/clips/rb_a.mp4", S8_END, c(189), 2.1, ("push", 1.04, 1.08), origin="60% 40%", kind="dark")
# the year frame (preset crisis-date-grid): a curved white frame, the years count back to 2020
s.shot("assets/img/covid_mask.jpg", c(189), c(191), move=("push", 1.0, 1.045), origin="50% 40%", kind="dimbw")
yr = s.block(c(189), c(191), f"""
  <svg style="position:absolute;left:0;top:0;" width="1920" height="1080" viewBox="0 0 1920 1080">
    <path fill="#f4f4f4" fill-rule="evenodd" d="M0 0 H1920 V1080 H0 Z M0 60 Q960 114 1920 60 V1023 Q960 963 0 1023 Z"/>
  </svg>
  <div class="yr sans" style="position:absolute;left:0;right:0;top:470px;height:140px;text-align:center;font-size:128px;line-height:1;color:{INK};text-shadow:{GLOW_REST_SANS};">
    <span class="y y0" style="position:absolute;left:0;right:0;opacity:0;filter:blur(4px);">2020</span><span class="y y1" style="position:absolute;left:0;right:0;opacity:0;color:#bdbdbd;">2023</span><span class="y y2" style="position:absolute;left:0;right:0;opacity:0;">2022</span><span class="y y3" style="position:absolute;left:0;right:0;opacity:0;">2021</span><span class="y y4" style="position:absolute;left:0;right:0;opacity:0;">2020</span>
  </div>""", z=70)
y0 = s.L(c(189))
for k, (a, b) in enumerate([(0, 2), (2, 5), (5, 7), (7, 9), (9, 99)]):
    s.js.append(f'tl.set("#{yr} .y{k}", {{opacity: 1}}, {r3(y0 + a * F)});')
    if b < 99:
        s.js.append(f'tl.set("#{yr} .y{k}", {{opacity: 0}}, {r3(y0 + b * F)});')
s.neg(c(189))
s.neg(c(189) + F)
sfx_at("clock", c(189), 0.55, round(c(191) - c(189), 3))
# the grid: three tiles and an LED tile, a white light chasing across them (darker tiles by grade, not by a plate)
GT = [("TL", (0, 0, 560, 538), "assets/img/covid_nurse.jpg", "40% 40%", "bw"),
      ("LED", (0, 542, 560, 538), "assets/img/led_2020.png", "50% 50%", None),
      ("C", (564, 0, 792, 1080), "assets/img/covid_vax.jpg", "62% 50%", "darkbw"),
      ("R", (1360, 0, 560, 1080), "assets/img/covid_walker.jpg", "50% 50%", "dimbw")]
tiles = ""
for name, (x, y, w, h), src, opos, gk in GT:
    gr = f' data-color-grading="{grade(gk)}"' if gk else ""
    tiles += (f'<div class="g g{name}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden;background:#0e0d0c;">'
              f'<img src="{src}" alt=""{gr} style="width:100%;height:100%;object-fit:cover;object-position:{opos};">'
              f'<div class="wt" style="position:absolute;inset:0;background:#fafafa;opacity:0;"></div></div>')
gid = s.block(c(191), c(194), tiles, style="background:#0e0d0c;")
g0 = s.L(c(191))
for k, name in enumerate(["TL", "LED", "R"]):   # the light skips C, where the caption sits
    s.js.append(f'tl.set("#{gid} .g{name} .wt", {{opacity: 1}}, {r3(g0 + (3 + 2 * k) * F)}); tl.set("#{gid} .g{name} .wt", {{opacity: 0}}, {r3(g0 + (5 + 2 * k) * F)});')
s.flash(c(191), 1)
sfx("impact", t(191), 0.42)
# "the whole business was sending a person" (v4: the user asked for footage of people in masks walking around the
# world in place of the 2015 slide): London's Oxford Street at night, a Hong Kong crossing, Nara (Pexels stock),
# in black and white like the rest of the COVID beat; the cuts land on "was" and "a"
s.shot("assets/clips/cov_ldn.mp4", c(194), c(196), 0.0, ("push", 1.04, 1.08), origin="60% 35%", kind="darkbw")
s.shot("assets/clips/cov_hk.mp4", c(196), c(198), 0.0, ("push", 1.04, 1.08), origin="50% 70%", kind="darkbw")
s.shot("assets/clips/cov_nara.mp4", c(198), c(200), 0.0, ("push", 1.04, 1.07), origin="30% 45%", kind="dimbw")
s.shot("assets/clips/gran.mp4", c(200), c(206), 1.0, ("push", 1.08, 1.15), origin="0% 50%", kind="bw")
sfx_at("street", c(194), None, round(c(200) - c(194), 3))   # v5: a city street under the three masked crowds
# "most likely to die from it" (#41 #8): the words set as one lockup, on the textured ground until "die", which cuts
# to an ambulance at night (the team's note on v3; Higgsfield, prompt in README.md): the van in the right third,
# so the white type sits on the dark street and house
s.ground_block(c(206), c(209), "ground_b", push=(1.0, 1.03))
s.shot("assets/img/ambulance.jpg", c(209), S9_END, move=("push", 1.03, 1.08), origin="72% 52%", kind="doc")
sfx_at("siren", c(209) - 0.45)   # v5: a distant siren fades in to the ambulance and away under "Oh my God" (no hit)

# =============================================================== s10: Seth: are we potentially k*lling people
S10_END = round(seg_span("v5")[0] - 2 * F, 3)
s = scene("s10", S9_END, S10_END)
a6 = seg_span("s4a")[0]
s.shot("assets/clips/seth5.mp4", a6, seg_span("s4b")[0], 0.40, ("punch", [(a6, 1.12, 120, 0), (c(218), 1.26, 240, 20)]), origin="1020px 470px")
a7 = seg_span("s4b")[0]
s.shot("assets/clips/seth5.mp4", a7, S10_END, 4.46,
       ("punch", [(a7, 1.08, 60, 0), (c(225), 1.16, 140, 0), (c(232), 1.0, 0, 0), (c(235), 1.32, 280, 20)]), origin="1000px 470px")
s.neg(a6 + F)
s.squares(S10_END, "assets/img/next_phone.jpg")
sfx("impact", t(218), 0.3)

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
    <div class="colm serif" style="position:absolute;left:0;right:0;top:0;text-align:center;font-size:260px;letter-spacing:-0.045em;color:{INK};text-shadow:{GLOW_REST_SERIF};">{colm}</div>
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
sfx_at("digital", ra, 0.3, round(rb_ - ra + 0.05, 3))
s.shot("assets/clips/woman_ph.mp4", c(242), c(245), 0.3, ("push", 1.04, 1.09), origin="55% 45%")
s.shot("assets/clips/stars.mp4", c(245), c(248), 3.4, ("push", 1.06, 1.12), kind="dim")
s.shot("assets/clips/phone_txt.mp4", c(248), c(253), 0.4, ("push", 1.04, 1.1), kind="dim")
s.shot("assets/clips/feet.mp4", c(253), S11_END, 0.0, ("punch", [(c(253), 1.04, 0, 0), (c(257), 1.16, 0, -40)]), origin="50% 60%")
sfx("bed", c(253))   # v5: the bed creaks on the feet, a foot meets the floor on "out of bed"

# =============================================================== s12: Today, Honor is the largest in-home care network in the world
s = scene("s12", S11_END, DURATION)
s.ground_block(c(261), c(262), "ground_a", push=(1.0, 1.05))
s.flash(c(261), 1)
sfx("hit_cine", t(261), 0.42)
# Honor (#46): the real Honor sign, as video, the logo moved to the centre and pushed in with an ease.
# Its letters span x 518-1665, y 76-965 of the source; the wall's dark edge runs down the source's top right corner
# (x 1852 at the top), so the word sits ~40 px right of centre with ~25-33 px clear above and below.
s.shot("assets/clips/honor_sign.mp4", c(262), c(263), 5.6, ("ease", {"scale": 1.14, "x": -95, "y": 22}, {"scale": 1.16, "x": -115, "y": 22}, "expo.out"))   # the whole word in frame, the wall's dark edge (top right) kept out
s.flash(c(262), 1)
sfx("impact", t(262), 0.45)
# the end card. v6 (the user: "instead of half screen use the full visual of the b roll and put the text in the
# center in big bold letters"): the three shots full frame, graded down a stop or more so the white line in the middle
# reads without any plate or shadow; Seth's face stays above the line (y < 300) in both stage shots.
END_A = c(263)
s.shot("assets/clips/stage.mp4", END_A, c(267), 0.5, ("push", 1.0, 1.05), origin="54% 20%", kind="dark")
s.shot("assets/clips/cg_hands.mp4", c(267), c(269), 0.05, ("push", 1.04, 1.09), origin="45% 45%", kind="dim")
s.shot("assets/img/stage_red.jpg", c(269), DURATION, move=("push", 1.03, 1.1), origin="47% 18%", kind="dark")


# ================================================================ captions
# token syntax:  word (sans)  *word (serif)  **word (hero serif)  _word (italic serif)
#                ~ (a spoken word with no caption)  / (new line)  word=Shown (display text; "_" in Shown is a space)
# The user's caption rules: no commas or full stops, never serif and sans in one line. v3 (the team's notes):
# all white with the soft glow, bigger (sans 76, serif 172), lines set tight, no quote marks, and the layout
# changes with the beat: left-aligned stacks low on Seth's lines, a big word for "jealous" and "k*lling",
# karaoke for "shut the company down", lockups for "die" and the end card.
#   at: bl bc br tl tc tr l c r   (bottom/top/middle x left/centre/right; left and right edges at x 200 / 1720)
#   x / cx / top / bottom / cy: a group's left edge, centre line, top, bottom or middle (px), where it must move
#   mode: "pop" (each word lands on its onset) or "karaoke" (the line shows dim, each word lights on its onset)
# v6: the team's 16 Frame.io notes on v4.1 (their numbers: #n); captions they asked to centre sit in the middle of the
# frame, set a little bigger (sans 88), and lines they asked for "in one line" are one line of the bold sans.
GROUPS = [
    # v1
    ("~ ~", {}),                                                # "Marc Andreessen": the name tag in s01
    ("backed his", dict(at="bc")),
    ("*first *company.", dict(at="bc")),
    ("So when he", dict(at="c", sans=88)),                     # #2: "would be better centered"
    ("went to / *breakfast", dict(at="bl")),                    # #3: the shot under it is reframed (s01)
    ("to ask advice on his", dict(at="bl")),
    ("**second,", dict(at="c", hero=300)),
    ("*Andreessen / told him they were", dict(at="c", sans=88)),   # #4: "text should be centered in the frame"
    ("doing his", dict(at="c", sans=88)),
    ("**series=Series **A.", dict(at="c", hero=260)),
    ("~ ~", {}),                                                # "He said": young Seth, no words on him
    ("_We're=“We're _not _even / _raising _money _yet.=yet”", dict(at="bc")),   # #5: "add quotes"
    # s1
    ("No,=No no,=no w=no / we are doing your / *series=Series *A.", dict(at="bl")),
    # v2
    ("~ ~ ~ ~", {}),                                            # "This is Seth Sternberg": the name mosaic
    ("He'd built a", dict(at="bl", sans=88)),                  # #6: "on the left side of the frame" (the dark bezel
    ("*chat *app", dict(at="bl", serif=180)),                   #     under the Meebo screen, clear of his face)
    ("~ ~ ~ ~", {}),                                            # "with 100 million users": the chart
    ("sold it to / *Google,", dict(at="br", sans=100, serif=196)),   # #7: "right aligned ... size of text bigger"
    #                                                                     (under the Wharton logo's small line)
    ("then walked out", dict(at="bc")),
    ("~ ~ ~", {}),                                              # "18 months later": the lockup in s03
    # s2a / s2b / s2c
    ("By the time I was at kind of / eighteen=18 months at Google", dict(at="bl")),
    ("I'm just like / **jealous.", dict(at="br", hero=250)),
    ("I just have to / get back on the / *playing *field.", dict(at="bl")),
    # v3
    ("So when / he picked", dict(at="c", cy=700, sans=110)),   # #1: "centered and with increased size" (Seth stands
    #                                                             left of it, the screen's sign above it: s05)
    ("~ ~ ~ ~ ~ ~ ~", {}),                                      # "company number two, he gave himself rules": the page
    ("You had to / know you were", dict(at="c", cx=500, sans=92)),   # #9: "text in the centre of frame": the middle
    #                                                    of the frame's height, in the clear half left of his face
    ("~ ~ ~ ~", {}),                                            # "making people's lives better": the page writes it
    ("**Millions", dict(at="c", hero=280)),
    ("~ ~ ~ ~", {}),                                            # "of people, not one": the page
    ("And it had to be a", dict(at="c", sans=88)),             # #8: "text in the centre of frame"
    ("~ ~", {}),                                                # "hard problem": the page
    ("Then he watched his own / *mom", dict(at="bl")),
    ("start to / *need *help", dict(at="bl")),
    ("from the other side of the / *country.", dict(at="bl")),
    ("So they didn't build an app.", dict(at="c", sans=92)),   # #10: "centered and in one line"
    ("They opened an", dict(at="bc")),
    ("_actual / *home *care *agency", dict(at="bc")),
    ("~ ~ ~ ~", {}),                                            # "in the Bay Area": the landmarks
    ("with real caregivers", dict(at="c", sans=92)),           # #11: "in one line and in centre"
    ("going into real homes.", dict(at="c", cy=650, sans=92)),   # under the kiss in the hug shot
    ("And it was so / **broken,", dict(at="bl", hero=250)),
    ("they nearly / *quit.", dict(at="bl")),
    # s3
    # #12: "occupy much of the empty space on top left, shouldn't overlap with seth's face" (his face: x > ~1000)
    ("We actually thought / we might have to / *shut *the / *company / *down.", dict(at="tl", mode="karaoke", sans=84, serif=180)),
    # v4
    ("They / *stayed.", dict(at="c", sans=88)),                # #13: "in center of frame"
    ("Then", dict(at="bc", bottom=160)),
    ("*COVID *hit,", dict(at="bc", bottom=160)),
    ("and the", dict(at="bc", bottom=160)),
    ("whole business / was sending a person", dict(at="c", sans=88)),   # #14: "in center of frame"
    ("into the / homes of / the people", dict(at="l")),
    ("most likely to / **die / from it.", dict(at="c", hero=380)),
    # s4a / s4b
    ("Oh my God / are we potentially / **killing=k*lling / people?", dict(at="l", hero=230)),
    ("You could / *kill=k*ll *someone", dict(at="bl")),
    ("by sending a personal / carried=care_aide into their home.", dict(at="bl")),
    ("However, you will / *kill=k*ll *them *if *you *don't.", dict(at="bl", mode="karaoke")),
    # v5
    ("~ ~ / of their / *customers", dict(at="tl", top=290, sans=96, serif=220)),   # #15: "occupy much of the left side"
    ("*kept *the *service.", dict(at="bl")),
    ("They couldn't / *switch *it *off.", dict(at="tl")),
    ("They needed it to / *get *out *of *bed.", dict(at="bl")),
    ("**Today,", dict(at="c", hero=320)),
    ("~", {}),                                                  # "Honor": the sign
    # #16 and the user: the end card's line in the centre, big and bold, over the full-frame B-roll
    ("is the largest / in-home care network / in the world.", dict(at="c", cy=572, sans=144, end=True)),   # below his chin
]
SIZE = {"sans": 76, "serif": 172, "ital": 132, "hero": 260}
LH = {"sans": 1.02, "serif": 0.9, "ital": 0.98, "hero": 0.86}    # line box = size x this: lines sit tight (#17 #27 #44)
GAP_EM = {"sans": 0.26, "serif": 0.2, "ital": 0.2, "hero": 0.16}
EDGE_L, EDGE_R, EDGE_B, EDGE_T = 200, 200, 112, 104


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
            nxt_word = W[wi]["start"] if wi < len(W) else None   # None: the film's last line
            groups.append((lines, opt, nxt_word))
    if wi != len(W):
        print(f"  ! {len(W) - wi} spoken words left without a caption token")
    out = []
    prev_t1 = 0.0
    for gi, (lines, opt, nxt_word) in enumerate(groups):
        t0 = max(0.0, min(w["t"] for ln in lines for w in ln) - 0.04)
        if opt.get("mode") == "karaoke":   # the dim line is up just before the first word, once the last line has left
            t0 = max(prev_t1, t0 - 0.12)
        t_last = max(w["end"] for ln in lines for w in ln)
        t1 = DURATION if (nxt_word is None or opt.get("end")) else min(nxt_word - 0.06, t_last + 0.4)
        t1 = max(t1, t0 + 0.3)
        out.append((lines, opt, round(t0, 3), round(t1, 3)))
        prev_t1 = t1
    return out


def captions_html():
    groups = build_captions()
    body, js = [], []
    for gi, (lines, opt, t0, t1) in enumerate(groups):
        gid = f"cg{gi:03d}"
        at = opt.get("at", "bc")
        mode = opt.get("mode", "pop")
        size = dict(SIZE)
        for k in ("sans", "serif", "ital", "hero"):
            if k in opt:
                size[k] = opt[k]
        hal = {"l": "left", "c": "center", "r": "right"}[at[-1]] if len(at) == 2 else {"l": "left", "c": "center", "r": "right"}[at]
        val = {"b": "bottom", "t": "top"}.get(at[0], "middle") if len(at) == 2 else "middle"
        x_l = opt.get("x", EDGE_L)
        if hal == "left":
            hcss, items = f"left:{x_l}px;", "flex-start"
        elif hal == "right":
            hcss, items = f"right:{EDGE_R}px;", "flex-end"
        else:
            cx = opt.get("cx", 960)
            hcss, items = f"left:{cx - 960}px;right:{960 - cx}px;", "center"
        if val == "bottom":
            vcss = f"bottom:{opt.get('bottom', EDGE_B)}px;"
        elif val == "top":
            vcss = f"top:{opt.get('top', EDGE_T)}px;"
        else:
            vcss = f"top:{opt.get('cy', 540)}px;transform:translateY(-50%);"
        col = f'<div class="col" style="position:absolute;{hcss}{vcss}display:flex;flex-direction:column;align-items:{items};">'
        line_html = ""
        wk = 0
        wstyles = []
        for ln in lines:
            st = ln[0]["style"]
            fs = size[st]
            spans = ""
            for w in ln:
                wid = f"{gid}-w{wk:02d}"
                wk += 1
                txt = html.escape(w["text"])
                stl = w["style"]
                if stl == "sans":
                    spans += (f'<span id="{wid}" class="w ws" style="color:{INK};text-shadow:{GLOW_REST_SANS};opacity:0;">{txt}</span>')
                else:
                    it = "italic" if stl == "ital" else "normal"
                    spans += (f'<span id="{wid}" class="w wf" style="font-style:{it};color:{INK};position:relative;display:inline-block;">'
                              f'<span id="{wid}-f" style="position:absolute;left:-0.03em;right:-0.03em;top:0.2em;bottom:0.08em;opacity:0;background:#ffffff;box-shadow:0 0 16px rgba(255,255,255,0.9), 0 0 44px rgba(255,255,255,0.45);"></span>'
                              f'<span id="{wid}-t" style="display:inline-block;position:relative;opacity:0;text-shadow:{GLOW_REST_SERIF};">{txt}</span></span>')
                js.append((("k-" if mode == "karaoke" else "") + stl, wid, w["t"], None))
                wstyles.append(stl)
            fam = SANS if st == "sans" else SERIF
            spacing = "letter-spacing:-0.01em;" if st == "sans" else "letter-spacing:-0.012em;"
            line_html += (f'<div class="ln" style="{fam}font-size:{fs}px;line-height:{LH[st]};{spacing}display:flex;'
                          f'column-gap:{GAP_EM[st]}em;justify-content:{items};align-items:baseline;white-space:nowrap;">{spans}</div>')
        body.append(f'<div id="{gid}" class="clip cg" data-start="{r3(t0)}" data-duration="{r3(t1 - t0)}" data-track-index="1" '
                    f'data-layout-allow-overflow data-layout-allow-overlap>{col}{line_html}</div></div>')
        if mode == "karaoke":
            js.append(("k-show", gid, t0 + F, [(f"{gid}-w{k:02d}", st_) for k, st_ in enumerate(wstyles)]))
        if t1 < DURATION:   # the last line stays up until the film ends
            hero = any(w["style"] == "hero" for ln in lines for w in ln)
            js.append(("exit", gid, t1, (hero, [w["t"] for ln in lines for w in ln])))
    out = []
    for kind, wid, tt, extra in js:
        tt = max(0.0, round(tt - F, 3))   # land a frame before the spoken word
        if kind == "sans":
            out.append(f'tl.fromTo("#{wid}", {{opacity: 0, filter: "blur(16px)", textShadow: "{GLOW_IN_SANS}"}}, {{opacity: 1, filter: "blur(0px)", textShadow: "{GLOW_REST_SANS}", duration: 0.24, ease: "expo.out", immediateRender: false}}, {r3(tt)});')
        elif kind in ("serif", "ital"):
            out.append(f'tl.set("#{wid}-f", {{opacity: 1}}, {r3(tt)}); tl.set("#{wid}-f", {{opacity: 0}}, {r3(tt + 2 * F)});')
            out.append(f'tl.set("#{wid}-t", {{opacity: 0.5, filter: "blur(1.5px)", textShadow: "{GLOW_HOT_SERIF}"}}, {r3(tt + 2 * F)});')
            out.append(f'tl.set("#{wid}-t", {{opacity: 1, filter: "blur(0px)", textShadow: "{GLOW_REST_SERIF}"}}, {r3(tt + 3 * F)});')
        elif kind == "hero":
            out.append(f'tl.set("#{wid}-t", {{opacity: 1, scale: 1.04, filter: "blur(14px)", textShadow: "{GLOW_BLOOM}"}}, {r3(tt)});')
            out.append(f'tl.set("#{wid}-t", {{scale: 1.015, filter: "blur(5px)", textShadow: "{GLOW_HOT_SERIF}"}}, {r3(tt + F)});')
            out.append(f'tl.set("#{wid}-t", {{scale: 1.005, filter: "blur(2.5px)"}}, {r3(tt + 3 * F)});')
            out.append(f'tl.set("#{wid}-t", {{scale: 1, filter: "blur(0px)", textShadow: "{GLOW_REST_SERIF}"}}, {r3(tt + 4 * F)});')
        elif kind == "k-show":       # karaoke: the whole line up, dim, no glow
            for w_, st_ in extra:
                sel = f"#{w_}" if st_ == "sans" else f"#{w_}-t"
                out.append(f'tl.set("{sel}", {{opacity: 0.3, textShadow: "none"}}, {r3(tt)});')
        elif kind.startswith("k-"):  # karaoke: each word lights on its onset
            sel = f"#{wid}" if kind == "k-sans" else f"#{wid}-t"
            rest = GLOW_REST_SANS if kind == "k-sans" else GLOW_REST_SERIF
            out.append(f'tl.fromTo("{sel}", {{opacity: 0.3, textShadow: "{GLOW_IN_SANS}"}}, {{opacity: 1, textShadow: "{rest}", duration: 0.22, ease: "expo.out", immediateRender: false}}, {r3(tt)});')
        elif kind == "exit":     # a 3-frame cascade out (a lockup with a hero word leaves whole), and every
            end = round(tt + F, 3)   # word stays up at least 0.3 s after it lands
            hero, onsets = extra
            for k, onset in enumerate(onsets):
                if hero or len(onsets) == 1:
                    at_ = end - 0.02
                else:
                    at_ = min(end - 0.02, max(end - 0.1 + k * 0.02, onset - F + 0.3))
                out.append(f'tl.set("#{wid}-w{k:02d}", {{opacity: 0}}, {r3(at_)});')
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
    tl.to({{}}, {{ duration: {r3(DURATION)} }}, 0);
    {out_s}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


# ================================================================ index.html
# The music (constants at the top): the track drops out and comes back in four times (60.98, 69.08, 76.54, 83.42 s
# in the track); with the last and biggest re-entry on "Today", the others land on "broken", "into the homes" and in
# Seth's "you will k*ll them if you don't". v5: one <audio> clip plays it from film 0 to the end, uncut. The lane
# (film seconds) keeps the music about 9-15 dB under the voice (3 s short-term). v5 and v6 lifted it 10 dB once the
# voice ended; v7 (the user: "keep it normal") holds it at its level under the last words to the end, then fades it
# out over the last MUSIC_FADE s on a curve whose loudness falls at an even rate (gain (1 - x) ** 1.67, loudness
# being about gain ** 0.6), to silence on the last frame.
MUSIC_GAIN = 0.11   # its film section measures -10.0 LUFS at full level (Power Pulse's sat at -29 LUFS in the mix)
MUSIC_LANE = [(0, 0.30), (21.5, 0.30),            # the intro is quiet in the track: up, to sit ~12-15 dB under the voice
              (24.0, 0.16), (29.5, MUSIC_GAIN),   # the build ("jealous" to "rules") comes down in two steps
              (57.3, MUSIC_GAIN), (57.8, 0.085),  # "most likely to die" / "Oh my God": the voice drops ~2 dB, so does the music
              (61.3, 0.085), (61.8, MUSIC_GAIN),
              (74.15, MUSIC_GAIN), (74.4, 0.09),  # "in the world" is said softer: the music gives it 1.7 dB
              # v7: no lift when the voice ends ("world." 75.01): the same level on, then the fade (from 75.53)
              *[(round(DURATION - MUSIC_FADE * (1 - k / 11), 3), round(0.09 * (1 - k / 11) ** 1.67, 4))
                for k in range(11)],
              (DURATION, 0.0)]


def lane_points(a, b):
    """The music lane between film times a and b, in clip time (a lane holds its first and last values)."""
    xs, vs = [p[0] for p in MUSIC_LANE], [p[1] for p in MUSIC_LANE]

    def at(tt):
        if tt <= xs[0]:
            return vs[0]
        for k in range(1, len(xs)):
            if tt <= xs[k]:
                return round(vs[k - 1] + (vs[k] - vs[k - 1]) * (tt - xs[k - 1]) / (xs[k] - xs[k - 1]), 4)
        return vs[-1]
    pts = [(a, at(a))] + [(x, v) for x, v in MUSIC_LANE if a < x < b] + [(b, at(b))]
    return {"version": 1, "lanes": [{"target": "volume", "points": [{"t": round(x - a, 3), "v": v} for x, v in pts]}]}


def index_html():
    hosts = []
    for i, sc in enumerate(SCENES):
        hosts.append(f'<div id="{sc.sid}" data-composition-id="{sc.sid}" data-composition-src="compositions/{sc.sid}.html" '
                     f'data-start="{r3(sc.t0)}" data-duration="{r3(sc.t1 - sc.t0)}" data-track-index="{i % 2 + 1}" '
                     f'data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:{10 + i};"></div>')
    hosts.append(f'<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" '
                 f'data-start="0" data-duration="{r3(DURATION)}" data-track-index="5" data-track-kind="captions" '
                 f'data-width="1920" data-height="1080" style="z-index:100;"></div>')
    audio = []
    for a in AUDIO:
        vol = "1" if a["src"].startswith("vo") else "1.25"
        audio.append(f'<audio id="a-{a["id"]}" class="clip" src="assets/audio/{a["src"]}" data-start="{r3(a["film"])}" '
                     f'data-duration="{r3(a["out"] - a["in"])}" data-media-start="{r3(a["in"])}" data-volume="{vol}" '
                     f'data-fade-in="0.012" data-fade-out="0.02" data-track-index="{8 if a["src"].startswith("vo") else 9}"></audio>')
    lanes = []   # Studio lanes for the effects: each effect takes the first lane that is free at its start
    for k, (name, start, vol, dur) in enumerate(sorted(SFX, key=lambda x: x[1])):
        skip = SFX_SKIP.get(name, 0)
        length = round(min(dur if dur else SFX_LEN[name] - skip, SFX_LEN[name] - skip, DURATION - start), 3)
        v = vol if vol is not None else SFX_VOL[name]
        fade = ' data-fade-out="0.2"' if dur else ""
        lane = next((i for i, end in enumerate(lanes) if end <= start), None)
        if lane is None:
            lanes.append(0.0)
            lane = len(lanes) - 1
        lanes[lane] = start + length
        audio.append(f'<audio id="fx{k:03d}" class="clip" src="assets/sfx/{name}.mp3" data-start="{r3(start)}" data-duration="{r3(length)}" '
                     f'data-media-start="{r3(skip)}" data-volume="{v}"{fade} data-track-index="{11 + lane}"></audio>')
    lane = lane_points(0.0, DURATION)   # v5: the track uncut, film 0 to the end (a 20 ms fade-out: no click at the stop)
    audio.append(f'<audio id="music" class="clip" src="{MUSIC_SRC}" data-start="0.000" data-duration="{r3(DURATION)}" '
                 f'data-media-start="{r3(MUSIC_IN)}" data-volume="1" data-fade-in="0.2" data-fade-out="0.02" data-track-index="10" '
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
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0d0c0b; }}
      #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; }}
      #ground {{ position: absolute; inset: 0; background: #0d0c0b; }}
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
    print(f"wrote {len(SCENES)} scenes + captions + index.html; {len(SFX)} sound effects; film {DURATION} s "
          f"(voice ends {VOICE_END}; music from {MUSIC_IN} s in the track, uncut, to {round(MUSIC_IN + DURATION, 3)} s)")
