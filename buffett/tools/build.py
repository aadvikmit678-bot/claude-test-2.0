#!/usr/bin/env python3
"""Writes the Warren Buffett film's HyperFrames project from the edit list (tools/edl.py):

  index.html                  the 14 baked backgrounds (assets/bg/<scene>.mp4, 60 fps), the type hosts and the mix
  compositions/captions.html  every spoken word that is on screen (the captions track)
  compositions/titles.html    the name over the mosaic, Munger's label, the quote, the end card and the fade out
  compositions/grain.html     one fine grain over everything, so the type sits in the film's texture

The type follows the references, measured frame by frame (1080p numbers):
  ref_mm, the Metro Media cut, for Buffett's own words: small bold caps (TeX Gyre Heros Bold, 52 px) at the lower left
     (x 160, baseline ~890) that build word by word, each word in dim and soft and white two or three frames later;
     the punchlines in big bold caps (106 px, line pitch 1.12) at the left, the question's lines rising out of their
     own masks ("WHO / DO YOU / GO TO?"), the answer building word by word ("WELL USUALLY / I LOOK IN THE MIRROR")
     with "MIRROR" see-through; anyone else's words as small centred caps at the bottom, like subtitles
  ref_ae, Metro Media House's cut: small lowercase words, one to three at a time, beside him at mid-height (the job
     clip)
  r1 / r2 / ref_edit, for the voiceover: a phrase laid out whole in the negative space, each word in from a soft blur
     on its onset, the key nouns and figures bigger in the serif
The saved rules: cream type with a white glow only (no dark shadow), Instrument Serif mostly and TeX Gyre Heros Bold
for some lines (never both in one line), no commas or full stops (abbreviation dots, "?" and "%" stay), each word on
its spoken onset, every entrance and exit a soft fade (no pops, no zooms).

    python3 tools/build.py
"""
import html as _html
import os
import re
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import edl as E  # noqa: E402

FPS = E.FPS
FR = 1 / FPS
TOTAL = E.TOTAL


def F(t):
    """a time on the 60 fps grid"""
    return round(round(t * FPS) / FPS, 4)


def r4(x):
    return f"{x:.4f}"


def esc(s):
    return _html.escape(s, quote=False)


def norm(s):
    return re.sub(r"[^a-z0-9$%']", "", s.lower().replace("’", "'"))


class Words:
    """the spoken words of one kind, taken in order; each phrase names its words, checked against the alignment"""

    def __init__(self, kind):
        self.w = [(t, a) for t, a, b, k in E.film_words() if k == kind]
        self.i = 0

    def take(self, text):
        out = []
        for tok in text.split():
            key = tok.lstrip("*")
            said, t = self.w[self.i]
            assert norm(said) == norm(key), (said, key, t)
            out.append((key, t, tok.startswith("*")))
            self.i += 1
        return out

    def skip(self, text):
        return self.take(text)

    def done(self):
        assert self.i == len(self.w), self.w[self.i:]


# ------------------------------------------------------------------------------------------------------ look
FONTS = """
@font-face{font-family:"ISerif";src:url("assets/fonts/InstrumentSerif-Regular.woff2") format("woff2");font-weight:400;font-style:normal;}
@font-face{font-family:"ISerif";src:url("assets/fonts/InstrumentSerif-Italic.woff2") format("woff2");font-weight:400;font-style:italic;}
@font-face{font-family:"Heros";src:url("assets/fonts/TeXGyre-heros-bold.woff2") format("woff2");font-weight:700;font-style:normal;}
@font-face{font-family:"Heros";src:url("assets/fonts/TeXGyre-heros-regular.woff2") format("woff2");font-weight:400;font-style:normal;}
"""
# white glow only (the Fink and Dario lessons), never a dark halo
GLOW = "0 0 10px rgba(255,255,255,0.42),0 0 28px rgba(255,255,255,0.20),0 0 64px rgba(255,255,255,0.09)"
GLOW_KEY = "0 0 14px rgba(255,255,255,0.55),0 0 42px rgba(255,255,255,0.26),0 0 100px rgba(255,255,255,0.11)"
GLOW_CAPS = "0 0 8px rgba(255,255,255,0.30),0 0 22px rgba(255,255,255,0.13)"
GLOW_SMALL = "0 0 6px rgba(255,255,255,0.40),0 0 18px rgba(255,255,255,0.18)"
BLOOM = "0 0 22px rgba(255,255,255,1),0 0 60px rgba(255,255,255,0.9),0 0 130px rgba(255,255,255,0.6)"
SOFT = "0 0 18px rgba(255,255,255,0.85),0 0 50px rgba(255,255,255,0.45),0 0 100px rgba(255,255,255,0.18)"
GLASS = "0 0 10px rgba(255,255,255,0.30)"

