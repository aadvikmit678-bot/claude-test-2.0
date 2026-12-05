"""Version 3 of the Warren Buffett film: the edit list for both versions (the user's Frame.io notes 1-26).

tools/edl.py hands over to this file when BUFFETT_V3=A or B is set: apply(globals()) replaces SCENES, VO_PIECES,
DIALOGUE, COUNTERS, COLD_OPEN, film_words, TOTAL and the rest with this version's, on its own film clock, so prep.py
and the build scripts read them under the same names.

Every scene is written on its own clock (seconds from the scene's first frame, snapped to 1/60 s) and the two versions
place the same scenes in a different order, so they share every baked picture:

  B  c_open c_name c_who c_job c_mill c_charlie c_stake c_favs c_myway c_same c_give c_end   (v2's order)
  A  c_open c_favs c_myway c_name c_who c_job c_mill c_charlie c_stake c_same c_give c_end   (My Way early)

Only the music, the place of the song question and "I did it my way" differ between them.
"""
import os

V = os.environ.get("BUFFETT_V3", "B").upper()
FPS = 60


def snap(t):
    return round(t * FPS) / FPS


ORDER = {
    "B": ["c_open", "c_name", "c_who", "c_job", "c_mill", "c_charlie", "c_stake", "c_favs", "c_myway", "c_same",
          "c_give", "c_end"],
    "A": ["c_open", "c_favs", "c_myway", "c_name", "c_who", "c_job", "c_mill", "c_charlie", "c_stake", "c_same",
          "c_give", "c_end"],
}

NEW_SOURCES = {
    "lasting":      ("new/lasting.mp4", None),        # Lasting Lessons (1080p 30 fps): the office, Georgetown, the 1980s
    "archives95":   ("new/archives95.mp4", None),     # Charlie Rose 2012, CNBC 2013, Goldman stage 2014, Bloomberg 2016
    "min60":        ("new/min60.mp4", None),          # 60 Minutes: the library interview, the walk with Howard
    "conversation": ("new/conversation.mp4", None),   # the blue-wall interview
    "bfull":        ("new/bfull_mcd.mp4", None),      # Becoming Warren Buffett 203-245 s: the drive-thru (360p)
    "tour_360":     ("new/tour_360.mp4", (40, 0, 512, 288)),   # CNN Money's tour of his office (360p); its bug
                                                               # bottom-right (x 464-624, y 296-319) cropped off
    "e_crowd":      ("doc/e_crowd.mp4", None),        # 2025 news interview; its banner from y 840
}

# the job clip: "The world is a great movie to watch ... And life is wonderful then." (note 14: cut after "then.")
JOB_IN, JOB_OUT, JOB_TEMPO = 1.95, 12.95, 1.08
JOB_LOCAL = 0.526                       # the job clip's source 1.95 on c_job's clock
VO_END = 57.40                          # after "priceless." (note 26: "He taught the world ..." is cut)

# the name mosaic's wall of Berkshire's world for "a trillion-dollar empire" (note 16): the centre tile is Buffett,
# the eight round it arrive one every WALL_EVERY frames in reading order, each white for its first frame
WALL_EVERY = 4
WALLS = {
    "berkshire": dict(
        center=("lasting", 712.0, (960, 400, 1100)),                 # the annual meeting, his See's box beside him
        tiles=[("cbs560", 15.0, (620, 300, 1000)),                  # at the counter of an Omaha diner
               ("cbs560", 428.0, (640, 300, 1100)),                 # the plane at night
               ("e_coke", 8.0, (1050, 380, 1100)),                  # the Coca-Cola at the meeting
               ("lasting", 31.0, (960, 560, 1800)),                 # Buffett and Munger on the stage
               ("archives95", 20.0, (1150, 560, 1300)),             # CNBC on an Omaha street
               ("cbs560", 2.0, (640, 330, 1150)),                   # the diner from the street
               ("archives95", 40.0, (1000, 560, 1500)),             # the small-business stage
               ("cbs560", 266.5, (640, 330, 1150))]),               # Gorat's dining room
}


