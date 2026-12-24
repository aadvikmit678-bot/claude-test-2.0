# MASTER PROMPT: bring this video to the level of the last Kanye West film

> **For you, the person.** Put the folder `edit-pack` into your project folder. Fill in section 0. Then tell your AI: *"Read edit-pack/MASTER-PROMPT.md and do what it says to this project."* You can also paste this whole text into the chat. Without the folder it still works; the AI then has only the numbers, not the files.

---

## 0. This project

```
Project folder, and what it is built with:   (HyperFrames, Remotion, After Effects, Premiere, CapCut ...)
Script and voiceover file:
Format and frame rate:                       1920x1080, 30
Fonts and text colours:                      ALREADY DECIDED, see:
References, and for which line:              (link or file, from second ... to second ...)
Do not touch:
```

## 1. Your job

You are the editor of this project. The video works, but it looks amateur. Bring it to the level of the film this pack comes from: 85 seconds that went through 13 versions of an editor's notes. `edit-pack/look/` shows every effect of it frame by frame, and `edit-pack/look/film-v13-small.mp4` is the film.

1. **Fonts and text colours are decided. Do not change, add or suggest any.** This text only says where words stand, how tall they are on screen and how they move. "Height" is the height of a capital letter in pixels, so it holds for any font. "Light", "dark" and "accent" mean this project's own colours.
2. All sizes are pixels at 1920x1080. All times are frames at 30 a second (f0 is the first frame of a scene). At 60 fps double the frames. At 24 or 25 keep the time, not the frame count.
3. If two things disagree: the person's words win, then this project's reference, then this text.
4. Keep what already works. Never overwrite the person's own clips; make a new version beside them.
5. Work with your eyes. Before you build an effect, open its picture in `look/`. After you build it, make the same strip of your own frames and compare (`kit/check.py strip`). A script that runs without errors says nothing about how it looks.
6. Show nothing before section 12 passes.
7. Paths in this text start in the folder `edit-pack`. On Windows write `python` instead of `python3`.

## 2. What turned the film from amateur into good

These are real corrections, in the order of how much they changed. Check the project against every line first and write down which ones apply.

| It looked amateur because | What it became | Do this here |
|---|---|---|
| The pictures were weak: phone footage, dark stills, small faces. The very first picture was rejected as "very bad". | Five hours of footage were searched for the largest, sharpest, best lit faces. Only those were used. | The first frame is the best picture of the whole video. Search the footage with `kit/pick_frames.py`, then choose by eye. |
| Moves were guessed. They were too fast, too far, too smooth: "it's moving a lot". | Every move was measured off the reference, frame by frame, and played at its own speed. | Use the tables here or measure your reference. If a move is longer than your line, cut its quiet middle. Never speed it up. |
| Words bounced, zoomed, panned and stood somewhere else every time. | One place per scene. A word appears where it will stay. | Section 7. |
| Readability was bought with black shadows and glows behind the words. | All gone. The shot is chosen and cropped so that the words fall on a calm part of it. | No shadow, stroke, glow or dark box to rescue a word. On a nearly white spot the words turn dark. (The solid highlight box of scene 19 is a device of its own.) |
| Footage was zoomed and panned to make it "dynamic". | Footage plays as it was shot. Only cards, walls, pages and words move. | Take every zoom, pan and shake off the footage. |
| Logos and drawn graphics stood in for pictures. | A real clip that shows the thing. | For every logo or icon: find the clip. |
| Every line had a big effect. | A loud scene, then a quiet one. "Nike said no to royalties" is three plain clips and one line of text between two complicated scenes. | One device per line, at most. After two loud scenes comes a plain one. |
| Scenes were messy: five things at once. | One subject, one line of text, one calm ground, the ground dark and out of focus. | Count what moves at the same moment. More than two things: take one out. |
| The voice had pauses. | They were cut: .33 s here, .4 s there. | Cut every pause over .25 s that is not meant. |
| Scenes faded in and out. | Hard cuts, or a two frame flash. The film has one fade: its last line. | No fades, no dissolves. |
| Whooshes, booms and bubbly pops. | Dry ticks and a camera shutter, each on its frame. Often nothing. | Section 10. |
| Shots all had the same length. | They vary: 5, 4, 6, 3, 7, 3 frames in a fast run. | No two neighbours with the same length. |
| A dark oval lay round the picture. | The edges go out of focus instead. | No vignettes. Section 4. |
| Pictures from ten sources had ten colours. | One grade over all of them. | Section 4. |
| Channel logos, captions and watermarks were in the footage. | Cropped out or painted out. | Look at all four corners of every clip. |
| The start was slow. | Frame 1 is a bright, sharp picture with the first word already on it. | No fade from black, no title, no empty second. |

