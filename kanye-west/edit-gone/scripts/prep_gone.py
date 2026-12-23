"""Footage for "And he does ... anywhere near him": 51 pieces of moving footage at 30 fps, cropped clear of channel logos.
usage: python3 prep_gone.py FOOTAGE_DIR WORK [name ...]      FOOTAGE_DIR is kanye-src/raw
name: file, start (s), frames, crop (left, top, width; in 640ths of the frame's width), aspect, output width, how the frames are taken
  1 = every frame of the source, one after the other (24 fps film then runs 1.25 times as fast) · rt = real time · a number = that many times as slow, the frames
  in between worked out from the motion (1.0: real time)"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R, O, only = sys.argv[1], sys.argv[2], sys.argv[3:]
m = lambda a, b: a * 60 + b
C = {
 # full-frame shots
 "grin":   ("08", m(0, 33.97), 36, (40, 0, 600), 16 / 9, 1920, "rt"),            # walks up and grins into the lens
 "pm":     ("15", m(1, 23.932), 16, (60, 14, 520), 16 / 9, 1920, 1.25),          # Piers Morgan interview, him alone
 "mask":   ("15", m(1, 43.80), 12, (130, 34, 450), 16 / 9, 1920, "rt"),          # the black mask, fist up
 "arm":    ("08", m(4, 26.75), 12, (0, 0, 640), 16 / 9, 1920, "rt"),             # showroom, arm out, eyes on the lens
 "bw":     ("01", m(160, 54.25), 14, (16, 8, 548), 16 / 9, 1920, "1"),           # Drink Champs in black and white, both hands up
 "dare":   ("03", m(7, 20.95), 22, (70, 10, 570), 16 / 9, 1920, "rt"),           # Drink Champs, October 2022: the interview with the dare
 "street": ("21", m(1, 4.95), 14, (76, 20, 560), 16 / 9, 1920, "rt"),            # people walking past the adidas store
 "news":   ("03", m(9, 27.95), 60, (45, 35, 546), 16 / 9, 1920, "rt"),           # E! News: the banner opens, "ADIDAS DROPS KANYE WEST"
 "silver": ("01", m(2, 9.86), 52, (100, 30, 540), 16 / 9, 1920, 1.0),            # masked in silver leather, 2022
 "shop":   ("06", m(5, 23.50), 8, (81, 1, 478), 4 / 3, 1280, "rt"),              # "Spaceship": his shift at the store
 "fold":   ("06", m(5, 26.50), 8, (81, 1, 478), 4 / 3, 1280, "rt"),
 "stock":  ("06", m(8, 0.55), 10, (81, 1, 478), 4 / 3, 1280, "rt"),
 "field":  ("10", m(1, 38.30), 10, (0, 0, 588), 16 / 9, 1920, "1"),              # the Yeezy archive laid out on tarmac
 "knit":   ("27", 3.35, 5, (0, 0, 640), 16 / 9, 1920, "1"),
 "sole":   ("27", 5.20, 5, (0, 0, 640), 16 / 9, 1920, "1"),
 "rows":   ("10", m(2, 7.20), 5, (0, 0, 588), 16 / 9, 1920, "1"),
 "tread":  ("25", 13.20, 5, (0, 0, 640), 16 / 9, 1920, "1"),
 "white":  ("10", m(2, 19.80), 5, (0, 0, 588), 16 / 9, 1920, "1"),
 "proto":  ("10", m(4, 1.00), 5, (0, 0, 588), 16 / 9, 1920, "1"),
 "circle": ("10", m(1, 52.60), 26, (0, 0, 588), 16 / 9, 1920, "1"),              # the whole archive from above
 "walk":   ("08", m(0, 55.30), 36, (0, 0, 640), 16 / 9, 1920, "rt"),             # walks off, his back to us
 "clap":   ("05", m(2, 48.10), 16, (107, 36, 470), 16 / 9, 1920, "rt"),            # the Grammys audience, 2005
 "seats":  ("05", m(4, 2.00), 18, (10, 0, 533), 16 / 9, 1920, "rt"),             # an awards audience, silent
 "rip":    ("01", m(106, 35.72), 50, (0, 0, 506.6), 506.6 / 360, 1920, 1.0),   # the "RIP" tombstone prop; build_gone.py keeps the word in the frame as he moves
 "water":  ("01", m(123, 13.30), 20, (0, 0, 600), 16 / 9, 1920, 1.0),            # alone across the water
 "floor":  ("01", m(100, 42.00), 38, (66, 17, 560), 16 / 9, 1920, 1.0),          # one red figure on the empty floor of a full stadium
 # the wall of interviews, autumn 2022
 "w_dc":    ("03", m(7, 22.20), 46, (0, 0, 640), 16 / 9, 1600, "rt"),
 "w_split": ("15", m(1, 24.50), 44, (146, 31, 350), 16 / 9, 1102, "rt"),
 "w_mask":  ("15", m(1, 40.33), 44, (130, 34, 450), 16 / 9, 1102, "rt"),
 "w_tim":   ("15", m(1, 45.00), 44, (20, 15, 520), 16 / 9, 1102, "rt"),
 "w_pm":    ("03", m(7, 24.60), 44, (27, 0, 587), 16 / 9, 1102, "rt"),
 "w_bw":    ("01", m(160, 47.00), 44, (16, 8, 548), 16 / 9, 1102, "1"),
 "w_x1":    ("08", m(6, 37.90), 44, (0, 0, 640), 16 / 9, 1102, "rt"),
 "w_x2":    ("08", m(5, 29.10), 44, (100, 0, 480), 16 / 9, 1102, "rt"),
 "w_x3":    ("08", m(3, 26.80), 44, (0, 0, 640), 16 / 9, 1102, "rt"),
 "w_x4":    ("08", m(9, 29.20), 44, (110, 0, 480), 16 / 9, 1102, "rt"),
 "w_paps":  ("03", m(9, 33.40), 44, (60, 48, 440), 16 / 9, 1102, "rt"),
 "w_bw2":   ("01", m(160, 57.60), 44, (16, 8, 548), 16 / 9, 1102, "1"),
 "w_x5":    ("08", m(10, 33.60), 44, (40, 0, 540), 16 / 9, 1102, "rt"),
 "w_split2": ("03", m(7, 28.00), 44, (95, 13, 430), 16 / 9, 1102, "rt"),
 # the wall of brands
 "b_sign":  ("21", m(1, 43.60), 44, (70, 1, 566), 16 / 9, 1102, "rt"),
 "b_nike":  ("04", m(4, 54.50), 44, (2, 0, 330), 16 / 9, 1102, "rt"),
 "b_adi":   ("04", m(4, 52.66), 44, (345, 37, 292), 16 / 9, 1102, "rt"),
 "b_foot":  ("04", m(3, 38.37), 44, (130, 0, 385), 16 / 9, 1102, 3.0),
 "b_ceo":   ("04", m(7, 35.70), 44, (60, 18, 460), 16 / 9, 1102, "rt"),
 "b_lv":    ("06", m(36, 10.40), 44, (150, 60, 340), 16 / 9, 1102, "rt"),
 "b_times": ("01", m(100, 31.98), 26, (30, 100, 300), 16 / 9, 1102, "rt"),
 "b_list":  ("04", 4.85, 40, (60, 0, 380), 16 / 9, 1102, 2.2),                  # a shop window: Thom Browne, Maison Margiela, Rick Owens ...
 "b_store": ("21", m(1, 14.60), 44, (76, 16, 560), 16 / 9, 1102, "rt"),
 "b_front": ("21", m(1, 3.40), 44, (76, 20, 560), 16 / 9, 1102, "rt"),
 "b_coat":  ("21", m(1, 18.30), 44, (76, 20, 560), 16 / 9, 1102, "rt"),
 "b_leaf":  ("32", 44.00, 24, (205, 117, 230), 16 / 9, 1102, "rt"),
}


def cut(n):
    f, t, k, (x, y, w), asp, W, how = C[n]; p = glob.glob("%s/%s_*" % (R, f))[0]; d = "%s/%s" % (O, n); os.makedirs(d, exist_ok=True); [os.remove(q) for q in glob.glob(d + "/*")]
    s = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(","); sw, sh = int(s[0]), int(s[1])
    q = sw / 640; cw, ch = round(w * q), round(w * q / asp); cx, cy = round(x * q), round(y * q); assert cx + cw <= sw + 1 and cy + ch <= sh + 1, (n, cx, cy, cw, ch, sw, sh)
    vf = "crop=%d:%d:%d:%d:exact=1," % (min(cw, sw - cx), min(ch, sh - cy), cx, cy)
    vf += {"1": "setpts=N/30/TB,", "rt": "fps=30,"}.get(how) or "setpts=%.3f*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1:me_mode=bidir," % how
    vf += "scale=%d:%d:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt601:out_range=pc,format=yuvj444p" % (W, round(W / asp))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.4f" % t, "-i", p, "-vf", vf] + (["-r", "30"] if how != "1" else ["-fps_mode", "passthrough"]) + ["-frames:v", str(k), "-qmin", "1", "-q:v", "1", "-start_number", "0", d + "/%03d.jpg"], check=True, stdin=subprocess.DEVNULL)
    return n, len(os.listdir(d)), k


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as p:
        for n, g, k in p.map(cut, [n for n in only if n != "prev"] or ([] if only else C)): print(n, g, "" if g == k else "of %d" % k, end="  ")
    if not only or "prev" in only:                                                 # the last three frames of the user's own clip before this part ("Kanye himself"): the first flash comes out of them
        os.makedirs(O + "/prev", exist_ok=True); v = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../edit-cancel/assets/video/kanye-cancel-v5.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", "trim=start_frame=148:end_frame=151,setpts=N/30/TB,scale=1920:1080:in_color_matrix=bt709:out_color_matrix=bt601:out_range=pc,format=yuvj444p", "-frames:v", "3", "-q:v", "1", "-start_number", "0", O + "/prev/%03d.jpg"], check=True)
