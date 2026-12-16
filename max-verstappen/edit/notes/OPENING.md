# The opening: L01 and L02

The opening is vertical 1080×1920 at 30 fps, frames 0–216 (0–7.2333 s). It ends one frame before "Last Sunday", which the VO starts at 7.24 s.

| Line | Words | VO (s) | Frames |
| --- | --- | --- | --- |
| L01 | For seven years, nobody had won more in Abu Dhabi than Lewis Hamilton. | 0.07–4.29 | 0–144 |
| L02 | Then, Max Verstappen happened. | 4.87–6.68 | 145–216 |

## What plays (version A)

| Frames | Words | Picture |
| --- | --- | --- |
| 0–39 | For seven years | The Palmer Luckey reel's opening, rebuilt with our Hamilton clips in black and white: two rectangles (top left, bottom right) and a few glitch squares on its cuts. |
| 40–78 | nobody had won more in | The user's group photo in the Yas Marina paddock, with the Palmer edit's Zuckerberg cut-out effect on Lewis Hamilton (below). |
| 79–102 | Abu Dhabi than | Yas Marina at dusk, full frame, flashed in, with one rectangle of the hotel by day. |
| 103–144 | Lewis Hamilton | The whip into Hamilton in the paddock, black and white with him in colour. |
| 145–161 | Then | Onboard at night (the v5 cut's clip), slowed. |
| 162–178 | Max | The whip into Max in the cockpit, visor up (v5). |
| 179–183 | Verstappen | Max pointing up at night (v5). |
| 184–216 | happened | Max cut out at the centre. Three broad frames arrive behind him at frames 188, 197 and 205: the flag, the helmet and the trophy. |

The user asked for these changes:

- No inset card and no hazes or fades: fast flashes instead.
- The typography of the two reels below.
- "Max" over "Verstappen" in bold Helvetica, centred, each with its own entrance.
- The opening second exactly like the Palmer Luckey reel, but with our video clips instead of photos.

## Files

| File | What it holds |
| --- | --- |
| `scripts/build_open.py` | Bakes the pictures into `assets/video/open-a.mp4`. Version B's `open-b.mp4` is an earlier build and was not redone in this style. |
| `compositions/open.html` | The scene: the baked footage, the words and the sound. The `footage` variable picks the version and moves the name to suit it. |
| `index.html` | Mounts the scene with version A. |
| `assets/fonts/TeXGyreHeros-Bold.otf` | Bold Helvetica: TeX Gyre Heros, the GUST font licence's free Helvetica clone. |
| `assets/audio/vo-master.wav` | The voiceover levelled from −26.4 to −17 LUFS (true peak −2 dBFS). It is the same length as `vo.mp3` and time-aligned with it. |
| `assets/audio/bgm.mp3` | The user's music, at volume 0.5 (about 10 LU under the VO), from the very first frame (`data-media-start` 0.68 s: past the track's near-silent lead-in, its first hit on frame 0). |

### The music

On the user's note the music plays from the very first frame. The track is nearly silent (about −55 dBFS) for its
first 0.7 s, so it starts 0.68 s in (`data-media-start`) and its first hit lands on frame 0. Its beat grid (105.5
BPM, measured from its onsets: 0.699 s + 0.5687 s × k in the track) then puts:

- the strips at frames 188 and 205 on beats, and the one at 197 on a half-beat;
- the cut to line 2 (frame 145) and the L02 cuts (162, 179) on half-beats.

Every cut stays on the music's eighth-note grid.

### Rendering version B

For version B, set the host in `index.html` to `data-variable-values='{"footage":"assets/video/open-b.mp4"}'` and render as usual. Rendering `compositions/open.html` with `-c` and `--variables` keeps the defaults.

### Rebuilding the pictures

Run this from `max-verstappen/edit`:

```bash
python3 scripts/build_open.py --src <clips> --version a
```

`<clips>` holds:

- the Drive B-roll in `broll/`: B08, B10, B43, B44 and B46;
- the cut-outs in `cut/`: `ham_b44_src.mp4`, `ham_cut.webm` and `max_center_cut.webm`;
- the user's three Max clips in `new/`;
- the v5 cut's clips from the user's `Verstappen-AbuDhabi_v5_clips.zip` in `v5/`.

To write stills of chosen frames instead of baking, add `--png DIR --frames 0,45,110`.

## The opening second: the Palmer Luckey reel (DZnY8TWSZer)

The reel is 1080×1920 at 30 fps, measured frame by frame.

