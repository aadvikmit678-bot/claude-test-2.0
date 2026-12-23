# Cold open, version C: on the beat
230 frames, 7.667 s, 1920x1080, 30 fps. On the board it is `clips/cold-beat` on layer 2, over versions A and B. "From Rapping" follows on its last beat.

**What the user asked for** (23 Dec 2026): "In the start with his dialogue I want you to edit with this clip, use part of this montage exactly like [reel DUPi_x3Dpu2], want you to use this background music so it's like mix of dialogue plus his montage plus then dialogue … it will be like everybody want to know then dum, dum, dum, and then the edit clip of Instagram video playing, then want to know what I am doing, dun, dun, dun, dun dun, I guess we'll never know … matching the beat with the audio music". Then: "give me the render without music with SFX", and on that: "Remove the dun dun sfx from beginning and also if any bgm put."

The reel is itself cut to "Black Skinhead" (its 0 s is the song's 5.58 s, from its 5.3 s on it plays from 64.62 s), so its cuts already sit on these drums.

| Frames | Beat | He says | Picture |
|---|---|---|---|
| 0-35 | | Everybody want to know | his clip |
| 36-82 | 0-3.5 | | reel 3-41: ten drum hits, ten pictures or flips to negative |
| 83-146 | 3.5-8 | what I would do if I didn't win | his clip |
| 147-196 | 8-11.8 | | reel 50-92: four hits and four hits |
| 197-229 | 11.8-14 | I guess we'll never know | his clip |
| 230 | 14 | From … | the drop |

- **Grid:** 130 beats a minute (13.85 frames a beat). Hits after the first of each passage, in seconds: 0, .138, .295, .459, .598, .754, .919, 1.058, 1.216, 1.383 and 0, .140, .296, .463, .922, 1.063, 1.219, 1.387. Every picture change is within 16 ms of its hit.
- **The reel's look is left alone:** its warm black and white, its flips and flashes. It is 4:3, so 810 of its 1080 rows show; `CROP` in `build_beat.py` keeps heads in.
- **His clip** is version A's to the pixel. "What I would do" stands on the left where "everybody want to know" stood.
- **Sound:** his speech, nothing else (v1 had a thump on every hit; the user had them taken out). With the song (`film/music.py`): it plays from its 2.66 s at 0:00, so its first hit falls on 1.205 s; its 7.555 s falls on 4.897 s, its 3.866 s again on 7.667 s; the quiet start of the song runs under his lines.

```bash
COOLVETICA=font.otf python3 ../edit-cold-open/scripts/build_beat.py WORK REEL.mp4 OUT      # WORK of version A
python3 scripts/sound_beat.py
```
