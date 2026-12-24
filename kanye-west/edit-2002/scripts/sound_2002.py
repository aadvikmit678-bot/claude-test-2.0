"""Effects of "Back in 2002 ... Roc-A-Fella": assets/audio/sfx-2002.wav, 104 frames.
usage: python3 sound_2002.py SHUTTER.wav        times are frames of build_2002.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../lib"))
from sfx import *
A = os.path.dirname(os.path.abspath(__file__)) + "/../assets/audio/"
m = Mix(104, sys.argv[1])
for f in (3, 6, 9, 12, 15, 18, 22): m.ticks((f, f + 2), -23, 1.12)                                                                             # every card strobes in
m.put(load(QUICK, 1.05, hp=200), 45, -16)                                                                                                     # the card shoots off, the picture arrives
m.click(46, -23, 1.2); m.click(60, -16, .95); m.put(load(AIR, 1.5, hp=300), 56, -27)
m.ticks(range(67, 77), -21, 1.0); m.ticks((72, 86), -21, .95); m.put(load(BACK, 1.6, hp=300), 95, -26)                                          # tile by tile, "walks into", "Roc-A-Fella", the lines leave
m.flash(99.6, -15); m.click(102, -19, 1.1)
m.save(A + "sfx-2002.wav")
