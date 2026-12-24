"""The film's opening, "Back in 2002" and "in a pink polo", put together from the building blocks: 19.3 seconds, 578 frames.
Copy this file for your own video and change the pictures, the words and the frames they land on. Then:   python3 example_opening.py out.mp4 [first last]
Places and sizes of the words are the film's; fonts and colours come from style.json."""
import csv, json, os, sys
import numpy as np
from fx import Clip, Text, asset
from scenes import (CardOnPage, Face, Film, FullShot, LastWord, OpeningCard, Placed, SwellingCard, ThumbWall, WallOfNine, WhitePage, WordBehind, WordOnDark, push_then_back, render)

photo = lambda n: asset("photos", n + ".jpg")
FACES = json.load(open(asset("photos", "faces.json"), encoding="utf-8"))["faces"]
S = .729                                                                                  # what the film's font sizes come to as heights of a capital


def opening_card():
    p = lambda f, n, fill, wide=1., keep=False: Face(f, photo(n), FACES[n], fill, wide, keep)
    faces = [p(0, "shades", .52), p(4, "white", .60, 1., True), p(6, "red", .68, 1., True), p(10, "grammy", .58, 1., True), p(13, "hood", .70), p(16, "shutter", .49), p(19, "stern", .66), p(23, "blue", .52, .985), p(25, "smile2", .56, .955), p(29, "tux", .56, .985),
             p(31, "heart808", .56, .985), p(35, "blond", .58), p(38, "pablo", .54, .965), p(41, "fast", .56, .98), p(45, "stare", .60, .98)]
    key, last = (Text(t, 152.3 * S, 0, 975, color="accent") for t in ("HATED", "MAN")); gap = 38; x = 960 - (key.width + gap + last.width) / 2 - 4                         # the line is laid out whole, then its words come in where they will stay
    words = [Text("This is", 52.9 * S, 723, 561, "r", slide=(26, 15)), Text("THE", 76 * S, 1165, 522, on=16, bar=(14, 15), slide=(31, 13.1)), Text("MOST", 80.4 * S, 1162, 610, on=20, bar=(18,), slide=(28, 10)),
             Text("HATED", 152.3 * S, x, 975, on=30, gone=(31,), bar=(32,), slide=(18, 8.75), color="accent"), Text("MAN", 152.3 * S, x + key.width + gap, 975, on=45, bar=(44,), slide=(18, 6.25), color="accent")]
    return OpeningCard(faces, words)


def thumbnails():
    T = [(asset("thumbnails", r["file"]), r["title"], r["line under it"]) for r in csv.DictReader(open(asset("thumbnails", "titles.tsv"), encoding="utf-8"), delimiter="\t")]
    rows = ((9, 1, 6, 33, 20), (15, 0, 21, 3, 16), (25, 12, 7, 24, 5), (2, 17, 23, 26, 22), (30, 4, 27, 11, 8), (31, 19, 28, 13, 10), (14, 34, 32, 29, 18), (20, 8, 17, 0, 6))
    return ThumbWall([[T[i] for i in r] for r in rows], [Text("Kanye", 92 * S, 960, 573, "c", on=7, off=19), Text("Kanye West", 92 * S, 960, 573, "c", on=20)])


