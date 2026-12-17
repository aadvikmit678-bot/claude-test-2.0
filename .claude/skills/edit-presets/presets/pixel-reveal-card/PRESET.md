# pixel-reveal-card

Say "apply preset pixel-reveal-card". A card on white reveals in hard-edged mosaic blocks from one corner, with a lead-in line and a title sliding past on one camera move, then burns out to white.

## Reference

- **Floww: pixel reveal**: https://www.instagram.com/reel/DeRssdegQgm/ at 0-3.5 s (30 fps). The demo. The After Effects tutorial follows at 3.5-28 s.

## In our film

Palmer Luckey v5: L05, "Now his weapons company is worth 61 billion dollars".

The demo clip on the board is cut from palmer-luckey/edit/renders/l05-worth-v5-montage.mp4.

## Frame by frame

| When | What happens |
|---|---|
| 0.10-0.8 s | The reveal: 55 x 55 binary blocks from the bottom right to the top left; the threshold halves every 0.21 s; the front is ragged |
| 0-1.5 s | Camera move 1: exponential ease-out, 629 px left |
| then | Camera move 2: power2 in-out, 200 px over 0.65 s |
| words | Each word arrives very light, thin and slightly wide, and settles to black Medium in 0.18 s |
| exit | An exposure burn at about 21 stops a second: bright areas clip first, gone in 0.37 s, with an exponential push-in |

## The numbers

| | |
|---|---|
| Card | 3:2, 848 x 565, centred at y 540, white ground, no shadow, no rounded corners |
| Blocks | 55 x 55 over the card (15.4 x 10.3 px), hard-edged |
| Exposure key | -2.53 to +5.51 over 1.57 s, linear |
| Title | Inter Medium 93 px, 60 px right of the card; the figure in Bold |
| Lead-in | 54-58 px, -0.08 em, 20 px left of the card |
| Motion blur | 180 degree shutter |
| Grain | static, baked: about 11 levels in darks and mids, 1.5 in highlights |

## How it is built

The After Effects recipe (Gradient Ramp, Turbulent Noise, Mosaic 55 x 55, Exposure and Posterize as a luma matte) rebuilt as a seekable canvas matte in compositions/l05-worth-montage.html. The card's footage, its grain and the exposure burn are baked by scripts/build_l05_montage.py; the canvas draws only the reveal matte and the white margin.

## For next time

- Clips in the card, not a photo; every clip visibly moving, at its own normal speed.
- No rocket, no plain landscapes, no dark windscreen shot.
- Time the cuts to the voiceover's words and check them against the waveform. The transcript had merged the last two words.
- The key figure goes in bold.
- Bake the grain into the footage; the media-treatment grain cannot reach the reference's texture.
- When the scene is nested in a film, subtract the host's start from the canvas time, or the reveal is skipped.
- Start the scene's host on a whole frame.

## Inputs a new edit swaps

- Five or six clips with a clear moving subject, cut on the words
- The lead-in line and the title; which words are bold
- The word times, checked against the waveform

## Files

- `palmer-luckey/edit/compositions/l05-worth-montage.html`
- `palmer-luckey/edit/scripts/build_l05_montage.py`
- `palmer-luckey/edit/notes/L05-pixel-reveal.md`
- `palmer-luckey/edit/notes/l05-montage-edl.json`
