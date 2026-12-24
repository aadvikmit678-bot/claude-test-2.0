"""Dry little sounds on exact frames. The loudest 10 ms of a sound land on the frame; one track for the whole scene, without the voice.
    m = Mix(360); m.flash(52); m.ticks((4, 6, 10, 13), -23); m.click(14, -21); m.air("air-low", 6, -19); m.save("effects.wav")
Levels are against full scale; then mix the finished track 7 to 16 dB under the voice. No whoosh where nothing moves, no low hits in an opening."""
import os, wave
from functools import lru_cache
import numpy as np
SR = 48000; SFX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sfx")


@lru_cache(None)
def load(name, rate=1., highpass=0):
    """rate: 1.1 is a tenth faster and higher. highpass: takes the rumble out, so that nothing booms (160 to 300 for air)."""
    with wave.open(name if os.path.exists(name) else os.path.join(SFX, name + ".wav")) as w: assert w.getframerate() == SR and w.getsampwidth() == 2, name; x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).astype(np.float64) / 32768
    x = x if x.shape[1] == 2 else np.repeat(x, 2, 1); n = len(x)
    if rate != 1: t = np.arange(0, n - 1, rate); x = np.stack([np.interp(t, np.arange(n), x[:, c]) for c in (0, 1)], 1)
    if highpass: f = np.fft.rfftfreq(len(x), 1 / SR); x = np.fft.irfft(np.fft.rfft(x, axis=0) * (f ** 4 / (f ** 4 + highpass ** 4))[:, None], len(x), axis=0)
    return x / max(np.abs(x).max(), 1e-9)


class Mix:
    def __init__(self, frames): self.n = frames * SR // 30; self.m = np.zeros((self.n, 2))

    def put(self, x, frame, db, dur=None, fade=.03, pan=0.):
        x = (x[:int(dur * SR)] if dur else x).copy(); n = min(int(fade * SR), len(x) // 2); x[-n:] *= np.linspace(1, 0, n)[:, None]; e = np.convolve((x ** 2).sum(1), np.ones(480), "same"); i = int(frame / 30 * SR) - int(np.argmax(e)); j = max(0, -i); i = max(i, 0); m = min(len(x) - j, self.n - i)
        if m > 0: self.m[i:i + m] += x[j:j + m] * 10 ** (db / 20) * np.array([1 - max(pan, 0), 1 + min(pan, 0)])

    def flash(self, f, db=-15, rate=1.): self.put(load("shutter", rate), f + .8, db, dur=.22)                             # a camera shutter on the split flash
    def click(self, f, db=-19, rate=1.): self.put(load("shutter", rate), f + .3, db, dur=.13)                             # shorter: a word that blinks in, a plain cut
    def air(self, name, f, db=-20, rate=1.1, highpass=160): self.put(load(name, rate, highpass), f, db)                    # only under a real, large move

    def ticks(self, frames, db=-22, rate=1.05):
        """Dry ticks for everything that flickers, a hair left and right in turn, all at one pitch."""
        for i, f in enumerate(frames): self.put(load("tick", rate + (.03 if i % 2 else 0.)), f, db, dur=.08, pan=.18 * (-1) ** i)

    def save(self, path):
        m = self.m * 10 ** (-2 / 20); m = np.tanh(m / .9) * .9; k = int(.02 * SR); m[-k:] *= np.linspace(1, 0, k)[:, None]
        with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32767).astype("<i2").tobytes())
        print("%s  %.2f s, peak %.1f dB" % (path, self.n / SR, 20 * np.log10(max(np.abs(m).max(), 1e-9))))