CSS = """
#root{position:absolute;inset:0;overflow:hidden;background:transparent;}
.ly{position:absolute;inset:0;pointer-events:none;}
.row{position:absolute;left:0;right:0;height:0;display:flex;align-items:center;white-space:nowrap;pointer-events:none;}
.c{justify-content:center;}
.l{justify-content:flex-start;}
.r{justify-content:flex-end;}
.blk{white-space:nowrap;}
.ln{display:block;white-space:nowrap;}
.w{display:inline-block;opacity:0;}
.ser{font-family:"ISerif",serif;font-weight:400;font-style:normal;color:#F8F4EC;line-height:1;letter-spacing:0.004em;}
.ser .hy{margin:0 -0.07em;}
.ita{font-style:italic;}
.hv{font-family:"Heros",sans-serif;font-weight:700;color:#F8F4EC;line-height:1;letter-spacing:-0.014em;}
.caps{font-family:"Heros",sans-serif;font-weight:700;color:#F3F1EC;line-height:1;letter-spacing:-0.004em;text-transform:uppercase;}
.glass{color:rgba(255,255,255,0.14);-webkit-text-stroke:1.7px rgba(255,255,255,0.9);}
.mask{display:block;overflow:hidden;padding:0.32em 0.7em 0.1em;margin:-0.32em -0.7em -0.1em;}
"""


class Comp:
    def __init__(self, cid, t0=0.0, t1=TOTAL, css=""):
        self.cid, self.t0, self.t1, self.css = cid, F(t0), F(t1), css
        self.els, self.js, self.n, self.lane = [], [], 0, 0

    @property
    def dur(self):
        return round(self.t1 - self.t0, 4)

    def rel(self, t):
        return round(min(max(F(t) - self.t0, 0.0), self.dur), 4)

    def at(self, t):
        return r4(self.rel(t))

    def uid(self, p):
        self.n += 1
        return f"{self.cid}-{p}{self.n}"           # ids stay unique once the compositions share one page

    def clip(self, a, b, inner, z=10, cls="ly", style="", track=None):
        kid = self.uid("k")
        if track is None:          # consecutive pieces alternate between two lanes so a crossfade never shares one
            self.lane = 1 - self.lane
            track = 1 + self.lane
        a, b = self.rel(a), self.rel(b)
        self.els.append(f'<div id="{kid}" class="clip {cls}" data-start="{r4(a)}" data-duration="{r4(max(FR, b - a))}" '
                        f'data-track-index="{track}" style="z-index:{z};{style}">{inner}</div>')
        return kid

    def html(self):
        js = "\n  ".join(self.js)
        return f"""<template>
<style>
{FONTS}
{CSS}
{self.css}
</style>
<div id="root" data-composition-id="{self.cid}" data-width="1920" data-height="1080" data-duration="{r4(self.dur)}">
{chr(10).join(self.els)}
</div>
<script>
(function(){{
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  tl.set({{}}, {{}}, {r4(self.dur)});
  {js}
  window.__timelines["{self.cid}"] = tl;
}})();
</script>
</template>
"""

    def write(self):
        os.makedirs(f"{ROOT}/compositions", exist_ok=True)
        with open(f"{ROOT}/compositions/{self.cid}.html", "w") as f:
            f.write(self.html())


