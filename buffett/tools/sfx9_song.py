"""A r9: version 1's sound effects as version 2's, cue for cue (the user on r8: "I want SFX and everything to be the
same throughout both videos. Just the first hook part is different").

Version 2's final cue sheet (every pick pinned by sfx8_fix.py) is moved onto version 1's clock (tools/hooks.py song):
each cue keeps its file, pitch, slice, anchor and gain; a cue in a part version 1 leaves out (the cold open) goes.
Two joins differ, as tools/sfx8.py's "song" clock had them: the whoosh "out to 'Through all of it'" at c_same goes
(version 1 joins there out of the zoom through the white), and the zoom's whoosh at c_favs moves to that join. Version
1 opens on the film's opening whoosh (its same file) at 0.10 s.

usage: python3 -I tools/sfx9_song.py FILM_CUES.json SONG_CUES.json
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hooks  # noqa: E402

ST = hooks.ST
src, out = sys.argv[1:3]
d = json.load(open(src, encoding="utf-8"))
cues = d["cues"]


def is_(c, kind):
    return c.get("label", "").startswith(kind)


moved, opener = [], None
for c in cues:
    t = c["t"]
    if t < 0.1 and is_(c, "whoosh") and opener is None:
        opener = c
    if abs(t - ST["c_same"]) < 0.02 and is_(c, "whoosh"):
        continue
    if abs(t - ST["c_favs"]) < 0.02 and is_(c, "whoosh"):
        moved.append(dict(copy.deepcopy(c), t=round(hooks.to_version("song", ST["c_same"]), 4)))
        continue
    nt = hooks.to_version("song", t)
    if nt is None:
        continue
    moved.append(dict(copy.deepcopy(c), t=round(nt, 4)))
assert opener is not None, "no opening whoosh in version 2's sheet"
moved.append(dict(copy.deepcopy(opener), t=0.10))
d = dict(d, cues=sorted(moved, key=lambda c: c["t"]))
d.pop("video", None)
json.dump(d, open(out, "w", encoding="utf-8"), indent=1)
print(f"{len(cues)} cues of version 2 -> {len(moved)} on version 1's clock -> {out}")
