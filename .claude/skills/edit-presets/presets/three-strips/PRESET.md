# three-strips

Say "apply preset three-strips". The person is cut out at the centre on black. Three broad frames of their big moments arrive behind them, left to right, each on one vertically smeared frame, with their face in each strip sitting where it shows around the cut-out.

## Reference

- **Max Verstappen reel**: https://www.instagram.com/reel/DPbJ6ANjaDW/ at 0.3-3.9 s (30 fps). He stands at the centre, seen from behind; frames labelled 2021 to 2024 arrive behind him, left to right.

## In our film

Max Verstappen opening v7: frames 184-216, "happened".

The demo clip on the board is cut from max-verstappen/edit/renders/max-open-v7.mp4, 6.1-7.23 s.

## Frame by frame

| When | What happens |
|---|---|
| 0 f | The cut-out alone on black: slowed to 0.6x, at 1.25x, standing on the bottom edge |
| 4 f | Left strip arrives on a smeared frame and settles on the next |
| 13 f | Middle strip |
| 21 f | Right strip, at brightness x0.86 against its white backdrop |

## The numbers

| | |
|---|---|
| Strips arrive | frames 188, 197 and 205 of the film: two on beats and one on a half-beat at 105.5 BPM |
| Cut-out | 0.6x speed, scale 1.25 |

## How it is built

Baked by scripts/build_open.py (frames 184-216). The centre is a cut-out video of a slowed shot. Each strip is a clip cropped to a tall frame and template-tracked on the face or helmet, so the subject holds its place in the strip. Each strip's first frame is smeared vertically, then it settles.

## For next time

- Three broad strips, not many thin ones.
- The person must be visible in every strip: place each face where the strip shows around the cut-out.
- No labels or year text on the strips.
- Where a strip's picture runs out beside the shoulders, fade it to black rather than smearing.
- Land the strips on the music's beats.

## The user's notes that shaped it

- "Make only three strips that are coming, and make only three broad strips that are coming. With Max Verstappen's photo video on the top, it should appear on his face. The background videos that you have aligned are not good. It's like Max Verstappen is not at all visible in the background." Three broad strips; each clip tracked so his face sits in the visible part of its strip.
- "I want one clip of him with the F1, that helmet, out of the race car one, and the one lifting the trophy, so that makes three." The flag, the helmet and the trophy.
- "Max Verstappen at the center, and 2021, 2022, 2023, 2024, like the frames come in, but not ... written" No year labels.

## Inputs a new edit swaps

- A shot of the person to cut out for the centre
- Three clips of their moments, each with the face clear
- The three frames the strips arrive on

## Files

- `max-verstappen/edit/scripts/build_open.py`
- `max-verstappen/edit/notes/OPENING.md`
