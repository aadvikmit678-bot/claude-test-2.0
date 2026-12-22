"""Sound effects for "Nike said no to royalties": assets/audio/sfx-nike.wav, 1.6 s. The same sounds in the same places as in the adidas / Yeezy part: pops as the
pieces fly in, a hit on the mark, a shutter on each picture, a whoosh and a hit on the burst.   usage: python3 sound_nike.py EARSHOT_DIR"""
import os, re, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE + "/../../edit-yeezy/scripts/sound_yeezy.py").read()
head = src[:src.index("for t, r in ((.02, 1.)")].replace("N = int(93 / 30 * SR)", "N = int(48 / 30 * SR)"); exec(compile(head, "sound_yeezy.py", "exec"))      # its loader, its mixer and its burst
for i, (t, p) in enumerate(((.02, -.5), (.055, .5), (.10, 0.))): put(load(S + "pop/fs-824189-pop-in-sfx.ogg", 1 + .12 * i), t, -17, pan=p)
put(load(wsh, 1.6), .10, -15, pre=.08); put(load(soft, 1.05), .15, -8); put(load(hit, 1.1), .14, -14, dur=.4, fade=.2)
put(load(shut, 1.08), .445, -14, dur=.2); put(load(shut, 1.), .635, -14, dur=.2); burst(.625, 1.); put(load(soft, .8), .64, -7)
put(load(S + "tick/fs528561.ogg", .8), .787, -25, pan=.25); put(load(S + "tick/fs528561.ogg", .9), .857, -23, pan=.25)
mix *= 10 ** (-2.5 / 20); pk = np.abs(mix).max(); mix = np.tanh(mix / .9) * .9; k = int(.08 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]
with wave.open(HERE + "/../assets/audio/sfx-nike.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
print("%.3f s, peak before limiting %.2f" % (N / SR, pk))
