# look-max-flash

Say "apply preset look-max-flash". The Max Verstappen opening: vertical, bold Helvetica captions with italic serif accents on one line, fast flashes instead of fades, black and white with the subject in colour, and the music from the first frame.

## Reference

- **Palmer Luckey reel (vertical)**: https://www.instagram.com/reel/DZnY8TWSZer/ (30 fps). The opening second and the bold type.
- **Chalamet reel**: https://www.instagram.com/reel/DUn7EXmiHAH/ (30 fps). The italic serif accents and the flash.
- **Max Verstappen reel**: https://www.instagram.com/reel/DPbJ6ANjaDW/ at 0.3-3.9 s (30 fps). The strips behind him.
- **XLIDES reel**: https://www.instagram.com/reel/DgaMJS5TfRB/ at 0-2.33 s (18 fps). The cut-out with the paper border.

## In our film

Max Verstappen opening v7: 0-7.23 s, lines 1 and 2.

The demo clip on the board is cut from max-verstappen/edit/renders/max-open-v7.mp4.

## The numbers

| | |
|---|---|
| Frame | 1080 x 1920, 30 fps |
| Loudness | -13.9 LUFS, peak -1.1 dBFS |
| Music | 105.5 BPM; cuts on its eighth-note grid |

## How it is built

Typography: TeX Gyre Heros Bold 120 px with Instrument Serif Italic accents, every caption on one baseline at y 989, each word on a two-frame flash; names cut straight in.

Motion: flashes, whips and hard cuts, no fades; every cut on the music's eighth-note grid. The opening is the rectangle opening; the group photo is the cut-out with paper border; the name is the three strips.

Texture: fine scanlines every 3rd row at -14 %, grain, a soft bloom on highlights, a warm grade on the colour shots. No vignette.

Sound: the voiceover levelled to -17 LUFS; your music at volume 0.5, about 10 LU under the voice, starting on the first frame at the track's first hit.

## For next time

- Music from the very first frame.
- Every caption on one line; names hard cut.
- Few glitch squares.
- Check captions against the Reels safe zone.
- No vignette.

## The user's notes that shaped it

- "First of all, I need the background music to start from the very beginning." The track starts 0.68 s in, so its first hit lands on frame 0.

## Inputs a new edit swaps

- The voiceover and the music
- Clips of the subject; one photo you supply for the cut-out

## Files

- `max-verstappen/edit/scripts/build_open.py`
- `max-verstappen/edit/compositions/open.html`
- `max-verstappen/edit/notes/OPENING.md`
