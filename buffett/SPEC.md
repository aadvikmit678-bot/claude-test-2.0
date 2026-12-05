# Warren Buffett: spec (the numbers)

1920x1080, 60 fps, 138.5 s. Every time below is on the film clock, in seconds. Sizes are 1080p pixels.

## Clock

| Film s | Part |
|---|---|
| 0.00–24.31 | Cold open over the breakdown of Leanin (Slowed): "The best thing you can do…", "So the best investment…", the student's question, "Well, usually I look in the mirror", "Testing. One million, two million." |
| 24.31 | The drop (beat grid 24.31 + k × 0.9125). The name mosaic; the voiceover starts at 24.79. |
| 40.40–57.03 | The job clip ("The world is a great movie to watch…") over walking and driving footage. |
| 64.46–69.35 | "Charlie" four times, one beat each, then the squares into Munger. |
| 78.30–84.07 | The favourite-song answer (Yahoo Finance). |
| 84.10 | My Way: "I did it my way", then the song under the voiceover. |
| 118.11 | "I faced it all, and I stood tall, and did it my way". End card at 131.00, fade to black from 137.30. |

## Pictures (both versions)

- **Sources:** videos only.
  - 24, 25 and 29.97 fps footage is blended between its two neighbouring frames, never repeated.
  - Channel bugs, credits and burned-in subtitles are cropped off.
- **Motion:** one slow push per shot (1.2 % a second, sub-pixel), so the shot keeps drifting. No zoom-throughs, whips or negatives.
- **Cuts:** a picture changes 2 frames (1/30 s) before its word.
  - Speeds are set so that no shot runs into its source's own next cut (the walk at 0.87, the car at 0.82, the village at 0.98).
- **Look:** warm faded grade, mist and bloom, soft sides, a little lens fringe and vignette, paper fibre, dust at 15 Hz and fine grain at 30 Hz. A white bloom marks each section change.
- **Contrast under the type:**
  - `dim=k` darkens the whole shot;
  - `grad=k` darkens only the lower frame, easing from 1 at 42 % of the height to k at 92 % (smoothstep), so faces keep their light. The face close-up under "and a $20" (37.86–38.66) has `grad=0.55`.
- **Counters (preset counter-roll):**
  - Instrument Serif 250 px, centred on y 470.
  - A soft white first step of 5 frames, then 12 fps steps on an ease-out cubic. The figure lands on its word.
  - The three counters are $150 billion, $600 million and 99%.

## Type, version 1 (`tools/build.py`)

- **His own words (ref_mm, the Metro Media cut):**
  - TeX Gyre Heros Bold caps, 52 px, at the lower left (x 160, centre y 872). They build word by word: each word comes in dim and soft, and is white 0.18 s later.
  - Punchlines are 96–106 px with a line pitch of 1.12. Questions rise out of their masks. "MIRROR" and "MY WAY" are see-through.
  - Anyone else's words are 44 px centred caps at y 958.
- **The job clip (ref_ae, Metro Media House):** small lowercase words beside him at mid-height (x 220 or 1700, y 560), or low in the middle (y 952), 60 px.
- **The voiceover:**
  - Instrument Serif #F8F4EC with a white glow only, 72 px.
  - Key nouns and figures are 124–210 px and bloom in.
  - Each phrase is laid out whole. Each word comes in from an 8 px blur over 0.16 s on its onset.
- **No commas or full stops** (abbreviation dots, "?" and "%" stay). Every entrance and exit is a soft fade.

## Type, version 2 (`tools/build_v2.py`)

Taken from the Version Zero reels r2 (Ralph Lauren / Virgil Abloh) and r1 (Rick Rubin), measured on native frames:

| Role | Face | Size | Reference words |
|---|---|---|---|
| most words | TeX Gyre Heros Regular, −0.022 em | 64 px | "shirts", "went", "nothing about" |
| verbs and adjectives that carry the line | Heros Bold Italic, −0.03 em | 100 px | "sold", "produced", "architecture" |
| names | Heros Bold, −0.026 em | 96 px (the title 144 px) | "Kanye's", "Jay-Z's" |
| key nouns | TeX Gyre Termes Regular, −0.018 em | 132 px | "Yeezus", "fashion brand", "logo", "engineering" |
| soft words | Termes Italic | 112 px | "technical ability", "music" |
| money | Termes Bold, −0.03 em | 230 px, typed in one character every 0.07 s | "$15", "$55" |

