"""Version 3 of the Warren Buffett film: the edit list for both versions (the user's Frame.io notes 1-26).

tools/edl.py hands over to this file when BUFFETT_V3=A or B is set: apply(globals()) replaces SCENES, VO_PIECES,
DIALOGUE, COUNTERS, COLD_OPEN, film_words, TOTAL and the rest with this version's, on its own film clock, so prep.py
and the build scripts read them under the same names.

Every scene is written on its own clock (seconds from the scene's first frame, snapped to 1/60 s) and the two versions
place the same scenes in a different order, so they share every baked picture:

  B  c_open c_name c_who c_job c_mill c_charlie c_stake c_favs c_myway c_same c_give c_end   (v2's order)
  A  the same order since its third round (the user's notes on A r2); until then c_favs and c_myway came after c_open.
     In its third round the user's own clip (c_oracle) stands in for c_name and the start of c_who

Version B keeps the second round's scenes. Version A's third round (scenes_local_a) changed five of them (the cold open's
texture, the song question cut short, two more flash clips in the job clip, the wall over the corridor, the Charlie
calls closer together) and has its own music, so it bakes into its own folder (assets/bg3a). Its fourth round (the
user's 16 Frame.io notes on A r3, f.io/8aCLDQiJ, and their requests with them) changes it again: the cold open all on
Buffett speaking, the pause after "Omaha" cut from the user's clip, "The world" on the walk, the mill line as the
motion graphic of reel DgiKYN7IpUS (build_v3.millmg), more B-roll at "1958", a video for the Gates still, and its music
(Succession to "flip phone", then My Way's instrumental steady into "I did it my way").
"""
import math
import os

V = os.environ.get("BUFFETT_V3", "B").upper()
# A r7's second hook (the user on r6: "changing the hook to 'Testing 1 million, 2 million' ... instead of our current
# hook line, and then directly 'Warren Buffett was the greatest investor of all time'"): BUFFETT_HOOK=test swaps the
# cold open for Buffett's mic check; everything after it is version A as it is, on a clock 5.77 s sooner
HOOK = os.environ.get("BUFFETT_HOOK", "").lower()
assert HOOK in ("", "test") and (not HOOK or V == "A"), HOOK
FPS = 60


def snap(t):
    return round(t * FPS) / FPS


ORDER = {
    "B": ["c_open", "c_name", "c_who", "c_job", "c_mill", "c_charlie", "c_stake", "c_favs", "c_myway", "c_same",
          "c_give", "c_end"],
    # version A, third round (the user's Frame.io notes on A r2, note 3): the song question and "I did it my way" back
    # in their first place, before "Through all of it"; no music until "world" (see prep.build_audio_v3)
    "A": ["c_open", "c_oracle", "c_who", "c_job", "c_mill", "c_charlie", "c_stake", "c_favs", "c_myway", "c_same",
          "c_give", "c_end"],
    # version M, the montage (the user on A r7): the hook, six of his lines, the song question at the halfway mark
    # and the sung "I did it my way", "The world is a great movie to watch", the sung end
    # r2 (the user on r1): "Testing, one million, two million" and "a wonderful business at a fair price" between
    # "with people I love" and "how rich you are"; the full answer "It's undoubtedly, it's My Way"; no music
    "M": ["c_open", "c_q1", "c_q2", "c_test", "c_wonder", "c_q3", "c_q4", "c_q5", "c_q6", "c_favs", "c_myway", "c_job",
          "c_end"],
}

# version A's texture (the user's notes 1, 2, 5, 8, 9, 13, 15 on A r2): the paper, dust and grain at TEX_A of version
# B's everywhere; a shot can set its own (tex=), and full=True drops the texture, the soft sides, the lens fringe and
# most of the mist (the footage at full quality)
TEX_A = 0.6
TEX = TEX_A if V == "A" else 1.0

# version A's Charlie clip with its silences cut (note 14): each call keeps its own shot of the clip, the pause before
# it taken out. CH_AUDIO: the kept sound, (scene time, source in, source out); CH_SHOTS: the pictures, (scene time,
# source frame of the first picture). The cuts fall on the clip's own (30 fps frames 80, 102, 126, 154) and each picture
# stays within a frame of its sound
# r7 (the user on r6: "when he says 'Charlie, Charlie, Charlie, Charlie,' remove the second Charlie"): the second call
# (source 2.98-3.3967, 25 frames at 60 fps) and its shot (source frame 83) are out; the third call follows the first
# straight away, its shot taken from source frame 108 (five frames sooner, still inside the clip's own shot 102-126)
# so it fills from the old cut at 0.65; the fourth and fifth calls, the squares and Munger come 25 frames sooner.
# r6 had: CH_AUDIO (0.0, 2.00, 2.85), (0.85, 2.98, 3.3967), (1.2667, 3.79, 4.24), (1.7167, 4.4333, 4.9667),
# (2.25, 5.3667, 5.95); CH_SHOTS (0.0, 60), (0.65, 83), (1.25, 113), (1.65, 131), (2.25, 161); CH_MUNGER 2.8333,
# CH_LEN 4.0833
CH_AUDIO = [(0.0, 2.00, 2.85), (0.85, 3.79, 4.24), (1.30, 4.4333, 4.9667), (1.8333, 5.3667, 5.95)]
CH_SHOTS = [(0.0, 60), (0.65, 108), (1.2333, 131), (1.8333, 161)]
CH_MUNGER = 2.4167                      # the cut to Munger's close-up
CH_LEN = 3.6667
CH_CALLS = [(2.15, 2.80), (3.89, 4.19), (4.56, 4.91), (5.48, 5.83)]   # the calls, source time:
# their voiced onsets, measured on the separated vocal (A r4, note 9: no word before he says it)

# version A's song question with "It's undoubtedly," cut (note 4): the question to 17.85, then the answer from 19.85
FAVS_Q, FAVS_A = (15.25, 17.85), (19.85, 21.0167)

