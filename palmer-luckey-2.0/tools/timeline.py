"""The film's timeline after the v13 edits to the voice (all times in the ORIGINAL voiceover, seconds / frames).

The voiceover is the clock. v13 changes it in six places, all inside silence:
  A  after "24."           cut 9 frames      the user: "That pause after 24 is very big. Reduce, cut the pause."
  B  after "on earth?"     cut 8 frames      the user: "After 'on Earth,' the pause should be paced a bit."
  C  after "Luckey."       cut 0.27 s        these two are the cuts inside the user's palmer_vr_60fps_v6 video,
  D  after "sucks,"        cut 0.16 s        measured sample-exactly: its sound is our voice with them removed
  E  before "At 21"        cut 0.02833 s     so that everything after the VR video moves a whole number of frames
  P  "building | weapons"  insert 2.0 s      room for the user's palmer-anduril-color 6-8 s before the truck blast

Scenes are still written on the original frames (their words come from words.json); each one is placed on the new
timeline by SHIFT (new start - old start). Two scenes are new and written on new frames: the user's VR video
('svr') and the user's 2 s montage before "weapons" ('s14x').
"""
FPS = 24
OPS = [  # (kind, original time s, length s)
    ('cut', 11.465, 0.375),           # A: 9 frames, silence between "24." (ends 11.443) and the montage (11.84)
    ('cut', 22.58333, 0.33333),       # B: 8 frames, silence after "earth?" (ends 22.367)
    ('cut', 24.57667, 0.27),          # C
    ('cut', 28.58667, 0.16),          # D
    ('cut', 32.25, 0.02833),          # E
    ('insert', 1153 / 24, 2.0),       # P: 48 frames at old f1153, between "building" (ends 48.014) and "weapons"
    ('splice', 66.563, 4.833, 3.80),  # Q: VO 66.563-71.396 -> the user's clip 34.23-38.03 s (Palmer's own words)
]
SPLICE_SRC = ('l11-l29-v3.mp4', 34.23)          # the clip (palmer-src/user_v13) and where its piece starts
L11_OFF = 32.333                                # the user's l11-l29-v3: its t = VO - 32.333 up to the splice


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


# where each scene goes: new start = old start + SHIFT[sid]
SHIFT = {'s1': 0, 's2': 0, 's3': 0, 's4': 0,
         's5': -9, 's6': -9, 's7': -9,
         'svr': 0, 's14x': 0,                   # written on new frames
         's11': -28, 's12': -28, 's13': -28, 's14': -28,
         's14w': 20, 's15': 20, 's16': 20, 's17': 20,
         'u11': -28, 'u13': -28, 'u15': 20, 'utail': 0}    # the user's l11-l29-v3 for L11, L13, "after the sword...", the end
VR_START = 533                    # new frame: the user's VR video starts here (old f550 = VO 22.91667 s)
S11_NEW = 777 - 28                # 749
X_START = 1153 - 28               # 1125: the user's 6-8 s, 48 frames
TAIL_START = 1497 + 20            # new f1517: the user's ending ("Silicon Valley hated it ...") from its 30.042 s
TAIL_FROM = 1497 / 24 - L11_OFF   # 30.0417 s into their clip
TOTAL = TAIL_START + 393          # 1910 frames, 79.583 s: their clip's last frame (46.40 s) is the film's last

if __name__ == '__main__':
    for f in (228, 276, 285, 458, 542, 550, 777, 1034, 1153, 1199, 1497):
        print(f, round(newf(f), 3))
