#!/usr/bin/env python3
"""Writes the second version of the Warren Buffett film (../buffett_v2/): the same picture, sound, counters and
interview caps as version 1 (tools/build.py), with every other word set in the type of the two Version Zero reels,
r2 (the Ralph Lauren / Virgil Abloh reel) and r1 (the Rick Rubin reel), measured frame by frame (1080p numbers):

  one to three words at a time, centred on the frame over the subject; each word in on its spoken onset (a 0.12 s
  fade from a slight blur) and the group replaced by the next (a 0.08 s fade)
  TeX Gyre Heros Regular (Helvetica) for most words, 64 px, tracked tight ("shirts", "went", "nothing about")
  Heros Bold Italic for the verbs and adjectives that carry a line ("sold", "produced", "closes"), 100 px
  Heros Bold upright for names ("Kanye's", "Jay-Z's", "The Beastie Boys"), 96 px
  TeX Gyre Termes Regular (Times) for the key nouns ("Yeezus", "fashion brand", "logo", "engineering"), 132 px
  Termes Italic for the soft words ("technical ability", "music", "play"), 112 px
  Termes Bold for money ("$15", "$55"), 230 px, typed in a character at a time
  small words tight above a big one ("Printed his / logo", "won / nine"); families mixed in a line
  ("nothing about *music*")
  white with a soft white glow and a thin red / cyan fringe, or dark brown-grey (#2B2622) with only the fringe
  where the picture under the words is light (r2's cream pages); chosen per group from the baked background

    python3 tools/build_v2.py          # after tools/prep.py; writes ../buffett_v2/{index.html,compositions/*}
"""
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B  # noqa: E402
import edl as E  # noqa: E402

V1 = B.ROOT
V2 = os.path.abspath(os.path.join(V1, "..", "buffett_v2"))
FPS = E.FPS
FR = 1 / FPS

B.FONTS += """
@font-face{font-family:"Heros";src:url("assets/fonts/TeXGyre-heros-bolditalic.woff2") format("woff2");font-weight:700;font-style:italic;}
@font-face{font-family:"Termes";src:url("assets/fonts/TeXGyre-termes-regular.woff2") format("woff2");font-weight:400;font-style:normal;}
@font-face{font-family:"Termes";src:url("assets/fonts/TeXGyre-termes-italic.woff2") format("woff2");font-weight:400;font-style:italic;}
@font-face{font-family:"Termes";src:url("assets/fonts/TeXGyre-termes-bold.woff2") format("woff2");font-weight:700;font-style:normal;}
"""
CSS2 = """
.g2{white-space:nowrap;text-align:center;}
.g2 .l2{display:block;white-space:nowrap;}
.lt{color:#FFFFFF;}
.dk{color:#2B2622;}
.h{font-family:"Heros",sans-serif;font-weight:400;font-style:normal;letter-spacing:-0.022em;}
.hb{font-family:"Heros",sans-serif;font-weight:700;font-style:normal;letter-spacing:-0.026em;}
.hbi{font-family:"Heros",sans-serif;font-weight:700;font-style:italic;letter-spacing:-0.03em;}
.t{font-family:"Termes",serif;font-weight:400;font-style:normal;letter-spacing:-0.018em;}
.ti{font-family:"Termes",serif;font-weight:400;font-style:italic;letter-spacing:-0.01em;}
.tb{font-family:"Termes",serif;font-weight:700;font-style:normal;letter-spacing:-0.03em;}
.m{display:inline-block;}
.ch{opacity:0;}
"""
SIZE = {"h": 64, "hb": 96, "hbi": 100, "t": 132, "ti": 112, "tb": 230}
PFX = {"*": "t", "~": "ti", "!": "hbi", "@": "hb"}
MONEY = re.compile(r"^\$[\d,]+$")
HOLD = 0.8            # a group with nothing after it stays this long past its last word
DARK = 0.72           # r2 keeps white on a pale picture ("sold" on a light sweater); dark only where it is near white
DARK_THIN = 0.64      # a group of only small regular words (thin strokes) goes dark sooner


def glow(L):
    """how much of the white glow a group keeps over a picture of lightness L (the 70th percentile under its words):
    all of it up to 0.35, none from 0.55. Over a mid-light picture a white glow only lightens the ground round each
    letter and washes the word out"""
    return 1.0 if L is None else round(max(0.0, min(1.0, (0.55 - L) / 0.20)) * 20) / 20