# ------------------------------------------------------------------------------------------------------ entrances
def soft_in(c, wid, t, d=0.16, blur=8, rest=None, bloom=False):
    """r1 / r2 / the Fink edit: a word in from a soft blur in its place (a key word also blooms and settles)"""
    if bloom:
        c.js.append(f'tl.fromTo("#{wid}",{{opacity:0,filter:"blur({blur + 4}px)",textShadow:"{BLOOM}"}},'
                    f'{{opacity:1,filter:"blur(0px)",textShadow:"{rest}",duration:{r4(d + 0.12)},ease:"power2.out"}},{c.at(t)});')
    else:
        c.js.append(f'tl.fromTo("#{wid}",{{opacity:0,filter:"blur({blur}px)"}},{{opacity:1,filter:"blur(0px)",'
                    f'duration:{r4(d)},ease:"power2.out"}},{c.at(t)});')


def mm_in(c, wid, t):
    """ref_mm: the word is there dim and soft on its first frame and white two or three reel frames later"""
    c.js.append(f'tl.fromTo("#{wid}",{{opacity:0,filter:"blur(4px)"}},{{opacity:1,filter:"blur(0px)",duration:0.18,'
                f'ease:"power4.out"}},{c.at(t)});')


def rise_in(c, wid, t, size):
    """ref_mm's "WHO / DO YOU / GO TO?": the line rises out of its own mask, blurred, and settles"""
    c.js.append(f'tl.fromTo("#{wid}",{{opacity:0,y:{0.85 * size:.1f},filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",'
                f'duration:0.30,ease:"power3.out"}},{c.at(t)});')


def dario_in(c, wid, t, rest):
    """the name-mosaic preset's entrance: blurred and blooming at 1.04, sharp and at rest four frames later"""
    c.js.append(f'tl.set("#{wid}",{{opacity:1,scale:1.04,filter:"blur(14px)",textShadow:"{BLOOM}"}},{c.at(t)});')
    c.js.append(f'tl.set("#{wid}",{{scale:1.015,filter:"blur(5px)",textShadow:"{SOFT}"}},{c.at(t + FR)});')
    c.js.append(f'tl.set("#{wid}",{{scale:1.005,filter:"blur(2.5px)"}},{c.at(t + 3 * FR)});')
    c.js.append(f'tl.set("#{wid}",{{scale:1,filter:"blur(0px)",textShadow:"{rest}"}},{c.at(t + 4 * FR)});')


def cut_in(c, wid, t):
    c.js.append(f'tl.set("#{wid}",{{opacity:1}},{c.at(t)});')


def out(c, bid, b, d=0.14, blur=5):
    """a block leaves as a soft fade, finishing at b"""
    c.js.append(f'tl.to("#{bid}",{{opacity:0,filter:"blur({blur}px)",duration:{r4(d)},ease:"power1.in"}},{c.at(b - d)});')


def span(c, text, cls="w", style=""):
    wid = c.uid("w")
    st = f' style="{style}"' if style else ""
    body = esc(text).replace("-", '<span class="hy">-</span>')           # the serif's hyphen sits wide
    return wid, f'<span id="{wid}" class="{cls}"{st}>{body}</span>'


def place(cls, x=None, y=540):
    """the row style for a centred / left / right block whose middle sits at y"""
    st = f"top:{y}px;"
    if cls == "l":
        st += f"padding-left:{x}px;"
    elif cls == "r":
        st += f"padding-right:{1920 - x}px;"
    return st


# ------------------------------------------------------------------------------------------------------ devices
def mm_lines(c, lines, a, b, x=160, y=872, size=52, pitch=1.12, align="l", font="caps", glow=GLOW_CAPS, glass=(),
             z=40, fade=0.16):
    """ref_mm: [[(text, t)]] laid out whole (left at x, or centred), each word in dim then white on its onset"""
    bid = c.uid("b")
    rows = []
    for ln in lines:
        spans = []
        for text, t in ln:
            g = norm(text) in glass
            wid, h = span(c, text, "w glass" if g else "w", f"text-shadow:{GLASS}" if g else "")
            spans.append(h)
            mm_in(c, wid, t)
        rows.append(f'<div class="ln">{" ".join(spans)}</div>')
    c.clip(a, b, f'<div id="{bid}" class="blk {font}" style="font-size:{size}px;line-height:{pitch};text-shadow:{glow};'
                 f'text-align:{"left" if align == "l" else "center"};">{"".join(rows)}</div>',
           z=z, cls=f"row {align}", style=place(align, x, y))
    out(c, bid, b, fade)