# version A: the user's own clip for "Warren Buffett was the greatest investor of all time, the Oracle of Omaha, a man
# worth around $150 billion" (their request on A r2: oracle3_v6.mp4, 490 frames at 60 fps, its pictures and type their
# own), played as it is in place of the name mosaic and c_who's first 4.9 s. Its sound is the voiceover alone, from
# vo 0 at clip 0.0015 with 0.3667 s cut after "investor" (vo 3.2385 -> 3.6052 at clip 3.240), to "billion" ending on
# its last frame (vo 8.532); the mix lays our voiceover the same way (ORACLE_VO: the clip time of vo 0, vo in, vo out)
# A r4 (note 2, "remove that minor pause after Omaha, start directly with the man"): the clip's frames 302-325 (its grey
# dip after "Omaha" and the interview shot in it) are dropped, so the warp-out cuts straight to "A man" (466 frames); the
# voiceover loses its 0.40 s silence there too (vo 5.16 -> 5.56)
ORACLE_SRC = "user/oracle3_v6.mp4"      # under the scratch folder (the user's upload; not in git)
ORACLE_DROP = (302, 325)                # the clip's frames left out, first and last
ORACLE_LEN = (490 - (ORACLE_DROP[1] - ORACLE_DROP[0] + 1)) / FPS
ORACLE_VO = [(0.0015, 0.00, 3.2385), (-0.3652, 3.6052, 5.16), (-0.7652, 5.56, 15.30)]
WHO_A_FROM = 4.90                       # c_who's clock at the clip's end (vo 8.53): version A's c_who is the rest
# version A's first shot (the user's request on A r2): Buffett saying "The best thing you can do" beside Munger, the
# 2022 meeting's two-shot in sync with its sound (film t = source 64.62 + t), its logo painted out (prep.clean_best)
BEST_SHOT = dict(src="bestthing", at=64.62, crop=(255, 56, 825, 464), clean="best")
# A r4 (the user: "the same starting video of Warren Buffett speaking, not the B-rolls"; note 1: cut straight after
# "yourself"): five shots of that two-shot, each in sync with its own sound, one push across them (each shot starts at
# the last one's end scale). (scene in, scene out, source at scene 0 of the shot)
# The user on the r4 render: the two-shot only up to "exceptionally"; from "good at something" r3's B-roll exactly as it
# was. So two shots of it here, to "good"; then OPEN_A_CUTS: r3's cold open from its fifth shot (lasting 189, advisor
# 41.6, byint 15.937, becoming 9.2, e_house 0.6, funniest 234.2, min60 60, life307 202), each cut on the word r3's
# was on ("good", "something" + 0.013, "So", "investment" + 0.51, "by", "is", "that", "yourself"), to the cut after
# "yourself" (note 1)
OPEN_A = [(0.0, 1.5333, 64.62), (1.5333, 2.6333, 67.0433)]
OPEN_A_CUTS = [2.6333, 2.9333, 3.6833, 4.76, 5.10, 5.9833, 6.95, 7.5667, 7.9667]
# the "Testing" hook: the mic check at the University of Georgia's Terry College (src/testing.mp4), "Testing. One
# million, two million." from just before "Testing" (aligned 258.80, tools/words/test.json) to just before "okay"
# (260.92; "two million" ends 260.68), on one shot of him at the microphone: the window keeps him a little left of the
# middle, the whiteboard on his right for the type; the cold open's slow push. Its sound is the separated voice
# (sep/.../test_mix/vocals.wav, as version 1 had it): the hall's applause dies away under "Testing" in the source
TEST_A = (258.66, 260.86)
TEST_CROP = (100, 104, 448, 252)
COLD_A = [(0.25, "best1", 64.87, 66.14), (1.59, "best1", 67.10, 68.95), (3.65, "best2", 123.82, 125.02),
          (5.08, "best2", 125.98, 126.74), (5.94, "best2", 126.84, 127.80), (6.93, "best2", 128.37, 129.40)]
# ------------------------------------------------------------------------------------------- version A r8
# the user's Frame.io notes on A r6 (f.io share of buffett_v3a_60fps_r6, 7 Dec) and their two versions: the
# favourite-song hook (tools/hooks.py song) and this film, whose cold open note 1 asks to be faster ("The entire section
# is good, but feels way too slow - can speed up buffet's voice - can increase by making visuals faster"): his voice
# 1.2x (rubberband, the pitch kept) with its pauses closed to 0.04-0.10 s, and the Hemant Taneja reel's "He finds a
# founder building AI" (reel 25.08-26.67 s, measured frame by frame): seven upright strips of video, 274 px each, in
# from the left one every 5 frames (60 fps), each white as it lands; the line built word by word across them in the
# serif; then the strips go left to right, one every 3 frames, each white as the next shot takes its place. Then the
# rest of the line on fast flash cuts. (piece start on the film, source, source in, source out)
OPEN_T = 1.0     # A r9 (the user on r8: "Don't increase the speed, just keep the speed normal"): his own pace, with
# r8's pauses kept closed (each gap as r8 had it); r8's 1.2x times are mapped onto this clock by o8()
_T8 = 1.2
_COLD8 = [(0.08, "best1", 64.87, 66.00), (1.0717, "best1", 67.12, 68.88), (2.6384, "best2", 123.84, 125.04),
          (3.6784, "best2", 125.99, 126.74), (4.3334, "best2", 126.84, 127.64), (5.0801, "best2", 128.38, 129.42)]


def _cold(tempo):
    out, end_new, end_old = [], None, None
    for t, n, a, b in _COLD8:
        at = t if end_new is None else end_new + (t - end_old)
        out.append((round(at, 4), n, a, b))
        end_new, end_old = at + (b - a) / tempo, t + (b - a) / _T8
    return out


COLD_A8 = _cold(OPEN_T)


def o8(t):
    """an r8 cold-open time (his voice at 1.2x) on this clock: in a phrase, scaled; in a gap, its offset kept"""
    r = t
    for (t8, _, a, b), (tn, *_) in zip(_COLD8, COLD_A8):
        if t < t8:
            break
        l8 = (b - a) / _T8
        r = tn + (t - t8) * _T8 / OPEN_T if t < t8 + l8 else tn + (b - a) / OPEN_T + (t - t8 - l8)
    return snap(r)