| Frames | What happens |
| --- | --- |
| 0–3 | The first photo comes up out of blown-out white. |
| 4 | It holds as the full-frame background, with a black glitch block. |
| 5–36 | A rectangle of another photo (about 800×1060 px, upper middle) punches in over the background and swaps every 4–7 frames. Small glitch blocks flick in for a frame or two: black, white, or a piece of another photo. |
| 8–10 | The rectangle turns negative, and the word with it (black). |
| 28–29 | The rectangle blows out white. |
| 37 | A hard cut to a new full-frame photo. |

The reel is all black and white, with grain.

Ours, frames 0–39, in black and white:

| Frames | Picture |
| --- | --- |
| 0–3 | The 2019 podium comes up out of white. |
| 0–32 (background) | The 2019 podium: Hamilton sprays the champagne, Max beside him. This is B46 from 6:43.80 at half speed, because the shot dissolves away at 6:44.5. |
| 7–32, lower right | A second rectangle, diagonal to the first, swapping on its own beat: 2014 in the cockpit with the Union Jack (B43 2:33.0), 2019 fireworks over the finish line (B46 5:56.0, cropped from the top so the TV name strip stays out), Hamilton's 2019 donuts in the smoke (B46 6:34.7), and the 2016 white cap (B44 3:34.6). No shot is in both rectangles at once. |
| 5–14 | Rectangle: the 2014 podium (B43 2:43.36), negative at frames 9–11. |
| 15–23 | Rectangle: 2016, the white cap (B44 3:34.20). |
| 24–32 | Rectangle: the 2016 close-up (B44 3:32.25), blown out at frames 31–32; it runs on into the full frame. |

On the user's note the 2014 title car with the Union Jack (B10 24.2 s) is out of the top rectangle, and the other
three run longer. Its swaps (15, 24) fall between the lower rectangle's (14, 20, 27).
| 33–39 | Full frame: the 2016 close-up, carrying on. |

Glitch squares flick in for one frame, kept light on the user's note ("I don't want this much"):

- In the opening: one or two squares on its cuts (frames 5, 15, 24 and 33).
- Later: one square on each of the cuts at frames 79, 103, 145 and 179. None over the Hamilton cut-out.
- Each is black, white, or a piece of the shot before or after.

The squares' places and sizes come from a fixed seed per frame, so every build is the same. The B43, B44 and B46 in-points of the top rectangle are the v5 cut's (its SHOT_LIST.md).

## "nobody had won more in": the Zuckerberg cut-out on Hamilton

On the user's note, the effect the Palmer Luckey edit puts on Mark Zuckerberg ("At 21": the XLIDES cut-out,
`palmer-luckey/edit/scripts/build_l11_l29.py`, class `Intro`), here on Lewis Hamilton in the user's group photo. It
runs at the reference's 18 fps cadence, fitted to the words (`HamCut` in `scripts/build_open.py`):

