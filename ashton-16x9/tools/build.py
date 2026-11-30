#!/usr/bin/env python3
"""Write index.html and compositions/*.html for the 16:9 Ashton edit (HyperFrames, 1920x1080, 30 fps, 78.8 s).

v6 (the user's notes on v5, and the rest of the script, 42-78 s).
- Type: reel DfMw6OWiKAF's, measured frame by frame. A word arrives 42% seen and 0.3 em right of its place, steps to
  80% and 0.08 em, then sits; the steps fall 2 and 5 frames after its frame (the reel runs at about 12 fps, so its
  type moves in steps). The whole line then drifts left a little, also in steps. Inter Display, upright, tight.
- The reel's "difference" moments: negative patches over part of a line (the words turn black inside them), and a
  big word in difference blend over pictures that change behind it ("THEN something BREAKS" -> "In 2010",
  "Then comes 2023").
- Footage, photos and every moving picture run at the full 30 fps (the user: no low frame rate under the type). Only
  the words step in on the reel's 12 fps clock; photo push-ins, logo drifts, the tiles and the starburst move
  smoothly (GSAP tweens, `Comp.smooth`).
- Cuts are uneven (the Attention Compound reel: 5-50 frames a shot), with one- and two-frame flashes and negatives;
  a CRT / LCD / halftone texture lies over the film at low opacity. No black holds: the voice's pauses keep moving.
- 17.77-25.8 s (MG1) and 38.93-41.47 s (MG2) are Remotion motion graphics played as clips; 41.47-53.2 s is the
  user's own video for "But he wasn't just bringing money ... websites would literally crash", untouched.

Every time is a frame of the voice file (30 fps). A scene host starts half a frame early, so frame k of a scene is
sampled at local time (k + 0.5)/30 and every cut and word lands on its frame exactly.

Run: python3 tools/build.py
"""
import json
import os
import re
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FPS = 30
TOTAL = 2386   # 79.53 s: through "...long before the money showed up." and the 2 s a closing line needs
INK, MINT, WHITE, SOFT = "#080808", "#C9F9B8", "#FFFFFF", "#EDEDED"

# word onsets in the voice file (s), force-aligned (wav2vec2 + torchaudio forced_align); a word shows from on(w)
T = dict(this=0.10, hollywood=0.32, actor=0.80, just=1.121, turned=1.341, a=1.641, four=1.801, million=3.242,
         bet=3.942, on=4.202, anthropic=4.302, into=5.183, seven=5.503, billion=6.744, dollars=7.224,
         his=8.245, name=8.425, is_=8.845, ashton=9.085, kutcher=9.385,
         you=10.246, might=10.366, know=10.546, him=10.686, as_=10.806, michael=10.966, kelso=11.326,
         the1=11.967, dim=12.187, guy=12.667, from_=12.907, that=13.067, seventy=13.267, show=13.668,
         but=14.428, in1=14.568, real=14.688, life=14.908,
         hes1=15.369, one=15.549, of=15.649, the2=15.729, smartest=15.929, investors=16.389, in2=16.890, tech=17.010,
         hes2=17.821, been=17.962, so=18.242, early=18.543, to=18.803, generational=18.944, companies=19.545,
         it=20.147, almost=20.367, feels=20.668, like=20.888, insider=21.069, trading=21.530,
         skype=22.432, spotify=23.133, uber=24.176, airbnb=24.777,
         # 25.8-41.3 s
         by=25.921, y2016=26.062, hed=26.985, turned2=27.165, d30=27.547, million1=27.848, into2=28.631, over=28.912,
         d250=29.193, million2=30.337, so2=31.643, how=32.025, does=32.146, a2=32.328, hollywood2=32.408, guy2=32.872,
         end=33.093, up=33.275, here=33.396, in3=34.301, y2010=34.402, he3=35.205, started=35.346, agrade=35.787,
         investments=36.209, with_=36.812, madonnas=36.992, manager=37.454, guy3=37.916, oseary=38.177,
         and_=38.941, backed=39.082, stupid=40.875,
         # 41.45-53.2 s is the user's video; 53.2-78.4 s
         then=53.283, comes=53.647, y2023=53.929, ashton2=55.301, sits=55.623, down=55.864, with2=56.125,
         dario=56.286, amodei=56.728, in4=57.109, beverly=57.230, hills=57.612, to2=57.933, invest=58.074,
         in5=58.516, anthropic2=58.616, but2=59.723, theres=59.825, one2=60.109, problem=60.271,
         his2=61.102, fund=61.343, is2=61.767, already=62.029, in6=62.472, openai=62.633,
         so3=63.741, he4=63.902, asks=64.083, sam=64.365, altman=64.706, for_=65.008, permission=65.169,
         to3=65.692, back=65.872, his3=66.154, biggest=66.355, rival=66.737,
         and2=67.523, sam2=67.665, says=67.928, yes=68.151,
         today=69.021, that2=69.642, stake=69.863, is3=70.183, worth=70.284, seven2=70.624, point=70.965,
         five=71.266, billion2=71.767,
         so4=73.191, call=73.613, him2=73.835, lucky=73.955, if_=74.237, you2=74.317, want=74.478,
         but3=75.061, he5=75.202, was3=75.302, betting=75.463, on3=75.745, the4=75.825, impossible=75.966,
         long=76.831, before=77.153, the5=77.435, money=77.555, showed=77.777, up2=78.058)