def shadow(size, dark, L=None):
    """r2's thin red / cyan fringe either side of the strokes; on white type also a soft white glow (see glow())"""
    f = max(1.2, min(2.6, size * 0.016))
    if dark:
        return f"{-f:.1f}px 0 0 rgba(205,40,40,0.34),{f:.1f}px 0 0 rgba(0,150,205,0.34)"
    k = glow(L)
    fringe = f"{-f:.1f}px 0 0 rgba(255,52,52,0.42),{f:.1f}px 0 0 rgba(0,214,255,0.42)"
    if k == 0:
        return fringe
    return fringe + f",0 0 {0.15 * size:.0f}px rgba(255,255,255,{0.34 * k:.3f}),0 0 {0.42 * size:.0f}px rgba(255,255,255,{0.13 * k:.3f})"


def parse(text):
    """'with a / *cherry *coke' -> [[('with', 'h'), ('a', 'h')], [('cherry', 't'), ('coke', 't')]]"""
    lines, cur = [], []
    for tok in text.split():
        if tok == "/":
            lines.append(cur)
            cur = []
            continue
        st = PFX.get(tok[0])
        word = tok[1:] if st else tok
        if MONEY.match(word):
            st = "tb"
        cur.append((word, st or "h"))
    lines.append(cur)
    return lines


class Said:
    """the spoken words of one kind in order, with their onsets and ends, checked against what the group says"""

    def __init__(self, kind):
        self.w = [(t, a, b) for t, a, b, k in E.film_words() if k == kind]
        self.i = 0

    def take(self, word):
        said, a, b = self.w[self.i]
        assert B.norm(said) == B.norm(word), (said, word, a)
        self.i += 1
        return a, b

    def skip(self, text):
        for w in text.split():
            self.take(w)

    def done(self):
        assert self.i == len(self.w), self.w[self.i:]


# ------------------------------------------------------------------------------------------------------ the picture
_FRAMES = {}


def frames(name):
    """the scene's baked background, 192 x 108 grey (one decode per scene)"""
    if name not in _FRAMES:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{V1}/assets/bg/{name}.mp4", "-vf",
                            "scale=192:108:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True)
        _FRAMES[name] = np.frombuffer(r.stdout, np.uint8).reshape(-1, 108, 192) if r.returncode == 0 and r.stdout else None
        if _FRAMES[name] is None:
            print(f"  !! no background for {name} yet (bake it first): its groups default to white type")
    return _FRAMES[name]


def light(t, box):
    """how light the picture is (0..1) under a group's words at time t: the 70th percentile of the box, so a bright
    patch behind a few letters counts"""
    return under(t, box)[0]


def under(t, box):
    """the picture under a box at time t: (70th percentile, share of pixels above 0.70, share below 0.42), 0..1.
    White type is lost over the first share, dark type over the second"""
    name, t0 = next((n, a) for n, a, b, _ in E.SCENES if a <= t < b)
    fr = frames(name)
    if fr is None:
        return 0.0, 0.0, 0.0
    i = min(len(fr) - 1, max(0, round(t * FPS) - round(t0 * FPS)))
    x0, x1, y0, y1 = (max(0, int(v / 10)) for v in box)
    px = fr[i, y0:max(y0 + 1, y1), x0:max(x0 + 1, x1)].astype(np.float32) / 255.0
    return float(np.percentile(px, 70)), float((px > 0.70).mean()), float((px < 0.42).mean())


CUTS = sorted({s["t0"] for _, _, _, shots in E.SCENES if isinstance(shots, list) for s in shots})
WIDE = {"h": 0.50, "hb": 0.56, "hbi": 0.54, "t": 0.44, "ti": 0.40, "tb": 0.52}     # mean advance per letter, em


def box(g):
    """the group's words' box on the frame (x0, x1, y0, y1), estimated from the letters"""
    ws, hs = [], []
    for ln in g["lines"]:
        ws.append(sum(SIZE[st] * g["s"] * WIDE[st] * len(w) for w, st, *_ in ln) + 18 * (len(ln) - 1))
        hs.append(max(SIZE[st] * g["s"] for _, st, *_ in ln))
    w, h = max(ws) + 40, 0.82 * sum(hs)
    return 960 - w / 2, 960 + w / 2, g["y"] - h / 2, g["y"] + h / 2


def shot(t):
    """the cut that starts the shot on screen at t"""
    return max([0.0] + [c for c in CUTS if c <= t])


YS = (540, 760, 330, 860, 230)     # where a group may sit, in order: centred over the subject first
SUNG_Y = 900                       # My Way's lines
CLEAN = 0.12                       # a height is clean when no shot under the group has more than this share lost


