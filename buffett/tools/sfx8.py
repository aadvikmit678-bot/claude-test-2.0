"""Version A r8's sound effects as a typed cue list for the real-sfx skill (scripts/from_cues.py).

The user on A r7's SFX cut (7 Dec): "Add SFX in the video that you have used in the SFX video, but I want more SFX to
be used. The SFX are not good. They are subtle and minimal ... You have these flashes, this 'investor of all time' text
effect, and typing effect. You have a lot, like 'Oracle of Omaha.' ... the roll effect ... 'took Berkshire Hathaway'."
So every visual event of the film gets its sound, and louder than r7's (whose median effect sat 17 dB under the film):

- the cold open's strips (a pop as each lands white, a sweep as they go), its flash cuts (a camera flash each);
- the user's oracle clip, frame by frame: the title, "greatest" and its run of cuts and white flash, the typed
  "investor of all time", the black-block reveal of "The Oracle", "of Omaha", the negative "A man", the white flash
  into "$1 billion", every step of the roll, "$150 billion" landing;
- the user's mill clip ("The same man took Berkshire Hathaway, a failing textile mill"): over its own clicks, the way
  in, the "Same" glitch, "took", BERKSHIRE HATHAWAY, a build under the cards into the red flash, "textile mill";
- the wall's white frame and its eight tiles, "trillion-dollar empire"; each "Charlie", the squares, "Charlie Munger";
- typing for every sum the captions type ("$20", "$10,000", "$31,500") and for the typewriter shot;
- "1965" (its negative, the years counting down, the held year), the counters (a tick on each new figure, the kicker,
  the landing, the exit), the zoom through the white into the song question (note 6);
- a click on every stressed caption, a soft whoosh on the cuts between, risers into the title and the song, the sung
  lines' groups, the end card.

Times are version 2's film (the r8 project) or, with "song", version 1's (tools/hooks.py song: the song question and
"I did it my way" first). Each event: t (s), type (from_cues kinds), g (1.0 = the role's nominal level), len, n, note.

usage: BUFFETT_V3=A python3 -I tools/sfx8.py film|song OUT.json
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("prep", os.path.join(HERE, "prep.py"))
P = importlib.util.module_from_spec(spec)
version, out = sys.argv[1], sys.argv[2]
assert version in ("film", "song"), version
sys.argv = ["prep.py"]
try:
    spec.loader.exec_module(P)
except SystemExit:
    pass
E = P.E
FPS = E.FPS
ST = E.START
WORDS = E.film_words()
ev = []


def add(t, typ, g=1.0, note="", **kw):
    if typ == "hit":            # the mixer's plan: hits over 1.75 peak above 0 dBFS before its limiter
        g = min(g, 1.75)
    ev.append(dict(t=round(t, 4), type=typ, g=round(g, 3), note=note, **kw))


def word(text, after=0.0, src=None):
    """the onset of the first word `text` (case and punctuation aside) at or after `after`"""
    key = text.lower().strip(".,?!\"“”")
    for w, a, b, s in WORDS:
        if a >= after - 1e-6 and w.lower().strip(".,?!\"“”") == key and (src is None or s == src):
            return a, b
    raise KeyError((text, after))


def clicks(scene, texts, g=1.0, typ="click"):
    t = ST[scene]
    for tx in texts:
        a, _ = word(tx, t)
        add(a, typ, g, f"'{tx}'")
        t = a + 0.01


def shots(scene):
    return next(s for n, _, _, s in E.SCENES if n == scene)


def cuts(scene, typ="wipe", g=0.7, skip=()):
    """a soft whoosh on the cuts inside a scene (not on the flash cuts, which get their camera)"""
    for s in shots(scene)[1:]:
        if s.get("flash") or any(abs(s["t0"] - x) < 0.02 for x in skip):
            continue
        add(s["t0"], typ, g, f"cut to {s['src']}", len=0.45)


def counter(key, land_g=2.0):
    """the counter's white frame, a tick on each new figure, its kicker, the landing, the slide out (prep.Counter)"""
    c = E.COUNTERS[key]
    step = c.get("step", P.STEP)
    t0, t1, t_land = c["t0"], c["t1"], c["t_land"]
    n_val = len(c["values"]) - 1
    t_roll = t0 + 2 * step / FPS
    add(t0, "camera", 1.3, f"{key}: its white frame")
    prev, st = None, 1
    while t0 + st * step / FPS < t1 - 2 * step / FPS:
        ts = t0 + st * step / FPS
        u = min(1.0, max(0.0, (ts - t_roll) / max(0.1, t_land - t_roll)))
        k = min(n_val, int(round(n_val * (1 - (1 - u) ** 3))))
        if k != prev and k < n_val:
            add(ts, "tick", 1.15, f"{key}: {c['values'][k]}")
        prev, st = k, st + 1
    if c.get("kicker"):
        add(c["t_kick"], "tick", 0.9, f"{key}: its kicker '{c['kicker']}'")
    add(t_land, "hit", land_g, f"{key}: lands on {c['values'][-1]}")
    add(t1 - 2 * step / FPS, "whoosh", 0.9, f"{key}: slides out", len=0.25)


