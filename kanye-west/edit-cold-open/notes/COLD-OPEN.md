# Cold open: his speech before "From rapping…"
154 frames, 5.133 s, 1920x1080, 30 fps. On the timeline it is `clips/cold-open` at 0; the voiceover starts under its last frames, at 5.0 s (`vo.at`). Now v8. The montage with footage from the Drive is version B: `edit-cold-open-montage`.

> Everybody want to know what I would do if I didn't win / I guess we'll never know

Up to v7 it began with "If you had the opportunity to play this game of life / you need to appreciate every moment / a lot of people don't appreciate their moment until it's past". Those words, cuts and places are still in `build_cold.py`; `FIRST = 0` brings them back.

**What the user wants, in their words**
- "I want the first scene typography exactly like the reference … that same motion-blur typography, that subtle glow effect on white, and how the text is coming" (reel DhQRUnbK9u_, "Ten clippers", pinned whole on section S1).
- "I don't want any zoom in, zoom out, bounce, panning, or anything like that." "I don't want black shadows on the typography."
- "This is pure typography play": the clip's own background, no B-roll. Cutting him out is fine only so that words can pass behind him.
- About v4: "I don't want this absurd red glow … remove this red glow completely. The text is coming fine … Else is fine." The reel lands its words as a red patch of light; ours land white.
- About v5: "I want a direct cut from "I guess we'll never know" to rapping, because I don't want this fade-out, that fade, or anything. I want fast pace."
- About v7: "I want the video to start directly from everybody want to know."
- From v1 to v3, still true: his clip only, first frame to last; captions keep to the same places; nothing bounces; "opportunity" big behind him is fine.

**The reel, measured** (24 fps, 1916x1078; frames with a word on the black silhouette and on the grey wall)
- Type: Coolvetica Regular, checked by overlay to a few edge pixels. Letters packed at -.032 em; a lighter cut for some small words. Small lines 85-97 px, big words 150-334 px.
- Layout: a small line tight on a big word (baselines .54-.59 of the big size apart, .71 when a tall letter stands under the line), a block left of the speaker, then one right, both small lines on one height. Words lie behind the speaker.
- Arrival: four frames. Blurred until no letter shows (.135 em + 18 px), tighter (.11 em + 10 px), letters, sharp. Nothing moves or grows. First light on the word's spoken start. Words that already stand lie on top of the new one's light.
- Glow at rest: depends only on the distance from the letters, whatever the size of the word: 36 % at the edge, 23 % at 22 px, 14 % at 52 px, 6 % at 95 px, 0 from 200 px on (After Effects' outer glow).
- Unrest: the letters' light goes down to 235 and back, irregularly. Words leave with their block, on the frame the next word lights up.
- Left out on purpose: the camera pull-back at every shot (no zooms), and since v5 the red (253,8,12) that turns white in three frames while the glow is turned up 4.6 and 3.2 times.

**How it is made**
- **Clip:** the user's caption-free upload "2005 Kanye West Wins Grammy Best Rap Album" (Drive `11a1EPg6BRGru5_o5URCta6R6QEvsoG6y`, 1280x720, 29.97 fps, the whole speech). The Recording Academy's mark at the bottom stays outside the crop.
- **Sharpness:** film 13 of the folder is the same recording enlarged to 4K, without two of the phrases. `sharpen_cold.py` learns from the 432 frames both have and is run over every frame of the user's clip, so the scene has one source and one sharpness (35.7 against 35.0 dB on frames it never saw; looked at, no plastic skin).
- **One still framing:** `cut_cold.py` finds where the stage stands in every frame (0.996 match on average) and lays all of them on one fixed stage, him in the middle on average. The broadcast camera zooms 17 % and drifts through the speech; here only he moves.
- **Cuts:** only the silences are shorter. The table is `CUT` in `build_cold.py`. For three frames either side both takes run on and one is bent into the other.
- **Lettering:** `glow_type.py`, places and times in `BLOCKS` of `build_cold.py`. Small lines on baseline 290, left edges at 96 and 1320. "win" turns red after it has landed, like "just" in the reel, letters only, no glow.
- **Font:** Coolvetica (Typodermic) is free for rendered video but may not be passed on, so it is not in the repository. Set `COOLVETICA` to the file.
- **Sound:** his voice only, -20.3 LUFS, from the first upload (reel Dfhl5Qrtsvn without music), where it is clean between the phrases. The clip above has the hall in it.
- **Start and end:** no fades. The first frame is him at full brightness with "everybody" lighting up, 0.05 s before he says it (the reel comes up out of black; dropped with the start). It ends in a hard cut at full brightness, 0.08 s after he has said "know"; "From" is heard 0.06 s after "know" and seen from the first frame. On the timeline "From rapping" starts at its fifth frame (`in` .1333), on him rapping: the blue flash and the zoom blur it opens with are a transition, and the user wanted none here. "know" lights up on its n (frame 382), so it can be read before the cut.

`scripts/look.py` is the look of v1-v3 and still serves `edit-fill` and `edit-nike`.

```bash
python3 scripts/prep_cold.py CLIP FILM13 WORK && python3 scripts/sharpen_cold.py train WORK WORK/twin 330 && python3 scripts/sharpen_cold.py run WORK && python3 scripts/cut_cold.py WORK
COOLVETICA=font.otf python3 scripts/build_cold.py WORK OUT && python3 scripts/sound_cold.py FIRST_UPLOAD
```
