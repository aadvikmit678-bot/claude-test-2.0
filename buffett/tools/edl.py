"""The Warren Buffett film's edit decision list: every shot, scene, device and audio piece, on the film clock.

All times are seconds on the film clock. The film renders at 60 fps (1920x1080) and the backgrounds are baked at 60 fps
too, so the one slow push moves on every frame (the BlackRock film's smoothness). Footage at 24, 25 and
29.97 fps is blended between its neighbouring frames, never repeated. Sources are videos only (no photographs), as the
user asked: "Use videos only for the video edit that you are making."

Clock landmarks
  0.00 - 24.31   cold open: "The best thing you can do...", "So the best investment...", the student's question and
                 "Well, usually I look in the mirror", "Testing. One million, two million." over the breakdown of
                 Leanin (Slowed); film 0 = track 48.60
  24.31          the drop (Leanin's beat grid: 24.31 + k * 0.9125): the name mosaic, the voiceover from 24.69
  40.40 - 56.06  the job clip ("The world is a great movie to watch ...") at 1.08x over walking and driving footage
  64.46 - 68.11  "Charlie" called four times, one beat each, then the squares into Munger
  78.30 - 84.10  Yahoo Finance: "What is your favorite all-time song?" "It's undoubtedly, it's My Way."
  84.10          My Way: "I did it my way" (song 99.22 = film 84.10), then the song under the voiceover
  118.11         "I faced it all, and I stood tall, and did it my way" (song 131.03), then the song's last chord
"""
import json
import os

FPS = 60
W, H = 1920, 1080
BEAT0, BEAT = 24.31, 0.9125          # Leanin (Slowed) after the drop, film clock
LEAD = 2 / 60                        # a picture changes 2 frames before its word
HERE = os.path.dirname(os.path.abspath(__file__))


def beat(k):
    return BEAT0 + k * BEAT


# ---------------------------------------------------------------------------------------------------------- sources
# key -> path under the scratch folder, and the default crop (x, y, w, h) in source pixels that removes burned-in
# logos, subtitles and borders (None = the whole frame)
SOURCES = {
    "byint":     ("src/byint.mp4", None),
    "bestthing": ("src/bestthing.mp4", None),
    "funniest":  ("src/funniest.mp4", (128, 0, 960, 540)),        # subtitles at the bottom (from y 550)
    "testing":   ("src/testing.mp4", None),
    "life307":   ("src/life307.mp4", (144, 0, 1627, 915)),        # HBO / Life Stories credit bottom-left (y 925-1000)
    "advisor":   ("src/advisor.mp4", None),
    "rebecca":   ("src/rebecca.mp4", (120, 0, 960, 540)),         # CBS sun bottom-right (x 935-1025, y 555-640)
    "becoming":  ("src/becoming.mp4", (0, 0, 1143, 643)),         # HBO bug bottom-right
    "maurya":    ("src/maurya.mp4", None),
    "favs":      ("src/favs.mp4", (120, 66, 1384, 778)),          # Yahoo Finance bug top-right (x 1530-1680, y 10-60),
                                                                  # subtitles y 860-950
    "charlie":   ("src/charlie.mp4", None),
    "archives":  ("src/archives.mp4", (250, 100, 1520, 855)),     # year bug top-left (x 104-230, y 130-180),
                                                                  # Bloomberg bottom-left (y 970+)
    "cbs560":    ("src/cbs560.mp4", (0, 0, 1048, 590)),           # 1276x720; CBS eye bottom-right (y > 600)
    "unreel":    ("src/unreel.mp4", None),
    "e_sign":    ("doc/e_sign.mp4", None),
    "e_sign2":   ("doc/e_sign2.mp4", None),
    "e_mill":    ("doc/e_mill.mp4", None),
    "e_house":   ("doc/e_house.mp4", None),
    "e_drive":   ("doc/e_drive.mp4", None),
    "e_walk":    ("doc/e_walk.mp4", None),
    "e_coke":    ("doc/e_coke.mp4", (0, 0, 1700, 956)),           # CNBC bug bottom-right
    "e_letter":  ("doc/e_letter.mp4", None),
    "e_end":     ("doc/e_end.mp4", None),
    "e_munger":  ("doc/e_munger.mp4", None),
    "e_signing": ("doc/e_signing.mp4", None),
    "e_table":   ("doc/e_table.mp4", None),
    "e_typewriter": ("doc/e_typewriter.mp4", None),
    "e_window":  ("doc/e_window.mp4", None),
    "g_mill":    ("doc/g_mill.mp4", (160, 0, 1600, 900)),         # subtitles at the bottom
    "g_table":   ("doc/g_table.mp4", (160, 0, 1600, 900)),        # subtitles at the bottom
    "e_wheel":   ("doc/e_wheel.mp4", None),
}