## 3. The order of work

1. **Voice.** Cut the pauses. Bring all recordings to one level and one tone. After this the voice does not change any more, and every frame number depends on it.
2. **Words.** Make a list: word, start in seconds, start in frames. Take it from a word by word transcript and check it against the waveform; transcripts are often two or three frames off.
3. **Plan.** One row per line of the script: what the sentence does, which device (section 6), which pictures, from which frame to which. Give each device to one line only, except full shots and flashes.
4. **Pictures.** For every row pick the pictures at full size. Reject anything soft, dark, small, with a logo you cannot crop, or used in the last ten seconds.
5. **Plain cut.** Hard cuts and captions only. Watch it once. If it is boring here, the pictures or the pace are wrong, and no effect will save it.
6. **Look** (section 4), then **joins** (5), **scenes** (6), **words** (7), **sound** (10).
7. **Checks** (12). Then show it.

**Which device for which sentence:**

| The sentence | Device |
|---|---|
| introduces a person | 1 falling card, 17 object burst |
| says how famous or how much | 3 thumbnail wall, 16 picture wall, 24 tilted wall |
| lists things | 5 and 6 wall of nine, 32 one giant word per place |
| names a sum or a number | 26 changing number, 19 highlight box |
| jumps in time | 9 white page, 30 pan and drawn circle, 27 huge word |
| tells of a loss | 8 memories that vanish, 28 shrinks onto a wall |
| turns ("not him", "but") | 13 card on the pale page, 25 spinning word, 22 light turns over |
| is about a product | 17 object burst, 18 letters that assemble, 20 hero object |
| breaks, destroys | 33 glass, 23 mosaic |
| is quiet or serious | 12 full shots, 34 last line |

## 4. The look on every frame

- **One grade.** For each clip: black at its darkest 1.2 %, white at its brightest .6 %, colour down by 5 %. Measure on the middle frame and use the same values for the whole clip, or it flickers.
- **Soft edges.** The middle is sharp, the outside is out of focus. For a picture that fills the frame: sharp inside an ellipse of 440 x 350 px (half axes) round the middle, fully soft outside 1040 x 830 px, a smooth step between. For a card or words round the middle: sharp to 330 px, soft from 780 px. Blur: sigma 8 px. **Work it out in linear light** (raise to 2.2, blur, back). That makes bright letters and lamps near the edge glow. A normal blur makes them grey.
- **Light at the edges.** A tenth darker at the very sides, a fifth in the corners. That is a real lens, and nobody should notice it. If you can see a ring or an oval, it is too strong: take it out.
- **Motion blur.** Everything that moves more than about 6 px a frame needs it: the average of 9 to 15 in-between positions, spread over 1.25 frames (shutter 450 degrees, or "full"). This is the "smoothness". Turn it off for things that only appear or change.
- **Card rims.** 1.3 px soft. A hard rim looks pasted.
- **Grain.** Very fine: 1 level of 255 on cards and dark scenes, 2 on old video footage. New on every frame. Last of all.
- **Texture for quiet clips.** A dot mesh, 6 px pitch, 45 degrees, 3.5 % strong (`overlay-dot-mesh.png`, multiply), and at the edges red 0.6 % larger and blue 0.6 % smaller than green.

## 5. Joins between scenes (`look/00-joins.jpg`)

- **A. Split flash**, two frames, only where the thought changes. On the last frame of the old scene: blur 10 px, and the left 66 % as a negative. On the first frame of the new scene: blur 18 px, the left 34 % normal, the rest blown out almost to white (12 becomes 28, 44: 123, 76: 190, 108: 238). Where the new scene is black, that part is one very light, cool white. Words that belong to the scene go through the flash with it, blurred and inverted; a small caption on a full shot stays sharp and keeps its colour. Sound: a shutter.
- **B. Hard cut with a breath of focus.** Cut. The second frame of the new shot is out of focus by 10 px, the third by 18 px, the fourth is sharp.
- **C. Negative strobe.** The last four frames of a scene as a negative: 100 %, 50 %, 0 %, 35 %. The next scene starts on 65 %.
- **D. Blink over.** A picture on a card changes in five frames: old picture negative, new picture negative, nothing, new picture negative, nothing, then the new picture.
- Everything else is a plain hard cut.

## 6. The scenes

Every recipe has its strip in `look/` under the same number. Times in brackets are places in the film. "Kit" is the building block in `kit/scenes.py`. All values per frame are in `data/motion-tables.json`; the easing is already in the numbers, so set them frame by frame and add no easing of your own.