def on(w):
    return round((T[w] - 0.03) * FPS)


FADE = (0.38, 0.72, 1.0)   # a typed character's opacity on its first three frames
# reel DfMw6OWiKAF's word entrance (frames 182-201 "Open AI's board / kicks him out", 136-168 "His Company couldn't
# fire him"): (frames after the word's frame, opacity, offset to the right in em)
ENTER = ((0, 0.42, 0.30), (2, 0.8, 0.08), (5, 1.0, 0.0))
DRIFT = 0.07               # the line then drifts left by this many em over its life, in 12 fps steps

FONTS = """
@font-face{font-family:"ID";src:url("assets/fonts/InterDisplay-Light.otf") format("opentype");font-weight:300;}
@font-face{font-family:"ID";src:url("assets/fonts/InterDisplay-Regular.otf") format("opentype");font-weight:400;}
@font-face{font-family:"ID";src:url("assets/fonts/InterDisplay-Medium.otf") format("opentype");font-weight:500;}
@font-face{font-family:"ID";src:url("assets/fonts/InterDisplay-SemiBold.otf") format("opentype");font-weight:600;}
@font-face{font-family:"ID";src:url("assets/fonts/InterDisplay-Bold.otf") format("opentype");font-weight:700;}
"""
BASE_CSS = """
#root{position:absolute;inset:0;overflow:hidden;}
.full{position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover;}
.layer{position:absolute;inset:0;}
.neg{position:absolute;backdrop-filter:invert(1);-webkit-backdrop-filter:invert(1);}
.t{font-family:"ID",sans-serif;line-height:1;white-space:nowrap;letter-spacing:-0.025em;color:#EDEDED;}
.w{position:relative;display:inline-block;}
.w>.bx{position:absolute;left:-0.06em;right:-0.06em;top:0.08em;bottom:-0.04em;opacity:0;}
.w>.tx{position:relative;display:inline-block;opacity:0;}
.row{position:absolute;left:0;width:1920px;display:flex;justify-content:center;align-items:baseline;}
"""


def sec(k):
    return f"{k / FPS:.4f}"


def steps12(k0, k1):
    """the frames of a 12 fps clock from k0 to k1 (2 and 3 frames apart, as the reel holds them)"""
    out, k, i = [], k0, 0
    while k < k1:
        out.append(k)
        k += 2 if i % 2 == 0 else 3
        i += 1
    return out


