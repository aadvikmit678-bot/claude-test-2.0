"""Effects of the opening: assets/audio/sfx-hated.wav, 12 s. As sparing as the reel: air when the card drops back, dry ticks while pictures flicker, a shutter on the split flashes.
usage: python3 sound_hated.py SHUTTER.wav        times are frames of build_hated.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../lib"))
from sfx import *
A = os.path.dirname(os.path.abspath(__file__)) + "/../assets/audio/"
m = Mix(360, sys.argv[1])
m.flash(1, -17); m.put(load(LOW, 1.1, hp=160), 6, -19); m.ticks((4, 6, 10, 13, 16, 19, 23, 25, 29, 31, 35, 38, 41, 45), -23)                       # the card drops back, the portraits change
for f, d in ((14, -21), (18, -20), (30, -18), (32, -18), (44, -18)): m.click(f, d, 1.15)                                                       # THE, MOST, HATED, MAN blink in
m.flash(52); m.ticks((55,), -23); m.flash(59, -17); m.ticks((62,), -23)
m.click(72, -20, 1.1); m.put(load(QUICK, 1.1, hp=200), 75, -22); m.ticks((75,), -24)                                                          # "industry": the card swells
m.flash(97); m.put(load(AIR, 1.05, hp=160), 100, -19); m.ticks((105, 118), -21)                                                               # the wall of thumbnails runs up, Kanye, West
m.flash(143); m.ticks((145, 147), -23); m.put(load(QUICK, 1.25, hp=200), 151, -21); m.click(164, -21, 1.2); m.ticks((162, 176), -25)
m.flash(179); m.ticks((184, 186, 188), -24); m.flash(190, -17); m.put(load(LOW, 1.0, hp=160), 192, -21)                                         # the wall of nine opens
m.ticks((191, 193, 195, 196, 197, 199, 201, 202, 203, 205, 206), -24, 1.1); m.ticks((217, 219, 220, 222, 224, 226, 227), -26, 1.1); m.ticks((234, 236, 238, 240, 243, 244), -27, 1.1); m.ticks((252, 254), -24)
m.flash(257); m.put(load(LOW, 1.15, hp=160), 261, -21); m.ticks((265, 267, 272, 273), -27, 1.1)                                                # Music
m.ticks((281, 282, 283, 284, 286, 287), -24, 1.1); m.ticks((299, 300, 301, 302, 303, 304, 305), -24, 1.1)                                      # fashion, stadiums
m.put(load(BACK, 1.3, hp=160), 321, -21); m.ticks((322, 325, 326, 329, 330, 331, 332), -23, 1.1); m.click(333, -17, 1.05); m.ticks((334, 336), -23); m.flash(359, -16)
m.save(A + "sfx-hated.wav")
