# The opening: L01 and L02

Vertical 1080×1920, 30 fps, frames 0–216 (0–7.2333 s). It ends one frame before "Last Sunday" (VO 7.24 s).

| Line | Words | VO (s) | Frames |
| --- | --- | --- | --- |
| L01 | For seven years, nobody had won more in Abu Dhabi than Lewis Hamilton. | 0.07–4.29 | 0–144 |
| L02 | Then, Max Verstappen happened. | 4.87–6.68 | 145–216 |

| Frames | Words | Picture (version A, the mix) |
| --- | --- | --- |
| 0–37 | For seven years | a fast montage in the card: Hamilton on the 2019, 2014 and 2016 Abu Dhabi podiums, then his 2014 title car; each cut opens on a white flash |
| 38–39 | (pause) | the haze |
| 40–53 | nobody | the glow tiles flash in the user's group photo in the Yas Marina paddock |
| 54–74 | had won more in | the group photo, full frame |
| 75–78 | | the haze |
| 79–102 | Abu Dhabi than | Yas Marina from the air at dusk, on the second card |
| 103–144 | Lewis Hamilton | the whip into Hamilton in the paddock, black and white with him in colour |
| 145–161 | Then | onboard at night, slowed |
| 162–178 | Max | the whip into Max in the cockpit, visor up |
| 179–183 | Verstappen | Max pointing up at night |
| 184–216 | happened | Max cut out at the centre; the strips arrive at frames 188, 197 and 205 |

The clips for frames 0–37, 79–102 and 145–183 are the ones the user's v5 cut uses (its SHOT_LIST.md, clips #1–#8).

- The B-roll ones are cut from the Drive sources at the same in-points.
- The Instagram ones (IG3: onboard, cockpit, pointing up) come from the user's `Verstappen-AbuDhabi_v5_clips.zip`.

## Files

| File | What it holds |
| --- | --- |
| `scripts/build_open.py` | Bakes the pictures: `assets/video/open-a.mp4` and `open-b.mp4`. |
| `compositions/open.html` | The scene: the baked footage, the words and the sound. Its `footage` variable picks the version and moves the name to suit it. |
| `index.html` | Mounts the scene. Version A (race footage) is the default. |
| `assets/audio/vo-master.wav` | The voiceover levelled from −26.4 to −17 LUFS (true peak −2 dBFS). It is the same length and time-aligned with `vo.mp3`. |
| `assets/audio/bgm.mp3` | The user's music, at volume 0.5 (about 10 LU under the VO). |

### Rendering the versions

Version A renders with the plain render command. For version B, set the host in `index.html` to B, then render as usual:

```html
data-variable-values='{"footage":"assets/video/open-b.mp4"}'
```

The other route does not work: rendering `compositions/open.html` with `-c` and `--variables` keeps the defaults, so it gives version A. That was checked: the two files came out byte-identical.

Both versions are in one scene, not two root files: two roots would make the runtime play the audio twice.

### The music

The music starts 0.15 s in. At about 105.5 BPM, its beats then fall on:

- frame 77, the second haze;
- frames 145, 162 and 179, the three cuts of L02;
- frame 197, the second strip.

The montage cuts and the other two strips (frames 188 and 205) fall on half-beats.

### Rebuilding

To rebuild the pictures, run this from `max-verstappen/edit`:

```bash
python3 scripts/build_open.py --src <clips> --version both
```

`<clips>` holds:

- the Drive B-roll in `broll/` (B08, B10, B43, B44, B46);
- the v5 cut's clips in `v5/` (the user's zip; clips 06–08 are used);
- the cut-outs in `cut/` (`ham_b44_src.mp4`, `ham_cut.webm`, `max_center_cut.webm`);
- the user's three Max clips in `new/` (`max2021_podium.mp4`, `max2022_japan.mp4`, `max_threepeat.mp4`).

The cut-outs were made with `hyperframes remove-background`:

- `max_center_cut.webm` from the three-peat film at 13.72–15.16 s;
- `ham_cut.webm` from B44 at 5.68–7.12 s.

