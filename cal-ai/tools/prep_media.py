"""Cut the shots used by the cal-ai film out of the Drive sources.

Usage (from cal-ai/):  SRC=<folder with the Drive files> python3 -I tools/prep_media.py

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
    ("meebo_wide", "schonfeld_meebo_interview.mp4",  12.00,  16.00, None, 30, ""),
    ("tctv",       "schonfeld_meebo_interview.mp4",   2.60,   4.60, None, 30, ""),
    ("snapyt",     "snapyt_what_is.mp4",             16.00,  21.00, None, 30, ""),
    ("gio",        "google_io2013_signin.mp4",      324.00, 336.00, (0, 0, 1720, 968), 30, ""),
    ("mom",        "honor_human_service.mp4",        61.00,  68.00, (40, 50, 1124, 632), 30, ""),
    ("nfx",        "honor_human_service.mp4",       104.00, 107.60, (0, 40, 1209, 680), 30, ""),
    ("nfx2",       "honor_human_service.mp4",       768.50, 773.00, (0, 40, 1209, 680), 30, ""),
    ("stage_wide", "robots_to_ai_podcast.mp4",       62.50,  64.90, None, 30, ""),
    ("stage",      "robots_to_ai_podcast.mp4",      326.00, 331.00, None, 30, ""),
    ("stage2",     "robots_to_ai_podcast.mp4",       57.00,  61.00, None, 30, ""),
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
    ("google_a",      "images_3.jpeg",               None, None, "card:1100"),
    ("google_b",      "images_4.jpeg",               None, None, "card:1100"),
    ("care_portrait", "honor_human_service.mp4",    652.0, (600, 0, 570, 720), "card:900"),
    ("hug",           "honor_human_service.mp4",     41.0, (640, 0, 530, 720), "card:900"),
    ("human_service", "honor_human_service.mp4",    777.0, (100, 150, 1015, 570), "full"),
    ("covid_mask",    "sf_1.mp4",                    22.5, (0, 200, 1080, 608), "full"),
    ("covid_help",    "sf_1.mp4",                    18.5, (0, 260, 1080, 608), "full"),
    ("covid_walker",  "sf_1.mp4",                    16.5, (0, 1100, 1080, 608), "full"),
    ("covid_vax",     "sf_1.mp4",                    24.5, (0, 280, 1080, 608), "full"),
    ("growth",        "robots_to_ai_podcast.mp4",    32.0, None, "full"),
]


def run(cmd):
    subprocess.run(cmd, check=True)


def crop_f(c):
    return f"crop={c[2]}:{c[3]}:{c[0]}:{c[1]}," if c else ""


for vid, src, a, b, crop, fps, extra in VIDEOS:
    out = os.path.join(CLIPS, vid + ".mp4")
    vf = crop_f(crop) + FULL + (f",fps={fps}" if fps else "") + (("," + extra) if extra else "")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a}", "-i", os.path.join(SRC, src), "-t", f"{b - a:.3f}",
         "-an", "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-g", "12",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", out])
    print("clip", vid)

for sid, src, t, crop, mode in STILLS:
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