def typed(text, after, g=1.25):
    """a sum the captions type a character every 0.07 s (build_v2.Groups.draw, style tb)"""
    a, _ = word(text, after)
    add(a, "key", g, f"'{text}' typed", len=round(len(text) * 0.07, 3), n=len(text))


# ------------------------------------------------------------------------------------------------ the cold open
o = ST["c_open"]
add(o + 0.02, "whoosh", 0.9, "the film opens", len=0.45)
clicks("c_open", ["The", "you"], 0.9)
s0, s_out, s1 = (o + t for t in E.STRIP_T)
add(s0 - 1.0, "riser", 0.8, "r9: into the strips", len=1.0)
add(s0, "whoosh", 1.5, "the strips open", len=0.6)
for j in range(len(E.STRIPS)):
    add(s0 + j * E.STRIP_EVERY / FPS, "click", 1.2 - 0.03 * j, f"strip {j + 1} lands, white")
add(word("exceptionally", o)[0], "hit", 1.3, "'exceptionally'")
add(word("something", o)[0], "click", 0.9, "'something'")
add(s_out, "whoosh", 1.5, "the strips go", len=0.4)
for s in shots("c_open"):
    if s.get("flash"):
        add(s["t0"], "camera", 1.4, f"flash cut to {s['src']}")
flashes = [s["t0"] for s in shots("c_open") if s.get("flash")]
for tx in ("So", "by", "is", "that", "yourself"):
    a, _ = word(tx, s1 - 0.05)
    if all(abs(a - f) > 0.08 for f in flashes):
        add(a, "click", 0.9, f"'{tx}'")
add(ST["c_oracle"] - 1.0, "riser", 1.1, "into the title", len=1.0)

# ------------------------------------------------------------------------------------------------ the user's oracle clip
d0, d1 = E.ORACLE_DROP


def cf(f):
    """the oracle clip's frame f on the film (its frames d0..d1 left out)"""
    return ST["c_oracle"] + (f if f < d0 else f - (d1 - d0 + 1)) / FPS


# r9 (the user: "That Warren Buffett glow ting sound SFX, we can remove that"): no hit or whoosh under the title
add(cf(24), "click", 1.0, "'Buffett'")
add(cf(66), "whoosh", 1.3, "the cut to 'greatest', its smear", len=0.35)
add(cf(67), "click", 1.2, "'greatest'")
add(cf(80), "click", 1.0, "cut, 'greatest' glows")
add(cf(84), "camera", 1.5, "its white flash")
add(cf(92), "click", 1.0, "cut: at the microphone")
add(cf(96), "click", 1.0, "cut: the close-up")
add(cf(100), "whoosh", 1.0, "cut: the blur", len=0.3)
add(cf(112), "click", 1.0, "the cursor")
add(cf(116), "key", 1.35, "'investor of all time' typed", len=round((180 - 116) / FPS, 3), n=20)
add(cf(200), "glitch", 1.3, "black, a white square")
add(cf(204), "glitch", 1.4, "'The' breaks out in blocks")
add(cf(212), "glitch", 1.1, "the blocks open")
add(cf(216), "hit", 1.3, "'Oracle'")
add(cf(228), "glitch", 1.0, "the tiles move")
add(cf(258), "click", 1.1, "'of'")
add(cf(270), "hit", 1.9, "'Omaha': the title whole, its flash")
add(cf(326), "glitch", 1.5, "the negative 'A man'")
add(cf(334), "click", 1.1, "'A man worth'")
add(cf(354), "click", 1.0, "'around'")
add(cf(368), "camera", 1.5, "the white flash into '$1 billion'")
add(cf(374), "click", 1.2, "'$1 billion'")
for f in range(378, 432, 4):
    add(cf(f), "tick", 1.15 - 0.012 * (f - 378) / 4, "the roll")