**1. Falling card** (0:00, 53 frames, kit `OpeningCard`). A full frame portrait with the first word on it. Split flash on f1 and f2. The picture falls back to a small upright card, width x height: f0 1896x1079, f2 1848x1052, f4 1697x1004, f6 1461x926, f8 1197x843, f10 893x765, f12 655x686, f14 480x629, f16 413x605, f20 402x600, then slowly to 380x556. Its middle stays at 960, 543. Meanwhile the portrait on it changes on f4, 6, 10, 13, 16, 19, 23, 25, 29, 31, 35, 38, 41 and 45: fifteen portraits, hard cuts, gaps of two to four frames. The face always sits at 43 % of the card's height and fills 50 to 70 % of it. Ground: `crowd-dark-loop.mp4`. Words blink in left, right and below; a drawn arrow points from the card to the word on the right (on f18 and f20, then from f22).

**2. Word, picture, word** (0:01.8, kit `WordOnDark` and `SwellingCard`). First seven frames of pure black with one small word: a breath. Then the strongest picture of the video on a card that hangs almost still, 490x650 to 477x637 in twelve frames. When the second word is spoken, it swells under the shutter: 482, 500, 524, 546, 562, 575 px wide, 620 after twelve frames, 648x861 after 25. One word left, one word right.

**3. Thumbnail wall** (0:03.3, 46 frames, kit `ThumbWall`). Thumbnails as on a video site: 458x258, corners 14 px, five columns 479 apart, rows 403 apart, two lines and three dots under each, on near black. The wall shoots up and slows down: 117, 104, 92, 81, 72, 62, 56, 51, 49, 46 px a frame, 20 after one second, 1540 in all. Upright motion blur as long as each step. The name stands in the middle; second word added 13 frames after the first. The picture passing behind the name must be calm and dark there.

**4. Shot that swells in** (0:05, kit `FullShot(ramp=True)`). A person looks straight into the lens. The shot starts at 65 % of its size, mirrored outward to fill the frame, and swells: 75, 82, 87, 91, 93, 95 % ... 100 % after 17 frames, shutter open. A second, closer shot follows as a hard cut. The caption changes two frames before the cut.

**5. Wall of nine arrives** (0:06, 78 frames, kit `WallOfNine(settle)`). A 3x3 wall on black, pictures 661x372 with 6 px between them. The camera drops back: size 1.86 at f0, 1.75 f6, 1.48 f11, 1.30 f15, 1.16 f21, 1.05 f31, 1.0 from f45. The pictures come in this order: top left f0, top middle f6, top right f9, centre f11, bottom left f15, bottom middle f17, bottom right f21. Left and right of the centre stays black: the words stand there. **No picture just appears.** Each flickers for two or three frames: burnt out (darks to black, the rest white, orange or blue), pure black and white, a pale negative, or broken into blocks of the next picture. After that one picture changes every 3 to 10 frames, and once three of them together. All pictures come from one film with one light, and every second one is a close face. Edges stay sharp in this scene.

**6. Push into the wall** (0:08.6, 75 frames, kit `WallOfNine(push_then_back)`). The centre is black now and holds one word. The camera goes in: 1.06, 1.09, 1.15, 1.21, 1.26, 1.30, 1.34, then 1.40 f8, 1.44 f10, 1.52 f15, 1.57 f20, 1.63 f30, 1.67 f59. While it does, what is in each picture shifts towards the middle, so nothing important leaves the frame. The word changes on its spoken frame. The pictures around it change over the same seven frames, one after the other, to fit the new word. On the last word the camera drops back (1.61, 1.50, 1.38, 1.28, 1.21, 1.17 ...) and the pictures leave one by one, each burnt out for one to three frames first.

**7. Last word** (0:11, 27 frames, kit `LastWord`). Black, one word. A solid bar on f0, then the word, growing from 76 to 100 % until the cut: 80 f2, 83 f4, 87 f8, 92 f14, 95 f18. Behind it from f3 a faint black and white picture, at most 45 % bright; on f1 the same picture flashes burnt out.

**8. Memories that vanish** (0:12, 79 frames). The best idea in the film. A person seen from behind walks through a dark, empty hall. Around them hang about 14 small pictures of everything they had, 100 to 500 px wide, at different depths. Each comes up in four frames (25, 50, 75, 100 %), stays 15 to 30 and goes in four. New ones keep coming until the sentence turns ("when he lost"). From there none come, and the rest go out one by one. On the last word the hall is empty. The year comes in digit by digit, one every five frames.

**9. White page** (0:14.6, 45 frames, kit `WhitePage`). Nearly white, empty for three frames. The camera drops back: 1.75, 1.58, 1.36, 1.22, 1.13, 1.09, 1.06, 1.04 from f3 to f10, 1.0 at f14, then drifts to 1.04. Eight small cards, about 220x185, corners 13 px, turned between -3.5 and 4.3 degrees, stand round one line of text: middles at (321, 584) f1, (1523, 174) f3, (419, 892) f6, (1024, 231) f9, (554, 178) f12, (1387, 494) f15, (931, 878) f18, (1310, 797) f22. Each strobes in: empty grey card, picture, empty card, picture, one frame each. The way out: one card speeds off to the right, 6, 12, 20, 34, 56, 92, 160, 280, 480 px from f37 on, and the next shot comes in from the left.