def scenes_local(S, CHARLIE_BAND):
    """name -> (length, shots on the scene's clock | "mosaic")"""
    z2, z3 = dict(zoom=(1.0, 1.02)), dict(zoom=(1.0, 1.03))
    return {
        # ---------------------------------------------------------------------------------------------- cold open
        # "The best thing you can do / is to be exceptionally good at something / So the best investment / by far /
        # is anything / that develops yourself." The pauses tightened (note 3), cut after "yourself" (notes 5-7).
        # Starts on the office frame with no fade (note 1); "good at" and "that develops" on videos (notes 2, 4)
        "c_open": (8.35, [
            S(0.00, 0.80, "life307", 2.9, zoom=(1.04, 1.07)),
            S(0.80, 1.64, "byint", 0.007, crop=(200, 170, 1240, 698), focus=(0.5, 0.42), clean="byint", **z2),
            S(1.64, 2.00, "life307", 24.2, **z2),
            S(2.00, 2.60, "archives", 162.0, crop=(500, 60, 1300, 731), **z2),
            S(2.60, 2.93, "lasting", 189.0, crop=(134, 60, 1644, 925), **z2),          # note 2
            S(2.93, 3.70, "advisor", 41.6, **z2),
            S(3.70, 4.76, "byint", 15.937, crop=(300, 215, 1060, 596), focus=(0.5, 0.40), clean="byint", **z3),
            S(4.76, 5.11, "becoming", 9.2, **z2),
            S(5.11, 5.93, "e_house", 0.6, **z2),
            S(5.93, 6.96, "funniest", 234.2, **z2),
            S(6.96, 7.54, "min60", 60.0, crop=(240, 80, 1600, 900), **z2),             # note 4
            S(7.54, 8.35, "life307", 202.0, zoom=(1.0, 1.04), bloom_out=0.12),
        ]),
        # ---------------------------------------------------------------------------------------------- the song
        "c_favs": (5.77, [
            S(0.00, 2.7333, "favs", 15.25, bloom_in=0.20, grad=0.55, **z3),          # to the clip's cut at 17.985
            S(2.7333, 5.77, "favs", 17.9833, zoom=(1.0, 1.05), focus=(0.5, 0.4), bloom_out=0.12),
        ]),
        "c_myway": (4.30, [
            S(0.00, 1.55, "advisor", 46.37, bloom_in=0.20, **z3),
            S(1.55, 2.78, "funniest", 0.2, grad=0.75, **z3),
            S(2.78, 4.30, "lasting", 24.9, grad=0.55, **z3),                          # the thumbs-up, lamp interview
        ]),
        # ---------------------------------------------------------------------------------------------- VO 1
        "c_name": (4.01, "mosaic"),
        "c_who": (12.08, [
            S(0.00, 1.04, "unreel", 4.6),                                                # "The Oracle of Omaha"
            S(1.04, 2.04, "e_window", 14.0, dim=0.6, **z3),
            S(2.04, 2.62, "funniest", 288.0, **z2),                                   # on stage with Gates
            S(2.62, 5.12, "life307", 175.6, crop=(244, 90, 1440, 810), dim=0.45, counter="c150", **z3),  # face high
            S(5.12, 6.60, "becoming", 2.6, **z3),
            S(6.60, 7.12, "rebecca", 39.6, **z2),
            S(7.12, 7.98, "bfull", 7.1, **z3),                                         # note 9: ordering
            S(7.98, 8.92, "maurya", 64.6, **z2),
            S(8.92, 9.54, "maurya", 62.7, dim=0.6, **z2),
            S(9.54, 10.34, "conversation", 39.70, crop=(130, 0, 1280, 720), grad=0.55, **z2),  # note 10 (from 40.57 another man)
            S(10.34, 12.08, "life307", 274.3, bloom_out=0.12, **z3),
        ]),
        # ---------------------------------------------------------------------------------------------- the job clip
        # note 13: the slow first shot, then "world", "great", "movie" each on a Buffett clip of another year, in
        # on a soft white flash with a camera click; then the base pace. Note 12: one more clip at "to sleepwalk"
        "c_job": (11.30, [
            S(0.00, 0.65, "life307", 39.95, bloom_in=0.20, **z3),
            S(0.65, 1.10, "archives95", 3.0, crop=(230, 80, 1400, 788), flash=0.62),   # "world" (2012)
            S(1.10, 1.3167, "lasting", 262.0, flash=0.62),                             # "great" (the 1980s)
            S(1.3167, 1.5833, "conversation", 130.0, flash=0.62),                      # "movie"
            S(1.5833, 3.23, "life307", 212.0, **z3),
            S(3.23, 4.66, "unreel", 0.3),                                                # "to sleepwalk"
            S(4.66, 6.01, "e_walk", 3.0, bw=True, **z3),
            S(6.01, 6.92, "becoming", 15.545, speed=0.87, **z3),
            S(6.92, 8.05, "life307", 261.0, **z3),
            S(8.05, 9.14, "e_wheel", 9.3, **z3),
            S(9.14, 11.30, "unreel", 10.3, bloom_out=0.12),                              # "And life is wonderful then."
        ]),
        # ---------------------------------------------------------------------------------------------- VO 2
        "c_mill": (7.43, [
            S(0.00, 1.03, "e_sign", 2.0, bloom_in=0.20, **z3),
            S(1.03, 1.96, "e_signing", 0.5, **z3),
            S(1.96, 2.87, "e_mill", 5.0, bw=True, **z3),
            S(2.87, 3.78, "e_mill", 18.3, bw=True, **z3),
            S(3.78, 4.73, "tour_360", 65.6, crop=(40, 0, 512, 288), **z3),           # down his office corridor
            S(4.73, 6.13, "lasting", 712.0, wall="berkshire"),                          # notes 16, 17
            S(6.13, 7.43, "g_table", 4.0, **z3),
        ]),
        # notes 18, 19: the Charlie reel's own calls and cuts ("Charlie", then four fast ones), the squares into Munger
        "c_charlie": (5.34, [
            # from the clip's cut at 2.000 (before it, the red-jacket shot) to its cut at 6.100
            S(0.00, 4.0833, "charlie", 2.0, crop=CHARLIE_BAND, clean="charlie", squares=True, **z3),
            S(4.0833, 5.34, "e_munger", 6.0, **z3),
        ]),
        # ---------------------------------------------------------------------------------------------- VO 3
        # note 20: "$600 million" counts up over Buffett through the decades, a cut every half second
        "c_stake": (8.95, [
            S(0.00, 2.17, "tour_360", 25.0, crop=(40, 0, 512, 288), zoom=(1.0, 1.04), dim=0.55),  # the framed ledger
            S(2.17, 3.56, "g_mill", 4.2, bw=True, dim=0.7, **z3),
            S(3.56, 4.08, "lasting", 140.0, crop=(232, 131, 1456, 819), dim=0.45, counter="c600"),
            S(4.08, 4.60, "lasting", 95.0, crop=(190, 0, 1600, 900), dim=0.45, counter="c600"),
            S(4.60, 5.12, "lasting", 215.0, crop=(134, 60, 1644, 925), dim=0.45, counter="c600"),
            # the two close-ups framed lower, so the face ends above the counter (the lower third)
            S(5.12, 5.76, "archives95", 80.0, crop=(385, 217, 1535, 863), dim=0.45, counter="c600"),
            S(5.76, 6.63, "min60", 28.0, crop=(320, 236, 1500, 844), dim=0.45, counter="c600"),
            S(6.63, 7.24, "life307", 72.4, **z2),
            S(7.24, 7.85, "advisor", 100.2, crop=(155, 40, 697, 392), **z2),
            S(7.85, 8.95, "funniest", 393.0, bloom_out=0.12, **z3),                  # with Munger, the See's box
        ]),
        # ---------------------------------------------------------------------------------------------- VO 4
        "c_same": (15.48, [
            S(0.00, 1.00, "life307", 77.0, **z2),
            S(1.00, 2.38, "life307", 151.5, **z3),
            S(2.38, 3.24, "cbs560", 417.0, **z3),
            S(3.24, 5.32, "e_house", 4.0, **z3),
            S(5.32, 6.40, "min60", 35.0, crop=(240, 100, 1600, 900), dim=0.6, **z3),     # note 23: "$31,500"
            S(6.40, 7.66, "rebecca", 66.3, dim=0.6, **z3),
            S(7.66, 8.96, "rebecca", 0.3, **z3),
            S(8.96, 10.20, "e_typewriter", 4.0, **z3),
            S(10.20, 11.34, "e_letter", 4.0, **z3),
            S(11.34, 12.50, "rebecca", 6.0, **z3),
            S(12.50, 13.42, "maurya", 42.0, grad=0.6, **z3),
            S(13.42, 14.60, "advisor", 104.0, crop=(44, 16, 800, 450), grad=0.45, **z3),  # 2025, the Coca-Cola can
            S(14.60, 15.48, "life307", 251.7, grad=0.65, **z3),
        ]),
        # note 25: "99%" counts up over cuts of what he gave to; note 26: the voiceover ends on "priceless."
        "c_give": (9.63, [
            S(0.00, 0.30, "becoming", 47.0, dim=0.5, counter="c99"),
            S(0.30, 0.60, "becoming", 55.2, dim=0.5, counter="c99"),
            S(0.60, 0.88, "cbs560", 406.5, dim=0.5, counter="c99"),
            S(0.88, 1.88, "becoming", 44.90, dim=0.5, counter="c99"),
            S(1.88, 2.72, "becoming", 50.7, **z3),
            S(2.72, 3.62, "becoming", 43.01, speed=0.98, **z3),
            S(3.62, 4.88, "life307", 130.0, **z3),                                    # reading at his desk
            S(4.88, 6.07, "e_letter", 10.0, **z3),
            S(6.07, 7.85, "e_window", 4.5, zoom=(1.0, 1.04), dim=0.75),
            S(7.85, 9.63, "life307", 116.95, zoom=(1.0, 1.04), speed=0.73),            # home movie, Warren and Susie
        ]),
        # ---------------------------------------------------------------------------------------------- the end
        # "I faced it all, and I stood tall, and did it my way": a cut on each line, the unreel's walk into the light
        # for "way", the end card over the lone tree
        "c_end": (20.80, [
            S(0.00, 1.60, "advisor", 91.75, crop=(140, 30, 700, 394), speed=0.84, **z3),  # the stage, to its dissolve
            S(1.60, 3.58, "lasting", 596.0, crop=(250, 60, 1424, 801), **z3),        # the Terry lecture
            S(3.58, 4.80, "funniest", 199.4, **z3),                                   # standing in his office
            S(4.80, 7.05, "funniest", 431.0, **z3),
            S(7.05, 7.75, "life307", 238.9, **z3),                                    # thumbs up with a fan
            S(7.75, 10.85, "cbs560", 168.0, **z3),                                    # the close-up, smiling (live)
            S(10.85, 13.25, "unreel", 13.3, grad=0.45, **z3),
            S(13.25, 20.80, "e_end", 9.2, speed=0.75, zoom=(1.0, 1.06), focus=(0.5, 0.55)),
        ]),
    }