def rise_lines(c, lines, a, b, x=200, y=720, size=106, pitch=1.12, z=40):
    """ref_mm: big caps, each line (all its words at once) rising out of its mask on its first word"""
    bid = c.uid("b")
    rows = []
    for ln in lines:
        wid, h = span(c, " ".join(t for t, _ in ln))
        rows.append(f'<div class="ln mask">{h}</div>')
        rise_in(c, wid, ln[0][1], size)
    c.clip(a, b, f'<div id="{bid}" class="blk caps" style="font-size:{size}px;line-height:{pitch};text-shadow:{GLOW_CAPS};">'
                 f'{"".join(rows)}</div>', z=z, cls="row l", style=place("l", x, y))
    out(c, bid, b, 0.14)


def phrase(c, words, b, y=860, kind="ser", size=72, key=124, align="c", x=None, z=30, fade=0.14, lh=1.0):
    """r1 / r2 / ref_edit: the phrase laid out whole, each word in from a soft blur on its onset; key words bigger.
    words: [(text, onset, key?)]; kind ser | ita | hv; a "/" word breaks the line"""
    bid = c.uid("b")
    lines, cur = [], []
    for text, t, k in words:
        if text == "/":
            lines.append(cur)
            cur = []
            continue
        cur.append((text, t, k))
    lines.append(cur)
    rows = []
    for ln in lines:
        spans = []
        for text, t, k in ln:
            rest = GLOW_KEY if k else GLOW
            st = f"font-size:{key}px;text-shadow:{rest};" if k else ""
            wid, h = span(c, text, "w", st)
            spans.append(h)
            soft_in(c, wid, t, d=0.18 if k else 0.16, rest=rest, bloom=k)
        rows.append(f'<div class="ln">{" ".join(spans)}</div>')
    font = {"ser": "ser", "ita": "ser ita", "hv": "hv"}[kind]
    a = min(t for ln in lines for _, t, _ in ln)
    c.clip(a, b, f'<div id="{bid}" class="blk {font}" style="font-size:{size}px;line-height:{lh};text-shadow:{GLOW};'
                 f'text-align:{"center" if align == "c" else ("left" if align == "l" else "right")};">{"".join(rows)}</div>',
           z=z, cls=f"row {align}", style=place(align, x, y))
    out(c, bid, b, fade)
    return bid


def aside(c, words, b, side, size=60, z=30):
    """ref_ae (Metro Media House): a few small lowercase words beside him at mid-height (L / R) or low in the
    middle (C), each word in from a soft blur on its onset"""
    x, y, align = {"L": (220, 560, "l"), "R": (1700, 560, "r"), "C": (None, 952, "c")}[side]
    words = [(w.lower() if w != "I" else w, t, False) for w, t, _ in words]
    return phrase(c, words, b, y=y, kind="ser", size=size, align=align, x=x, z=z, fade=0.12)


# ------------------------------------------------------------------------------------------------------ captions
def cold_open(c):
    """the cold open (0 - 24.31): ref_mm. Buffett's words small at the lower left, building word by word (both
    versions; the user approved these caps over his clips)"""
    cold = Words("cold")

    def mm(text, b, **kw):
        ws = [(w, t) for w, t, _ in cold.take(text)]
        mm_lines(c, [ws], ws[0][1], b, **kw)

    mm("The best thing you can do", 2.72)
    mm("is to be exceptionally good at something", 5.12)
    mm("So the best investment by far", 8.16)
    mm("is anything that develops yourself", 11.20)
    # the student's question: someone else's words, small centred caps at the bottom, like subtitles
    sub = dict(align="c", y=958, size=44, fade=0.12)
    mm("we all consider you to be", 13.16, **sub)
    mm("the financial", 14.16, **sub)                                      # two short lines: clear of the white shirts
    mm("business experts", 15.36, **sub)
    mm("and we look to you", 16.21, **sub)
    mm("and follow your lead", 17.62, **sub)
    # the punchlines, big at the left: the question rises line by line over the student ...
    q = [(w, a) for w, a, _ in cold.take("who do you go to?")]
    rise_lines(c, [[q[0]], [q[1], q[2]], [q[3], q[4]]], q[0][1], 18.74, y=716)
    # ... the answer builds word by word over his single, "MIRROR" see-through
    w = [(t, a) for t, a, _ in cold.take("Well usually I look in the mirror")]
    mm_lines(c, [w[:2], w[2:]], w[0][1], 21.78, x=166, y=822, size=106, pitch=1.12, glass=("mirror",), fade=0.18)
    # "Testing. One million, two million." at the lectern, small at the lower left again
    mm("Testing One million two million", 24.27)
    cold.done()


