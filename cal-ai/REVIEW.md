# Review: Seth Sternberg / Honor v7

## What changed from v6 to v7, and why
v7 answers the user's note on v6: "remove the weird music shift at the end keep it normal".
- **What the shift was:** the music was 26–29 dB down (400 ms RMS of the music alone) under the last words, from
  "Today" to "world.". The moment the voice ended, v6's lane lifted it 10 dB (0.09 → 0.30 over 75.05–75.45 s), so
  it jumped to −18 to −21 dB within half a second, held through the track's next downbeat (76.83 s) and its swell,
  then faded out over the last 0.73 s. The track itself has no change there: from its re-entry on "Today" (track
  83.42 s) to past 96 s it stays at one level (RMS −9 to −14 dB per quarter second) and in one key, F major (the Bb
  to F chord change at track 87.0 s is the song's own progression, under "in the world", as in v5). So the shift
  was the level automation.
- **v7:** no lift. After "world." (75.01 s) the music holds the level it has under the last words, then fades out
  over the last 2.2 s (75.53 → 77.73 s) on a curve whose loudness falls at an even rate, to silence on the last
  frame. The downbeat at 76.83 s now passes 13 dB down, inside the fade, so nothing new starts at the end.
- **Unchanged:** the picture (every composition file is byte-identical to v6), the length (77.7 s), the voice,
  the 23 sound effects, and the music everywhere before 75.53 s.

### What was measured for v7
- The music alone, simulated from `index.html` (400 ms RMS, every 0.2 s): under "in the world" −26 to −28 dB, then
  −30, −30, −28 and −29 dB from 75.0 to 75.6 s (v6: −29, −23, −19, −19), then the fade: −33, −33, −34, −36, −41,
  −43, −44, −48, −54 and −64 dB at 77.6 s. The largest rise in any 0.2 s over the last 6 s is now 1.8 dB, the
  track's own movement under the voice (v6: +5.9 dB at 75.2 s, the first step of its 10 dB lift).
- `npx hyperframes check --range 54,77.733`: ok, no errors, the same warnings as v6, audio ok.
- The v7 render, `renders/seth-sternberg-v7.mp4` (not in git): 1920x1080, 30 fps, 77.7 s (2332 frames), 92.9 MB,
  AAC stereo, 10.1 min. −14.4 LUFS integrated, LRA 2.0 LU, true peak −2.7 dBFS. 100 cuts, mean shot 0.77 s, median
  0.63 s. No black frames, no frozen picture.
- Against the v6 render: the decoded sound is bit-identical up to 75.0 s. Of the 2332 frames, 2282 are
  pixel-identical and the other 50 (54.0–54.6 s) differ by renderer decode noise only (PSNR 51 dB or better,
  invisible).
- The ending in the render (400 ms momentary): v6 went −24.4 LUFS on "world." to −18.2, −16.3 and −17.1 at 75.4,
  75.6 and 75.8 s (the lift). v7 goes −24.4, −28.2, −26.8, −26.4 and −28.5 from 75.0 to 75.8 s (the music at its
  bed level), then fades: −30.8, −31.4, −32.4, −36.1, −40.6, −42.8, −44.3, −49.6 and −55.7 at 77.6 s. The last
  0.1 s peaks at −63 dBFS, so the film ends in silence, with no click.

## What changed from v5 to v6, and why
v6 answers the user's notes on v5 ("remove the riser … the last frame instead of half screen use the full visual of
the b roll and put the text in the center in big bold letters") and the team's 16 Frame.io comments on v4.1
(https://f.io/L7Q_2Mqf).
- **"Remove the riser":** both risers are gone (`riser.mp3`, `riser_air.mp3`; 25 effects → 23). With nothing to
  build to, v5's stop in the breath before the downbeat would have cut the music off mid-phrase, so the film now runs
  on through that downbeat (76.83 s) to the peak of the swell after it (77.00 s), and the music fades to silence over
  the last 0.73 s. The film is 77.7 s (v5: 76.8 s), and the end card holds 2.7 s after "world." (75.01 s).
- **The end card, "the full visual of the b roll … the text in the center in big bold letters"** (and the team's
  #16, "can make it better"): the panel and the dark ground are gone. The three shots fill the frame: Seth on stage
  (72.14 s), a CarePro's hands (73.50 s), Seth smiling on the red stage (74.14 s to the end), each on a slow push and
  graded down (`dark`, `dim`) so white type reads on them. The line is one centred block, all in TeX Gyre Heros Bold
  at 144 px, "is the largest / in-home care network / in the world" (v5: a left-aligned stack, sans 64 px with
  "largest" and "world" in serif). Its centre sits at y 572 so its top clears Seth's chin in both stage shots. Its
  words still land as they are said.
- **The team's comments on v4.1**, by their Frame.io numbers:

  | # | At | The note | v6 |
  | --- | --- | --- | --- |
  | 2 | 2.3 s | would be better centered | "So when he" centred (sans 88 px) |
  | 3 | 3.5 s | room on the left of Seth's footage so the text does not overlap his face | the breakfast shot reframed (`sf3_right`): Seth moved to the right of a full 16:9 frame, his wall carried out to the left edge; the punch-in on "advice" grows from his face, so the caption at the left stays clear |
  | 4 | 6.4 s | text should be centered in the frame | "Andreessen / told him they were" and "doing his" centred (88 px) |
  | 5 | 9.9 s | add quotes | “We're not even raising money yet” |
  | 6 | 14.2 s | text on the left side of the frame, it has a lot of empty space | "He'd built a / chat app" at the bottom left, bigger (sans 88, serif 180 px) |
  | 7 | 17.2 s | right aligned, a lot of empty space; make the text bigger | "sold it to / Google" right-aligned at the bottom right, bigger (sans 100, serif 196 px) |
  | 1 | 26.9 s | centered and with increased size | "So when / he picked" centred and bigger (110 px), over a wider moment of the same stage take (`rb_wide3`, 4.8 s earlier) where Seth stands at the left, so the line sits beside him |
  | 9 | 30.8 s | text in the centre of frame | "You had to / know you were" centred as a block in the left half (centre x 500): the middle of this shot is Seth's face |
  | 8 | 34.9 s | text in the centre of frame | "And it had to be a" centred (88 px) |
  | 10 | 42.2 s | the entire line centered and in one line | "So they didn't build an app" on one line, centred (92 px); the phone shot under it graded down (`dim`) |
  | 11 | 45.8 s | the text in one line and in the centre | "with real caregivers" and "going into real homes" each on one line, centred (92 px); the second a little lower (y 650), clear of the two faces |
  | 12 | 52.2 s | use the empty space at the top left; do not overlap Seth's face | "We actually thought / we might have to / shut the / company / down" at the top left, bigger (sans 84, serif 180 px), still word by word |
  | 13 | 53.0 s | in center of frame | "They / stayed" centred (88 px) |
  | 14 | 56.3 s | in center of frame | "whole business / was sending a person" centred (88 px) |
  | 15 | 67.0 s | use the empty space on the left | "of their / customers" at the top left, bigger (sans 96, serif 220 px) |
  | 16 | 74.8 s | can make it better | the end card above |

- **Unchanged:** the cut, the voice, the music up to 75.45 s and the other 23 sound effects are v5's.

### What was measured for v6
- `npx hyperframes check` in three ranges (0–27, 27–54, 54–77.7 s): ok, no errors, and no warning v4 did not
  have: `contrast_aa_failure` once on "No" as it blurs in over the white wall (10.1 s), `container_overflow` on the
  pushed-in office shots (43.9 s), and the lint and runtime warnings listed under v4 below. No contrast warning on
  any moved caption or on the end card.
- Snapshots at every note's moment (the v6 list in `SPEC.md`), looked at for faces under type. Three placements
  were moved again after the first look: "chat app" from the middle left to the bottom left, "going into real
  homes" lower, and "sold it to / Google" a size smaller so it sits under the backdrop's "University of
  Pennsylvania" line instead of on it. "So when he picked" moved to the wider stage moment because, centred over the
  old shot, it covered Seth.
- The v6 render, `renders/seth-sternberg-v6.mp4` (not in git): 1920x1080, 30 fps, 77.7 s (2332 frames), 92.9 MB,
  AAC stereo, 10.1 min on this machine's software GPU with 3 workers. −14.5 LUFS integrated, LRA 2.0 LU, true peak
  −2.7 dBFS. 100 cuts, mean shot 0.77 s, median 0.63 s. No black frames, no frozen picture.
- The ending in the render (400 ms momentary): −24 LUFS in the breath after "world.", then the music alone at −16
  to −18 through the downbeat (76.83 s) and the swell (77.0 s), 1–3 dB under the speech median (−14.7), then −21 at
  77.4 s and −25 at 77.6 s as it fades. The last 0.1 s peaks at −28.8 dBFS: the film ends in the fade, with no
  riser and no click. Frames pulled from the render at 72.7, 73.9, 75.5, 77.0 and 77.7 s show the full-frame end
  card with the type below the faces.
v5 answers the user's three notes on v4.1: "add SFX to this video", "the BGM changes from one point to another point
at 1:12: play the BGM normally", and "add a riser at the end".
- **"At 1:12 play the BGM normally":** v4 cut the track at 72.71 s (1:12), jumping from 84.91 s to 97.42 s in it so
  the track's final hit landed after the last word. That jump is gone: one `<audio>` clip plays the track from 12.2 s
  to 89.0 s without a cut. Its biggest re-entry still lands on "Today" (71.22 s).
- **"Add a riser at the end":** with the track uncut, its ending falls after the film, so the film ends on a build.
  Two of the team's risers (cinematic_riser and riser_layered, from the Drive "SFX" folder like the other team sounds)
  start at 74.33 and 74.70 s, are heard from just after "world." (75.01 s), and peak on the last frame. As the voice
  ends, the lane brings the music up 10 dB under them. The film stops at 76.80 s, inside the track's 0.1 s breath
  before its next downbeat (89.03 s in the track), so the last thing heard is the risers at their peak, not a chord
  cut in half. v4's end flash went with the final hit. The film is 76.8 s (v4.1: 76.9 s).
- **"Add SFX":** nine sounds, each a literal sound for what is on screen or being said, set under the voice:
  - 3.13 s, "breakfast": a cup set down on its saucer;
  - 43.08–44.60 s, the office ("an actual home care agency"): a desk phone ringing, high-passed so the office's walla
    under it does not muddy the voice;
  - 44.55 s, the Golden Gate Bridge: one foghorn blast, tuned 25 cents down so it sits on the music's F, its tail
    under the caregivers;
  - 46.68 s, "going into real homes": a front door, its latch on the house cut and its swing into the hug;
  - 54.66–56.34 s, the masked crowds in London, Hong Kong and Nara: a busy city street;
  - 58.29–60.09 s, the ambulance: a distant siren that fades in to the cut and away under "Oh my God";
  - 69.44 s, the feet shot: a bed creak as it cuts in, and a footstep on "out of bed";
  - 74.33 and 74.70 s: the two risers.
- **Left out on purpose:** anything the team has already turned down. No transition sounds, pens, papers, pops or
  clicks (the Meebo screens stay silent), and nothing on "Series A" or "broken". The siren is not a hit on "die":
  it is a pre-lap that starts in "most likely" and is full only as the picture cuts to the ambulance. Typing on the
  phone (68.3 s) was tried and dropped: the voice masks it unless it sits only about 10 dB under, and it is a click
  sound. Also not used: taps on the stars screen, a door on "walked out", applause under the stage.

### What was measured for v5
- `npx hyperframes check --range 66,76.8` (the only picture change is at the end): ok, no errors, the same warnings
  as v4 (below). Snapshots at 74.6, 75.5, 76.2 and 76.77 s: the end card holds to the last frame, with no flash.
- Each new effect against the voice (K-weighted, the voice's 3 s short-term around it) and in its own frequency band
  against everything else playing:

  | Effect | Loudest 400 ms vs the voice | Where it clears the mix |
  | --- | --- | --- |
  | cup | −12 dB | +17 dB at 4 kHz (the clink) |
  | phone ring | −10 dB | +5 dB at 3.2 kHz |
  | foghorn | −15 dB | +8 dB at 1 kHz |
  | door | −12 dB | +18 dB at 100 Hz (the swing) |
  | street | −15 dB | +4 dB at 2.5 kHz, in moments |
  | siren | −16 dB | +16 dB at 800 Hz |
  | bed | −15 dB | +24 dB at 126 Hz (the creak) |

- The music, uncut, sits 7.8–22.1 dB under the voice in 3 s short-term loudness (median 12.4), 9–15 dB in 86% of
  the film; the closest is "in the world", said softer, where the lane already gives it 1.7 dB.
- The ending in the simulated mix (400 ms momentary): −20 LUFS on "in the world", −26 in the breath after "world.",
  then −16.5, −15.5 and −14.3 at 75.6, 76.2 and 76.6 s, about the level of the voice's own words. The last 5 ms
  peak at −13.7 dBFS; the music has a 20 ms fade and each riser a 5 ms fade at its end, so the stop has no click.
- The v5 render, `renders/seth-sternberg-v5.mp4` (not in git): 1920x1080, 30 fps, 76.8 s (2304 frames), 94.2 MB,
  AAC stereo, 10.4 min on this machine's software GPU with 3 workers. −14.4 LUFS integrated, LRA 2.0 LU, true peak
  −2.7 dBFS. 100 cuts, mean shot 0.76 s, median 0.63 s (as v4.1). No black frames, no frozen picture. Frames pulled
  from it at 72.7, 75.5 and 76.5 s and its last frame: the end card, and no flash where v4's final hit was.
- The render's sound against the simulated stems (no lag): every new effect is in it at its set level (its gain in
  its own window 0.94–1.01, correlation 0.71–0.99), and the music runs straight through v4's old cut point (from
  72.7 s to the end it matches the uncut music stem: correlation 0.97–0.99, level within 0.4 dB). The renderer lifts
  the voice 2.4 dB (×1.31) and leaves the effects and the music at their set levels, so in the render each new
  effect sits about 2.5 dB further under the voice than the table above: the cup −14.6, the phone ring −12.6, the
  foghorn −17.6, the door −14.4, the street −17.1, the siren −18.4 and the bed −17.4 dB. They still clear the mix in
  their bands; the ring by about 2.6 dB and the street by about 1.6 dB in moments are the faintest.
- The ending in the render peaks at −14.5 LUFS momentary (76.4–76.6 s), against a speech median of −14.7: the risers
  land at the voice's own level, as planned.

## What changed from v3.2 to v4, and why
v4 answers the user's notes on the v3.2 render. Their times are v3.2's (the narrator at 115%); at normal speed the
same moments sit later, so each note below gives both.
- **"Push the voiceover speed back to normal":** the narrator plays `vo.wav` (v3.2: `vo_fast.wav` at 115%). Every
  cut, caption and effect is placed from word times (`tools/clock.py`), so the whole film moved with it: 68.6 s →
  76.9 s. Two cuts needed more picture: the faces grid is remade at 1.2 s, and every clip still fits its file
  (the tightest by 7 ms).
- **"7 seconds: why's his face so zoomed in"** (now 7.85 s, "He said"): that shot was a 1080x608 crop of a vertical
  Not Another CEO reel, enlarged 1.8x, so it was a tight, soft close-up. It is now one take from the Techonomy
  interview (the source's whole 1280x720 frame, uncropped, 221.55 s in): Seth talking, Sandy Jen beside him, under
  all of "He said, 'We're not even raising money yet'", pushing 1.0 → 1.06 (v4.1; v4 cut it after 0.42 s, see below).
- **"10 seconds: the camera click where we introduce Seth"** (now 12.0 s): the team's `camera_shutter.wav`. Its first
  click lands on the white flash as "Seth" is said, in the pause before the word, and its second as the word starts,
  so the flash reads as a camera's.
- **"25 seconds: remove that paper unfold SFX"** (now 27.2 s): gone; it was the only paper sound.
- **"At the mom frame, a digital camera click"** (now 37.6 s): "Communications, Camera, Digital, Take Picture,
  Shutter 02" (Epidemic Sound), its first 0.5 s, on her first and brightest white flicker. It lands on "mom", whose
  energy is low in pitch, so the click stands 13 dB clear of the voice and music above 2 kHz.
- **"35 seconds: remove the bubble SFX, a flight taking off very low"** (now 39.0 s, the globe): both pops on the
  pins are gone. Under the line from San Francisco to Connecticut, a jet climbing out ("Aircraft, Jet, Boeing 737,
  Take Off", Epidemic Sound): 2 s of the climb, faded in and out, at 0.25, about 19 dB under the voice.
- **"41 seconds: remove bubble SFX, show the Bay Area's globally known landmarks"** (now 44.6 s): the zoom into the map
  and its pop are gone. "in the Bay Area" plays over the Golden Gate Bridge, Alcatraz and the Transamerica Pyramid
  (Pexels stock, 0.36 + 0.30 + 0.30 s), with "Bay Area" blooming in over them.
- **"50 seconds: footage of people wearing masks during COVID, walking around the world"** (now 54.7 s, in place of
  Seth's 2015 slide): London's Oxford Street at night, a crossing in Hong Kong and a crowded street in Nara (Pexels
  stock; masks on many faces), cut on "was" and "a", in black and white like the rest of the COVID beat.
- **"End it at a high point through the BGM":** the music now ends on the track's own final hit instead of a fade
  in the middle of its loudest section. It enters 12.2 s into the track so its biggest re-entry lands on "Today"
  (71.22 s). At 72.71 s it cuts, on a downbeat, to the same beat 12.5 s later in the track (a 10 ms crossfade between
  two `<audio>` clips), so the track's final hit lands at 75.50 s, 0.49 s after "world." ends. As the voice ends the
  music swells 12 dB into the hit, to about 2 dB under the voice's level, and rings out for 1.4 s.

## What the review of the v4 render found (fixed in v4.1)
The v4 render was checked at 2 frames a second (154 frames, every one looked at), and its sound against the
simulated stems. One thing was wrong:
- **A jump cut, and a fourth repeat of one framing, at 7.85 s.** v4's new two-shot (0.42 s, under "He said") cut
  straight into v3.2's two-shot of the same pair from the same interview (under "We're not even raising money yet"),
  so that interview's two-shot appeared four times in the first 10 s, and the second shot showed Sandy talking while
  Seth's own line was quoted. v4.1 plays one 2.15 s take of Seth talking under the whole line: the interview's
  two-shot is back to three times in the first 10 s, as in v3.2.
- Kept on purpose: the 1-frame white flashes (the opening, "Series A", "then", "COVID hit", the final hit, "Today",
  "Honor"), the white frames of the founder-squares and crisis-grid presets, and the 1-frame cascade as a caption
  line leaves word by word (at 38.0 s "own" and "mom" are the last two up).

## What changed from v3.1 to v3.2, and why
v3.2 answers the team's 10 comments on the v3 render (https://f.io/HfN3InZr), nine of them about sound, and the
user's two notes: "remove all the transition SFX used in the video", and their own track as the music.
- **No transition sounds** (the user's note): every whoosh, swing and swoosh, the camera flashes and shutters, the
  riser into "Today", the glitch hit and the sub drops are gone. 96 effects → 17.
- **Each comment matched to the sound it meant.** The comments sit on the v3 render, whose timing v3.1 kept. At each
  comment's time I measured every placed effect over the 1.3 s before it (100 ms RMS of each file as placed) and took
  the ones sounding there:
  - #1 (6.7 s, "here and at the transition to the next frame"): the impact and flash on "Series A", and the swing
    into "He said".
  - #2 (11.1 s): the cinematic hit on "Seth" (−13 dB; the shutters before it were −27 dB).
  - #4–#7 (25.7, 28.4, 30.6, 32.6 s, "scribbling"): the pen, at each visit to the rules page.
  - #8 (44.3 s, "weird"): the glitch hit and the low hit on "broken".
  - #9 (45.4 s): the sub drop after "broken" (−14 dB and still rising at that moment).
  - #10 (53.0 s, "weird SFX at die"): the hit and the sub drop on "die".
- **A cash register on "Google"** (#3): "Cash Register, Kaching, Money" from the user's Epidemic Sound account (the
  team's library has none). The drawer opens under "it to" and the bell lands on "Google", about 5 dB under the voice.
- **An ambulance on "die"** (#10): a Higgsfield image (GPT Image 2.6, prompt in `README.md`) of an ambulance outside a
  house at night, its rear doors open and its red lights on the wet street. "most likely to" stays on the paper
  ground; on "die" the picture cuts to the ambulance under the lockup, pushing 1.03 → 1.08 until Seth's line.
- **The music** (the user's track, "Every Living Breathing Moment"): it drops out and comes back in four times, and
  it enters so the last and biggest re-entry lands on "Today". Its dips fall under "They stayed. Then COVID hit",
  under Seth's "are we potentially k\*lling people" and under "to get out of bed". It opens sparse, so a volume lane
  lifts the first 14.5 s and eases it under "die" and Seth's line.
- **Kept, not flagged:** the hits on "second", "jealous", "Millions", "COVID hit", "k\*lling", "Today" and "Honor",
  the impact on the opening frame, the counters' ticks, the clock, the paper and the map pins' pops.

## What changed from v2 to v3, and why
v3 answers the team's 51 Frame.io comments on v2 (https://f.io/omey7089) with the user's four answers (asterisk
censoring, the narrator at 115%, Higgsfield for AI images, keep the chart's colour). Comment numbers are the team's.
- **No photo cards** (#14 #22 #38 #49): every polaroid and paper card is gone. Young Seth at Meebo, Seth at the mic,
  three caregivers, the house, the hug and the phone are video (#34 #36 #6 #37). The mom and gran shots stay (#25 #40).
- **Type** (#20 #45 #2 #5 #17 #44 #26 #27 #51 #18 #19): every caption warm white with the soft glow, never dark;
  sans 76 px and serif 172 px (v2: 58 / 150); lines set tight; stacks aligned to one edge; no quote marks, and the
  layout changes with the beat (bottom-left stacks on Seth, a big word for "jealous", "broken" and "k\*lling", karaoke
  on "shut the company down" and "k\*ll them if you don't", centred lockups for "die" and the end card).
- **The hook** (#11 #12 #13): a box tracked to Marc Andreessen's head frame by frame, one name tag, a fast-then-slow push.
- **Set pieces:** the chart restyled (#50), the rules page written by hand (#21 #24), the faces grid through a
  fisheye (#23), the globe (#29–#33), the mom's flicker (#28), colour → glitch → black and white (#38), textured
  grounds for "die" and every type beat (#41 #8), the Honor sign as video with the logo centred (#46), the end card
  lockup (#9 #10), "18 months later" as one lockup (#1 #16), "actual" in italic (#3).
- **Sound:** the team's SFX library replaces the Epidemic effects (#39): 96 placed.
- **Pace** (#48): the narrator at 115% with tighter gaps; the film is 68.6 s (v2: 76.6 s).
- **Censoring** (#42 #43): k\*ll, k\*lling.

## What the review of the v3 render found (fixed in v3.1)
The v3 render was checked at 3 frames a second (206 frames, every one looked at), plus every frame's brightness for
stray white or black frames. Three things were wrong; each fix was checked in a short render of its own seconds.
- **A shot played twice.** The hug (mother and daughter) was on "lives better" (29.2 s) and again on "going into
  real homes" (42.7 s), from the same second of its source. The first is gone: the rules page now holds through
  "better", and the line finishes writing as it is said instead of just before.
- **Two karaoke lines came up early.** The dim "shut the company down" line appeared 0.1 s before "they nearly quit"
  had left, so for 2 frames it read "quit the company down" (45.43 s); the same happened under "into their home"
  (57.8 s). A karaoke line now shows only once the line before it has gone.
- **The Honor sign cut off the top of the "h".** It is reframed (scale 1.14 → 1.16) so the whole word is in frame
  and centred to within about 40 px; centring it exactly would bring the wall's dark edge into the top right corner.
- Kept on purpose: the 1-frame white flashes (the opening, "Series A", "then", "COVID hit", "Today", "Honor") and
  the white frames of the founder-squares and crisis-grid presets.

## Creative calls
- **The click on "Seth"** sits on the white flash, the moment he is named. It could instead sit on the cut into the
  name mosaic (11.6 s, on "This"), where his faces first appear; one line in `tools/build.py`.
- **The landmarks** are the three a viewer anywhere knows as San Francisco. A cable car or the Painted Ladies were the
  alternatives; the two Pexels cable-car clips I found had no downloadable file, and three shots already fill the
  0.96 s.
- **The COVID cities** are in Europe and Asia; a US street in masks would be the swap if the team wants Honor's home
  market in the montage.
- **The swell is a level move on the track itself:** no stinger or second piece of music is added. The last 4.2 s
  are the track's own final bars, hit and ring, reached by one cut on the beat; only the level rises.
- **The cash register is a "ka-ching"**, drawer then bell, rather than a bell alone, so it reads as money rather than
  a doorbell. A plain bell ("Cash Register, Vintage Bell, Solo", Epidemic Sound) is the quieter alternative.
- **The ambulance cuts in on "die"** (0.69 s on screen) rather than sitting under the whole lockup, so the picture
  lands with the word. The first of two generations was chosen: the second put the headlights right beside "die".
- **The music's level follows v3's balance**, not a fixed number. Mixed as placed, Power Pulse sat 7.5–18 dB (mean
  12.4) under the voice. The new track at one gain would have sat 19–27 dB under it for the first 16 s and 6.6 dB
  under it at "die", hence the lane.
- **The andre close-up** (#15 said it repeats, use it as a last resort): it now plays once in colour as the hook and
  once in black and white on "Andreessen told him", from different seconds.
- **Dark grades instead of dark text.** Bright shots under white type are graded down (`dim`, `dark`), never covered.
  The wide Google I/O shot put "Google" on a white table, so it is cut: "Google" lands on the Google backdrop instead.
- **Seth's punch-ins** are centred on his face and move it right, so the captions at the left never cover him; on
  "jealous" (where he leans left) the caption moves to the right instead.
- **The globe** starts on the whole sphere and pushes in to the US, so it reads as a globe before the line is drawn.
- **The rules page** is one generated page, filmed five times: the page keeps what was written while the camera was away.
- **The faces** are generated people (stated in `README.md`), not Honor's clients.

## What was measured for v4, what was only looked at
- `npx hyperframes check` in three ranges (0–27, 27–54, 54–76.9 s), on v4 (0–27 again on v4.1): ok, no errors.
  Warnings kept on purpose:
  - `nested_media_start_basis_ambiguous` (every scene's `data-start` is scene-local, as intended);
  - composition size, track density and overlay count on the generated captions and rules-page files;
  - `container_overflow` on pushed-in shots (scaled past the frame on purpose; at 43.9 s, two in the office);
  - `contrast_aa_failure` once, a few frames long: "No" as it blurs in over the white wall of Seth's room (10.1 s).
- Looked at in stills: every moment v4 changed (the QA frames in `SPEC.md`), then the whole v4 render at 2 frames a
  second, then the v4.1 fix (7.9, 8.6, 9.3, 9.9 s).
- Every clip fits its file: media start + duration ≤ the file's length for all 55 video clips (the tightest by 7 ms).
- The mix before rendering: each stem (voice, music, effects) mixed as the composition places it. The music sits
  8.4–22.1 dB (median 12.4) under the voice in 3 s short-term loudness, 9–15 dB in 86% of the film; the cut in the
  music (72.71 s) shows no step in the waveform. The two clicks stand 9–19 dB clear of the voice and music above
  2 kHz; the jet sits about 19 dB under the voice.
- The render against that simulation: the renderer's loudness normalisation lifted the voice by 3.0 dB and left the
  music at its set level (every music-only window matches the simulation to 0.1 dB), and its limiter takes about
  3.5 dB off "Today", the loudest moment. So in the render the music sits about 3 dB further under the voice than
  above. The ending plays as designed: the final hit reaches −16.7 LUFS (400 ms momentary) against a speech median of
  −14.8, then rings out; the last 1.7 s match the simulated music (correlation 0.998, level within 0.1 dB).
- The v4 render, `renders/seth-sternberg-v4.mp4` (not in git: the repo ignores `renders/`): 1920x1080, 30 fps,
  76.9 s, 94.8 MB, AAC stereo, 10.7 min on this machine's software GPU with 3 workers. Its mix measures
  −14.4 LUFS integrated, LRA 2.0 LU, true peak −2.7 dBFS.
- The v4.1 render, `renders/seth-sternberg-v4.1.mp4`: 1920x1080, 30 fps, 76.9 s, 94.5 MB, AAC stereo, 9.9 min.
  −14.4 LUFS integrated, LRA 2.0 LU, true peak −2.7 dBFS (its sound is v4's).
- Pace, measured with ffmpeg `scdet` (threshold 10) the same way on every file: v4.1 has 100 cuts, mean shot
  0.76 s, median 0.63 s (v4: 101 cuts, 0.75 s / 0.63 s; v3.2: 95 cuts, 0.71 s / 0.60 s; v2: 93 cuts, 0.81 s /
  0.67 s; the user's Dimon reel: 0.57 s / 0.37 s; the Not Another CEO reel: 1.14 s / 0.88 s).
- No black frames (`blackdetect`, 0.06 s) and no frozen picture (`freezedetect`, 0.6 s), in v4 or v4.1.

## Weakest moments and what I would change with more time
- v7's ending is quiet on purpose: once the voice ends, the music stays at its bed level (about 12 dB under the
  voice) and fades out, as the user asked ("keep it normal"). If the team wants more music under the end card, the
  fade can start later or be longer (`MUSIC_FADE` in `tools/build.py`); a lift like v6's is what read as a shift.
- The end card's first shot, Seth on stage, has the stage's "HOME CARE INNOVATION FORUM" lettering behind the type.
  It is graded `dark` and the contrast check passes, but it is the busiest ground under any line in the film; the
  red stage that follows is calmer.
- A few lines sit close to a face, by the shots' framing: "Andreessen" just under Marc's chin (6.4 s), and "with real
  caregivers" over the caregiver montage (45.8 s), where two of its shots briefly put a cheek and a forehead under
  the line (0.29 s for the longer).
- The street under the masked crowds is the quietest of v5's sounds: it clears the mix only in moments, so on a
  phone speaker it may not be heard. Any one of the nine can go, or come up, with one line in `tools/build.py`.
- The film keeps eight hits on words ("second", "jealous", "Millions", "COVID hit", "k\*lling", "Today", "Honor"
  and the opening frame). If the team hears them as the same family as the ones they flagged, they can go the same
  way: each is one line in `tools/build.py`.
- The track's first 20 s are sparse, a hit about every 4 s, slower than the cut. The lane lifts them, but the
  opening's energy comes from the cut and the voice, not the music.
- The narrator at normal speed makes the film 8 s longer than v3.2 (v6 is 77.7 s with the music's ending); the cut
  stays nearly as fast (median shot 0.63 s against 0.60 s).
- In the render the music sits about 3 dB further under the voice than the mix was set for (the renderer lifts only
  the voice). If the team wants the bed more present, `MUSIC_GAIN` and the lane in `tools/build.py` go up together.
- The Andreessen pub clip is 640x360, and Seth at the mic and at a Meebo screen come from vertical reels, so they
  are soft. (v4 replaced the softest, the young-Seth close-up.)
- The serif words still land with v2's 2-frame white flash; if the team reads it as a box, it can become a bloom
  like the hero words.
- "Millions" sits on a busy grid of faces; it reads, but a slower grid (or the word after the pull-out) would be calmer.
