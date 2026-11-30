#!/usr/bin/env python3
"""Cut the edit's video clips from the user's Drive videos (SRC): exact length, crop and 30 fps, no sound.

  s1_hollywood   "this hollywood actor": A Lot Like Love, Ashton walking at the camera through a crowd (card, 7:6)
  s4_kelso       "michael kelso": That '70s Show, Kelso's grin (the CRT, 4:3)
  s5_a/b/c       "the dim-witted guy from that '70s show": Kelso laughing with Jackie, the red couch, the cast promo
                 (the letterbox strip, 2.35:1)

Run: python3 -I tools/clips.py <SRC dir> [names...]
"""
import os
import subprocess
import sys

SRC = sys.argv[1]
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "clips"))

# name -> (source, start s, duration s, crop w:h:x:y in source px, out w, out h)
CLIPS = {
    "s1_hollywood": ("v_archivobandida.mp4", 43.5, 1.9, "1050:900:10:0", 864, 740),
    "s4_kelso": ("v_25secret.mp4", 8.0, 2.2, "1200:900:300:40", 960, 720),
    "s5_a": ("v_25secret.mp4", 54.4, 1.2, "1786:760:0:0", 1080, 460),        # (the top image only)
    "s5_b": ("v_25secret.mp4", 64.0, 1.2, "1920:817:0:131", 1080, 460),
    "s5_c": ("v_25secret.mp4", 22.4, 1.6, "1920:817:0:80", 1080, 460),         # (the cast to the waist)
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name in sys.argv[2:] or list(CLIPS):
        src, t0, dur, crop, w, h = CLIPS[name]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(dur), "-i", f"{SRC}/{src}",
                        "-vf", f"crop={crop},scale={w}:{h}:flags=lanczos,fps=30", "-an", "-c:v", "libx264",
                        "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                        f"{OUT}/{name}.mp4"], check=True)
        print(f"   {name}.mp4  {src} {t0}+{dur}s  crop {crop} -> {w}x{h}")
