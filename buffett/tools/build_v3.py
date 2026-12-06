#!/usr/bin/env python3
"""Writes version 3 of the Warren Buffett film, both cuts, from tools/edl3.py:

  ../buffett_v3a/   version A: the song question and "I did it my way" straight after the cold open
  ../buffett_v3b/   version B: version 2's order (the song in the middle)

Both read the same baked scenes (assets/bg3/<scene>.mp4, tools/prep.py with BUFFETT_V3=B) and their own mix
(assets/audio/mix_v3a.wav, mix_v3b.wav, tools/prep.py --audio with BUFFETT_V3=A / B).

The type:
  - the voiceover, the job clip and the song's lines: version 2's groups (tools/build_v2.py), re-timed to the new
    edit; "flip phone" and "for decades" moved off his face (notes 11, 24); "He taught the world ..." is gone (26)
  - the cold open and the song question and answer: the Palmer Luckey reel's type (REFERENCES_v3.md, notes 21, 22):
    TeX Gyre Heros Bold 125 px, lowercase, one or two words a line, right-aligned beside him; each word rises 34 px
    out of a 14 px blur on its onset; a group fades in 0.18 s before the next one, or over the last frames before a cut
  - "Charlie": one word at the centre of the frame on each of his calls (notes 18, 19)

    python3 tools/build_v3.py          # both versions;  python3 tools/build_v3.py A   for one
"""
import json
import os
import re
import shutil
import subprocess
import sys

if __name__ == "__main__" and len(sys.argv) < 2:
    for v in "AB":
        subprocess.run([sys.executable, os.path.abspath(__file__), v], check=True)
    sys.exit(0)

V = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("BUFFETT_V3", "B")).upper()
os.environ["BUFFETT_V3"] = V                 # edl.py reads it on import: it must be set before the imports below

import numpy as np  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B  # noqa: E402
import build_v2 as T  # noqa: E402
import edl as E  # noqa: E402

assert E.V3 == V, (E.V3, V)
SRC = B.ROOT                                                    # buffett/: the shared assets
OUT = os.path.abspath(os.path.join(SRC, "..", f"buffett_v3{V.lower()}"))
FPS = E.FPS
FR = 1 / FPS
ST = E.START
A3 = V == "A"                                                   # version A's third round (the user's notes on A r2)
BGDIR = "bg3a" if A3 else "bg3"                                 # A's scenes are baked on their own (less texture)


def at(scene, local):
    """a time on `scene`'s own clock, in this version's film time"""
    return ST[scene] + local


def scene_end(scene):
    return next(b for n, a, b, _ in E.SCENES if n == scene)


def scene_shots(scene):
    return next(s for n, a, b, s in E.SCENES if n == scene)


def scene_cuts(scene):
    """the scene's shot boundaries in film time, its end included"""
    return sorted({s["t0"] for s in scene_shots(scene)} | {scene_end(scene)})


# ------------------------------------------------------------------------------------------------------ the picture
def frames(name):
    """v3's baked background, 192 x 108 grey (build_v2's colour choice reads it)"""
    if name not in T._FRAMES:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{SRC}/assets/{BGDIR}/{name}.mp4", "-vf",
                            "scale=192:108:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True)
        T._FRAMES[name] = np.frombuffer(r.stdout, np.uint8).reshape(-1, 108, 192) if r.returncode == 0 and r.stdout else None
        if T._FRAMES[name] is None:
            print(f"  !! no baked background for {name}: its groups default to white type")
    return T._FRAMES[name]


T.frames = frames


# ------------------------------------------------------------------------------------------------------ Palmer type
PAL_SIZE, PAL_PITCH = 125, 101
PAL_RIGHT, PAL_LEFT = 1685, 235           # the block's right edge beside a speaker on the left (or its left edge)
PAL_Y = 385                               # the block's middle: baselines 285 / 386 / 486 / 587 as the reference
PAL_RISE, PAL_BLUR, PAL_DUR = 34, 14, 0.75
PAL_LEAD = 1 / 24                         # the word starts one reference frame before its onset
PAL_SWAP, PAL_CUT = 0.18, 0.15            # the fade before the next group; the fade into a cut
PAL_INK = {False: ("#E6E3E5", "0 0 18px rgba(255,255,255,0.14)"),   # the reference's grey-white and glow
           True: ("#262123", "0 0 18px rgba(0,0,0,0.10)")}            # over a light picture: version 2's dark ink
