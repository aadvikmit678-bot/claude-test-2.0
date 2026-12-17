# look-glow-captions

Say "apply preset look-glow-captions". The second half of the Palmer Luckey edit: grey glow captions that bloom in for one frame, over real video only, with name labels, cards on black, negative and white-silhouette flashes, rack focus and a halftone screen.

## Reference

- **MuhammadAli reel**: https://www.instagram.com/reel/DgGB0i9znBM/ (29.97 fps). Typography only.
- **XLIDES reel**: https://www.instagram.com/reel/DgaMJS5TfRB/ (18 fps). The B-roll and everything behind the words.
- **Supreme brick reel**: https://www.instagram.com/reel/DgieC1bTTP_/ (24 fps). The three big slide-in words.

## In our film

Palmer Luckey v3: 32.3-78.8 s, lines 11 to 29.

The demo clip on the board is cut from palmer-luckey/edit/renders/l11-l29-v3.mp4.

## The numbers

| | |
|---|---|
| Captions | Inter Regular 118 px, #DFDFDF |
| Cut rate | a change every 0.5-1.5 s; bursts of 3-7 frames |
| Frame | 1920 x 1080, 30 fps |

## How it is built

Typography: the MuhammadAli reel's. Inter Regular 118 px, #DFDFDF, a broad soft halo, one bloom frame a word, slots left, centre and right, connecting words alone on black. Three big words slide in on a streak.

Motion: the XLIDES reel's. Clips play as shot. Picture changes every 0.5 to 1.5 s, with bursts of uneven lengths (5, 4, 6, 3, 7 and 3 frames). Name labels type in after a white-silhouette flash; a shot shrinks into a card and leaves upward; a card grows to full frame; negative frames; rack focus; one-frame inverted glitch boxes; light leaks.

Texture: a halftone screen and fine grain over every frame; black and white for archive.

Sound: the voiceover, with the subject's own words spliced in where they say it better.

## For next time

- Videos only. The one picture allowed is an image you supply.
- No money B-roll, now or in any later edit.
- No artificial movement on footage: no zoom pushes, no pans, no zoom-blur whips.
- No montage with equal-length shots.
- No dark oval or vignette anywhere.
- No punctuation in captions.
- The two references have separate jobs: one for typography only, one for everything behind the words.

## The user's notes that shaped it

- "this black oval shadow wherever it is remove absolutely" No vignette anywhere in the film.

## Inputs a new edit swaps

- The script and the voiceover
- Real video for every line, with the subject on camera wherever it fits
- Textures: a halftone screen, light leaks

## Files

- `palmer-luckey/edit/scripts/build_l11_l29.py`
- `palmer-luckey/edit/scripts/l11_captions.py`
- `palmer-luckey/edit/notes/L11-L29.md`
- `palmer-luckey/edit/notes/REFERENCE-ANALYSIS.md`
