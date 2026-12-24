"""The prompt against the pack: every file it names is there, and the numbers in its recipes are the ones in the tables.   usage: python3 tools/check_prompt.py PACK"""
import json, os, re, sys
P = sys.argv[1]; T = open(P + "/MASTER-PROMPT.md", encoding="utf-8").read(); M = json.load(open(P + "/data/motion-tables.json"))["moves"]; bad = []
have = {os.path.relpath(os.path.join(d, f), P) for d, _, F in os.walk(P) for f in F}; names = {os.path.basename(h) for h in have}; dirs = {os.path.relpath(d, P) + "/" for d, _, _ in os.walk(P)}
for q in sorted(set(re.findall(r"`([^`\n]+)`", T))):
    for w in re.findall(r"[\w./-]+\.(?:md|jpg|png|mp4|json|py|txt|wav|webm|tsv)\b", q):
        w = w.replace("edit-pack/", "")
        if w not in have and os.path.basename(w) not in names and not re.match(r"(test|ground|VIDEO|OUT)", w): bad.append("no file: " + w)
    if re.fullmatch(r"(edit-pack/)?[\w/-]+/", q) and q.replace("edit-pack/", "") not in ("",) and not any(d.endswith(q.replace("edit-pack/", "")) for d in dirs) and q != "edit-pack/": bad.append("no folder: " + q)
for k in set(re.findall(r"kit `(\w+)", T)) | set(re.findall(r"and `(\w+)`\)", T)): bad += [] if re.search(r"class %s\b" % k, open(P + "/kit/scenes.py").read()) else ["no block: " + k]
sec = lambda n: re.search(r"\*\*%d\. (.*?)\n\n" % n, T, re.S).group(1); at = lambda m, c, f: M[m][c][f - M[m]["frame"][0]]


def near(what, said, true, tol):
    if abs(said - true) > tol: bad.append("%s: says %s, table has %s" % (what, said, true))


for f, w, h in re.findall(r"f(\d+) (\d+)x(\d+)", sec(1)): near("1 width f" + f, float(w), at("card_fall", "width", int(f)), 1.); near("1 height f" + f, float(h), at("card_fall", "height", int(f)), 1.)
for i, v in enumerate((482, 500, 524, 546, 562, 575)): near("2", v, at("card_swell", "width", 12 + i), 1)
v = M["thumb_wall_run"]["up"]
for i, s in enumerate((117, 104, 92, 81, 72, 62, 56, 51, 49, 46)): near("3 step", s, v[i + 1] - v[i], 1)
for i, s in enumerate((65, 75, 82, 87, 91, 93, 95)): near("4", s / 100, at("shot_ramp_in", "scale", i), .006)
for s, f in re.findall(r"([\d.]+) f(\d+)", sec(5).split("The pictures come")[0].replace("1.86 at f0", "1.86 f0").replace("1.0 from f45", "1.0 f45")): near("5 f" + f, float(s), at("wall_nine_settle", "scale", int(f) - 11), .006)
for i, s in enumerate((1.06, 1.09, 1.15, 1.21, 1.26, 1.30, 1.34)): near("6", s, at("wall_nine_push", "scale", i), .006)
for s, f in ((1.40, 8), (1.44, 10), (1.52, 15), (1.57, 20), (1.63, 30), (1.67, 59)): near("6", s, at("wall_nine_push", "scale", f), .006)
for i, s in enumerate((1.61, 1.50, 1.38, 1.28, 1.21, 1.17)): near("6 back", s, at("wall_nine_back", "scale", i), .006)
for s, f in ((76, 0), (80, 2), (83, 4), (87, 8), (92, 14), (95, 18)): near("7", s / 100, at("last_word_grow", "scale", f), .006)
for i, s in enumerate((1.75, 1.58, 1.36, 1.22, 1.13, 1.09, 1.06, 1.04)): near("9", s, at("page_camera", "scale", 3 + i), .006)
for i, s in enumerate((6, 12, 20, 34, 56, 92, 160, 280, 480)): near("9 out", s, at("card_shoots_off", "dx", 37 + i), .5)
for i, s in enumerate((.99, .97, .94, .91, .87, .84, .79, .71, .63, .59, .57, .56)): near("13", s, at("card_falls_back", "scale", 1 + i), .006)
for s, f in ((.56, 24), (.60, 29), (.66, 31), (.70, 32), (.82, 33), (.91, 34), (.95, 35), (.98, 36)): near("13 grows", s, at("card_grows", "scale", f - 21), .006)
for i, s in enumerate((1.85, 1.57, 1.44, 1.32, 1.24, 1.20, 1.16, 1.13, 1.11)): near("16", s, at("picture_wall_settle", "scale", i), .006)
for i, s in enumerate((3, 9, 18, 33, 54, 85, 137, 192, 246, 290, 312, 324, 334, 342, 348, 354, 357, 359)): near("25", s, at("spin_word", "degrees", i), .6)
for i, s in enumerate((3, 16, 24, 37, 56, 82, 117, 135)): near("25 strip", s, at("spin_strip", "height", 9 + i), .6)
for i, s in enumerate((1435, 1268, 1101, 878, 650, 577, 516)): near("27", s, at("huge_word_slide", "left_by", i), 1)
for s, f in ((409, 8), (324, 10), (180, 15), (88, 22)): near("27", s, at("huge_word_slide", "left_by", f), 1)
for i, s in enumerate((95, 82, 72, 62, 56, 50)): near("rise", s, at("side_word_rise", "under", 1 + i), .6)
X = {(t["scene"], t["text"]): t for t in json.load(open(P + "/data/text-places.json"))["texts"]}; row = lambda *w: next(r for r in T[T.index("### Where they stand"):].split("\n") if r.startswith("|") and all(x in r for x in w))
for (scene, word), w, base, cap in ((("opening card", "This is"), ("1 falling card",), 561, 39), (("opening card", "THE"), ("upper word",), 522, 55), (("opening card", "MOST"), ("lower word",), 610, 59), (("opening card", "HATED"), ("key line",), 975, 111), (("one word on dark", "in the"), ("2 single word",), 560, 55), (("two words round a card", "music"), ("2 word, picture",), 560, 40), (("name over the thumbnails", "Kanye West"), ("3 thumbnail",), 573, 67), (("small caption on a full shot", "college"), ("Caption on full",), 545, 39), (("line on the white page", "2002"), ("9 white page",), 554, 105), (("word behind him", "Dropout"), ("huge word", "244"), 652, 306)):
    t = X[scene, word]; r = row(*w); near(word + " base", base, t["baseline"], 1.); near(word + " height", cap, t["capital_height"], 1.); bad += [] if "| %d | %d |" % (base, cap) in r else ["table row differs: " + r]
print("%d files named, %d words" % (len(set(re.findall(r"[\w./-]+\.(?:md|jpg|png|mp4|json|py|txt|wav)\b", T))), len(T.split()))); print("\n".join(bad) or "all right")
