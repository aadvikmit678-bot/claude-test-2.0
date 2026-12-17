# look-dimon

Say "apply preset look-dimon". The Jamie Dimon edit: it plays as a motion-graphics documentary, not a slideshow of clips with text on them. A new picture every 1 to 3 words, halftone print textures, glow serif hero words, and set pieces such as the seal ring, the year roller and the echo word.

## In our film

Jamie Dimon v18: the whole film.

The demo clip on the board is cut from the posted Jamie Dimon film.

## The numbers

| | |
|---|---|
| Frame | 1920 x 1080, 30 fps |
| Ink | #FBF8EC; accent #E5381B |
| Documentary grade | contrast +0.16, saturation -0.2, warm +0.05, grain 0.12 |

## How it is built

Typography: Satoshi Bold 84 / 60 for the small line and Satoshi Black 160 for key nouns; Instrument Serif 128 for serif words in a line, 236-300 for hero words, 250 for names; Satoshi Black 330 for year rollers. A sans word blurs in from 16 px over 0.24 s; a serif word gets a white box flashing for 2 frames where it will land, then writes on; a hero word starts blown out and turns crisp. Each line slides to stay centred as its words land.

Motion: hard cuts on the spoken word, 0.05 s early, with one- or two-frame negative flashes on cuts that change world. One slow push a shot (1.00 to 1.025), or a hard punch-in that is a one-frame set, never eased.

Texture: the footage is the ground; dark set pieces use near-black #070707 under a halftone print. Every scene carries halftone grunge and halftone paper. Ink is warm white #FBF8EC; red #E5381B is kept for the marker and the data page.

Sound: no sound effects.

## For next time

- No pop, bounce or slide-up text.
- No tilts or slides between shots.
- No burned-in subtitles, channel bugs or labels on screen: crop them out.
- Never a still with only a slow zoom and a caption standing in for a beat.
- This spec is from version 2; the notes for versions 7 to 18 hold your later corrections. Read them before reusing the look.

## Inputs a new edit swaps

- The script and the voiceover
- Footage and archive for every line
- Halftone textures

## Files

- `jpm-dimon/SPEC.md`
- `jpm-dimon/REFERENCES.md`
- `jpm-dimon/notes/`
- `jpm-dimon/tools/`