add(cf(434), "hit", 2.0, "'$150 billion' lands")
add(ST["c_who"] - 0.01, "whoosh", 1.0, "out to 'who still counted'", len=0.35)

# ------------------------------------------------------------------------------------------------ c_who
clicks("c_who", ["counted", "change", "McDonald's", "drive-thru", "cherry", "hand", "flip", "other"], 1.0)
typed("$20", ST["c_who"])
cuts("c_who", g=0.65)
add(ST["c_job"], "whoosh", 1.3, "the bloom into the job scene", len=0.6)

# ------------------------------------------------------------------------------------------------ c_job
for s in shots("c_job"):
    if s.get("flash"):
        add(s["t0"], "camera", 1.4, f"flash cut to {s['src']}")
add(word("world", ST["c_job"])[0], "hit", 1.2, "'The world', big")
clicks("c_job", ["movie", "watch", "don't", "sleepwalk", "life", "important", "job", "take", "need", "life",
                 "wonderful"], 1.0)
cuts("c_job", g=0.65)
add(ST["c_mill"], "whoosh", 1.3, "the bloom into the mill clip", len=0.6)

# ------------------------------------------------------------------------------------------------ c_mill: the user's mill clip, the wall


def mf(f):
    return ST["c_mill"] + f / FPS


add(mf(0), "whoosh", 1.4, "the mill clip, out of white", len=0.5)
add(mf(16), "glitch", 1.2, "'Same' in grey, pink and red")
add(mf(48), "hit", 1.3, "'took' on the paper")
add(mf(60), "hit", 2.1, "BERKSHIRE HATHAWAY")
add(mf(64), "whoosh", 1.0, "the cross, the octagon", len=0.3)
add(mf(140) - 1.05, "riser", 1.2, "the cards build to the red flash", len=1.05)
# r9 (the user: "click, click, click for each frame of the ... photos coming"): a click on every card of the stepped
# frame behind BERKSHIRE HATHAWAY (edl3.MG_T: one every 4 frames from 'cards' to the frame's end)
f = int(round(E.MG_T["cards"] * FPS))
while f < int(round(E.MG_T["frame"][1] * FPS)):
    add(mf(f), "click", 1.3, "a card of the stepped frame")
    f += 4
add(mf(136), "glitch", 1.3, "the red flash")
add(mf(144), "whoosh", 1.2, "to the paper: 'a failing'", len=0.35)
add(mf(176), "click", 1.0, "'textile'")
add(mf(204), "hit", 1.6, "'textile mill', full frame")
wall = next(s for s in shots("c_mill") if s.get("wall"))
add(wall["wall_at"] - 1.1, "riser", 1.3, "r9: into the wall", len=1.1)
add(wall["wall_at"], "whoosh", 1.5, "the wall's white frame", len=0.6)
add(wall["wall_at"], "camera", 1.2, "the wall's white frame")
for j in range(8):
    add(wall["wall_at"] + (P.TILE_FIRST + j * P.TILE_EVERY) / FPS, "camera" if j % 2 else "click", 1.35,
        f"wall tile {j + 1}")
add(word("trillion-dollar", ST["c_mill"])[0], "hit", 2.0, "'trillion-dollar'")
add(word("empire", ST["c_mill"])[0], "hit", 1.3, "'empire'")
clicks("c_mill", ["partner"], 1.0)
add(shots("c_mill")[-1]["t0"], "wipe", 0.7, "cut to Buffett and Munger", len=0.45)

# ------------------------------------------------------------------------------------------------ c_charlie
for w, a, b, s in WORDS:
    if s == "charlie":
        add(a, "click", 1.35, "'Charlie'")
munger = ST["c_charlie"] + E.CH_MUNGER
add(munger - 3 * len(P.TILE_SEQ) / FPS, "glitch", 1.3, "the squares")
add(munger - 1.0, "riser", 1.0, "r9: into 'Charlie Munger'", len=1.0)
add(munger, "hit", 1.7, "'Charlie Munger'")

