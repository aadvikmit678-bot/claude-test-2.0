"""Pin version A r6's sound palette into a real-sfx cue sheet (after from_cues.py): every cue gets a chosen file from
the user's SFX Drive packs instead of the skill's varied auto-pick, so the film keeps one family per kind of moment
("clean, intentional, cohesive"). Typing keeps the keystrokes from_cues.py cut out of the real keyboard recording.

usage: python3 -I tools/sfx_pin.py SHEET.json LIBRARY_ROOT
LIBRARY_ROOT holds the packs as downloaded from the Drive folder "SFX": botanica/ (Botanica v4), prisfx_hits/
(PRISFX Pack/Hits), prisfx_shutter/ (PRISFX Pack/Camera Shutter)."""
import json
import os
import sys

sheet, root = sys.argv[1], sys.argv[2]
B = "botanica"
CLICKS = [f"{B}/Button/Magnetic, Button ({k}).wav" for k in (5, 6, 4, 13)]      # one dry tick, four takes in turn
TICK = f"{B}/Countdown & List/Mini list (one shot).wav"                       # the counters' steps
DM = f"{B}/Transition/Whoosh/Deep, Mini, Whoosh"
QW = "prisfx_quickwhoosh/Quick Whoosh"
OV = os.environ.get("OPENVERSE_SFX", "/dev/shm/sfxlib_ov")   # CC0 Freesound sounds found through Openverse:
# whoosh.wav by LloydEvans09 (freesound.org/s/332003), Whoosh 1 by Kinoton (freesound.org/s/427823)
WHOOSH_AT = {   # every whoosh its own take, one soft warm family across both packs (real-sfx round 1: 13 takes of one
    2.6333: f"{QW} (91).mp3",                       # recording family read as one sound): the cut to the B-roll
    9.3667: "prisfx_whoosh/clean-fast-swooshaiff-14784.mp3",   # "greatest", its white flash
    13.70: f"{OV}/swoosh_transition/whoosh.wav_26ab3948.mp3",   # the flash into "$1 billion" (Openverse CC0)
    15.7333: "prisfx_whoosh/29 Swing A.wav",        # out of the oracle clip
    22.25: f"{DM} (6).wav",                         # the bloom into the job scene
    33.3167: f"{QW} (92).mp3",                      # the bloom into the user's mill clip
    35.6667: "prisfx_whoosh/29 Swing A.wav",        # cut to the paper ("a failing")
    36.6833: f"{DM} (13).wav",                      # the full-frame "textile mill"
    38.05: f"{QW} (126).mp3",                       # the wall's white frame
    48.40: f"{OV}/swoosh_transition/Whoosh_1_34ba7605.mp3",     # the counter's white flash (Openverse CC0)
    53.7833: f"{DM} (5).wav",                       # the bloom into the song question
    61.85: "prisfx_whoosh/Fast Whoosh.wav",         # out to "Through all of it"
    77.3333: "prisfx_whoosh/Short Airy Whoosh.wav",  # the white flash into "he pledged"
    86.9667: f"{QW} (97).mp3",                      # into the last section
}
RISER = f"{B}/Transition/Risers/Riser Granular (1).wav"
GLITCHES = [f"{B}/Glitch & Flicker/Glitch, Flicker, Text  ({k}).wav" for k in (19, 14, 17)]
SHUTTER = "prisfx_shutter/Shutter 5Dm4.mp3"
LIFT = 4.0          # dB on the small sounds (clicks, ticks, glitches, shutter) after round 1
HITS = {7.9667: "prisfx_hits/Impact 02.wav",          # the title ("Warren Buffett")
        34.3167: "prisfx_hits/Hit 1.mp3",             # BERKSHIRE HATHAWAY
        38.05: "prisfx_hits/Cinematic Hit 1.wav",     # "trillion-dollar empire"
        50.60: "prisfx_hits/Impact 02.wav",           # "$600 million"
        78.2167: "prisfx_hits/Hit 1.mp3",             # "99%"
        100.2667: "prisfx_hits/Cinematic Hit 1.wav"}  # the end card

R7_AFTER, R7_D = 42.016667, 25 / 60          # r7: the second "Charlie" out; the times above are r6's


def r7(t):
    return round(t - R7_D, 4) if t >= R7_AFTER else t


WHOOSH_AT = {r7(k): v for k, v in WHOOSH_AT.items()}
HITS = {r7(k): v for k, v in HITS.items()}
s = json.load(open(sheet, encoding="utf-8"))
n_click = n_glitch = 0
for c in s["cues"]:
    label, pick = c.get("label", ""), c.get("pick") or {}
    role = pick.get("role") or c.get("role")
    if "slice" in c and label == "key":                # typing: real keystrokes, keep
        continue
    if label.startswith("tick"):
        f = TICK
    elif label.startswith("click"):
        f = CLICKS[n_click % len(CLICKS)]
        n_click += 1
    elif label.startswith("whoosh"):
        k = min(WHOOSH_AT, key=lambda x: abs(x - c["t"]))
        if abs(k - c["t"]) > 0.05:
            sys.exit(f"no whoosh chosen for {c['t']}")
        f = WHOOSH_AT[k]
    elif label.startswith("riser"):
        f = RISER
    elif label.startswith("glitch"):
        f = GLITCHES[n_glitch % len(GLITCHES)]
        n_glitch += 1
    elif label.startswith("camera"):
        f = SHUTTER
    elif label.startswith("hit"):
        f = HITS[min(HITS, key=lambda k: abs(k - c["t"]))]
        c["max_dur"] = 2.4 if c["t"] > 100 else 1.8
        c["highpass"] = 140                 # real-sfx round 1: their sub piled onto the bass already there
    else:
        sys.exit(f"no palette for cue {c}")
    path = os.path.join(root, f)
    if not os.path.exists(path):
        sys.exit(f"missing: {path}")
    c["file"] = path
    if label.startswith("whoosh") and min(abs(c["t"] - x) for x in (22.25, r7(77.3333))) < 0.02:
        c["gain_db"] = round(c.get("gain_db", 0.0) + 3.0, 1)     # round 2: the weakest against the film around them
    if label.startswith(("click", "tick", "glitch", "camera")):     # round 1: half of them sat 30 dB under the film
        c["gain_db"] = round(c.get("gain_db", 0.0) + LIFT, 1)
    c.pop("pick", None)
    c.pop("id", None)
# the user's mill clip's own effects are not a cue: they are in the base the sheet plays over
# (prep.py writes mix_v3a_base_clipsfx.wav with BUFFETT_STEMS), so nothing levels or ducks them
s["cues"] = [c for c in s["cues"] if c.get("label") != "user clip sfx"]
json.dump(s, open(sheet, "w", encoding="utf-8"), indent=1)
print(f"pinned {len(s['cues'])} cues ({n_click} clicks, {n_glitch} glitches)")