def parts(a, b):
    """[a, b] split at the picture cuts inside it; a shot under the group for less than SLIVER at either end (the
    next picture arriving a few frames before its word) joins its neighbour, so the type never flips colour for it"""
    pts = [a] + [t for t in CUTS if a + 0.05 < t < b - 0.05] + [b]
    ps = list(zip(pts[:-1], pts[1:]))
    while len(ps) > 1 and ps[0][1] - ps[0][0] < SLIVER:
        ps = [(ps[0][0], ps[1][1])] + ps[2:]
    while len(ps) > 1 and ps[-1][1] - ps[-1][0] < SLIVER:
        ps = ps[:-2] + [(ps[-2][0], ps[-1][1])]
    return ps


SLIVER = 0.12


# ------------------------------------------------------------------------------------------------------ groups
class Groups:
    """r1 / r2's groups: each is laid out whole, its words come in on their onsets, the next one replaces it"""

    def __init__(self, c):
        self.c, self.gs = c, []

    def add(self, said, text, end=None, y=None, s=1.0, dark=None):
        """text: groups split by ' | ', each in the parse() notation; the words are taken from `said` in order"""
        for k, chunk in enumerate(text.split(" | ")):
            lines = [[(w, st) + said.take(w) for w, st in ln] for ln in parse(chunk)]
            self.gs.append(dict(lines=lines, end=end if k == len(text.split(" | ")) - 1 else None, y=y, s=s,
                                dark=dark))

    def sung(self, text, times, end=None, y=SUNG_Y, s=1.0, dark=None):
        """a sung line (not in the alignment): its words' onsets given. The song's lines sit low in the frame, over the
        dark of the jackets and the stage, apart from the spoken words over the subject"""
        it = iter(times)
        lines = []
        for ln in parse(text):
            row = []
            for w, st in ln:
                t = next(it)
                row.append((w, st, t, t + 0.3))
            lines.append(row)
        self.gs.append(dict(lines=lines, end=end, y=y, s=s, dark=dark))

    def judge(self, g, a, b):
        """each shot under the group at its current height: its colour, and the share of the box that colour is lost
        over; returns the shots and the worst share"""
        bx = box(g)
        thin = all(st == "h" for ln in g["lines"] for _, st, _, _ in ln)
        out, worst = [], 0.0
        for p0, p1 in parts(a, b):
            mid = (p0 + p1) / 2
            ts = [t for t in ((p0 + 0.05, mid, p1 - 0.05) if p1 - p0 > 0.2 else (mid,)) if shot(t) == shot(mid)]
            u = [under(t, bx) for t in ts]
            if g["dark"] is not None:
                L, dk = None, g["dark"]
            else:
                L = float(np.median([x[0] for x in u]))
                dk = L > (DARK_THIN if thin else DARK)
            lost = float(np.mean([x[2] if dk else x[1] for x in u]))
            out.append((p0, p1, dk, L))
            worst = max(worst, lost)
        return out, worst

    def flush(self):
        prev = None
        for k, g in enumerate(self.gs):
            ws = [w for ln in g["lines"] for w in ln]
            a = min(w[2] for w in ws)
            nxt = min(w[2] for ln in self.gs[k + 1]["lines"] for w in ln) if k + 1 < len(self.gs) else B.TOTAL
            b = g["end"] if g["end"] is not None else min(nxt, max(w[3] for w in ws) + HOLD)
            b = min(b, nxt)
            g["auto"] = g["y"] is None
            if g["auto"]:
                # r1 / r2 centre the words over the subject; when the picture there is half light and half dark the
                # group moves to the nearest clean height, and stays at the last group's height inside one shot
                keep = [prev["y"]] if prev and shot(prev["b"] - 0.06) == shot(a + 0.06) else []
                tried = []
                for y in dict.fromkeys(keep + list(YS)):
                    g["y"] = y
                    shots, lost = self.judge(g, a, b)
                    tried.append((lost, y, shots))
                    if lost < CLEAN:
                        break
                lost, g["y"], g["parts"] = min(tried, key=lambda x: x[0]) if tried[-1][0] >= CLEAN else tried[-1]
                g["tried"] = [(y, x) for x, y, _ in tried]
            else:
                g["parts"], lost = self.judge(g, a, b)
                g["tried"] = [(g["y"], lost)]
            g["lost"] = lost
            g["a"], g["b"], g["is_dark"] = a, b, g["parts"][0][2]
            self.draw(g)
            prev = g

    def draw(self, g):
        c = self.c
        bid = c.uid("b")
        rows, styled = [], []
        for li, ln in enumerate(g["lines"]):
            sizes = [SIZE[st] * g["s"] for _, st, _, _ in ln]
            spans = []
            for (w, st, t, _), size in zip(ln, sizes):
                sh = shadow(size, g["is_dark"], g["parts"][0][3])
                if st == "tb":                                       # money: typed in a character at a time
                    wid = c.uid("w")
                    chars = []
                    for j, ch in enumerate(w):
                        cid = c.uid("c")
                        chars.append(f'<span id="{cid}" class="ch">{B.esc(ch)}</span>')
                        c.js.append(f'tl.set("#{cid}",{{opacity:1}},{c.at(t + j * 0.07)});')
                    spans.append(f'<span id="{wid}" class="m {st}" style="font-size:{size:.0f}px;text-shadow:{sh};">'
                                 f'{"".join(chars)}</span>')
                    styled.append((wid, size))
                else:
                    wid = c.uid("w")
                    spans.append(f'<span id="{wid}" class="w {st}" style="font-size:{size:.0f}px;text-shadow:{sh};">'
                                 f'{B.esc(w)}</span>')
                    styled.append((wid, size))
                    c.js.append(f'tl.fromTo("#{wid}",{{opacity:0,filter:"blur(3px)"}},{{opacity:1,filter:"blur(0px)",'
                                f'duration:0.12,ease:"power2.out"}},{c.at(t)});')
            big = max(sizes)
            # tight leading (r2's "Printed his / logo"): a line under a smaller one tucks up into its descent
            mt = f"margin-top:{-0.2 * big:.0f}px;" if li and big > max(SIZE[st] * g["s"] for _, st, _, _ in g["lines"][li - 1]) else ""
            rows.append(f'<div class="l2" style="font-size:{min(sizes):.0f}px;line-height:{0.98 * big:.0f}px;{mt}">'
                        f'{" ".join(spans)}</div>')
        c.clip(g["a"], g["b"], f'<div id="{bid}" class="blk g2 {"dk" if g["is_dark"] else "lt"}">{"".join(rows)}</div>',
               z=30, cls="row c", style=B.place("c", None, g["y"]))
        c.js.append(f'tl.to("#{bid}",{{opacity:0,duration:0.08,ease:"power1.in"}},{c.at(g["b"] - 0.08)});')
        for (p0, _, dk, L), (_, _, pdk, pL) in zip(g["parts"][1:], g["parts"][:-1]):
            if dk != pdk:                                # the cut brings a light (or dark) picture: the type follows
                c.js.append(f'tl.set("#{bid}",{{color:"{"#2B2622" if dk else "#FFFFFF"}"}},{c.at(p0)});')
            if dk != pdk or (not dk and glow(L) != glow(pL)):
                for wid, size in styled:
                    c.js.append(f'tl.set("#{wid}",{{textShadow:"{shadow(size, dk, L)}"}},{c.at(p0)});')


