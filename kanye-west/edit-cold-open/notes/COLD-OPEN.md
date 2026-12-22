# Cold open: his speech before "From rapping…"
396 frames, 13.2 s, 1920x1080, 30 fps. On the timeline it is `clips/cold-open` at 0; the voiceover and everything else start at 13.2 s (`vo.at`).

**What the user asked for** (22 Dec 2026): start the video with this speech, only these lines, cut straight from one to the next, no background music, the clip's own captions cropped out,
"crazy" new captions in the style of their 21 s clip (`edit-v6`), then cut to the video. "Fan of yourself" was a slip of theirs and is not in it.

> If you had the opportunity to play this game of life / you need to appreciate every moment / a lot of people don't appreciate their moment until it's past / everybody want to know what I would do if I didn't win / I guess we'll never know

- **Source:** their upload of reel Dfhl5Qrtsvn without music (1440x1080, 30 fps; same reel as Drive file `20_ig02_Dfhl5Qrtsvn`). The speech is its first 21.2 s. Only the picture above row 972 is used; the burned captions sit at 979-1033.
- **Cut:** nothing of what he says is left out. Only the silences between the phrases are shorter (the clip is gated, so they are true silence), and 0.77 s of his silence stays before "I guess". The table is `CUT` in both scripts.
- **Him in front of the words:** `scripts/prep_cold.py` keys him out of the blue set by how blue a pixel is against how bright it is. The crown of his hair is lit as blue as the set, so it is closed with a curve as wide as his head. Check the outline over the picture before trusting it on black.
- **Type:** thin Helvetica (Nimbus Sans) for the small words, bold italic for the stressed ones, Inter Display with a glow, and a heavy serif. The serif of the user's clip was matched by shape against 186 open fonts: Wittgenstein (OFL) is the closest, .81 overlap on "Jay-Z", the next family .64.
- **Look, measured on the user's clip:** dot mesh 6.03 px at 45°, 5.06 px at 30° from 145 on; letters are clean above it; teal grade; colour fringes and blur towards the edges only. No vignette (house rule).
- **Sound:** `scripts/sound_cold.py`. His voice at -20.3 LUFS (the voiceover is -20.9), effects about 6 dB under it, no music.
- **Last word:** "know" alone on black, then two black frames; the user's clip starts on black with "From". `edit-fill/know` ends the film with the same word set the same way.

```bash
python3 scripts/prep_cold.py CLIP WORK && python3 scripts/build_cold.py WORK OUT && python3 scripts/sound_cold.py CLIP EARSHOT_DIR
```