OPEN_A8 = o8(5.95)                        # the cut 0.05 s after "yourself"
STRIP_T = tuple(o8(t) for t in (1.0667, 2.2833, 2.6333))   # the strips: in (on "is"), going from, gone (on "So")
STRIP_EVERY, STRIP_OUT_EVERY = 5, 3       # frames between strips landing, and between strips going
STRIPS = [  # (source, source time at the strips' start, centre x in the source frame): his youth to the meetings,
    # each his face in its strip for the strip's whole time and no burned-in text (checked on the bake's frames)
    ("becoming", 29.3, 857), ("e_sign", 0.5, 1059), ("archives", 140.0, 643), ("lasting", 560.0, 968),
    ("lasting", 712.0, 911), ("conversation", 100.0, 840), ("lasting", 640.0, 960)]
# the song question whole (the user: "'What is your favorite all-time song? Warren' is getting cut and I want that
# full line where Warren Buffett says 'It's undoubtedly ... it's My Way'"): the interviewer's "Warren?" (source
# 17.62-17.92, 19 dB under her question in the separated voice) is back and lifted, and so is "It's undoubtedly"
FAVS_FULL = (15.25, 21.0167)
# A r9 (the user on r8: "the first animation that you did here, like the Hemant Tanuja video, I want the same to be done
# for ... its My Way version also"): "It's undoubtedly, it's My Way." over seven more strips of him (none of the cold
# open's), on c_favs's clock: in just before "It's", going after "Way." is said, gone by the cut to c_myway
FAVS_STRIP_T = (3.4833, 5.2333, 5.7667)
STRIPS_FAVS = [("lasting", 262.0, 820), ("lasting", 420.0, 840), ("lasting", 170.4, 720), ("advisor", 41.6, 372),
               ("conversation", 130.0, 760), ("archives", 200.0, 600), ("byint", 15.0, 760)]
STRIP_SETS = {"open": None, "favs": STRIPS_FAVS}
WARREN = (17.58, 17.96, 13.0)             # the span lifted (source s) and by how much (dB)
# ------------------------------------------------------------------------------------------- version M: the montage
# the user on A r7: "a 1-minute montage video of Warren Buffett, like the starting clip ... him speaking, quotes,
# interviews", as Metro Media House curated him (reel DgeSFDTT9Ie): the hook is A's cold open to the cut after "good
# at something"; then six of his own lines, each in his own voice (Demucs's voice stem: the beds under three of them
# were music and applause) over Leanin (Slowed) from its second drop, which lands on the hook's last cut; each quote
# scene starts and ends on the drop's half-beats; then A's song question, the sung "I did it my way", "The world is a
# great movie to watch" over My Way's instrumental, and A's sung end with the lone tree held 3.75 s under the card
OPEN_M = OPEN_A_CUTS[2]                  # 3.6833: the cut after "something" (A's next shot was "So the best ...")
LEANIN_DROP, LEANIN_BEAT = 72.91, 0.9125   # Leanin (Slowed)'s second drop, track time, and its beat after it
HB_M = LEANIN_BEAT / 2
Q_LEAD, Q_TAIL = 0.08, 0.08              # a quote's first word after its cut; the least room after its last
# where those do not fit: the CBS close-up runs only from its cut at 543.00 to its cut to the interviewer at 545.80, so
# c_q3 is a half-beat shorter than its line asks (Q_BEATS) and takes the close-up from 543.02: "If" 0.10 s after the
# cut, the last frame the one before 545.80, "you." (to 545.78) 0.03 s over the cut to the hug. c_q2 (the archives
# clip, no cut until well after 47.0) takes that half-beat: he finishes "with people I love" and holds 0.8 s. The hug
# is B-roll: its line waits 0.25 s after the cut, the two voices 0.16 s apart rather than run together
Q_EDGES = {"c_q3": (0.03, -0.09), "c_q4": (0.25, 0.08)}
Q_BEATS = {"c_q2": 7, "c_q3": 6}           # half-beats a quote scene spans where its line's need does not set it


def q_edges(scene):
    """(lead, tail) of a quote scene: its first word's time after the cut, the room after its last word"""
    return Q_EDGES.get(scene, (Q_LEAD, Q_TAIL))
QUOTES_M = [   # scene, the separated voice (prep.AUDIO_SRC), its pieces in source seconds (words: tools/words/q_*.json)
    ("c_q1", "q_lucky", [(0.13, 3.74)]),           # "I was lucky in that I, I found out what I loved doing very early
                                                   #  in life." (the White House interview)
    ("c_q2", "q_love", [(43.86, 46.18)]),          # "I get to do what I love every day with people I love." (2014)
    ("c_test", "q_test", [(258.75, 260.72)]),      # r2: "Testing. One million, two million." (Terry College mic check)
    ("c_wonder", "q_wonder", [(606.40, 611.30)]),  # r2: "I would rather buy a wonderful business at a fair price than a
                                                   #  fair business at a wonderful price." (Lasting Lessons, a lecture)
    ("c_q3", "q_rich", [(543.05, 545.84)]),        # "If you really want to measure how rich you are, it's how many
                                                   #  people love you." (CBS)
    ("c_q4", "q_uncond", [(93.38, 94.86), (96.17, 97.52)]),   # "there's no power on earth [in my view] like
                                                   #  unconditional love" ("in my view" and its pause out)
    ("c_q5", "q_kind", [(147.47, 152.02)]),        # "I've never known anybody that was basically kind that died
                                                   #  without friends." (the 2023 meeting)
    ("c_q6", "q_vlucky", [(252.935, 254.72)]),     # "I just got very, very, very lucky." (Becoming Warren Buffett)
]
END_M = 17.0                             # the end on its own clock: A's 20.80 with the lone tree held 3.75 s


def quote_lengths():
    """the quote scenes' lengths: each from a half-beat of Leanin's drop (the first on OPEN_M) to the first half-beat
    that leaves its lead before its first word and its tail after its last (q_edges), or Q_BEATS half-beats"""
    t, out = OPEN_M, []
    for scene, _, pieces in QUOTES_M:
        lead, tail = q_edges(scene)
        need = lead + sum(b - a for a, b in pieces) + tail
        k = Q_BEATS.get(scene) or math.ceil(need / HB_M - 1e-9)
        assert k * HB_M >= need - 1e-6, (scene, k, need)
        end = t + k * HB_M
        out.append((scene, snap(end) - snap(t)))
        t = end
    return out


