# cal-ai: Seth Sternberg / Honor edit

An 81 s 16:9 documentary reel built in HyperFrames from the user's script, voiceover (`david_1.mp3`), the five
Not Another CEO podcast clips of Seth Sternberg and the B-roll in the Drive folder "Seth Sternberg Edit".
v2 is the fast cut the user asked for after v1: a picture on almost every phrase, a 130 BPM bed, sound effects on
the cuts and hits, a 0 → 100M users chart, and no shadows behind the captions.
`SPEC.md` has the audio clock, the pace, the type system and the shot rules; `REVIEW.md` has the delivery note.
v1 (95 s, slower cut, no sound effects) is in git at `82caa29`.

## Render

```bash
cd cal-ai
npx --yes hyperframes@0.9.2 render --fps 30 -o renders/seth-sternberg-v2.mp4
```

60 fps, as the Dimon edit was delivered: `--fps 60`. `npm run check` validates the project first. In a container
without a GPU the full check can time out; run it in ranges instead (`check --range 0,27`, `27,54`, `54,80.8`).

## Rebuild from the sources

Everything under `assets/` is committed, so the steps below are only needed to change a cut or re-level the audio.

1. Download the Drive folder and save each file under the name in `tools/drive_files.tsv` (one folder, `$SRC`).
2. Audio: `SRC=<folder> VO=<path to david_1.mp3> python3 -I tools/prep_audio.py` (levels VO and the Seth lines).
3. Pictures: `SRC=<folder> python3 -I tools/prep_media.py` cuts every clip and still (crops are in source pixels),
   builds the name mosaic, the trimmed slide and the first frames the square transitions show.
   `--v2` makes only the v2 lists; `--only=id,id` makes just those (e.g. `--only=feet,mosaic,next`).
4. `python3 -I tools/make_textures.py` (the paper ground and the LED "2020" tile).
5. The portrait cut-out: `npx --yes hyperframes@0.9.2 remove-background <img_1763736533368.png> -o assets/img/seth_cutout.png`.
6. `python3 -I tools/build.py` writes `index.html` and `compositions/`. Edit the shot, caption and sound lists in it,
   re-run, then check.

`tools/clock.py` holds the audio clock (which source plays when, in film seconds); run it to print every word in film time.

## Where things are

| File | What it holds |
| --- | --- |
| `index.html` | the voice, Seth's lines, the music bed, the 82 sound effects, and one host per scene |
| `compositions/s01.html` … `s13.html` | one scene per section of the script (footage, cards, counters, set pieces) |
| `compositions/captions.html` | every caption group, on the captions track |
| `assets/clips`, `assets/img` | the cut shots and stills (graded in the composition with `data-color-grading`) |
| `assets/audio` | `vo.wav`, `seth_1-5.wav` (levelled), `music_powerpulse.mp3` |
| `assets/sfx` | the sound effects |
| `assets/fonts` | Instrument Serif, TeX Gyre Heros Bold, Inter Tight 800 (copied from `../jpm-dimon`) |

## Music and sound credits

From the user's Epidemic Sound account.

| File | Epidemic Sound title |
| --- | --- |
| `audio/music_powerpulse.mp3` | Power Pulse, Christoffer Moe Ditlevsen |
| `sfx/whoosh_dark.mp3` | Swooshes, Whoosh, Classic, Dark, Fast 03 |
| `sfx/whoosh_dry.mp3` | Swooshes, Whoosh, Short, Car, Fast, Dry |
| `sfx/swish_bright.mp3` | Swooshes, Swish, Short, Bright, Fast, Flyby |
| `sfx/whoosh_tech.mp3` | Swooshes, Whoosh, Tech, Data Transition 02 |
| `sfx/boom_deep.mp3` | Designed, Boom, Cinematic, Deep, Boom, Impact |
| `sfx/boom_metal.mp3` | Designed, Boom, Impact, Dark, Cinematic, Snappy Hit, Metal |
| `sfx/boom_low.mp3` | Designed, Boom, Impact, Dark, Cinematic, Low Hit |
| `sfx/shutter_sony.mp3` | Communications, Camera, Digital SLR, Sony Alpha, Take Photo, Shutter Click Only |
| `sfx/shutter_canon.mp3` | Communications, Camera, Digital Camera, Canon EOS 5D, Shutter |
| `sfx/glitch_harsh.mp3` | User Interface, Glitch, Harsh Glitch Noise |
| `sfx/static_burst.mp3` | User Interface, Glitch, Radio Receiver, Static Burst 01 |
| `sfx/typewriter.mp3` | Communications, Typewriter, Typewriter, Vintage, Typing 03 |
| `sfx/riser_reverse.mp3` | Designed, Riser, Reverse, Build Up, Suspense, Tonal 02 |
| `sfx/counter_ramp.mp3` | Mechanical, Relay, Medium, Ramp Up, Number Counter 01 |
| `sfx/clock_fast.mp3` | Clocks, Tick, Designed, Ticking Clock, Speed, Fast, Loop |

## Open items

- The closing line "I somehow left the world in a better place… that was a life worth living" is not in any Drive
  file, so it plays as a type card over music. Add the clip as `seth_6.mp4`, and the end card can carry his voice.
- "SF 1/2/3" in the Drive folder are finished vertical Not Another CEO reels, not San Francisco footage. The COVID
  stills are cropped from `SF 1` clear of its captions and logo.
- The users chart runs from 0 to the script's 100M across 2005–2012 (Meebo's launch to its sale to Google); the
  curve between those points is illustrative, not data.
