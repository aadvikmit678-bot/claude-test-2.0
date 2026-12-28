# creative-agency: remake of instagram.com/reel/Df5izdRNwyp

**The reel:** 19 half-second shots cut on the beat (25 fps, 9.32 s), one small cream line in the exact centre throughout, a heavy film grade: inky blue blacks, cream-green highlights. The original is 4:3 (1480x1080); this one is vertical.

- **Cuts:** all 18 on the reel's frames (13, 25, 38, 50, 63, 74, 87, 100, 111, 123, 136, 148, 161, 173, 187, 198, 210, 221).
- **Shots:** matched one for one by content (`shots.json` says what each is). 30/60 fps footage is conformed to 25 fps one frame to one.
- **Text:** "Building a creative agency in my 20s", TeX Gyre Heros Bold (the open Helvetica) 34.8 px, tracking -0.058em, `#e5e1d4`.
- **Grade:** `grade.json`, with small exposure trims per shot. Average colour 60/60/60 against the reel's 56/59/60; luma 10/39/159/190 against 10/35/174/199 (1/50/95/99%).
- **Sound:** the reel's own track.

Rebuild: from `pulkit-broll/`, `python3 tools/conform.py reels/creative-agency/shots.json`; the reel at `assets/reference.mp4`; here, `python3 build.py --grade`, then `hyperframes render --fps 25`.
