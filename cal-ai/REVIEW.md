# Review: Seth Sternberg / Honor v3.2

## What changed from v3.1, and why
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
- `npx hyperframes check` in three ranges (0–27, 27–54, 54–68.568 s), on v3.2: ok, no errors. Warnings kept on purpose:
  - `nested_media_start_basis_ambiguous` (every scene's `data-start` is scene-local, as intended);
  - composition size, track density and overlay count on the generated captions and rules-page files;
  - `container_overflow` on pushed-in shots (scaled past the frame on purpose);
  - `contrast_aa_failure` twice, both a few frames long: a white square of the founder-squares transition passes
    behind "your" (10.1 s), and Seth's raised hand passes behind "on" (23.6 s, 2.91:1).
- Looked at in stills: every caption group and set piece (the QA frames in `SPEC.md`), and each fix again after it;
  for v3.2, the cut to the ambulance (52.70, 52.82, 53.05 and 53.40 s). Stills from `snapshot` do not always show the
  right frame of a video, so the framing of video shots was checked in short renders.
- The mix before rendering: each stem (voice, music, effects) mixed as the composition places it. The music sits
  7.7–19.7 dB (mean 12.3) under the voice in 3 s short-term loudness, against v3's 7.5–18.3 (mean 12.4). The cash
  register's bell is about 5 dB under the voice (400 ms momentary).
- The render, `renders/seth-sternberg-v3.2.mp4` (not in git: the repo ignores `renders/`): 1920x1080, 30 fps,
  68.6 s, 82.1 MB, AAC stereo, 8.8 min on this machine's software GPU with 3 workers. Its mix measures
  −14.4 LUFS integrated, LRA 1.8 LU, true peak −2.5 dBFS. Subtract the simulated voice and effects from it, and
  the music left over is within 1.6 dB of the simulated music in every 3 s window but the last (2.2 dB, in the
  fade). So the render carries the volume lane.
- Pace, measured with ffmpeg `scdet` (threshold 10) the same way on every file: 95 cuts, mean shot 0.71 s,
  median 0.60 s (v2: 93 cuts, 0.81 s / 0.67 s; the user's Dimon reel: 0.57 s / 0.37 s; the Not Another CEO reel:
  1.14 s / 0.88 s).
- No black frames (`blackdetect`, 0.06 s) and no frozen picture (`freezedetect`, 0.6 s).

## Weakest moments and what I would change with more time
- The film keeps eight hits on words ("second", "jealous", "Millions", "COVID hit", "k\*lling", "Today", "Honor"
  and the opening frame). If the team hears them as the same family as the ones they flagged, they can go the same
  way: each is one line in `tools/build.py`.
- The track's first 16 s are sparse, a hit about every 4 s, slower than the cut. The lane lifts them, but the
  opening's energy comes from the cut and the voice, not the music.
- The film ends inside the track's loudest section, with a 1.0 s fade.
- At 115% a fast phrase's last word can be up for only 3–6 frames, because each line leaves 2 frames before the next
  word: "someone" (56.3 s), "bed" (64.3 s), "app" (12.6 s). Holding them longer means two lines on screen at once or
  a different split of the phrase; worth a look with the team.
- The Andreessen pub clip is 640x360 and the young-Seth Meebo clips come from a vertical reel, so they are soft.
- The serif words still land with v2's 2-frame white flash; if the team reads it as a box, it can become a bloom
  like the hero words.
- "Millions" sits on a busy grid of faces; it reads, but a slower grid (or the word after the pull-out) would be calmer.