def S(t0, t1, src, at, **kw):
    """one shot: film [t0, t1), source `src` from source time `at`.
    crop=(x,y,w,h) overrides the source's default crop; zoom=(z0, z1) a steady push over the shot about
    focus=(fx, fy) (fractions of the frame); speed=source seconds per film second; bw=True black and white;
    clean names a burned-in caption remover in prep.py; lift/gain/gamma tune the shot's own levels.
    zoom=(z0, ...) is only the shot's starting scale: every shot pushes in at the film's one speed (prep.PUSH).
    Devices (prep.py): neg=n inverts the even 24 fps frames 2..n after the cut; bloom_in/bloom_out=seconds clears out of
    / blooms into white at a section change (r1 / r2's flash frames); squares=True ends the shot on the 3x3
    squares into the next shot; dim=k darkens the shot under a counter; counter=dict(...) rolls a figure over it;
    fade_in=seconds from black."""
    d = dict(t0=t0, t1=t1, src=src, at=at)
    d.update(kw)
    return d


# ---------------------------------------------------------------------------------------------------------- words
def _words(name):
    return json.load(open(f"{HERE}/words/{name}.json"))


# the voiceover in four pieces: (film time of vo 0, vo in, vo out)
VO_PIECES = [(24.69, 0.00, 15.30), (41.48, 15.40, 22.91), (45.19, 22.91, 32.40), (55.73, 32.40, 62.30)]
JOB_AT, JOB_IN, JOB_OUT, JOB_TEMPO = 40.926, 1.95, 18.30, 1.08


def vo_film(t):
    """film time of a voiceover time"""
    for off, a, b in VO_PIECES:
        if a - 1e-6 <= t < b:
            return off + t
    raise ValueError(t)


def job_film(t):
    return JOB_AT + (t - JOB_IN) / JOB_TEMPO


def film_words():
    """every spoken word on the film clock: [(text, start, end, piece)]"""
    out = []
    for w in _words("vo"):
        out.append((w["text"], vo_film(w["src_start"]), vo_film(w["src_start"]) + w["src_end"] - w["src_start"], "vo"))
    for w in _words("job"):
        s = w["src_start"] if w["text"] != "The" or w["src_start"] > 1.0 else 2.03
        out.append((w["text"], job_film(s), job_film(w["src_end"]), "job"))
    for p in COLD_OPEN:
        out += [(t, a, b, "cold") for t, a, b in p]
    for w in _words("favs"):
        out.append((w["text"], 78.30 + w["src_start"] - 15.25, 78.30 + w["src_end"] - 15.25, "favs"))
    return sorted(out, key=lambda x: x[1])


def _piece(name, src_in, film_at, upto=None):
    return [(w["text"], film_at + w["src_start"] - src_in, film_at + w["src_end"] - src_in)
            for w in _words(name) if upto is None or w["src_start"] < upto]


# the cold open's words (the consider clip's "who do you go to" / answer from its greedy decode: the transcript
# misses part of the question there, so its forced alignment is wrong after "advice")
COLD_OPEN = [
    _piece("best1", 64.87, 1.05, upto=66.5),
    _piece("best1", 66.95, 2.52)[6:],
    _piece("best2", 123.80, 5.10),
    [(w["text"], 11.50 + w["src_start"] - 0.80, 11.50 + w["src_end"] - 0.80) for w in _words("consider")[4:23]],
    [(t, 17.70 + a - 11.22, 17.70 + b - 11.22) for t, a, b in [
        ("who", 11.29, 11.43), ("do", 11.45, 11.57), ("you", 11.59, 11.71), ("go", 11.73, 11.91), ("to?", 11.93, 12.10),
        ("Well,", 12.34, 12.50), ("usually", 12.54, 12.78), ("I", 12.80, 12.84), ("look", 12.86, 13.00),
        ("in", 13.04, 13.10), ("the", 13.12, 13.20), ("mirror.", 13.24, 13.52)]],
    _piece("test", 258.72, 21.95),
]

