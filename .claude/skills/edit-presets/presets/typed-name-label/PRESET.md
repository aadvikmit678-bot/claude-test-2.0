# typed-name-label

Say "apply preset typed-name-label". A person's name and role type in on pale boxes beside them, after a one- or two-frame white-silhouette flash of the person.

## Reference

- **XLIDES reel**: https://www.instagram.com/reel/DgaMJS5TfRB/ at 0-2.33 s (18 fps). A white name label types in at the left of the subject: the name in black on a white box, the role smaller on a second box; complete by f6.

## In our film

Palmer Luckey v3: Mark Zuckerberg, Palmer Luckey and Peter Thiel.

The demo clip on the board is cut from palmer-luckey/edit/renders/l11-l29-v3.mp4, 12.3-14.3 s.

## Frame by frame

| When | What happens |
|---|---|
| 0-1 f | A white-silhouette flash of the person |
| 1-6 f | The name types in on its box, then the role on a second box |

## The numbers

| | |
|---|---|
| Typing | about two letters a frame, then one; complete in about 6 frames at 18 fps |

## How it is built

The label is baked with the footage by scripts/build_l11_l29.py: black tight grotesk on white boxes, about two letters a frame and then one. It rides with the picture when the picture moves, and it inverts in a negative frame.

## For next time

- No punctuation in the label: "CEO of Facebook", not "CEO, Facebook".
- A short caption can share the label's line on the right, following its height.
- Keep the captions clear of the label while it is up.

## Inputs a new edit swaps

- The name and the role
- The person's cut-out matte, for the flash

## Files

- `palmer-luckey/edit/scripts/build_l11_l29.py`
- `palmer-luckey/edit/notes/L11-L29.md`
