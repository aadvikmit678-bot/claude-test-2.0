---
name: edit-presets
description: The user's saved edit presets, named moments and whole-video looks taken from their finished edits (BlackRock, Palmer Luckey, Max Verstappen, Buffett and others), each with its reference reel and timestamps, how it was built, the exact numbers, the user's own corrections and, where there is one, the working code. Use when the user says "apply preset <name>", "use the <name> preset", runs /edit-presets, names one (powerful-man-rise, name-mosaic, built-red-word, founder-squares, counter-roll, crisis-date-grid, money-handoff, wiggle, cutout-paper-border, rectangle-open, flash-captions-one-line, three-strips, pixel-reveal-card, bloom-captions, slide-in-key-word, typed-name-label, dangerous-hero-word, dressed-photo-grid, pal-word-rise, or a look-* name), or asks which presets exist. The Cut room board shows the same presets with their demo clips; see the cut-room skill.
---

# Edit presets

Seven animations from the BlackRock edit (`blackrock-open/`, render v17), and one setting (`wiggle`, from the Ashton 16:9 edit), saved so a new edit can reuse them by name.

- `/edit-presets` lists them.
- `/edit-presets <name>`, or "apply preset <name>", applies one.

Each preset has a folder under `presets/`:

- `PRESET.md`: what the animation does frame by frame, the reference reel and its timestamps, the numbers, the user's notes that shaped it, and the inputs a new edit swaps.
- `preset.json`: the same as data, for the Cut room board's card: `what`, `how`, `next` (what to do differently next time), `refs`, `beats`, `numbers`, `lessons` (the user's words, quoted), `inputs`, `files`.
- `frames.jpg` (the eight below): the reference reel's frames on top (gold labels) and ours below (blue labels), every frame labelled with its time. The user approved these sheets.
- `recipe.py` (the eight below): runs the preset's steps with the code in `lib/`. The newer presets name their code in `files` instead; it lives in the edit they came from.

The board is where the user reads, edits and deletes presets. If a preset's notes on the board differ from the folder, the board is right. If a preset is gone from the board, the user deleted it: leave it off, and use it only if they name it.

## The presets