# ------------------------------------------------------------------------------------------------ c_stake
k0 = ST["c_stake"]
typed("$10,000", k0)
sh = shots("c_stake")
add(sh[1]["t0"], "whoosh", 1.0, "cut: the papers signed ('investment')", len=0.3)
add(word("investment", k0)[0] + 0.02, "click", 1.0, "'investment'")
add(sh[2]["t0"], "hit", 1.2, "cut: the BERKSHIRE HATHAWAY sign")
add(sh[3]["t0"], "whoosh", 1.0, "cut: the mill floor", len=0.3)
y = E.YEARS["y1965"]
add(y["t_kick"], "tick", 1.0, "'in', the kicker")
add(y["t_on"] - 0.9, "riser", 1.0, "r9: into '1965'", len=0.9)
add(y["t_on"], "glitch", 1.5, "'1965': its negative")
for f, v in ((4, "1972"), (10, "1969"), (14, "1967")):
    add(y["t_on"] + f / FPS, "tick", 1.2, f"'{v}'")
add(y["t_on"] + 18 / FPS, "hit", 2.0, "'1965' held, its glow")
add(word("grew", k0)[0], "click", 1.0, "'grew'")
counter("c600")
add(word("60", k0)[0], "click", 1.2, "'60 years'")
cuts("c_stake", g=0.6, skip=[s["t0"] for s in sh[:4]] + [E.COUNTERS["c600"]["t0"]])
add(ST["c_favs"] - 1.2, "riser", 1.2, "r9: into the zoom through the white", len=1.2)
add(ST["c_favs"], "whoosh", 2.0, "note 6: the zoom through the white into the song question", len=0.6)
add(ST["c_favs"], "camera", 1.3, "the white")

# ------------------------------------------------------------------------------------------------ c_favs, c_myway (the song)
clicks("c_favs", ["What", "Warren?"], 0.75)
# r9: the strips on "It's undoubtedly, it's My Way." (edl3.FAVS_STRIP_T, STRIPS_FAVS)
f0, f_out, _ = (ST["c_favs"] + t for t in E.FAVS_STRIP_T)
add(f0, "whoosh", 1.5, "the song's strips open", len=0.6)
for j in range(len(E.STRIPS_FAVS)):
    add(f0 + j * E.STRIP_EVERY / FPS, "click", 1.2 - 0.03 * j, f"song strip {j + 1} lands, white")
add(word("undoubtedly", ST["c_favs"])[0], "hit", 1.3, "'undoubtedly'")
add(word("My", ST["c_favs"])[0], "hit", 1.5, "'My Way'")
add(f_out, "whoosh", 1.5, "the song's strips go", len=0.4)
add(ST["c_myway"] - 1.2, "riser", 1.0, "into 'I did it my way'", len=1.2)
my = shots("c_myway")
add(ST["c_myway"] + 0.03, "hit", 1.3, "the song: 'I did it'")
add(ST["c_myway"] + 2.08, "hit", 1.2, "'my way'")
for s in my[1:]:
    add(s["t0"], "wipe", 0.6, f"cut to {s['src']}", len=0.45)
add(ST["c_same"], "whoosh", 1.2, "out to 'Through all of it'", len=0.5)

# ------------------------------------------------------------------------------------------------ c_same
clicks("c_same", ["changed", "house", "bought"], 1.0)
add(word("1958", ST["c_same"])[0], "hit", 1.2, "'1958'")
typed("$31,500", ST["c_same"])
clicks("c_same", ["drove", "work"], 1.0)
typew = next(s for s in shots("c_same") if s["src"] == "e_typewriter")
add(typew["t0"] + 0.05, "key", 1.15, "the typewriter", len=round(typew["t1"] - typew["t0"] - 0.15, 3),
    n=int((typew["t1"] - typew["t0"]) * 7))
letter = next(s for s in shots("c_same") if s["src"] == "e_letter")
add(letter["t0"], "paper", 1.2, "his letters")
clicks("c_same", ["shareholders", "Cadillac", "cherry", "decades", "end"], 1.0)
cuts("c_same", g=0.6, skip=[typew["t0"], letter["t0"]])

# ------------------------------------------------------------------------------------------------ c_give
counter("c99")
add(word("pledged", ST["c_give"])[0], "click", 1.0, "'pledged'")
clicks("c_give", ["fortune", "charity", "letters", "wrote"], 1.0)
add(word("Kindness", ST["c_give"])[0], "hit", 1.4, "'Kindness is costless'")
add(word("priceless", ST["c_give"])[0], "hit", 1.2, "'priceless'")
cuts("c_give", g=0.6, skip=[s["t0"] for s in shots("c_give") if s.get("counter")])
add(ST["c_end"], "whoosh", 1.2, "into the last section", len=0.5)