WHO_A_LEN = 6.5167                      # A r4 (note 4): c_who ends as "other." dies away (c_who 6.50)
JOB_SHIFT = 14 / FPS                    # A r4 (notes 4, 5): the job clip 0.2333 s sooner, "The world" on the walk
# A r4: the mill line as reel DgiKYN7IpUS's motion graphic (build_v3.millmg, over c_mill 0-3.60): "The Same man" over
# Charlie Rose 2012, then the paper; the roll of cloth plays in its vertical cut-out from 2.2167 (MILL_AT, at MILL_SPEED)
# and runs on full frame from 3.60 where the graphic ends
MG_END = 3.60
MILL_AT, MILL_SPEED = 4.76, 0.85
# the graphic's parts on c_mill's clock (prep.mg_assets bakes their pictures into assets/mg, build_v3.millmg lays them
# out): the white dots over Charlie Rose (the user's dot overlay turned to 16:9), the paper (black dots fading off it),
# the stepped frame's pictures behind "Berkshire Hathaway" (its cards from `cards`, one every 4 frames), the cut-out
MG_T = dict(dots=(0.55, 0.7833), paper=(0.7833, MG_END), frame=(1.0333, 2.2167), cards=1.2333, cut=(2.2167, MG_END))

NEW_SOURCES = {
    "lasting":      ("new/lasting.mp4", None),        # Lasting Lessons (1080p 30 fps): the office, Georgetown, the 1980s
    "archives95":   ("new/archives95.mp4", None),     # Charlie Rose 2012, CNBC 2013, Goldman stage 2014, Bloomberg 2016
    "min60":        ("new/min60.mp4", None),          # 60 Minutes: the library interview, the walk with Howard
    "conversation": ("new/conversation.mp4", None),   # the blue-wall interview
    "life222":      ("src/life222.mp4", None),        # A r8: the strips (him reading at his desk)
    "bfull":        ("new/bfull_mcd.mp4", None),      # Becoming Warren Buffett 203-245 s: the drive-thru (360p)
    "tour_360":     ("new/tour_360.mp4", (40, 0, 512, 288)),   # CNN Money's tour of his office (360p); its bug
                                                               # bottom-right (x 464-624, y 296-319) cropped off
    "e_crowd":      ("doc/e_crowd.mp4", None),        # 2025 news interview; its banner from y 840
    "advice2023":   ("src/advice2023.mp4", (260, 30, 1250, 703)),   # M: the 2023 meeting (1080p); burned-in subtitles
                                                      # from y 880, the YAPSS mark top-right, the CNBC credit bottom-right
}

# the job clip: "The world is a great movie to watch ... And life is wonderful then." (note 14: cut after "then.")
JOB_IN, JOB_OUT, JOB_TEMPO = 1.95, 12.95, 1.08
JOB_LOCAL = 0.526                       # the job clip's source 1.95 on c_job's clock (A r4: JOB_SHIFT sooner)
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
# version A (the user's request on A r2: the Rick Rubin reel's "countless others"): no centre clip; the corridor shot
# runs on behind, a white flash, Buffett's black-and-white cut-out rises into the centre cell and the eight clips land
# round him. The cut-out: <scratch>/wb/cut/buffett12_cut_bw.png (1080 x 1350), scaled so his hair top rests on the
# centre cell's top and his eyes just under the frame's middle
WALLS["berkshire_a"] = dict(
    tiles=WALLS["berkshire"]["tiles"],
    cutout=dict(path="cut/buffett12_cut_bw.png", scale=0.78, face_x=400, hair_y=91, rest_top=362, dim=0.55),
)


def scenes_local(S, CHARLIE_BAND):
    """name -> (length, shots on the scene's clock | "mosaic")"""
    loc = scenes_local_b(S, CHARLIE_BAND)
    if V in ("A", "M"):
        loc.update(scenes_local_a(S, CHARLIE_BAND, loc))
    if V == "M":
        loc.update(scenes_local_m(S, loc))
    return loc


def scenes_local_m(S, loc):
    """version M's own scenes; its song question, "I did it my way" and job clip are A's as they are"""
    z3 = dict(zoom=(1.0, 1.03))
    out = {}
    hook = [s for s in loc["c_open"][1] if s["t0"] < OPEN_M - 1e-6]
    assert abs(hook[-1]["t1"] - OPEN_M) < 1e-6, hook[-1]
    out["c_open"] = (OPEN_M, hook)
    L = dict(quote_lengths())

    def half(k):                                     # the k-th half-beat after a quote scene's cut
        return snap(k * HB_M)

    out.update({
        # "I was lucky in that I, I found out" on him; "what I loved doing very early in life" on his boyhood portrait
        "c_q1": (L["c_q1"], [S(0.0, half(5), "advisor", 0.05, crop=(92, 52, 752, 423), **z3),     # the WH.GOV bug off
                             S(half(5), L["c_q1"], "becoming", 20.52, speed=0.82, crop=(96, 0, 1088, 612), **z3)]),
        "c_q2": (L["c_q2"], [S(0.0, L["c_q2"], "archives", 43.78, crop=(235, 140, 870, 489), **z3)]),   # no "2014", no
                                                                                                    # Blankfein
        "c_q3": (L["c_q3"], [S(0.0, L["c_q3"], "cbs560", 543.05 - q_edges("c_q3")[0], crop=(0, 0, 1080, 608),
                               **z3)]),     # above the CBS sun; the close-up between its two cuts (Q_EDGES)
        "c_q4": (L["c_q4"], [S(0.0, L["c_q4"], "becoming", 48.32, speed=0.71, crop=(64, 0, 1088, 612), **z3)]),  # with
                                                                                    # his wife, held over the whole line
        # "I've never known anybody that was basically kind" on him (the 2023 meeting, its subtitles and watermark off);
        # "that died without friends" on him and Munger at the meeting's table, cut in his pause after "kind"
        "c_q5": (L["c_q5"], [S(0.0, half(7), "advice2023", 147.39, crop=(260, 30, 1250, 703), **z3),
                             S(half(7), L["c_q5"], "lasting", 29.0, **z3)]),
        "c_q6": (L["c_q6"], [S(0.0, L["c_q6"], "life307", 252.855, crop=(380, 0, 1536, 864), **z3)]),   # the HBO credit off
        # r2: the mic check on its lecture tape (the Testing hook's crop and unsharp mask), and the wonderful-business
        # line at the lecture (its 4:3 picture inside the frame's bars cropped as c_end's shot of the same talk)
        "c_test": (L["c_test"], [S(0.0, L["c_test"], "testing", 258.75 - Q_LEAD, crop=TEST_CROP, sharp=0.9, **z3)]),
        "c_wonder": (L["c_wonder"], [S(0.0, L["c_wonder"], "lasting", 606.40 - Q_LEAD, crop=(250, 60, 1424, 801),
                                       **z3)]),
        # r2 (the user: "when he says 'my way', I want you to add that line also ... it is undoubtedly"): the whole
        # answer, as version B has it: the question to the clip's cut at 17.985, then "It's undoubtedly, it's My Way"
        "c_favs": (5.77, [S(0.00, 2.7333, "favs", 15.25, bloom_in=0.20, grad=0.55, **z3),
                          S(2.7333, 5.77, "favs", 17.9833, zoom=(1.0, 1.05), focus=(0.5, 0.4), bloom_out=0.12)]),
    })
    end = loc["c_end"][1]
    out["c_end"] = (END_M, end[:-1] + [dict(end[-1], t1=END_M)])
    return out


