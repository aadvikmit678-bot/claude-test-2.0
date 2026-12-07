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
- [x] the review of both renders (an independent frame-by-frame pass per version, each finding checked again at full
  size). The song question moved lower and left (centre y 640, x 200), beside the interviewer's ear: at y 385 his head
  leaned onto "is" and "favorite" (B 58.75). Every other confirmed finding is fixed:
  - **Black frames at two seams** (A 34.52 and 83.02, B 48.52 and 83.02): the clip times were rounded to 4 decimals, so
    one clip ended at 34.5166 and the next began at 34.5167, and frame 2071 (34.516667) fell in neither. `build.py`
    now writes microsecond times floored from the frame number; each clip ends exactly where the next begins.
  - **Stills (a photo or a page under a slow push; after the push is fitted out nothing moves), replaced with live
    footage:** the FORTUNE photo under "A man worth around" → Buffett on stage with Gates (funniest 288.0); the painted
    Berkshire Hathaway sign (e_sign2) → down his office corridor (CNN Money's tour, 65.6); the stock certificate under
    "A $10,000 investment" → his framed ledger on the office wall (the tour, 25.0); the Coke newspaper clipping under
    "for decades" → the 2025 meeting's Coca-Cola can (advisor 104.0); the held desk image under "In the last of his
    letters" → him reading at his desk (life307 130.0); the archival photo under "but also priceless" → the home movie
    of Warren and Susie (life307 116.95); the frozen clapping crowd → his office (funniest 199.4); the Medal of Freedom
    photo under "and did it" → the fan's thumbs-up (life307 238.9).
  - **Repeats removed** (the same take twice): e_table under "60 years" and under "my way" → Buffett and Munger with the
    See's box (funniest 393.0) and the smiling close-up (cbs560 168.0); the Georgetown lecture under $600 million and
    under "it all" → the Terry lecture (lasting 596.0); the cold open's archives interview again under "I did it my way"
    → the lamp interview's thumbs-up (lasting 24.9).
  - **The end's first shot** ran into its source's own dissolve to the crowd: advisor 91.75 at 0.84 ends before it.
  - **$150 billion** lay across his glasses: the counter is in the lower third (200 px, y 900) like the other two, over
    a shot framed with the face high (life307 175.6). Its soft white first step is the counter preset's, kept.
  - **The name mosaic:** L3 ran into its documentary's cut and fade from black (a dark hole in the wall): one live shot
    now (lasting 380.0). L2 flips to a 2025 news interview (e_crowd 7.0). The centre tile under the name has his face
    high, the lines well below his chin (life307 229.72, its credit left out), flipping to cbs560 149.5.
  - **Ghost frames at clip cuts:** the song answer's second shot starts on the clip's own cut (17.983), the Charlie clip
    starts on its cut at 2.000 (the red-jacket shot leaked a frame) and leaves on its cut at 6.083; "conversation" from
    39.70 (at 40.57 another man walks in).
  - **The Charlie clip's burned-in "Charlie":** the patch box is set per frame from the detections at the same place
    (it had joined two caption positions across a cut into one pale streak).
  - **Sound:** the cold open's "do" and "anything" kept to their ends (best1 to 66.14, best2 to 127.80); 4 Raws
    out by 0.30 s after the question starts; the Charlie dialogue cut to match its picture; the ending 3.5 dB lower
    against the body; no ducking under the song question and "I did it my way" (the bed pumped); A: 4 Raws 6 dB up
    under the cold open, "way" fades in 0.6 s, the drop on "world" crossfades and ducks 10 dB.
  - **Type off faces:** the name lines at y 905; "The Oracle of" above his brows (y 130); $150 billion in the lower
    third (200 px, y 900) like the other counters, "A man worth around" just above; the job clip's "you would take / if
    you didn't / need a job" at x 1400, y 900 and "And life is wonderful then" at x 1440, y 330; "and turned it into"
    at y 200 and "a trillion-dollar empire" at y 230; "he never changed" at x 1600, y 700; "same Cherry Coke" at y 860;
    "for decades" at x 420, y 540. "Cherry Coke" is capitalised.
  - **After the rebuild, from the snapshots:** "and turned it into" moved again, to y 760 on his dark back (at y 200
    the corridor's ceiling light washed the white type out); "but also priceless" moved from x 400 (on Susie's face)
    to x 760, the dark between their heads.
- [x] re-render both with the review's fixes, verify, deliver, commit: `renders/buffett_v3a_60fps_r2.mp4` and
  `renders/buffett_v3b_60fps_r2.mp4` (the first renders stay beside them). Both 1:53.45, 6807 frames at 60 fps,
  1920×1080. A: 17 min 38 s, 289.4 MiB, −14.2 LUFS. B: 18 min 30 s, 289.5 MiB, −14.8 LUFS (the renderer lowered B's
  whole mix 0.6 dB because one peak passed its ceiling). In both, the 7 frames around each of the 11 scene joins were
  decoded: every clip starts exactly where the last one ends and no frame is black. No silence over 1.5 s. A 30-frame
  sheet per version shows every moved line in place.

## Version A, third round (r3)

The user's notes after the r2 renders, all in `buffett_v3a/` (version B is unchanged):

- the 18 Frame.io notes on A r2 (times below are r2's);
- "a trillion-dollar empire" as the Rick Rubin reel's "countless others" wall;
- the Rubin reel's two kinds of caption mixed into A's type;
- the user's own clip (`oracle3_v6.mp4`, uploaded to the session) for "Warren Buffett was the greatest investor of all
  time, the Oracle of Omaha, a man worth around $150 billion. Warren Buffett.", in place of the name mosaic;
- the cold open on Buffett speaking "The best thing you can do", not the office B-roll;
- on the r3 frames: a white glow on "The world is a great movie".

Scene clock (film seconds, 109.45 s in all):

| Scene | From | To | Content |
|---|---|---|---|
| c_open | 0.000 | 8.350 | Opens on Buffett and Munger at the 2022 meeting (bestthing 64.62, the logo cleaned), Buffett saying "The best thing you can do" |
| c_oracle | 8.350 | 16.517 | The user's clip as it is, with its own type and sound |
| c_who | 16.517 | 23.700 | VO 1 from "who still" |
| c_job | 23.700 | 35.000 | The job clip |
| c_mill | 35.000 | 42.433 | VO 2 and the wall |
| c_charlie | 42.433 | 46.517 | The Charlie calls, the silent pauses cut (was ≈ 5.3 s) |
| c_stake | 46.517 | 55.467 | VO 3, the $600 million counter |
| c_favs | 55.467 | 59.233 | The song question, straight to "it's My Way" |
| c_myway | 59.233 | 63.533 | "I did it my way" |
| c_same | 63.533 | 79.017 | VO 4a from "Through all of it" |
| c_give | 79.017 | 88.650 | VO 4b, the 99% counter |
| c_end | 88.650 | 109.450 | "I faced it all … I did it my way", end card |

What changed, note by note:

- **1, 2 (1.82, 7.42), 5 (28.15), 8, 9 (38.77, 39.18), 13, 15: texture.** r2 ran the grain at 0.13 throughout. r3 sets
  it per shot: 0.045 in the cold open, 0.078 in the body (`TEX` 0.6), 0.039 on the wall, and none on the
  full-quality shots (the min60 shot at 6.97–7.53, the user's clip, the unreel and walk shots at 26.93–29.72, the whole
  Charlie segment). `build_v3.grain_a()` steps the overlay's opacity at each shot.
- **3 (8.68): the music.** No music until "world" of the job clip; My Way's bridge then runs, 3 dB lower than r2,
  through the Charlie calls. The song question and the lyrical "I did it my way" come after the money, just before
  "Through all of it". The end's "I stood tall … I did it my way" is unchanged.
- **4 (12.49):** "it's undoubtedly" is cut; the answer goes straight to "it's My Way" (c_favs 5.77 → 3.77 s).
- **6 (36.41): "The world is a great movie"** is a centred title (1.45×), now over five click-flash clips (archives95
  3.0, lasting 171.0, lasting 262.0, conversation 130.0, archives95 55.6). It is white, and, at the user's note on the
  r3 frames, has the Dario reel's white glow (GLOW_KEY's 14 / 42 / 100 px on 190 px type, scaled to each word) in
  place of the dark halo it was first given.
- **7 (37.58):** "but you don't want" moves down (y 230 → 300).
- **10, 11 (42.0, 43.13):** "you would take / if you didn't / need a job" moves up (y 900 → 790).
- **12 (45.12):** "then" sits beside "wonderful" ("And life / is wonderful then").
- **13 (51.43): the wall.** A black-and-white Buffett cut-out rises into the 3x3 wall over the continuing corridor
  shot (tour_360 65.6) at the Rubin reel's speed; "trillion-dollar" and "empire" sit at the centre, 190 px, in the Dario
  glow; the centre clip is a different one.
- **14, 16 (54.58, 57.32): the Charlie calls** take the cold open's Palmer type, every call centred, the gaps between
  them shorter.
- **17, 18 (57.77):** "Charlie Munger" big, at the bottom centre.
- **The type mix:** serif words in the voiceover, the job clip and the end's sung lines come in with the Rubin reel's
  blur and glow (`rubin_in`); three kicker lines: "in • 1965", "in • 1958", "to • charity". The cold open's Palmer type,
  the song question and "I did it my way" are unchanged.

Checks before the render: `check` clean (0 errors; the two usual warnings on the captions file's size; two
single-frame overflow notes during entrances, at 6.08 and 42.56). Snapshots of every scene, every moved line and the
wall.

- [x] render A r3, verify, deliver: `renders/buffett_v3a_60fps_r3.mp4`, 1:49.45, 6567 frames at 60 fps, 1920×1080,
  276.4 MiB, −14.8 LUFS (true peak −1.5 dBFS), 18 min 44 s with the frame cache in RAM. Around each of the 11 scene
  joins, 7 frames were decoded: seven cut on the join's own frame; the four soft white flashes (into c_job, c_mill,
  c_favs and c_myway) start a frame early and peak on it; no frame is black. A sheet of 18 frames shows every changed
  line in place. Music: none before "world" (the floor under the cold open and voiceover piece 1 is −29 to −33 dBFS,
  about −22 from "world"). Silences: the end card's last 1.5 s (as in r2), and 1.24 s before "The world" (23.02–24.27,
  0.95 s of it digital silence). That is the pause between voiceover piece 1 and the job clip, which r2's My Way
  bed covered; note 3 removed the bed. It can be tightened to about 0.4 s if the user wants.