**10. Word behind the person** (0:16, 59 frames, kit `WordBehind`). The person is cut out; a huge word (306 px high) stands between them and the wall. Put them on a letter in the middle of the word, so that the letters on both sides stay readable. The shot comes in from the left: 344 px, then a fifth less every frame. The word is there on one frame and moves with the picture. Two small lines sit on its shoulder and under it, in front of everything. Four hairlines (3 px) close in from outside the frame in six frames, creep, jump closer when the picture changes, and leave. If a shot is too short, slow it with optical flow, not by repeating frames.

**11. Tile spiral** (0:16.9, 10 frames). The shot behind the word changes in nine tiles (columns at 572 and 1288, rows at 364 and 764), clockwise from the top left, the middle last. One tile a frame: white, then half white over the new picture, then the new picture. The word does not move. The scene ends in the negative strobe (C).

**12. Full shots** (0:18.1, 77 frames, kit `FullShot`). Five shots of 21, 15, 15, 11 and 15 frames, cut on the words, plain or with the breath of focus (B), one split flash where the thought turns. One small caption in the middle that never moves. This is the default for everything between two big scenes. The pictures do the work, so every one has to be strong.

**13. Card on the pale page** (0:20.7, 37 frames, kit `CardOnPage`). A full shot falls back to a card on `page-pale.png`: .99, .97, .94, .91, .87, .84, .79, .71, .63, .59, .57, .56, .55 of the frame. A word rises on each side. The card blinks over (D) on f16 to f20 to the opposite picture, then grows: .56 f24, .60 f29, .66 f31, .70, .82, .91, .95, .98, full.

**14. Grid and polaroid** (0:22.9, 36 frames). A shot comes from 10 px out of focus to sharp in four frames. Nine white panes flash over it, a new one every two frames (bottom right, bottom left, top right, top left, bottom middle, right, left, top middle, centre), each at 100, 100, 75, 37, 17, 6 %. Then the shot drops into a white polaroid, 720x474 with a 621x326 picture. It arrives 1.29 times too large and settles in about ten frames. For the first four frames it is far over-exposed and light spills round it. The same shot stays behind it, black and white, blurred by 14 px, at an eighth of its light.

**15. Scrambled word** (0:24.7, 23 frames). White page, a 945x710 picture in the middle that glides in from 226 px on the right; its first four frames are smeared. Left word: three frames of solid bar, then the word. Right word: five frames of the wrong word in the accent colour that decays into signs ("A star", "* st>r", "* st'>}"), three frames of bar, then the right word.

**16. Picture wall round one line** (0:27.3 and 0:29.6, 44 frames). White wall. The whole sentence stands in the middle from the first frame. Round it nine moving pictures, slightly tilted, at different depths. The camera drops back: 1.85, 1.57, 1.44, 1.32, 1.24, 1.20, 1.16, 1.13, 1.11, 1.0 at f22; near pictures move up to 1.18 times as much, far ones .67. One picture lands every two frames, never twice on the same side, and burns in: white, then 170, 60, 12, 3.8 and 1.7 times too bright, then normal.

**17. Object burst** (0:32.6 and 0:34.7, 93 frames). `paper-warm.png`, a square portrait in the middle, 221 px wide, with four dots at its corners. On every spoken word the portrait changes and is a little larger: 221, 260, 313, 381 px. On the key word eight cut-out objects shoot out from behind it: .02, .23, .41, .51, .60, .68, .75, .82, .89, .95, 1.0 of their way and their size, then drift to 1.37 in 19 more frames. Four large ones (480 to 560 px) stop at the corners in front, four small ones (200 px) go behind; none lies flat, they lean 9 to 26 degrees. Shutter open, 14 samples.

**18. Letters that assemble** (0:35.7, 34 frames). White page. A row of products comes in from the top edge and one from the bottom edge, both blurred at the outside and still cut by the edge; after ten frames they only creep. From f3 on the words in the middle come in as single letters, in random order, some at 30 to 60 %, two or three frames per step, for twelve frames. Meanwhile the letters, first set far apart, close up to their normal distance (20 frames, slowing down). The page flickers softly between whites up to 5 % apart, a new one every two or three frames. The way out, four frames: tinted, tinted, only broken pieces, tinted in a second colour.

