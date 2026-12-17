# cutout-paper-border

Say "apply preset cutout-paper-border". A hard cut tight on the person; the picture pulls back while they flash solid white; a rough white paper border draws on around them; then a hard punch-in with the room blurred and the cut-out sharp, sliding left.

## Reference

- **XLIDES reel**: https://www.instagram.com/reel/DgaMJS5TfRB/ at 0-2.33 s (18 fps). The portrait pulls back while the man flashes solid white on f1, f2, f4 and f5; a paper border draws on over f17-f23; a hard punch-in x1.645 at f25; a 470 px slide left; a negative frame at f41.

## In our film

Max Verstappen opening v7: frames 40-78, "nobody had won more in".

The demo clip on the board is cut from max-verstappen/edit/renders/handoff/cutout-effect-reference.mp4.

## Frame by frame

| When | What happens |
|---|---|
| 0 f | Hard cut to the photo, tight on the face (x1.709 on the pulled-back picture). It pulls back about the face: scale 1 + 0.709 e^(-t / 0.28 s) |
| 2-4 and 7-9 f | The person flashes solid white, glowing into the room |
| 10-17 f | The paper border draws on: 16 px of paper, a scissor-cut polygon with jittered corners |
| 19 f | The hard punch-in (x1.35 on the pulled-back picture): the person large, right of centre, the room blurred, the cut-out sharp |
| 19-36 f | The picture slides 264 px left, easing out (time constant 0.3 s) |
| 37-38 f | The negative of the pulled-back picture, then the cut |

## The numbers

| | |
|---|---|
| Cadence | 18 fps steps in a 30 fps film |
| Pull-back (reference) | scale(t) = 0.585 + 0.415 e^(-t/0.28 s) |
| Border | 16 px white paper (about 20 px in the reference), jittered corners |
| Punch-in | x1.645 in the reference; x1.35 on Hamilton (HAM_PUNCH_S 2.4) |
| Slide | 470 px of 1920, or 264 px of 1080; time constant 0.3 s |
| Wide framing (Hamilton) | HAM_WIDE = (1.62, (540, 612)) |
| Border ends (Hamilton) | HAM_BORDER_ENDS = ((110, 935), (600, 805)) |

## How it is built

Baked in Python at the reference's 18 fps cadence inside a 30 fps film. One class composes every frame from three inputs: the photo, a cut-out matte of the person, and an outline polygon for the border.

Palmer edit: class Intro in palmer-luckey/edit/scripts/build_l11_l29.py, on your Zuckerberg image. Max edit: class HamCut in max-verstappen/edit/scripts/build_open.py, on Lewis Hamilton in your group photo, with the matte made by scripts/ham_cutout.py. The words are HTML text on top.

## For next time

- Draw the border only where you mark it. On Hamilton it runs from his right elbow, over his head, to the hand on the armrest: not round the body, the legs or the helmet.
- Fit the cadence to the words: the tight cut on the first word, the border on the second, the punch-in on the third.
- Keep the face and hands above the caption line through the tight start, the pull-back and the punch-in.
- No dark oval or vignette on the room.
- In a group photo, take the neighbours out of the matte by colour, and check the edges up close.
- It is the one place a photo is allowed: the image you supply.

## The user's notes that shaped it

- "I want you to do this effect on Lewis Hamilton, the one that you did on Mark Zuckerberg. At 21, this exact same flash. Lewis Hamilton, you don't need to be like Max Verstappen, but the flash and the border lines, and then cut to this, zoom to this, like this exact same." The Zuckerberg class was ported to your group photo at the same 18 fps cadence, fitted to "nobody had won more in".
- "This white lining, I only want where I have marked the blue line, not full body or full cutout of him. Only the upper head and arm part." The border runs from his right elbow, over his head, to the hand on the armrest.
- "this black oval shadow wherever it is remove absolutely" No vignette on the room, in either version.

## Inputs a new edit swaps

- The photo
- A cut-out matte of the person (remove-background, then cleaned with a traced outline and colour keys)
- The outline polygon, and where the border starts and ends
- The wide framing and the punch-in scale
- The three words and their frames

## Files

- `max-verstappen/edit/scripts/build_open.py (class HamCut)`
- `max-verstappen/edit/scripts/ham_cutout.py`
- `max-verstappen/edit/assets/img/paddock-ham-matte.png`
- `palmer-luckey/edit/scripts/build_l11_l29.py (class Intro)`
- `palmer-luckey/edit/notes/REFERENCE-ANALYSIS.md`
- `max-verstappen/edit/notes/OPENING.md`
