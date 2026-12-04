"""Cut the shots used by the cal-ai film out of the Drive sources.

Usage (from cal-ai/):  SRC=<folder with the Drive files> python3 -I tools/prep_media.py [--v2|--v3|--v4|--v6] [--only=id,id,...]
  --v2 / --v3 / --v4 / --v6 make only that version's lists; --only makes just the named clips, stills or steps
  (mosaic, slide_top, next, sf3_right). v4 also reads Pexels files from SRC (see V4_VIDEOS).

Drive folder "Seth Sternberg Edit" (files renamed on download, see tools/drive_files.tsv).
Every clip is re-encoded to H.264 (CRF 18, keyframe every 12 frames for exact seeking),
no audio, sized to cover 1920x1080 unless the entry keeps its own size (cards).
Stills are written as JPEG (q 2). Crops are in source pixels: (x, y, w, h).
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get("SRC")
if not SRC:
    sys.exit("set SRC to the folder with the Drive files")
CLIPS = os.path.join(HERE, "assets", "clips")
IMG = os.path.join(HERE, "assets", "img")
os.makedirs(CLIPS, exist_ok=True)
os.makedirs(IMG, exist_ok=True)

FULL = "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setsar=1"

# id, source file, in, out, crop or None, fps or None (keep), extra filter or ""
VIDEOS = [
    ("andre",      "andreessen_1764_1769.mp4",        0.00,   5.00, None, 30, ""),
    ("meebo_tc",   "schonfeld_meebo_interview.mp4",  58.00,  62.00, None, 30, ""),
    ("snapyt",     "snapyt_what_is.mp4",             16.00,  21.00, None, 30, ""),
    ("gio",        "google_io2013_signin.mp4",      324.00, 336.00, (0, 0, 1720, 968), 30, ""),
    ("mom",        "honor_human_service.mp4",        61.00,  68.00, (40, 50, 1124, 632), 30, ""),
    ("nfx",        "honor_human_service.mp4",       104.00, 107.60, (0, 40, 1209, 680), 30, ""),
    ("nfx2",       "honor_human_service.mp4",       768.50, 773.00, (0, 40, 1209, 680), 30, ""),
    ("stage_wide", "robots_to_ai_podcast.mp4",       62.50,  64.90, None, 30, ""),
    ("stage",      "robots_to_ai_podcast.mp4",      326.00, 331.00, None, 30, ""),
    ("honor_sign", "svstartups100_interview.mp4",    33.00,  40.00, None, 30, ""),
    ("office",     "svstartups100_interview.mp4",    63.00,  66.50, (199, 0, 1721, 968), 30, ""),
    ("app_ui",     "svstartups100_interview.mp4",    81.00,  85.50, None, 30, ""),
    ("senior_tab", "svstartups100_interview.mp4",    86.00,  88.90, None, 30, ""),
    ("phone",      "svstartups100_interview.mp4",    89.00,  94.00, None, 30, ""),
    ("woman_ph",   "svstartups100_interview.mp4",   102.00, 105.50, None, 30, ""),
    ("stars",      "svstartups100_interview.mp4",   106.00, 115.00, None, 30, ""),
    ("sv_mosaic",  "svstartups100_interview.mp4",     0.00,   2.40, None, 30, ""),
    ("seth1",      "seth_1.mp4",                      0.00,   5.875, None, None, ""),
    ("seth2",      "seth_2.mp4",                      0.00,   5.58, None, None, ""),
    ("seth3",      "seth_3.mp4",                      0.00,   6.83, None, None, ""),
    ("seth4",      "seth_4.mp4",                      0.00,   3.125, None, None, ""),
    ("seth5",      "seth_5.mp4",                      0.00,   8.25, None, None, ""),
]

# id, source, time (s) for a frame of a video or None for an image, crop or None, mode
#   mode "full": cover 1920x1080; "card:<maxside>": keep aspect, longest side <= maxside
STILLS = [
    ("disrupt",       "screenshot_5.43.43.png",      None, (400, 0, 1531, 861), "full"),
    ("stage_red",     "screenshot_5.42.51.png",      None, (150, 0, 3090, 1738), "full"),
    ("meebo_ui",      "meebo.jpg",                   None, None, "card:1100"),
    ("meebo_logo",    "images_1.jpeg",               None, None, "card:900"),
    ("meebo_app",     "images_2.jpeg",               None, None, "card:1100"),
    ("meebo_signin",  "klm7v_w1020.webp",            None, None, "card:1100"),
    ("care_portrait", "honor_human_service.mp4",    652.0, (600, 0, 570, 720), "card:900"),
    ("hug",           "honor_human_service.mp4",     41.0, (640, 0, 530, 720), "card:900"),
    ("human_service", "honor_human_service.mp4",    777.0, (100, 150, 1015, 570), "full"),
    ("covid_mask",    "sf_1.mp4",                    22.5, (0, 200, 1080, 608), "full"),
    ("covid_help",    "sf_1.mp4",                    18.5, (0, 260, 1080, 608), "full"),
    ("covid_walker",  "sf_1.mp4",                    16.5, (0, 1100, 1080, 608), "full"),
    ("covid_vax",     "sf_1.mp4",                    24.5, (0, 280, 1080, 608), "full"),
]


# ---- v2: more moments, so no shot repeats at the faster cut rate
V2_VIDEOS = [
    ("sch_b",      "schonfeld_meebo_interview.mp4", 240.00, 243.00, None, 30, ""),
    ("sch_c",      "schonfeld_meebo_interview.mp4", 330.00, 333.00, None, 30, ""),
    ("sch_d",      "schonfeld_meebo_interview.mp4", 470.00, 473.00, None, 30, ""),
    ("snap_b",     "snapyt_what_is.mp4",             30.00,  33.00, None, 30, ""),
    ("snap_c",     "snapyt_what_is.mp4",             62.00,  65.00, None, 30, ""),
    ("gio_wide",   "google_io2013_signin.mp4",       30.00,  33.00, (0, 0, 1720, 968), 30, ""),
    ("gio_b",      "google_io2013_signin.mp4",      425.00, 428.00, (0, 0, 1720, 968), 30, ""),
    ("gio_c",      "google_io2013_signin.mp4",      565.00, 568.00, (0, 0, 1720, 968), 30, ""),
    ("nfx_aud",    "honor_human_service.mp4",       120.00, 123.00, (0, 40, 1209, 680), 30, ""),
    ("nfx_c",      "honor_human_service.mp4",       421.50, 424.50, (0, 40, 1209, 680), 30, ""),
    ("gran",       "honor_human_service.mp4",       108.00, 116.00, (40, 50, 1124, 632), 30, ""),
    ("rb_a",       "robots_to_ai_podcast.mp4",      135.00, 138.00, None, 30, ""),
    ("rb_wide2",   "robots_to_ai_podcast.mp4",      727.00, 730.00, None, 30, ""),
    ("sv_int_a",   "svstartups100_interview.mp4",    21.00,  24.50, (199, 0, 1721, 968), 30, ""),
    ("sv_int_b",   "svstartups100_interview.mp4",   130.00, 133.00, (199, 0, 1721, 968), 30, ""),
    ("sv_int_c",   "svstartups100_interview.mp4",   205.00, 208.00, (199, 0, 1721, 968), 30, ""),
    ("phone_txt",  "svstartups100_interview.mp4",    95.00, 101.00, None, 30, ""),
    ("feet",       "svstartups100_interview.mp4",    48.10,  49.90, None, 30, ""),   # slippers on a wood floor
    ("cg_hands",   "svstartups100_interview.mp4",    51.07,  51.87, None, 30, ""),   # a CarePro holds a client's hand
]
# ---- v3: video in place of the photo cards and the app screens (the team's notes: "prefer videos over images")
# The Not Another CEO reels (sf_*) are 1080x1920: each crop is a 1080x608 band clear of their burned-in captions
# (below y ~1000) and of their logo (top-left, above y ~155). The last field is an output length when the clip
# is slowed (the CarePro house exterior is only 0.27 s long in its source).
V3_VIDEOS = [
    ("sf3_meebo",  "sf_3.mp4",                       24.10,  26.95, (0, 280, 1080, 608), 30, ""),   # young Seth, Meebo screens
    ("sf3_young",  "sf_3.mp4",                       30.55,  32.05, (0, 300, 1080, 608), 30, ""),   # young Seth, close-up
    ("sf3_mic",    "sf_3.mp4",                       48.72,  50.45, (0, 170, 1080, 608), 30, ""),   # young Seth with a mic
    ("hug_v",      "sf_1.mp4",                       10.58,  11.72, (0, 230, 1080, 608), 30, ""),
    ("cg_a",       "sf_1.mp4",                       18.00,  18.29, (0, 160, 1080, 608), 30, ""),   # caregiver, cane
    ("cg_b",       "sf_1.mp4",                       18.30,  18.74, (0, 300, 1080, 608), 30, ""),   # caregiver, walker
    ("cg_c",       "sf_1.mp4",                       18.76,  19.32, (0, 160, 1080, 608), 30, ""),   # caregiver, bedside
    ("phone2",     "svstartups100_interview.mp4",    91.60,  93.60, None, 30, ""),
    ("house",      "companionship_carepro_4_6.mp4",   0.00,   0.27, None, 30, "slow:2.0"),
]
# ---- v4 (the team's notes on v3.2). Young Seth at 7 s in a medium shot (the sf3_young close-up from the vertical
# reel was enlarged 1.8x); real 2020-21 street footage of people in masks around the world, and the Bay Area's
# landmarks, from Pexels (free licence, no attribution required; ids and pages in README.md). Download the Pexels
# files into SRC as pexels_<id>.mp4 (videos.pexels.com/video-files/<id>/<id>-<size>_<fps>fps.mp4, sizes in README.md).
V4_VIDEOS = [
    ("sch_e",      "schonfeld_meebo_interview.mp4", 221.55, 223.95, None, 30, ""),   # Seth talking, Sandy Jen beside him (one take)
    ("cov_ldn",    "pexels_6093821.mp4",              4.80,   5.60, None, 30, ""),   # London, Oxford Street at night
    ("cov_hk",     "pexels_8469243.mp4",             15.20,  16.00, (240, 270, 1440, 810), 30, ""),   # Hong Kong crossing
    ("cov_nara",   "pexels_17431547.mp4",             7.00,   7.80, None, 30, ""),   # Nara, Japan
    ("bay_gg",     "pexels_8320073.mp4",              2.00,   2.80, None, 30, ""),   # the Golden Gate Bridge
    ("bay_alc",    "pexels_20070524.mp4",            58.60,  59.40, None, 30, ""),   # Alcatraz
    ("bay_tp",     "pexels_10689266.mp4",             5.00,   5.80, None, 30, ""),   # the Transamerica Pyramid
]
V2_STILLS = [
    ("honor_logo",  "robots_to_ai_podcast.mp4",  338.0, (240, 5, 800, 450), "full"),
    ("slide_sick",  "honor_human_service.mp4",   765.0, (0, 30, 1100, 619), "full"),
    ("covid_nurse", "sf_1.mp4",                   23.8, (0, 170, 1080, 880), "card:1100"),
]

# The name mosaic (the user's preset "name-mosaic", at 30 fps): a centre tile 960x1080 and three
# 480x360 tiles down each side, 6 px near-black gaps; tiles arrive every 2 frames, each white for its
# first 2 frames, then plays its clip cropped to Seth. Source crops are (x, y, w, h) in source pixels.
MOSAIC_LEN = 1.6
MOSAIC = [  # tile, (x, y, w, h) on screen, arrival frame, source, source second, crop
    ("C",  (480, 0, 960, 1080), 0,  "svstartups100_interview.mp4", 21.4, (420, 0, 960, 1080)),
    ("L1", (0, 0, 477, 357),    2,  "snapyt_what_is.mp4",           31.0, (42, 25, 300, 225)),
    ("R3", (1443, 723, 477, 357), 4, "robots_to_ai_podcast.mp4",   135.6, (560, 60, 480, 360)),
    ("L3", (0, 723, 477, 357),  6,  "thecube_io2013_133_146.mp4",   8.0, (30, 86, 264, 198)),
    ("R1", (1443, 0, 477, 357), 8,  "google_io2013_signin.mp4",    426.0, (350, 56, 800, 600)),
    ("L2", (0, 363, 477, 354),  10, "schonfeld_meebo_interview.mp4", 241.0, (60, 0, 480, 360)),
    ("R2", (1443, 363, 477, 354), 12, "honor_human_service.mp4",   301.0, (260, 20, 480, 360)),
]


def make_mosaic():
    out = os.path.join(CLIPS, "mosaic.mp4")
    fps = 30
    inputs, chains = [], []
    chains.append(f"color=c=0x0a0a0a:s=1920x1080:r={fps}:d={MOSAIC_LEN}[base0]")
    last = "base0"
    for i, (name, (x, y, w, h), f0, src, t, (cx, cy, cw, ch)) in enumerate(MOSAIC):
        if t is None:
            inputs += ["-loop", "1", "-t", f"{MOSAIC_LEN}", "-i", os.path.join(SRC, src)]
        else:
            inputs += ["-ss", f"{t}", "-t", f"{MOSAIC_LEN}", "-i", os.path.join(SRC, src)]
        t0 = f0 / fps
        chains.append(f"[{i}:v]fps={fps},crop={cw}:{ch}:{cx}:{cy},scale={w}:{h}:flags=lanczos,setsar=1,"
                      f"setpts=PTS-STARTPTS+{t0}/TB,"
                      f"drawbox=x=0:y=0:w={w}:h={h}:color=0xf6f6f6:t=fill:enable='lt(t,{t0 + 2 / fps:.4f})'[t{i}]")
        chains.append(f"[{last}][t{i}]overlay=x={x}:y={y}:enable='gte(t,{t0:.4f})':eof_action=pass[b{i}]")
        last = f"b{i}"
    fc = ";".join(chains)
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", f"[{last}]", "-t", f"{MOSAIC_LEN}",
         "-r", f"{fps}", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-g", "12", "-pix_fmt", "yuv420p", out])
    print("clip mosaic")


def make_slide_top():
    """Seth's 2015 slide trimmed to its question and its "Old world" line (the part the narration is about):
    rows 150-650 of slide_sick.jpg moved up 100 px onto the slide's own white, so the lower third is free
    for the caption."""
    from PIL import Image
    im = Image.open(os.path.join(IMG, "slide_sick.jpg")).convert("RGB")
    white = im.getpixel((40, 40))
    out = Image.new("RGB", im.size, white)
    out.paste(im.crop((0, 150, im.width, 650)), (0, 50))
    out.save(os.path.join(IMG, "slide_top.jpg"), quality=95)
    print("still slide_top")


# the first frame of the shot after each founder-squares transition (the squares show it before the cut)
NEXT = [("next_mosaic", "mosaic.mp4", 0.0), ("next_rbwide2", "rb_wide2.mp4", 0.2), ("next_rbwide3", "rb_wide3.mp4", 0.0),
        ("next_rba", "rb_a.mp4", 2.1), ("next_phone", "phone.mp4", 0.3)]


def make_next():
    for nid, clip, t in NEXT:
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t}", "-i", os.path.join(CLIPS, clip), "-frames:v", "1",
             "-q:v", "2", os.path.join(IMG, nid + ".jpg")])
        print("still", nid)


# v6 (the team's note on v4.1 at 3.5 s: "seth's footage [should have] a bit of space left on the left for the text
# to not overlap with his face"): the breakfast shot reframed. A taller band of the vertical reel than sf3_mic's
# (rows 168-990: clear of the logo above row 161 and the burned-in caption below row 1004), sharp at the right of
# the frame (x 500-1920, his face at x ~870-1470); the 500 px on the left are the wall at its left edge (the
# 340 px left of his hair) mirrored, stretched and blurred, and the sharp picture fades into them over 240 px, so the
# frame stays full and the text has a quiet wall.
SF3_RIGHT = ("sf_3.mp4", 48.72, 50.45, (0, 168, 1080, 822))
# v6 (the team's note at 26.9 s: "So when he picked" centred and bigger): the stage wide 4.8 s earlier in the same
# take, where Seth stands at the left third of the stage (x ~580-680) and the middle of the frame is the screen
V6_VIDEOS = [
    ("rb_wide3",   "robots_to_ai_podcast.mp4",     722.40, 724.40, None, 30, ""),
]


def make_sf3_right():
    src, a, b, (cx, cy, cw, ch) = SF3_RIGHT
    fw = 2 * round(cw * 1080 / ch / 2)  # 1420: the band scaled to the frame's height (even, for 4:2:0)
    pad = 1920 - fw
    fc = (f"[0:v]fps=30,crop={cw}:{ch}:{cx}:{cy},scale={fw}:1080:flags=lanczos,setsar=1,split=3[f1][f2][f3];"
          f"[f2]crop=340:1080:0:0,hflip,scale={pad}:1080,setsar=1[pad];"   # the wall left of his hair, stretched
          f"[pad][f3]hstack=2,boxblur=luma_radius=40:luma_power=2:chroma_radius=40:chroma_power=2,"
          f"eq=brightness=-0.03:saturation=0.85[bg];"
          f"[f1]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':"
          f"a='if(lt(X,240),255*(3*pow(X/240,2)-2*pow(X/240,3)),255)'[fg];"
          f"[bg][fg]overlay=x={pad}:y=0:format=auto,format=yuv420p[v]")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a}", "-i", os.path.join(SRC, src), "-t", f"{b - a:.3f}",
         "-an", "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-g", "12", "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(CLIPS, "sf3_right.mp4")])
    print("clip sf3_right")


def run(cmd):
    subprocess.run(cmd, check=True)


def crop_f(c):
    return f"crop={c[2]}:{c[3]}:{c[0]}:{c[1]}," if c else ""


ONLY_V2 = "--v2" in sys.argv
ONLY_V3 = "--v3" in sys.argv
ONLY_V4 = "--v4" in sys.argv
ONLY_V6 = "--v6" in sys.argv
# --only a,b,c: just those clips / stills / steps (mosaic, slide_top, next)
ONLY = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--only=")), None)


def wanted(k):
    return ONLY is None or k in ONLY


if ONLY_V6:
    VID_LIST, STILL_LIST = V6_VIDEOS, []
elif ONLY_V4:
    VID_LIST, STILL_LIST = V4_VIDEOS, []
elif ONLY_V3:
    VID_LIST, STILL_LIST = V3_VIDEOS, []
elif ONLY_V2:
    VID_LIST, STILL_LIST = V2_VIDEOS, V2_STILLS
else:
    VID_LIST, STILL_LIST = VIDEOS + V2_VIDEOS + V3_VIDEOS + V4_VIDEOS + V6_VIDEOS, STILLS + V2_STILLS

for vid, src, a, b, crop, fps, extra in VID_LIST:
    if not wanted(vid):
        continue
    out = os.path.join(CLIPS, vid + ".mp4")
    length = b - a
    pre = ""
    if extra.startswith("slow:"):          # slowed down: stretch the timestamps first, then resample to 30 fps
        k = float(extra.split(":")[1])
        pre, extra, length = f"setpts={k}*PTS,", "", length * k
    vf = pre + crop_f(crop) + FULL + (f",fps={fps}" if fps else "") + (("," + extra) if extra else "")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a}", "-i", os.path.join(SRC, src), "-t", f"{length:.3f}",
         "-an", "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-g", "12",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", out])
    print("clip", vid)

for sid, src, t, crop, mode in STILL_LIST:
    if not wanted(sid):
        continue
    out = os.path.join(IMG, sid + ".jpg")
    pre = ["-ss", f"{t}"] if t is not None else []
    if mode == "full":
        vf = crop_f(crop) + FULL
    else:
        side = int(mode.split(":")[1])
        vf = crop_f(crop) + f"scale='if(gt(iw,ih),min({side},iw),-2)':'if(gt(iw,ih),-2,min({side},ih))':flags=lanczos"
    run(["ffmpeg", "-v", "error", "-y", *pre, "-i", os.path.join(SRC, src), "-frames:v", "1",
         "-vf", vf, "-q:v", "2", out])
    print("still", sid)

if not (ONLY_V2 or ONLY_V3 or ONLY_V4) and wanted("sf3_right"):
    make_sf3_right()
if not (ONLY_V3 or ONLY_V4 or ONLY_V6):
    if wanted("mosaic"):
        make_mosaic()
    if wanted("slide_top"):
        make_slide_top()
    if wanted("next"):
        make_next()