# ---------------------------------------------------------------------------------------------------------- scenes
CHARLIE_SHOTS = [(2.000, 2.767, 2.14), (3.500, 4.300, 3.90), (5.233, 6.100, 5.50), (8.067, 8.800, 8.12)]
CHARLIE_BAND = (0, 425, 720, 405)        # the reel's picture band inside 720x1280, cut to 16:9
CHARLIE_T0 = beat(44)                    # 64.46

# the name mosaic (preset name-mosaic): tile -> its clips in turn (first frame from the scene's start, source,
# source second, crop (x, y, w, h)), then the clip every tile flips to on "all time" (delay in frames, source, s, crop)
MOSAIC_RECTS = {
    "C": (480, 0, 960, 1080),
    "L1": (0, 0, 480, 360), "L2": (0, 360, 480, 360), "L3": (0, 720, 480, 360),
    "R1": (1440, 0, 480, 360), "R2": (1440, 360, 480, 360), "R3": (1440, 720, 480, 360),
}
MOSAIC_TILES = {   # tile -> [(first frame, source, second, (crop centre x, y, crop width) in source pixels)]
    "C":  [(0, "life307", 36.0, (950, 450, 800))],
    "L1": [(4, "cbs560", 90.0, (640, 260, 640))],
    "R3": [(8, "cbs560", 20.0, (950, 250, 560))],
    "L3": [(12, "becoming", 22.4, (720, 260, 600))],
    "R1": [(16, "archives", 104.0, (700, 340, 900))],
    "L2": [(20, "funniest", 144.0, (450, 230, 560))],
    "R2": [(24, "life307", 208.0, (950, 420, 900))],
}
MOSAIC_FLIP = {    # on "all time": every tile flips to another Buffett clip, one after another (delay in frames)
    "C":  (0, "cbs560", 149.5, (650, 280, 500)),
    "L1": (2, "becoming", 53.0, (720, 270, 640)),
    "R1": (3, "e_mill", 14.0, (1050, 330, 900)),
    "L2": (4, "life307", 165.0, (880, 390, 900)),
    "R2": (5, "archives", 150.0, (870, 370, 900)),
    "L3": (6, "funniest", 211.5, (640, 210, 560)),
    "R3": (7, "life307", 266.5, (950, 420, 900)),
}

