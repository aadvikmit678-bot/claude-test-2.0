# The opening: L01 and L02

Vertical 1080×1920, 30 fps, frames 0–216 (0–7.2333 s). It ends one frame before "Last Sunday" (VO 7.24 s).

| Line | Words | VO (s) | Frames |
| --- | --- | --- | --- |
| L01 | For seven years, nobody had won more in Abu Dhabi than Lewis Hamilton. | 0.07–4.29 | 0–144 |
| L02 | Then, Max Verstappen happened. | 4.87–6.68 | 145–216 |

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

- frame 26, the first haze;
- frame 77, the second haze;
- frame 145, the cut to Max;
- frames 163, 180 and 197, the three strips.

### Rebuilding

To rebuild the pictures, run this from `max-verstappen/edit`:

```bash
python3 scripts/build_open.py --src <clips> --version both
```

`<clips>` holds:

- the Drive B-roll in `broll/` (B08, B10);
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

- frames 26–27: veil 0.30/0.42, blur 6/12, split 3/5 px;
- frames 75–78: the same haze, back to the card.

### The glow tiles

Frames 18–31. A 3×3 grid of pale tiles flashes in roughly reading order and fades over about 7 frames. The tile start offsets are 0, 2, 3 / 5, 6, 7 / 8, 10, 10. Alpha runs 0.93, 0.88, 0.70, 0.50, 0.32, 0.18, 0.08.

Under the tiles, the picture goes from hazy to a pixel mosaic (18 → 2 px blocks) to sharp. Thin dark seams persist faintly for about a second. This is frames 28–41 in our version.

### Full frame

Frames 30–40 in the reel. In ours, frames 42–74.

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
| nobody | 1.32 | bar at 38, word at 41 |
| had | 1.68 | bar at 48 |
| won | 1.96 | bar at 57 |
| more | 2.16 | bar at 63 |
| in | 2.46 | bar at 71 |
| Abu Dhabi | 2.64 | ghost from 79 |
| than | 3.06 | bar at 90 |
| Lewis Hamilton | 3.44 | glow from 103 |
| (Hamilton) | 3.76 | swoosh from 110 |

Whisper's onsets were corrected on the waveform. Whisper put "nobody" at 1.50 s; it is 1.32 s.

## L01: the two versions

### Version A: race footage

| Frames | Clip | Shot | Crop |
| --- | --- | --- | --- |
| 0–78 | B10 24.2 s | Hamilton's 2014 title car with the Union Jack | crop centre x 1060 |
| 79–102 | B08 2.0 s | the Yas hotel and marina from the air | crop centre x 760; the F1 bug is out of frame |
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

Max is cut out at the centre on black. In the reel he is seen from behind; ours is the three-peat film's neon-tunnel shot, slowed to 0.6×, with the cut-out at 1.25× standing on the bottom edge.

Then broad vertical frames of his title moments enter behind him, left to right. In the reel this happens every 19–20 frames, and each strip arrives on one vertically smeared frame and settles on the next. The year labels are left out.

On the user's notes:

- There are three broad strips (360 px each), not four.
- Each strip shows Max himself, tracked frame to frame by template matching on his face or helmet.
- Each subject sits where the strip is visible around the cut-out. The middle strip is covered below y ≈ 925; the side strips stay visible beside his shoulders down to y ≈ 1550–1650.

| Strip | Arrives | Clip | Shot |
| --- | --- | --- | --- |
| left | frame 163 ("Max") | 2021 Abu Dhabi podium, 7.2 s | Max with the Dutch flag over his head |
| middle | frame 180 ("Verstappen") | 2022 Suzuka, 19.0 s | Max in his helmet, just out of the car, fists up |
| right | frame 197 ("happened") | 2022 Suzuka podium, 43.6 s | Max lifting the trophy (brightness ×0.86 against the white backdrop) |

Where a strip's picture runs out low beside the shoulders, it fades to black rather than smearing.
