"""What plays behind him in "From Rapping", v8: one take of his stadium show, from reel 30 of the Drive folder (frames 241-297 at 25 fps, 0:09.64-0:11.92).
usage: python3 prep_show.py RAW_DIR WORK      writes WORK/show/00.png ... 56.png
Frame for frame, one of the reel's for each of ours (25 to 30 fps, so a fifth faster): nothing is doubled or blended. The light beams that
switch on in the reel's frame 275 fall on "shut"."""
import glob, os, subprocess, sys
os.makedirs(sys.argv[2] + "/show", exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", glob.glob(sys.argv[1] + "/30_*")[0], "-vf", "select='between(n,241,297)',scale=in_color_matrix=bt709:in_range=tv,format=bgr24", "-fps_mode", "passthrough", "-start_number", "0", sys.argv[2] + "/show/%02d.png"], check=True)
print("wrote", len(glob.glob(sys.argv[2] + "/show/*.png")), "frames")