# ------------------------------------------------------------------------------------------------------ captions
def captions():
    c = B.Comp("captions", css=CSS2)
    B.cold_open(c)                                         # his own words: version 1's caps, as approved
    g = Groups(c)
    vo = Said("vo")
    g.add(vo, "@Warren @Buffett", s=1.5)
    g.add(vo, "was the !greatest | *investor | of all ~time", end=28.24)
    vo.skip("The Oracle of")                               # the newspaper says it
    g.add(vo, "*Omaha", s=1.4)
    g.add(vo, "A man worth around", end=33.42, y=262)      # above the counter ($150 billion), clear of its roll
    vo.skip("$150 billion")
    g.add(vo, "who still !counted | his *change | at a @McDonald's | ~drive-thru | with a / *cherry *coke | "
              "in one ~hand | and a $20 | flip *phone | in the other", end=40.40)

    job = Said("job")                                      # the job clip: r1's own interview
    g.add(job, "The ~world | is a great / *movie | to !watch | but you don't want | to !sleepwalk | through ~life | "
               "The !important | thing to do | is to look for | the *job")
    g.add(job, "you would !take | if you didn't | !need a *job", end=49.40, y=720)    # under the Kiewit sign
    g.add(job, "And *life | is !wonderful then | I mean you know | you | you !jump | out of *bed | in the ~morning")
    g.add(job, "because you're | really !looking ~forward", end=55.80, y=700)        # off his bright hand, on the wheel
    job.done()

    g.add(vo, "The same *man took", end=58.10)
    vo.skip("Berkshire Hathaway")                          # the sign on the mill says it
    g.add(vo, "a !failing | *textile *mill | and turned it into | a !trillion-dollar | *empire | with his longtime | "
              "~partner", end=64.42)
    g.add(vo, "@Charlie @Munger", end=69.32, y=590)         # under the microphone's head, over his chin
    g.add(vo, "A $10,000 | ~investment | in @Berkshire | in *1965", end=72.91)
    g.add(vo, "grew into a stake | worth over", end=75.98, y=262)   # above the counter ($600 million)
    vo.skip("$600 million")
    g.add(vo, "over the next | *60 ~years", end=78.24)
    g.sung("~I ~did ~it", (84.10, 84.83, 85.08))
    g.sung("~my ~way", (86.15, 86.88), end=88.32)
    g.add(vo, "Through all of it", y=330)                  # off his sunlit shirt, over the dark grass
    g.add(vo, "he never !changed | He lived | in the same *house | he !bought | in *1958 | "
              "for $31,500 | He !drove | himself to *work | and wrote his own | ~letters | to *shareholders | "
              "Same @Cadillac | same / *cherry *coke | for ~decades | And in the end")
    g.add(vo, "he !pledged | more than", end=105.73, y=262)          # above the counter (99%)
    vo.skip("99%")
    g.add(vo, "of his ~fortune | to *charity | In the last | of his ~letters | he !wrote this")
    g.add(vo, "*“Kindness is ~costless | but also ~priceless”", end=113.44, s=1.15)
    g.add(vo, "He !taught | the *world | how to ~invest | but more than that")
    g.add(vo, "he taught us", y=330)                       # dark, over the bright windows of the Dairy Queen
    g.add(vo, "how to *live", end=118.05)
    vo.done()
    g.sung("~I ~faced", (118.11, 118.60))
    g.sung("~it ~all", (119.08, 119.33), end=121.24)
    g.sung("and I", (121.31, 121.77))
    g.sung("~stood ~tall", (122.03, 122.53), end=124.72)
    g.sung("and did it", (124.78, 124.97, 125.25))
    g.sung("~my ~way", (125.48, 128.58), end=130.40)
    g.flush()

    B.charlie(c)                                           # Buffett calling him: caps, as version 1
    B.favs_caps(c)                                         # the song question and his answer: caps
    c.write()
    return g