PAL_DARK = 0.62           # the picture under the block (70th percentile, 0..1) above which the type goes dark
PAL_CSS = """
.pal{white-space:nowrap;color:%s;text-shadow:%s;}
.pal.pd{color:%s;text-shadow:%s;}
.palx{display:block;transform:scaleX(1.067);}
.pal .pl{display:block;white-space:nowrap;height:101px;line-height:101px;}
.pal .pl,.pw{font-family:"Heros",sans-serif;font-weight:700;font-size:125px;letter-spacing:-0.07em;}
.pw{display:inline-block;opacity:0;}
""" % (PAL_INK[False] + PAL_INK[True])
# the reference's settle, measured frame by frame: 0 -> 0.5 over the reference frame before the onset, then
# 1 - 0.5 e^(-t / 0.15 s); normalised to reach 1 at the end of the 0.75 s tween
PAL_EASE = ("const PAL=(x)=>{const t=x*0.75;const v=t<1/24?12*t:1-0.5*Math.exp(-(t-1/24)/0.15);"
            "return Math.min(1,v/0.995552);};")


_FONT = []


def heros_width(text, size=PAL_SIZE, track=-0.07, sx=1.067):
    """a line's width in the Palmer type, from the font's advances (letter-spacing and the 1.067 stretch included)"""
    if not _FONT:
        f = TTFont(f"{SRC}/assets/fonts/TeXGyre-heros-bold.woff2")
        _FONT[:] = [f.getBestCmap(), f["hmtx"]]
    cmap, hmtx = _FONT
    adv = sum(hmtx[cmap.get(ord(ch), cmap[ord("n")])][0] for ch in text) * size / 1000
    return (adv + track * size * len(text)) * sx


def pal_box(lines, side, y, edge):
    """the block's ink on the frame (x0, x1, y0, y1): cap height above the first baseline to the descenders"""
    w = max(heros_width(t) for t in lines)
    n = len(lines)
    top = y - n * PAL_PITCH / 2
    y0, y1 = top + 101.6 - 90, top + (n - 1) * PAL_PITCH + 101.6 + 25
    xs = {"r": (edge - w, edge), "l": (edge, edge + w), "c": (edge - w / 2, edge + w / 2)}[side]
    return xs + (y0, y1)


def colour_runs(a, b, bx, thr, min_frames=6):
    """light or dark type over [a, b] for the box bx, frame by frame from the baked picture (the clip's own cuts
    included): [(t, dark)], one entry per run; runs under min_frames go to their longer neighbour"""
    name, s0 = next((n, s) for n, s, e, _ in E.SCENES if s <= a + 1e-6 < e)
    fr = T.frames(name)
    if fr is None:
        return [(a, False)]
    x0, x1, y0, y1 = (min(191, max(0, int(v / 10))) for v in bx)
    i0, i1 = round((a - s0) * FPS), min(len(fr), round((b - s0) * FPS))
    segs = []
    for i in range(i0, max(i0 + 1, i1)):
        px = fr[min(i, len(fr) - 1), y0:max(y0 + 1, y1), x0:max(x0 + 1, x1)].astype(np.float32) / 255
        f = float(np.percentile(px, 70)) > thr
        if segs and segs[-1][2] == f:
            segs[-1][1] = i + 1
        else:
            segs.append([i, i + 1, f])
    while len(segs) > 1:
        j = min(range(len(segs)), key=lambda k: segs[k][1] - segs[k][0])
        if segs[j][1] - segs[j][0] >= min_frames:
            break
        if j == 0 or (j < len(segs) - 1 and segs[j + 1][1] - segs[j + 1][0] > segs[j - 1][1] - segs[j - 1][0]):
            segs[j + 1][0] = segs[j][0]
        else:
            segs[j - 1][1] = segs[j][1]
        del segs[j]
        k = 0
        while k + 1 < len(segs):
            if segs[k][2] == segs[k + 1][2]:
                segs[k][1] = segs[k + 1][1]
                del segs[k + 1]
            else:
                k += 1
    return [(a if j == 0 else s0 + s / FPS, f) for j, (s, e, f) in enumerate(segs)]


