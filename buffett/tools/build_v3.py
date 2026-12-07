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
HOOK = getattr(E, "HOOK", "")                                  # A r7's second hook ("test", BUFFETT_HOOK)
SUF = f"_{HOOK}" if HOOK else ""
OUT = os.path.abspath(os.path.join(SRC, "..", "buffett_montage" if V == "M" else f"buffett_v3{V.lower()}{SUF}"))
FPS = E.FPS
FR = 1 / FPS
ST = E.START
A3 = V == "A"                                                   # version A's third round (the user's notes on A r2)
M3 = V == "M"                                                   # version M: the montage (the user on A r7)
BGDIR = "bg3m" if M3 else f"bg3a8{SUF}" if A3 else "bg3"        # A's scenes are baked on their own (less texture);
# A r8: assets/bg3a8 (in RAM), its mix assets/audio/mix_v3a8.wav (a link to prep's RAM mix)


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


def palmer(c, said, scene, spec, last_end=None, lead=PAL_LEAD, over_cut=False, hold=0.0, max_lag=0.0, swap=PAL_SWAP):
    """the Palmer Luckey reel's groups over one scene. spec: [(text, side, y[, edge])], text in lines split by ' / ',
    the words taken from `said` in order (commas and full stops dropped); side 'r' (right-aligned at PAL_RIGHT, or at
    `edge`), 'l' (left-aligned at PAL_LEFT or `edge`) or 'c' (centred on the frame, or on `edge`). The type is the
    reference's grey-white, or dark over a light picture, switching where the picture under it does. The last group
    runs to the scene's end, or to `last_end` (into a cut there). lead: how far before its onset a word starts (A r4's
    Charlie calls: none, note 9 on A r3). over_cut: the last group stays over the scene's cut and fades out as the next
    spoken word comes in (M: c_q3's "you." lands 0.1 s before its cut). hold, max_lag (M, quick speech): a group's last
    word stays whole for `hold` s before its fade (`swap` s) begins, so the next group may come in up to `max_lag` s
    after its first word is said (never before it); a group whose last word is too near its cut stays over the cut"""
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
        if nxt is None and over_cut:
            b, into_cut = said.w[said.i][1] - lead, False
        elif nxt is None:
            b, into_cut = (scene_end(scene) if last_end is None else last_end), True
        else:
            cs = [t for t in cuts if last <= t <= nxt]
            if not cs and scene == "c_charlie":         # r7: each call's word leaves on the cut to the next call's shot
                cs = [t for t in cuts if first < t <= nxt]  # (with the second call out, the first one's tail crosses it)
            b, into_cut = (cs[-1], True) if cs else (nxt, False)
            lo = max(w[1] for w in ws)                   # the last word's onset
            if hold and (b - (PAL_CUT if into_cut else swap)) - lo < hold:
                b, into_cut = max(nxt, min(lo + hold + swap, nxt + max_lag)), False
        a = max(first - lead, prev_end)
        bid = c.uid("b")
        rows = []
        for ln in g["lines"]:
            spans = []
            for w, t, _ in ln:
                wid = c.uid("w")
                spans.append(f'<span id="{wid}" class="pw">{B.esc(w)}</span>')
                t0 = max(t - lead, a)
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
            c.js.append(f'tl.to("#{bid}",{{opacity:0,duration:{swap},ease:"sine.inOut"}},{c.at(b - swap)});')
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
    ("Warren?", "l", 640, 200),                           # A r8: her "Warren?" (words/favs.json)
    ("It's / undoubtedly,", "l", 660),                    # left of Buffett's close-up
    ("it's / My Way.", "l", 660),
]
FAVS_A = FAVS                    # A r8: the question and the answer whole (A r3-r7 cut "it's undoubtedly")
# A r8 (note 1 on A r6, the cold open fast): "The best thing you can do" on the two-shot as r7 had it, then the
# strips' line (strip_line), then a group a flash cut, beside his face as r3-r7 placed them on these shots
PAL_OPEN8 = [("The best / thing", "c", 360, 935), ("you / can do", "c", 360, 935)]
PAL_OPEN8_B = [("So the / best", "r", 300, 1760), ("investment,", "r", PAL_Y), ("by far,", "r", PAL_Y),
               ("is anything", "r", 760), ("that / develops", "l", PAL_Y), ("yourself.", "r", 760)]
STRIP_SIZE = 90          # the strips' line: one line of the serif, white with its glow, centred (Hemant reel 25.1 s)
STRIP_GLOW = "0 0 7px rgba(255,255,255,0.55),0 0 20px rgba(255,255,255,0.26),0 0 46px rgba(255,255,255,0.11)"
# A (the user's request on A r2): the cold open starts on Buffett beside Munger, the two heads at the frame's sides, so
# its first group splits at the cut into the close-up: "The best / thing" on the curtain between them, then "you / can
# do" beside him at the microphone as before
# A r4 (the user's request on A r3): the whole cold open is the two of them, so every group sits on the curtain between
# their heads (x 910-960; the heads at x 120-460 and 1490-1800), up at y 360; cut on the end of "yourself" (note 1)
# A r4 (the user on the r4 render): on the two-shot, up to "exceptionally", every group centred on the curtain between
# the heads; from "good at something", r3's B-roll and r3's groups beside his face, as they were
COLD_A = [(t, "c", 360, 935) for t in ("The best / thing", "you / can do", "is to be", "exceptionally")] + COLD[3:]
# A r7's second hook (BUFFETT_HOOK=test): the mic check in the cold open's type, as the user wrote it ("Testing 1
# million, 2 million"), one group a call; left-aligned on the whiteboard beside his head (his head at x 810-920, y
# 370-450 through the shot; the host walks out under the right edge, below y 640)
TEST_TYPE = [(t, "l", 470, 1180) for t in ("Testing", "1 million", "2 million")]


class Shown:
    """the said words as the type writes them: the digits 1 and 2 for the spoken One and two"""
    SAY = {"1": "One", "2": "two"}

    def __init__(self, said):
        self.said = said

    def take(self, word):
        return self.said.take(self.SAY.get(word, word))

    def done(self):
        self.said.done()


