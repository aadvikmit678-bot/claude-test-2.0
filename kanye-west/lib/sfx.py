"""Placing recorded sounds on frames: a small mixer for the parts' own effects (no voice, no music). Used by edit-hated, edit-2002 and edit-polo.
Sounds: the shutter is made with earshot ("a camera shutter"), the rest come from the sound-effects and ghost-editor skill libraries. Only dry ticks, shutters and air: no drum-like hits (the user took them out)."""
import os, subprocess, wave
import numpy as np
S = "/root/.claude/skills/sound-effects/sfx/"; G = "/root/.claude/skills/ghost-editor/library/sfx/"; SR = 48000; cache = {}
SWOOSH, AIR, LOW, QUICK = S + "transition/fs-786514-swoosh-v2.ogg", S + "transition/fs-683096-woosh.ogg", S + "whoosh/fs-169867-swoosh.ogg", S + "whoosh/fs-683101-quick-woosh.ogg"
TICK, TOCK, BACK = S + "tick/fs528561.ogg", S + "tick/fs721514.ogg", G + "cc0-whoosh-reverse.wav"


def load(p, rate=1.0, lp=None, hp=None):
    k = (p, rate, lp, hp)
    if k not in cache:
        f = ["aresample=%d" % SR] + (["asetrate=%d" % (SR * rate), "aresample=%d" % SR] if rate != 1 else []) + (["highpass=f=%d" % hp] if hp else []) + (["lowpass=f=%d" % lp] if lp else [])
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", ",".join(f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); cache[k] = x / np.abs(x).max()
    return cache[k]


class Mix:
    def __init__(self, frames, shutter): self.n = frames * SR // 30; self.m = np.zeros((self.n, 2), np.float64); self.shut = shutter

    def put(self, x, frame, db, dur=None, fade=.03, pan=0.):
        """The loudest 10 ms of the sound land on the frame."""
        x = (x[:int(dur * SR)] if dur else x).copy(); n = min(int(fade * SR), len(x) // 2); x[-n:] *= np.linspace(1, 0, n)[:, None]; e = np.convolve((x ** 2).sum(1), np.ones(480), "same"); i = int(frame / 30 * SR) - int(np.argmax(e)); j = max(0, -i); i = max(i, 0); m = min(len(x) - j, self.n - i)
        if m > 0: self.m[i:i + m] += x[j:j + m] * 10 ** (db / 20) * np.array([1 - max(pan, 0), 1 + min(pan, 0)])

    def flash(self, f, db=-15, r=1.): self.put(load(self.shut, r), f + .8, db, dur=.22)
    def click(self, f, db=-19, r=1.): self.put(load(self.shut, r), f + .3, db, dur=.13)
    def ticks(self, fs, db=-22, r=1.05):
        for i, f in enumerate(fs): self.put(load(TICK, r + (.03 if i % 2 else 0.)), f, db, dur=.08, pan=.18 * (-1) ** i)

    def save(self, path):
        m = self.m * 10 ** (-2.0 / 20); pk = np.abs(m).max(); m = np.tanh(m / .9) * .9; k = int(.02 * SR); m[-k:] *= np.linspace(1, 0, k)[:, None]
        with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32767).astype("<i2").tobytes())
        print(os.path.basename(path), "%.4f s, peak %.1f dB" % (self.n / SR, 20 * np.log10(pk)))