def palmer(c, said, scene, spec, last_end=None):
    """the Palmer Luckey reel's groups over one scene. spec: [(text, side, y[, edge])], text in lines split by ' / ',
    the words taken from `said` in order (commas and full stops dropped); side 'r' (right-aligned at PAL_RIGHT, or at
    `edge`), 'l' (left-aligned at PAL_LEFT or `edge`) or 'c' (centred on the frame, or on `edge`). The type is the
    reference's grey-white, or dark over a light picture, switching where the picture under it does. The last group
    runs to the scene's end, or to `last_end` (into a cut there)"""
    groups = []
    for text, side, y, *edge in spec:
        lines = [[(w.rstrip(".,"),) + said.take(w) for w in ln.split()] for ln in text.split(" / ")]
        groups.append(dict(lines=lines, side=side, y=y,
                           edge=edge[0] if edge else {"r": PAL_RIGHT, "l": PAL_LEFT, "c": 960}[side]))
    cuts = scene_cuts(scene)
    prev_end = ST[scene]
    for k, g in enumerate(groups):
        ws = [w for ln in g["lines"] for w in ln]
        first, last = ws[0][1], max(w[2] for w in ws)
        nxt = groups[k + 1]["lines"][0][0][1] if k + 1 < len(groups) else None
        if nxt is None:
            b, into_cut = (scene_end(scene) if last_end is None else last_end), True
        else:
            cs = [t for t in cuts if last <= t <= nxt]
            b, into_cut = (cs[-1], True) if cs else (nxt, False)
        a = max(first - PAL_LEAD, prev_end)
        bid = c.uid("b")
        rows = []
        for ln in g["lines"]:
            spans = []
            for w, t, _ in ln:
                wid = c.uid("w")
                spans.append(f'<span id="{wid}" class="pw">{B.esc(w)}</span>')
                t0 = max(t - PAL_LEAD, a)
                c.js.append(f'tl.fromTo("#{wid}",{{opacity:0,y:{PAL_RISE},filter:"blur({PAL_BLUR}px)"}},{{opacity:1,y:0,'
                            f'filter:"blur(0px)",duration:{PAL_DUR},ease:PAL}},{c.at(t0)});')
            rows.append(f'<div class="pl">{" ".join(spans)}</div>')
        side = g["side"]
        g["box"] = pal_box([" ".join(w for w, *_ in ln) for ln in g["lines"]], side, g["y"], g["edge"])
        runs = colour_runs(a, b, g["box"], PAL_DARK)
        align, origin = {"r": ("right", "100%"), "l": ("left", "0%"), "c": ("center", "50%")}[side]
        inner = (f'<div id="{bid}" class="pal{" pd" if runs[0][1] else ""}"><div class="palx" style="text-align:'
                 f'{align};transform-origin:{origin} 50%;">{"".join(rows)}</div></div>')
        c.clip(a, b, inner, z=40, cls=f'row {side}', style=B.place(side, g["edge"], g["y"]))
        for t, dk in runs[1:]:
            c.js.append(f'tl.set("#{bid}",{{color:"{PAL_INK[dk][0]}",textShadow:"{PAL_INK[dk][1]}"}},{c.at(t)});')
        g["runs"] = runs
        if into_cut:          # the reference's last frames before a cut: a linear fade that the cut ends
            c.js.append(f'tl.to("#{bid}",{{opacity:0.3,duration:{PAL_CUT},ease:"none"}},{c.at(b - PAL_CUT)});')
        else:                 # a plain fade, gone as the next group's first word lands
            c.js.append(f'tl.to("#{bid}",{{opacity:0,duration:{PAL_SWAP},ease:"sine.inOut"}},{c.at(b - PAL_SWAP)});')
        g["a"], g["b"], g["cut"] = a, b, into_cut
        prev_end = b
    return groups


COLD = [  # "The best thing you can do is to be exceptionally good at something. So the best investment, by far, is
          # anything that develops yourself." A group a shot or two: the cuts move his face across the frame, and
          # each group sits beside it (checked with tools/facecheck_v3.py)
    ("The best / thing you / can do", "l", 760),          # the office's desk, then beside him at the microphone
    ("is to be", "r", PAL_Y, 1500),                       # his face on the left: on the grey wall, short of the window
    ("exceptionally", "r", PAL_Y),                        # the close-up fills the left
    ("good at / something.", "r", 760),                   # under his chin line, on his shoulder
    ("So the / best / investment,", "r", 300, 1760),      # beside his head at the microphone
    ("by far,", "r", PAL_Y),                              # the house: no face
    ("is anything", "r", 760),                            # his face on the left
    ("that / develops", "l", PAL_Y),                      # his face on the right
    ("yourself.", "r", 760),                              # he reads, tilted down: on his dark shoulder, off his chin
]
FAVS = [  # "What is your favorite all-time song?" "It's undoubtedly, it's My Way."
    ("What is / your / favorite / all-time / song?", "l", 640, 200),  # beside his ear and jaw: higher up, his head
                                                          # leans left onto "is" and "favorite" (x 610 by 58.75 in B)
    ("It's / undoubtedly,", "l", 660),                    # left of Buffett's close-up
    ("it's / My Way.", "l", 660),
]
FAVS_A = [FAVS[0], FAVS[2]]      # A (note 4 on A r2): "it's undoubtedly" is cut, straight to "it's My Way"
# A (the user's request on A r2): the cold open starts on Buffett beside Munger, the two heads at the frame's sides, so
# its first group splits at the cut into the close-up: "The best / thing" on the curtain between them, then "you / can
# do" beside him at the microphone as before
COLD_A = [("The best / thing", "c", 360, 910), ("you / can do", "l", 760)] + COLD[1:]
CHARLIE_A = [            # A (notes 14-16 on A r2): his calls in the cold open's type, centred, one or two a group,
    ("Charlie", "c", 540),          # the last one placed like the others; the silences between them are cut
    ("Charlie / Charlie", "c", 540),
    ("Charlie / Charlie", "c", 540),
]