To check frames, run with `--png DIR --frames 0,45,110` to write stills.

## L01: what was copied from reel Dgb8iHsxqPG (1440×1080, 30 fps)

The reel was measured frame by frame.

### The card

Frames 0–15. The picture is an inset card, about 75% of the frame, growing slowly to about 80%. It sits on a blurred, darkened and warmer copy of itself. Small sans words pop in: "On" at frame 0 and "July" at frame 6.

In our version, the card is 0.745→0.79 of the frame, centred at y 930, over a copy scaled 1.12×, blurred at σ 34 and darkened ×0.42.

### The haze

Frames 16–17. A pale veil, defocus and a slight RGB split.

In our version:

- frames 38–39: veil 0.30/0.42, blur 6/12, split 3/5 px;
- frames 75–78: the same haze, back to the card.

### The glow tiles

Frames 18–31. A 3×3 grid of pale tiles flashes in roughly reading order and fades over about 7 frames. The tile start offsets are 0, 2, 3 / 5, 6, 7 / 8, 10, 10. Alpha runs 0.93, 0.88, 0.70, 0.50, 0.32, 0.18, 0.08.

Under the tiles, the picture goes from hazy to a pixel mosaic (18 → 2 px blocks) to sharp. Thin dark seams persist faintly for about a second.

In our version this is frames 40–53, on "nobody", and it reveals the group photo.

### Full frame

Frames 30–40 in the reel. In ours, frames 54–74.

### The second card

The card comes back smaller. It is defocused for 3 frames, then sharp. In ours, frames 79–102.

### Selective colour and the motion-blur cut

At 2.53 s the reel hard-cuts to black and white with one subject in colour ("Nvidia").

At 3.33 s it whips in with a horizontal motion blur that settles over about 5 frames ("Microsoft"). The word sits still, crisp, over the smear.

In our version, frame 103 whips into Hamilton:

- blur lengths 150, 96, 54, 24, 8 px;
- travel 90, 50, 22, 8, 0 px;
- a slight lift on the smeared frames.

Hamilton is in colour, the rest in black and white. There is a slow 2–3% push to frame 144.

### Texture

- fine horizontal scanlines, here every 3rd row at −14%;
- grain;
- a soft bloom on the highlights;
- a warm grade.

The words carry no scanlines: they are HTML above the baked texture. There is no vignette.

### Typography

