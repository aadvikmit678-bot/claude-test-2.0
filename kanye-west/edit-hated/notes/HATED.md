# "This is the most hated man … stadiums packed worldwide"

Version 2 is in the film from v14 on (324 frames, 10.8 s). Version 1 (v13, 360 frames) is described below it; its scripts stay as they are, because the master prompt's tables are read out of them.

## Version 2 (24 December)

The user on version 1: "This star is not at all, not at all like reference … the motion blur, the bl[urr]iness of the video, the background. What the fuck is the background? I told you to use concert background as it is original as the background … use good images of Kanye West … why is that Kanye West image after the animation zooming in … the reference has like a continuous fast paced motion … use more videos of Kanye West, latest Kanye West videos of interviews and everything, not very old". Read against the reel again, frame by frame, scene by scene, side by side.

| What was wrong in version 1 | Version 2 |
|---|---|
| The ground: a crowd so dark and blurred that it was grey mush | his stadium show as it was filmed, black and white, at its own light: the globe and thousands of phone lights behind the card (Madrid, 26 at 1.4-3.0 s, at half speed), the spotlights behind "music [card] industry" (26 at 33.7 s). Only a little out of focus and grained, so that the card stands in front |
| Old still pictures (2005-2009) | every picture is a moving clip: The Download (2024), X17 (2022), Drink Champs (2021, 2022), Joe Rogan (2020), Fast Company (2019), his walk to the stage (posted by himself, July 2026), the 2026 shows. The first frame: he looks into the lens |
| "music industry" hung through a pause of the voice while its picture slowly grew: 37 frames | the reel's length: the card stands for a breath, swells in the reel's eleven frames with its blur and is gone with the flash (29 frames). The picture: him in orange on the 2026 stage, the light coming up as it swells |
| Three pauses in the voice (.52, .45, .53 s) let the picture wait | cut by 13, 11 and 12 frames (`film/cut_vo6.py`); the whole film behind it moves 36 frames up |
| The wall of thumbnails had no head | round picture, name, lines and button at the top, as in the reel's first frames; larger columns |
| 2004 music-video shots on "college dropout" | he walks towards the camera through the crowd, the lit globe behind him: the composition of the reel's own shot; then talking with his hands in front of trees, like the reel's second one |
| In the pushed-in walls the outer pictures showed bodies without heads | every wall clip is kept whole and aimed (`seen`, `aimed` in `scripts/build_v2.py`): his face, the shoe or the stage stands in the middle of what can be seen of its cell |

- Run in this order: `scripts/prep_v2.py WORK`, `scripts/build_v2.py WORK OUT_DIR`, `film/cut_vo6.py`, `scripts/sound_v2.py SHUTTER.wav`. Moves, type sizes, flashes and lens are version 1's, which had been measured on the reel.
- Movement from frame to frame, measured on both: median 7.1 of 255 a frame here, 6.2 in the reel; nothing stands still for more than a tenth of a second (.33 s in the reel).
- **Reel 24 (Mexico City) is left out on purpose:** its own caption says that some of its shots are AI-made. The bird over the crowd in 26 (21.3 s on) is an effect too; the crowd shot stops before it.
- The white studio (X17) is filmed against the light: his face is lifted and the walls are held down (`ROOM`). Nothing else about him is changed.
- Channel marks (Fast Company, WorldStar, Revolt, Forbes, The Download) are outside every crop.

## Version 1 (film v13)
360 frames, 12 s, the start of the film from v13 on, over the user's new recording of these lines (`assets/audio/vo-new.mp3`). Asked for as "the exact same start" as reel DhOLgC5NHF6: "the same smoothness, the same exact everything", with his "black-and-white concert with a bit of a very subtle, less-opaque, grainy texture" behind it, so "that the front part is the main focus".

| Frame | Spoken | On screen | In the reel |
|---|---|---|---|
| 0 | This is the most hated man | the picture falls back to a card, 15 portraits of him change on it; "This is" left, "THE MOST" with its arrow right, "HATED MAN" in yellow under it, each word blinking in from a bar | "This [card] LAWYER GIVES MILLIONS" |
| 52 | in the / music industry | a small word on black, then "music [card] industry": the 2009 VMAs, held, the card swelling | "of", "legal [card] advice" |
| 98 | Kanye West | a wall of thumbnails of him running up under the name | "free" |
| 144 | a college dropout who | one word on black, then him in 2004, talking straight into the lens, two shots | "and", "he's the closest guy we have" |
| 180 | built a $2 billion empire | nine pictures arriving one after another around the words, all from one film (Forbes): him close, and the sea of shoes | "a real life [wall] Harvey Specter" |
| 258 | Music, fashion, stadiums packed | the wall pushed in, one word at a time, its pictures changing to fit the word | "Because while every other lawyer" |
| 333 | worldwide | everything leaves; the word, him on the globe faintly behind it | "billboards" |

- **The pictures** (24 December, the user on the first version: "The first photo of Kanye that you have used, this is very bad", "Use good footage"): the reel shows sharp professional photographs, nearly always a face, large and lit, in one grade. So every Drive film was searched for its sharpest large faces (a face detector over 5 hours of footage) and only those are used. The portraits come out of the films at full size (`scripts/prep_faces.py`): file 02 prints a dot screen over its photographs and stands him in front of a painted wall; the dots are a regular grid and are filtered out exactly (`lib/descreen.py`), he is cut out (`lib/cutout.py`) and stands on a plain studio backdrop like the lawyer. Faces fill 50-70 % of the card's height, as in the reel. The "Power" still and all phone footage are gone.
- The reel is 1440x1080 at 24 fps, ours 1920x1080 at 30: heights 1:1, places across the frame x 4/3, its frames run .8 for each of ours. Moves are read off its frames and drawn with the same open shutter (`lib/reel_look.py`, shared with `edit-polo`).
- **Type** was fitted to the reel's letters: Nimbus Sans Regular with a hair more weight for the small and yellow words, Bold for the words on the walls. Sizes are in the script.
- **The glow on the outer letters** ("LAWY**ER**") is the reel's lens, not a text effect: everything goes out of focus with its distance from the middle, sharp to 330 px, full at 780, an 8 px blur worked out in linear light, which is what makes white letters spill light. Measured on four of its words; ours are within a few levels of it beside every letter (`near_middle` in `lib/reel_look.py`). A plain blur of the same width gives half the glow and grey letters. The wall of thumbnails has the lens too; the two walls of nine pictures have none, they are sharp to the edge of the frame.
- **Ground:** his black and white show (file 26, a crowd with its hands up in front of one light), out of focus, fine grain, in slow motion; lit in the middle and falling to nearly black in the corners by the curve measured on the reel's blue. Single words ("in the", "a") stand on pure black, as in the reel.
- **Flashes:** two frames at every change of scene, as in the reel. The last one (359) leads into the user's own clip, "until 2022, when he lost all of it".
- **Sound:** air when the card drops back, dry ticks while pictures flicker, a shutter on the flashes. No hits, no music.
- **Care:** portraits and shots come from the Drive films (tables in `scripts/prep_faces.py` and `scripts/prep_hated.py`, run in that order); logos and burnt-in captions are cropped out; no cut inside a shot. Nothing about him is changed: only backdrops behind cut-outs, and the films' colour casts taken back.