# ------------------------------------------------------------------------------------------------ c_end
e0 = ST["c_end"]
for t, note in ((0.41, "'I faced it all'"), (3.61, "'and I stood tall'"), (7.08, "'and did it'"),
                (7.55, "'my way'")):
    add(e0 + t, "hit", 1.15, note)
for s in shots("c_end")[1:]:
    add(s["t0"], "wipe", 0.6, f"cut to {s['src']}", len=0.45)
add(e0 + 13.30 - 1.4, "riser", 1.0, "into the end card", len=1.4)
add(e0 + 13.30, "hit", 2.0, "the end card: Warren Buffett 1930 - 2026")

# ------------------------------------------------------------------------------------------------ r9: every flash
# (the user: "Camera flashes ... wherever there are flashes ... We can use the flash SFX"): a camera flash on every
# flash cut of the film that has none yet, and risers into the counters' landings and the end
for n, _, _, shs in E.SCENES:
    if isinstance(shs, str):
        continue
    for s_ in shs:
        if (s_.get("flash") or s_.get("year")) and not any(e["type"] == "camera" and abs(e["t"] - s_["t0"]) < 0.05
                                                         for e in ev):
            add(s_["t0"], "camera", 1.4, f"r9: flash cut to {s_['src']}")
for key in ("c600", "c99"):
    add(E.COUNTERS[key]["t_land"] - 0.8, "riser", 1.0, f"r9: into {key}'s landing", len=0.8)
add(word("world", ST["c_job"])[0] - 0.9, "riser", 0.9, "r9: into 'The world'", len=0.9)

# r9 (the user: "not a lot of risers. Three risers in the video is good enough"): the wall, the zoom through the white
# into the song question, the end card; every other riser out
RISERS = ("r9: into the wall", "r9: into the zoom through the white", "into the end card")
ev = [e for e in ev if e["type"] != "riser" or e["note"] in RISERS]

# ------------------------------------------------------------------------------------------------ thinning
# the skill's rule (rawcanvas section 8, "not on every cut"): a soft cut whoosh only where nothing else sounds within
# 0.3 s and no other cut whoosh in the 0.9 s before it; a click on a word drops where a hit, a camera flash or a
# glitch already lands within 0.06 s
ev.sort(key=lambda e: e["t"])
keep, last_wipe = [], -9.0
for e in ev:
    near = [x for x in ev if x is not e and abs(x["t"] - e["t"]) < 0.3 and x["type"] != "wipe"]
    if e["type"] == "wipe":
        if near or e["t"] - last_wipe < 0.9:
            continue
        last_wipe = e["t"]
    if e["type"] == "click" and any(x["type"] in ("hit", "camera", "glitch") and abs(x["t"] - e["t"]) < 0.06
                                    for x in near):
        continue
    keep.append(e)
ev = keep

# ------------------------------------------------------------------------------------------------ the version's clock
if version == "song":
    import hooks
    moved = []
    for e in ev:
        if e["t"] < ST["c_oracle"] - 0.05 and e["t"] < ST["c_favs"]:
            continue                                     # the cold open is not in version 1
        if abs(e["t"] - ST["c_same"]) < 0.02 and e["note"].startswith("out to"):
            continue                                     # the zoom through the white has that join in version 1
        if abs(e["t"] - ST["c_favs"]) < 0.02 and e["note"].startswith("note 6"):
            e = dict(e, t=hooks.to_version("song", ST["c_same"]) or 0, note="the zoom through the white, into "
                                                                            "'Through all of it'")
            moved.append(e)
            continue
        nt = hooks.to_version("song", e["t"])
        if nt is None:
            continue
        moved.append(dict(e, t=round(nt, 4)))
    moved.append(dict(t=0.10, type="whoosh", g=1.4, len=0.5, note="version 1 opens: out of the white"))
    ev = sorted(moved, key=lambda e: e["t"])
json.dump(ev, open(out, "w", encoding="utf-8"), indent=0)
kinds = {}
for e in ev:
    kinds[e["type"]] = kinds.get(e["type"], 0) + 1
print(f"{len(ev)} events ({version}) -> {out}: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
