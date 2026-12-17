# slide-in-key-word

Say "apply preset slide-in-key-word". A big key word enters as a bright horizontal streak with a red fringe, slides about 400 px while it sharpens, then keeps drifting slowly.

## Reference

- **Supreme brick reel**: https://www.instagram.com/reel/DgieC1bTTP_/ (24 fps). Big key words, 250 px class: a bright streak with a red fringe on the first frame, a 400 px slide left that slows and sharpens over about 5 frames, then a drift.

## In our film

Palmer Luckey v3: "$2 billion", "weapons" and "Zuckerberg".

The demo clip on the board is cut from palmer-luckey/edit/renders/l11-l29-v3.mp4, 2.4-4.65 s.

## Frame by frame

| When | What happens |
|---|---|
| 0 f | A bright horizontal streak with a red fringe |
| 0-5 f | Slides about 400 px, slowing and sharpening |
| after | A slow drift to the cut |

## The numbers

| | |
|---|---|
| Size | 250 px class, semibold |
| Slide | about 400 px over about 5 frames |

## How it is built

HTML text in the L11 to L29 caption generator (scripts/l11_captions.py), used on three words of the section: the figure, the turn and the question. The small words around it keep the one-frame bloom.

## For next time

- Keep it for the few words that carry the line; everything else uses the small caption style.
- It keeps drifting after it lands; nothing sits dead.

## Inputs a new edit swaps

- The word and its frame

## Files

- `palmer-luckey/edit/scripts/l11_captions.py`
- `palmer-luckey/edit/notes/REFERENCE-ANALYSIS.md`