**19. Highlight box** (0:40.5, 29 frames). A product on the left, a solid box on the right, 957x185. Everything glides in from 230 px on the right as one piece and slows down over 28 frames. First the small line rises under the product, word by word, four frames apart, from 69 px below: 69, 69, 46, 46, 24, 24, 0, from 15 % to full. When it stands (f10), the box opens to the right: 2, 11, 11, 11, 23, 36, 36, 52, 52, 68, 68, 84, 100 % of its width, and uncovers the words that already stand in it. When the next word is spoken only the product is swapped; the words stay.

**20. Hero object between two huge words** (0:42.5, 26 frames). The object on a pedestal in the middle. Object and words start 1.25 times too large, smeared for four frames, settle in five, and creep back from there. Behind the object two huge words on one base line, one left, one right, both partly covered by it and cut by the frame. The second word comes hard on when it is spoken. Slips of paper fall in front and behind, strongly blurred.

**21. Same pose, new treatment** (0:43.3, 36 frames). Five versions of one portrait (colour, line drawing, silhouette against a light, x-ray, engraving), lined up to the pixel at the eyes and shoulders. Each stands for three to six frames. The change is a smear, never a dissolve: two frames of the old one and two of the new one, dragged into streaks of about 250 px. The caption stays sharp above it.

**22. Light that turns over** (0:44.5, 24 frames). A walking figure in black and white. The ground runs from white to black in three frames, stays black for four, runs back to white in four, stays for four, and so on. The figure and the words are always the opposite. After that harder: full negatives for one to three frames at uneven gaps, with one frame of sideways smear at each flip.

**23. Mosaic** (0:46.7, 8 frames). Squares of 160 px. One white square near the middle, then the patch grows outward unevenly. Every square is white for one to three frames, half white over the new picture for one, then the new picture. Faint grid lines while it runs.

**24. Tilted wall** (0:50.8, 21 frames). A thumbnail wall seen at an angle, with perspective, drifting very slowly; edges very soft; one small caption. Cut away from it. **Never zoom into one of its pictures** (tried, and rejected as "very bad").

**25. Spinning word** (0:52.5, 31 frames). Pale page. A word rises on the left on f1, one on the right on f3. On f11 the key word comes up in three frames, already turning: 3, 9, 18, 33, 54, 85, 137, 192, 246, 290, 312, 324, 334, 342, 348, 354, 357, 359 degrees, shutter open with 25 samples. From the tenth frame of the turn a strip of the next shot opens across it, turning with it: 3, 16, 24, 37, 56, 82, 117, 135 px high, 286 wide. It becomes the picture and grows to the full frame in twelve frames.

**26. Changing number** (0:57.2, 23 frames). The number stands in the middle and never moves. In 15 frames it shows 12 values: first far off, then round the truth, last the right one. Under it the picture cuts every two or three frames through close-ups of the thing that is counted. The number stops first, four frames later the pictures stop on a wide shot. One dry tick per change.

**27. Huge word slides in** (0:59.5, 24 frames). Pale page, a word three quarters of the frame wide. It comes from the left: 1435, 1268, 1101, 878, 650, 577, 516 px from its place, 409 f8, 324 f10, 180 f15, 88 f22. Short shutter, but 41 samples. No sound at all.

**28. Shot shrinks onto a wall** (1:01.8, 39 frames). A shot gets a light rim, about 12 px, and shrinks to 63 % in 18 frames, fast at first. Behind it a wall of thumbnails runs up, out of focus. The card blinks away: gone, negative, gone, one frame each. The wall is sharp now. On the next word a split flash turns it black and white.

**29. Band wipe** (1:11.3, 10 frames). Six level bands, 180 px each, from top to bottom, one after the other. A band is part grey, part white for a frame, then half see-through over the new picture, then the new picture. Fine grid lines stay in the new scene. Out again: the bands turn white from the top until the page is white.

**30. Pan and drawn circle** (1:12, 56 frames). One long line of type on paper, larger than the frame, comes from out of focus to sharp in ten frames. The camera goes along it in two jumps: four to six frames of pure sideways smear each, then 12 to 14 frames of rest. Then a hand-drawn ellipse goes round the last part in ten frames, clockwise from the top left. The line is uneven and runs past its own beginning.

**31. Page, box, flying paper** (1:13.9, 66 frames). The camera pulls back from the print in two steps: five frames of radial blur to the headline, ten frames of rest, five more frames of blur to the whole sheet, which stops on the left. Right of it a small line, under it a highlight box (19). Then one huge word, with a face in place of its round letter; its letters strobe in as in 18, in six frames, while the word shrinks from a fifth too large to its place. About twelve slips of paper cross in front and behind, strongly blurred. One sheet falls from above, out of focus, and covers the frame in four frames: that is the cut.