- **Groups:**
  - One to three words at a time, centred on the frame (y 540) over the subject.
  - Small words sit tight above a big one ("Printed his / logo"): the big line tucks up by 0.2 of its size.
  - Above a counter, the group sits at y 262, clear of the roll (its smear fills y 303–637) and close above the landed figure.
  - My Way's sung lines sit low, at y 900, over the dark of the jackets and the stage.
- **Height (`build_v2.py`, `Groups.flush`):**
  - When the picture under the centre is half light and half dark, the group moves to the nearest clean height: 760, 330, 860, then 230.
  - Inside one shot a group keeps the last group's height, so the words do not jump.
  - Clean means less than 12 % of the words' box is lost: above 0.70 lightness under white type, below 0.42 under dark type, in every shot under the group.
  - Set by hand: "Charlie Munger" at 590 (under the microphone's head), "Through all of it" and "he taught us" at 330.
- **Timing:**
  - Each word comes in on its spoken onset: a 0.12 s fade from a 3 px blur.
  - A group is replaced by the next one: a 0.08 s fade ending at the next onset. With nothing after it, a group stays 0.8 s past its last word.
- **Colour:**
  - White, with a thin red/cyan fringe (1.2–2.6 px, 0.42 alpha) and a soft white glow (0.15 and 0.42 of the size).
  - The glow is full over dark pictures (lightness up to 0.35) and gone by 0.55: over a mid-light picture a white glow only lightens the ground round each letter and washes the word out.
  - Dark brown-grey #2B2622 with only the fringe where the picture under the words is near white: the 70th percentile of the words' box above 0.72 (0.64 for a group of only small regular words).
  - The colour and the glow are chosen for each shot under the group. At a cut that changes them, they switch with the cut. A shot under the group for less than 0.12 s at either end (the next picture arriving a few frames early) changes nothing.
- **Kept from version 1:**
  - His clips: the cold open, "Charlie" and the song answer.
  - The counters.

## Version 3 (`tools/edl3.py`, `tools/build_v3.py`): both cuts, 113.45 s

The Frame.io notes (all 26) on version 2. Each scene is written on its own clock and placed in the cut's order; the
pictures are baked once (`assets/bg3`) and shared.

| Scene | Length | A starts | B starts | What is in it |
|---|---|---|---|---|
| c_open | 8.35 | 0.00 | 0.00 | The cold open, pauses tightened, cut after "yourself" (notes 1–8) |
| c_favs | 5.77 | 8.35 | 57.47 | The song question and answer (Yahoo Finance) |
| c_myway | 4.30 | 14.12 | 63.23 | "I did it my way" (song 99.22 at +0.03) |
| c_name | 4.01 | 18.42 | 8.35 | The name mosaic; the voiceover from +0.38 |
| c_who | 12.08 | 22.43 | 12.37 | "The Oracle of Omaha … in the other" (notes 9–11) |
| c_job | 11.30 | 34.52 | 24.45 | The job clip at 1.08×, cut after "then" (notes 12–14) |
| c_mill | 7.43 | 45.82 | 35.75 | Berkshire, the wall (notes 15–17) |
| c_charlie | 5.34 | 53.25 | 43.18 | His calls at the clip's own pace, then Munger (notes 18, 19) |
| c_stake | 8.95 | 58.58 | 48.52 | $10,000 → $600 million (note 20) |
| c_same | 15.48 | 67.53 | 67.53 | "Through all of it … And in the end" (notes 23, 24) |
| c_give | 9.63 | 83.02 | 83.02 | 99%, the last letter, ends on "priceless" (notes 25, 26) |
| c_end | 20.80 | 92.65 | 92.65 | "I faced it all" at +0.41, the end card at +13.30, black from +19.60 |

- **Soft flash (note 13):** the shots on "world", "great" and "movie" each open on a white bloom of 0.62 that decays as
  (1 − u)^1.5 over 0.15 s; the last two frames before carry 0.72 and 0.36 of it. A camera click (two band-passed
  noise bursts 55 ms apart and a 95 Hz thump, peak 0.32) lands 0.01 s before each.
- **The wall (note 16):** on near-black, a 3 × 3 grid of video tiles (6 px gaps); Buffett at the meeting in the centre
  from the first frame, the other eight in reading order one every 4 frames from frame 3, each white on its first
  frame.
- **Counters over a run of cuts (notes 20, 25):** the counter rolls from the run's first frame and lands on its word,
  across 5 shots for $600 million and 4 for 99%. They sit in the lower third, under the faces: Instrument Serif 200 px
  centred at y 900 (the roll's band 766–1034), the lead-in ("grew into a stake / worth over", "he pledged / more than")
  at y 730 just above it. The two tight close-ups under $600 million are framed lower so the chin ends above the
  lead-in: archives95 crop (385, 217, 1535, 863), min60 crop (320, 236, 1500, 844). $150 billion sits there too (at
  y 470 it lay across his glasses), over life307 175.6 cropped (244, 90, 1440, 810) so his face is high, its lead-in
  "A man worth around" at y 730.
- **Clip times:** each background clip's `data-start` and `data-duration` are whole microseconds, floored from its
  frame number, so a clip starts at or just before its first frame and ends exactly where the next begins. Rounded to
  4 decimals, a start could land a hair after its frame (the scene then showed one frame late) and a seam could leave
  one frame in no clip (a black frame).
- **Music:** A: 4 Raws from track 0.66 (its drumless opening), 6 dB up, out 8.01–8.65; "I did it my way" from 13.98,
  its "way" fading over 0.6 s; My Way's opening, instrumental and low, from 19.58; its bridge (song 105.09, no vocals)
  drops on "world" at 35.20, crossfaded, ducked 10 dB under the job clip. B: 4 Raws from track 3.85, so its drop (12.20)
  lands on the mosaic at 8.35, out at 57.13–57.77; then My Way as version 2 ("I did it my way" from 63.09). Both: no
  ducking under the song question and "I did it my way"; "I faced it all" at 93.06, the ending 3.5 dB lower than
  before against the body; the last chord at 105.30; the mix at −14 LUFS.
- **Type:**
  - The cold open and the song question (the Palmer Luckey reel, `REFERENCES_v3.md`): TeX Gyre Heros Bold 125 px,
    −0.07 em, the block scaled 1.067 wide; lowercase but the sentence's first word; one or two words a line, 2–4 lines,
    101 px pitch, baselines 285 / 386 / 486 / 587 for four lines; right-aligned at x 1685 (or left-aligned at x 235
    where his face is on the right); #E6E3E5 with a 18 px glow at 0.14. Each word starts 1/24 s before its onset and
    rises 34 px out of a 14 px blur over 0.75 s on the reference's settle (0 → 0.5 in 1/24 s, then 1 − 0.5e^(−t/0.15)).
    A group fades in 0.18 s ending on the next group's first onset, or to 0.3 over the 0.15 s before a cut. The word
    gap is the font's own space at 125 px with the tracking (about 26 px before the 1.067 scale). Each group sits beside
    his face in its shot (its own edge where needed: "So the best investment" at 1760, "is to be" at 1500 on the grey
    wall; "yourself" on the right at y 760, on his dark shoulder while he reads; the song question left-aligned at x 200 and
    centred at y 640, beside the interviewer's ear and jaw: higher up, his head leans onto "is" and "favorite"), and its ink follows the picture under it: #E6E3E5, or #262123 where the 70th percentile of the picture's
    brightness under the block is above 0.62, switching at a cut.
  - "Charlie" (note 18): Heros Bold caps 112 px at the centre of the frame on each of his five calls (0.20, 1.13,
    1.95, 2.60, 3.52 on the scene's clock), each replacing the last; dark over the white-walled shot. The last call sits
    at y 860, under Munger's face as the squares open on him.
  - Everything else: version 2's groups, re-timed. Moved off faces and off light patches: "The Oracle of" (y 130,
    above his brows); the name lines (y 905, below his chin); "A man worth around" (y 730, above the $150 billion
    counter); "flip phone / in the other" (x 1540, y 700, note 11); "to watch" (x 860, y 450, above and left of his
    profile in the car); "but you don't want" (y 230, on the dark car roof: the centre line crossed his glasses and the
    bright sky); "you would take / if you didn't / need a job" (x 1400, y 900, on the dark door and dash); "And life is
    wonderful then" (x 1440, y 330, right of the laughing close-up); "and turned it into" (y 760, on his dark back:
    at y 200 the corridor's ceiling light washed it out); "a trillion-dollar empire" (y 230, over the night-airport
    tile); "Through all of it" (x 1560, y 800); "he never changed" (x 1600, y 700); "same Cherry Coke" (y 860, under
    the can); "for decades" (x 420, y 540, the blue wall left of him); "but also priceless" (x 760, y 250, in the dark
    between Warren's and Susie's heads); "and did it" (x 330, y 760).
