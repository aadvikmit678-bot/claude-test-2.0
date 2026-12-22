# Part 1: the opening ("From rapping with his jaw wired shut ... Kanye West had it all until 2022")
1920x1080, 30 fps, 10.0 s, voiceover 0-10 s. Final: `renders/open-v5.mp4`. (The vertical 1080x1920 one, v4, is in git at `6a26fb6`.)

| Ours | Line | Reel it copies |
| --- | --- | --- |
| 0-57 | From rapping with his jaw wired shut to | DhJdkIovDLi 0-3.75 s: pull-out, yellow words, polaroid, label, whip |
| 58-110 | beating Jay-Z for a Grammy | same reel 3.8-4.6 s: the player card tipping up |
| 111-194 | a $1.7 billion sneaker line | same reel 4.67-6.5 s: pixel grid, counter, whip |
| 195-259 | Kanye West had it all | DdbFAtAqZXX 0-1.33 s: portraits in a red square, burn. Portraits from Df2x9SEMlzt's fast montage |
| 260-299 | until 2022 | DdbFAtAqZXX's serif words on black |

Rebuild: `prep_open.py`, `prep_collage.py`, `card.py`, then `bear_matte.py WORK` fill a work folder; `build_open.py WORK scripts/data/cam.txt PORTRAITS OUT` bakes the frames
(copy `scripts/data/faces.txt` into WORK to skip the face pass); `sound_open.py` makes the effects.

v5, the wide one: re-laid for 1920x1080, not cropped. Every event is on the same frame as in v4, and the moves, words and timing are the same.
- Booth: the picture strip fills the height (x1.44), with 127 more px of it on each side. Kanye, the monitor, the keys and "From Rapping" sit 60 px further left,
  the bear, the polaroid and "jaw wired shut" 60 px further right. Past the photo's right edge the wall is his own shelves again, larger and out of focus.
- The bear: the wide frame shows his right side, which v4 hid, so `bear_matte.py` draws that outline by hand (the model cut into his head and kept a curtain and a sleeve).
- Card: x1.36, so the YouTube bar and the channel row are both in the frame. Counter: fills the width (x1.78), grid cell 5 px.
- Portraits: strip at full height; the red square is centred on (960, 564.5); the curves and the small text are spread out to the wide frame's corners.
- "Kanye / had / it all" and "until / 2022" are HTML in `compositions/open.html`, x1.44 like the picture.

v4, against the reels again: first whip smeared to pale streaks with the tile seam; second whip two frames, blown out, yellow burning through;
wider glow on the number; blacks behind the portraits down to the reel's (median 38, reel 34; was 66); caption type 41 -> 35 px (the reel's size next to its square).
`check`: 0 errors; the warnings are the reel's own word lengths and word positions.