**32. One giant word per place** (1:16.5, 1:17.8, 1:18.9, 1:19.5). One word, stretched upright until it fills 55 to 88 % of the width and half of the height. It flickers on: two or three frames on, one off, one on, one or two off, then it stays. Behind it black and white footage of the place with very soft edges; it starts over-exposed and comes down to normal in 15 frames. One place, one word, one shot.

**33. Glass** (1:20.4, 8 frames). On the frame the word is spoken about fourteen cracks run from a point under it to the edges, all at once. The pieces between them shift a few pixels against each other until the cut.

**34. Last line** (1:24, 36 frames). Black. The whole line is laid out, then each word comes up in three frames where it stands, on its spoken word. No effect, no sound. Then the only fade of the film, seven frames.

## 7. Words: place and movement

### Rules

- One thought at a time: one to three words. The caption is not the transcript.
- A word is there on the first frame it is heard. One frame early or late is fine, three are not.
- **Lay out the finished line first.** Every word comes in where it will stand at the end. The line does not re-centre while it grows. (Exception: scene 3.)
- One base line per scene, and the same base line for all captions of the video.
- No bounce, no overshoot, no pop, no typewriter, no wave of letters, no turning. The only movement is a short glide to the left into place: 13 px for small words, 18 to 31 for larger ones, slowing down.
- A word leaves with the cut, hard. No fade out.
- Choose the crop so that the caption falls on something calm. Keep the eyes free.
- Small captions on full shots stay sharp through lens, blur and flash. Words inside a scene (beside a card, in a wall, behind a person) get the scene's lens, motion blur and flash.
- No commas and no full stops. Keep apostrophes, currency signs and the capitals of names.

### Where they stand

Middle or edge in pixels, base line in pixels from the top, height of a capital. `data/text-places.json` has the exact boxes.
Fonts differ in width. For small words keep the height given here. For the huge ones (10, 20, 27, 31, 32) keep the width and let the height follow, so that they fill the frame as they do in the film.

| Scene | Words | Across | Base line | Height |
|---|---|---|---|---|
| **Caption on full shots** (4, 12, 24, 28) | 1-2 words | middle 960 | 545 | 39 |
| 1 falling card | left word | right edge 722 | 561 | 39 |
| | right, upper word | left edge 1165 | 522 | 55 |
| | right, lower word | left edge 1167 | 610 | 59 |
| | key line under the card | middle 960 | 975 | 111 |
| 2 single word on black | | middle 960 | 560 | 55 |
| 2 word, picture, word | left / right | right edge 631 / left edge 1297 | 560 | 40 |
| 3 thumbnail wall | the name | middle 960 | 573 | 67 |
| 5 wall of nine | left cell / right cell | left edge 319 / left edge 1363 | 561 | 42 |
| 6 push into the wall | one word | middle 972 | 561, moves with the wall | 39 x the wall's size |
| 7 last word | | middle 960 | about 600 | 62 growing to 82 |
| 8 memories | small word / year below it | middle 960 | 473 / 620 | 40 / 140 |
| | three words of the end, spread wide | middles 540, 820, 1070 | 556 | 40 |
| 9 white page | one line | middle 855 | 554 | 105 |
| 10 word behind | the huge word | 244 to 1655 | 652 | 306 |
| | on its shoulder / under it | left edge 1125 / 244 | 414 / 758 | 63 / 69 |
| 13 pale page | left / right of the card | middles 214 / 1706 | 560 | 39 |
| 14 polaroid | alone / left and right | middle 960 / 393 and 1575 | 575 | 70 |
| 15 scrambled | left / right | middles 240 / 1667 | 566 | 50 |
| 16 picture wall | whole sentence, wide gaps (61 px) | middle 972 | 562 | 48 to 52 |
| 17 object burst | left, up to three short lines | right edge about 630 | 490, 562, 642 | 64 |
| | right, the key word | left edge 1137 | 551 | 83 |
| 18 letters | | middle 955 | 625 | 130 |
| 19 box | box / words in it | 760 to 1716 / left edge 838 | 489 to 674 / 633 | 125 |
| | small line under the product | middle 445 | 878 | 60 |
| 20 hero object | two huge words | 121 to 755, 1060 to the edge | 501 | 205 (small letters) |
| 22 light turns over | up to three stacked words | left edge 1472 | 330, 452, 570 | 50 to 90 |
| 23 left and right of a head | | 145 to 640, 1275 to 1750 | 430 | 130 |
| 25 spinning word | sides / key word | middles 299, 1680 / 960 | 566 / turns about 960, 543 | 50 / 135 |
| 26 number | | middle 960 | 640 | 211 |
| 27 huge word | | middle 968 | 690 | 306 |
| 29 two stacked words | left third | left edge 290 | 516, 672 | 155 |
| 30 long line | larger than the frame | runs through | 620 | 235 |
| 31 | small line / box | left edge 812 / 715 to 1618 | 392 / 447 to 637 | 62 / 130 |
| 32 giant word | one line / two lines | 55 to 88 % of the width | between 25 and 85 % of the height | fills it |
| **Quiet line on footage** (0:31) | whole line, one after the other | middle 960 | 966 | 76 |
| 34 last line | whole line | middle 960 | 575 | 76 |