## Version A, fourth round (r4)

The user's notes after the r3 render, all in `buffett_v3a/` (version B is unchanged):

- the 16 Frame.io notes on A r3 (f.io/8aCLDQiJ; times below are r3's);
- the whole cold open on Buffett speaking with Munger ("the same starting video of Warren Buffett speaking, not the
  B-rolls");
- the Succession theme the user sent, from its track 15 s (where the tune starts) until "flip phone", then My Way;
- "The same man took Berkshire Hathaway, a failing textile mill" as the opening graphic of reel DgiKYN7IpUS, with the
  user's paper background and dot overlay (the overlay is 9:16; at the user's word it is turned a quarter to 16:9).

Scene clock (film seconds, 107.77 s in all):

| Scene | From | To | Content |
|---|---|---|---|
| c_open | 0.000 | 7.967 | Buffett and Munger at the 2022 meeting to "exceptionally", then r3's B-roll, cut on the end of "yourself" |
| c_oracle | 7.967 | 15.733 | The user's clip, its pause after "Omaha" cut (frames 302–325) |
| c_who | 15.733 | 22.250 | VO 1 from "who still", out on "other" |
| c_job | 22.250 | 33.317 | The job clip, 14 frames earlier; "The world" on the walk |
| c_mill | 33.317 | 40.750 | The mill graphic (0–3.6), then the mill, the wall |
| c_charlie | 40.750 | 44.833 | The Charlie calls, one word at a time |
| c_stake | 44.833 | 53.783 | VO 3, the $600 million counter |
| c_favs | 53.783 | 57.550 | The song question, "it's My Way" |
| c_myway | 57.550 | 61.850 | "I did it my way" |
| c_same | 61.850 | 77.333 | VO 4a from "Through all of it" |
| c_give | 77.333 | 86.967 | VO 4b, the 99% counter |
| c_end | 86.967 | 107.767 | "I faced it all … and did it my way", end card |

What changed, note by note:

- **The cold open and 1 (7.93):** the cut to the user's clip comes on the frame after "yourself" ends. On r4 the
  whole line was on the 2022 two-shot. On the r4 render the user asked for the two-shot only up to "exceptionally"
  ("you have done correctly" to there) and r3's B-roll "ditto" from "good at something" (r5):
  - two pieces of the two-shot (bestthing, the logo cleaned) in one push, their groups centred on the curtain between
    the heads;
  - then r3's eight shots as they were, each cut on the word r3's was on (`edl3.OPEN_A_CUTS`): lasting 189, advisor
    41.6, byint 15.937, becoming 9.2, e_house 0.6, funniest 234.2, min60 60 (full quality), life307 202;
  - r3's groups beside his face, without r3's bloom at the end (note 1's straight cut).
- **2 (13.10):** the clip's 24 frames after "Omaha" (the grey dip and the interview shot) are dropped in the bake, so
  the warp-out cuts straight to "A man"; the voiceover pieces are re-laid to it (`edl3.ORACLE_VO`).
- **12 and the Succession request: the music.** Succession from its track 15.10 at film 0 (its tune's first note at
  15.13), out across "flip" (21.21, a 0.7 s fade); My Way's instrumental from there (song 62.85), fading in over 2.4 s,
  steady under the job clip, the graphic, the Charlie calls, the stake and the song question, straight into the sung
  "I did it my way" (57.41). Ducked under speech as everywhere else (−11 dB, the cold open −7 dB), never under the
  sung line. The end is as before.
- **3 (22.12):** "flip phone / in the other" in the dark above his shoulder, where the note circles it (x 1544, y 482).
- **4 (23.18):** the pause after "in the other" is gone: c_who ends as "other" fades and the job clip comes in
  14 frames earlier.
- **5 (24.11): "The world"** on the shot of him walking (life307 39.95, 0.70 s), then the click flashes for "is a
  great movie" (lasting 171, lasting 262, conversation 130, archives95 55.6) and on into life307 212.75.
- **6 (26.85):** "but you don't want" lower and left, beside his glasses, in the box the note draws (x 569, y 563).
  It crosses the car's bright window and its dark pillar, so it stays white, as on r3, with a soft dark halo.
- **7, 8 (31.17, 32.15):** "you would take / if you didn't / need a job" higher (y 790 → 680).
- **9–11 (43.27, 44.03, 44.97): Charlie.** Five single "Charlie" groups, each from its call's own onset (no lead, so
  never before he says it), each gone at the cut after it; the last into the cut to Munger.
- **13 (55.81):** no fade and no dip at the song question (see the music above).
- **14 (67.52): more B-roll at "in 1958":** the house (e_house 4.0), his young portrait (e_house 11.6) and the 60
  Minutes kitchen (min60 34.75) where one shot was.
- **15 (79.82):** the still of Buffett and Gates is replaced by video of the two on stage (funniest 287.2).
- **16 (90.76):** the song's last lines whole, big and centred: Instrument Serif 168 px with the white glow, each
  word on its sung onset ("I faced it all" / "and I stood tall" / "and did it my way"), each line out at its end.
- **The mill graphic** (`compositions/millmg.html`, c_mill 0–3.6; pictures from `tools/prep.py --mg` into
  `assets/mg/`, not in git), built frame by frame on reel DgiKYN7IpUS's opening:
  - "The / Same / man" as the reel's "You / Posted / about": a white box, then a stack of glitched copies of "Same"
    in grey, pink and red, two frames each; the reel's dots come in white over the picture.
  - The paper, its dots going, "took" in black.
  - BERKSHIRE / HATHAWAY in red as the reel's MATHEMATICS (its frames 40–63, measured; two of ours to each). The
    words are 290 px at rest (the user: "a bit bigger"), centred on the shape. Word and shape zoom out together from
    1.62× on the reel's ease-out curve, settle, then drift right into the cut. The shape steps as the reel's:
    - a tall panel (his black-and-white cut-out, glitched, with thin guide lines and two blue dots);
    - a cross (the side pictures as white dash lines);
    - the reel's three-tier stepped octagon (708 px across).
  - Inside the octagon, all on black:
    - the reel's two hands are two Hathaway mill photos, with "Berkshire Fine Spinning" and "+ Hathaway Mfg. Co."
      under them in italic in place of its equations (the 1955 merger);
    - a line-art card (a compounding curve);
    - then a photo card every 4 frames, each laid over the last at the reel's sizes so the earlier ones show round
      the smaller ones. All are from the user's two Drive photo packs: the 1955, 1962 and 1965 annual reports, the
      BERKSHIRE HATHAWAY sign, his 1970s office, the safe-deposit boxes, a 1980s portrait, Kiewit Plaza, his office,
      the 2025 meeting;
    - the held last card is Buffett with a Berkshire Hathaway share certificate (the user: not the logos card).
  - The reel's red flashes in its order: the top band's left part, the whole top band in two reds, the upper-left
    quarter under the card with the card washed, all red with a black cross.
  - Then the vertical cut-out of the mill's roll of cloth on the paper: "a", "failing", "textile" around it and
    "mill" in red under it, each word after a black box, and the cut to the full-frame mill on its next frame. Faint
    TV lines over all of it.

Render: `buffett_v3a/renders/buffett_v3a_60fps_r4.mp4` (not in git), 1920×1080, 60 fps, 6467 frames (107.78 s),
272 MiB, rendered in 20 min with its temp files and output in RAM. Checked: every scene join cuts on its own frame
(the three blooms brighten a frame before theirs, as designed); every changed moment matches the snapshots; the
loudness is −16.0 LUFS with a −2.5 dB true peak (the renderer lowered the whole mix 1.8 dB to keep a peak under its
delivery ceiling); the only silence over 1.5 s is the fade at the very end.

r5 (the user on the r4 render): the cold open as above, the two-shot to "exceptionally" and r3's B-roll after it.
Nothing else changes. Render: `buffett_v3a/renders/buffett_v3a_60fps_r5.mp4` (not in git), 6467 frames, 272 MiB,
the same checks as r4 (joins, loudness −16.0 LUFS, the cold open frame by frame against r3 from "good" to
"yourself": the same shots and groups).

## Version A, sixth and seventh rounds (r6, r7) and the two hook versions

r6 (the user on r5):

- No music before the sung "I did it my way": Succession and My Way's instrumental are out of the first half.
- The user's own Berkshire Hathaway clip plays for "The same man took Berkshire Hathaway, a failing textile mill".
- The sung lines are in the cold open's type, "my" and "way" each on its own line, and there are no dots.
- Two renders: without sound effects, and with them. The SFX cut uses the Real SFX skill with the user's SFX Drive
  packs and two CC0 Openverse whooshes, one sound family per kind of moment (`tools/sfx_cues.py` exports the cues,
  `tools/sfx_pin.py` pins the palette). The user's mill clip keeps its own clicks and glitch: `tools/user_clip_sfx.py`
  lifts them out of the clip by subtracting r3's sound, and they play in the base of the mix, as the clip has them.

r7 (the user on r6):

- **The second "Charlie" is out:** film 41.60–42.02 (25 frames) is cut, so four calls remain, each "Charlie" on its
  own call. Everything after it is 0.42 s sooner: 107.35 s in all.
- **The line under "greatest" is painted out:** in the user's clip, "investor of all time" was written under
  "greatest" before it is said. `prep.ORACLE_ERASE` inpaints its letters frame by frame (film 9.05–9.82,
  box 655–1265 × 722–808, luma and chroma), and the line arrives later as it should.
- **One style per caption:** see REFERENCES_v3.md ("The type, re-watched for A r7"), `build_v3.one_style()` and
  `HOLD_MIN`.

The "Testing" hook (the user on r6: "changing the hook to 'Testing 1 million, 2 million' ... and then directly
'Warren Buffett was the greatest investor of all time'"):

- `BUFFETT_HOOK=test` (edl3, prep, build_v3) gives the cold open one shot: Buffett at the microphone at the Terry
  College of Business, `src/testing.mp4` 258.66–260.86. That is "Testing. One million, two million.", cut just before
  his "okay" (the tape has no "three million").
- The shot is cropped to 448 × 252 with an unsharp mask (`sharp`), and has the cold open's slow push.
- Its sound is the separated voice (`test_voc`).
- The type is the cold open's: "Testing", "1 million", "2 million", left-aligned on the whiteboard beside his head.
- The rest is version A r7, 5.77 s sooner: 101.58 s in all. Project `buffett_v3a_test/`. Its baked cold open is
  `assets/bg3a_test/c_open.mp4`, beside relative links to `bg3a`'s other scenes; its mix is `mix_v3a_test.wav`.
- Its first 2.5 s are rendered from a copy of that project with the root's `data-duration` at 2.5. The copy must sit
  beside the other projects: the renderer leaves out media and sub-compositions outside the project's parent folder.
  `tools/hooks.py video test` then joins those 2.20 s with r7's frames from "Warren Buffett" on.

The favourite-song hook (the user on r6: "from 54 seconds to 1 minute 1 second: use this part as a hook and cut this
part from the later half"):

- The film opens on r7's c_favs and c_myway (r7 53.37–61.43): "What is your favorite all-time song?", "it's My Way",
  and the sung "I did it my way". Then comes "Warren Buffett was the greatest investor of all time" through
  "60 years". Then "Through all of it" to the end: 99.38 s in all.
- `tools/hooks.py` cuts the picture from r7's render at those joins. Its sound comes from r7's stems:
  - under the question and the answer, only the two voices (Demucs's voice stem of the Yahoo clip, at r7's level)
    and no effects;
  - the song faded under the cut out of the hook.
- Two mixes:
  - `song`: My Way's instrumental back from "Through all of it", as r7 has it there;
  - `song_nobed`: no music after the hook.
- Its effects are r7's sheet re-timed:
  - the whoosh into the question now goes with c_stake's flash into "Through all of it";
  - the riser under "it's My Way" and the whoosh out of "way" are out;
  - the "my" and "way" clicks stay.

Renders (not in git; in RAM under `/dev/shm/renders`, linked from `buffett_v3a/renders/`), all 1920×1080 at 60 fps,
sent to the user on 6 Dec:

| File | Length | Size | Loudness | Notes |
|---|---|---|---|---|
| `buffett_v3a_60fps_r7.mp4` | 107.35 s, 6441 frames | 271.5 MiB | −14.3 LUFS, −2.2 dBTP | rendered in 21 min, 5 MB of disk |
| `buffett_v3a_60fps_r7_sfx.mp4` | 107.35 s | 272.4 MiB | −14.3 LUFS, −1.7 dBTP | 120 cues, 85 of 85 timed on their frame |
| `buffett_v3a_60fps_r7_hook-testing_sfx.mp4` | 101.58 s, 6095 frames | 256.8 MiB | −14.3 LUFS, −1.4 dBTP | 118 cues, 83 of 83 on their frame |
| `buffett_v3a_60fps_r7_hook-song_sfx.mp4` | 99.38 s, 5963 frames | 251.2 MiB | −14.4 LUFS, −2.0 dBTP | 115 cues, 82 of 82 on their frame |
| `buffett_v3a_60fps_r7_hook-song_nomusic_sfx.mp4` | 99.38 s | 250.6 MiB | −14.6 LUFS, −1.9 dBTP | the same, no music after the hook |

Checked:

- Every scene join cuts on its own frame. The blooms brighten a frame before theirs, as designed.
- The only silence over 1.5 s is the fade at the very end.
- Each version's moments sheet matches the cut.
- Under the song hook's question and answer the floor is −50.5 dB, against r7's −27.6 dB.

The Real SFX critique on r7's cut:

- hook, sync, hierarchy, headroom, loudness, speech and mono score 10;
- variety 7.9, audibility 8.4, low end 8.5;
- pacing 6.0: 23.6–38.1 s is Buffett speaking and the mill clip with its own effects;
- balance 3.0: the median effect sits 17 dB under the film's sound, subtle by the brief (r6's same cue levels scored
  7.0 at −15 dB).

earshot rates it "close": 18 of 23 metrics in range, nothing critical, realness 0.93. Its two major notes are the
user's choices: no music before the sung line, and the fade on the end card.

## Version A, eighth round (r8): two versions

The user on 7 Dec, with their Frame.io notes on A r6 and the song-hook render of A r7:

- "I want you to make two versions":
  - **Version 1:** the "What is your favorite all-time song?" opening (r7's song hook);
  - **Version 2:** the Frame.io cut with its own opening, made faster.
- "The rest of the video will be completely the same for both videos, with all the SFX and all the changes."
- "I want that full line where Warren Buffett says, 'It's undoubtedly ... it's my way'"; "'What is your favorite
  all-time song? Warren' is getting cut".
- "'I did it' should be in one line. 'My way' also should be in one line, not two different lines."
- "I want more SFX ... The SFX are not good. They are subtle and minimal."
- "Don't put any BGM in the first part, as we have already discussed."

### The notes, and what r8 does

| Note (r6 time) | Asked | r8 |
|---|---|---|
| 1 (0:00–0:07.57) | "The entire section is good, but feels way too slow - can speed up buffet's voice - can increase by making visuals faster" | Version 2's cold open: his six phrases at 1.2x (ffmpeg rubberband, pitch and formants kept), the pauses closed to 0.04–0.10 s: 7.97 s → 5.95 s. "The best thing you can do" on the two-shot at 1.2x (picture too, in sync). "is to be exceptionally good at something" as the Hemant Taneja reel's strips (25.08–26.67 s, measured): seven 274 px upright strips of Buffett, his youth to the meetings, in from the left one every 5 frames, each white as it lands; the line built word by word across them in the serif, each word in on a brief grey box; the strips go left to right one every 3 frames, each white as the office shot takes its place. Then a flash cut a phrase. `edl3.COLD_A8`, `STRIPS`, `prep.strips_frames`, `build_v3.strip_line` |
| 8 (0:18.25) | "change this font throughout the video to this exact font in which you have written 'Cherry Coke'" | No italics anywhere: every serif word is Termes upright (the "Cherry Coke" type) |
| 2 (0:18.42) | "way too many different fonts, pick 2 and stick with it throughout" | Two families: Heros (regular, bold) and Termes upright. The bold italic sans, the serif italic, the bold serif of the sums and Instrument Serif (the wall's "trillion-dollar empire", the counters) all take one of the two (`build_v3.CSS_A`, `prep.Counter`'s font). The user's own clips keep their own type |
| 3 (0:45.25–0:46.78) | "this broll stays for way too long" | The framed ledger only under "A $10,000" (1.03 s), then the papers signed under "investment" and the BERKSHIRE HATHAWAY sign under "in Berkshire" (e_signing), then the mill floor |
| 4 (0:48.07) | "typography is too simple, no animation, no highlight / emphasis on '1965'" | The user's preset crisis-date-grid's year on the mill floor: from the onset of "1965" the frame is a negative for 4 frames, then 1972 (grey), 1969, 1967, and 1965 held with its glow flaring; "in" set over it as a kicker (`prep.YearRoll`) |
| 5 (0:50.70) | "the '$600 million' animation would've been better off as a counter" | A counter: a new figure every 3 frames, sharp in place, 27 steps from $10,000 to $600 million, landing on "million"; "worth over" set tight over it |
| 6 (0:54.00) | "it'd be good if there was a transition here" | "60 years" pushes in with a zoom blur into a white flash (0.20 s), the song question comes back out of it (0.30 s), with a whoosh |
| 7, 9 (1:18.57) | "too much gap between the two lines"; "make this as rick rubin video font" | "more than" as the Rick Rubin reel's kicker ("won • / nine Grammys"): small Termes, a tenth of the figure's size over "99%", which counts in Termes |

### Shared changes

- **The song question whole** (both versions): "What is your favorite all-time song? Warren?" and "It's undoubtedly,
  it's My Way." The interviewer's "Warren?" (source 17.62–17.92) sat 19 dB under her question and r3–r7's cut ended at
  17.85, in the middle of it: it is back, lifted 13 dB, and has its own group. The two voices are Demucs's voice stem
  (no bed under them).
- **The sung lines** one line a group: "I did it" / "my way"; "I faced it all" / "and I stood tall" / "and did it" /
  "my way".
- **Sound effects** (`tools/sfx8.py` → the real-sfx skill): 220 events on version 2, 200 on version 1 (r7: 120),
  louder. Every flash cut, strip, typed sum, counter step, year, glitch and title in the user's oracle and mill clips
  has its sound. A soft cut whoosh plays only where nothing else sounds within 0.3 s.

### Version 1 (the song hook)

`tools/hooks.py song` cuts the r8 render: c_favs and c_myway (0–10.07 s), then the user's oracle clip to "60 years",
then "Through all of it" to the end: 101.38 s. No music before "Through all of it". The sung line's band fades in the
hook's last 0.30 s, so the oracle clip's "Warren Buffett" starts on silence.

### Renders (7 Dec, sent to the user; not in git, in RAM under `/dev/shm/renders`, linked from `buffett_v3a/renders/`)

| File | Length | Size | Loudness |
|---|---|---|---|
| `buffett_r8_version2_fast-open_sfx.mp4` | 107.33 s, 6440 frames | 273 MiB | −14.1 LUFS, −1.0 dBTP |
| `buffett_r8_version1_song-hook_sfx.mp4` | 101.38 s, 6083 frames | 257 MiB | −14.7 LUFS, −1.1 dBTP |

- Version 2 is the r8 render (`buffett_v3a_60fps_r8.mp4`, rendered from the RAM mirror in 21 min) with the film's SFX
  mix; version 1 is `tools/hooks.py video song` on that render with its own SFX mix (0.7 dB down for the true peak).
- SFX: `tools/sfx8.py` → real-sfx `from_cues.py --ui library` → `sheet.py top` (the stems as base) → a first mix →
  `tools/sfx8_fix.py` (every pick pinned; "Error" beeps, spinbacks, a sparkle, a musical riser and a toy wind-up
  swapped for the user's Botanica buttons, PRISFX whooshes and shutters; the oracle clip's title hit cut to 0.45 s and
  7 dB down) → the final mix at −14 LUFS with voice-safe ducking. 220 cues on version 2 (111 measurable, 4 off by
  12–60 ms), 203 on version 1.
- Checked: "Warren?" in the song question sits at the question's level (−18 dB) with a −38 dB click under it; under
  the oracle clip's "Warren Buffett" the effects are 20–30 dB below the voice; version 1's music is gone by the cut into
  the oracle clip.
- The container restarted once while version 1 was cut (RAM wiped): the bakes, mixes and render were rebuilt from the
  committed code (`render_guarded.sh` stops below 90 MB of free disk; old scratch frame folders were cleared for room).

## Version A, ninth round (r9)

The user on the two r8 renders (7 Dec):

- "I wanted to keep the play pace of the initial line slow only, like it was normal. Don't increase the speed, just
  keep the speed normal." The cold open at his own pace (`edl3.OPEN_T = 1.0`), r8's closed pauses kept; r8's cuts and
  the strips' times mapped onto the new clock by `edl3.o8()`: 5.95 s -> 7.07 s.
- "For the first animation that you did here, like the Hemant Tanuja video, I want the same to be done for the second
  version, that is, its My Way version also." The song answer "It's undoubtedly, it's My Way." is built word by word
  over seven more strips of him (`edl3.STRIPS_FAVS`, none of the cold open's: the 1980s interviews, the office, the
  advisor and blue-wall interviews, the 2016 interview, the meeting), in from 0.07 s before "It's", going after "Way."
  to his face (`FAVS_STRIP_T`, `prep.strips_frames` takes the set's name, `build_v3.strip_line` the scene). In both
  versions, since c_favs is shared.
- Sound effects: a camera flash on every flash cut; a click on every card of the stepped frame behind BERKSHIRE
  HATHAWAY; a riser into the trillion-dollar wall, its tiles clicks and flashes; the strips' pops and sweeps on the song
  answer; no hit or whoosh under the oracle clip's "Warren Buffett" title ("that ... glow ting sound ... remove").
  "Three risers in the video is good enough": into the wall, into the zoom through the white into the song question,
  into the end card; no other riser.
- "I want SFX and everything to be the same throughout both videos. Just the first hook part is different":
  `tools/sfx9_song.py` moves version 2's pinned cue sheet onto version 1's clock, file for file
  (`$SP/sfx_a9.sh`).

Renders (7 Dec, sent; in RAM under `/dev/shm/renders`, linked from `buffett_v3a/renders/`):

| File | Length | Size | Loudness |
|---|---|---|---|
| `buffett_r9_version2_normal-open_sfx.mp4` | 108.45 s, 6507 frames | 276 MiB | -14.6 LUFS, -1.1 dBTP |
| `buffett_r9_version1_song-hook_sfx.mp4` | 101.38 s, 6083 frames | 257 MiB | -14.7 LUFS, -1.1 dBTP |

233 cues on version 2, 214 on version 1, every file shared (the one only in version 2 is in the cold open).

## Version M: the one-minute montage

The user on A r7 (6 Dec): a one-minute montage of Buffett speaking, like Metro Media House's Buy Beacons reel
(Instagram DgeSFDTT9Ie):

- the same hook, "The best thing you can do is be exceptionally good at something";
- Leanin (Slowed) under it;
- after the hook, a montage of his lines;
- halfway, the song question, "it's My Way" and the sung "I did it my way";
- "The world is a great movie";
- the sung end over clips of him;
- the cold open's type, two lines at most, one where it fits.

`BUFFETT_V3=M` (edl3, prep, build_v3) builds it into `buffett_montage/`: 60.35 s, 11 scenes.

| Film (s) | Scene | What plays |
|---|---|---|
| 0–3.68 | c_open | A's cold open, cut after "exceptionally good at something": the two-shot with Munger, then the close-up |
| 3.68–7.78 | c_q1 | "I was lucky in that I found out what I loved doing very early in life": the White House interview, then his boyhood portrait (Becoming Warren Buffett) |
| 7.78–10.98 | c_q2 | "I get to do what I love every day with people I love" (the archives interview) |
| 10.98–13.72 | c_q3 | "If you really want to measure how rich you are, it's how many people love you" (the CBS interview) |
| 13.72–16.92 | c_q4 | "There's no power on earth like unconditional love" ("in my view" cut out), over the photo of him hugging his wife (Becoming) |
| 16.92–21.93 | c_q5 | "I've never known anybody that was basically kind that died without friends": the 2023 meeting, then him and Munger at the meeting's table (Lasting Lessons) |
| 21.93–24.22 | c_q6 | "I just got very very very lucky", over him walking through a doorway (life307) |
| 24.22–27.98 | c_favs | A's song question and answer |
| 27.98–32.28 | c_myway | A's sung "I did it my way" |
| 32.28–43.35 | c_job | A's job clip, "The world is a great movie to watch" to "And life is wonderful then" |
| 43.35–60.35 | c_end | A's sung end, "I faced it all, and I stood tall, and did it my way", to the tree: 17 s of A's 20.8 |

The cuts:

- Each quote scene runs from a half-beat of Leanin's drop to the first half-beat that leaves room for its line
  (`edl3.quote_lengths`). The line starts 0.08 s after the cut and leaves at least 0.08 s before the next one.
- Three quotes are set by hand (`edl3.Q_EDGES`, `Q_BEATS`):
  - The CBS close-up runs only from its cut at 543.00 to its cut to the interviewer at 545.80, 2.8 s for a 2.79 s
    line. So c_q3 is a half-beat shorter than the rule gives, and takes the close-up from 543.02:
    - "If" comes 0.10 s after the cut;
    - its last frame is the one before 545.80;
    - "you." runs 0.03 s over the cut to the hug.
  - c_q2, the archives clip, takes that half-beat. It has no cut until well after 47.0, so he finishes "with people I
    love" and holds for 0.8 s.
  - The hug is B-roll, so its line waits 0.25 s after the cut. The two voices are 0.16 s apart, not run together.
- Each line's sound is Demucs's voice stem of its clip (`wb/sep/out/htdemucs/q_*`), so no clip's room tone or music
  comes with it. The words are aligned in `tools/words/q_*.json`, with the stutter ("I, I found out") and the
  lead-ins dropped.

The music:

- Leanin (Slowed) plays from track 69.23, so its second drop (72.91) lands on the hook's last cut (3.68). It is
  levelled at −21 dB.
- It goes out under the song question (23.88–24.52). No music plays under the question and the answer.
- My Way follows: the sung "I did it my way", then its instrumental's bars, faded out under the job clip (the stop
  before "I faced it all"), then "I faced it all …" to the coda's chord on the tree (56.0).

The type is the cold open's Palmer type for every spoken and sung line: one line a group, two only where one would
not fit beside the faces.

- Each group ends where he pauses, where it can ("I was lucky in that | I found out what I loved doing | very early
  in life"). His fluent lines take fuller groups ("I get to do what I love", "every day / with people I love").
- Where his speech is quick, a group's last word stays whole for at least 0.2 s before its 0.12 s fade
  (`build_v3.M_HOLD`). So the next group may come in up to 0.2 s after its first word is said, never before it. A
  group whose last word lands just before a cut stays a few frames over it.

- Each group sits where its shot has room: low and centred under a face in the upper half, and beside a face that
  fills the frame.
- Some placements differ:
  - "good at / something" sits on his shoulder, as in A.
  - The CBS lines sit at the top left, in four groups. His face fills the right two thirds and his hair starts at
    x 1000.
  - The hug's three groups sit on his white shirt, in dark ink, right of her face.
  - The question's three groups sit left of the interviewer.
  - "is a great movie" is one line over the job clip's three flash clips, as A's title is one group.
  - "you would take", "if you didn't" and "need a job" sit right-aligned on the car's dark door, right of his
    profile (A's side).
  - "And life" and "is wonderful / then" sit on his dark shoulder, right of the laughing close-up.
- In the sung end, "tall", "my" and "way" each come in on their own cut, so each has its own group in that shot's
  free space ("my / way" stacked, as the user asked on A r5).
- The CBS line's "you." lands 0.1 s before its cut, so its last group ("people / love you") stays 0.27 s over the
  cut and fades as the hug's line begins (`build_v3.palmer(over_cut=True)`).
- The placements were checked with `python3 tools/facecheck_v3.py . M` (now with version M's scenes and centred
  places) and frame by frame. The laughing close-up's face is too near for the detector, so it was checked by eye.

Rendering: the montage's scenes (`assets/bg3m`) and mix (`assets/audio/mix_v3m.wav`) live in RAM, because the disk
is full. The renderer leaves out media outside the project's folder, so the montage renders from a self-contained copy
in RAM, `/dev/shm/buffett_montage`. The copy holds the project's files, the fonts and pictures, and the scenes,
hard-linked.

Render, sent to the user on 6 Dec (not in git; in RAM at `/dev/shm/hf-out`, linked from `buffett_montage/renders/`):

| File | Length | Size | Loudness | Notes |
|---|---|---|---|---|
| `buffett_montage_60fps_r1.mp4` | 60.35 s, 3621 frames, 1920×1080 at 60 fps | 155.1 MiB | −14.1 LUFS, −2.3 dBTP | rendered in 11 min, no disk used |

Checked:

- `check`: 0 errors. Two warnings:
  - the captions file holds many timed groups, as A's does;
  - one sample of "at" in "good at / something" (A's place) is 2.5:1 against the grey window.
- No silence over 1.5 s.
- Every scene join cuts on its own frame. The bloom into "I did it my way" brightens a frame before its cut, as A's
  does.
- The face check is clean, apart from its false hits on the hook's curtain and the hand in "to watch".

### Version M, second round (r2)

The user on r1:
- "remove bgm completely";
- "when he says 'my way', I want you to add that line also ... it is undoubtedly";
- "add two or three more dialogues of him also, like 'testing 1 million, 2 million', and also 'there are three
  things that can destroy a man: liquor, leverage, ladies'";
- more of his advice from the documentaries and Lasting Lessons.

What changed:
- **No music.** Leanin and My Way's band are out (`prep.build_audio_v3`, the `MV` branch). The sung lines ("I did it
  my way", "I faced it all ... and did it my way") play as the singer's voice alone: Demucs's vocal stem of My Way
  (`prep.MW_VOX`), levelled near his speech. There is no chord on the end card.
- **The whole answer**: "It's undoubtedly, it's My Way", as version B has it (`c_favs`, 5.77 s).
- **Two more of his lines**, between "with people I love" and "how rich you are":
  - "Testing. One million, two million.": the Terry College mic check (`c_test`), with the Testing hook's crop,
    sharpening and type.
  - "I would rather buy a wonderful business at a fair price than a fair business at a wonderful price.": Lasting
    Lessons 606.4–611.3, at a lecture (`c_wonder`, cropped as `c_end`'s shot of the same talk). It came from a
    transcript of Lasting Lessons (wav2vec2's greedy transcript, since whisper.cpp's build is gone), aligned at a
    mean score of 0.96.
- **"Liquor, ladies and leverage" is in none of the clips on hand.** The searches covered:
  - every catalogued transcript;
  - Lasting Lessons;
  - the four short clips in `new/`.
- The film is 70.1 s.
