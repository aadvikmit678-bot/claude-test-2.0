"""The colour film's shot table: v1 of the black-and-white table, before the photo-to-video swap (the user asked for
the swap in black and white only for now). tools/prep.py --color and tools/build.py --variant color read this file;
to give the colour film v2's videos, point them at shots.py instead.

v1's own notes:
The Palmer Luckey / Anduril film, shot for shot on the reference (Pinterest video #928304541956660973: a 13.03 s
black-and-white "intelligence file" trailer, 736x414, 391 frames at 30 fps, measured frame by frame in REFERENCE.md).

Every reference shot keeps its exact frames [a, b] (inclusive) and its devices; only the pictures change.
kind:  "vid"   a video: src (key in SOURCES), t (in-point, s), crop (x, y, w, h in source pixels) -> 1920x1080
       "img"   a photo: path, crop, zoom (z0, z1) over the shot, focus (fx, fy) the point the push centres on
       "plate" a made picture (prep.plate): paper, map, logo1, logo2, flare, phone, xray1, xray2, dossier, fprint,
               white, black, dust
grade: (lo, hi, gamma, s) levels from the lo/hi percentiles of the shot, then gamma, then an S-curve of strength s
fx:    {frame: treatment} for the reference's one- and two-frame devices (see prep.FX); other frames are "norm"
"""

WSJ_CROP = (0, 40, 1700, 956)           # the WSJ bug sits at x 1723-1823 in the top right: cropped away
SOURCES = {
    "wsj": "Can Palmer Luckey Reinvent the U.S. Defense Industry   WSJ.mp4",
    "fu": "Anduril Fight Unfair.mp4",
    "a39": "Video by anduril [0-39s].mp4",
    "a39b": "Video by anduril [0-39s] (2).mp4",
    "a44": "Video by anduril [0-44.6s].mp4",
    "cur": "Video by curiosity_films1 [0-18s].mp4",
    "mot": "Video by motionandmattr [0-54s].mp4",
}

G = (1, 99, 1.0, 0.35)                   # the house grade: full range, a firm S-curve
HIKEY = (1, 94, 0.55, 0.25)              # the reference's blown-out whites (CCTV poles, the jet, the operator)
LOWKEY = (2, 99.5, 1.35, 0.45)           # crushed blacks (silhouettes at the table, the end soldier)

