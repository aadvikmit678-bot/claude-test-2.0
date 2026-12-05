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
