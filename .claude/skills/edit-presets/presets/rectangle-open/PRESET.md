# rectangle-open

Say "apply preset rectangle-open". The first second of the Palmer Luckey reel, rebuilt with video clips: the first shot comes up out of white, then rectangles of other shots punch in over it and swap every few frames, with a negative, a blow-out and a few one-frame glitch squares, all in black and white.

## Reference

- **Palmer Luckey reel (vertical)**: https://www.instagram.com/reel/DZnY8TWSZer/ at 0-1.27 s (30 fps). f0-3 the first photo out of blown-out white; f5-36 a rectangle about 800 x 1060 px punches in and swaps every 4-7 frames; f8-10 negative; f28-29 blow-out; f37 a hard cut.

## In our film

Max Verstappen opening v7: frames 0-39, "For seven years".

The demo clip on the board is cut from max-verstappen/edit/renders/max-open-v7.mp4, 0-1.34 s.

## Frame by frame

| When | What happens |
|---|---|
| 0-3 f | The first shot comes up out of white |
| 0-32 f | Background: one shot at half speed, full frame |
| 5-14 f | Top rectangle, shot 1; negative at frames 9-11 |
| 15-23 f | Top rectangle, shot 2 |
| 24-32 f | Top rectangle, shot 3; blown out at 31-32, running on into the full frame |
| 7-32 f | Lower-right rectangle, swapping at 14, 20 and 27 |
| 33-39 f | Full frame: shot 3 carries on |
| 5, 15, 24, 33 f | One or two glitch squares for one frame: black, white, or a piece of the next shot |

## The numbers

| | |
|---|---|
| Frame | 1080 x 1920, 30 fps, 40 frames |
| Rectangle (reference) | about 800 x 1060 px, upper middle |
| Look | black and white, grain, fine scanlines every 3rd row at -14 % |
| Caption on white | #E3121B |

## How it is built

Baked into one clip by scripts/build_open.py (frames 0-39). Each rectangle is a crop of a moving clip, swapped on its own beat. The glitch squares come from a fixed seed per frame, so every build is the same.

## For next time

- Video clips in the rectangles, never photos.
- No shot is in two rectangles at once.
- Keep the glitch squares light: one or two on a cut, one frame each. The first build had 54 glitch frames; you cut it to 9.
- The second rectangle sits diagonal to the first (top left, bottom right) and swaps between the first one's swaps.
- On a mostly white opening, set the caption in red so it reads.

## The user's notes that shaped it

- "I want the starting 1 second to have this effect, the exact same effect as the Palmer lucky video, exactly the same, but with videos, not photos, as they have done: the clips that we have." The reel's first second was measured frame by frame and rebuilt with the Hamilton clips.
- "at the bottom we can have, diagonally, one more square. If you see the reference video, at the start there are a lot of glitch squares" A second rectangle at the lower right, and glitch squares on the cuts.
- "You have put a lot, lot of that glitch rectangle effect. I don't want this much." Glitch frames cut from 54 to 9.
- "Remove this particular shot from the square for 7 years. Keep only the three that you have. Remove this. Extend the duration of the other three." Three shots in the top rectangle, each held longer.
- "for 7 years, we can make the caption red because it's on white" The opening caption is red.

## Inputs a new edit swaps

- One background clip and three clips for the top rectangle
- Three or four clips for the lower rectangle
- The frames the swaps land on, fitted to the words

## Files

- `max-verstappen/edit/scripts/build_open.py`
- `max-verstappen/edit/notes/OPENING.md`
