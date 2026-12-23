# Cold open: his speech before "From rapping…"
396 frames, 13.2 s, 1920x1080, 30 fps. On the timeline it is `clips/cold-open` at 0; the voiceover and everything else start at 13.2 s (`vo.at`).

> If you had the opportunity to play this game of life / you need to appreciate every moment / a lot of people don't appreciate their moment until it's past / everybody want to know what I would do if I didn't win / I guess we'll never know

**What the user asked for** (22 Dec 2026): start the video with this speech, only these lines, no background music, the clip's own captions cropped out, new captions in the style of their 21 s clip (`edit-v6`), then cut to the video. "Fan of yourself" was a slip of theirs and is not in it.

**v2 and v3 (23 Dec), after their notes on v1.** v1 answered "crazy captions" with a new device on nearly every word. All of it was rejected: words that bounce in, zooms in and out, the whip pan, the grid, the four panels, the pages, the paper card, the wall of words behind him, the black scenes, captions in a new place every line. What they want, and what a next version must keep:
- **Kanye's clip only,** on screen from the first frame to the last.
- **One steady framing:** no zoom, no pan (also a house rule on the board). v2 used a plain crop with a 3 % creep, but the broadcast camera itself zooms and drifts, and at 7.9 s, where the reel changes takes, the stage slid 66 px in six frames. v3 holds the stage still (below).
- **Simple captions in the same font:** thin Helvetica, one word of each line in the heavy serif. A word fades in over three frames where it stands, on the frame he says it. Nothing grows, slides, glows or flashes.
- **One place:** always centred on the same baseline (966), one line at a time.
- **"opportunity" is fine:** it still slides in behind him, exactly as in v1, and now fades out.

How it is made
- **Source:** their upload of reel Dfhl5Qrtsvn without music (1440x1080, 30 fps; same reel as Drive file `20_ig02_Dfhl5Qrtsvn`). The speech is its first 21.2 s. Only the picture above row 972 is used; the burned captions sit at 979-1033.
- **Cut:** nothing he says is left out. Only the silences between the phrases are shorter (the clip is gated, so they are true silence), and 0.77 s of his silence stays before "I guess". The table is `CUT` in `build_cold.py`, `sound_cold.py` and `steady_cold.py`.
- **Steady stage:** `scripts/steady_cold.py` finds where the stage behind him stands in every frame of the clip (size and shift, him masked out; 0.994 match on average) and lays the calmest path that still fills the frame (a linear program). The stage grows 9 % over the first ten seconds, where the camera grew 14 %, never moves faster than 1 px a frame, and stands still from 11 s on. The framing is 4-9 % tighter than the plain crop for it.
- **Hidden cuts:** for three frames either side of a cut both takes run on, laid on the same stage, and one is bent into the other (optical flow, `flow` and `pull`), so only he moves. The reel changes to a bluer take at frame 380; `match` brings its stage to the first one's.
- **Him in front of "opportunity":** `scripts/prep_cold.py` keys him out of the blue set by how blue a pixel is against how bright it is.
- **Type and look, measured on the user's clip:** `scripts/look.py`, shared with `edit-fill`. The serif was matched by shape against 186 open fonts: Wittgenstein (OFL) is the closest. Dot mesh 6.03 px at 45°, teal grade, colour fringes and blur towards the edges only. No vignette (house rule).
- **Sound:** `scripts/sound_cold.py`. His voice at -20.3 LUFS (the voiceover is -20.9), no music, and one effect: the slide under "opportunity".
- **End:** the picture fades over his raised arm while "I guess we'll never know" still stands; the user's clip starts on black with "From".

```bash
python3 scripts/prep_cold.py CLIP WORK && python3 scripts/steady_cold.py WORK && python3 scripts/build_cold.py WORK OUT && python3 scripts/sound_cold.py CLIP
```