def fsize(style, default=120):
    m = re.findall(r"font-size:\s*(\d+)px", style)
    return int(m[-1]) if m else default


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

    def L(self, w):
        """a word's frame, local to this scene"""
        return on(w) - self.f0

    def clip(self, inner_tag, k0, k1, attrs="", style="", track=1, cls="full"):
        """a timed element shown on local frames k0..k1-1"""
        i = self.uid("c")
        self.body.append(f'<{inner_tag} id="{i}" class="clip {cls}" data-start="{sec(k0)}" data-duration="{sec(k1 - k0)}" '
                         f'data-track-index="{track}" {attrs} style="{style}"></{inner_tag}>')
        return i

    def video(self, src, k0, k1, z=1, style="", media_start=0.0, look="", cls="full"):
        return self.clip("video", k0, k1, f'src="{src}" data-media-start="{media_start:.4f}" muted playsinline',
                         f"z-index:{z};{style}", cls=f"{cls} {look}".strip())

    def img(self, src, k0, k1, z=1, style="", cls="full"):  # cls may add a look class
        i = self.uid("i")
        pos = "" if "full" in cls else "position:absolute;"
        self.body.append(f'<img id="{i}" class="clip {cls}" src="{src}" data-start="{sec(k0)}" data-duration="{sec(k1 - k0)}" '
                         f'data-track-index="1" style="{pos}z-index:{z};{style}">')
        return i

    def box(self, k0, k1, style, z=50, track=4, cls=""):
        return self.clip("div", k0, k1, "", f"position:absolute;z-index:{z};{style}", track, cls)

    def neg(self, k0, k1, left, top, w, h, z=80):
        """the reel's negative patch: everything under it inverted, the type too"""
        return self.box(k0, k1, f"left:{left}px;top:{top}px;width:{w}px;height:{h}px;", z, 5, "neg")

    def flashbox(self, k0, k1, color="#FFFFFF", a=0.85, z=78):
        """the Attention Compound reel's one- and two-frame flash between shots"""
        return self.box(k0, k1, f"left:0;top:0;width:1920px;height:1080px;background:{color};opacity:{a};", z, 6)

    def stepped(self, sel, k0, k1, prop, v0, v1, ease="out"):
        """a property moved from v0 to v1 over k0..k1 in 12 fps steps (the reel's motion), eased"""
        ks = steps12(k0, k1) + [k1]
        for k in ks:
            p = (k - k0) / max(1, k1 - k0)
            e = 1 - (1 - p) ** 2 if ease == "out" else p if ease == "none" else p * p * (3 - 2 * p)
            v = v0 + (v1 - v0) * e
            self.set(sel, f"{{{prop}:{v:.4f}}}", k)

    def smooth(self, sel, k0, k1, prop, v0, v1, ease="none"):
        """a picture's move from v0 to v1 over k0..k1 at the full frame rate (photo push-ins, logo drifts, tiles)"""
        self.tweens.append(f'tl.fromTo("{sel}",{{{prop}:{v0}}},{{{prop}:{v1},duration:{(k1 - k0) / FPS:.4f},ease:"{ease}",'
                           f'immediateRender:false}},{sec(k0)});')

    def twinkle(self, sel, k0, k1, period=7, lo=0.0, hi=0.85):
        """the LED dots shimmering: a second dot pattern over the first, its opacity swelling and fading smoothly"""
        n = max(1, int((k1 - k0) / period))
        self.tweens.append(f'tl.fromTo("{sel}",{{opacity:{lo}}},{{opacity:{hi},duration:{period / FPS:.4f},ease:"sine.inOut",'
                           f'yoyo:true,repeat:{n - 1},immediateRender:false}},{sec(k0)});')

    def words(self, k0, k1, words, style, row_style, z=60, wrap="row", blend=False, fade=True, drift=True, smooth=False):
        """a line of words in one timed container; each word (text, frame, extra-style) arrives with the reel's
        stepped entrance from its frame; the line drifts left in steps (fade=False shows the words whole).
        blend: white type in difference mode. Returns {word: id, "@row": container, "@t": inner line}."""
        cont = self.uid("l")
        ids = {"@row": cont, "@blend": blend, "@t": f"{cont}t"}
        spans = []
        fs = fsize(style)
        first = min(item[1] for item in words)
        for item in words:
            text, k = item[0], item[1]
            extra = item[2] if len(item) > 2 else ""
            wfs = fsize(extra, fs)
            wid = self.uid("w")
            if isinstance(text, (list, tuple)):
                # a typed word inside the line (v6.2: "$7.5 billion dollars" on one line): its characters
                # [(char, frame)] appear one by one, each fading in over three frames, as Comp.typed types them
                key, inner = "".join(ch for ch, _ in text), ""
                for ch, kc in text:
                    sid = self.uid("ch")
                    inner += f'<span id="{sid}" style="opacity:0;">{"&nbsp;" if ch == " " else ch}</span>'
                    for j, o in enumerate(FADE):
                        self.set(f"#{sid}", f"{{opacity:{o}}}", kc + j)
                ids[key] = wid
                ids.setdefault("@words", []).append(wid)
                spans.append(f'<span class="w" id="{wid}" style="{extra}"><span class="bx" id="{wid}b"></span>'
                             f'<span class="tx" id="{wid}t">{inner}</span></span>')
                self.set(f"#{wid}t", "{opacity:1}", k)
                continue
            ids[text] = wid
            spans.append(f'<span class="w" id="{wid}" style="{extra}"><span class="bx" id="{wid}b"></span>'
                         f'<span class="tx" id="{wid}t">{text}</span></span>')
            ids.setdefault("@words", []).append(wid)
            if fade and smooth:
                # the same entrance at the full frame rate (the user: in the opening the stepped type felt stuck)
                self.tweens.append(f'tl.fromTo("#{wid}t",{{opacity:{ENTER[0][1]},x:{ENTER[0][2] * wfs:.1f}}},{{opacity:1,x:0,'
                                   f'duration:{ENTER[-1][0] / FPS:.4f},ease:"power3.out",immediateRender:false}},{sec(k)});')
            elif fade:
                for off, o, dx in ENTER:
                    self.set(f"#{wid}t", f"{{opacity:{o},x:{dx * wfs:.1f}}}", k + off)
            else:
                self.set(f"#{wid}t", "{opacity:1}", k)
        bl = "mix-blend-mode:difference;" if blend else ""
        self.body.append(f'<div id="{cont}" class="clip {wrap}" data-start="{sec(k0)}" data-duration="{sec(k1 - k0)}" '
                         f'data-track-index="3" style="z-index:{z};{bl}{row_style}"><div class="t" id="{cont}t" style="position:relative;{style}">'
                         f'<span id="{cont}lb" style="position:absolute;left:-0.05em;right:-0.14em;top:0.12em;bottom:-0.03em;opacity:0;"></span>'
                         + "".join(spans) + "</div></div>")
        if drift and k1 - first > 4:
            if smooth:
                self.smooth(f"#{cont}t", first, k1, "x", 0, -DRIFT * fs, "power2.out")
            else:
                self.stepped(f"#{cont}t", first, k1, "x", 0, -DRIFT * fs)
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

    def flash(self, ids, keys, k, n, box, text, back=""):
        """the reel's highlight on words: boxes behind them for n frames (the blend is switched off meanwhile)"""
        if ids.get("@blend"):
            self.set(f"#{ids['@row']}", "{mixBlendMode:'normal'}", k)
            self.set(f"#{ids['@row']}", "{mixBlendMode:'difference'}", k + n)
        for key in keys:
            self.flash_box(ids[key], k, n, box, text, back)

    def flash_box(self, wid, k, n, box_color, text_color, back_color=None):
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
        lines = [f"<template>{extra_head}<style>{FONTS}{BASE_CSS}#root{{background:{self.bg};}}{self.css}</style>",
                 f'<div id="root" data-composition-id="{self.id}" data-width="1920" data-height="1080" data-duration="{sec(dur)}">']
        lines += self.body
        lines.append("</div>")
        lines.append("<script>(function(){")
        lines.append("const tl = gsap.timeline({ paused: true });")
        lines.append(f"tl.set({{}}, {{}}, {sec(dur)});")
        lines += [s for _, s in sorted(self.sets, key=lambda x: x[0])]
        lines += self.tweens
        lines.append(f'window.__timelines["{self.id}"] = tl;')
        lines.append("})();</script></template>")
        return "\n".join(lines)


