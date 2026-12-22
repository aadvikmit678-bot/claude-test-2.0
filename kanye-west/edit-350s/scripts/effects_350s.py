#!/usr/bin/env python3
"""The user's clip without its voice: only its own effects, so the voiceover is not heard twice on the timeline.

    python3 effects_350s.py CLIP VOICEOVER OUT.wav

The clip was cut to the project's own voiceover, so the voice in it is known: it is found to the sample, then
clip = G(f, t) * voice + effects is solved for the effects, with the gain G followed slowly over time and frequency.
The effects come out at the balance they had against the voice in the clip.
"""
import subprocess
import sys
import wave

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.signal import fftconvolve, istft, stft

SR, N, H = 48000, 2048, 512
clip, vo, out = sys.argv[1:4]


def rd(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)


T = lambda x: stft(x, SR, nperseg=N, noverlap=N - H, boundary="zeros", padded=True)[2]
smooth = lambda z, sf, st: gaussian_filter(z.real, (sf, st)) + 1j * gaussian_filter(z.imag, (sf, st))
c, v = rd(clip), rd(vo).mean(1)
at = int(np.argmax(fftconvolve(v, c.mean(1)[::-1]))) - (len(c) - 1)                     # where the clip starts in the voiceover
V = v[at:at + len(c)]; VV = T(V); res = np.zeros_like(c); gains = []
for ch in (0, 1):
    Y = T(c[:, ch]); w = np.ones(Y.shape)
    for _ in range(7):                                                                  # bins with an effect on top of the voice count less, so G is the voice's own gain
        G = smooth(Y * VV.conj() * w, 6, 14) / (gaussian_filter(np.abs(VV) ** 2 * w, (6, 14)) + 1e-9); w = 1 / (1 + (np.abs(Y - G * VV) / (.35 * np.abs(G * VV) + 1e-6)) ** 2)
    S = Y - G * VV; r = np.abs(S) / (np.abs(G * VV) + 1e-7); S *= np.clip((gaussian_filter(r, (1, 1.2)) - .10) / .30, 0, 1)      # a few percent of the voice is left: pull those bins down
    x = istft(S, SR, nperseg=N, noverlap=N - H)[1][:len(c)]; res[:len(x), ch] = x; gains.append(np.abs(G))
loud = np.abs(VV) > np.percentile(np.abs(VV), 80); g = float(np.median(np.concatenate([x[loud] for x in gains]))); res /= g
with wave.open(out, "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(res, -1, 1) * 32767).round().astype("<i2").tobytes())
print("clip starts at %.4f s of the voiceover; its voice is %.2f x the project's; effects peak at %.2f" % (at / SR, g, np.abs(res).max()))
