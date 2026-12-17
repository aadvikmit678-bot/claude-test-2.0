# dressed-photo-grid

Say "apply preset dressed-photo-grid". A 3 x 3 grid pulls back about its middle cell while its cells fill in reading order, each white, then negative, then its picture; two words land in the middle as a bloom and then sharp in a soft halo. A rectangle flash carries it into the next shot.

## Reference

- **MuhammadAli reel**: https://www.instagram.com/reel/DgGB0i9znBM/ at 0-1.2 s (29.97 fps). The opening: a 3 x 3 grid of thin lines on black, the cells filling one a frame while "In" and "2018" bloom in the centre.

## In our film

Palmer Luckey v18: frames 110-119 at 24 fps, "dressed like".

The demo clip on the board is cut from the posted Palmer Luckey film, 3.23-6.7 s.

## Frame by frame

| When | What happens |
|---|---|
| 0-9 f | The grid pulls back about its middle cell: 1.0, .9835, .9595, .944, .934, .910, .897, .882, .874, .861 |
| cells | They start on frames 0, 1, 2, 2, 3, 4, 5, 6, 7 in reading order: white, then negative, then the picture |
| 1 f and 7 f | "dressed" and "like": one frame of bloom, then the word sharp in its halo |
| 10 f | The rectangle flash: light grey panels over the new frame, the first two tinted teal |

## The numbers

| | |
|---|---|
| Grid | 3 x 3, grey lines 3 px (#bcbcbc), on black #050506 |
| Pull-back | 1 to 0.861 in 10 frames at 24 fps |

## How it is built

Scene s2() in palmer-luckey-2.0/tools/scenes2.py, on the branch claude/palmer-luckey-session-2.0. The grid is a camera group scaled in steps at the reference's own rate; cells are images or short clips; the bloom and the halo are baked images under live text. The demo is the whole line: the grid is at 1.5 s.

## For next time

- The walk before it stays a normal video of him with the spread caption.
- Each cell is white for a frame, negative for a frame, then its picture.
- The typography stays the same whichever picture follows the flash.
- Every caption line sits inside x 240 to 1680.

## The user's notes that shaped it

- "Don't change the typography in any 3. Typography should be original only" The line's type is the same in all three versions of the frame that follows.

## Inputs a new edit swaps

- Nine pictures or short clips of the person
- The two words and their frames
- The shot that follows the flash

## Files

- `palmer-luckey-2.0/tools/scenes2.py (s2), branch claude/palmer-luckey-session-2.0`
- `palmer-luckey-2.0/tools/prep7.py, the same branch`
- `palmer-luckey-2.0/SPEC.md, the same branch`
