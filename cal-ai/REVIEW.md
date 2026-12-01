# Review: Seth Sternberg / Honor v2

## What changed from v1, and why
- **Faster:** the narrator's pauses are cut down to 0.10 s and Seth's lines to the script's words, so the film runs
  76.6 s instead of 95.0 s with nobody sped up (it also ends on the last line now). Over that, the picture changes on almost every phrase (see Pace).
- **Higher-BPM music:** "Power Pulse" (130 BPM) replaces "Origin". Its climax lands on "Today".
- **Sound effects like the references:** 72 of them, on cuts, photo cards, hits, glitch frames, counters and the year count.
- **The 0 → 100M chart** for "with 100 million users": Meebo users, 2005 → 2012, the line drawn on with the counter.
- **No shadows behind text** (the user's note on the v2 preview): the caption scrims and every dark text-shadow are
  gone. Captions on bright plates are now dark ink, or sit on a dark part of the frame.
- **The user's presets** where their moments match: name-mosaic, founder-squares, counter-roll, crisis-date-grid.
- **The user's notes on the first v2 render:** the harsh glitch noise on the square transitions out of Seth's clips is
  gone (also from the "app" strike), the camera clicks on the Meebo shots are gone, and the film ends on "Today, Honor
  is the largest in-home care network in the world": the closing quote card is cut. 72 sound effects remain.

## Creative calls
- **Dark ink on bright plates.** Without a shadow, white type does not read on the app screens, phone screens, the
  Honor sign, the stage screen or the light photo walls, so those captions are #141414 with no glow, the way the
  paper set pieces already were. Everywhere the plate is dark, the type stays warm white with its white glow.
- **Off-centre captions** where the centre of the frame is bright: "I'm just like jealous" on the shelves beside Seth,
  "They stayed" and "is the largest" on the stage's side wall, "into the homes of the people" on the table beside the
  photo, "going into real homes" on the wall above the two women.
- **No source moment twice.** Three clips sat on seconds the name mosaic already shows (the SV100 interview, the
  stage talk and the NFX talk), and one mosaic tile repeated the TechCrunch Disrupt photo: each moved to fresh
  seconds, and that tile is now Seth at Google I/O 2013 (theCUBE). A still that played twice and a second Honor logo
  (the logo build on white) were replaced: "They needed it to get out of bed" is now slippers on a wood floor and
  "in-home care network" a CarePro holding a client's hand (both from the SV100 interview's B-roll).
- **The COVID grid** is three columns, not the preset's 938 px left block, so the centred caption lands on the darker
  middle tile as the preset intends; the white light skips that tile so the caption never goes white-on-white. Its
  top-left tile is its own picture (a nurse helping a woman with a walker), not the year frame's, and the year digits
  and the "Then" / "COVID hit" captions no longer overlap.
- **Seth's 2015 slide** is trimmed to "Care Pro sick? / Old world: Sick caregivers sent into homes of our elderly.";
  its "New world" half is about the pre-COVID marketplace, not what the narration says.
- **"k^lling" / "k^ll"** are spelled the way the script wrote them; the audio is untouched.

## What was measured, what was only looked at
- `npx hyperframes check` in three ranges (0–27, 27–54, 54–80.8 s): ok, no errors. Warnings kept on purpose:
  - `nested_media_start_basis_ambiguous` (every scene's `data-start` is scene-local, as intended);
  - composition size and track density on the generated captions file;
  - `container_overflow` on pushed-in shots (they are scaled past the frame on purpose);
  - `contrast_aa_failure` once: Seth's thumb rises behind "a" in "by sending a personal" at 64.05 s (2.79:1 for a
    few frames).
- Looked at in stills: every caption group at the moment all its words are up (57 frames), every set piece, and
  every shot that changed.
- The render, `renders/seth-sternberg-v2.mp4` (not in git: the repo ignores `renders/`): 1920x1080, 30 fps, 76.6 s,
  71 MB, AAC stereo, 32 min on this machine's software GPU with 3 workers. Its mix measures −14.2 LUFS integrated,
  LRA 1.9 LU, true peak −2.5 dBFS; the music fades from −24 to −52 dB RMS over the last 0.6 s.
- Pace, measured with ffmpeg `scdet` (threshold 10) the same way on every file: 93 cuts, mean shot 0.81 s, median
  0.67 s (v1: 53 cuts, 1.76 s / 1.33 s; the user's Dimon reel: 0.57 s / 0.37 s; the Not Another CEO reel: 1.14 s / 0.88 s).
- Before this render, an earlier v2 render was reviewed frame by frame at every 1/3 s (243 frames). That review
  found the captions moved above, two shots that opened on their source's cross-dissolve, and one-word titles that
  left too early; all were fixed and checked again in stills before this render.

## Weakest moments and what I would change with more time
- The Andreessen pub clip is 640x360 and the theCUBE tile 640x360, so both are soft.
- The COVID stills are crops from a vertical reel (1080 px wide, upscaled).
- Dark captions over footage (the stage, the Honor sign) are clear but read more like print than the white-glow
  type around them; a darker grade on those shots would let them stay white without any shadow.
