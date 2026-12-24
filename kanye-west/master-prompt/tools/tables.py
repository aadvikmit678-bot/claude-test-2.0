"""Writes the film's moves and text places as data, read out of the scripts that drew them (nothing is typed over): motion-tables.json and text-places.json, both at 1920x1080 and 30 frames a second.
usage: python3 tools/tables.py OUT_DIR"""
import ast, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(HERE, "../../"); OUT = sys.argv[1]; sys.path.insert(0, K + "lib")
import reel_look as L
src = lambda p: open(K + p, encoding="utf-8").read()


def names(p, want):
    """The plain tables (dicts, lists, numbers) of a script, by name, without running it."""
    out = {}
    for n in ast.parse(src(p)).body:
        if isinstance(n, ast.Assign):
            for t in n.targets:
                pairs = zip(t.elts, n.value.elts) if isinstance(t, ast.Tuple) and isinstance(n.value, ast.Tuple) and len(t.elts) == len(n.value.elts) else [(t, n.value)]
                for a, v in pairs:
                    if isinstance(a, ast.Name) and a.id in want and a.id not in out:
                        try: out[a.id] = ast.literal_eval(v)
                        except ValueError: pass
    missing = want - set(out); assert not missing, (p, missing); return out


H = names("edit-hated/scripts/build_hated.py", {"CW", "CH", "CX", "CY", "GW", "GH", "RAMP", "ZOOM1", "ZOOM2", "AWAY", "BIG", "AND"})
P = names("edit-polo/scripts/build_polo.py", {"SHRINK", "RISE"})
Y = names("edit-2002/scripts/build_2002.py", {"ZOOM", "SHOOT", "T_", "B_", "L_", "R_", "OUT_"})
D = names("edit-dropout/scripts/build_dropout.py", {"SW"})
G = names("edit-gone/scripts/build_gone.py", {"TURN", "STRIP", "GROW", "SLIDE"})
F = [v for v in src("edit-hated/scripts/build_hated.py").split("\n") if v.startswith("RUN = [")][0]; RUN = ast.literal_eval(F[6:F.index("]") + 1])
while len(RUN) < 60: RUN.append(RUN[-1] * .955)
RUN = np.cumsum(RUN); M = {}
at = lambda keys, g: float(np.interp(g, [k for k, _ in keys], [v for _, v in keys]))


def move(name, what, frames, **cols):
    """cols: name = [(frame, value), ...], the exact key points; between two of them the value runs in a straight line."""
    M[name] = {"what": what, "frame": [int(f) for f in frames]}
    for k, q in cols.items(): d = 3 if max(abs(v) for _, v in q) < 10 else 1; M[name][k] = [round(at(q, f), d) for f in frames]; M[name][k + "_keys"] = [[round(float(t), 4), round(float(v), 4)] for t, v in q]


reel = lambda d, n0, a=0., b=1e9: [((n - n0) / .8, v) for n, v in sorted(d.items()) if a <= n <= b]                      # the reel runs 24 frames a second, .8 of ours
wide = lambda w: w + 480 * max(w - 402, 0) / 1014
move("card_fall", "a full picture falls back to a small upright card: width, height, middle", range(52), width=[(t, wide(v)) for t, v in reel(H["CW"], 0)], height=reel(H["CH"], 0), middle_x=reel(H["CX"], 0), middle_y=reel(H["CY"], 0))
two = lambda d: [((n - 53) * 12 / 7 if n <= 60 else 12 + (n - 60) / .8, v) for n, v in sorted(d.items())]
move("card_swell", "a held picture swells when its second word is spoken, on frame 12", range(38), width=two(H["GW"]), height=two(H["GH"]), left_word_dx=two({53: 14, 55: 13, 62: 11, 64: 8, 66: 6, 69: 4, 71: 3, 80: 0}))
move("thumb_wall_run", "how far the wall of thumbnails has run up", range(46), up=[(i / .8, v) for i, v in enumerate(RUN)])
move("shot_ramp_in", "a full shot starts at two thirds of its size, mirrored outward to fill the frame, and swells to full size", range(18), scale=[(t, 1 / v) for t, v in reel(H["RAMP"], 104)])
move("wall_nine_settle", "the wall of nine drops back while its pictures arrive (starts 11 frames before the first picture in the middle)", range(-11, 67), scale=reel(H["ZOOM1"], 143))
move("wall_nine_push", "the camera pushes into the wall's empty middle", range(60), scale=reel(H["ZOOM2"], 183))
move("wall_nine_back", "it drops back again while the pictures leave", range(16), scale=reel(H["AWAY"], 207))
move("word_on_dark_grow", "a single word on the dark swells a little", range(6), scale=reel(H["AND"], 93))
move("last_word_grow", "the last word grows to the cut", range(27), scale=[(t, v / at(reel(H["BIG"], 232), 26)) for t, v in reel(H["BIG"], 232)])
move("page_camera", "white page: the camera drops back, then drifts in; starts 3 frames in", range(46), scale=[(t + 3, v) for t, v in sorted(Y["ZOOM"].items())])
move("card_shoots_off", "one card of the page flies out to the right", range(36, 46), dx=sorted(Y["SHOOT"].items()))
move("arrive_from_left", "the next picture comes in from the left: -344 x .8 to the power of the frame", range(16), dx=[(f, -344 * .8 ** f) for f in range(40)])
for o in Y["OUT_"]:
    for t, v in zip(("T_", "B_", "L_", "R_"), o[1:]): Y[t][o[0]] = v
