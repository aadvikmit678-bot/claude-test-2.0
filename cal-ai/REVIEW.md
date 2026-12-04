# Review: Seth Sternberg / Honor v4.1

## What changed from v3.2, and why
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

## What was measured, what was only looked at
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
- The film keeps eight hits on words ("second", "jealous", "Millions", "COVID hit", "k\*lling", "Today", "Honor"
  and the opening frame). If the team hears them as the same family as the ones they flagged, they can go the same
  way: each is one line in `tools/build.py`.
- The track's first 20 s are sparse, a hit about every 4 s, slower than the cut. The lane lifts them, but the
  opening's energy comes from the cut and the voice, not the music.
- The narrator at normal speed makes the film 8 s longer than v3.2 (76.9 s); the cut stays nearly as fast (median
  shot 0.63 s against 0.60 s).
- In the render the music sits about 3 dB further under the voice than the mix was set for (the renderer lifts only
  the voice). If the team wants the bed more present, `MUSIC_GAIN` and the lane in `tools/build.py` go up together.
- The Andreessen pub clip is 640x360, and Seth at the mic and at a Meebo screen come from vertical reels, so they
  are soft. (v4 replaced the softest, the young-Seth close-up.)
- The serif words still land with v2's 2-frame white flash; if the team reads it as a box, it can become a bloom
  like the hero words.
- "Millions" sits on a busy grid of faces; it reads, but a slower grid (or the word after the pull-out) would be calmer.
