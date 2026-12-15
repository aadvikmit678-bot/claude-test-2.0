"""The film's timeline after the v13 and v14 edits to the voice (all times in the ORIGINAL voiceover, s / frames).

The voiceover is the clock; every edit sits inside silence (measured: under -66 dB) except the splice:
  F  after "shirt."        cut 6 frames      v14, the user: "reduce the pause a bit after this" (old f222-227)
  A  after "24."           cut 9 frames      v13, the user: "That pause after 24 is very big."
  B  after "on earth?"     cut 8 frames      v13, the user: "After 'on Earth,' the pause should be paced a bit."
  C  after "Luckey."       cut 0.27 s        these two are the cuts inside the user's palmer_vr_60fps_v6 video,
  D  after "sucks,"        cut 0.16 s        measured sample-exactly: its sound is our voice with them removed
  E  before "At 21"        cut 0.02833 s     so that everything after the VR video moves a whole number of frames
  G  after "end."          cut 8 frames      v14, the user: "why is there such a long pause after this?" (f928-935)
  P  "building | weapons"  insert 8 frames   v14: the user's palmer-anduril-color now takes the montage's place from
                                             "and starts building" (21 frames) on; v15, the user: the pause before
                                             "weapons" was too long (27 frames), so 8, and their piece is 29 frames
  W  after "weapons."      insert 6 frames   v15, the reviewer (Frame.io on v14): "blast moment should stay a lil
                                             longer on screen cuz of its build up before": the strike holds 23 frames
  H  after "again."        cut 7 frames      v14, the user: "Remove that pause ... bring the other clip earlier"
  Q  "toe to toe with"     splice            Palmer's own words from the user's Origin Media video (music removed):
                                             "Northrop Grumman, Lockheed Martin, and Boeing." + "And guess what? We
                                             beat all of them." in place of the narrator's 4.833 s

Scenes are still written on the original frames (their words come from words.json); each is placed on the new
timeline by SHIFT (new start - old start). Some are written on new frames: the user's VR video ('svr'), the user's
2 s clip ('s14x') and the user's ending ('utail').
"""
FPS = 24
P_LEN = 8                         # frames inserted before "weapons" (v14: 27)
W_LEN = 6                         # frames inserted after "weapons." (v15): the blast holds longer
OPS = [  # (kind, original time s, length s[, new length s])
    ('cut', 222 / 24, 6 / 24),        # F
    ('cut', 11.465, 0.375),           # A: 9 frames, silence between "24." (ends 11.443) and the montage (11.84)
    ('cut', 22.58333, 0.33333),       # B: 8 frames, silence after "earth?" (ends 22.367)
    ('cut', 24.57667, 0.27),          # C
    ('cut', 28.58667, 0.16),          # D
    ('cut', 32.25, 0.02833),          # E
    ('cut', 928 / 24, 8 / 24),        # G: "end." ends at old f926.2
    ('insert', 1153 / 24, P_LEN / 24),   # P: between "building" (ends 48.014) and "weapons"
    ('insert', 1170 / 24, W_LEN / 24),   # W: after "weapons." (ends 48.495), at the strike's last frame (old f1170)
    ('cut', 1296 / 24, 7 / 24),       # H: "again." ends at old f1293.0, "Built" starts at f1305.0
    ('splice', 66.563, 4.833, 4.69),  # Q
]
L11_OFF = 32.333                                # the user's l11-l29-v3: its t = VO - 32.333 up to the bite
# the bite: (source, from s, to s) in the user's Origin Media video (palmer-src/user_v14/orgn_media_0-60s.mp4)
BITE = [('orgn', 0.86, 3.72), ('orgn', 6.45, 8.28)]
BITE_AFTER = 38.03                              # the user's clip resumes here ("Peter Thiel's ..."), our voice at 71.396


def new_t(t):
    """an original voiceover time -> the new time (a time inside a cut goes to the cut's start)"""
    d = 0.0
    for op in OPS:
        kind, t0, n = op[:3]
        if kind == 'cut':
            if t >= t0 + n:
                d -= n
            elif t > t0:
                d -= t - t0
        elif kind == 'insert':
            if t >= t0:
                d += n
        elif kind == 'splice':
            cn = op[3]
            if t >= t0 + n:
                d += cn - n
            elif t > t0:
                d += (t - t0) * (cn / n - 1)
    return t + d


def newf(f):
    """an original frame -> the new frame"""
    return new_t(f / FPS) * FPS


def _shift(f):
    return round(newf(f) - f)


# where each scene goes: new start = old start + SHIFT[sid]
SHIFT = {'s1': 0, 's2': 0, 's3': 0,
         's4': _shift(228), 's5': _shift(285), 's6': _shift(384), 's7': _shift(458),
         'u11': _shift(777), 's12': _shift(881), 'u13': _shift(936), 's14': _shift(1034),
         's14w': _shift(1153), 's15': _shift(1199), 'u15': _shift(1217),
         's16': _shift(1303), 's17': _shift(1442),
         'svr': 0, 's14x': 0, 'utail': 0}           # these three are written on new frames
VR_START = round(newf(550))       # the user's VR video starts here (old f550 = VO 22.91667 s)
S11_NEW = round(newf(777))
X_START = round(newf(1132))       # the user's piece from "and starts building" (from its 6.067 s)
X_LEN = 1153 - 1132 + P_LEN       # its frames: "and starts building" (21) and the beat before "weapons"
TAIL_START = round(newf(1497))    # the user's ending ("Silicon Valley hated it ...") from its 30.042 s
TAIL_FROM = 1497 / 24 - L11_OFF   # 30.0417 s into their clip
TAIL_PARTS = [  # (source, from s, to s): their clip up to "toe to toe with", the bite, their clip from "Peter"
    ('l11', TAIL_FROM, 66.563 - L11_OFF)] + BITE + [('l11', BITE_AFTER, 46.4333)]
TAIL_LEN = sum(b - a for _, a, b in TAIL_PARTS)
TOTAL = TAIL_START + round(TAIL_LEN * FPS)

if __name__ == '__main__':
    for k in sorted(SHIFT, key=lambda k: SHIFT[k]):
        print(k, SHIFT[k])
    print('VR', VR_START, 'S11', S11_NEW, 'X', X_START, 'tail', TAIL_START, 'len', round(TAIL_LEN, 3), 'TOTAL', TOTAL)
    print('end of VO ->', round(newf(79.80 * 24), 1))