def favs_caps(c):
    """the song question and his answer over his clip (78.30 - 83.93): ref_mm's caps, as in the cold open"""
    fav = Words("favs")
    ws = [(t, a) for t, a, _ in fav.take("What is your favorite all-time song?")]
    mm_lines(c, [ws], ws[0][1], 81.00, align="c", y=958, size=44, fade=0.12)
    ws = [(t, a) for t, a, _ in fav.take("It's undoubtedly it's My Way")]
    mm_lines(c, [ws[:2], ws[2:]], ws[0][1], 83.93, x=166, y=800, size=96, pitch=1.12, glass=("my", "way"), fade=0.16)
    fav.done()


def captions():
    c = Comp("captions")
    cold_open(c)

    # ---- the voiceover: r1 / r2 / ref_edit, a phrase at a time in the negative space
    vo = Words("vo")
    P = lambda text, b, **kw: phrase(c, vo.take(text), b, **kw)   # noqa: E731
    vo.skip("Warren Buffett was the greatest investor of all time")       # titles: the name mosaic
    vo.skip("The Oracle of")                                              # the newspaper's own words say it
    P("*Omaha", 30.33, y=540, key=210)                                     # over the city from the air
    P("A man worth around", 33.42, y=842, size=58)                        # under the counter ($150 billion)
    vo.skip("$150 billion")
    P("who still counted his *change", 34.79)
    P("at a *McDonald's drive-thru", 36.29, kind="hv", size=62, key=92)
    P("with a *cherry *coke in one hand", 37.86)
    P("and a *$20 flip phone", 39.21, key=140, align="r", x=1760, y=820)   # over the dark green, off his face
    P("in the other", 40.24, align="r", x=1760, y=820)

    # ---- the job clip (40.40 - 57.03): ref_ae, his words beside him, a few at a time
    job = Words("job")
    A = lambda text, b, side: aside(c, job.take(text), b, side)          # noqa: E731
    A("The world", 41.34, "R")
    A("is a great movie", 41.99, "R")
    A("to watch", 42.73, "R")
    A("but you don't want", 43.64, "C")
    A("to sleepwalk", 44.27, "C")
    A("through life", 45.07, "C")
    A("The important thing", 45.66, "C")
    A("to do", 46.42, "C")
    A("is to look for", 46.94, "R")
    A("the job", 47.33, "R")
    A("you would take", 47.92, "R")
    A("if you didn't need", 48.67, "C")                                  # the Kiewit window is bright on the right
    A("a job", 49.50, "C")
    A("And life", 50.39, "L")
    A("is wonderful", 50.89, "L")
    A("then", 51.17, "L")
    A("I mean you know", 51.73, "C")
    A("you", 52.28, "C")
    A("you jump", 52.67, "R")
    A("out of bed", 53.02, "R")
    A("in the morning", 53.71, "R")
    A("because you're really", 54.36, "L")
    A("looking forward", 55.40, "L")
    job.done()

    P("The same man took", 58.02, kind="hv", size=66)
    vo.skip("Berkshire Hathaway")                                         # the sign on the mill says it
    P("a failing *textile *mill", 60.84, y=540)
    P("and turned it into", 61.62)
    P("a *trillion-dollar *empire", 63.15)
    P("with his longtime *partner", 64.42)
    charlie(c)                                                            # Buffett calling him, four beats
    vo.skip("Charlie Munger")                                             # titles: his name beside him
    P("A *$10,000 investment", 70.86, y=540, key=140)
    P("in Berkshire in *1965", 72.90, y=540, key=140)
    P("grew into a stake worth over", 76.04, y=842, size=58)              # under the counter ($600 million)
    vo.skip("$600 million")
    P("over the next *60 years", 77.96, key=130)

    # ---- the song (78.30 - 88.37)
    favs_caps(c)
    lyric(c,[("I", 84.10), ("did", 84.83), ("it", 85.08), ("my", 86.15), ("way", 86.88)], 88.32)

    P("Through all of it", 89.38)
    P("he never *changed", 90.74)
    P("He lived in the same *house", 91.88)
    P("he bought in *1958", 93.44, key=150)
    P("for *$31,500", 96.02, y=540, key=170)
    P("He drove himself to work", 97.33, kind="hv", size=66)
    P("and wrote his own *letters", 98.44)
    P("to shareholders", 99.70)
    P("Same *Cadillac", 100.86, kind="hv", size=66, key=96)
    P("same *cherry *coke", 101.80, kind="hv", size=66, key=96)
    P("for *decades", 102.96, y=900)
    P("And in the end", 103.84)
    P("he pledged more than", 105.74, y=842, size=58)                    # under the counter (99%)
    vo.skip("99%")
    P("of his fortune to *charity", 107.46)
    P("In the last of his *letters", 108.72)
    P("he wrote this", 109.82)
    vo.skip("Kindness is costless but also priceless")                    # titles: the quote
    P("He taught the world how to *invest", 115.52)
    P("but more than that", 116.64)
    P("he taught us how to *live", 117.98, key=140)
    vo.done()

    # ---- the end: My Way's last lines
    lyric(c, [("I", 118.11), ("faced", 118.60), ("it", 119.08), ("all", 119.33)], 121.24)
    lyric(c, [("and", 121.31), ("I", 121.77), ("stood", 122.03), ("tall", 122.53)], 124.72)
    lyric(c, [("and", 124.78), ("did", 124.97), ("it", 125.25), ("my", 125.48), ("way", 128.58)], 130.40)
    c.write()
    return c