SCENES = [
    # ------------------------------------------------------------------------------------------- cold open
    ("c_open", 0.0, 11.12, [
        S(0.00, 1.02, "life307", 2.0, zoom=(1.04, 1.07), fade_in=0.9),
        S(1.02, 2.52, "byint", 0.007, crop=(200, 170, 1240, 698), zoom=(1.0, 1.02), focus=(0.5, 0.42), clean="byint"),
        S(2.52, 3.08, "life307", 24.2, zoom=(1.0, 1.02)),
        S(3.08, 3.68, "archives", 162.0, crop=(500, 60, 1300, 731), zoom=(1.0, 1.02)),
        S(3.68, 4.01, "cbs560", 246.3, crop=(240, 0, 1000, 562), zoom=(1.0, 1.02)),
        S(4.01, 4.62, "advisor", 41.6, zoom=(1.0, 1.02)),
        S(4.62, 5.10, "becoming", 9.2, zoom=(1.0, 1.02)),
        S(5.10, 7.30, "byint", 15.937, crop=(300, 215, 1060, 596), zoom=(1.0, 1.03), focus=(0.5, 0.40), clean="byint"),
        S(7.30, 7.88, "e_house", 0.6, zoom=(1.0, 1.02)),
        S(7.88, 8.41, "archives", 73.0, crop=(560, 0, 1351, 760), zoom=(1.0, 1.02)),       # above its lower third
        S(8.41, 9.00, "funniest", 234.2, zoom=(1.0, 1.02)),
        S(9.00, 9.70, "life307", 17.0, zoom=(1.0, 1.02)),
        S(9.70, 10.28, "cbs560", 439.4, crop=(200, 30, 1000, 562), zoom=(1.0, 1.02)),
        S(10.28, 11.12, "life307", 202.0, zoom=(1.0, 1.04)),
    ]),
    # the question: "we all consider you to be the financial business experts" over the annual meeting, then the
    # Q&A in sync from "and we look to you" (the funniest clip's own pictures: Gates and Buffett listening, the
    # student, then the answer and the laugh held on Buffett alone, as the Metro Media cut does: the student's
    # close-up -> his single, a reverse cut, never a punch-in on a shot already seen)
    ("c_ask", 11.12, 21.92, [
        S(11.12, 13.12, "e_coke", 5.0, crop=(460, 40, 1180, 664), zoom=(1.0, 1.03)),      # right of LIVE / Courtesy: CNBC
        S(13.12, 14.83, "e_end", 0.5, crop=(300, 100, 1400, 788), zoom=(1.0, 1.03)),
        S(14.83, 17.68, "funniest", 279.20, zoom=(1.0, 1.03)),
        S(17.68, 18.31, "funniest", 286.27, zoom=(1.03, 1.04), focus=(0.5, 0.35)),
        S(18.31, 21.02, "funniest", 286.92, crop=(600, 0, 704, 396), focus=(0.37, 0.28)),
        # the source cuts to the student laughing at 289.70: her close-up again (the reverse), into the bloom
        S(21.02, 21.92, "funniest", 289.74, zoom=(1.04, 1.05), focus=(0.5, 0.35), bloom_out=0.12),
    ]),
    ("c_test", 21.92, 24.31, [            # one take at the lectern (his head about (286, 200) in the 640x480 source)
        S(21.92, 24.31, "testing", 258.69, crop=(96, 125, 380, 213.75), focus=(0.5, 0.35), bloom_in=0.20),
    ]),
    # ------------------------------------------------------------------------------------------- B1 (VO +24.69)
    ("c_name", 24.31, 28.32, "mosaic"),
    ("c_who", 28.32, 40.40, [
        S(28.32, 29.36, "maurya", 9.6, zoom=(1.0, 1.04)),
        S(29.36, 30.36, "e_window", 14.0, zoom=(1.0, 1.03), dim=0.6),         # white rooftops under "Omaha"
        S(30.36, 30.94, "cbs560", 411.9, crop=(250, 0, 1000, 562), zoom=(1.0, 1.02)),
        S(30.94, 33.44, "life307", 82.0, zoom=(1.0, 1.03), dim=0.45, counter="c150"),
        S(33.44, 34.92, "becoming", 2.6, zoom=(1.0, 1.03)),
        S(34.92, 35.44, "rebecca", 39.6, zoom=(1.0, 1.02)),
        S(35.44, 36.30, "becoming", 0.1, zoom=(1.0, 1.03)),
        S(36.30, 37.24, "maurya", 64.6, zoom=(1.0, 1.02)),
        S(37.24, 37.86, "maurya", 62.7, zoom=(1.0, 1.02), dim=0.6),           # the bright fountain under "cherry coke"
        S(37.86, 38.66, "cbs560", 243.0, crop=(250, 0, 1000, 562), zoom=(1.0, 1.02), grad=0.55),   # "and a $20" on his cheek
        S(38.66, 40.40, "life307", 274.3, zoom=(1.0, 1.03), bloom_out=0.12),
    ]),
    # ------------------------------------------------------------------------------------------- B2: the job clip
    ("c_job", 40.40, 57.03, [
        S(40.40, 42.53, "life307", 39.95, bloom_in=0.20, zoom=(1.0, 1.03)),
        S(42.53, 44.36, "life307", 212.0, zoom=(1.0, 1.03)),
        S(44.36, 46.18, "e_walk", 3.0, bw=True, zoom=(1.0, 1.03)),
        S(46.18, 47.81, "becoming", 15.545, zoom=(1.0, 1.03), speed=0.87),   # the walk is 15.534-16.967 in the source
        S(47.81, 49.40, "life307", 261.0, zoom=(1.0, 1.03)),
        S(49.40, 51.12, "life307", 255.6, zoom=(1.0, 1.03)),
        S(51.12, 52.44, "life307", 216.8, zoom=(1.0, 1.03)),
        S(52.44, 53.64, "becoming", 7.68, zoom=(1.0, 1.03), speed=0.82),     # the profile drive is 7.667-8.667
        S(53.64, 55.30, "e_wheel", 9.3, zoom=(1.0, 1.03)),                  # his hands on the wheel
        S(55.30, 57.03, "advisor", 31.5, zoom=(1.0, 1.03), bloom_out=0.12),
    ]),
    # ------------------------------------------------------------------------------------------- B3a (VO +41.48)
    ("c_mill", 57.03, CHARLIE_T0, [
        S(57.03, 58.06, "e_sign", 2.0, bloom_in=0.20, zoom=(1.0, 1.03)),
        S(58.06, 58.99, "e_signing", 0.5, zoom=(1.0, 1.03)),
        S(58.99, 59.90, "e_mill", 5.0, bw=True, zoom=(1.0, 1.03)),
        S(59.90, 60.81, "e_mill", 18.3, bw=True, zoom=(1.0, 1.03)),          # the looms' rollers
        S(60.81, 61.72, "e_sign2", 3.0, zoom=(1.0, 1.03), grad=0.6),
        S(61.72, 62.64, "cbs560", 61.6, crop=(100, 0, 1048, 590), zoom=(1.0, 1.04), dim=0.5),   # the white logo page under the words
        S(62.64, 63.55, "e_drive", 12.3, zoom=(1.0, 1.03)),
        S(63.55, CHARLIE_T0, "g_table", 4.0, zoom=(1.0, 1.03)),              # Buffett and Munger at the meeting
    ]),
    ("c_charlie", CHARLIE_T0, 69.35, [
        S(beat(44 + i), beat(45 + i), "charlie", a, crop=CHARLIE_BAND, clean="charlie", zoom=(1.0, 1.03),
          speed=min(1.0, (b - a - 1 / 30) / BEAT), squares=(i == 3))
        for i, (a, b, _) in enumerate(CHARLIE_SHOTS)
    ] + [S(beat(48), 69.35, "e_munger", 6.0, zoom=(1.0, 1.03))]),
    # ------------------------------------------------------------------------------------------- B3b (VO +45.19)
    ("c_stake", 69.35, 78.30, [
        S(69.35, 71.52, "cbs560", 66.0, crop=(60, 0, 1048, 590), zoom=(1.0, 1.04), dim=0.42),   # the pale certificate
        S(71.52, 72.91, "g_mill", 4.2, bw=True, zoom=(1.0, 1.03), dim=0.7),           # the worker at the loom (4.10-6.62)
        S(72.91, 75.98, "maurya", 68.3, zoom=(1.0, 1.03), dim=0.45, counter="c600"),
        S(75.98, 76.59, "life307", 72.4, zoom=(1.0, 1.02)),
        S(76.59, 77.20, "advisor", 100.2, crop=(155, 40, 697, 392), zoom=(1.0, 1.02)),    # off CNBC's bug and LIVE
        S(77.20, 78.30, "e_table", 13.3, zoom=(1.0, 1.03), bloom_out=0.12),
    ]),
    # ------------------------------------------------------------------------------------------- B4: the song
    ("c_favs", 78.30, 84.07, [
        S(78.30, 81.05, "favs", 15.25, zoom=(1.0, 1.03), bloom_in=0.20, grad=0.55),
        S(81.05, 84.07, "favs", 18.0, zoom=(1.0, 1.05), focus=(0.5, 0.4), bloom_out=0.12),
    ]),
    ("c_myway", 84.07, 88.37, [
        S(84.07, 85.62, "advisor", 46.37, zoom=(1.0, 1.03), bloom_in=0.20),
        S(85.62, 86.85, "funniest", 0.2, zoom=(1.0, 1.03), grad=0.75),
        S(86.85, 88.37, "archives", 5.0, zoom=(1.0, 1.05), focus=(0.5, 0.4), grad=0.55),
    ]),
    # ------------------------------------------------------------------------------------------- B5 (VO +55.73)
    ("c_same", 88.37, 103.85, [
        S(88.37, 89.37, "life307", 77.0, zoom=(1.0, 1.02)),
        S(89.37, 90.75, "life307", 151.5, zoom=(1.0, 1.03)),
        S(90.75, 91.61, "cbs560", 417.0, zoom=(1.0, 1.03)),
        S(91.61, 93.45, "e_house", 4.0, zoom=(1.0, 1.03)),
        S(93.45, 96.03, "rebecca", 65.0, zoom=(1.0, 1.03), dim=0.6),
        S(96.03, 97.33, "rebecca", 0.3, zoom=(1.0, 1.03)),
        S(97.33, 98.57, "e_typewriter", 4.0, zoom=(1.0, 1.03)),
        S(98.57, 99.71, "e_letter", 4.0, zoom=(1.0, 1.03)),
        S(99.71, 100.87, "rebecca", 6.0, zoom=(1.0, 1.03)),
        S(100.87, 101.79, "maurya", 42.0, zoom=(1.0, 1.03), grad=0.6),                # a Cherry Coke can beside him
        S(101.79, 102.97, "maurya", 35.72, zoom=(1.0, 1.04), grad=0.45),                # after the source's whip blur (to 35.65)
        S(102.97, 103.85, "life307", 251.7, zoom=(1.0, 1.03), grad=0.65),
    ]),
    ("c_give", 103.85, 117.70, [
        S(103.85, 105.73, "cbs560", 405.3, crop=(200, 0, 1048, 590), zoom=(1.0, 1.03), dim=0.5, counter="c99"),
        S(105.73, 106.57, "becoming", 50.7, zoom=(1.0, 1.03)),
        S(106.57, 107.47, "becoming", 43.01, zoom=(1.0, 1.03), speed=0.98),  # the village is 43.000-43.900
        S(107.47, 108.73, "becoming", 36.2, zoom=(1.0, 1.03)),
        S(108.73, 109.92, "e_letter", 10.0, zoom=(1.0, 1.03)),
        S(109.92, 111.70, "e_window", 4.5, zoom=(1.0, 1.04), dim=0.75),
        S(111.70, 113.48, "becoming", 48.4, zoom=(1.0, 1.04), speed=0.75, dim=0.62),   # his white sweatshirt under the quote
        S(113.48, 114.34, "funniest", 389.0, zoom=(1.0, 1.03)),
        S(114.34, 115.56, "funniest", 70.6, zoom=(1.0, 1.03), grad=0.55),
        S(115.56, 116.66, "life307", 219.5, zoom=(1.0, 1.03)),
        S(116.66, 117.70, "life307", 235.0, zoom=(1.0, 1.03), grad=0.6),        # a plain cut: "how to live" runs across it
    ]),
    # ------------------------------------------------------------------------------------------- the end
    ("c_end", 117.70, 138.50, [
        S(117.70, 120.05, "advisor", 92.0, crop=(140, 30, 700, 394), zoom=(1.0, 1.03)),
        S(120.05, 122.40, "e_end", 4.3, zoom=(1.0, 1.03)),
        S(122.40, 124.60, "funniest", 431.0, zoom=(1.0, 1.03)),
        S(124.60, 126.50, "cbs560", 555.7, crop=(180, 0, 1048, 590), zoom=(1.0, 1.03), grad=0.6),
        S(126.50, 128.50, "e_table", 4.5, zoom=(1.0, 1.03)),
        S(128.50, 130.50, "unreel", 12.9, zoom=(1.0, 1.03), grad=0.45),   # the white clouds under the lyric
        S(130.50, 138.50, "e_end", 9.2, speed=0.8, zoom=(1.0, 1.06), focus=(0.5, 0.55)),
    ]),
]

