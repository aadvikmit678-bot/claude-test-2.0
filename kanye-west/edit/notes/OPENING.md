# Part 1: the opening ("From rapping with his jaw wired shut ... Kanye West had it all until 2022")
1920x1080, 30 fps, 10.0 s, voiceover 0-10 s. Final: `renders/open-v8.mp4` (v7 is the same with a black background, its script is at commit c17aef8; both are versions of the clip on the board). (The vertical 1080x1920 one, v4, is in git at `6a26fb6`.)

| Ours | Line | Reel it copies |
| --- | --- | --- |
| 0-61 | From rapping with his jaw wired shut to | DhJdkIovDLi 0-3.75 s: pull-out, yellow words, polaroid, label, way out, whip |
| 62-110 | beating Jay-Z for a Grammy | same reel 3.8-4.6 s: the player card tipping up |
| 111-194 | a $1.7 billion sneaker line | same reel 4.67-6.5 s: pixel grid, counter, whip |
| 195-259 | Kanye West had it all | DdbFAtAqZXX 0-1.33 s: portraits in a red square, burn. Portraits from Df2x9SEMlzt's fast montage |
| 260-299 | until 2022 | DdbFAtAqZXX's serif words on black |

Rebuild: `prep_open.py`, `prep_collage.py`, `card.py`, `prep_photo.py`, `prep_cutout.py` and `prep_show.py` fill a work folder (`bear_matte.py` was for the studio up to v6); `build_open.py WORK scripts/data/cam.txt PORTRAITS OUT` bakes the frames
(copy `scripts/data/faces.txt` into WORK to skip the face pass); `sound_open.py` makes the effects.

v8, a concert behind him. The user: "Give me one version in which … the first part where he says from rapping, the picture is fine but the background is like plain black. Can we just cut out Kanye, like in the background we can play clip
of his concert … just play that for that specific part, the starting one from rapping to jaw wired shut."
- **Cutout** (`prep_cutout.py`): the photo of v7, cut along the light on him; back of the head, beard, underarm and the dark side of the sleeve drawn by hand on the photo with its shadows lifted. He is solid, the crook of his arm is open. The jacket
  is mirrored on below the photo's edge and runs into the dark, because in front of a clip he would otherwise end above the bottom of the frame (from frame 16 on, and all through the way out).
- **Behind him** (`prep_show.py`): one take from reel 30 of the Drive folder (`DgWBYfRNbrM`, a fan-made tour trailer): the dome in the stadium, blue, with moving light beams. Frames 241-297, one for each of ours. The fan of beams that switches on
  in frame 275 falls on "shut" (0:01.27). It lies where the studio wall was, in the same camera; 60 % of the light, a little soft; the small performer on the dome stays hidden behind him. A moment of the same shot is in the user's own
  comeback part ("never stopped", 1:16.8 of the film).
- Tried and left: the phone lights of reel 26 and the single light cone of reel 28 (0:24.75), both mostly black, which is what the user wanted to get away from.
- Everything else is v7's. Sound: v6's.

v7, a new background for the first shot. The user: "change this picture", "a good quality latest photo of Kanye. It looks like very way too messy currently, the background and everything"; then, on a version with new, plain type as well:
"The pic is fine but the animation had to be same as before just bg pic change." So everything that moves is v6's to the frame (words, polaroid, label, arrow, camera, way out, whip; checked: old code against new without the background, not one pixel differs in the 57 frames the film shows).
The studio (monitor, bear, sampler, him at the microphone) is gone; behind it all stands one photo on black: him at his stadium show, hand to his ear (`prep_photo.py`, reel 16 of the Drive folder), mirrored so that he looks at the polaroid
and the label and its arrow stand on clean black. The shot now pulls out of his face instead of the X-ray. The bottom of the photo runs out into the black, so no edge shows when everything lifts off. Sound: v6's.

v6, the first shot again. The user: ours "is moving a lot", the reel has "subtle movement", "maybe at a bit low frame rate"; "exactly like the reference".
The reel gives this shot 3.75 s, we have 2.03 s of voice; v5 squeezed it, so everything ran too fast. Now every move runs at the reel's own speed and the quiet middle is left out.
`scripts/data/shot1.json` holds what was measured off the reel frame by frame (n = the reel's frame, 23.976 a second, t = n / 23.976) and `build_open.py` plays it back:
- Room: a still collage. Only the camera moves (pull-out, then a slow drift). He and the bear are held on one frame; no motion blur after the pull-out.
- Yellow words: each line starts close to the lens and settles around one shared point on its own curve; line 2 starts 7 frames after line 1. Letters come up in steps, 8 a second, while the
  colour runs cream to yellow on every frame.
- Polaroid: shoots up for 2 frames, then glides for over a second, out of focus until the focus runs over it from left to right while the left of the picture goes soft.
  The last letter of "Rapping" sits on its edge, like the k of "Dobrik".
- Label: each word lights up in place on its spoken word, dark orange, yellow, white; its height steps 10 times a second. The arrow grows 8 times a second. Then it fades.
- Way out: straight up and smaller, on every second reel frame; the room one frame after the words and the photo. The drift comes to rest just before (`calm`). Whip on 61, black on 62.
- What had to give: the polaroid starts 5 reel frames earlier, the focus 9 earlier, and the way out overlaps the end of the label. The card enters 4 frames later than in v5; from 93 on it is the same.
Checked by tracking both films: room, words and photo move at the reel's speeds (photo settling 137 px a second against 139; way out 237-287 against 259-299).

v5, the wide one: re-laid for 1920x1080, not cropped. Every event is on the same frame as in v4, and the moves, words and timing are the same.
- Booth: the picture strip fills the height (x1.44), with 127 more px of it on each side. Kanye, the monitor, the keys and "From Rapping" sit 60 px further left,
  the bear, the polaroid and "jaw wired shut" 60 px further right. Past the photo's right edge the wall is his own shelves again, larger and out of focus.
- The bear: the wide frame shows his right side, which v4 hid, so `bear_matte.py` draws that outline by hand (the model cut into his head and kept a curtain and a sleeve).
- Card: x1.36, so the YouTube bar and the channel row are both in the frame. Counter: fills the width (x1.78), grid cell 5 px.
- Portraits: strip at full height; the red square is centred on (960, 564.5); the curves and the small text are spread out to the wide frame's corners.
- "Kanye / had / it all" and "until / 2022" are HTML in `compositions/open.html`, x1.44 like the picture.

v4, against the reels again: first whip smeared to pale streaks with the tile seam; second whip two frames, blown out, yellow burning through;
wider glow on the number; blacks behind the portraits down to the reel's (median 38, reel 34; was 66); caption type 41 -> 35 px (the reel's size next to its square).
`check`: 0 errors; the warnings are the reel's own word lengths and word positions.