# ------------------------------------------------------------------------------------------------------ titles
def titles():
    """the end card over the lone tree and the fade to black (the name, the label and the quote are groups now)"""
    c = B.Comp("titles", css=CSS2)
    a = 131.00
    bid = c.uid("b")
    w1, w2 = c.uid("w"), c.uid("w")
    c.clip(a, 138.5, f'<div id="{bid}" class="lt" style="position:absolute;left:0;right:0;top:0;bottom:0;">'
                     f'<div class="row c" style="top:352px;"><span id="{w1}" class="w hb" style="font-size:128px;'
                     f'text-shadow:{shadow(128, False)};">Warren Buffett</span></div>'
                     f'<div class="row c" style="top:458px;"><span id="{w2}" class="w t" style="font-size:60px;'
                     f'text-shadow:{shadow(60, False)};">1930 – 2026</span></div></div>', z=30)
    c.js.append(f'tl.fromTo("#{w1}",{{opacity:0,filter:"blur(10px)"}},{{opacity:1,filter:"blur(0px)",duration:0.9,'
                f'ease:"power2.out"}},{c.at(a)});')
    c.js.append(f'tl.fromTo("#{w2}",{{opacity:0,filter:"blur(5px)"}},{{opacity:0.94,filter:"blur(0px)",duration:0.8,'
                f'ease:"power2.out"}},{c.at(a + 0.8)});')
    fb = c.uid("fb")
    c.clip(137.30, 138.5, f'<div id="{fb}" style="position:absolute;inset:0;background:#000;opacity:0;"></div>', z=90)
    c.js.append(f'tl.to("#{fb}",{{opacity:1,duration:1.15,ease:"power1.inOut"}},{c.at(137.30)});')
    c.write()


if __name__ == "__main__":
    B.ROOT = V2
    titles()
    g = captions()
    B.grain()
    B.index()
    n_dark = sum(1 for x in g.gs if x["is_dark"])
    print(f"wrote {V2}/index.html and compositions/{{titles,captions,grain}}.html: {len(g.gs)} groups, {n_dark} dark")
    for x in g.gs:
        print(f'  {x["a"]:7.2f}-{x["b"]:7.2f} y{x["y"]:<4}{"*" if x["auto"] else " "}lost {x["lost"]:.2f} '
              + " ".join(f'{"D" if dk else "w"}{"" if L is None else f"{L:.2f}"}' for _, _, dk, L in x["parts"]).ljust(22)
              + " / ".join(" ".join(w for w, *_ in ln) for ln in x["lines"])
              + ("" if len(x["tried"]) == 1 else "   [" + " ".join(f"{y}:{v:.2f}" for y, v in x["tried"]) + "]"))
