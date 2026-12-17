# look-gta-leak

Say "apply preset look-gta-leak". The first 30 seconds of the Palmer Luckey edit, in the GTA-leak reel's style: every phrase gets its own device, most of the film is graphics on flat black or paper, type is the protagonist, and arrivals stretch and snap with no overshoot.

## Reference

- **GTA 6 leak reel**: https://www.instagram.com/reel/DgrNN8aPHGM/ (24 fps). The whole reel is the look: measured frame by frame in reel-analysis/gta6-leak-mmh-style/ANALYSIS.md.

## In our film

Palmer Luckey v18: 0-32.4 s, lines 1 to 10.

The demo clip on the board is cut from the posted Palmer Luckey film, 0-32.4 s.

## The numbers

| | |
|---|---|
| Type | Helvetica Neue Medium, #F7F8F3 |
| Spread captions | 78 px, -0.06 em, baseline y 568, x 240-1680 |
| Hero words | 290-450 px, -0.068 em |
| Grounds | #08090B and #F0EFEB |
| Master | -14 LUFS, -1 dBTP |

## How it is built

Typography: Helvetica Neue Medium for everything, #F7F8F3. Spread captions at 78 px, -0.06 em, on baseline y 568: the line is laid out once across x 240 to 1680 and each word cuts in at its place, full strength, 2 frames before it is said. One hero word a line (290 to 450 px, -0.068 em) that resolves from pixel blocks in three frames or lands stretched and snaps down in steps.

Motion: the picture changes on the words, not the beat. No zoom, push, pull or pan of our own; footage holds its frame. Laid out on a 24 fps grid and rendered at 60 fps; motion blur only on fast moves. Single-frame flashes: white, black, negative, desaturated, overexposed.

Texture: grounds are black #08090B and paper #F0EFEB. No grain anywhere. Cut-outs carry a 14 px yellow stepped outline. Selection boxes are a 2 px white outline with 16 px square handles.

Sound: music ducked 9 dB under the voice by its envelope; effects sparse, about one every 3 seconds (a click when a card lands, a whoosh on fast moves, a glitch tick, one boom on the name); mastered to -14 LUFS, -1 dBTP.

## For next time

- No zoom, push or pan of our own on footage.
- No grain. No channel bug or burned caption on screen. No commas or full stops in captions.
- A picture never changes more than 200 ms away from a spoken word, except one-frame punctuation.
- Video first; photos only where no video exists.
- Word times come from forced alignment, not a transcript.
- Render in SDR; tone-map any HDR source first.

## Inputs a new edit swaps

- The script and the voiceover
- Footage of the subject for every line
- Word times from forced alignment

## Files

- `palmer-luckey-2.0/SPEC.md, branch claude/palmer-luckey-session-2.0`
- `palmer-luckey-2.0/tools/, the same branch`
- `reel-analysis/gta6-leak-mmh-style/ANALYSIS.md`