# version M (the montage; the user: "The typography would be the same as how you have used it at the very start of my
# video. Instead of ... 2 words in 3 lines, we can have 2 lines at max, or try to put the words in 1 single line"): the
# cold open's Palmer type for every spoken and sung line, one line a group, two only where one would not fit beside the
# faces. Each group sits where its shot has room (checked with tools/facecheck_v3.py . M and frame by frame): low and
# centred under a face in the upper half, beside a face that fills the frame
M_OPEN = [(t, "c", 360, 935) for t in ("The best thing", "you can do", "is to be", "exceptionally")] + \
    [("good at / something", "r", 760)]                  # A's place: on his shoulder, off his chin and collar
M_QUOTES = {   # each group ends where he pauses, where it can: "I was lucky in that | I found out ..."
    "c_q1": [("I was lucky in that", "c", 880), ("I found out / what I loved doing", "c", 830),
             ("very early in life", "c", 880)],
    "c_q2": [("I get to do what I love", "c", 880), ("every day / with people I love", "c", 830)],
    # r2: the mic check as the Testing hook had it (TEST_TYPE: on the whiteboard right of his head, the digits as he
    # says them), and the wonderful-business line under him at the lecture, split at his pause after "fair price"
    "c_test": TEST_TYPE,
    "c_wonder": [("I would rather buy / a wonderful business", "c", 830), ("at a fair price", "c", 880),
                 ("than a fair business / at a wonderful price", "c", 830)],
    # the CBS close-up: his face fills the right two thirds down to the frame's foot, his hair from x 1000 at the top;
    # his line is quick, so four groups in the room at the top left (x 100-1014), the last ("people / love you") narrow
    # enough to stay over the cut on the hug's dark corner, clear of his glasses (x 100-566)
    "c_q3": [("If you really want / to measure", "l", 250, 100), ("how rich you are", "l", 250, 100),
             ("it's how many", "l", 250, 100), ("people / love you", "l", 250, 100)],
    # the hug: her face low on the left, his high in the middle; the type on his white shirt, right of her face, dark
    "c_q4": [("there's no / power", "r", 800, 1824), ("on earth like", "r", 800, 1824),
             ("unconditional / love", "r", 800, 1824)],
    "c_q5": [("I've never known anybody", "c", 880), ("that was basically kind", "c", 880),   # he leans in at 19.3:
             ("that died without friends", "c", 880)],                                         # one line, low
    "c_q6": [("I just got / very very very lucky", "c", 830)],
}
M_HOLD = dict(hold=0.20, max_lag=0.20, swap=0.12)   # quick speech: each group's last word whole for 0.2 s at least
# the interviewer's head fills the middle and leans left to x 615: the question left of it (x 160-570)
M_FAVS = [("What is / your", "l", 600, 160), ("favorite / all-time", "l", 600, 160), ("song?", "l", 600, 160),
          ("Warren?", "l", 600, 160),
          ("It's undoubtedly", "l", 660, 150), ("it's My Way", "l", 660, 150)]    # r2: his whole answer, left of him
M_JOB = [("The world", "c", 880), ("is a great movie", "c", 880),   # one line over the three flash clips
         ("to watch", "c", 880),
         ("but you don't want", "c", 935),               # in the car: below his chin
         ("to sleepwalk / through life", "c", 400, 640),   # in the blue sky, left of him, above Munger
         ("The important thing / to do", "c", 830), ("is to look for the job", "c", 880),   # his pause after "do"
         ("you would take / if you didn't", "r", 830, 1824),   # his profile on the left: on the dark door, right of
         ("need a job", "r", 880, 1824),                        # his chin
         ("And life", "r", 880, 1824), ("is wonderful / then", "r", 800, 1824)]   # the laughing close-up fills the
                                                          # left: on his dark shoulder, right of his chin
M_MYWAY = [("I did it", "c", 880), ("my way", "c", 880)]
# the sung end: a group a shot where a word lands on a cut ("tall", "my", "way" each come in on their cut)
M_END = [("I faced it all", "c", 880), ("and I stood", "c", 880), ("tall", "l", 540),     # the red jacket close-up
         ("and did it", "c", 880), ("my / way", "l", 540)]                               # his face on the right, then
                                                                                          # the walk into the clouds