| Frames | Word | What happens |
| --- | --- | --- |
| 40 | nobody | A hard cut to the photo, framed tight on Hamilton's face (×1.709 on the pulled-back picture). It pulls back about his face, scale 1 + 0.709 e^(−t / 0.28 s). |
| 42–44, 47–49 | | He and his helmet flash solid white, glowing into the room (the Zuckerberg flash). |
| 50–57 | had | The rough white paper border draws on, from his right elbow, over his head, down his arm to the hand on the armrest: only over the top of him (the user's note), not round his body, legs or helmet. 16 px of paper on the photo, a scissor-cut polygon with jittered corners. |
| 59 | won | The hard punch-in (scale 2.4, ×1.35 on the pulled-back picture): him large, right of centre, the room blurred and the cut-out sharp. |
| 59–76 | more in | The picture slides 264 px left (the reference's 470 px of 1920), easing out (τ 0.3 s). |
| 77–78 | | The negative of the pulled-back picture, then the cut to "Abu Dhabi". |

The cut-out (Hamilton and the helmet in front of him) is `assets/img/paddock-ham-matte.png`, made by
`scripts/ham_cutout.py`: the cut-out model's matte of the whole photo, kept inside an outline traced around him,
with Norris's orange, Sainz's red and Alonso's green taken out by colour, and the helmet from a second model pass.
The pulled-back picture is the photo at scale 1.62 with his face at y 612 (`HAM_WIDE`), a little tighter than covering the frame, so his face and the hand on his chin stay above the captions' line (baseline y 989) in the tight start, the pull-back and the punch-in.

## The flashes (no fades)

- **Frames 79–80:** Yas Marina at dusk comes in out of white.
- **Frames 86–91:** a rectangle of the Yas hotel and marina by day (B08 0:04).
- **Frame 92:** a flash on "than".

These hold from before:

- The whip at frame 103 and the motion-blur whip at frame 162.
- The flashes at frames 145 and 179.
- The strips' one smeared frame each.

## Typography: the two reels (DZnY8TWSZer, DUn7EXmiHAH)

**Palmer reel.** Bold Helvetica-style sans, lowercase, centred at mid-frame, about 140 px. It is tight-tracked, with a faint RGB fringe and a soft shadow. A phrase builds word by word ("18", "18 or", "18 or 19") and then resets.

**Chalamet reel.** The same bold sans, with italic serif accents ("The *truth* is…", "in pursuit of") and one big word in capitals ("GREATNESS"). Every word lands on a two-frame blur and glow flash; "The" lands with a lens-flare star.

**Ours.** Every caption of L01 (and "Then") sits in one place, on the user's note: centred, on one baseline at y 989, each phrase replacing the last there. A row's top is 989 minus its tallest word's ascent in its 1em box: bold Helvetica 0.909 em, Instrument Serif italic 0.84 em (so "For seven" no longer drops 17 px below "For"). In the scene, every word arrives on the flash, except "Max" and "Verstappen", which cut straight in. Blur, brightness and scale run 6 px / 1.9× / 1.07, then 1.5 px / 1.25× / 1.02, then sharp, with a faint glow left on.

| Frames | Words | Style |
| --- | --- | --- |
| 0–39 | For seven years | Red (#E3121B), because the opening is mostly white. |
| 2 | For | Bold Helvetica (TeX Gyre Heros), 120 px; under a lens-flare star. |
| 5 | seven | Instrument Serif Italic, 150 px. |
| 17 | years | Bold Helvetica. |
| 9–11 | (For seven) | The words go black with the negative. |
| 40, 50 | nobody, had | Bold Helvetica, on the captions' line. |
| 59 | won | Italic serif, 190 px, alone. |
| 65, 74 | more, in | Bold Helvetica. |
| 42–44, 47–49, 77–78 | (nobody, more in) | The words go black while Hamilton flashes white under them, and on the negative. |
| 79 | ABU DHABI | Capitals, 156 px, both words together on one line (the user's note), with a soft dark shadow under them. |
| 92 | than | Bold Helvetica, in place of ABU DHABI. |
| 103, 113 | Lewis, Hamilton | "Lewis" in italic serif and "Hamilton" in bold Helvetica, stacked right of his cap. |
| 146 | Then | Bold Helvetica, 120 px, on the captions' line. |
| 165 | Max | Bold Helvetica, 236 px, centred on the frame itself (x 540, not the safe-area line the other captions use); with "Verstappen" its ink runs y 787–1121, centred on y 954. It cuts straight in on its word, with no animation (the user's note). |
| 173 | Verstappen | Bold Helvetica, 166 px, centred under "Max". It cuts straight in on its word, with no animation. |

There are no words over the cut-out and its strips.

## Line 2: the reel DPbJ6ANjaDW

Max is cut out at the centre on black: the three-peat film's neon-tunnel shot, slowed to 0.6×, at 1.25×, standing on the bottom edge.

Broad frames of his title moments enter behind him, left to right. Each arrives on one vertically smeared frame and settles on the next. There are no year labels.

| Strip | Arrives | Clip | Shot |
| --- | --- | --- | --- |
| left | frame 188 | 2021 Abu Dhabi podium, 7.2 s | Max with the Dutch flag over his head |
| middle | frame 197 | 2022 Suzuka, 19.0 s | Max in his helmet, just out of the car, fists up |
| right | frame 205 | 2022 Suzuka podium, 43.6 s | Max lifting the trophy, at brightness ×0.86 against the white backdrop |

Each strip follows Max frame to frame, by template tracking on his face or helmet. Each subject sits where the strip shows around the cut-out. Where a strip's picture runs out low beside his shoulders, it fades to black rather than smearing.

The v5 clips for "Then, Max Verstappen" come from the user's zip (SHOT_LIST #6–8). They are slowed with motion-compensated in-betweens (ffmpeg `minterpolate`).

## Texture

- Fine horizontal scanlines, every 3rd row at −14%, up to frame 183.
- Grain.
- A soft bloom on the highlights.
- A warm grade on the colour shots.

There is no vignette.