line = lambda t, k=1.: [(f - 45, v * k) for f, v in sorted(Y[t].items())]
move("four_lines", "two level and two upright hairlines close in on him, jump once when the picture changes, then leave; frame 0 is the cut to his shot", range(7, 52), top=line("T_"), bottom=line("B_"), left=line("L_", 1.0084), right=line("R_", 1.0084))
move("card_falls_back", "a full shot falls back to a card on the pale page: share of the frame", range(21), scale=reel(P["SHRINK"], 381, 380, 397)); move("card_grows", "and grows to the full frame again", range(16), scale=reel(P["SHRINK"], 397, 396.5, 420))
move("side_word_rise", "a word beside the card comes up from below: pixels under its place", range(27), under=reel(P["RISE"], 0))
move("spin_word", "the key word winds up and turns once: degrees", range(18), degrees=reel(G["TURN"], 297))
move("spin_strip", "a strip of the next shot opens across the turning word and becomes the picture: its height", range(8, 29), height=sorted(set(reel(G["STRIP"], 297, 0, 310.4) + reel(G["GROW"], 297))))
move("huge_word_slide", "a word three quarters of the frame wide slides in from the left and comes to rest: pixels left of its place", range(24), left_by=[(t, v * 4 / 3) for t, v in reel(G["SLIDE"], 738)])
move("picture_wall_settle", "the wall of tilted pictures drops back around one line", range(23), scale=[(k - 127, v) for k, v in sorted(D["SW"].items())])
json.dump({"frame_size": [1920, 1080], "fps": 30, "note": "Read out of the film's own scripts. Every move has its value at each frame, and under ..._keys the exact key points [frame, value]; between two of them the value runs in a straight line, the easing is already in the numbers. Keep the shutter open for the whole step while something moves more than about 6 pixels a frame: average 9 to 15 in-between positions, spread over 1.25 frames.", "moves": M}, open(OUT + "/motion-tables.json", "w"), indent=1)

# ------------------------------------------------ where the words stand: the box of the letters themselves, so it holds for any font
T = []


def box(text, face, size, track, grow, x, y, anchor, s=1.):
    a = L.ink(L.word(text, face, size, track, grow), x, y, s, anchor) > .5; r, c = np.where(a.any(1))[0], np.where(a.any(0))[0]; return [int(c[0]), int(r[0]), int(c[-1]) + 1, int(r[-1]) + 1]


def put(scene, text, on, off, how, face, size, track, grow, x, y, anchor, s=1.): T.append({"scene": scene, "text": text, "from": on, "to": off, "box": box(text, face, size, track, grow, x, y, anchor, s), "baseline": round(float(y), 1), "capital_height": round(size * s * .729), "anchor": {"l": "left", "c": "middle", "r": "right"}[anchor], "enters": how})