def lyric(c, words, b, y=900, size=104):
    """My Way's line: italic serif, laid out whole and centred low, each sung word in from a soft blur"""
    phrase(c, [(w, t, False) for w, t in words], b, y=y, kind="ita", size=size, fade=0.24)


def charlie(c):
    """the four "Charlie"s, one per beat, adding up on one line at the lower left (ref_mm's build)"""
    t0s = [E.beat(44 + i) + (w - a) for i, (a, _, w) in enumerate(E.CHARLIE_SHOTS)]
    mm_lines(c, [[("Charlie", t) for t in t0s]], t0s[0], 67.95, fade=0.14)


# ------------------------------------------------------------------------------------------------------ titles
def titles():
    c = Comp("titles")
    t = [a for (_, a, _, k) in E.film_words() if k == "vo"]
    # the name mosaic (preset name-mosaic): "Warren Buffett" in the serif at 230 px on y 545 with the preset's
    # entrance; the title replaces it on "was", the Heros line cut in word by word, "of all time" in the serif as the
    # tiles flip
    w_warren, w_buffett, w_was = t[0], t[1], t[2]
    ids = []
    spans = []
    for text in ("Warren", "Buffett"):
        wid, h = span(c, text, "w", f"text-shadow:{GLOW_KEY};transform-origin:50% 60%;margin:0 0.1em;")
        ids.append(wid)
        spans.append(h)
    c.clip(w_warren - 2 * FR, w_was - FR, f'<div class="blk ser" style="font-size:230px;letter-spacing:-0.02em;">{"".join(spans)}</div>',
           z=30, cls="row c", style=place("c", None, 545))
    dario_in(c, ids[0], w_warren, GLOW_KEY)
    dario_in(c, ids[1], w_buffett, GLOW_KEY)
    bid = c.uid("b")
    spans = []
    for i, text in enumerate(("was", "the", "greatest", "investor")):
        wid, h = span(c, text)
        spans.append(h)
        cut_in(c, wid, t[2 + i])
    c.clip(w_was, 28.24, f'<div id="{bid}" class="blk hv" style="font-size:100px;letter-spacing:-0.035em;text-shadow:'
                         f'{GLOW_CAPS};">{" ".join(spans)}</div>', z=30, cls="row c", style=place("c", None, 470))
    out(c, bid, 28.24, 0.14)
    bid = c.uid("b")
    spans = []
    for i, text in enumerate(("of", "all", "time")):
        wid, h = span(c, text, "w", f"text-shadow:{GLOW_KEY};transform-origin:50% 60%;")
        spans.append(h)
        dario_in(c, wid, t[6 + i], GLOW_KEY)
    c.clip(t[6] - FR, 28.24, f'<div id="{bid}" class="blk ser" style="font-size:176px;">{" ".join(spans)}</div>',
           z=30, cls="row c", style=place("c", None, 618))
    out(c, bid, 28.24, 0.14)

    # Munger's name beside his head (ref_mm's "CHARLIE MUNGER" label) on "Charlie Munger"
    i_ch = next(i for i, (w, a, _, k) in enumerate(w for w in E.film_words() if w[3] == "vo") if w.startswith("Charlie"))
    t_ch, t_mu = t[i_ch], t[i_ch + 1]
    bid = c.uid("b")
    w1, h1 = span(c, "Charlie")
    w2, h2 = span(c, "Munger")
    w3, h3 = span(c, "Vice Chairman  ·  Berkshire Hathaway")
    c.clip(t_ch - 0.05, 69.32, f'<div id="{bid}" style="position:absolute;left:1190px;top:250px;">'
                              f'<div class="caps" style="font-size:46px;text-shadow:{GLOW_CAPS};">{h1} {h2}</div>'
                              f'<div style="font-family:Heros,sans-serif;font-weight:400;font-size:19px;letter-spacing:0.3em;'
                              f'text-transform:uppercase;color:#F3F1EC;margin-top:16px;text-shadow:{GLOW_SMALL};">{h3}</div></div>',
           z=30)
    mm_in(c, w1, t_ch)
    mm_in(c, w2, t_mu)
    soft_in(c, w3, t_mu + 0.30, d=0.30, blur=4)
    out(c, bid, 69.32, 0.14)

    # the quote, the end of his last letter: italic serif, two lines, each word in on its onset
    i_k = next(i for i, (w, a, _, k) in enumerate(w for w in E.film_words() if w[3] == "vo") if "Kindness" in w)
    q = t[i_k:i_k + 6]
    words = [("“Kindness", q[0], False), ("is", q[1], False), ("costless", q[2], False), ("/", 0, False),
             ("but", q[3], False), ("also", q[4], False), ("priceless”", q[5], False)]
    phrase(c, words, 113.44, y=520, kind="ita", size=118, lh=1.16, fade=0.22)

    # the end card over the lone tree, then the fade to black
    a = 131.00
    bid = c.uid("b")
    w1, h1 = span(c, "Warren Buffett", "w", f"text-shadow:{GLOW_KEY};")
    w2, h2 = span(c, "1930 – 2026")
    c.clip(a, 138.5, f'<div id="{bid}" style="position:absolute;left:0;right:0;top:0;bottom:0;">'
                     f'<div class="row c" style="top:352px;"><div class="blk ser" style="font-size:150px;">{h1}</div></div>'
                     f'<div class="row c" style="top:474px;"><div class="blk hv" style="font-size:30px;letter-spacing:0.36em;'
                     f'text-shadow:{GLOW_SMALL};padding-left:0.36em;">{h2}</div></div></div>', z=30)
    c.js.append(f'tl.fromTo("#{w1}",{{opacity:0,filter:"blur(16px)",textShadow:"{BLOOM}"}},{{opacity:1,filter:"blur(0px)",'
                f'textShadow:"{GLOW_KEY}",duration:1.2,ease:"power2.out"}},{c.at(a)});')
    c.js.append(f'tl.fromTo("#{w2}",{{opacity:0,filter:"blur(6px)"}},{{opacity:0.92,filter:"blur(0px)",duration:0.8,'
                f'ease:"power2.out"}},{c.at(a + 0.8)});')
    fb = c.uid("fb")
    c.clip(137.30, 138.5, f'<div id="{fb}" style="position:absolute;inset:0;background:#000;opacity:0;"></div>', z=90)
    c.js.append(f'tl.to("#{fb}",{{opacity:1,duration:1.15,ease:"power1.inOut"}},{c.at(137.30)});')
    c.write()
    return c


