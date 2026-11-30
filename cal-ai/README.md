# cal-ai: Seth Sternberg / Honor edit

A ~95 s 16:9 documentary reel built in HyperFrames from the user's script, voiceover (`david_1.mp3`), the five
Not Another CEO podcast clips of Seth Sternberg and the B-roll in the Drive folder "Seth Sternberg Edit".
The look follows the user's earlier Dimon edit (`../jpm-dimon`) and the Not Another CEO reel they shared.
`SPEC.md` has the audio clock, the type system and the shot rules; `REVIEW.md` has the delivery note.

## Render

```bash
cd cal-ai
npx --yes hyperframes@0.9.2 render --fps 30 -o renders/seth-sternberg.mp4
```

60 fps, as the Dimon edit was delivered: `--fps 60`. `npm run check` validates the project first.

## Rebuild from the sources

Everything under `assets/` is committed, so the steps below are only needed to change a cut or re-level the audio.

1. Download the Drive folder and save each file under the name in `tools/drive_files.tsv` (one folder, `$SRC`).
2. Audio: `SRC=<folder> VO=<path to david_1.mp3> python3 -I tools/prep_audio.py` (levels VO and the Seth lines to about −16 LUFS).
3. Pictures: `SRC=<folder> python3 -I tools/prep_media.py` (cuts every clip and still; crops are in source pixels).
4. `python3 -I tools/make_textures.py` (paper ground and caption scrim).
5. The portrait cut-out: `npx --yes hyperframes@0.9.2 remove-background <img_1763736533368.png> -o assets/img/seth_cutout.png`.
6. `python3 -I tools/build.py` writes `index.html` and `compositions/`. Edit the shot and caption lists in it, re-run,
   then `npm run check`.

`tools/clock.py` holds the audio clock (which source plays when, in film seconds); run it to print every word in film time.

## Where things are

| File | What it holds |
| --- | --- |
| `index.html` | the voice, Seth's lines and the music bed, and one host per scene |
| `compositions/s01.html` … `s13.html` | one scene per section of the script (footage, cards, counters, set pieces) |
| `compositions/captions.html` | every caption group, on the captions track |
| `assets/clips`, `assets/img` | the cut shots and stills (graded in the composition with `data-color-grading`) |
| `assets/audio` | `vo.wav`, `seth_1-5.wav` (levelled), `music_origin.mp3` (Epidemic Sound, "Origin" by Jakob Ahlbom) |
| `assets/fonts` | Instrument Serif, TeX Gyre Heros Bold, Inter Tight 800 (copied from `../jpm-dimon`) |

## Open items

- The closing line "I somehow left the world in a better place… that was a life worth living" is not in any Drive
  file, so it plays as a type card over music. Add the clip as `seth_6.mp4`, and the end card can carry his voice.
- "SF 1/2/3" in the Drive folder are finished vertical Not Another CEO reels, not San Francisco footage. The COVID
  stills are cropped from `SF 1` clear of its captions and logo.
