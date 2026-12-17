# dangerous-hero-word

Say "apply preset dangerous-hero-word". The hook of the Palmer Luckey edit: his portrait resolves out of a pixel mosaic, chunky pixel words stack up beside him, the hero word flashes as a white silhouette, then lands stretched tall behind his cut-out and snaps down in steps. The line finishes as a label and a headline with a highlight sweeping across it.

## Reference

- **GTA 6 leak reel**: https://www.instagram.com/reel/DgrNN8aPHGM/ at 0-1.63 s (24 fps). The hook: pixel mosaic portrait, chunky words stacking, glitch panels, a white silhouette alternating with the word stack, the hero word landing stretched.
- **GTA 6 leak reel**: https://www.instagram.com/reel/DgrNN8aPHGM/ at 1.29-3.38 s (24 fps). "sold 53 Million copies": the glitch slice, the label box, the grey card, the white frame, the lockup pulling back.

## In our film

Palmer Luckey v18: frames 0-74 at 24 fps, "This is the most dangerous man in Silicon Valley".

The demo clip on the board is cut from the posted Palmer Luckey film, 0-3.2 s.

## Frame by frame

| When | What happens |
|---|---|
| 0-6 f | The pixel mosaic resolving on twos; the clean shot from frame 7 |
| 3, 10, 13, 15 f | "this" drops from the top edge, "is" enters from the right, "the" is appended, "most" rises from below oversized and settles |
| 12, 15, 16 f | One-frame glitch panels: grey with a white dot cluster, near-white, white |
| 21, 23 f | The hero word flashes as a white silhouette over the shot; the stack is gone at 21 |
| 25 f | The pixel silhouette of the word |
| 26-29 f | The hero word behind him, 2.1x tall, held |
| 30-32 f | 1.25x, then at rest |
| 37-41 f | A glitch slice, the "man" label box, a square greyscale card, a greyscale frame, an overexposed white frame |
| 42-70 f | A plain cut to the second shot; "man", "in", "Silicon Valley" written on it, with a difference rectangle sweeping across the last two words |
| 71-74 f | A white, black, white, black strobe into the next line |

## The numbers

| | |
|---|---|
| Grid | 24 fps layout, rendered at 60 fps |
| Type | Helvetica Neue Medium, #F7F8F3, hero words at -0.068 em |
| Stretch on entry | scaleY 2.1 for 4 frames, 1.25 for 2, then 1.0 |
| Word stack | three lines centred on x 1455, top y 70, 40 px gap, 12 px lead |
| Headline | 150 px; label box 90 px text, padding 12 px top and 30 px sides |
| Grounds | black #08090B, paper #F0EFEB |

## How it is built

Scene s1() in palmer-luckey-2.0/tools/build.py, on the branch claude/palmer-luckey-session-2.0. It is laid out on the reference's 24 fps grid and rendered at 60 fps. The mosaic and the shots are baked clips; the word stack, the hero word and the labels are HTML and images. The hero word sits between the background plate and a cut-out video of him.

## For next time

- The glitch on the portrait ends early: mosaic for 6 frames, clean from frame 7.
- No zoom-out of the word stack, and it does not come back.
- The hero word leaves on a normal cut: no black frame, no fly-away.
- "man in Silicon Valley" pulls back while it is said, over the video.
- No zoom, push or pan of our own on footage; no grain; no commas or full stops.
- Caption words cut in on one frame, two frames before they are said.

## Inputs a new edit swaps

- Two shots of the person: one for the hook, one to cut to
- A cut-out video of them for the first shot
- The hero word, the stacked words and the headline
- Word times from forced alignment

## Files

- `palmer-luckey-2.0/tools/build.py (s1), branch claude/palmer-luckey-session-2.0`
- `palmer-luckey-2.0/SPEC.md, the same branch`
- `reel-analysis/gta6-leak-mmh-style/ANALYSIS.md`
