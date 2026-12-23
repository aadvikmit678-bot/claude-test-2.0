"""The film's music track: the user's song and the user's own mix, laid under the current cut.
usage: python3 music.py SONG.mp3 UPLOAD.mp4 OLD_FILM.mp4 OUT.flac
SONG       "Black Skinhead (Instrumental)", the user's file. Their mix plays it from 9.5536 s on, 11.6 dB down (found by lining the two up), so everything up to the second riser comes from here, clean
UPLOAD     their own version of the film with music, 93 frames of concert shots put in at frame 2294
OLD_FILM   the same film without music (v5): its sound is known to the sample, so it is subtracted, bin by bin; what stays is their music (the risers, the second and third track, the quote over the concert shots)
The track, in the film's own time:
  0 - 7.667       the opening on the beat (edit-cold-open/scripts/build_beat.py): his lines over the song's quiet start, the ten hits and the four and four at full level under the reel, the drop on the cut to "From Rapping"
  7.667 - 13.867  the song from its first hit, going down to the user's level under the voice. The drums gallop, three hits a beat at 0, 0.139 and 0.296 s; two of them go out where the pause after "sneaker line" was cut,
                  so that the step across the join is one the pattern has anyway. The 68 ms by which the drop now sits closer to the cut than in their mix are spread over the four rests before that join
  13.867 on       to the sample as in their mix: the riser into "And every time", the quote, the silence under "you're a fan of yourself", the last track from "But" (3 frames of silence before it are out)"""
import subprocess, sys
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.signal import istft, stft
SONG, UP, OLD, OUT = sys.argv[1:5]; SR, F, W, H = 48000, 1600, 2048, 512
INS, LEN = 2294, 93                                                         # the concert shots in the upload: first frame, frames
N, DROP, BUT = 2743, 230, 2207                                              # frames of the film; the cut to "From Rapping"; the first frame behind the concert shots
LATE = 9.5536; BED = -11.6; C, D = 180 * F, 183 * F                         # where the song starts in the upload; its level there; film = upload minus this many samples, before and after "But"
BEAT = 60 / 130; T0 = DROP / 30; T1 = T0 - 14 * BEAT; T2 = T0 - 6 * BEAT     # the first hit of the opening, and of its second passage
pcm = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
song = pcm(SONG); out = np.zeros((N * F, 2)); s_ = lambda t: int(round(t * SR))


def put(x, at, a, b, fa=.01, fb=.01, gain=((0, 0.),)):                      # x so that its sample `at[0]` falls on film time at[1]; heard from a to b (film seconds), with equal-power fades, at a level in dB drawn over film time
    i = np.arange(max(0, s_(a)), min(len(out), s_(b))); t = i / SR; g = np.ones(len(i))
    if fa: g *= np.sin(np.clip((t - a) / fa, 0, 1) * np.pi / 2)
    if fb: g *= np.cos(np.clip((t - (b - fb)) / fb, 0, 1) * np.pi / 2)
    j = i - s_(at[1]) + at[0]; ok = (j >= 0) & (j < len(x)); g *= 10 ** (np.interp(t, *zip(*gain)) / 20); out[i[ok]] += x[j[ok]] * g[ok, None]


h1, h2 = s_(3.866), s_(7.555); HUM, HIT = ((0, -8.),), ((0, -1.),)            # the first hit of the ten, of the four and four (seconds of the song, measured on its spectrum); the levels of the opening
put(song, (h1, T1), 0, T1 - .004, .08, .006, HUM); put(song, (h1, T1), T1 - .010, 3.0, .006, .30, HIT)                                   # "Everybody want to know" over the last bars of the song's own start, then its ten hits
put(song, (h1, T2), 2.68, T2 - .004, .32, .006, HUM); put(song, (h2, T2), T2 - .010, 6.74, .006, .34, HIT)                                # "what I would do if I didn't win", then four and four
put(song, (h1, T0), 6.42, T0 - .004, .32, .006, HUM)                                                                                 # "I guess we'll never know" runs into the drop
# from the drop to the cut pause: five pieces, each a little later than the one before
JOIN = (19.873 - .006) - C / SR; hold = JOIN - (T0 + (19.550 - .006 - LATE) - h1 / SR); step = hold / 4; REST = (5.50, 7.34, 8.27, 9.20); edge = [T0 - .010] + [T0 + r - h1 / SR + (k + .5) * step for k, r in enumerate(REST)] + [JOIN]
DUCK = ((T0, -4.5), (T0 + .25, -6.), (T0 + 1.0, BED), (999, BED))
for k in range(5): put(song, (h1, T0 + k * step), edge[k] - (.012 if k else 0), edge[k + 1] + (.012 if k < 4 else .005), .024 if k else .006, .024 if k < 4 else .010, DUCK)
print("first hit %.4f s, second passage %.4f s, drop %.4f s; join %.4f s, each rest %.1f ms longer" % (T1, T2, T0, JOIN, step * 1000))
# the user's own mix without the film
u, f = pcm(UP), pcm(OLD); k = np.zeros_like(u); k[:INS * F] = f[:INS * F]; r = f[INS * F:][:len(u) - (INS + LEN) * F]; k[(INS + LEN) * F:][:len(r)] = r
S = lambda x: stft(x, SR, nperseg=W, noverlap=W - H, boundary="zeros", padded=True)[2]; sm = lambda z: gaussian_filter(z.real, (5, 10)) + 1j * gaussian_filter(z.imag, (5, 10)); m = np.zeros_like(u); a0 = s_(36.0)
for c in (0, 1):
    Y, V = S(u[a0:, c]), S(k[a0:, c]); w = np.ones(Y.shape)
    for _ in range(6): G = sm(Y * V.conj() * w) / (gaussian_filter(np.abs(V) ** 2 * w, (5, 10)) + 1e-9); w = 1 / (1 + (np.abs(Y - G * V) / (.35 * np.abs(G * V) + 1e-6)) ** 2)
    x = istft(Y - G * V, SR, nperseg=W, noverlap=W - H)[1][:len(u) - a0]; m[a0:a0 + len(x), c] = x
a, b = INS * F, (INS + LEN) * F; m[a + 480:b - 480] = u[a + 480:b - 480]    # nothing of the film sounds under the concert shots: their own sound as it is
SWAP = 37.35 - C / SR                                                       # just before the second riser their mix takes over from the song: the same music on the same sample
put(song, (0, LATE - C / SR), JOIN - .005, SWAP + .06, .010, .12, ((0, BED),)); put(m, (0, -C / SR), SWAP - .06, BUT / 30 + .005, .12, .010); put(m, (0, -D / SR), BUT / 30 - .005, N / 30, .010, 0)
print("level %.3f" % np.abs(out).max())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "volume=-3dB", "-c:a", "flac", "-sample_fmt", "s32", OUT], input=out.astype(np.float32).tobytes(), check=True); print("wrote", OUT, "(3 dB down, so that nothing clips)")