# ------------------------------------------------------------------------------------------------------ Charlie
CHARLIE_CALLS = (0.15, 1.08, 1.90, 2.55, 3.47)     # his five calls on c_charlie's clock (the clip at its own pace, from 2.000)
CHARLIE_CUT = 4.0833                                # the cut to Munger (the clip's own cut at 6.100)
CHARLIE_Y = 540
CHARLIE_Y_LAST = 860      # the last call, as the squares open on Munger's close-up: under his face
CAPS_INK = {False: ("#F3F1EC", B.GLOW_CAPS), True: ("#2B2622", "none")}


def charlie_calls(c, y=CHARLIE_Y, size=112):
    """note 18: "Charlie" at the centre on each call, the next call replacing it (the Rubin reel's one caption system);
    dark over the clip's white-walled shot"""
    for i, t in enumerate(CHARLIE_CALLS):
        a = at("c_charlie", t)
        b = at("c_charlie", CHARLIE_CALLS[i + 1] if i + 1 < len(CHARLIE_CALLS) else CHARLIE_CUT)
        y = CHARLIE_Y_LAST if i == len(CHARLIE_CALLS) - 1 else y
        bid, wid = c.uid("b"), c.uid("w")
        runs = colour_runs(a, b, (670, 1250, y - 50, y + 50), T.DARK)
        ink, halo = CAPS_INK[runs[0][1]]
        c.clip(a, b, f'<div id="{bid}" class="blk caps" style="font-size:{size}px;color:{ink};text-shadow:{halo};">'
                     f'<span id="{wid}" class="w">Charlie</span></div>', z=40, cls="row c", style=B.place("c", None, y))
        B.mm_in(c, wid, a)
        for tt, dk in runs[1:]:
            c.js.append(f'tl.set("#{bid}",{{color:"{CAPS_INK[dk][0]}",textShadow:"{CAPS_INK[dk][1]}"}},{c.at(tt)});')


# ------------------------------------------------------------------------------------------------------ groups
_box = T.box


def box(g):
    """build_v2's box for a group, moved with the group off the frame's centre line"""
    x0, x1, y0, y1 = _box(g)
    dx = g.get("x", 960) - 960
    return x0 + dx, x1 + dx, y0, y1


T.box = box


# version A, third round (the user's request on A r2, the Rick Rubin reel's two kinds of caption): the groups keep
# version 2's Heros words, which come in plainly, while the serif words come in as the reel's do ("nine Grammys",
# "technical ability"): there on the onset at 0.45 opacity, soft and a little low with a brief glow, settled 0.32 s
# later (measured on the reel with tools3/typefit.py). Kicker lines as its "won • / nine Grammys": a small serif word
# and a dot over the big serif word ("^in • / *1965"). The song's own lines ("I did it my way") stay as they were
RUBIN_IN = dict(opacity=0.45, blur=0.046, low=0.012, glow=1.25, dur=0.32)
CSS_A = """
.tk{font-family:"Termes",serif;font-weight:400;font-style:normal;letter-spacing:0.01em;}
.dot{font-family:"Termes",serif;font-weight:400;font-style:normal;}
"""
if A3:
    T.SIZE.update(tk=58, dot=58)
    T.WIDE.update(tk=0.44, dot=0.40)
    T.PFX["^"] = "tk"
_SERIF_SPAN = re.compile(r'<span id="([^"]+)" class="w (t|ti|tk|dot)" style="font-size:(\d+)px;')
_PLAIN_IN = re.compile(r'tl\.fromTo\("#([^"]+)",\{opacity:0,filter:"blur\(3px\)"\},\{opacity:1,filter:"blur\(0px\)",'
                       r'duration:0\.12,ease:"power2\.out"\},([0-9.]+)\);$')


_SHADOWED = re.compile(r"font-size:(\d+)px;text-shadow:[^;]*;")