# ------------------------------------------------------------------------------------------------------ grain
def grain():
    """one fine grain over the picture and the type (the bake grains the picture; this puts the type in the same
    texture): a 512 px tile stepped to a new place 30 times a second"""
    img = f"{ROOT}/assets/img/grain.png"
    os.makedirs(os.path.dirname(img), exist_ok=True)
    rng = np.random.default_rng(1930)
    n = rng.normal(0.0, 1.0, (512, 512)).astype(np.float32)
    k = np.array([0.25, 0.5, 0.25], np.float32)
    n = np.apply_along_axis(lambda r: np.convolve(np.r_[r[-1], r, r[0]], k, "valid"), 1, n)
    n = np.apply_along_axis(lambda r: np.convolve(np.r_[r[-1], r, r[0]], k, "valid"), 0, n)
    n = (128 + 46 * n / n.std()).clip(0, 255).astype(np.uint8)
    Image.fromarray(n, "L").save(img)
    c = Comp("grain")
    gid = c.uid("g")
    steps = int(round(TOTAL * 30))
    c.clip(0, TOTAL, f'<div id="{gid}" style="position:absolute;inset:0;background-image:url(assets/img/grain.png);'
                     f'background-size:512px 512px;background-position:0px 0px;mix-blend-mode:overlay;opacity:0.13;"></div>',
           z=1, track=1)
    c.js.append(f'tl.to("#{gid}",{{backgroundPosition:"{steps * 211}px {steps * 137}px",duration:{r4(TOTAL)},'
                f'ease:"steps({steps})"}},0);')
    c.write()
    return c