def scenes_local_a(S, CHARLIE_BAND, b):
    """version A's own scenes: the third round (the user's 18 Frame.io notes on A r2) and the fourth (their 16 notes on
    A r3, f.io/8aCLDQiJ, and the requests with them)"""
    z2, z3 = dict(zoom=(1.0, 1.02)), dict(zoom=(1.0, 1.03))
    # r4: the cold open on the 2022 two-shot, Buffett speaking, up to "exceptionally" (one push across its two shots),
    # then r3's B-roll as it was (b's cold open from its fifth shot, the texture down, "that develops" at full quality,
    # no bloom out: note 1's cut straight after "yourself")
    c_open, z = [], 1.0
    for t0, t1, at in OPEN_A:
        c_open.append(S(t0, t1, src="bestthing", at=at, crop=BEST_SHOT["crop"], clean="best", tex=0.35, zoom=(z, z)))
        z *= 1.0 + min(0.06, 0.012 * (t1 - t0))
    for s, t0, t1 in zip(b["c_open"][1][4:], OPEN_A_CUTS[:-1], OPEN_A_CUTS[1:]):
        d = dict(s, t0=t0, t1=t1, tex=0.35)
        d.pop("bloom_out", None)
        if d["src"] == "min60":
            d["full"] = True
        c_open.append(d)
    # the user's clip for the name and "the Oracle of Omaha ... $150 billion"; c_who runs on from its last frame ("who
    # still counted his change"), the drive-thru window from its own cut (source 2.50), 0.25 s before "who"; r4 (note 4):
    # it ends as "other." dies away
    who = [s for s in b["c_who"][1] if s["t0"] >= 5.12 - 1e-6]
    who = ([dict(who[0], t0=0.0, t1=who[0]["t1"] - WHO_A_FROM, at=2.52)]
           + [dict(s, t0=s["t0"] - WHO_A_FROM, t1=s["t1"] - WHO_A_FROM) for s in who[1:]])
    who = [s for s in who if s["t0"] < WHO_A_LEN - 1e-6]
    who[-1] = dict(who[-1], t1=WHO_A_LEN)
    # notes 8, 9 on A r2: "to sleepwalk" and the walk at full quality; r4: the whole clip JOB_SHIFT sooner
    job = [dict(s, full=True) if (s["src"], s["at"]) in (("unreel", 0.3), ("e_walk", 3.0)) else s for s in b["c_job"][1]]
    job = [dict(s, t0=s["t0"] - JOB_SHIFT, t1=s["t1"] - JOB_SHIFT) for s in job if s["t0"] >= 3.23 - 1e-6]
    ch = []
    for k, (t0, f) in enumerate(CH_SHOTS):
        t1 = CH_SHOTS[k + 1][0] if k + 1 < len(CH_SHOTS) else CH_MUNGER
        at = 2.0 if f == 60 else f / 30 - 0.004        # just before the frame: ffmpeg's seek keeps it
        ch.append(S(t0, t1, "charlie", at, crop=CHARLIE_BAND, clean="charlie", full=True,
                    squares=(k == len(CH_SHOTS) - 1), **z3))
    # r4 (note 14, "more B-roll here"): "He lived in the same house he bought in 1958 for $31,500" on three shots, not one
    same = []
    for s in b["c_same"][1]:
        if s["src"] == "e_house":
            same += [S(3.24, 3.9167, "e_house", 4.0, **z3),                                  # the house
                     S(3.9167, 5.0833, "e_house", 11.6, **z3),                                # the young man's portrait
                     S(5.0833, 6.40, "min60", 34.75, crop=(240, 100, 1600, 900), dim=0.6, **z3)]   # "$31,500"
        elif s["src"] != "min60":
            same.append(s)
    # r4 (note 15, "this b-roll photo is very bad, make a video"): the 99% run's still swapped for the stage with Gates
    give = [S(s["t0"], s["t1"], "funniest", 287.2, dim=0.5, counter="c99") if (s["src"], s["at"]) == ("cbs560", 406.5)
            else s for s in b["c_give"][1]]
    open_len = OPEN_A_CUTS[-1]
    # r8 (note 1 on A r6): the cold open fast. The two-shot at his 1.2x for "The best thing you can do" (its picture
    # 1.2x too, in sync); the Hemant strips for "is to be exceptionally good at something"; then r3's B-roll on a flash
    # cut a phrase: the office "So the best", "investment", the house "by far", "is anything", "that develops",
    # "yourself" (each from r7's own framing)
    broll = {s["src"]: s for s in b["c_open"][1][4:]}
    nxt = dict(broll["byint"], t0=STRIP_T[2], t1=o8(2.6333 + 0.45), tex=0.35)
    nxt.pop("bloom_out", None)
    flash = dict(flash=0.8, tex=0.35)
    c_open = [
        S(0.0, STRIP_T[0], "bestthing", COLD_A8[0][2] - COLD_A8[0][0] * OPEN_T, crop=BEST_SHOT["crop"], clean="best",
          tex=0.35, speed=OPEN_T),
        S(STRIP_T[0], STRIP_T[2], STRIPS[0][0], STRIPS[0][1], strips=True, out_from=STRIP_T[1], exit_to=nxt, tex=0.35),
        nxt,
        dict(broll["becoming"], t0=o8(3.0833), t1=o8(3.6667), **flash),               # "investment"
        dict(broll["e_house"], t0=o8(3.6667), t1=o8(4.3167), **flash),                # "by far"
        dict(broll["funniest"], t0=o8(4.3167), t1=o8(5.0667), **flash),               # "is anything"
        dict(broll["min60"], t0=o8(5.0667), t1=o8(5.5833), full=True, flash=0.8),     # "that develops"
        dict(broll["life307"], t0=o8(5.5833), t1=OPEN_A8, **flash),               # "yourself"
    ]
    for s in c_open:
        s.pop("bloom_out", None)
    open_len = OPEN_A8
    # r8 (note 3: "this broll stays for way too long"): the framed ledger only under "A $10,000", then the papers
    # signed under "investment" and the mill's BERKSHIRE HATHAWAY sign under "in Berkshire"; the mill floor from the
    # second "in", where "1965" rolls in (note 4: "no animation, no highlight / emphasis on '1965'": the user's preset
    # crisis-date-grid's year, the first frames a negative, then 1972, 1969, 1967 and 1965 held, with the glow).
    # Note 6 ("it'd be good if there was a transition here"): "60 years" zooms through a white flash into the song
    # question, which comes out of it zooming back
    stake = b["c_stake"][1]
    assert (stake[0]["src"], stake[1]["src"]) == ("tour_360", "g_mill"), stake[:2]
    stake = [S(0.00, 1.0333, "tour_360", 25.0, crop=(40, 0, 512, 288), zoom=(1.0, 1.02), dim=0.55),
             S(1.0333, 1.5833, "e_signing", 3.4, **z3),
             S(1.5833, 2.0833, "e_signing", 0.4, **z3),
             dict(stake[1], t0=2.0833, year="y1965")] + stake[2:]
    stake[-1] = dict(stake[-1], zout=0.20, bloom_out=0.14)
    if HOOK == "test":
        open_len = snap(TEST_A[1] - TEST_A[0])
        c_open = [S(0.0, open_len, "testing", TEST_A[0], crop=TEST_CROP, tex=0.35, zoom=(1.0, 1.04),
                    sharp=0.9)]                     # 448 x 252 of a 640 x 480 lecture tape: an unsharp mask
    return {
        "c_open": (open_len, c_open),
        "c_oracle": (ORACLE_LEN, "clip"),
        "c_who": (WHO_A_LEN, who),
        # r8: the question and the answer whole ("song? Warren?" and "It's undoubtedly, it's My Way"), the clip's own
        # cut at 17.985 from her to him; in out of note 6's zoom through the white
        "c_favs": (snap(FAVS_FULL[1] - FAVS_FULL[0]), [
            S(0.00, 2.7333, "favs", FAVS_FULL[0], bloom_in=0.20, zin=0.30, grad=0.55, **z3),
            S(2.7333, FAVS_STRIP_T[0], "favs", 17.9833, zoom=(1.0, 1.05), focus=(0.5, 0.4)),
            # r9: the Hemant strips for "It's undoubtedly, it's My Way.", going to him as he finishes it
            S(FAVS_STRIP_T[0], FAVS_STRIP_T[2], STRIPS_FAVS[0][0], STRIPS_FAVS[0][1], strips="favs",
              out_from=FAVS_STRIP_T[1], tex=0.35,
              exit_to=S(FAVS_STRIP_T[2], FAVS_STRIP_T[2] + 0.4, "favs", FAVS_FULL[0] + FAVS_STRIP_T[2],
                        zoom=(1.03, 1.05), focus=(0.5, 0.4))),
        ]),
        "c_stake": (b["c_stake"][0], stake),
        # r4 (notes 4, 5): "The world" on the walk, then "is a", "great", "movie", "to watch" each on a clip of another
        # year in on the soft flash and its click; the rest of the job clip JOB_SHIFT sooner
        "c_job": (snap(11.30 - JOB_SHIFT), [
            S(0.00, 0.70, "life307", 39.95, bloom_in=0.20, **z3),                          # "The world": the walk
            S(0.70, 0.8667, "lasting", 171.0, crop=(150, 40, 1600, 900), flash=0.62),      # "is a": by the blinds
            S(0.8667, 1.0833, "lasting", 262.0, flash=0.62),                               # "great" (the 1980s)
            S(1.0833, 1.35, "conversation", 130.0, flash=0.62),                            # "movie"
            S(1.35, 2.10, "archives95", 55.6, crop=(260, 90, 880, 495), flash=0.62),       # "to watch" (2016)
            S(2.10, 3.00, "life307", 212.75, **z3),                                        # "but you don't want"
        ] + job),
        # r4: the motion graphic over 0-3.60 (build_v3.millmg): Charlie Rose 2012 under "The Same man" (its first five
        # frames punched in, as the reel's), then the paper; the roll of cloth under it runs on in time with its cut-out
        # and comes up full frame at 3.60; the corridor 2 frames before "into", the wall at "trillion-dollar" as before
        "c_mill": (7.43, [
            S(0.00, 0.0833, "archives95", 6.40, crop=(584, 113, 1108, 623)),
            S(0.0833, 0.7833, "archives95", 6.4833, crop=(476, 56, 1440, 810), dots=MG_T["dots"]),
            S(0.7833, MG_END, "e_mill", MILL_AT - (2.2167 - 0.7833) * MILL_SPEED, bw=True, speed=MILL_SPEED),
            S(MG_END, 4.3167, "e_mill", MILL_AT + (MG_END - 2.2167) * MILL_SPEED, bw=True, speed=MILL_SPEED, **z3),
            S(4.3167, 6.13, "tour_360", 65.6 + 4.3167 - 3.78, crop=(40, 0, 512, 288), wall="berkshire_a",
              wall_at=4.7333, tex=0.3, **z3),
            S(6.13, 7.43, "g_table", 4.0, **z3),
        ]),
        # notes 14, 15 on A r2: the calls closer together, the whole clip at full quality, the squares into Munger
        "c_charlie": (CH_LEN, ch + [S(CH_MUNGER, CH_LEN, "e_munger", 6.0, full=True, **z3)]),
        "c_same": (b["c_same"][0], same),
        "c_give": (b["c_give"][0], give),
    }