BAKE_STAMPS = f"{ROOT}/tools/bake_stamps.json"
_stamps = json.load(open(BAKE_STAMPS)) if os.path.exists(BAKE_STAMPS) else {}


def bake(name, items):
    """[(clip, frames)] joined into one clip at 30 fps (each clip's first n frames), so a run of cuts is one <video>
    on the page (121 separate videos crashed the browser's media stack). The list stays in the scene scripts."""
    sig = [(f, n, os.path.getsize(f"{ROOT}/assets/clips/{f}.mp4"), int(os.path.getmtime(f"{ROOT}/assets/clips/{f}.mp4")))
           for f, n in items]                       # re-joined whenever a source clip changes
    key = json.dumps(sig)
    out = f"{ROOT}/assets/clips/{name}.mp4"
    if os.path.exists(out) and _stamps.get(name) == key:
        return
    args = ["ffmpeg", "-v", "error", "-y"]
    for f, n in items:
        args += ["-i", f"{ROOT}/assets/clips/{f}.mp4"]
    fc = "".join(f"[{i}:v]fps=30,trim=end_frame={n},setpts=PTS-STARTPTS,scale=1920:1080,setsar=1,format=yuv420p[v{i}];" for i, (f, n) in enumerate(items))
    fc += "".join(f"[v{i}]" for i in range(len(items))) + f"concat=n={len(items)}:v=1:a=0[out]"
    args += ["-filter_complex", fc, "-map", "[out]", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-movflags", "+faststart", out]
    subprocess.run(args, check=True)
    _stamps[name] = key
    json.dump(_stamps, open(BAKE_STAMPS, "w"), indent=0)
    print(f"  baked clips/{name}.mp4 ({len(items)} cuts, {sum(n for _, n in items)} frames)")


COMPS = []


def comp(*a, **k):
    c = Comp(*a, **k)
    COMPS.append(c)
    return c


exec(open(os.path.join(ROOT, "tools", "scenes_v6a.py")).read())   # 0-17.77 s

# ================================================================ MG1: 533-774 "he's been so early to generational companies / it almost
# feels like insider trading / Skype, Spotify, Uber, Airbnb": the Remotion motion graphic (ashton-insider/remotion/
# src/mg16/MG1.tsx) after reel DAUZEZkvW5R, rendered with real motion blur. v6: no hold on the card; one smooth
# pull-back into the polaroid wall; more blur on the swoops; more grain
mg1 = comp("c_mg1", 533, 774, "#F1F0EB")
mg1.video("assets/clips/mg1.mp4", 0, 241, 1)

exec(open(os.path.join(ROOT, "tools", "scenes_v6b.py")).read())   # 25.8-38.93 s

# ================================================================ MG2: 1168-1244 "and backed the ideas everyone else called stupid"
mg2 = comp("c_mg2", 1168, 1244, "#F1F0EB")
mg2.video("assets/clips/mg2.mp4", 0, 76, 1)

# ================================================================ the user's video: 1244-1596 "But he wasn't just bringing money. He was
# bringing distribution. He was the first person on Twitter to hit a million followers. He sent so much traffic to these
# companies that their websites would literally crash." Its sound is the voice itself (cross-correlated: its frame 0 is
# the voice at 41.4500 s, correlation 1.000), so it plays muted, in sync, untouched.
DIST0 = 41.45
dist = comp("c_dist", 1244, 1596, "#F2F1EE")
dist.video("assets/clips/dist.mp4", 0, 352, 1, media_start=1244 / FPS - DIST0)

exec(open(os.path.join(ROOT, "tools", "scenes_v6c.py")).read())   # 53.2-78.8 s

# ================================================================ the texture over the film (not over the user's video): the Attention
# Compound reel's fine CRT / LCD grid and a faint halftone, in overlay mode at low opacity
tex = comp("c_tex", 0, TOTAL)
tex.img("assets/img/tex.png", 0, 1244, 1)
tex.img("assets/img/tex.png", 1596, TOTAL, 1)
TEX_STYLE = "mix-blend-mode:overlay;opacity:0.5;"


# ================================================================ write
def host(c, z):
    extra = TEX_STYLE if c.id == "c_tex" else ""
    return (f'<div id="h-{c.id}" data-composition-id="{c.id}" data-composition-src="compositions/{c.id}.html" '
            f'data-start="{(c.f0 - 0.5) / FPS if c.f0 else 0:.4f}" data-duration="{(c.f1 - c.f0 + (0.5 if c.f0 else 0)) / FPS:.4f}" '
            f'data-track-index="{2 if c.id == "c_tex" else 1}" data-track-kind="graphics" data-width="1920" data-height="1080" '
            f'style="position:absolute;inset:0;z-index:{z};{extra}"></div>')


os.makedirs(f"{ROOT}/compositions", exist_ok=True)
for f in os.listdir(f"{ROOT}/compositions"):
    if f.endswith(".html") and f[:-5] not in {c.id for c in COMPS}:
        os.remove(f"{ROOT}/compositions/{f}")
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
HF = ["node", "/root/.claude/skills/hyperframes/scripts/plugin-cli.mjs"]
env = dict(os.environ)
env.pop("HYPERFRAMES_BROWSER_PATH", None)
for look, grading in LOOKS.items():
    for c in COMPS:
        f = f"compositions/{c.id}.html"
        if f'{look}"' not in open(f"{ROOT}/{f}").read():
            continue
        r = subprocess.run(HF + ["media-treatment", "--file", f, "--selector", f"video.{look}, img.{look}", "--grading", json.dumps(grading),
                                 "--apply", "--json"], cwd=ROOT, env=env, capture_output=True, text=True)
        try:
            out = json.loads(r.stdout)
            print(f"  look {look}: {out.get('count', out.get('ok'))} in {f}" + ("" if out.get("ok", True) else f" {out.get('error')}"))
        except Exception:
            print(f"  look {look}: {r.stdout[-300:]} {r.stderr[-300:]}")
print("wrote index.html and", len(COMPS), "compositions:", ", ".join(f"{c.id} {c.f0}-{c.f1}" for c in COMPS))