def shade(size):
    """white type centred over faces (A: "The world is a great movie", note 6 on A r2): version 2's red / cyan fringe
    and the Dario reel's white glow at full strength whatever the picture under it (the user on the r3 frames: "I want
    white glow on text here"), GLOW_KEY's 14 / 42 / 100 px on 190 px type scaled to each word"""
    f = max(1.2, min(2.6, size * 0.016))
    return (f"{-f:.1f}px 0 0 rgba(255,52,52,0.42),{f:.1f}px 0 0 rgba(0,214,255,0.42),"
            f"0 0 {0.074 * size:.0f}px rgba(255,255,255,0.55),0 0 {0.22 * size:.0f}px rgba(255,255,255,0.26),"
            f"0 0 {0.53 * size:.0f}px rgba(255,255,255,0.11)")


def rubin_in(wid, size, pos, dark):
    """the reel's serif entrance for one word at timeline position pos (white type also glows as it settles)"""
    k = RUBIN_IN
    b0, b1 = ("", "") if dark else (f" brightness({k['glow']})", " brightness(1)")
    return (f'tl.set("#{wid}",{{opacity:{k["opacity"]},y:{k["low"] * size:.1f},filter:"blur({k["blur"] * size:.1f}px)'
            f'{b0}"}},{pos});tl.to("#{wid}",{{opacity:1,y:0,filter:"blur(0px){b1}",duration:{k["dur"]},'
            f'ease:"power2.out"}},{pos});')


class Groups3(T.Groups):
    """version 2's groups, with a group's middle movable off the centre line (x) to keep it off his face; in version A
    the kicker's dot ("•", no spoken word: it comes with the word before it) and the reel's serif entrance"""

    def add(self, said, text, end=None, y=None, s=1.0, dark=None, x=960, shade=False):
        chunks = text.split(" | ")
        for k, chunk in enumerate(chunks):
            lines, prev = [], None
            for ln in T.parse(chunk):
                row = []
                for w, st in ln:
                    if w == "•":
                        row.append((w, "dot") + prev)
                        continue
                    prev = said.take(w)
                    row.append((w, st) + prev)
                lines.append(row)
            self.gs.append(dict(lines=lines, end=end if k == len(chunks) - 1 else None, y=y, s=s, dark=dark, x=x,
                                shade=shade))

    def sung(self, text, times, end=None, y=T.SUNG_Y, s=1.0, dark=None, x=960):
        n = len(self.gs)
        super().sung(text, times, end, y, s, dark)
        for g in self.gs[n:]:
            g["x"] = x

    def draw(self, g):
        n_js = len(self.c.js)
        super().draw(g)
        dx = g.get("x", 960) - 960
        if dx:
            pad = f"padding-left:{2 * dx}px;" if dx > 0 else f"padding-right:{-2 * dx}px;"
            self.c.els[-1] = self.c.els[-1].replace(f'top:{g["y"]}px;', f'top:{g["y"]}px;{pad}', 1)
        if g.get("shade"):
            self.c.els[-1] = _SHADOWED.sub(lambda m: f"font-size:{m.group(1)}px;text-shadow:{shade(int(m.group(1)))};",
                                           self.c.els[-1])
        if A3 and not g.get("plain"):
            serif = {m.group(1): int(m.group(3)) for m in _SERIF_SPAN.finditer(self.c.els[-1])}
            for i in range(n_js, len(self.c.js)):
                m = _PLAIN_IN.match(self.c.js[i])
                if m and m.group(1) in serif:
                    self.c.js[i] = rubin_in(m.group(1), serif[m.group(1)], m.group(2), g["is_dark"])


Y_DECADES = 860       # note 24: "for decades" under the headline (a newspaper now, no face)
WALL_SIZE = 190


def wall_words(c, words, w_at, end):
    """A (note 13 on A r2 and the Rubin reel's "countless others"): the wall's words one at a time at its centre, over
    the cut-out, in the Dario edit's big Instrument Serif glow: "trillion-dollar" four frames after the wall's white
    frame, "empire" in its place on its onset, to the wall's end. words: [(text, onset, end)]"""
    for k, (w, a, _) in enumerate(words):
        t0 = max(a, w_at + 4 * FR) if k == 0 else a
        t1 = words[k + 1][1] if k + 1 < len(words) else end
        wid, sp = B.span(c, w, cls="w ser", style=f"font-size:{WALL_SIZE}px;text-shadow:{B.GLOW_KEY};")
        bid = c.uid("b")
        c.clip(t0, t1, f'<div id="{bid}" class="blk">{sp}</div>', z=45, cls="row c", style=B.place("c", None, 540))
        B.dario_in(c, wid, t0, B.GLOW_KEY)
        if k + 1 == len(words):
            c.js.append(f'tl.to("#{bid}",{{opacity:0,duration:0.08,ease:"power1.in"}},{c.at(t1 - 0.08)});')


