# Part 1: the opening ("From rapping with his jaw wired shut ... Kanye West had it all until 2022")
1080x1920, 30 fps, 10.0 s, voiceover 0-10 s. Final: `renders/open-v4.mp4`.

| Ours | Line | Reel it copies |
| --- | --- | --- |
| 0-57 | From rapping with his jaw wired shut to | DhJdkIovDLi 0-3.75 s: pull-out, yellow words, polaroid, label, whip |
| 58-110 | beating Jay-Z for a Grammy | same reel 3.8-4.6 s: the player card tipping up |
| 111-194 | a $1.7 billion sneaker line | same reel 4.67-6.5 s: pixel grid, counter, whip |
| 195-259 | Kanye West had it all | DdbFAtAqZXX 0-1.33 s: portraits in a red square, burn. Portraits from Df2x9SEMlzt's fast montage |
| 260-299 | until 2022 | DdbFAtAqZXX's serif words on black |

Rebuild: `prep_open.py`, `prep_collage.py`, `card.py` fill a work folder; `build_open.py WORK scripts/data/cam.txt PORTRAITS OUT` bakes the frames
(copy `scripts/data/faces.txt` into WORK to skip the face pass); `sound_open.py` makes the effects.

v4, against the reels again: first whip smeared to pale streaks with the tile seam; second whip two frames, blown out, yellow burning through;
wider glow on the number; blacks behind the portraits down to the reel's (median 38, reel 34; was 66); caption type 41 -> 35 px (the reel's size next to its square).
`check`: 0 errors; the warnings are the reel's own word lengths and word positions.
