"""A r8: after a first real-sfx mix, swap the picks that do not suit this film for sounds from the user's packs.

The skill picks by role from the library, and a few of its picks are interface or comic sounds the brief rules out
(rawcanvas section 8: "no comedic or cartoon sounds unless the tone calls for it"): the Botanica "Error, Button,
Message, Negative" beeps taken as clicks, DJ spinbacks, a musical riser and a sparkle taken as cut whooshes, a toy
wind-up taken as a camera. Each gets a fixed file in the cue sheet ("file" overrides the pick): a dry magnetic button
for a click, a quick whoosh for a whoosh, a real shutter for a camera.

Every other cue is pinned to the file (and pitch, slice, anchor) the first mix resolved for it, so a re-mix places
exactly the same sounds (the skill's picks are not fixed from run to run: a second mix found an "Error" beep for
another click). With --tame T: the cue at T (the oracle clip's first frame, where "Warren Buffett" is said) is cut to
0.45 s and set 7 dB lower, so its ring does not cover his first words.

usage: python3 -I tools/sfx8_fix.py CUES.json RESOLVED.json LIBRARY_ROOT [--tame T]
"""
import json
import os
import sys

cues_path, resolved_path, root = sys.argv[1:4]
tame = float(sys.argv[sys.argv.index("--tame") + 1]) if "--tame" in sys.argv else None
BAD = ("error", "negative", "spinback", "musical", "sparkle", "wind-up", "404", "cartoon", "notif")
CLICKS = [f"{root}/botanica/Button/Magnetic, Button ({k}).wav" for k in (5, 6, 4, 13, 10, 11)]
WHOOSH = [f"{root}/prisfx_whoosh/{n}" for n in ("Short Airy Whoosh.wav", "Quick Reverb Whoosh.wav", "Woosh 02.wav",
                                                 "Smooth Cinematic Whoosh.wav", "Short Whoosh 2.mp3")]
CAMERA = [f"{root}/prisfx_shutter/{n}" for n in ("Shutter 5Dm4.mp3", "Shutter Zenit.mp3", "camera-shutter-6305.mp3")]
for f in CLICKS + WHOOSH + CAMERA:
    assert os.path.exists(f), f

res = json.load(open(resolved_path, encoding="utf-8"))
res = res["cues"] if isinstance(res, dict) else res
bad, got = {}, {}
for c in res:
    name = os.path.basename(c.get("file", "")).lower()
    key = (round(c["t"], 3), c.get("label", ""))
    if any(w in name for w in BAD):
        bad[key] = name
    elif c.get("file") and not c.get("_layer"):
        got.setdefault(key, c)
sheet = json.load(open(cues_path, encoding="utf-8"))
k = {"click": 0, "whoosh": 0, "camera": 0}
fixed = []
pinned = 0
for c in sheet["cues"]:
    label = c.get("label", "")
    key = (round(c["t"], 3), label)
    if tame is not None and abs(c["t"] - tame) < 0.01 and label.startswith("hit"):
        c["max_dur"] = 0.45
        c["gain_db"] = round(c.get("gain_db", 0.0) - 7.0, 1)
        fixed.append(f"{c['t']:.3f} {label}: cut to 0.45 s, 7 dB lower (under his first words)")
    if key not in bad:
        r = got.get(key)
        if r and "file" not in c:
            c["file"] = r["file"]
            for f in ("pitch", "slice", "anchor"):
                if r.get(f) is not None:
                    c[f] = r[f]
            c.pop("pick", None)
            c.pop("id", None)
            pinned += 1
        continue
    kind = "click" if label.startswith(("click", "tick", "key")) else "camera" if label.startswith("camera") else "whoosh"
    pool = {"click": CLICKS, "whoosh": WHOOSH, "camera": CAMERA}[kind]
    c["file"] = pool[k[kind] % len(pool)]
    k[kind] += 1
    c.pop("pick", None)
    c.pop("id", None)
    fixed.append(f"{key[0]:.3f} {label}: {bad[key]} -> {os.path.basename(c['file'])}")
json.dump(sheet, open(cues_path, "w", encoding="utf-8"), indent=1)
print(f"{pinned} cues pinned to their first mix's files; {len(fixed)} changed:")
print("\n".join(fixed))