### How they arrive

| | Movement | Used in |
|---|---|---|
| **Hard on** | Nothing one frame, everything the next. | all captions, 2, 3, 5, 6, 10 |
| **Bar, then word** | One or two frames of a solid bar in the word's colour: the word's own box, 8 px longer at the right, 3 px higher, 5 px lower. Then a frame of nothing, or not. Then the word. | 1, 2, 7 |
| **Glide** | Together with the two above: starts 13 to 31 px to the right of its place and slows down into it. The rest falls to a third every 6 to 15 frames. | 1, 2, 5, 6 |
| **Quarters** | 25, 50, 75, 100 %, in place. Quiet lines in thirds. | 9, 34, quiet line |
| **Rise** | From 113 px below: 95, 82, 72, 62, 56, 50 ... 8 px after 22 frames; 24, 72, 93, 100 % visible; upright blur of nine samples at first. | 13, 25 |
| **Negative block** | One or two frames as dark letters in a light block, then the normal word. | 8, 29 |
| **Digit by digit** | One digit every five frames, each up in four. | 8 |
| **Letters at random** | Section 6, 18. | 18, 31 |
| **Box opens** | Section 6, 19. | 19, 31 |
| **Wrong word, bar, right word** | Section 6, 15. | 15 |
| **Flicker on** | Two or three frames on, one off, one on, one or two off, on. | 32 |

If you animate words in HTML with GSAP: use `tl.set()` on exact frames for everything that is hard on, `expo.out` over 20 to 30 frames for the glide, and no `back`, `elastic` or `bounce` ease anywhere.

## 8. Backgrounds and assets

Everything is in `edit-pack/assets/`. `overview-1-stills.jpg`, `overview-2-clips.jpg` and `overview-3-clips.jpg` show all of it at a glance; `ASSETS.md` lists every file, what is on it and where the film uses it.

**For any video:**

| File | In the film | Use it for |
|---|---|---|
| `backgrounds/crowd-dark-loop.mp4` | 0:00 to 0:03 | the ground behind cards: a concert crowd, black and white, dim, out of focus, 6.8 s, loops |
| `backgrounds/spot-dark.png` | | the same light without the crowd, for any subject |
| `backgrounds/page-pale.png` | 0:20.7, 0:52, 0:59 | cards and dark words on a pale page |
| `backgrounds/wall-white.png` | 0:24, 0:27, 0:29 | picture walls |
| `backgrounds/paper-warm.png`, `paper-blue.png` | 0:32 to 0:35 | objects and portraits on paper |
| `backgrounds/globe-faint.mp4` | 0:11 | a faint picture behind one word |
| `backgrounds/overlay-dot-mesh.png` | 0:22, 0:31, 1:24 | multiply over quiet footage |
| `backgrounds/overlay-grain-1.png` to `overlay-grain-4.png` | | grain for tools without their own: overlay, 4 to 8 %, another one every frame, shifted |
| `sfx/` | everywhere | section 10 |

**About Kanye West only:** `photos/` (17 portraits, 1920x1080, with the place of each face in `faces.json`), `photos/square/`, `cutouts/` (people and shoes on a transparent ground, two of them moving), `thumbnails/` (35, with titles), `clips/` (graded, without words or effects). For a video about someone else take the recipe, not the picture. They come from the films in the person's Drive; that is also where the full footage is.

**A ground from your own footage:** `python3 kit/make_ground.py VIDEO SECOND ground.mp4`. Take a wide shot with one light and many small shapes and without a face. It should be noticed second, after the card.

**Choosing pictures**

- `python3 kit/pick_frames.py picks FOLDER_WITH_VIDEOS` finds the sharp, large, well lit faces in hours of footage and lays them on one sheet.
- Full frame: at least 1280 real pixels across. On a card or in a wall: 700. Enlarged phone footage and screenshots of screenshots are out.
- Within one scene all pictures come from one light: all studio, all stage or all one film.
- Every second picture is a face. In between: hands, things, places.
- The picture shows what the word says, at that word.
- Portraits cut out of a busy background stand on a plain studio ground. Do not change anything about the person.

## 9. Pace

Measured on the film: one hard picture change every .29 seconds (about 300 in 85 seconds), every .30 s in the opening, every .2 s in the fastest parts, every .5 s in the quiet ones. The longest stretch without a cut is 2.1 s; the picture itself moves in it.

