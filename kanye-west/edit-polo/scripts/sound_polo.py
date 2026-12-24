"""Effects of "in a pink polo ... not him": assets/audio/sfx-polo.wav, 114 frames.
usage: python3 sound_polo.py SHUTTER.wav        times are frames of build_polo.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../lib"))
from sfx import *
A = os.path.dirname(os.path.abspath(__file__)) + "/../assets/audio/"
m = Mix(114, sys.argv[1])
m.click(21, -18); m.flash(35); m.click(51, -19, 1.1); m.click(62, -18, .95)                                                                     # the cuts
m.put(load(BACK, 1.25, hp=160), 85, -18); m.flash(81, -16); m.ticks((88,), -24); m.ticks((93, 94, 96, 98), -19, 1.05)                           # back to the card, it blinks over to him
m.flash(108); m.put(load(QUICK, .95, hp=160), 111, -18)
m.save(A + "sfx-polo.wav")
