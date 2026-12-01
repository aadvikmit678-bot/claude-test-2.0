# Seth Sternberg / Honor: spec (v2, the fast cut)

**GOAL:** the viewer ends on "that was a life worth living" understanding why a founder who already won (Meebo, sold
to Google) chose the hardest possible second company, nearly lost it twice, and stayed. It plays as a fast
documentary reel, not as a slideshow with subtitles.

**THE v2 BRIEF (the user's notes on v1):** a faster, more engrossing cut; higher-BPM music; cut the way the two
reference reels are cut; sound effects like theirs; for "100 million users", a chart of users growing from 0 to 100M.
Then, on a v2 preview: no black shadows behind text anywhere in the video. Then, on the first v2 render: no glitch
sound on the transitions out of Seth's clips, no click sounds on the Meebo shots, and end the video on "Today, Honor is
the largest in-home care network in the world" (no closing quote card).

**OUTPUT:** HyperFrames, 1920x1080 (16:9), 30 fps, 76.6 s (2298 frames), ending 0.7 s after "in the world". v1 ran
95.0 s; the extra speed comes from the tighter audio clock below, not from speeding anyone up.

## Pace
Cuts counted the same way on every file: ffmpeg `scdet` (threshold 10) on a 320 px copy. It counts hard cuts and
flash frames alike.

| Film | Length | Cuts | Mean shot | Median shot |
| --- | --- | --- | --- | --- |
| Reference 1, Not Another CEO (`DgKsS7oRsCD`, 9:16) | 59.1 s | 51 | 1.14 s | 0.88 s |
| Reference 2, the user's Dimon reel (`Dfr4A2KvsIj`, 16:9) | 83.6 s | 145 | 0.57 s | 0.37 s |
| v1 | 95.0 s | 53 | 1.76 s | 1.33 s |
| v2 | 76.6 s | 93 | 0.81 s | 0.67 s |

The target was reference 2's rhythm: a new picture on almost every phrase (0.4–1.2 s), held longer only where a
set piece has to be read (the chart, the rules page, the year frame, the slide).

## Audio clock (narrated: the voice is the clock)
Parakeet word times (`tools/data/`). `tools/clock.py` is the source of truth; run it to print every word in film time.
- The narrator's pauses longer than 0.14 s are cut down to 0.10 s, each cut inside the silence.
- Seth's lines are cut to the words of the script (its "…" marks where), at his own pauses.
- Pieces butt together with 0.06 s gaps (0.03 s between the pieces of one Seth line).

| Film time | Source | What is said |
| --- | --- | --- |
| 0.00–10.08 | VO 0.00–10.48 (4 pieces) | "Marc Andreessen backed his first company … We're not even raising money yet." |
| 10.14–11.78 | `seth_1` 4.16–5.80 | "No, no, no, we are doing your Series A." |
| 11.84–19.93 | VO 10.72–19.16 (4 pieces) | "This is Seth Sternberg … walked out 18 months later." |
| 19.99–22.47 | `seth_2` 0.04–2.52 | "By the time I was at kind of 18 months at Google" |
| 22.50–24.80 | `seth_3` 4.26–6.56 | "I'm just like jealous." |
| 24.83–26.75 | `seth_2` 3.18–5.10 | "I just have to get back on the playing field." |
| 26.81–51.34 | VO 19.25–44.73 (11 pieces) | "So when he picked company number two … they nearly quit." |
| 51.40–53.16 | `seth_4` 0.00–1.76 | "We actually thought we might have to shut the company down." |
| 53.22–60.13 | VO 44.84–51.95 (3 pieces) | "They stayed. Then COVID hit … most likely to die from it." |
| 60.19–62.51 | `seth_5` 0.40–2.72 | "Oh my God, are we potentially k^lling people?" |
| 62.54–66.00 | `seth_5` 4.46–7.92 | "You could k^ll someone … you will k^ll them if you don't." |
| 66.06–75.93 | VO 52.05–62.20 (5 pieces) | "85% of their customers … the largest in-home care network in the world." |
| 75.93–76.60 | no voice | "in the world" holds on Seth on stage; the music fades out over the last 0.6 s. |

## Music and sound (both from the user's Epidemic Sound account)
- **Music:** "Power Pulse" by Christoffer Moe Ditlevsen, 130 BPM (the references run at about 101–104 BPM; v1's bed was
  slower). It enters at track 6.9 s, so the track's climax (its section starting at 78.9 s) lands on "Today" (72.0 s).
  Volume 0.2 throughout, 0.6 s fade out at the end.
- **72 sound effects**, the way the references use them: a whoosh or swish on most cuts, camera shutters on the photo
  cards (not on the Meebo screens: the user's note), booms on the hits ("Series A", the name, "COVID hit", "die",
  "Honor"), static bursts on the glitch frames (no harsh glitch noise: the user's note), a typewriter under the typed rules, a relay counter under the 100M and 85% rollers, a fast clock under the
  year count and a reverse riser into "Honor". Each is placed so its peak lands one frame after its cut
  (`SFX_PEAK` in `tools/build.py`). The user's preset notes say "no sound effects"; this film has them because the
  user asked for them here.

## Set pieces
- **The users chart** (the user's ask): "Meebo users", 2005 → 2012, the line drawn on and a counter rolling
  0 → 100,000,000 as "with 100 million users" is said. 100M is the script's figure and 2005–2012 are Meebo's
  launch and its sale to Google; the curve between them is illustrative, not data.
- **The user's edit presets** (`.claude/skills/edit-presets`), at 30 fps:
  - `name-mosaic` on "This is Seth Sternberg": a centre tile (the SV100 interview) and six side tiles of Seth, each
    from a different source (among them TechCrunch, theCUBE at Google I/O 2013, NFX Guild and the stage talk), each
    white for its first 2 frames, then the frame washes white as the name lands.
  - `founder-squares` out of Seth's lines into the next shot (4 times).
  - `counter-roll` for "18 months" and "85%".
  - `crisis-date-grid` for "Then COVID hit": the year frame (curved white frame, years counting 2023 → 2020) on "Then",
    then the grid on "hit" (a nurse, the green LED "2020", a vaccination, a walker) with a white light jumping tile to
    tile. The grid is three columns so the centred caption sits on the darker middle tile, as in the preset.
- **Seth's own 2015 slide** for "the whole business was sending a person into the homes": "Care Pro sick? / Old world:
  Sick caregivers sent into homes of our elderly.", highlighted on "sending".

## LOOK
- **Ground:** the footage. Paper set pieces (Meebo, the chart, the rules) use `assets/img/paper.jpg` (#F3F1EC → #D5D1C8).
- **Ink:** warm white #FBF8EC with a white glow; #141414, with no glow, on paper, on the slide and on any bright plate
  (the app screens, phone screens, the Honor sign, the stage screen, light photo walls). **Accent:** Honor yellow
  #F5B81C (highlighters, the chart's last dot); Meebo blue #19A7DA for the users line.
- **No shadows behind text** (the user's note): no scrim plates and no dark text-shadow. A caption that would sit on a
  bright part of a shot goes dark, or moves (`pos`, `cx`) onto a dark part of it: Seth's shirt, the shelves, the
  table, the desks. Photo cards are smaller where their caption sits on the black below them. The Bay Area card sits
  on a tight, blurred, darker framing of the office.
- **Type:** TeX Gyre Heros Bold 58 px (52 px in quotes) for the running words; Instrument Serif 150 px (104 px in
  quotes) for key words; Instrument Serif 200–300 px for hero words; Instrument Serif Italic 110 px for the
  narrator's quoted line; IBM Plex Mono 52 px for the typed rules. Never serif and
  sans in one line; no commas or full stops in captions.
- **Grade:** contrast +0.16, highlights −0.16, saturation −0.2, warm +0.05, vignette 0.34, grain 0.07, scanlines 0.08,
  chromatic aberration 0.03 (copied from `jpm-dimon/compositions/s01.html`); B&W, dimmed and blurred variants under
  big type; a digital glitch on "broken"; a lighter "card" grade on screens, photos and slides.

## MOTION
- Hard cuts landing 2 frames before the spoken word. One slow push per shot (≈1.0 → 1.06, linear) or hard
  punch-ins (one-frame sets, then a slow drift) on Seth and on long shots.
- Negative frames (white in difference blend) at the start of Seth's lines and on the year frame.
- Cards land from 1.3× to 1× in 0.2 s, expo.out. White flash frames on "Series A", the name, "COVID hit" and "Honor".
- Every word stays up at least 0.3 s after it lands, then the line leaves in the order it came.

## BANNED
- Black shadows, scrims or dark plates behind text.
- Pop, bounce or slide-up text; slides or tilts between shots.
- Burned-in subtitles, channel bugs and lower thirds from the sources (cropped out: SV100, NFX Guild, theCUBE,
  the Not Another CEO captions and logo).
- Text over a speaker's face.
- A source moment shown twice. Clips cut from the same source sit on different seconds of it, and none repeats a
  moment the name mosaic already shows.

## QA frames
1.2, 1.75, 5.6, 15.5, 17.6, 29.0, 33.0, 35.2, 36.3, 41.6, 42.6, 44.6, 49.5, 51.8, 52.7, 53.5, 54.05, 54.4, 54.75, 55.2,
55.6, 56.6, 57.9, 59.7, 63.0, 66.9, 69.6, 70.7, 71.6, 72.2, 72.8, 74.6, 75.6, 76.5.
