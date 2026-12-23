"""The user's background music, taken out of their own mix and laid under the shorter cut.
usage: python3 music.py UPLOAD.mp4 OLD_FILM.mp4 OUT.flac
UPLOAD     their video: the old film with the music under it and 93 frames of concert shots put in at frame 2294
OLD_FILM   the same film without music (v5): its sound is known to the sample, so it is subtracted, bin by bin; what stays is the music
The cut film lost 8 frames before "From rapping", 10 after "sneaker line" and 3 behind the concert shots. The music follows in four pieces, each locked to the picture and the voice as the user had it:
  A  to the cut to rapping      the riser still stops on "I guess"
  B  to the pause               the beat drops 2 frames after the hard cut (theirs: 2.6 after "From"). The drums gallop, three hits a beat (130 a minute) at 0, 0.139 and 0.296 s. Two hits go out at the pause:
                                from just before a second hit to just before the next first one, so the step across the join is one the pattern has anyway
  C  to the end of the quote    to the sample as in their video: the riser into "And every time", "If you're a Kanye West fan", the silence under "you're a fan of yourself"
  D  from "But" to the end      the same; the 3 frames go out of the silence before it"""
import subprocess, sys
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.signal import istft, stft
UP, OLD, OUT = sys.argv[1:4]; SR, F, W, H = 48000, 1600, 2048, 512
INS, LEN = 2294, 93                                                         # the concert shots in the upload: first frame, frames
FRAMES = 2667; CUT, BUT = 154 * F, 2131 * F                                 # frames of the new film; the hard cut to rapping; the first frame behind the concert shots
A = 238 * F; C = 256 * F; D = 259 * F; GAP = 60 / 130 - .139; B = C - round(GAP * SR)     # new film = upload minus this many samples
START, DROP, HIT = 11.08, 13.414, 19.873                                    # where the music comes in, the first hit of the beat, and the first hit of a beat just before the pause ends (upload seconds)
pcm = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
u, f = pcm(UP), pcm(OLD); k = np.zeros_like(u); k[:INS * F] = f[:INS * F]; r = f[INS * F:][:len(u) - (INS + LEN) * F]; k[(INS + LEN) * F:][:len(r)] = r
S = lambda x: stft(x, SR, nperseg=W, noverlap=W - H, boundary="zeros", padded=True)[2]; sm = lambda z: gaussian_filter(z.real, (5, 10)) + 1j * gaussian_filter(z.imag, (5, 10)); m = np.zeros_like(u)
for c in (0, 1):
    Y, V = S(u[:, c]), S(k[:, c]); w = np.ones(Y.shape)
    for _ in range(6): G = sm(Y * V.conj() * w) / (gaussian_filter(np.abs(V) ** 2 * w, (5, 10)) + 1e-9); w = 1 / (1 + (np.abs(Y - G * V) / (.35 * np.abs(G * V) + 1e-6)) ** 2)
    x = istft(Y - G * V, SR, nperseg=W, noverlap=W - H)[1][:len(u)]; m[:len(x), c] = x
a, b = INS * F, (INS + LEN) * F; m[a + 480:b - 480] = u[a + 480:b - 480]    # nothing of the film sounds under the concert shots: their own sound as it is
i = round(START * SR); m[:i] = 0; m[i:i + 2400] *= np.linspace(0, 1, 2400)[:, None]
P = round((HIT - .006) * SR) - C                                            # C comes in 6 ms before that hit
out = np.zeros((FRAMES * F, 2)); t = np.arange(FRAMES * F)


def piece(off, a, b, fa, fb):                                               # m, `off` samples earlier, from a to b, with equal-power joins of fa and fb samples centred on the ends
    i = np.arange(max(0, a - fa // 2), min(len(out), b + fb // 2)); g = np.ones(len(i))
    if fa: g *= np.sin(np.clip((i - (a - fa / 2)) / fa, 0, 1) * np.pi / 2)
    if fb: g *= np.cos(np.clip((i - (b - fb / 2)) / fb, 0, 1) * np.pi / 2)
    j = i + off; ok = (j >= 0) & (j < len(m)); out[i[ok]] += m[j[ok]] * g[ok, None]


piece(A, 0, CUT, 0, 1920); piece(B, CUT, P, 1920, 480); piece(C, P, BUT, 480, 480); piece(D, BUT, FRAMES * F, 480, 0)
print("beat on %.4f s (%.1f frames after the cut); %.4f s out at %.4f s (frame %.1f); level %.3f" % (DROP - B / SR, (DROP - B / SR) * 30 - 154, GAP, P / SR, P / F, np.abs(out).max()))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "volume=-3dB", "-c:a", "flac", "-sample_fmt", "s32", OUT], input=out.astype(np.float32).tobytes(), check=True); print("wrote", OUT, "(3 dB down, so that nothing clips)")
