"""Effects of the opening, version 3: assets/audio/sfx-v3.wav, 10.8 s. The user on version 2: "a lot of SFX, remove this beep SFX, I want exactly like reference".
The reel has a short breath of air at a change of scene and nothing else, so this has that too: no ticks, no clicks, no shutters.
usage: python3 sound_v3.py        times are frames of build_v3.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../lib"))
from sfx import *
A = os.path.dirname(os.path.abspath(__file__)) + "/../assets/audio/"
m = Mix(324, None)
m.put(load(LOW, 1.1, hp=160, lp=9000), 6, -21)                                        # the picture falls back to a card
for f, r, d in ((53, 1.25, -25), (90, 1.05, -23), (120, 1.2, -24), (156, 1.3, -26), (220, 1.1, -23), (285, 1.0, -23), (298, 1.2, -25)): m.put(load(AIR, r, hp=220, lp=9000), f + 1, d, dur=.6, fade=.2)      # each change of scene; 285: the wall opens
m.save(A + "sfx-v3.wav")
