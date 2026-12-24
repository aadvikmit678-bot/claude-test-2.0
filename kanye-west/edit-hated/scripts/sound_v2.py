"""Effects of the opening, version 2: assets/audio/sfx-v2.wav, 10.8 s. As sparing as the reel: air when the card drops back, dry ticks while pictures flicker, a shutter on the split flashes.
usage: python3 sound_v2.py SHUTTER.wav        times are frames of build_v2.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../lib"))
from sfx import *
A = os.path.dirname(os.path.abspath(__file__)) + "/../assets/audio/"
m = Mix(324, sys.argv[1])
m.flash(1, -17); m.put(load(LOW, 1.1, hp=160), 6, -19); m.ticks((4, 6, 10, 13, 16, 19, 23, 25, 29, 31, 35, 38, 41, 45), -23)                       # the card drops back, the pictures change
for f, d in ((14, -21), (18, -20), (30, -18), (32, -18), (44, -18)): m.click(f, d, 1.15)                                                       # THE, MOST, HATED, MAN blink in
m.flash(52); m.ticks((55,), -23); m.flash(59, -17)
m.click(72, -20, 1.1); m.put(load(QUICK, 1.1, hp=200), 75, -21); m.ticks((75,), -24)                                                          # "industry": the card swells and is gone
m.flash(89); m.put(load(AIR, 1.05, hp=160), 92, -19); m.ticks((92, 105), -21)                                                                 # the wall of thumbnails runs up, Kanye, West
m.flash(119); m.ticks((121,), -23); m.put(load(QUICK, 1.25, hp=200), 126, -21); m.click(140, -21, 1.2); m.ticks((138, 151), -25)              # college, dropout, who
m.flash(155); m.ticks((157, 160, 162, 164), -24); m.flash(166, -17); m.put(load(LOW, 1.0, hp=160), 168, -21)                                   # the wall of nine opens
m.ticks((167, 169, 171, 172, 173, 175, 177, 178, 179, 181, 182), -24, 1.1); m.ticks((187, 189, 190, 191, 193, 194, 195), -26, 1.1); m.ticks((199, 200, 202, 204, 205, 207, 208, 209), -27, 1.1); m.ticks((212, 213, 216, 217), -25)
m.flash(219); m.put(load(LOW, 1.15, hp=160), 223, -21); m.ticks((225, 227, 230, 231, 233, 234, 236, 237), -27, 1.1)                            # Music
m.ticks((241, 242, 243, 245, 246, 248), -24, 1.1); m.ticks((261, 262, 263, 265, 266, 267, 268), -24, 1.1)                                      # fashion, stadiums
m.put(load(BACK, 1.3, hp=160), 283, -21); m.ticks((283, 285, 286, 287, 288, 290, 291, 292, 293, 294, 295, 296), -23, 1.1); m.click(298, -17, 1.05); m.ticks((299, 301), -23); m.flash(323, -16)
m.save(A + "sfx-v2.wav")