TOTAL = SCENES[-1][2]

# the counters (preset counter-roll): a figure rolls up on 12 fps steps and lands on its word
COUNTERS = {
    "c150": dict(values=["$1", "$9", "$27", "$48", "$71", "$92", "$110", "$126", "$138", "$146", "$150"],
                 suffix=" billion", t_land=vo_film(7.68) - 0.03),
    "c600": dict(values=["$10,000", "$84,000", "$1 million", "$9 million", "$48 million", "$140 million",
                         "$290 million", "$430 million", "$530 million", "$585 million", "$600 million"],
                 suffix="", t_land=vo_film(29.95) - 0.03),
    "c99": dict(values=["1%", "12%", "31%", "52%", "70%", "83%", "91%", "96%", "98%", "99%"],
                suffix="", t_land=vo_film(49.03) - 0.03),
}

# ---------------------------------------------------------------------------------------------------------- audio
# dialogue pieces: (film start, file key, source in, source out, gain dB, atempo)
DIALOGUE = [
    (1.05, "bestthing", 64.87, 65.98, 0.0, 1.0),
    (2.52, "bestthing", 66.95, 69.05, 0.0, 1.0),
    (5.10, "bestthing", 123.80, 129.70, 0.0, 1.0),
    (11.50, "consider_voc", 0.80, 6.70, 0.0, 1.0),
    (17.70, "consider_voc", 11.22, 14.20, 0.0, 1.0),
    (20.62, "funny_voc", 289.21, 290.75, -2.0, 1.0),      # the laughter after "mirror", on to the student
    (21.95, "test_voc", 258.72, 260.98, 0.0, 1.0),
    (JOB_AT, "job_voc", JOB_IN, JOB_OUT, 0.0, JOB_TEMPO),
    (78.30, "favs", 15.25, 20.95, 0.0, 1.0),
]
DIALOGUE += [(off + a, "vo", a, b, 0.0, 1.0) for off, a, b in VO_PIECES]
# Charlie's four calls, one beat each
DIALOGUE += [(beat(44 + i), "charlie_voc", a, a + BEAT - 0.03, 0.0, 1.0) for i, (a, b, _) in enumerate(CHARLIE_SHOTS)]