def walls():
    """Looks: a picture comes burnt out for two frames, or as black and white, breaks into another one, flips to a negative, or simply is there. No two do it on the same frame."""
    c = {n[:-4]: Clip(asset("clips", "opening", n)) for n in sorted(os.listdir(asset("clips", "opening")))}; v = lambda f, look, n=None, m=None: (f, look, c[n], c[m] if m else None) if n else (f, None)
    A = {(0, 0): [v(0, "burnt", "spiral"), v(2, None), v(4, "", "spiral"), v(37, "broken", "spiral", "sea"), v(39, "", "sea")], (0, 1): [v(6, "burnt", "trees"), v(8, "", "trees"), v(22, "broken", "trees", "pine"), v(23, "", "trees"), v(25, "negative", "trees"), v(26, "", "trees"), v(37, "", "wall10"), v(40, "broken", "wall10", "trees"), v(41, "", "wall10")],
         (0, 2): [v(9, "", "car"), v(54, "broken", "car", "laugh"), v(56, "", "laugh")], (1, 1): [v(11, "threshold", "close"), v(13, "", "close"), v(16, "broken", "close", "smile"), v(17, "", "close"), v(19, "negative", "close"), v(22, "", "close"), v(37, "", "smile"), v(63, "broken", "smile", "close"), v(64, "", "smile"), v(72, None), v(74, "threshold", "smile")],
         (2, 0): [v(15, "burnt", "hands10"), v(17, "", "hands10"), v(58, "negative", "hands10"), v(60, "", "hands10")], (2, 1): [v(17, "burnt", "rows"), v(21, "", "rows"), v(49, "broken", "rows", "shoes"), v(50, "", "shoes")],
         (2, 2): [v(21, "burnt", "desk10"), v(23, "", "desk10"), v(39, "broken", "desk10", "laugh"), v(40, "", "desk10"), v(42, "negative", "desk10"), v(44, "", "desk10"), v(46, None), v(47, "", "desk10")], (1, 0): [v(75, "burnt", "booth")]}
    B = {(0, 0): [v(-1, "", "keys26"), v(25, "burnt", "season5"), v(26, "", "season5"), v(41, "", "wave39"), v(64, "burnt", "wave39"), v(67, None)], (0, 1): [v(-1, "", "vma"), v(7, "broken", "vma", "season1"), v(9, "", "vma"), v(23, "negative", "season1"), v(25, "", "season1"), v(42, "burnt", "planet"), v(44, "", "planet"), v(67, "burnt", "planet"), v(68, None)],
         (0, 2): [v(-1, "", "heart"), v(28, "", "garden"), v(44, "broken", "garden", "gold39"), v(46, "", "gold39"), v(68, "burnt", "gold39"), v(71, None)], (1, 0): [v(-1, "", "booth"), v(24, "", "knit"), v(43, "", "phone39"), v(71, "burnt", "phone39"), v(72, None)], (1, 2): [v(-1, "burnt", "flames"), v(2, "", "flames"), v(26, "broken", "flames", "hoods"), v(28, "", "hoods"), v(45, "", "arms39")],
         (2, 0): [v(-1, "", "spot26"), v(29, "", "hall"), v(46, "", "hands39"), v(71, "burnt", "hands39"), v(73, None)], (2, 1): [v(-1, "", "robes"), v(14, "negative", "robes"), v(15, "", "robes"), v(23, "broken", "robes", "bwshow"), v(24, "", "bwshow"), v(42, "", "fire"), v(73, "burnt", "fire"), v(74, None)], (2, 2): [v(-1, "", "neon"), v(27, "burnt", "shoes"), v(28, "", "shoes"), v(47, "", "globe39"), v(73, "burnt", "globe39")]}
    big = lambda t, x, y, an, on, off, size=57, slide=(0., 1.): Text(t, size * S, x, y, an, "bold", on=on, off=off, slide=slide); two = big("$2", 318, 561, "l", 11, 74)
    one = WallOfNine(A, [big("built", 960, 542, "c", 1, 5, 56), big("a", 960, 542, "c", 6, 10, 56), two, big("billion", 318 + two.width + 11, 561, "l", 25, 74, slide=(13, 7.8)), big("empire", 1362, 561, "l", 46, 74, slide=(13, 7.8))], 78, blurry=(4, 22), flashes=(10,))
    three = [big(t, 972, 561, "c", a, b, 54, (30, 11.25)) for t, a, b in (("Music", 1, 22), ("fashion", 23, 41), ("stadiums", 42, 63), ("packed", 64, 74))]
    return one, WallOfNine(B, three, 75, push_then_back, blurry=(0, 8, 60, 68), inward=True, steady=True)