def scene_groups(scene, g, vo, job):
    """version 2's groups for one scene, on this version's clock"""
    if scene == "c_name":
        g.add(vo, "@Warren @Buffett", s=1.5, y=905)
        g.add(vo, "was the !greatest | *investor | of all ~time", end=at("c_who", 0), y=905)   # below his chin
    elif scene == "c_oracle":                                # A: the user's clip has its own type
        vo.skip("Warren Buffett was the greatest investor of all time The Oracle of Omaha A man worth around "
                "$150 billion")
    elif scene == "c_who":
        if not A3:                                            # in A these lines are the user's clip's
            g.add(vo, "The *Oracle of", y=130, s=0.85)      # his face fills the frame: above his brows (on his lip)
            g.add(vo, "*Omaha", s=1.4)
            g.add(vo, "A man worth around", end=at("c_who", 5.12), y=730)   # above the counter, which sits in the
                                                                  # lower third under his face (it crossed his eyes)
            vo.skip("$150 billion")
        g.add(vo, "who still !counted | his *change | at a @McDonald's | ~drive-thru | with a / *Cherry *Coke | "
                  "in one ~hand")
        g.add(vo, "and a $20", x=480)                         # note 10's clip: his face right of centre
        g.add(vo, "flip *phone | in the other", end=scene_end("c_who"), x=1540, y=700)   # note 11: beside his profile
    elif scene == "c_job" and A3:
        # the user's notes on A r2: "The world is a great movie" at the centre (6), over its four flash clips; "to
        # watch" on the 2016 interview's dark backdrop, upper right; "but you don't want" a little lower (7); "you
        # would take / if you didn't / need a job" higher (10, 11); "then" beside "wonderful" (12)
        g.add(job, "The ~world | is a great / *movie", y=540, s=1.45, dark=False, shade=True)   # a title: white, big, white glow
        g.add(job, "to !watch", x=1480, y=330)
        g.add(job, "but you don't want", y=300)
        g.add(job, "to !sleepwalk | through ~life | The !important | thing to do | is to look for | the *job")
        g.add(job, "you would !take | if you didn't | !need a *job", end=at("c_job", 9.14), x=1400, y=790)
        g.add(job, "And *life | is !wonderful then", end=scene_end("c_job"), x=1380, y=330)
        job.done()
    elif scene == "c_job":
        g.add(job, "The ~world | is a great / *movie", x=1320, y=860)    # note 13's three clips: his face mid-frame
        g.add(job, "to !watch", x=860, y=450)                # in the car: above and left of his profile
        g.add(job, "but you don't want", y=230)              # on the dark car roof: the centre line crosses his glasses and the sky
        g.add(job, "to !sleepwalk | through ~life | The !important | thing to do | is to look for | the *job")
        g.add(job, "you would !take | if you didn't | !need a *job", end=at("c_job", 9.14), x=1400, y=900)   # on the
                                                                  # dark door and dash, right of his profile
        g.add(job, "And *life | is !wonderful / then", end=scene_end("c_job"), x=1440, y=330)   # the laughing close-up
                                                                                            # fills the left
        job.done()
    elif scene == "c_mill":
        g.add(vo, "The same *man took", end=at("c_mill", 1.07))
        vo.skip("Berkshire Hathaway")                         # the sign on the mill says it
        g.add(vo, "a !failing | *textile *mill")
        if A3:                # the wall's words are wall_words(): "trillion-dollar", then "empire", at its centre
            wall = next(s for s in scene_shots("c_mill") if s.get("wall"))
            g.add(vo, "and turned it into", y=760, end=wall["wall_at"])
            vo.skip("a")
            words = [("trillion-dollar",) + vo.take("trillion-dollar"), ("empire",) + vo.take("empire")]
            wall_words(g.c, words, wall["wall_at"], wall["t1"])
        else:
            g.add(vo, "and turned it into", y=760)           # over his dark back (at y 200 the ceiling light washed it)
            g.add(vo, "a !trillion-dollar | *empire", y=230, s=0.88)  # note 16's wall: the night-airport tile
        g.add(vo, "with his longtime | ~partner", end=scene_end("c_mill"))
    elif scene == "c_charlie":
        if A3:                # notes 17, 18 on A r2: at the bottom, in the centre, a little bigger
            g.add(vo, "@Charlie @Munger", end=scene_end("c_charlie"), y=940, s=1.2)
        else:
            g.add(vo, "@Charlie @Munger", end=scene_end("c_charlie"), y=950, x=1400)   # a name super off his close-up
    elif scene == "c_stake" and A3:   # the Rubin reel's kicker ("won • / nine Grammys")
        g.add(vo, "A $10,000 | ~investment | in @Berkshire | ^in • / *1965", end=at("c_stake", 3.56))
        g.add(vo, "grew into a stake | worth over", end=at("c_stake", 6.63), y=730)
        vo.skip("$600 million")
        g.add(vo, "over the next | *60 ~years", end=scene_end("c_stake"))
    elif scene == "c_stake":
        g.add(vo, "A $10,000 | ~investment | in @Berkshire | in *1965", end=at("c_stake", 3.56))
        g.add(vo, "grew into a stake | worth over", end=at("c_stake", 6.63), y=730)   # above the counter, off his face
        vo.skip("$600 million")
        g.add(vo, "over the next | *60 ~years", end=scene_end("c_stake"))
    elif scene == "c_myway":
        m = ST["c_myway"]                                     # "I" is song 99.22, placed at c_myway + 0.03
        g.sung("~I ~did ~it", (m + 0.03, m + 0.76, m + 1.01))
        g.sung("~my ~way", (m + 2.08, m + 2.81), end=m + 4.25)
        for x in g.gs[-2:]:
            x["plain"] = True                                 # A: the song question's answer keeps its type
    elif scene == "c_same":
        g.add(vo, "Through all of it", x=1560, y=800)           # off his face, over the dark shade on the right
        g.add(vo, "he never / !changed", x=1600, y=700)      # on the dark backdrop right of his head (it crossed his mouth)
        g.add(vo, f"He lived | in the same *house | he !bought | {'^in • / ' if A3 else 'in '}*1958 | for $31,500 | "
                  "He !drove | himself to *work | and wrote his own | ~letters | to *shareholders | Same @Cadillac")
        g.add(vo, "same / *Cherry *Coke", y=860)              # under the can, off his face
        g.add(vo, "for ~decades", x=420, y=540)   # the blue wall left of him (2025)
        g.add(vo, "And in the end", end=scene_end("c_same"))
    elif scene == "c_give":
        g.add(vo, "he !pledged | more than", end=at("c_give", 1.88), y=730)   # above the counter (99%), under the faces
        vo.skip("99%")
        g.add(vo, f"of his ~fortune | {'^to • / ' if A3 else 'to '}*charity | In the last | of his ~letters | "
                  "he !wrote this")
        g.add(vo, "*“Kindness is ~costless", s=1.15)
        g.add(vo, "but also / ~priceless”", end=scene_end("c_give"), s=1.15, x=760, y=250)   # the dark between their
                                                                  # heads (at x 400 it lay on her face)
        vo.done()
    elif scene == "c_end":
        e = ST["c_end"] + 0.41 - 118.11                       # version 2's sung times -> this version's
        g.sung("~I ~faced", (118.11 + e, 118.60 + e))
        g.sung("~it ~all", (119.08 + e, 119.33 + e), end=121.24 + e)
        g.sung("and I", (121.31 + e, 121.77 + e))
        g.sung("~stood ~tall", (122.03 + e, 122.53 + e), end=124.72 + e)
        g.sung("and did it", (124.78 + e, 124.97 + e, 125.25 + e), x=330, y=760)   # beside his close-up
        g.sung("~my ~way", (125.48 + e, 128.58 + e), end=130.40 + e)