# My Way (song time), measured on its separated vocal: "I" 99.22, "did" 99.95, "it" 100.20, "my" 101.27, "way" 102.0
# (held to 104.9); "I" 131.03, "faced" 131.52, "it" 132.0, "all" 132.25, "and I" 134.23, "stood" 134.95, "tall" 135.45,
# "and did it" 137.70, "my" 138.40, "way" 141.5 (held to 143.2); the last chord from 266.1
MW_I = 99.22
MW_WAY_END = 104.90
MW_FACED = 131.03
MW_END = 143.50
MW_CODA = 266.10
MW_SHIFT = 84.10 - MW_I                  # film = song + MW_SHIFT through "way"
MW_FACED_FILM = 118.11
MW_P2_END = 117.58                       # the instrumental middle (no vocal) ends here, stretched to fit
MW_CODA_FILM = 130.35
LEANIN_IN = 48.60     # Leanin (Slowed) track time at film 0
LEANIN_OUT = (77.96, 79.00)
MW_LYRICS = [  # (text, song onset) for the on-screen lyric
    ("I", 99.22), ("did", 99.95), ("it", 100.20), ("my", 101.27), ("way", 102.00),
    ("I", 131.03), ("faced", 131.52), ("it", 132.00), ("all", 132.25), ("and", 134.23), ("I", 134.69),
    ("stood", 134.95), ("tall", 135.45), ("and", 137.70), ("did", 137.89), ("it", 138.17), ("my", 138.40), ("way", 141.50),
]


def mw_film(song_t):
    if song_t <= MW_WAY_END + 0.5:
        return song_t + MW_SHIFT
    return MW_FACED_FILM + (song_t - MW_FACED)


if os.environ.get("BUFFETT_V3"):        # version 3 (A or B): tools/edl3.py replaces the names above with its own
    import edl3                         # noqa: E402
    edl3.apply(globals())