def scenes_local_b(S, CHARLIE_BAND):
    """version B's scenes (and version A's before its third round)"""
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
            if "wall_at" in s:                           # the wall's white frame, on the film clock
                d["wall_at"] = snap(a + snap(s["wall_at"]))
            if "out_from" in s:                          # A r9: the strips' way out (and its shot), on the film clock
                d["out_from"] = snap(a + snap(s["out_from"]))
            if isinstance(s.get("exit_to"), dict) and s["exit_to"] is not None and a > 0:
                d["exit_to"] = dict(s["exit_to"], t0=snap(a + snap(s["exit_to"]["t0"])),
                                    t1=snap(a + snap(s["exit_to"]["t1"])))
            if "dots" in s:                              # the mill graphic's white dots, on the film clock
                d["dots"] = tuple(snap(a + snap(t)) for t in s["dots"])
            out.append(d)
        assert abs(out[0]["t0"] - a) < 1e-9 and abs(out[-1]["t1"] - snap(a + length)) < 1e-9, name
        for p, q in zip(out[:-1], out[1:]):
            assert abs(p["t1"] - q["t0"]) < 1e-9, (name, p, q)
        scenes.append((name, a, snap(a + length), out))

    # the voiceover in four pieces: (film time of vo 0, vo in, vo out)
    munger = CH_MUNGER if V == "A" else 4.0833                     # the cut to Munger, "Charlie Munger" on it
    if V == "M":            # the montage has no voiceover: his own voice only
        vo_pieces = []
    else:
        if V == "A":        # the user's clip carries vo 1 to "billion", cut as it is (ORACLE_VO); c_who the rest
            vo_pieces = [(start["c_oracle"] + d, a, b) for d, a, b in ORACLE_VO]
        else:
            vo_pieces = [(start["c_name"] + 0.38, 0.00, 15.30)]
        vo_pieces += [(start["c_mill"] - 15.55, 15.40, 22.91),
                      (start["c_charlie"] + munger + 0.0067 - 22.91, 22.91, 32.40),
                      (start["c_same"] - 32.64, 32.40, VO_END)]
    job_at = start["c_job"] + JOB_LOCAL - (JOB_SHIFT if V in ("A", "M") else 0.0)
    quote_pieces = []       # M: (film time, voice key, source in, out), each quote's pieces back to back
    if V == "M":
        for scene, key, pieces in QUOTES_M:
            at = start[scene] + q_edges(scene)[0]
            for a, b in pieces:
                quote_pieces.append((at, key, a, b))
                at += b - a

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
    tempo = 1.0
    if V == "A":            # r8 (note 1 on A r6): his six phrases at 1.2x, the pauses closed
        cold_pieces = [(c0 + t, n, a, b) for t, n, a, b in COLD_A8]
        tempo = OPEN_T
        if HOOK == "test":
            cold_pieces, tempo = [(c0, "test", TEST_A[0], TEST_A[1])], 1.0
    elif V == "M":          # the hook: to "good at something"
        cold_pieces = [(c0 + t, n, a, b) for t, n, a, b in COLD_A[:2]]
    cold_open = [[(w["text"], at + (w["src_start"] - a) / tempo, at + (w["src_end"] - a) / tempo) for w in _words(n)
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
            s0, s1 = w["src_start"], w["src_end"]
            if V == "A" and False:                       # note 4: "It's undoubtedly," cut (A r8, M r2: back in)
                if s0 < FAVS_Q[1]:
                    out.append((w["text"], favs_at + s0 - FAVS_Q[0], favs_at + s1 - FAVS_Q[0], "favs"))
                elif s0 >= FAVS_A[0]:
                    d = favs_at + FAVS_Q[1] - FAVS_Q[0] - FAVS_A[0]
                    out.append((w["text"], d + s0, d + s1, "favs"))
                continue
            out.append((w["text"], favs_at + s0 - 15.25, favs_at + s1 - 15.25, "favs"))
        for at, key, a, b in quote_pieces:              # M: his six lines, each word where its piece plays
            out += [(w["text"], at + w["src_start"] - a, at + w["src_end"] - a, "q") for w in _words(key)
                    if a - 1e-6 <= w["src_start"] < b]
        if V == "A":                                     # his five calls of "Charlie" (note 14's type)
            for c0, c1 in CH_CALLS:
                t, a, b = next((t, a, b) for t, a, b in CH_AUDIO if a <= c0 < b)
                out.append(("Charlie", start["c_charlie"] + t + c0 - a,
                            start["c_charlie"] + t + min(c1, b) - a, "charlie"))
        return sorted(out, key=lambda x: x[1])

    def run(scene, key):
        """the span of the shots that carry counter `key` in `scene`"""
        sh = [s for n, _, _, shots in scenes if n == scene for s in shots if s.get("counter") == key]
        return sh[0]["t0"], sh[-1]["t1"]

    counters = {} if V == "M" else {
        "c150": dict(values=["$1", "$9", "$27", "$48", "$71", "$92", "$110", "$126", "$138", "$146", "$150"],
                     suffix=" billion", t_land=vo_film(7.68) - 0.03, cy=900, size=200),
        "c600": dict(values=["$10,000", "$84,000", "$1 million", "$9 million", "$48 million", "$140 million",
                             "$290 million", "$430 million", "$530 million", "$585 million", "$600 million"],
                     suffix="", t_land=vo_film(29.95) - 0.03, cy=900, size=200),   # lower third, off his face
        "c99": dict(values=["1%", "12%", "31%", "52%", "70%", "83%", "91%", "96%", "98%", "99%"],
                    suffix="", t_land=vo_film(49.03) - 0.03, cy=900, size=200),
    }
    if V == "A":            # r8 (notes 2, 5, 7, 9 on A r6): the figures in the serif of the captions (Termes, the
        # "Cherry Coke" type), counting: a new figure every 3 frames, sharp, each a step on from the last, landing on
        # the spoken figure; the words before each figure set tight over it as the Rick Rubin reel's kicker ("won • /
        # nine Grammys"): "worth over", "more than"
        def onset(word, after):
            return next(vo_film(w["src_start"]) for w in _words("vo")
                        if w["text"].strip(".,").lower() == word and w["src_start"] >= after)
        counters["c600"].update(
            values=["$10,000", "$14,000", "$22,000", "$35,000", "$60,000", "$100,000", "$180,000", "$320,000",
                    "$550,000", "$1 million", "$2 million", "$4 million", "$8 million", "$15 million", "$27 million",
                    "$45 million", "$75 million", "$120 million", "$180 million", "$260 million", "$340 million",
                    "$420 million", "$490 million", "$540 million", "$575 million", "$595 million", "$600 million"],
            step=3, tick=True, font="termes", size=190, kicker="worth over", t_kick=onset("worth", 27.0))
        counters["c99"].update(
            values=["1%", "4%", "9%", "15%", "22%", "30%", "38%", "46%", "54%", "61%", "68%", "74%", "80%", "85%",
                    "89%", "92%", "95%", "97%", "98%", "99%"],
            step=3, tick=True, font="termes", size=210, kicker="more than", t_kick=onset("more", 46.0))
    years = {}
    if V == "A":            # r8 (note 4): "in 1965" as the preset crisis-date-grid's year (its frame by frame, 60 fps)
        y_src = next(w["src_start"] for w in _words("vo") if w["text"].startswith("1965"))
        y_on = vo_film(y_src)
        in_on = vo_film(max(w["src_start"] for w in _words("vo") if w["text"] == "in" and w["src_start"] < y_src))
        years["y1965"] = dict(t_on=y_on, t_kick=in_on, kicker="in", size=250, cy=545,
                              seq=[(4, "1965", "neg"), (6, "1972", "grey"), (4, "1969", ""), (4, "1967", ""),
                                   (0, "1965", "hold")])
    for key, scene in (() if V == "M" else (("c600", "c_stake"), ("c99", "c_give"))):
        counters[key]["t0"], counters[key]["t1"] = run(scene, key)
    if V == "A":
        del counters["c150"]                             # the user's clip has its own $150 billion

    ch = start.get("c_charlie")
    dialogue = [(at, "test_voc" if n == "test" else "bestthing", a, b, 0.0, tempo) for at, n, a, b in cold_pieces]
    dialogue += [(job_at, "job_voc", JOB_IN, JOB_OUT, 0.0, JOB_TEMPO)]
    if V == "M":            # the song question's two voices without the clip's room and bed; the six quotes
        dialogue += [(favs_at, "favs_voc", 15.25, 20.95, 0.0, 1.0)]    # r2: the whole answer, "It's undoubtedly"
        dialogue += [(at, key, a, b, 0.0, 1.0) for at, key, a, b in quote_pieces]
    elif V == "A":
        # r8: the two voices alone (Demucs's voice stem; no bed under them, as the user asked for the first part),
        # whole, "Warren?" lifted (prep.build_audio_v3, WARREN)
        dialogue += [(favs_at, "favs_voc", FAVS_FULL[0], 20.95, 0.0, 1.0)]
        dialogue += [(ch + t, "charlie_voc", a, b, 0.0, 1.0) for t, a, b in CH_AUDIO]
    else:
        dialogue += [(favs_at, "favs", 15.25, 20.95, 0.0, 1.0), (ch, "charlie_voc", 2.0, 6.0833, 0.0, 1.0)]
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
        drop_out=(start["c_favs"] - 0.34, start["c_favs"] + 0.30),   # A r3: the drop out under the song question
        # A r4 (the user's request, notes 12, 13): Succession's opening from its track 15.10 (where the tune starts) at
        # film 0 to "flip phone", then My Way's instrumental from there, steady into "I did it my way"
        succession_at=15.10,
        flip_film=next((off + w["src_start"] for w in _words("vo") for off, a, b in vo_pieces
                        if w["text"].strip(".,").lower() == "flip" and a <= w["src_start"] < b), None),
        # M: Leanin (Slowed) from film 0, its second drop on the hook's last cut; out under the song question as
        # 4 Raws is in B
        leanin_at=LEANIN_DROP - OPEN_M,
        leanin_out=(start["c_favs"] - 0.34, start["c_favs"] + 0.30),
    )
    g.update(
        V3=V, ORDER=order, START=start, SCENES=scenes, TOTAL=total, VO_PIECES=vo_pieces, JOB_AT=job_at,
        JOB_IN=JOB_IN, JOB_OUT=JOB_OUT, JOB_TEMPO=JOB_TEMPO, vo_film=vo_film, job_film=job_film,
        film_words=film_words, COLD_OPEN=cold_open, COUNTERS=counters, YEARS=years, DIALOGUE=dialogue, CHARLIE_T0=ch,
        HOOK=HOOK, QUOTE_PIECES=quote_pieces, END_M=END_M, MUSIC3=music, WALLS=WALLS, WALL_EVERY=WALL_EVERY, MW_SHIFT=mw_shift, MW_FACED_FILM=faced,
        MW_P2_END=faced - 0.53, MW_CODA_FILM=faced + 12.24, TEX=TEX, CH_MUNGER=munger, ORACLE_SRC=ORACLE_SRC,
        ORACLE_DROP=ORACLE_DROP, MG_T=MG_T, MG_END=MG_END, MILL_AT=MILL_AT, MILL_SPEED=MILL_SPEED,
        STRIPS=STRIPS, STRIP_T=STRIP_T, STRIPS_FAVS=STRIPS_FAVS, FAVS_STRIP_T=FAVS_STRIP_T, STRIP_SETS=STRIP_SETS, STRIP_EVERY=STRIP_EVERY, STRIP_OUT_EVERY=STRIP_OUT_EVERY, WARREN=WARREN,
        OPEN_T=OPEN_T,
    )