def apply(g):
    """replace edl.py's v2 names in its namespace `g` with this version's"""
    S, _words, CHARLIE_BAND = g["S"], g["_words"], g["CHARLIE_BAND"]
    g["SOURCES"].update(NEW_SOURCES)
    # the name mosaic: L3 on one live shot up to the flip (becoming 22.4 ran into the doc's cut at 23.4 and its fade
    # from black: a dark hole in the wall); L2 flips to another set-up (the HBO medium shot now carries $150 billion)
    g["MOSAIC_TILES"]["L3"] = [(12, "lasting", 380.0, (840, 420, 760))]
    g["MOSAIC_FLIP"]["L2"] = (4, "e_crowd", 7.0, (940, 470, 760))
    # the centre tile under the name card: faces high, the chin well above the lines (they sat on his chin and lip);
    # life307 229.72 is one shot to its cut at 232.83 (the tile needs 2.92 s), its credit (y from 925) left out
    g["MOSAIC_TILES"]["C"] = [(0, "life307", 229.72, (819, 450, 800))]
    g["MOSAIC_FLIP"]["C"] = (0, "cbs560", 149.5, (650, 439, 500))
    loc = scenes_local(S, CHARLIE_BAND)
    order = ORDER[V]
    start, t = {}, 0.0
    for name in order:
        start[name] = snap(t)
        t = snap(t + loc[name][0])
    total = t
    scenes = []
    for name in order:
        length, shots = loc[name]
        a = start[name]
        if isinstance(shots, str):
            scenes.append((name, a, snap(a + length), shots))
            continue
        out = []
        for s in shots:
            d = dict(s)
            d["t0"], d["t1"] = snap(a + snap(s["t0"])), snap(a + snap(s["t1"]))
            out.append(d)
        assert abs(out[0]["t0"] - a) < 1e-9 and abs(out[-1]["t1"] - snap(a + length)) < 1e-9, name
        for p, q in zip(out[:-1], out[1:]):
            assert abs(p["t1"] - q["t0"]) < 1e-9, (name, p, q)
        scenes.append((name, a, snap(a + length), out))

    # the voiceover in four pieces: (film time of vo 0, vo in, vo out)
    vo_pieces = [(start["c_name"] + 0.38, 0.00, 15.30), (start["c_mill"] - 15.55, 15.40, 22.91),
                 (start["c_charlie"] + 4.09 - 22.91, 22.91, 32.40), (start["c_same"] - 32.64, 32.40, VO_END)]
    job_at = start["c_job"] + JOB_LOCAL

    def vo_film(t):
        for off, a, b in vo_pieces:
            if a - 1e-6 <= t < b:
                return off + t
        raise ValueError(t)

    def job_film(t):
        return job_at + (t - JOB_IN) / JOB_TEMPO

    c0 = start["c_open"]
    cold_pieces = [(c0 + 0.25, "best1", 64.87, 66.14), (c0 + 1.59, "best1", 67.10, 68.95),
                   (c0 + 3.65, "best2", 123.82, 125.02), (c0 + 5.08, "best2", 125.98, 126.74),
                   (c0 + 5.91, "best2", 126.84, 127.80), (c0 + 6.93, "best2", 128.37, 129.55)]
    cold_open = [[(w["text"], at + w["src_start"] - a, at + w["src_end"] - a) for w in _words(n)
                  if a <= w["src_start"] < b] for at, n, a, b in cold_pieces]
    favs_at = start["c_favs"]

    def film_words():
        out = []
        for w in _words("vo"):
            if not any(a - 1e-6 <= w["src_start"] < b for _, a, b in vo_pieces):
                continue
            s = vo_film(w["src_start"])
            out.append((w["text"], s, s + w["src_end"] - w["src_start"], "vo"))
        for w in _words("job"):
            if w["src_start"] >= JOB_OUT:
                continue
            s = w["src_start"] if w["text"] != "The" or w["src_start"] > 1.0 else 2.03
            out.append((w["text"], job_film(s), job_film(w["src_end"]), "job"))
        for p in cold_open:
            out += [(t, a, b, "cold") for t, a, b in p]
        for w in _words("favs"):
            out.append((w["text"], favs_at + w["src_start"] - 15.25, favs_at + w["src_end"] - 15.25, "favs"))
        return sorted(out, key=lambda x: x[1])

    def run(scene, key):
        """the span of the shots that carry counter `key` in `scene`"""
        sh = [s for n, _, _, shots in scenes if n == scene for s in shots if s.get("counter") == key]
        return sh[0]["t0"], sh[-1]["t1"]

    counters = {
        "c150": dict(values=["$1", "$9", "$27", "$48", "$71", "$92", "$110", "$126", "$138", "$146", "$150"],
                     suffix=" billion", t_land=vo_film(7.68) - 0.03, cy=900, size=200),
        "c600": dict(values=["$10,000", "$84,000", "$1 million", "$9 million", "$48 million", "$140 million",
                             "$290 million", "$430 million", "$530 million", "$585 million", "$600 million"],
                     suffix="", t_land=vo_film(29.95) - 0.03, cy=900, size=200),   # lower third, off his face
        "c99": dict(values=["1%", "12%", "31%", "52%", "70%", "83%", "91%", "96%", "98%", "99%"],
                    suffix="", t_land=vo_film(49.03) - 0.03, cy=900, size=200),
    }
    for key, scene in (("c600", "c_stake"), ("c99", "c_give")):
        counters[key]["t0"], counters[key]["t1"] = run(scene, key)

    ch = start["c_charlie"]
    dialogue = [(at, "bestthing", a, b, 0.0, 1.0) for at, _, a, b in cold_pieces]
    dialogue += [(job_at, "job_voc", JOB_IN, JOB_OUT, 0.0, JOB_TEMPO), (favs_at, "favs", 15.25, 20.95, 0.0, 1.0),
                 (ch, "charlie_voc", 2.0, 6.0833, 0.0, 1.0)]
    dialogue += [(off + a, "vo", a, b, 0.0, 1.0) for off, a, b in vo_pieces]

    # My Way, as song time -> film time (see prep.build_audio_v3)
    mw_shift = start["c_myway"] + 0.03 - g["MW_I"]
    faced = start["c_end"] + 0.41
    music = dict(
        version=V,
        fourraws_at=3.85 if V == "B" else 0.66,                  # 4 Raws' track time at film 0
        fourraws_out=(start["c_favs"] - 0.34, start["c_favs"] + 0.30),
        mw_shift=mw_shift,                                      # film = song + mw_shift through "I did it my way"
        faced_film=faced,                                       # "I faced it all" (song 131.03)
        p2_end=faced - 0.53,                                     # the song (full mix) from 130.50 here
        coda_film=faced + 12.24,                                 # the last chord (song 266.1)
        world_film=job_film(2.12),                               # "world": A's drop (the stem from song 105.09)
        bed_film=g["MW_WAY_END"] + mw_shift,                     # A: My Way's opening, low, from the end of "way"
    )
    g.update(
        V3=V, ORDER=order, START=start, SCENES=scenes, TOTAL=total, VO_PIECES=vo_pieces, JOB_AT=job_at,
        JOB_IN=JOB_IN, JOB_OUT=JOB_OUT, JOB_TEMPO=JOB_TEMPO, vo_film=vo_film, job_film=job_film,
        film_words=film_words, COLD_OPEN=cold_open, COUNTERS=counters, DIALOGUE=dialogue, CHARLIE_T0=ch,
        MUSIC3=music, WALLS=WALLS, WALL_EVERY=WALL_EVERY, MW_SHIFT=mw_shift, MW_FACED_FILM=faced,
        MW_P2_END=faced - 0.53, MW_CODA_FILM=faced + 12.24,
    )
