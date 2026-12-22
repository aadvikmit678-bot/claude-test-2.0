"""The sound of the cold open: assets/audio/speech.wav (his words, cut like the picture) and assets/audio/sfx-cold.wav, 13.2 s each. No music.
usage: python3 sound_cold.py CLIP EARSHOT_DIR   (CLIP: the user's speech clip; earshot: shutter thump page .wav; the rest are recorded sounds from the sound-effects and ghost-editor skill libraries)
The speech comes gated: between his lines there is no sound at all, so cutting those gaps out leaves no trace. Its level is brought to the voiceover's (-20.9 LUFS), a shade over it."""
import os, re, subprocess, sys, wave
import numpy as np
CLIP, E = sys.argv[1:3]; S = "/root/.claude/skills/sound-effects/sfx/"; G = "/root/.claude/skills/ghost-editor/library/sfx/"; SR, F = 48000, 1600; N = 396 * F
HERE = os.path.dirname(os.path.abspath(__file__)); cache = {}
CUT = ((0, 3), (42, 64), (87, 152), (145, 258), (200, 325), (237, 389), (273, 437), (299, 475), (338, 586))                                   # as in build_cold.py


def write(name, x):
    p = os.path.join(HERE, "../assets/audio", name)
    with wave.open(p, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).round().astype("<i2").tobytes())
    return p


def lufs(p): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])


a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", CLIP, "-t", "22", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64); talk = np.zeros((N, 2)); r = 240
for (f, s), nxt in zip(CUT, [c[0] for c in CUT[1:]] + [396]): x = a[s * F:(s + nxt - f) * F].copy(); x[:r] *= np.linspace(0, 1, r)[:, None]; x[-r:] *= np.linspace(1, 0, r)[:, None]; talk[f * F:nxt * F] = x
write("speech.wav", talk); talk *= 10 ** ((-20.3 - lufs(write("speech.wav", talk))) / 20); print("speech", lufs(write("speech.wav", talk)), "LUFS, peak %.2f" % np.abs(talk).max())


def load(p, rate=1.0, a=0., b=None, lp=None, hp=None):
    k = (p, rate, a, b, lp, hp)
    if k not in cache:
        f = ["aresample=%d" % SR] + (["asetrate=%d" % (SR * rate), "aresample=%d" % SR] if rate != 1 else []) + (["highpass=f=%d" % hp] if hp else []) + (["lowpass=f=%d" % lp] if lp else [])
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a)] + (["-t", str(b - a)] if b else []) + ["-i", p, "-af", ",".join(f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy(); cache[k] = x / np.abs(x).max()
    return cache[k]


mix = np.zeros((N, 2))


def put(x, frame, db, peak=True, pan=0., dur=None, fade=.03):
    """`frame`: where the loudest 10 ms land (peak) or where the sound starts."""
    x = (x[:int(dur * SR)] if dur else x).copy(); n = min(int(fade * SR), len(x) // 2); x[-n:] *= np.linspace(1, 0, n)[:, None]
    e = np.convolve((x ** 2).sum(1), np.ones(480), "same"); i = int(frame * F) - (int(np.argmax(e)) if peak else 0); j = max(0, -i); i = max(i, 0); m = min(len(x) - j, N - i)
    if m > 0: mix[i:i + m] += x[j:j + m] * 10 ** (db / 20) * np.array([1 - max(pan, 0), 1 + min(pan, 0)])


swoosh, wsh, low, quick = S + "transition/fs-786514-swoosh-v2.ogg", S + "transition/fs-683096-woosh.ogg", S + "whoosh/fs-169867-swoosh.ogg", S + "whoosh/fs-683101-quick-woosh.ogg"
soft, boom, hit = S + "impact/kenney-impact-impactsoft-heavy-000.ogg", G + "cc0-deep-boom.wav", S + "impact/fs524817.ogg"; tick, tock, shut, back, page = S + "tick/fs528561.ogg", S + "tick/fs721514.ogg", E + "/shutter.wav", G + "cc0-whoosh-reverse.wav", E + "/page.wav"
snap = lambda f, db=-17, r=1.: put(load(shut, r), f + .6, db, dur=.2)                       # a shutter on a cut or a flash
word = lambda f, db=-15, r=1.: put(load(soft, r), f + .5, db)                               # a soft low knock under a word that arrives with light

snap(0, -12); put(load(boom, 1.1, lp=220), 3, -13, dur=1.2, fade=.6)
put(load(wsh, 1.15), 21, -17); word(24, -16, .95)                                           # opportunity slides in behind him
snap(42, -21, 1.2); word(61, -13)                                                           # game
for f, r in ((71, 1.), (73, 1.15), (75, .9)): put(load(tick, r), f, -17); put(load(tock, r), f + .4, -21)                                     # the blocks on the grid
word(71, -14, .85); put(load(quick, 1.2), 87, -21); word(99, -13, 1.05)                    # life, appreciate
for i, f in enumerate((121, 123, 125, 127)): snap(f, -17 + i * .8, 1.05 + .07 * i)          # four moments
word(121, -15)
for i, f in enumerate((130, 133, 136, 139, 142)): put(load(tock if i % 2 else tick, 1 + .06 * i), f, -16); put(load(page, 1.5), f + .5, -23, dur=.16)       # the pages turn under "moment"
snap(145, -21, 1.15); word(157, -13, 1.1); snap(163, -15); put(load(hit, .95), 164, -9)     # people, don't
put(load(low, 1.3), 171, -15, dur=1.3, fade=.4); put(load(wsh, .9), 171, -19); word(187, -12, .9)                                             # the wall, their moment
snap(200, -22, 1.2); put(load(hit, .8), 218, -12); word(218, -13, .85)                      # past
put(load(swoosh, .95), 234, -8); put(load(wsh, 1.1), 240, -15); word(244, -15)              # it whips away, Everybody
snap(247, -20, 1.1); snap(254, -21, 1.25); word(263, -13); snap(273, -21, 1.15)             # know
snap(286, -15, 1.1); put(load(hit, 1.05), 288, -11); word(288, -13, .9)                     # do
put(load(boom, .85, lp=150), 299, -12, dur=1.0, fade=.6); word(301, -20, 1.3); word(306, -20, 1.35); word(313, -17, 1.1)                      # on black
put(load(hit, .82), 326, -9); put(load(boom, .95, lp=200), 327, -9, dur=1.5, fade=1.0); word(326, -11, .8)                                    # win
put(load(back, 1.1), 361, -19); snap(361, -14)                                              # out of the silence
put(load(quick, .85), 374, -20, pan=-.4); word(374, -13, 1.05)                              # the trophy goes up, never
put(load(hit, .78), 383, -8); put(load(boom, 1.0, lp=210), 384, -7, dur=.45, fade=.25); word(383, -10, .8)                                     # know
mix[-4 * F:] *= np.linspace(1, 0, 4 * F)[:, None] ** 1.5; peak = np.abs(mix).max(); mix = np.tanh(mix / .72) * .72 if peak > .72 else mix
p = write("sfx-cold.wav", mix); print("effects", lufs(p), "LUFS, peak before limiting %.2f" % peak)
