"""Clips for "The College Dropout ... he came back bigger": every picture is moving footage, 30 fps, cropped clear of logos.
python3 prep_dropout.py FOOTAGE_DIR OUT_DIR [name ...]"""
import sys, os, glob, subprocess
from concurrent.futures import ThreadPoolExecutor
R, O, only = sys.argv[1], sys.argv[2], sys.argv[3:]
# name: file, start (s), frames, crop x0 y0 x1 y1 (share of the frame), output width, [source frames to slow down smoothly]
C = {
 "bleachers": ("06", 573.2, 44, (.092, .03, .894, .832), 1920),   # Dropout Bear head on the bleachers, the album cover's picture
 "bear":      ("06", 595.7, 14, (.24, .16, .84, .76), 960),
 "beat":      ("06", 517.2, 14, (.17, .24, .82, .89), 960),
 "tvshow":    ("01", 1299.68, 14, (.135, .03, .865, .76), 1920),      # live on TV in 2004, hand in the air
 "itproducer":("06", 688.95, 14, (.09, .02, .91, .84), 1920),      # Entertainment Weekly: "IT Producer Kanye West"
 "plaque":    ("04", 168.5, 46, (.035, .0, .785, 1.0), 1280, 16),      # the College Dropout plaque with the bear; 16 frames slowed to 46
 # wall 1: the people who said no
 "no_chaka":  ("14", 16.0, 56, (.42, .05, .70, .76), 640),
 "no_office": ("14", 69.2, 56, (.12, .12, .84, .92), 1000),
 "no_sway":   ("01", 3482.4, 56, (.02, .10, .98, .94), 800),
 "no_hot97":  ("12", 176.0, 56, (.14, .06, .98, .86), 1000),
 "no_think":  ("01", 3341.4, 56, (.04, .14, .96, .862), 1000),     # black and white, thinking
 "no_kimmel": ("05", 299.0, 56, (.02, .08, .92, .82), 900),
 "no_tmz":    ("01", 4509.0, 56, (.04, .06, .96, .80), 700),
 "no_fifty":  ("01", 1849.5, 56, (.36, .10, .72, .80), 640),
 "no_zane":   ("05", 119.0, 56, (.02, .04, .86, .84), 900),
 "no_label":  ("14", 24.0, 56, (.16, .10, .80, .90), 700),
 "power":     ("01", 9581.6, 30, (.04, .04, .96, .96), 1280),      # "Power": the stare
 # wall 2: bigger
 "big_grammy":("04", 170.74, 48, (.17, .0, .60, 1.0), 640, 30),
 "big_yeezus":("01", 3636.0, 56, (.10, .0, .94, .84), 1000),
 "big_sign":  ("01", 1721.0, 50, (.03, .10, .80, .92), 800),
 "big_globe": ("28", 4.3, 40, (.0, .06, 1.0, 1.0), 1100),
 "big_pablo": ("01", 4159.0, 56, (.05, .05, .95, .95), 900),
 "big_sparks":("01", 4774.6, 56, (.0, .0, 1.0, 1.0), 700),
 "big_suit":  ("06", 1014.0, 56, (.32, .02, .76, .98), 640),
 "big_donda": ("01", 6064.2, 56, (.02, .10, .92, .98), 900),
 "big_lasers":("01", 6689.0, 56, (.0, .0, 1.0, .94), 700),
}


def cut(n):
    f, t, k, (a, b, c, d), w, *slow = C[n]; p = glob.glob("%s/%s_*" % (R, f))[0]; os.makedirs("%s/%s" % (O, n), exist_ok=True)
    vf = "crop=iw*%.4f:ih*%.4f:iw*%.4f:ih*%.4f,fps=30,scale=%d:-2:flags=lanczos" % (c - a, d - b, a, b, w)
    if slow: vf += ",trim=end_frame=%d,setpts=%.4f*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1" % (slow[0], (k + 3) / slow[0])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", p, "-vf", vf, "-frames:v", str(k), "-q:v", "2", "-start_number", "0", "%s/%s/%%03d.jpg" % (O, n)], check=True, stdin=subprocess.DEVNULL)


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as p: list(p.map(cut, only or C))