R, B = L.REG, L.BOLD; W = 240
put("opening card", "This is", 0, 51, "hard on; glides 26 px to the left into place", R, 52.9, 0., .016, W + 489 - 6, 561, "r")
put("opening card", "THE", 16, 51, "bar on 14 and 15, then the word; starts 31 px to the right", R, 76, 0., .016, W + 925, 522, "l")
put("opening card", "MOST", 20, 51, "bar on 18, nothing on 19, then the word; starts 28 px to the right", R, 80.4, 0., .010, W + 922, 610, "l")
wa, wb = (L.word(t, R, 152.3, -.01, .008) for t in ("HATED", "MAN")); gap = 38; x = 960 - (wa[3] + gap + wb[3]) / 2 - 4
put("opening card", "HATED", 30, 51, "word on 30, nothing on 31, bar on 32, then the word; starts 18 px to the right", R, 152.3, -.01, .008, x, 975, "l"); put("opening card", "MAN", 45, 51, "bar on 44, then the word; starts 18 px to the right", R, 152.3, -.01, .008, x + wa[3] + gap, 975, "l")
put("one word on dark", "in the", 55, 58, "hard on, hard off", R, 120, -.01, .012, 960, 560, "c", 75 / 120)
put("two words round a card", "music", 60, 96, "hard on; drifts 14 px outward as the card swells", R, 54.7, 0., .016, W + 391, 560, "r"); put("two words round a card", "industry", 75, 96, "bar on 72 and 73, nothing on 74, then the word; starts 24 px to the right", R, 54.7, 0., .016, W + 1054, 560, "l")
put("name over the thumbnails", "Kanye West", 105, 143, "first word on 105, both on 118, centred again; hard on", R, 92, -.01, .018, 960, 573, "c")
for t, a, b in (("college", 150, 161), ("dropout", 162, 175), ("who", 176, 179)): put("small caption on a full shot", t, a, b, "hard on, hard off, always this base line", R, 53, -.03, .012, 960, 545, "c")
for t, a, b, x, an in (("$2", 191, 254, -642, "l"), ("empire", 226, 254, 402, "l")): put("words in the wall's middle row", t, a, b, "hard on; starts 13 px to the right; moves with the wall", B, 57, -.055, 0., 960 + x, 561, an)
for t, a, b in (("Music", 259, 280), ("fashion", 281, 299), ("stadiums", 300, 321), ("packed", 322, 332)): put("word in the wall's empty middle", t, a, b, "hard on; starts 30 px to the right, glides to the middle", B, 54, -.02, 0., 972, 561, "c", 1.6 if t != "packed" else 1.03)
put("last word", "worldwide", 334, 359, "bar on 333, then the word, growing by a third to the cut", B, 120, -.03, 0., 960, 598, "c", 107 / 120)
tot = L.word("Back in", B, 144.7, -.07)[3]; t2 = L.word("2002", B, 144.7, -.07)[3]; x = 855 - (tot + 38 + t2) / 2
put("line on the white page", "Back in", 5, 44, "fades in over 4 frames, a quarter each, riding the camera", B, 144.7, -.07, 0., x, 554, "l"); put("line on the white page", "2002", 13, 44, "the same", B, 144.7, -.07, 0., x + tot + 38, 554, "l")
put("word behind him", "Dropout", 60, 103, "hard on in one frame; behind the person, in front of the wall", B, 420, -.07, 0., 212, 652, "l")
put("word behind him", "this college", 46, 103, "'this' on 46, 'college' on 50; hard on, on the big word's shoulder", B, 86, -.07, 0., 1124, 414, "l"); put("word behind him", "walks into Roc-A-Fella", 72, 103, "'walks into' on 72, the name on 86; hard on, under the big word, same left edge", B, 94.5, -.07, 0., 243, 758, "l")
put("words beside a card on the pale page", "not", 88, 107, "comes up 113 px, smeared, settles in about 26 frames, readable after 8", R, 54, -.02, .02, 214, 559.5, "c"); put("words beside a card on the pale page", "him", 94, 107, "the same", R, 54, -.02, .02, 1706, 559.5, "c")
json.dump({"frame_size": [1920, 1080], "note": "box = left, top, right, bottom of the letters themselves at rest. Fit this project's own font to the height of a capital and keep the anchor side and the base line. Frames count from the start of the part the scene is in.", "texts": T}, open(OUT + "/text-places.json", "w"), indent=1)
print(len(M), "moves,", len(T), "texts")