# A r4 (notes 9-11 on A r3): one "Charlie" at a time, each from his call's onset (none before he says it) to the cut
# after it; the last into the cut to Munger
CHARLIE_A = [("Charlie", "c", 540)] * 4   # r7: four calls (edl3.CH_CALLS; the second one out, the user on r6)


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
.ti{font-style:normal;letter-spacing:-0.018em;}
.hbi{font-style:normal;letter-spacing:-0.026em;}
.tb{font-weight:400;letter-spacing:-0.018em;}
.ser{font-family:"Termes",serif;font-style:normal;letter-spacing:-0.012em;}
"""
# A r8 (notes 2 and 8 on A r6: "way too many different fonts, pick 2 and stick with it throughout"; "instead of this
# italic font that you have put 'drive through' in, change this font throughout the video to this exact font in which
# you have written 'Cherry Coke'"): two families only, Heros (the sans: regular and bold) and Termes upright (the
# "Cherry Coke" serif). The italics (the serif's and the bold sans'), the bold serif of the money and Instrument Serif
# (the wall's "trillion-dollar empire") all take those two, by the overrides above; the counters' figures are Termes
# too (prep.Counter)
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


def under(size):
    """white type over a picture half light, half dark (note 6 on A r3: "but you don't want" beside his glasses, across
    the car's bright window and its dark pillar): a soft dark halo under it so it holds on both"""
    return (f"0 0 {0.10 * size:.0f}px rgba(0,0,0,0.55),0 0 {0.32 * size:.0f}px rgba(0,0,0,0.38),"
            f"0 1px 2px rgba(0,0,0,0.5)")


def rubin_in(wid, size, pos, dark):
    """the reel's serif entrance for one word at timeline position pos (white type also glows as it settles)"""
    k = RUBIN_IN
    b0, b1 = ("", "") if dark else (f" brightness({k['glow']})", " brightness(1)")
    return (f'tl.set("#{wid}",{{opacity:{k["opacity"]},y:{k["low"] * size:.1f},filter:"blur({k["blur"] * size:.1f}px)'
            f'{b0}"}},{pos});tl.to("#{wid}",{{opacity:1,y:0,filter:"blur(0px){b1}",duration:{k["dur"]},'
            f'ease:"power2.out"}},{pos});')


def _family(st):
    """a style's family for the one-style rule: the plain sans, the bold italic sans, the bold sans, the serif (upright,
    italic, the big numbers and the kicker read as one family, as the Rubin reel's "won • nine Grammys")"""
    return {"h": "plain", "hbi": "hbi", "hb": "hb"}.get(st, "serif")


HOLD_MIN = 0.30      # s: the shortest a caption part may stay up before the next one replaces it


def one_style(lines):
    """A r7 (the user on r6: "three different fonts in one single line"; the Rubin reel, re-watched: whatever is on
    screen at one time is ONE style - the light sans for the connecting words, the bold italic sans for the action
    words and names, the serif for the poetic and the hero words - one short caption swapped for the next on each
    phrase). A group of mixed styles is split where the style changes, each part shown alone in its place in turn;
    a lone short word (three letters or fewer: "a", "to", "the", "his") goes with the stressed word beside it, in its
    style, as the reel's "a cover", "that exists". A group with a kicker (^) stays whole. -> [lines, ...]"""
    words = [(i, w) for i, row in enumerate(lines) for w in row]
    if any(w[1] in ("tk", "dot") for _, w in words) or len({_family(w[1]) for _, w in words}) < 2:
        return [lines]
    runs = []                                            # [[family, [(line index, word), ...]], ...]
    for i, w in words:
        f = _family(w[1])
        if runs and runs[-1][0] == f:
            runs[-1][1].append((i, w))
        else:
            runs.append([f, [(i, w)]])
    k = 0
    while k < len(runs):                                 # a lone short plain word joins the stressed run beside it
        f, ws = runs[k]
        if f == "plain" and len(ws) == 1 and len(ws[0][1][0].strip("“”\"'.,")) <= 3 and len(runs) > 1:
            j = k + 1 if k + 1 < len(runs) else k - 1
            g = runs[j]
            st = g[1][0][1][1]                           # the neighbour's own style (beside a big number: the serif)
            st = "t" if st == "tb" else st
            moved =[(i, (w[0], st) + tuple(w[2:])) for i, w in ws]
            g[1] = moved + g[1] if j > k else g[1] + moved
            del runs[k]
            continue
        k += 1
    k = 0
    while k < len(runs) - 1:                             # A r7: a connecting-word part on screen under HOLD_MIN
        f, ws = runs[k]                                  # ("at a", "flip", "through", "of his", "Same") cannot be
        nxt = runs[k + 1]                                # read: it goes with the stressed part it leads into, in
        if f == "plain" and nxt[1][0][1][2] - ws[0][1][2] < HOLD_MIN:      # that part's style ("flip phone")
            st = nxt[1][0][1][1]
            st = "t" if st == "tb" else st
            nxt[1] = [(i, (w[0], st) + tuple(w[2:])) for i, w in ws] + nxt[1]
            del runs[k]
            continue
        k += 1
    out = []
    for _, ws in runs:
        sub = []
        for i, w in ws:                                  # keep the group's own line breaks inside each part
            if not sub or sub[-1][0] != i:
                sub.append((i, []))
            sub[-1][1].append(w)
        out.append([row for _, row in sub])
    return out


class Groups3(T.Groups):
    """version 2's groups, with a group's middle movable off the centre line (x) to keep it off his face; in version A
    the kicker's dot ("•", no spoken word: it comes with the word before it) and the reel's serif entrance"""

    def add(self, said, text, end=None, y=None, s=1.0, dark=None, x=960, shade=False, halo=False):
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
            subs = one_style(lines) if A3 else [lines]
            for j, sub in enumerate(subs):
                last = k == len(chunks) - 1 and j == len(subs) - 1
                self.gs.append(dict(lines=sub, end=end if last else None, y=y, s=s, dark=dark, x=x,
                                    shade=shade, halo=halo))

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
        if g.get("shade") or g.get("halo"):
            fx = shade if g.get("shade") else under
            self.c.els[-1] = _SHADOWED.sub(lambda m: f"font-size:{m.group(1)}px;text-shadow:{fx(int(m.group(1)))};",
                                           self.c.els[-1])
        if A3 and not g.get("plain"):
            serif = {m.group(1): int(m.group(3)) for m in _SERIF_SPAN.finditer(self.c.els[-1])}
            for i in range(n_js, len(self.c.js)):
                m = _PLAIN_IN.match(self.c.js[i])
                if m and m.group(1) in serif:
                    self.c.js[i] = rubin_in(m.group(1), serif[m.group(1)], m.group(2), g["is_dark"])


def strip_line(c, said, text, scene="c_open", times=None):
    """A r8 (note 1 on A r6): the Hemant reel's line over its strips ("He finds a founder building AI", reel 25.1-26.7
    s): one line of the serif built word by word on each onset, each word in on a brief grey box (the reel's two frames)
    and a short blur; the line fades as the strips go"""
    t0, t_out, t1 = (E.START[scene] + t for t in (times or E.STRIP_T))
    words = [(w.rstrip(".,"),) + said.take(w) for w in text.split()]
    bid = c.uid("b")
    spans = []
    for w, t, _ in words:
        wid, xid = c.uid("w"), c.uid("x")
        spans.append(f'<span style="position:relative;display:inline-block;margin:0 0.125em;font-size:{STRIP_SIZE}px;">'
                     f'<span id="{xid}" style="position:absolute;left:-0.06em;right:-0.06em;top:0.16em;bottom:0.04em;'
                     f'background:rgba(190,190,190,0.40);opacity:0;"></span>'
                     f'<span id="{wid}" class="t" style="position:relative;font-size:{STRIP_SIZE}px;color:#F6F2EA;'
                     f'text-shadow:{STRIP_GLOW};opacity:0;">{B.esc(w)}</span></span>')
        c.js.append(f'tl.set("#{xid}",{{opacity:1}},{c.at(t)});tl.to("#{xid}",{{opacity:0,duration:0.07,'
                    f'ease:"power1.in"}},{c.at(t + 0.05)});')
        c.js.append(f'tl.fromTo("#{wid}",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.12,'
                    f'ease:"power2.out"}},{c.at(t)});')
    c.clip(words[0][1], t1, f'<div id="{bid}" style="white-space:nowrap;">{"".join(spans)}</div>', z=40,
           cls="row c", style=B.place("c", None, 540))
    c.js.append(f'tl.to("#{bid}",{{opacity:0,duration:0.16,ease:"power1.in"}},{c.at(t_out + 0.04)});')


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
        if A3:                # note 3 on A r3: in the dark above his shoulder (x 1265-1822, y 386-578)
            g.add(vo, "flip *phone / in the other", end=scene_end("c_who"), x=1544, y=482)
        else:
            g.add(vo, "flip *phone | in the other", end=scene_end("c_who"), x=1540, y=700)   # note 11: beside his profile
    elif scene == "c_job" and A3:
        # the user's notes on A r2: "The world is a great movie" at the centre (6), over its four flash clips; "to
        # watch" on the 2016 interview's dark backdrop, upper right; "but you don't want" a little lower (7); "you
        # would take / if you didn't / need a job" higher (10, 11); "then" beside "wonderful" (12)
        g.add(job, "The ~world | is a great / *movie", y=540, s=1.45, dark=False, shade=True)   # a title: white, big, white glow
        g.add(job, "to !watch", x=1480, y=330)
        g.add(job, "but you don't want", x=569, y=563, dark=False, halo=True)   # note 6 on A r3: lower and left,
        # beside his glasses, white as on r3, with a dark halo across the bright window
        g.add(job, "to !sleepwalk | through ~life | The !important | thing to do | is to look for | the *job")
        g.add(job, "you would !take | if you didn't | !need a *job", end=at("c_job", 8.90), x=1400, y=680)   # notes
                                                                  # 7, 8 on A r3: higher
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
    elif scene == "c_mill" and A3:
        # A r4: "The same man took Berkshire Hathaway, a failing textile mill" is the mill graphic (millmg()); the wall's
        # words are wall_words(): "trillion-dollar", then "empire", at its centre
        vo.skip("The same man took Berkshire Hathaway a failing textile mill")
        wall = next(s for s in scene_shots("c_mill") if s.get("wall"))
        g.add(vo, "and turned it into", y=760, end=wall["wall_at"])
        vo.skip("a")
        words = [("trillion-dollar",) + vo.take("trillion-dollar"), ("empire",) + vo.take("empire")]
        wall_words(g.c, words, wall["wall_at"], wall["t1"])
        g.add(vo, "with his longtime | ~partner", end=scene_end("c_mill"))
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
    elif scene == "c_stake" and A3:   # A r8: "in 1965" rolls in on the mill floor (prep.YearRoll, notes 3, 4); "worth
        # over" set tight over the counter as its kicker (notes 5, 7, 9)
        g.add(vo, "A $10,000 | ~investment | in @Berkshire", end=at("c_stake", 2.0833))
        vo.skip("in 1965")
        g.add(vo, "grew into a stake", end=E.COUNTERS["c600"]["t_kick"], y=730)
        vo.skip("worth over $600 million")
        g.add(vo, "over the next | *60 ~years", end=scene_end("c_stake"))
    elif scene == "c_stake":
        g.add(vo, "A $10,000 | ~investment | in @Berkshire | in *1965", end=at("c_stake", 3.56))
        g.add(vo, "grew into a stake | worth over", end=at("c_stake", 6.63), y=730)   # above the counter, off his face
        vo.skip("$600 million")
        g.add(vo, "over the next | *60 ~years", end=scene_end("c_stake"))
    elif scene == "c_myway" and A3:
        pass                                                  # A r6: in the cold open's type (captions(), MYWAY_A)
    elif scene == "c_myway":
        m = ST["c_myway"]                                     # "I" is song 99.22, placed at c_myway + 0.03
        g.sung("~I ~did ~it", (m + 0.03, m + 0.76, m + 1.01))
        g.sung("~my ~way", (m + 2.08, m + 2.81), end=m + 4.25)
        for x in g.gs[-2:]:
            x["plain"] = True                                 # A: the song question's answer keeps its type
    elif scene == "c_same":
        g.add(vo, "Through all of it", x=1560, y=800)           # off his face, over the dark shade on the right
        g.add(vo, "he never / !changed", x=1600, y=700)      # on the dark backdrop right of his head (it crossed his mouth)
        g.add(vo, f"He lived | in the same *house | he !bought | {'^in / ' if A3 else 'in '}*1958 | for $31,500 | "
                  "He !drove | himself to *work | and wrote his own | ~letters | to *shareholders | Same @Cadillac")
        g.add(vo, "same / *Cherry *Coke", y=860)              # under the can, off his face
        g.add(vo, "for ~decades", x=420, y=540)   # the blue wall left of him (2025)
        g.add(vo, "And in the end", end=scene_end("c_same"))
    elif scene == "c_give":
        if A3:                # A r8 (notes 7, 9 on A r6): "more than" the counter's kicker, tight over "99%"
            g.add(vo, "he !pledged", end=E.COUNTERS["c99"]["t_kick"], y=730)
            vo.skip("more than 99%")
        else:
            g.add(vo, "he !pledged | more than", end=at("c_give", 1.88), y=730)   # above the counter (99%)
            vo.skip("99%")
        g.add(vo, f"of his ~fortune | {'^to / ' if A3 else 'to '}*charity | In the last | of his ~letters | "
                  "he !wrote this")
        g.add(vo, "*“Kindness is ~costless", s=1.15)
        g.add(vo, "but also / ~priceless”", end=scene_end("c_give"), s=1.15, x=760, y=250)   # the dark between their
                                                                  # heads (at x 400 it lay on her face)
        vo.done()
    elif scene == "c_end" and A3:
        pass                                                  # A r6: in the cold open's type (captions(), END_A)
    elif scene == "c_end":
        e = ST["c_end"] + 0.41 - 118.11                       # version 2's sung times -> this version's
        g.sung("~I ~faced", (118.11 + e, 118.60 + e))
        g.sung("~it ~all", (119.08 + e, 119.33 + e), end=121.24 + e)
        g.sung("and I", (121.31 + e, 121.77 + e))
        g.sung("~stood ~tall", (122.03 + e, 122.53 + e), end=124.72 + e)
        g.sung("and did it", (124.78 + e, 124.97 + e, 125.25 + e), x=330, y=760)   # beside his close-up
        g.sung("~my ~way", (125.48 + e, 128.58 + e), end=130.40 + e)


END_LINES = [  # A r4 (note 16 on A r3): the song's last lines, each word on its sung onset (c_end's clock), each line
               # out at its end
    ("I faced it all", (0.41, 0.90, 1.38, 1.63), 3.54),
    ("and I stood tall", (3.61, 4.07, 4.33, 4.83), 7.02),
    ("and did it my way", (7.08, 7.27, 7.55, 7.78, 10.88), 12.70),
]
MYWAY_LINE = ("I did it my way", (0.03, 0.76, 1.01, 2.08, 2.81), 4.25)   # c_myway's clock ("I" is song 99.22)
# A r6 (the user on the r5 render: "I want the last part typography to be exactly like our first part", "my" and
# "way" written separately): the sung lines as the cold open's groups, centred, "my" and "way" each on its own line
# A r8 (the user on A r7's song hook: "'I did it' should be in one line, 'my way' also should be in one line, not two
# different lines one below the other"): each sung group one line, the end's last line as two groups
MYWAY_A = [("I did it", "c", 540), ("my way", "c", 540)]
END_A = [("I faced it all", "c", 540), ("and I stood tall", "c", 540), ("and did it", "c", 540), ("my way", "c", 540)]


class Sung:
    """sung words at their onsets on the film clock, read by palmer() as it reads the spoken ones"""

    def __init__(self, scene, lines):
        self.w = []
        for text, ons, end in lines:
            ws = text.split()
            for k, (wd, t) in enumerate(zip(ws, ons)):
                self.w.append((wd, at(scene, t), at(scene, ons[k + 1] if k + 1 < len(ons) else end)))
        self.i = 0

    def take(self, word):
        wd, a, b = self.w[self.i]
        assert wd.lower() == word.lower().rstrip(".,"), (wd, word)
        self.i += 1
        return a, b

    def done(self):
        assert self.i == len(self.w), self.w[self.i:]


def captions():
    c = B.Comp("captions", css=T.CSS2 + PAL_CSS + (CSS_A if A3 else ""))
    c.js.append(PAL_EASE)
    cold, fav = T.Said("cold"), T.Said("favs")
    if HOOK == "test":
        cold = Shown(cold)
    if M3:                    # the montage: every line in the cold open's type, no voiceover groups
        pal = palmer(c, cold, "c_open", M_OPEN)
        q = T.Said("q")
        for scene in ("c_q1", "c_q2", "c_test", "c_wonder", "c_q3", "c_q4", "c_q5", "c_q6"):
            said = Shown(q) if scene == "c_test" else q                    # "1 million": the digits for his "One"
            pal += palmer(c, said, scene, M_QUOTES[scene], over_cut=scene == "c_q3", **M_HOLD)   # "you." 0.1 s before
                                                                                                # its cut
        q.done()
        pal += palmer(c, fav, "c_favs", M_FAVS)
        sung = Sung("c_myway", [MYWAY_LINE])
        pal += palmer(c, sung, "c_myway", M_MYWAY, last_end=at("c_myway", MYWAY_LINE[2]))
        sung.done()
        job = T.Said("job")
        pal += palmer(c, job, "c_job", M_JOB, **M_HOLD)
        job.done()
        sung = Sung("c_end", END_LINES)
        pal += palmer(c, sung, "c_end", M_END, last_end=at("c_end", END_LINES[-1][2]))
        sung.done()
        cold.done()
        fav.done()
        g = Groups3(c)
        c.write()
        return g, pal
    spec = TEST_TYPE if HOOK == "test" else COLD_A if A3 else COLD
    if A3 and HOOK != "test":     # A r8: the cold open fast, the strips' line between its two runs of groups
        pal = palmer(c, cold, "c_open", PAL_OPEN8, last_end=E.START["c_open"] + E.STRIP_T[0])
        strip_line(c, cold, "is to be exceptionally good at something.")
        pal += palmer(c, cold, "c_open", PAL_OPEN8_B)
        # r9: the question as before, then the answer as the strips' line (edl3.FAVS_STRIP_T)
        pal += palmer(c, fav, "c_favs", FAVS_A[:2], last_end=E.START["c_favs"] + E.FAVS_STRIP_T[0])
        strip_line(c, fav, "It's undoubtedly, it's My Way.", "c_favs", E.FAVS_STRIP_T)
    else:
        pal = palmer(c, cold, "c_open", spec) + palmer(c, fav, "c_favs", FAVS_A if A3 else FAVS)
    cold.done()
    fav.done()
    if A3:                    # note 14 on A r2: his calls in the cold open's type, into the cut to Munger
        ch = T.Said("charlie")
        pal += palmer(c, ch, "c_charlie", CHARLIE_A, last_end=at("c_charlie", E.CH_MUNGER), lead=0.0)
        ch.done()
        for scene, spec, lines in (("c_myway", MYWAY_A, [MYWAY_LINE]), ("c_end", END_A, END_LINES)):
            sung = Sung(scene, lines)
            pal += palmer(c, sung, scene, spec, last_end=at(scene, lines[-1][2]))
            sung.done()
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
    fade = at("c_end", (E.END_M if M3 else 20.80) - 1.20)       # M: the lone tree held 3.75 s, not 7.55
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


# ------------------------------------------------------------------------------------------------------ the mill graphic
# A r4 (the user's request, reel DgiKYN7IpUS): "The same man took Berkshire Hathaway, a failing textile mill" as the
# reel's opening graphic, over c_mill's first 3.6 s (times on c_mill's clock: tools/edl3.py MG_T; the pictures:
# tools/prep.py --mg). Every time is a frame of the 60 fps grid, written floored to the microsecond, so each clip and
# each set lands on its own frame.
#   0-0.78     "The / Same / man" as the reel's "You / Posted / about": "Same" big after a white box, as a stack of
#              glitched copies (grey, pink, red, two frames each), white by "man"; the block settles out of a punch;
#              the reel's dots come in white over the picture (baked into c_mill)
#   0.78-1.03  the paper, its dots going; "took" big and black
#   1.03-2.22  BERKSHIRE / HATHAWAY in red as the reel's MATHEMATICS, the stepped frame in front (a rectangle, a cross,
#              then the stepped circle): his glitched close-up, then the sign on the mill under the flash cards; red
#              flash rectangles in the frame at the end; the whole settles from 1.34 and drifts back to 0.86
#   2.22-3.60  the vertical cut-out of the mill's roll of cloth on the paper, as the reel's "As ... the": "a" over it,
#              "failing" and "textile" beside it, "mill" in red under it, each word after a black box; then c_mill's
#              own full-frame mill
#   over all   the old TV's lines, faint
MG_RED, MG_INK, MG_WHITE = "#D92D4B", "#151515", "#F4F4F4"
MG_BOLD, MG_REG, MG_STACK = "TeXGyre-heros-bold.woff2", "TeXGyre-heros-regular.woff2", "ShortStack-Regular.woff2"
MG_CSS = """
@font-face{font-family:"Stack";src:url("assets/fonts/ShortStack-Regular.woff2") format("woff2");font-weight:400;font-style:normal;}
.mm-b,.mm-sc{font-family:"Heros",sans-serif;font-weight:700;font-size:227px;line-height:1;letter-spacing:-0.03em;white-space:nowrap;}
#mm-same{position:relative;--g1:#F4F4F4;--g2:#F4F4F4;--dx:0px;--dy:0px;}
.mm-sc{display:block;position:absolute;left:0;top:0;color:transparent;-webkit-text-fill-color:transparent;
  background-image:linear-gradient(90deg,var(--g1),var(--g2));-webkit-background-clip:text;background-clip:text;}
.mm-sc:first-child{position:relative;}
.mm-r{display:block;font-family:"Heros",sans-serif;font-weight:400;line-height:1;white-space:nowrap;color:#F4F4F4;}
.mm-red{color:#D92D4B;letter-spacing:-0.02em;}
.mm-s{display:inline-block;font-family:"Stack",sans-serif;font-weight:400;font-size:64px;line-height:1;white-space:nowrap;}
"""
_MET = {}


def mg_metrics(fn):
    """the font's ascent, descent and cap height (hhea / OS/2, as fractions of the em)"""
    if fn not in _MET:
        f = TTFont(f"{SRC}/assets/fonts/{fn}")
        upm = f["head"].unitsPerEm
        _MET[fn] = (f["hhea"].ascent / upm, -f["hhea"].descent / upm, f["OS/2"].sCapHeight / upm)
    return _MET[fn]


def mg_top(baseline, size, fn):
    """the top of a line box (line-height 1) whose baseline sits at `baseline`"""
    asc, desc, _ = mg_metrics(fn)
    return round(baseline - ((1 - asc - desc) / 2 + asc) * size, 1)


def mg_us(k):
    """frame k as seconds, floored to the microsecond"""
    v = (int(k) * 1_000_000) // FPS
    return f"{v // 1_000_000}.{v % 1_000_000:06d}"


def mg_poly(pts):
    return "polygon(" + ",".join(f"{x:.1f}px {y:.1f}px" for x, y in pts) + ")"


MG_BOX0, MG_BOXW = 75, 850      # the reel's octagon's box in the frame's 1000 px (prep.MG_BOX0 / MG_BOXW)


def mg_shape(pts):
    """a polygon given in fractions of the octagon's box, as a clip-path in the frame's px"""
    return mg_poly([(MG_BOX0 + MG_BOXW * u, MG_BOX0 + MG_BOXW * v) for u, v in pts])


def mg_octagon(a=0.216, b=0.059, c=0.054, d=0.219):
    """reel DgiKYN7IpUS's stepped circle (its frame 56, measured): three tiers a side - the top a .. 1 - a wide and b
    tall, the next c .. 1 - c down to d, then the full width"""
    q = [(a, 0), (1 - a, 0), (1 - a, b), (1 - c, b), (1 - c, d), (1, d)]
    return mg_shape(q + [(u, 1 - v) for u, v in reversed(q)] + [(1 - u, 1 - v) for u, v in q]
                    + [(1 - u, v) for u, v in reversed(q)])


def mg_cross(a=0.2165, d=0.221):
    """the reel's cross (its frame 42): the octagon's top tier as the upright, its full-width band as the bar"""
    return mg_shape([(a, 0), (1 - a, 0), (1 - a, d), (1, d), (1, 1 - d), (1 - a, 1 - d), (1 - a, 1), (a, 1),
                     (a, 1 - d), (0, 1 - d), (0, d), (a, d)])


# A r6 (the user on the r5 render, with their own clip of it, cut against r3's c_mill 0-3.7833: "use this exact
# video ... replace yours"): their clip plays over c_mill's first 227 frames, above the grain, muted (its sound is
# r3's mix; the film keeps its own voice). It is assets/user/bh_mill.mp4, from the chat (not in git). millmg() below,
# r4's own version of the graphic, is kept but not mounted
USER_MILL = "user/bh_mill.mp4"
USER_MILL_FRAMES = 227


def user_mill():
    """the root's host for the user's clip of the mill line, frame-exact on c_mill's start"""
    k0 = int(round(ST["c_mill"] * FPS))
    return (f'<video id="v-user-mill" class="clip" src="assets/{USER_MILL}" data-start="{mg_us(k0)}" '
            f'data-duration="{mg_us(USER_MILL_FRAMES)}" data-track-index="7" muted playsinline '
            f'style="position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover;z-index:35"></video>')


def millmg():
    """writes compositions/millmg.html; returns its host for the root"""
    K = lambda t: int(round(t * FPS))                    # noqa: E731  a time on c_mill's clock -> its frame
    n = K(E.MG_END)
    js, n_el = [], [0]

    def timed(k0, k1, inner, style, z, tag="div", attrs=""):
        n_el[0] += 1
        d = (k1 * 1_000_000) // FPS - (k0 * 1_000_000) // FPS
        return (f'<{tag} id="mm-c{n_el[0]}" class="clip" data-start="{mg_us(k0)}" '
                f'data-duration="{d // 1_000_000}.{d % 1_000_000:06d}" data-track-index="{n_el[0]}"{attrs} '
                f'style="position:absolute;z-index:{z};{style}">{inner}</{tag}>')

    def video(src, k0, k1, style, z):
        return timed(k0, k1, "", style, z, tag="video", attrs=f' src="assets/mg/{src}" muted playsinline')

    # 1: The / Same / man
    sz, base, right = 227, 590, 1709
    top = mg_top(base, sz, MG_BOLD)
    cap = mg_metrics(MG_BOLD)[2] * sz
    small = round(mg_top(409, 70, MG_REG) - top, 1)        # "The" and "man": baseline 409, inside Same's box
    copies = "".join(f'<span class="mm-sc" style="z-index:{7 - i};transform:translate(calc(var(--dx) * {i}),'
                     f'calc(var(--dy) * {i}));">Same</span>' for i in range(7))
    p1 = (f'<div id="mm-blk" style="position:absolute;inset:0;transform-origin:1450px 510px;z-index:5;">'
          f'<div id="mm-sb" style="position:absolute;right:{1920 - right}px;top:{top}px;">'
          f'<span class="mm-b" style="display:block;visibility:hidden;">Same</span>'
          + timed(K(0.15), K(0.2167), "", f"left:-6px;right:-6px;top:{base - top - cap - 8:.1f}px;height:{cap + 20:.1f}px;"
                                         f"background:{MG_WHITE};", 1)
          + timed(K(0.2167), K(0.7833), f'<div id="mm-same">{copies}</div>', "left:0;top:0;", 2)
          + timed(K(0.05), K(0.7833), '<span class="mm-r" style="font-size:70px;">The</span>', f"left:0;top:{small}px;", 3)
          + timed(K(0.4833), K(0.7833), '<span id="mm-man" class="mm-r" style="font-size:70px;color:#8E8E8E;">man</span>',
                  f"right:0;top:{small}px;", 3)
          + "</div></div>")
    js.append('tl.set("#mm-blk",{x:150,y:60,scale:1.25},0);')
    js.append('tl.fromTo("#mm-blk",{x:90,y:45,scale:1.03},{x:0,y:0,scale:1,duration:0.666667,ease:"power2.out",'
              f'immediateRender:false}},{mg_us(K(0.0833))});')
    for t, g1, g2, dx, dy, cp in ((0.2167, "#5E5656", "#5E5656", 5, 8, "inset(0% 0% 30% 0%)"),
                                  (0.25, "#D9D9D9", "#D9D9D9", 6, -9, "none"),
                                  (0.2833, "#C9A3AA", "#BDBDBD", 6, -9, None),
                                  (0.3167, "#E8506A", "#C8C8C8", 6, -9, None),
                                  (0.35, "#F4D6DC", "#E5132B", 6, -9, None),
                                  (0.3833, "#A8A8A8", "#E2203A", 6, -9, None),
                                  (0.4167, "#9E9E9E", "#D9475E", 6, -9, None),
                                  (0.45, "#FFFFFF", "#F2B5C0", 3, -3, None),
                                  (0.4833, "#BDBDBD", "#F0F0F0", 0, 0, None),
                                  (0.55, MG_WHITE, MG_WHITE, 0, 0, None)):
        clip = f',clipPath:"{cp}"' if cp else ""
        js.append(f'tl.set("#mm-same",{{"--g1":"{g1}","--g2":"{g2}","--dx":"{dx}px","--dy":"{dy}px"{clip}}},'
                  f'{mg_us(K(t))});')
    js.append(f'tl.to("#mm-man",{{color:"{MG_WHITE}",duration:0.066667,ease:"none"}},{mg_us(K(0.4833))});')

    # 2: the paper, "took"
    p2 = video("paper.mp4", K(E.MG_T["paper"][0]), n, "left:0;top:0;width:1920px;height:1080px;", 2)
    cap_r = mg_metrics(MG_REG)[2]
    p2 += timed(K(0.8167), K(1.0333), f'<span class="mm-r" style="font-size:340px;color:{MG_INK};letter-spacing:-0.02em;">'
                                      'took</span>', f"left:0;right:0;top:{mg_top(540 + 0.5 * cap_r * 340, 340, MG_REG)}px;"
                                                     "text-align:center;", 3)

    # 3: BERKSHIRE / HATHAWAY, the stepped frame (reel DgiKYN7IpUS's MATHEMATICS, its frames 40-63, two of ours to
    # each): the panel, the cross, the octagon (its pictures, cards and red flashes baked in frame.mp4 by prep.mg_frame).
    # The word and the shape zoom out together from 1.62 on the reel's curve, settle, then drift right into the cut.
    # The words are 290 px at rest (the user: "a bit bigger"), the octagon 708 px across as the reel's (0.833 of the
    # frame's 850 px box)
    f0, f1 = (K(t) for t in E.MG_T["frame"])
    size = 290
    pitch, cap = size, cap_r * size
    b1 = 540 - (pitch + cap) / 2 + cap
    red = f'style="font-size:{size}px;"'
    p3 = ('<div id="mm-g3" style="position:absolute;inset:0;transform-origin:960px 540px;z-index:3;">'
          + timed(K(1.0667), f1, f'<span class="mm-r mm-red" {red}>BERKSHIRE</span>',
                  f"left:0;right:0;top:{mg_top(b1, size, MG_REG)}px;text-align:center;", 1)
          + timed(K(1.4667), f1, f'<span class="mm-r mm-red" {red}>HATHAWAY</span>',
                  f"left:0;right:0;top:{mg_top(b1 + pitch, size, MG_REG)}px;text-align:center;", 1)
          + f'<div id="mm-fr" style="position:absolute;left:460px;top:40px;width:1000px;height:1000px;z-index:2;'
            f'transform:scale(0.833);transform-origin:500px 500px;'
            f'clip-path:{mg_shape([(0.216, 0.083), (0.784, 0.083), (0.784, 0.943), (0.216, 0.943)])};">'
          + video("frame.mp4", f0, f1, "left:0;top:0;width:1000px;height:1000px;", 1)
          + "</div></div>")
    js.append('tl.set("#mm-g3",{scale:1.62},0);')
    js.append(f'tl.to("#mm-g3",{{scale:1,duration:0.85,ease:"expo.out"}},{mg_us(f0)});')
    js.append(f'tl.to("#mm-g3",{{x:42,duration:{mg_us(18)},ease:"power2.in"}},{mg_us(f0 + 52)});')
    rect_b = mg_shape([(0.22, 0.029), (0.78, 0.029), (0.78, 0.985), (0.22, 0.985)])
    js.append(f'tl.set("#mm-fr",{{clipPath:"{rect_b}"}},{mg_us(f0 + 2)});')
    js.append(f'tl.set("#mm-fr",{{clipPath:"{mg_cross()}"}},{mg_us(f0 + 4)});')
    js.append(f'tl.set("#mm-fr",{{clipPath:"{mg_octagon()}"}},{mg_us(f0 + 8)});')

    # 4: the cut-out and its words
    c0 = K(E.MG_T["cut"][0])
    cw, ch = 357, 639
    x0, y0 = 960 - cw / 2, 540 - ch / 2
    S = 64
    cap_s = mg_metrics(MG_STACK)[2] * S
    mid = mg_top(540 + cap_s / 2, S, MG_STACK)

    def word(wid, text, ink, k_box, k_word, where, origin):
        tr = f"transform:scaleX(0.82);transform-origin:{origin} 50%;"
        st = f"color:{ink};-webkit-text-stroke:1px {ink};{tr}"
        out = ""
        if k_box is not None:
            out += timed(k_box, k_word, f'<span class="mm-s" style="{st}background:{MG_INK};color:{MG_INK};'
                                        f'-webkit-text-stroke:1px {MG_INK};padding:2px 10px;margin:-2px -10px;">{text}</span>',
                         where, 6)
        return out + timed(k_word, K(3.5667), f'<span id="{wid}" class="mm-s" style="{st}">{text}</span>', where, 6)

    p4 = ('<div id="mm-p4" style="position:absolute;inset:0;z-index:4;">'
          + f'<div style="position:absolute;left:{x0}px;top:{y0}px;width:{cw}px;height:{ch}px;overflow:hidden;">'
          + video("cutout.mp4", c0, n, "left:0;top:0;width:100%;height:100%;object-fit:cover;", 1)
          + timed(c0, K(2.25), "", "left:0;top:0;width:100%;height:36%;background:#000;", 2)
          + timed(c0, K(2.25), "", "left:0;top:58%;width:100%;height:42%;background:rgba(217,45,75,0.55);", 2)
          + "</div>"
          + word("mm-wa", "a", MG_INK, None, K(2.25), f"left:{x0}px;top:{mg_top(y0 - 16, S, MG_STACK)}px;", "0%")
          + word("mm-wf", "failing", MG_INK, K(2.35), K(2.3833), f"right:{1920 - (x0 - 24)}px;top:{mid}px;", "100%")
          + word("mm-wt", "textile", MG_INK, K(2.7333), K(2.7667), f"left:{x0 + cw + 220}px;top:{mid}px;", "0%")
          + word("mm-wm", "mill", MG_RED, K(3.2667), K(3.30),
                 f"left:0;right:0;text-align:center;top:{mg_top(y0 + ch + 18 + cap_s, S, MG_STACK)}px;", "50%")
          + "</div>")
    js.append(f'tl.fromTo("#mm-p4",{{x:-127}},{{x:0,duration:1.0,ease:"expo.out",immediateRender:false}},{mg_us(c0)});')
    js.append(f'tl.to(["#mm-wa","#mm-wf","#mm-wt","#mm-wm"],{{opacity:0,duration:0.066667,ease:"none"}},{mg_us(K(3.50))});')

    lines = timed(0, n, "", "left:0;top:0;width:1920px;height:1080px;pointer-events:none;background:repeating-linear-gradient("
                            "to bottom,rgba(0,0,0,0.075) 0 2px,transparent 2px 5px);", 60)
    body = "\n".join([p1, p2, p3, p4, lines])
    script = "\n  ".join(js)
    html = f"""<template>
<style>
{B.FONTS}
{B.CSS}
{MG_CSS}
</style>
<div id="root" data-composition-id="millmg" data-width="1920" data-height="1080" data-duration="{mg_us(n)}">
{body}
</div>
<script>
(function(){{
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  tl.set({{}}, {{}}, {mg_us(n)});
  {script}
  window.__timelines["millmg"] = tl;
}})();
</script>
</template>
"""
    with open(f"{OUT}/compositions/millmg.html", "w") as f:
        f.write(html)
    return (f'      <div id="h-millmg" data-composition-id="millmg" data-composition-src="compositions/millmg.html" '
            f'data-start="{mg_us(round(ST["c_mill"] * FPS))}" data-duration="{mg_us(n)}" data-track-index="6" '
            f'data-track-kind="graphics" data-width="1920" data-height="1080" style="position:absolute;inset:0;z-index:15">'
            f'</div>')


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


def index(hosts=()):
    B.index()
    p = f"{OUT}/index.html"
    with open(p) as f:
        html = f.read()
    html = html.replace('src="assets/bg/', f'src="assets/{BGDIR}/').replace("assets/audio/mix.wav",
                                                                        f"assets/audio/mix_v3{V.lower()}{'8' if A3 else ''}{SUF}.wav")
    if hosts:                 # A r4: the mill graphic over c_mill's first 3.6 s
        i = html.index('      <audio id="a-mix"')
        html = html[:i] + "\n".join(hosts) + "\n" + html[i:]
    with open(p, "w") as f:
        f.write(html)


if __name__ == "__main__":
    scaffold()
    B.ROOT = OUT
    titles()
    g, pal = captions()
    if A3 or M3:              # M as A: the grain follows each shot's texture
        grain_a()
    else:
        B.grain()
    index(([user_mill()] if USER_MILL else [millmg()]) if A3 else ())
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