# ------------------------------------------------------------------------------------------------------ root
def index():
    vids = []
    for i, (name, t0, t1, _) in enumerate(E.SCENES):
        a, b = round(t0 * FPS), round(t1 * FPS)
        # Frame-exact clip times: floor to the microsecond, so a clip starts at or just before its first frame
        # and ends exactly where the next one starts. Four-decimal rounding (34.5167 after 34.5166) left a frame
        # in neither clip: a black frame at the seam.
        s_us, e_us = (a * 1_000_000) // FPS, (b * 1_000_000) // FPS
        start, dur = f"{s_us // 1_000_000}.{s_us % 1_000_000:06d}", e_us - s_us
        duration = f"{dur // 1_000_000}.{dur % 1_000_000:06d}"
        vids.append(f'      <video id="v-{name}" class="clip" src="assets/bg/{name}.mp4" data-start="{start}" '
                    f'data-duration="{duration}" data-track-index="1" muted playsinline '
                    f'style="position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover;z-index:1"></video>')
    hosts = []
    for i, (cid, kind) in enumerate((("titles", "graphics"), ("captions", "captions"), ("grain", "graphics"))):
        hosts.append(f'      <div id="h-{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" '
                     f'data-start="0" data-duration="{r4(TOTAL)}" data-track-index="{2 + i}" data-track-kind="{kind}" '
                     f'data-width="1920" data-height="1080" style="position:absolute;inset:0;z-index:{10 + 10 * i}"></div>')
    html = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{r4(TOTAL)}" data-width="1920" data-height="1080">
      <div id="bg" style="position:absolute;inset:0;background:#000"></div>
{chr(10).join(vids)}
{chr(10).join(hosts)}
      <audio id="a-mix" src="assets/audio/mix.wav" data-start="0" data-duration="{r4(TOTAL)}" data-track-index="5" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    with open(f"{ROOT}/index.html", "w") as f:
        f.write(html)


if __name__ == "__main__":
    titles()
    captions()
    grain()
    index()
    print("wrote index.html and compositions/{titles,captions,grain}.html")