Hero words are in Instrument Serif: upright for the number, italic for the names. They are near-white (#F6F3EE) with a three-layer white bloom.

**Ghost-in** ("7", "Abu Dhabi"; the reel's "2026"). Over 8 frames:

- opacity 0.12 → 1;
- blur 6 → 0 px;
- sliding in from +26 px;
- a faint echo trailing 14 px to the right.

**The name** ("Lewis Hamilton"; the reel's "Nvidia"). It glows in over 4 frames: opacity 0.6 → 1, blur 4 → 0, with the bloom swelling, then settling.

**Small words** are Inter 500 at 78 px, tracking −0.04em. Each appears first as a flat white bar of its own size for 3 frames, then as the word (the reel's "other tech giants").

**The swoosh** is a tapered calligraphic underline from the user's own "Lewis Hamilton" image. It draws left to right on "Hamilton", frames 110–119.

### Word timing

| Word | VO onset (s) | On screen |
| --- | --- | --- |
| For | 0.07 | bar at frame 0, word at 3 |
| 7 | 0.16 | ghost from frame 5 |
| years | 0.56 | bar at 14, word at 17 |
| nobody | 1.32 | bar at 40, word at 43 |
| had | 1.68 | bar at 48 |
| won | 1.96 | bar at 57 |
| more | 2.16 | bar at 63 |
| in | 2.46 | bar at 71 |
| Abu Dhabi | 2.64 | ghost from 79 |
| than | 3.06 | bar at 90 |
| Lewis Hamilton | 3.44 | glow from 103 |
| (Hamilton) | 3.76 | swoosh from 110 |
| Then | 4.87 | bar at 145, word at 148, out at 162 |
| Max Verstappen | 5.50 | glow from 165, at the top of the frame |

Whisper's onsets were corrected on the waveform. Whisper put "nobody" at 1.50 s; it is 1.32 s.

## L01: the two versions

### Version A: the mix

The user asked for this version: version A's footage, the user's photo on "nobody", and v5's clips at the start.

| Frames | Clip | Shot | Crop |
| --- | --- | --- | --- |
| 0–8 | B46 6:43.80 (v5 #1) | 2019: Hamilton sprays the champagne, Max beside him | centre x 520 |
| 9–17 | B43 2:43.36 (v5 #2) | 2014: Hamilton on the podium | zoom 1.3 from the top, so the results table is out |
| 18–25 | B44 3:34.20 (v5 #3) | 2016: on the podium in the white cap | centre x 1180 |
| 26–32 | B44 3:32.30 (v5 #5) | 2016: the podium close-up | centre x 900 |
| 33–37 | B10 24.2 s | 2014: his title car with the Union Jack | centre x 1060 |
| 40–78 | `paddock-color.png` | the user's group photo | — |
| 79–102 | B08 2:05.56 (v5 #4) | Yas Marina from the air at dusk | centre x 600; the F1 bug and a "See more" caption are out of frame |
| 103–144 | B44 5.68 s | Hamilton in the Abu Dhabi paddock, black and white with him in colour | — |

The colour matte for the last shot is the cut-out × a soft edge that keeps the men behind him grey.

The name is two lines, right of his cap, over the dark trees.

### Version B: the user's photos

The colour vertical paddock photo (`paddock-color.png`) is used on:

- the card;
- the full frame;
- the second card.

Then the frame whips into the same photo in black and white with only Hamilton in colour (`paddock-bw.png`). It is framed closer: scale 1.75, his face at (540, 900).

The name is one line over the night sky above the drivers.

Earlier landscape images (`group-color.png`, `group-bw.png`, `hamilton-close-text.png`) were replaced by the vertical pair. They are kept in `assets/img`.

## L02: what was copied from reel DPbJ6ANjaDW (1600×1080, 30 fps)

First, "Then, Max Verstappen" (frames 145–183) plays the v5 cut's own clips, as the user asked:

| Frames | Clip | Shot | How it comes in |
| --- | --- | --- | --- |
| 145–161 | IG3 0:17.56 (v5 #6) | onboard at night, slowed to 0.53× | a white flash |
| 162–178 | IG3 0:12.56 (v5 #7) | Max in the cockpit, visor up, 0.88× | the motion-blur whip |
| 179–183 | IG3 0:00.61 (v5 #8) | Max pointing up at night | a white flash |

The slowed clips use motion-compensated in-betweens (ffmpeg `minterpolate`), not repeated frames.

Then, on "happened" (frame 184), comes the reel's device. Max is cut out at the centre on black. In the reel he is seen from behind; ours is the three-peat film's neon-tunnel shot, slowed to 0.6×, with the cut-out at 1.25× standing on the bottom edge.

Then broad vertical frames of his title moments enter behind him, left to right. In the reel this happens every 19–20 frames, and each strip arrives on one vertically smeared frame and settles on the next. The year labels are left out.

On the user's notes:

- There are three broad strips (360 px each), not four.
- Each strip shows Max himself, tracked frame to frame by template matching on his face or helmet.
- Each subject sits where the strip is visible around the cut-out. The middle strip is covered below y ≈ 925; the side strips stay visible beside his shoulders down to y ≈ 1550–1650.

| Strip | Arrives | Clip | Shot |
| --- | --- | --- | --- |
| left | frame 188 | 2021 Abu Dhabi podium, 7.2 s | Max with the Dutch flag over his head |
| middle | frame 197 | 2022 Suzuka, 19.0 s | Max in his helmet, just out of the car, fists up |
| right | frame 205 | 2022 Suzuka podium, 43.6 s | Max lifting the trophy (brightness ×0.86 against the white backdrop) |

Where a strip's picture runs out low beside the shoulders, it fades to black rather than smearing.