def back_in_2002():
    b, c = "clips", "back-in-2002"; card = lambda n: (asset(b, c, "card-%s.jpg" % n), None)
    a, y = (Text(t, 144.7 * S, 0, 554, face="bold", color="dark") for t in ("Back in", "2002")); x = 855 - (a.width + 38 + y.width) / 2
    page = WhitePage({"left": card("ml"), "top right": card("tr"), "bottom left": card("bl"), "top": card("tc"), "top left": card("tl"), "right": card("mr"), "bottom": card("bc"), "bottom right": card("br")},
                     [Text("Back in", 144.7 * S, x, 554, face="bold", color="dark", on=5, fade=4), Text("2002", 144.7 * S, x + a.width + 38, 554, face="bold", color="dark", on=13, fade=4)])
    clip = lambda n: Clip(asset(b, c, n + ".mp4")); w = lambda t, size, x, y, on, off=999: Text(t, size * S, x, y, face="bold", on=on, off=off); under = w("walks into", 94.5, 243, 758, 27)
    return page, WordBehind(Placed(clip("studio"), clip("studio-matte"), 1.234, 544, 108), Placed(clip("corridor"), clip("corridor-matte"), 1.0266, 330, 0, slow=36), w("Dropout", 420, 212, 652, 15),
                            [w("this", 86, 1124, 414, 1, 4), w("this college", 86, 1124, 414, 5), under, w("Roc-A-Fella", 94.5, 243 + under.width + 17, 758, 41)])


def pink_polo():
    c = lambda n: Clip(asset("clips", "pink-polo", n + ".mp4")); side = lambda t, x, on: Text(t, 54 * S, x, 559.5, "c", color="dark", on=on, rise=True, opacity=.92)
    return (FullShot(c("stage"), 21, captions=[(0, "in a"), (8, "pink polo")], flash=False), FullShot(Clip(photo("pink-polo")), 15, captions=[(0, "pink polo")], soft=(1, 2), flash=False), FullShot(c("roc"), 15, captions=[(0, "in front of"), (8, "street guys")]),
            FullShot(c("guys"), 11, captions=[(0, "street guys")], soft=(1, 2), flash=False), FullShot(c("desk"), 15, captions=[(0, "who want"), (6, "his beats")], soft=(0, 1), flash=False),
            CardOnPage(c("desk"), c("him"), side("not", 214, 11), side("him", 1706, 17), start=15, captions=[(0, "his beats"), (4, None)]))


def film():
    clip = lambda n: Clip(asset("clips", "opening", n + ".mp4")); end = 1.055
    return Film([opening_card(),
                 WordOnDark([Text("in the", 75 * S, 960, 560, "c", on=2, off=5)], 7),
                 SwellingCard(photo("vma"), Text("music", 54.7 * S, 631, 560, "r", gone=(1,)), Text("industry", 54.7 * S, 1294, 560, on=15, bar=(12, 13), slide=(24, 11.25)), (.385, .5, 1.)),
                 thumbnails(),
                 WordOnDark([Text("a", 96 * S, 960, 561, "c", "bold", on=1, off=5, gone=(2,))], 6, swell=True),
                 FullShot(clip("hands"), 14, captions=[(0, "college"), (12, "dropout")], ramp=True, flash=False), FullShot(clip("lean"), 16, captions=[(0, "dropout"), (12, "who")], flash=False),
                 *walls(),
                 LastWord(Text("worldwide", 107 * end * S, 960, 540 + .545 * 107 * end, "c", "bold"), Clip(asset("backgrounds", "globe-faint.mp4"))),
                 *back_in_2002(), *pink_polo()])


if __name__ == "__main__":
    a = sys.argv[1:] or ["example.mp4"]; render(film, a[0], *(int(v) for v in a[1:3]))