def captions():
    c = B.Comp("captions", css=T.CSS2 + PAL_CSS + (CSS_A if A3 else ""))
    c.js.append(PAL_EASE)
    cold, fav = T.Said("cold"), T.Said("favs")
    pal = palmer(c, cold, "c_open", COLD_A if A3 else COLD) + palmer(c, fav, "c_favs", FAVS_A if A3 else FAVS)
    cold.done()
    fav.done()
    if A3:                    # note 14 on A r2: his calls in the cold open's type, into the cut to Munger
        ch = T.Said("charlie")
        pal += palmer(c, ch, "c_charlie", CHARLIE_A, last_end=at("c_charlie", E.CH_MUNGER))
        ch.done()
    g = Groups3(c)
    vo, job = T.Said("vo"), T.Said("job")
    for scene in E.ORDER:
        scene_groups(scene, g, vo, job)
    g.flush()
    if not A3:
        charlie_calls(c)
    c.write()
    return g, pal


def grain_a():
    """A (notes 1, 2, 5, 8, 13, 15 on A r2): the grain over the picture and the type follows each shot's texture, as
    the bake does (0.13 x the shot's tex; none on full-quality shots, the Charlie clip and the user's clip)"""
    c = B.grain()
    gid = re.search(r'id="(grain-g\d+)"', "".join(c.els)).group(1)
    prev = None
    for _, a, _, shots in E.SCENES:
        for t, o in ([(a, 0.0)] if isinstance(shots, str) else
                     [(s["t0"], 0.0 if s.get("full") else round(0.13 * s.get("tex", E.TEX), 3)) for s in shots]):
            if o != prev:
                c.js.append(f'tl.set("#{gid}",{{opacity:{o}}},{c.at(t)});')
                prev = o
    c.write()


