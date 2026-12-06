"""Version A r6's sound effects as a typed cue list for the real-sfx skill (scripts/from_cues.py): the same events,
frames and levels as prep.py's sfx_events(), in its format (t, type, g, len, n).

usage: BUFFETT_V3=A python3 -I tools/sfx_cues.py OUT.json

Then, from the real-sfx skill folder (its libraries: the user's SFX Drive packs, main; Openverse CC0, extra):
  python scripts/from_cues.py OUT.json --video RENDER.mp4 --out work/cues.json --ui library --no-typing-detect
  python scripts/sheet.py top work/cues.json 'base_audio=[{"file":"VOICE.wav","key_only":true}]'
  python scripts/mix.py work/cues.json --out result/film_sfx.mp4 --voice-safe
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("prep", os.path.join(HERE, "prep.py"))
P = importlib.util.module_from_spec(spec)
out, sys.argv = sys.argv[1], ["prep.py"]
try:
    spec.loader.exec_module(P)
except SystemExit:
    pass

KIND = {"click": "click", "tick": "tick", "shutter": "camera", "whoosh": "whoosh", "air": "whoosh", "deep": "whoosh",
        "glitch": "glitch", "hit": "hit"}
LEN = {"whoosh": 0.9, "air": 0.7, "deep": 0.5}         # the three whoosh lengths: blooms, white flashes, hard cuts
RISE = 1.25                                            # the risers build for this long into their crest
ev = []
for t, role, db, keep in P.sfx_events():
    g = round(10 ** ((db + (P.SONG_DB if t >= P.SONG_AT else 0.0)) / 20), 3)
    if role == "userclip":              # the user's clip's own effects: added to the sheet by tools/sfx_pin.py
        continue
    if role == "keys":                  # "investor of all time|" typed in the user's oracle clip, 9.90-10.95
        ev.append({"t": round(t, 4), "type": "key", "len": 1.05, "n": 14, "g": g})
    elif role == "riser":               # real-sfx places a riser from t over len: start it RISE before the crest
        ev.append({"t": round(t - RISE, 4), "type": "riser", "len": RISE, "g": g})
    elif role == "count":               # the oracle clip's roll to "$150 billion": ticks at 12 a second, then the landing
        for k in range(14):
            ev.append({"t": round(13.7833 + k / 12, 4), "type": "tick", "g": round(g * (0.85 - 0.025 * k), 3)})
        ev.append({"t": round(t, 4), "type": "click", "g": g})
    else:
        e = {"t": round(t, 4), "type": KIND[role], "g": g}
        if role in LEN:
            e["len"] = LEN[role]
        ev.append(e)
ev.sort(key=lambda e: e["t"])
with open(out, "w", encoding="utf-8") as f:
    json.dump(ev, f, indent=0)
print(f"{len(ev)} events -> {out}")