| Preset | Made for (BlackRock v17) | Reference reel and timestamps |
|---|---|---|
| [`powerful-man-rise`](presets/powerful-man-rise/PRESET.md) | "This is the most powerful man on Earth", 0.00–2.68 s | Chainsmokers reel https://www.instagram.com/reel/DgHoW0vhPvb/ 0.2–1.7 s |
| [`name-mosaic`](presets/name-mosaic/PRESET.md) | "Larry Fink, the CEO of BlackRock", 2.68–5.67 s | Hemant Taneja reel (the user's Drive file "Copy of hemant taneja vid.mp4") 5.4–8.7 s |
| [`built-red-word`](presets/built-red-word/PRESET.md) | "...the most evil company ever BUILT", 7.87–9.57 s | Chainsmokers reel https://www.instagram.com/reel/DgHoW0vhPvb/ 8.4–9.8 s |
| [`founder-squares`](presets/founder-squares/PRESET.md) | Jensen Huang / Bill Gates / Steve Jobs, 24.10–29.63 s | Nvidia reel https://www.instagram.com/reel/DdB8LATJ_1z/ 0.0–1.0 s |
| [`counter-roll`](presets/counter-roll/PRESET.md) | "$100 million loss", 37.03–39.68 s | Kalanick reel https://www.instagram.com/reel/DdbK-PAT7O6/ 19.2–20.8 s |
| [`crisis-date-grid`](presets/crisis-date-grid/PRESET.md) | "When the 2008 crisis hit, the U.S. government called the one guy", 53.55–57.10 s | Chainsmokers reel https://www.instagram.com/reel/DgHoW0vhPvb/ 28.17–29.03 s + https://www.instagram.com/reel/DelkyjLP4p_/ 26.8–30.4 s |
| [`money-handoff`](presets/money-handoff/PRESET.md) | "He came out of that crisis with 3x the money", 60.72–63.57 s | Kalanick reel https://www.instagram.com/reel/DdbK-PAT7O6/ 39.0–44.0 s |
| [`wiggle`](presets/wiggle/PRESET.md) | A setting, not an animation: the minimal shake (After Effects `wiggle(3,12)`), on still frames only. Ashton 16:9 edit | Tutorial reel https://www.instagram.com/reel/DcbRA_hhCVE/ 12.6–31 s |

With no preset named, show this table and the `frames.jpg` of any preset the user asks about.

## More moments, from the later edits

| Preset | What it is | From | Reference |
|---|---|---|---|
| [`cutout-paper-border`](presets/cutout-paper-border/PRESET.md) | Tight cut, pull-back with white flashes, a paper border drawing on, punch-in and slide | Max Verstappen v7 (Hamilton) and Palmer Luckey v3 (Zuckerberg) | XLIDES reel https://www.instagram.com/reel/DgaMJS5TfRB/ 0-2.33 s |
| [`rectangle-open`](presets/rectangle-open/PRESET.md) | Rectangles of clips swapping over a full-frame shot, out of white, with a few glitch squares | Max Verstappen v7 | https://www.instagram.com/reel/DZnY8TWSZer/ 0-1.27 s |
| [`flash-captions-one-line`](presets/flash-captions-one-line/PRESET.md) | Bold Helvetica with italic serif accents on one baseline, two-frame flash, names hard cut | Max Verstappen v7 | DZnY8TWSZer and https://www.instagram.com/reel/DUn7EXmiHAH/ |
| [`three-strips`](presets/three-strips/PRESET.md) | A cut-out at the centre and three broad strips arriving behind it | Max Verstappen v7 | https://www.instagram.com/reel/DPbJ6ANjaDW/ 0.3-3.9 s |
| [`pixel-reveal-card`](presets/pixel-reveal-card/PRESET.md) | A card revealing in mosaic blocks, one camera move, an exposure burn out | Palmer Luckey L05 | https://www.instagram.com/reel/DeRssdegQgm/ 0-3.5 s |
| [`bloom-captions`](presets/bloom-captions/PRESET.md) | Grey glow captions that arrive on one bloom frame | Palmer Luckey L11-L29 | https://www.instagram.com/reel/DgGB0i9znBM/ |
| [`slide-in-key-word`](presets/slide-in-key-word/PRESET.md) | A big word entering as a streak and sliding 400 px | Palmer Luckey L11-L29 | https://www.instagram.com/reel/DgieC1bTTP_/ |
| [`typed-name-label`](presets/typed-name-label/PRESET.md) | A name and role typing in on pale boxes after a white-silhouette flash | Palmer Luckey L11-L29 | DgaMJS5TfRB 0-2.33 s |
| [`dangerous-hero-word`](presets/dangerous-hero-word/PRESET.md) | The hook: pixel mosaic, stacked pixel words, the hero word stretched behind a cut-out | Palmer Luckey v18 | https://www.instagram.com/reel/DgrNN8aPHGM/ 0-3.38 s |
| [`dressed-photo-grid`](presets/dressed-photo-grid/PRESET.md) | A 3 x 3 grid pulling back while its cells fill, two words blooming in the middle | Palmer Luckey v18 | DgGB0i9znBM 0-1.2 s |
| [`pal-word-rise`](presets/pal-word-rise/PRESET.md) | Bold lowercase words rising into place on their spoken word | Warren Buffett v3 | https://www.instagram.com/reel/DfNWN82R0wR/ 0-8 s |

## Whole-video looks

One for each finished edit: the typography, the motion, the texture and the sound, with the rules the user set on that edit.

| Look | Edit |
|---|---|
| [`look-gta-leak`](presets/look-gta-leak/PRESET.md) | Palmer Luckey, the first 30 seconds: type on black and paper |
| [`look-glow-captions`](presets/look-glow-captions/PRESET.md) | Palmer Luckey, the second half: glow captions over real footage |
| [`look-max-flash`](presets/look-max-flash/PRESET.md) | Max Verstappen opening: bold Helvetica flash, vertical |
| [`look-blackrock`](presets/look-blackrock/PRESET.md) | BlackRock: serif glow on reel devices |
| [`look-dimon`](presets/look-dimon/PRESET.md) | Jamie Dimon: motion-graphics documentary |
| [`look-pattinson`](presets/look-pattinson/PRESET.md) | Robert Pattinson: milky matte and paper |
| [`look-gta`](presets/look-gta/PRESET.md) | GTA 6: white glow type on gameplay |
| [`look-buffett`](presets/look-buffett/PRESET.md) | Warren Buffett: one style a caption |
| [`look-ashton`](presets/look-ashton/PRESET.md) | Ashton Kutcher: stepped type and difference moments |

## Applying a preset to a new edit

1. Read the preset's `PRESET.md` and look at its `frames.jpg`. The reference row is the target; ours shows how it was matched.
2. Find the moment in the new edit and the word times it needs. Word times come from force alignment of the new voiceover, as in the BlackRock edit's `tools/align.py`. A picture changes 2 frames before its word (`LEAD = 2/60 s`).
3. Copy `lib/` into the new project's `tools/` and change the inputs listed under "Inputs" in `PRESET.md`: the source clips, the person's cut-out, the words and their times. Keep the skill's own `lib/` as the BlackRock reference.
4. Run the steps (`recipe.py`, or the same functions from the copy). The pre-rendered clips go to `assets/clips/` and `assets/img/`, and the scene function writes `compositions/<scene>.html`.
5. Run `npm run check`, snapshot the moment (`npx hyperframes snapshot --at ...`), and put the frames next to `frames.jpg`. Show the user before rendering.

## The rules every preset follows (from the user's notes)

- 1920×1080 at 60 fps, with no sound effects.
- Motion is smooth and subtle. No zoom in and back out; one slow push at most. Nothing sits still after it lands; it keeps drifting.
- Glow on type is white only. The one exception is a preset's own colour, such as BUILT's red.
- Captions have no commas or full stops. Abbreviation dots like "U.S." stay.
- Type is mostly Instrument Serif, with the bold Helvetica (TeX Gyre Heros Bold) for some lines, and never both in one line.
- No footage repeats. No money backgrounds or overlays, except the user's own money graphic.
- Words land on their spoken onset. Cuts land on the base cut's real cut frames, so the previous shot never shows for 2 frames.
- Every preset is matched to its reference frame by frame before it is shown to the user.

## lib/: the code

`lib/` holds the BlackRock edit's own code (`blackrock-open/tools/`), trimmed to what these presets use and copied as it is, comments included. Each preset's `recipe.py` lists its steps.

- **`tools/trim.py`** made `lib/`. It follows every name from each preset's entry functions. Re-run it if the BlackRock code changes: `python3 -I tools/trim.py lib`.
- **`tools/verify.py <preset>`** runs a preset from `lib/` into a scratch project and compares every output with the BlackRock project's own file.
- **Checked 2026-11-28:** run from `lib/` with the BlackRock inputs, every preset rebuilt the film's own files exactly. Every clip was frame-identical, every image identical and every scene file identical.
- **Needs:** Python 3 with numpy, opencv-python(-headless) and pillow (`pip install numpy opencv-python-headless pillow`), plus ffmpeg.
- **Paths (environment variables):**
  - `PRESET_ROOT` is the HyperFrames project it writes to: `assets/clips`, `assets/img`, `assets/fonts`, `compositions`. The default is this repo's `blackrock-open`.
  - `PRESET_SRC` is the project's source media. The default is `blackrock-src`.
  - `PRESET_REPO` is the repo root, used for `dimon-src`.
- **Not in git:** the source media (`blackrock-src/`, `dimon-src/`) came from the user's Drive and isn't committed. A new edit brings its own media anyway. The files each preset read are listed in its `PRESET.md`.
- **Word times:** `lib/timing.py` and `lib/words/*.json` are the BlackRock voiceover's. Map the keys a preset uses (listed in its `PRESET.md`) to the new words.

## Adding a preset

Use the same layout: `presets/<name>/PRESET.md` and `preset.json`, plus `frames.jpg` and `recipe.py` where you have them. Add a row to a table above, then put it on the board as the cut-room skill describes (a demo clip, then `tools/preset_doc.py`).