SHOTS = [
    # 0-1 a still under the big reticle (the reference's woman in sunglasses): Palmer, WSJ interview
    dict(id="s01", a=0, b=1, kind="vid", src="wsj", t=323.0, crop=WSJ_CROP, grade=G),
    # 2-8 the tower looking up (Anduril HQ, Costa Mesa); a light streak on 7-8
    dict(id="s02", a=2, b=8, kind="vid", src="wsj", t=22.25, crop=WSJ_CROP, grade=G, fx={7: "leak", 8: "leak"}),
    # 9 the silhouette with the sketched doodles; 10-11 its negative
    dict(id="s03", a=9, b=9, kind="vid", src="wsj", t=22.5, crop=WSJ_CROP, grade=G, fx={9: "thrinv"}),
    dict(id="s04", a=10, b=11, kind="vid", src="fu", t=12.95, grade=G, fx={10: "thr", 11: "thr"}),
    # 12-16 the building coming down: a drone strike on a truck (Fight Unfair); 14 a crushed silhouette
    dict(id="s05", a=12, b=16, kind="vid", src="fu", t=12.95, grade=G, fx={14: "crush"}),
    # 17-29 storm cloud lit from below, flickering: the rocket-motor test in the dark
    dict(id="s06", a=17, b=29, kind="vid", src="fu", t=17.1, grade=G,
         fx={19: "bright", 20: "dim", 21: "dim", 22: "bright", 23: "bright", 25: "dim", 26: "dim", 27: "dim", 28: "dim", 29: "bright"}),
    # 30-31 a whip; 32-33 the white page; 34 the map; 35-36 black with dust
    dict(id="s07", a=30, b=31, kind="vid", src="fu", t=18.1, grade=G, fx={30: "blurh", 31: "blurh"}),
    dict(id="s08", a=32, b=33, kind="plate", name="paper"),
    dict(id="s09", a=34, b=34, kind="plate", name="map"),
    dict(id="s10", a=35, b=36, kind="plate", name="dust"),
    # 37-39 the seal over the map: Anduril's mark over Lattice's screens
    dict(id="s11", a=37, b=39, kind="plate", name="logo1"),
    # 40-44 the CCTV cameras on a pole, high key: a Sentry tower; 45-46 a whip
    dict(id="s12", a=40, b=44, kind="vid", src="a39b", t=1.3, grade=(6, 82, 0.5, 0.55)),
    dict(id="s13", a=45, b=46, kind="vid", src="a39b", t=1.5, grade=HIKEY, fx={45: "blurh", 46: "blurh"}),
    # 47-61 the seal huge and halftoned, "Bureau / File No.": Anduril's mark
    dict(id="s14", a=47, b=61, kind="plate", name="logo2", fx={47: "dim", 48: "dim"}),
    # 62-74 the rusted silos from below: the hull sections in Anduril's factory; 64 bright, 65-66 negative
    dict(id="s15", a=62, b=74, kind="vid", src="a39", t=13.6, grade=G, fx={64: "bright", 65: "inv", 66: "inv"}),
    # 75-83 the operator with the headset, high key and smeared; 84 the whip with the file text; 85-86 black
    # (the pilot in his headset from the WSJ piece, in negative: a dark profile on white, as the reference's)
    dict(id="s16", a=75, b=83, kind="vid", src="wsj", t=264.75, crop=(700, 150, 1000, 562), grade=G,
         fx={k: "invsmear" for k in range(75, 84)}),
    dict(id="s17", a=84, b=84, kind="vid", src="wsj", t=265.1, crop=(700, 150, 1000, 562), grade=G, fx={84: "invwhip"}),
    dict(id="s18", a=85, b=86, kind="plate", name="black"),
    # 87-96 the street under the blueprint lines: Palmer in his workshop; 87-88 smeared
    dict(id="s19", a=87, b=96, kind="vid", src="mot", t=41.15, grade=G, fx={87: "smear", 88: "smear"}),
    # 97-104 a run of whip blurs (the factory floor)
    dict(id="s20", a=97, b=104, kind="vid", src="a39", t=7.6, grade=G,
         fx={97: "blurh", 98: "blurh", 99: "blurh", 100: "blurdark", 101: "blurdark", 102: "blurh", 103: "blurh", 104: "blurbright"}),
    # 105-109 the light beam with the code numbers
    dict(id="s21", a=105, b=109, kind="plate", name="flare"),
    # 110-116 the phone on the newspapers, "TOP SECRET": Palmer on the screen; 112-113 stipple, 114 negative
    dict(id="s22", a=110, b=116, kind="plate", name="phone", zoom=(1.0, 1.035), fx={112: "stip", 113: "stip", 114: "inv"}),
    # 117-118 a dark texture; 119-121 the hill blowing up, in negative
    dict(id="s23", a=117, b=118, kind="vid", src="a44", t=30.0, grade=G, fx={117: "dim", 118: "dim"}, csat=0.45),
    dict(id="s23b", a=119, b=121, kind="vid", src="fu", t=21.0, grade=HIKEY),
    # 122-144 the archive photo and the face-tracking circle: Palmer with Lt Gen Garrant under ANDURIL; 124 negative
    dict(id="s24", a=122, b=144, kind="img", path="g41.jpg", crop=(0, 60, 1920, 1080), zoom=(1.0, 1.045), focus=(0.47, 0.42),
         grade=G, fx={124: "inv"}),
    # 145-146 a streak
    dict(id="s25", a=145, b=146, kind="vid", src="a39b", t=17.4, grade=G, fx={145: "blurh", 146: "blurh"}),
    # 147-156 the helicopter landing under the targeting HUD: the Ghost drone; 152-153 negative; 154 the scope
    dict(id="s26", a=147, b=153, kind="vid", src="wsj", t=32.3, crop=WSJ_CROP, grade=G, fx={152: "inv", 153: "inv"}),
    dict(id="s26b", a=154, b=154, kind="vid", src="a39b", t=2.2, grade=G, fx={154: "dim"}),
    dict(id="s26c", a=155, b=156, kind="vid", src="wsj", t=32.3 + 8 / 30, crop=WSJ_CROP, grade=G),
    # 157-158 the halftone portrait in the grid
    dict(id="s27", a=157, b=158, kind="img", path="c04.jpg", crop=(0, 260, 1998, 1124), zoom=(1.0, 1.0), focus=(0.5, 0.5),
         grade=G, fx={157: "halftone", 158: "halftone"}),
    # 159-168 the CCTV crowd with the street label: the factory floor; 159 negative
    dict(id="s28", a=159, b=168, kind="vid", src="a39", t=7.6, grade=HIKEY, fx={159: "inv"}),
    # 169-181 the CCTV highway: EagleEye's outline view
    dict(id="s29", a=169, b=181, kind="vid", src="a44", t=18.8, grade=G),
    # 182-184 the fighter on the white sky: Fury
    dict(id="s30", a=182, b=184, kind="vid", src="fu", t=11.5, grade=HIKEY),
    # 185-191 the classified documents: the Pentagon's report on the defense industrial base (shown in WSJ)
    dict(id="s31", a=185, b=186, kind="vid", src="wsj", t=312.4, crop=WSJ_CROP, grade=HIKEY, fx={185: "smearv", 186: "smearv"}),
    dict(id="s31b", a=187, b=189, kind="vid", src="wsj", t=314.6, crop=WSJ_CROP, grade=HIKEY),
    dict(id="s31c", a=190, b=191, kind="vid", src="wsj", t=316.6, crop=WSJ_CROP, grade=HIKEY),
    # 192-193 the aircraft in the dark noise: the tilt-rotor with its lights
    dict(id="s32", a=192, b=193, kind="vid", src="cur", t=6.4, grade=G, fx={192: "noisy", 193: "noisy"}),
    # 194-214 the bunker on the hill (a Sentry tower), the X-rays (Fury, Roadrunner), negatives and noise
    dict(id="s33", a=194, b=198, kind="vid", src="wsj", t=273.3, crop=WSJ_CROP, grade=G),      # the shot runs 272.65-274.69
    dict(id="s33x", a=199, b=201, kind="plate", name="xray1"),
    dict(id="s33y", a=202, b=204, kind="plate", name="xray2", fx={204: "inv"}),
    dict(id="s33c", a=205, b=214, kind="vid", src="wsj", t=273.3 + 11 / 30, crop=WSJ_CROP, grade=G,
         fx={205: "inv", 206: "inv", 209: "noisy", 212: "noisy", 213: "noisy"}),
    # 215-218 the drone's view with [REC]; 219-221 the targets on white
    # the factory floor from straight above, robot cells and rails (a39 11.2): the drone's view under its REC screen,
    # as the reference's street from above
    dict(id="s34", a=215, b=218, kind="vid", src="a39", t=11.2, grade=(2, 99.5, 1.3, 0.45)),
    dict(id="s35", a=219, b=221, kind="plate", name="white"),
    # 222-251 the device under the full HUD and timecode: Anduril's Pulsar unit (the shot runs 8.68-10.09);
    # 239 a dip, 244 the LED screen, 245-246 negative, 250-251 the flare
    dict(id="s36", a=222, b=251, kind="vid", src="a39b", t=8.75, grade=G,
         fx={239: "dark", 244: "dots", 245: "inv", 246: "inv", 250: "burst", 251: "burst"}),
    # 252-264 the archive photo of two men (stipple first): Palmer on the 2014 SVVR stage
    dict(id="s37", a=252, b=264, kind="img", path="g33.jpg", crop=(0, 180, 1920, 1080), zoom=(1.0, 1.03), focus=(0.4, 0.45),
         grade=G, fx={252: "stip", 253: "stip"}),
    # 265-278 men at the table against the window: the operators at their screens (WSJ, the shot runs 263.85-264.68)
    dict(id="s38", a=265, b=278, kind="vid", src="wsj", t=263.95, crop=WSJ_CROP, grade=G),
    # 279-288 the figure by the wall: the soldier sighting
    dict(id="s39", a=279, b=288, kind="vid", src="mot", t=35.0, grade=G),
    # 289-299 the crowd with raised arms: the Oculus crowd, 2014 (the WSJ caption cropped off)
    dict(id="s40", a=289, b=299, kind="vid", src="wsj", t=96.0, crop=(240, 0, 1351, 760), grade=G),
    # 300-303 the skyline through the bridge: Anduril's hangars at dusk
    dict(id="s41", a=300, b=303, kind="vid", src="a39", t=4.0, grade=G),
    # 304 lights in the dark; 305-306 the flash
    dict(id="s42", a=304, b=306, kind="vid", src="fu", t=14.6, grade=G, fx={304: "dim", 305: "burst", 306: "burst"}),
    # 307-308 the dossier
    dict(id="s43", a=307, b=308, kind="plate", name="dossier"),
    # 309-316 CIA.GOV over blurred shots: ANDURIL.COM (the words are in the composition)
    dict(id="s44", a=309, b=311, kind="vid", src="a39", t=22.0, grade=G, fx={309: "defocus", 310: "defocus", 311: "defocus"}),
    dict(id="s44b", a=312, b=314, kind="vid", src="a39b", t=17.4, grade=HIKEY, fx={312: "defocus", 313: "defocus", 314: "defocus"}),
    dict(id="s44c", a=315, b=316, kind="vid", src="a39", t=24.6, grade=HIKEY, fx={315: "defocus", 316: "defocus"}),
    # 317-326 the statue behind the rigging (stipple first): the flags and the hull in the hangar
    dict(id="s45", a=317, b=326, kind="vid", src="a39", t=19.6, grade=G, fx={317: "stip", 318: "stip"}),
    # 327-328 the fingerprint card
    dict(id="s46", a=327, b=328, kind="plate", name="fprint"),
    # 329-338 the man in profile: blurred, negative, then sharp under the ID panel: Palmer
    dict(id="s47", a=329, b=338, kind="vid", src="wsj", t=330.3, crop=WSJ_CROP, grade=G,
         fx={329: "defocus", 330: "defocus", 331: "defocus", 332: "invblur", 333: "invblur", 334: "invblur"}),
    # 339-343 the dishes close: a Sentry tower's sensor head
    dict(id="s48", a=339, b=343, kind="vid", src="a39b", t=2.05, grade=G),
    # 344-353 the station over the Earth, wireframe at the end: Fury over the desert
    dict(id="s49", a=344, b=353, kind="vid", src="a39b", t=38.1, grade=G, fx={352: "wire", 353: "wire"}),
    dict(id="s50", a=354, b=356, kind="plate", name="black"),
    # 357-379 the soldier seen from behind, the ID mark on his neck, fading out: Anduril's EagleEye soldier (a44 1.0),
    # cropped clear of the burned-in radar and graded so he is a dark figure against the bright ground, as the
    # reference's soldier against the sky; 357-358 out of focus, 359 a noise strip down the left edge
    dict(id="s51", a=357, b=379, kind="vid", src="a44", t=1.0, crop=(500, 100, 1420, 799), grade=(2, 99, 2.2, 0.6), csat=0.4,
         fx={357: "defocus", 358: "defocus", 359: "edgenoise", 374: "fade80", 375: "fade65", 376: "fade50", 377: "fade35",
             378: "fade22", 379: "fade12"}),
    dict(id="s52", a=380, b=390, kind="plate", name="black"),
]

TOTAL = 391
SCENES = [("c_open", 0, 37), ("c_seal", 37, 87), ("c_lines", 87, 122), ("c_track", 122, 169), ("c_feeds", 169, 222),
          ("c_hud", 222, 279), ("c_files", 279, 329), ("c_end", 329, 391)]


def check():
    """every frame 0..TOTAL-1 belongs to exactly one shot"""
    seen = {}
    for s in SHOTS:
        for k in range(s["a"], s["b"] + 1):
            assert k not in seen, f"frame {k} in {seen[k]} and {s['id']}"
            seen[k] = s["id"]
    missing = [k for k in range(TOTAL) if k not in seen]
    assert not missing, f"frames without a shot: {missing}"
    return True


if __name__ == "__main__":
    print(check(), len(SHOTS), "shots")
