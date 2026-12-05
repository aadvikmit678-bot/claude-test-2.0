# Warren Buffett v3: the build plan (both versions)

The user's instruction (5 Dec): make every change from the Frame.io notes onwards, in both versions, and render both.
Projects: `buffett_v3a/` (version A, My Way early) and `buffett_v3b/` (version B, the v2 order). They share every
baked scene; only the scene order, the mix and the type timing differ.

## How it is built

- `tools/edl.py` keeps v2. With `BUFFETT_V3=A` or `B` in the environment it hands over to `tools/edl3.py`, which
  defines each scene on its own clock (local seconds from 0) and places the scenes in the version's order. The same
  names as v2 (`SCENES`, `VO_PIECES`, `DIALOGUE`, `COUNTERS`, `film_words`, `TOTAL`) come out in that version's film
  time, so `prep.py` and the build scripts run unchanged.
- Bake once (`BUFFETT_V3=B prep.py`): the scene pictures are the same in both versions, so A reuses B's
  `assets/bg/*.mp4`. Grain is keyed to the film frame: invisible.
- Mixes: `assets/audio/mix_v3a.wav`, `mix_v3b.wav` (`prep.py --audio` per version).
- Type: `tools/build_v3.py` (v2's type for the voiceover and the job clip, the Palmer Luckey type from
  `REFERENCES_v3.md` for the cold open and the song question and answer, "Charlie" centred).

## Scene clocks (local seconds)

| Scene | Length | Content |
|---|---|---|
| c_open | 8.35 | The best thing you can do / is to be exceptionally good at something / So the best investment / by far / is anything / that develops yourself. Pauses tightened (word onsets: The 0.33, is 1.67, So 3.73, by 5.14, is 5.96, that 6.99, yourself 7.57, ends 7.93). Starts on the life307 office frame (source 2.9), no fade (note 1). Notes 2 and 4: videos for "good at" and "that develops". The student question and "Testing" are gone (notes 5-7). |
| c_favs | 5.77 | Yahoo Finance question and answer, the Palmer Luckey type (notes 21, 22) |
| c_myway | 4.30 | "I did it my way" (song 99.22 at 0.03) |
| c_name | 4.01 | The name mosaic; voiceover piece 1 from 0.38 |
| c_who | 12.08 | VO 1. Unreel close-up at "greatest investor"; note 9 another McDonald's clip (Becoming full, drive-thru ordering 205-245 s); note 10 a video for "and a $20"; note 11 type off his face at "flip phone" |
| c_job | ≈ 11.3 | Job clip 1.95 → 13.05 ("…And life is wonderful then.", note 14) at 1.08. Note 13: slow first shot, then on "world", "great", "movie" three Buffett clips, each in on a soft white flash with a camera click; then the base pace. Note 12: one more clip at "sleepwalk" (unreel, Buffett over Munger in the clouds). Unreel laughing close-up at "life is wonderful" |
| c_mill | 7.43 | VO 2. Note 16: "a trillion-dollar empire" as a 3x3 wall of video tiles built round a centre Buffett clip, one tile every 3 frames. Note 17: a video in place of the zooming e_drive still. Unreel Munger at "Charlie Munger" |
| c_charlie | ≈ 5.3 | Notes 18, 19: the Charlie clip's own fast calls and cuts ("Charlie", then "Charlie, Charlie, Charlie, Charlie"), "Charlie" centred on each call, the squares into Munger |
| c_stake | 8.95 | VO 3. Note 20: "$600 million" as a counter stepping once per cut over Buffett through the decades (Lasting Lessons 1980s, lectern, Georgetown, office) |
| c_same | 15.48 | VO 4a. Note 23: one more clip at "$31,500". Note 24: "for decades" off his face |
| c_give | ≈ 9.3 | VO 4b, ends after "priceless." (note 26: "He taught the world…" removed). Note 25: "99%" as a counter over rapid cuts of the giving footage |
| c_end | 20.8 | "I faced it all, and I stood tall, and did it my way" as a montage, unreel's walk into the light, end card, fade |

## Orders and music

- **B:** c_open, c_name, c_who, c_job, c_mill, c_charlie, c_stake, c_favs, c_myway, c_same, c_give, c_end.
  4 Raws (`music/fourraws.mp3`) from film 0 at track 3.85, so its drop (12.20) lands on the mosaic at 8.35. It
  fades out under the song question. My Way as in v2: "I did it my way", the bridge instrumental under VO 4 (now about
  1:1, no stretch), "I faced it all" at c_end + 0.41, the last chord for the end card.
- **A:** c_open, c_favs, c_myway, c_name, c_who, c_job, c_mill, c_charlie, c_stake, c_same, c_give, c_end.
  4 Raws' drumless intro (track 0.66 at film 0) under the cold open, out under the question. "I did it my way" (full
  mix), then a soft bed under the mosaic and VO 1 (My Way's intro from the no-vocals stem, low). On "world" of "The
  world is a great movie" the bridge entrance (song 105.09, no-vocals stem) drops; the stem runs on under the job
  clip and VO 2-4. After "priceless" the full mix's "I faced it all" (from 129.5), then the last chord.

## Pictures: shared rules kept

Videos only, no photos; no repeated footage; a picture changes 2 frames before its word; one slow push per shot;
no money backgrounds; captions without commas or full stops; no sound effects except the click with each soft flash.

## Status

- [x] edl3.py, edl.py hand-over
- [x] new footage fetched (Lasting Lessons 1080p; the Becoming Warren Buffett drive-thru clip, 360p)
- [x] prep.py devices: soft flash, tile wall, counter across cuts; click SFX; two mixes
- [x] both mixes; [x] bake (B)
- [x] build_v3.py: both projects
- [x] check, snapshots, review. Fixed on review: the Palmer type's word gaps (the space was set in the line's small
  font, so "The best" read "Thebest"); "is to be" moved onto the grey wall in light type; the $600 million and 99%
  counters moved to the lower third (200 px, centre y 900) with the two tight close-ups framed lower, their lead-ins
  ("worth over", "more than") just above them; "to watch" off his glasses; the last "Charlie" under Munger's face;
  "yourself" off his chin onto his dark shoulder; "but you don't want" up onto the dark car roof
- [x] render both (A 17 min 46 s, B 22 min 19 s; both 289 MiB, 1:53.45 at 60 fps; A −14.9 LUFS, B −14.7 LUFS), verify,
  deliver
- [ ] the review of both renders (an independent frame-by-frame pass per version, each finding checked again at full
  size). Fixed so far: the song question moved lower and left (centre y 640, x 200), beside the interviewer's ear: at
  y 385 his head leaned onto "is" and "favorite" (B 58.75)
- [ ] re-render both with the review's fixes, verify, deliver, commit