# ------------------------------------------------------------------------------------------------------ titles
def titles():
    """the end card over the lone tree and the fade to black"""
    c = B.Comp("titles", css=T.CSS2)
    a = at("c_end", 13.30)
    fade = at("c_end", 19.60)
    bid = c.uid("b")
    w1, w2 = c.uid("w"), c.uid("w")
    c.clip(a, E.TOTAL, f'<div id="{bid}" class="lt" style="position:absolute;left:0;right:0;top:0;bottom:0;">'
                       f'<div class="row c" style="top:352px;"><span id="{w1}" class="w hb" style="font-size:128px;'
                       f'text-shadow:{T.shadow(128, False)};">Warren Buffett</span></div>'
                       f'<div class="row c" style="top:458px;"><span id="{w2}" class="w t" style="font-size:60px;'
                       f'text-shadow:{T.shadow(60, False)};">1930 – 2026</span></div></div>', z=30)
    c.js.append(f'tl.fromTo("#{w1}",{{opacity:0,filter:"blur(10px)"}},{{opacity:1,filter:"blur(0px)",duration:0.9,'
                f'ease:"power2.out"}},{c.at(a)});')
    c.js.append(f'tl.fromTo("#{w2}",{{opacity:0,filter:"blur(5px)"}},{{opacity:0.94,filter:"blur(0px)",duration:0.8,'
                f'ease:"power2.out"}},{c.at(a + 0.8)});')
    fb = c.uid("fb")
    c.clip(fade, E.TOTAL, f'<div id="{fb}" style="position:absolute;inset:0;background:#000;opacity:0;"></div>', z=90)
    c.js.append(f'tl.to("#{fb}",{{opacity:1,duration:1.15,ease:"power1.inOut"}},{c.at(fade)});')
    c.write()


# ------------------------------------------------------------------------------------------------------ project
def scaffold():
    """the project folder: the shared assets by link, the pinned CLI, the agent notes of version 2"""
    os.makedirs(f"{OUT}/compositions", exist_ok=True)
    if not os.path.lexists(f"{OUT}/assets"):
        os.symlink("../buffett/assets", f"{OUT}/assets")
    name = os.path.basename(OUT)
    pin = "npx --yes hyperframes@0.10.0"
    with open(f"{OUT}/package.json", "w") as f:
        json.dump({"name": name, "private": True, "type": "module",
                   "scripts": {k: f"{pin} {k if k != 'dev' else 'preview'}" for k in ("dev", "check", "render", "publish")}},
                  f, indent=2)
        f.write("\n")
    with open(f"{OUT}/meta.json", "w") as f:
        json.dump({"id": name, "name": name, "createdAt": "2026-12-05T12:00:00.000Z"}, f, indent=2)
        f.write("\n")
    v2 = os.path.join(SRC, "..", "buffett_v2")
    for fn in ("hyperframes.json", "CLAUDE.md", "AGENTS.md"):
        shutil.copyfile(f"{v2}/{fn}", f"{OUT}/{fn}")


def index():
    B.index()
    p = f"{OUT}/index.html"
    with open(p) as f:
        html = f.read()
    html = html.replace('src="assets/bg/', f'src="assets/{BGDIR}/').replace("assets/audio/mix.wav",
                                                                        f"assets/audio/mix_v3{V.lower()}.wav")
    with open(p, "w") as f:
        f.write(html)


if __name__ == "__main__":
    scaffold()
    B.ROOT = OUT
    titles()
    g, pal = captions()
    if A3:
        grain_a()
    else:
        B.grain()
    index()
    n_dark = sum(1 for x in g.gs if x["is_dark"])
    print(f"version {V}: wrote {OUT}/index.html and compositions/{{titles,captions,grain}}.html "
          f"({E.TOTAL:.2f} s): {len(g.gs)} groups ({n_dark} dark), {len(pal)} Palmer groups")
    for x in pal:
        print(f'  pal {x["a"]:7.2f}-{x["b"]:7.2f} {"cut " if x["cut"] else "swap"} '
              + " / ".join(" ".join(w for w, *_ in ln) for ln in x["lines"]))
    for x in g.gs:
        print(f'  {x["a"]:7.2f}-{x["b"]:7.2f} y{x["y"]:<4}{"*" if x["auto"] else " "}lost {x["lost"]:.2f} '
              + " ".join(f'{"D" if dk else "w"}{"" if L is None else f"{L:.2f}"}' for _, _, dk, L in x["parts"]).ljust(22)
              + " / ".join(" ".join(w for w, *_ in ln) for ln in x["lines"]))