- The first 12 seconds have seven different scenes, none longer than 2.6 s.
- A fast run of cuts never uses equal lengths.
- Cut on the word, not between words. Change the caption with the cut, or two frames before it.
- After a run of fast cuts let one picture stand for a second.

## 10. Sound

- The voice leads: about -14 LUFS for the finished film, peaks under -1 dBFS. The effects are far below it: 16 dB under the voice in the opening, 7 dB in the busiest part.
- Every effect lands on its frame: its loudest moment, not its start. A shutter on each split flash, a dry tick on everything that flickers, a short shutter on a word that blinks in. Ticks all have the same pitch, a hair left and right in turn.
- Air only under a real, large move (the card falling back, the push into the wall), low-cut at 160 Hz, softer than the ticks.
- Not in this film any more, at the person's wish: whooshes on small moves, drum-like hits in the opening, bubbly pops, anything under a quiet line. Silence is allowed.
- No music unless the person asks for it. If there is music, cut on it.
- `kit/sound.py` places the sounds in `assets/sfx/` on frames; `sfx/finished-tracks/` has three of the film's tracks to compare density and level.

## 11. Building it in your tool

- **With the kit (surest).** `pip install -r edit-pack/kit/requirements.txt`; ffmpeg must be installed. Put this project's font files and colours into `kit/style.json`. Run `python3 example_opening.py test.mp4 0 60` in `kit/` to see that it works (the first run takes a minute or two longer, because it unpacks the clips). Copy `example_opening.py`, change pictures, words and frames, render to an mp4 and lay that on your timeline as one clip. With the film's own fonts the kit draws the film's frames again: the average difference is about 1 of 255 levels.
- **HyperFrames.** Put the rendered scene in as `<video class="clip" muted data-start=".." data-duration="..">`. Plain shots and captions stay native, so their text can still be edited. Do not rebuild the lens or the flash with CSS filters. Run the project's own check afterwards.
- **Remotion.** The same: `<OffthreadVideo muted>` for baked scenes; captions as components that switch on `frame >= n`.
- **After Effects.** 32 bit, linear working space. Lens: adjustment layer, camera lens blur, feathered ellipse mask as in section 4. Motion blur on, shutter angle 450. Moves: one key per frame with the values of `motion-tables.json`, keys set to linear. Flash: two one-frame adjustment layers, masked at 66 % and 34 % of the width: invert, exposure.
- **Premiere, CapCut.** Bake the big scenes with the kit; do cuts, captions and sound by hand.
- `source/` has the scripts that drew the film. Use them for the scenes that are no block in the kit: 14, 15, 16, 17, 24 to 28, 34 and the quiet line have their code there. Scenes 8, 18 to 23 and 29 to 33 come from clips the person made; there is no code for them, only the recipe and the strip, measured on their frames.
- **Upright 9:16.** Never crop one format into the other. An upright opening that was cropped to wide had to be made again from the start. Lay every scene out anew: words and cards keep their size in pixels, walls stay three rows high and run out of the frame at the sides, captions stand at half the height, nothing important in the lowest fifth.

## 12. Checks before you show anything

1. `python3 kit/check.py VIDEO` (with the reference as a second file, if there is one): pace, longest rest, black frames, frozen frames, loudness, and a sheet of every half second. Look at the sheet.
2. For every effect: a strip of your frames under the strip of the model. Same positions, same number of frames, same blur, same flicker.
3. Every join frame by frame, three frames on each side. No black frame, no frame of the wrong shot.
4. Every word against the voice: list its spoken frame and the frame it appears on. Difference more than one: fix it.
5. Every picture at full size, all four corners: soft? logo? caption? already used?
6. Watch it once without sound: is it clear what it is about? Listen once without picture: any pause, click or doubled sound?
7. Watch the first two seconds ten times. They decide.

It is done when every line of section 2 is true for this video and nothing on the list below is in it.

## 13. Never

Vignettes or dark ovals. Shadows, strokes or glows behind words (the only shine a letter may have comes from the soft lens of section 4). Bounce, pop or overshoot. Zooms, pans or shake on footage. Fades between scenes. Two shots of equal length next to each other in a fast run. The same picture twice in ten seconds. Logos of channels or watermarks. A logo instead of a clip. Stock footage of money. Commas and full stops in captions. Whooshes for decoration. Low hits in the opening. Music that nobody asked for. A new font or a new text colour. AI pictures of a real person, or a real person put where they were not.

## 14. When you are done

Tell the person, in plain words: what changed, scene by scene, with times; which rows of section 2 applied; what you could not check (for example, sound you only measured); and one question at most, if a decision is really theirs.
