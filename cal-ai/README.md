# cal-ai: Seth Sternberg / Honor edit

A 68.6 s 16:9 documentary reel built in HyperFrames from the user's script, voiceover (`david_1.mp3`), the five
Not Another CEO podcast clips of Seth Sternberg and the B-roll in the Drive folder "Seth Sternberg Edit".
v3 answers the team's 51 Frame.io comments on v2 (https://f.io/omey7089): no photo cards, white glowing type that is
bigger and set tighter, a tracked name box on the hook, the chart in the film's style, a handwritten rules page, a
fisheye grid of faces, a globe with a brush-drawn line, the narrator at 115%, k\*ll censored with an asterisk, the
team's own sound effects. It ends on "…the largest in-home care network in the world". v3.1 fixes what a frame-by-frame
review of the v3 render found: a shot that played twice, two caption overlaps and the Honor sign's framing.
v3.2 answers the team's 10 comments on the v3 render (https://f.io/HfN3InZr) and the user's notes:
- no transition sounds at all, no pen, and no sound on "Series A", "Seth", "broken" or "die" (96 effects → 17);
- a cash register on "Google";
- an ambulance on "die";
- the user's track "Every Living Breathing Moment" as the music.
`SPEC.md` has the brief, the audio clock, the set pieces and the type system; `REVIEW.md` has the delivery note.
v3 (Power Pulse, 96 effects) is in git at `797c965`, v2 (76.6 s) at `d634f62`, v1 (95 s) at `82caa29`.

## Render

```bash
cd cal-ai
npx --yes hyperframes@0.9.2 render --fps 30 --workers 3 -o renders/seth-sternberg-v3.2.mp4
```

`npm run check` validates the project first. In a container without a GPU the full check can time out; run it in
ranges instead (`check --range 0,27`, `27,54`, `54,68.568`).

## Rebuild from the sources

Everything under `assets/` is committed, so the steps below are only needed to change a cut or remake a plate.

1. Download the Drive folder and save each file under the name in `tools/drive_files.tsv` (one folder, `$SRC`).
2. Audio: `SRC=<folder> VO=<path to david_1.mp3> python3 -I tools/prep_audio.py` levels the VO and Seth's lines and
   makes the 115% voiceover (`--fast` remakes only that, from `vo.wav`; needs ffmpeg with rubberband).
3. Pictures: `SRC=<folder> python3 -I tools/prep_media.py --v3` cuts the v3 clips (crops are in source pixels);
   without `--v3` it makes every list (v2's too), `--only=id,id` just the named ones.
4. AI plates: generate the five images below with Higgsfield (GPT Image 2.6, 16:9, high, 2k), save them as
   `rules_page.png`, `ground_a.png`, `ground_b.png`, `faces.png`, `ambulance.png` in one folder, then
   `HF=<folder> python3 -I tools/make_plates.py` (the rules page with and without its ink, the two grounds, the faces
   clip, the negative of Seth's slide and the ambulance).
5. The hook: `python3 -I tools/track_marc.py` tracks Marc Andreessen's head (`tools/data/marc_track.json`).
6. The globe: `GEO=<node_modules with d3-geo, topojson-client, world-atlas, us-atlas> node tools/make_globe.mjs`,
   then `BRUSH_JS=<p5.brush standalone brush.js> node tools/make_arc.cjs` (Playwright's Chromium) for the brush line.
7. The mom: `python3 -I tools/make_mom_mask.py` cuts her silhouette out of `mom.mp4` for the white flicker.
8. `python3 -I tools/make_textures.py` (the LED "2020" tile).
9. `python3 -I tools/build.py` writes `index.html` and `compositions/`. Edit the shot, caption and sound lists in it,
   re-run, then check.

`tools/clock.py` holds the audio clock (which source plays when, in film seconds); run it to print every word in film time.

## Where things are

| File | What it holds |
| --- | --- |
| `index.html` | the voice, Seth's lines, the music bed and its volume lane, the 17 sound effects, and one host per scene |
| `compositions/s01.html` … `s12.html` | one scene per section of the script (footage, set pieces, counters) |
| `compositions/captions.html` | every caption group, on the captions track |
| `assets/clips`, `assets/img` | the cut shots, stills and plates (graded in the composition with `data-color-grading`) |
| `assets/audio` | `vo.wav`, `vo_fast.wav` (115%), `seth_1-5.wav` (levelled), `music_elbm.mp3` |
| `assets/sfx` | the team's sound effects and a cash register |
| `assets/fonts` | Instrument Serif, TeX Gyre Heros Bold, Inter Tight 800 (copied from `../jpm-dimon`) |
| `tools/data` | word times, the head track, the globe's pin positions, the rules page's line bands |

## Credits

**Music:** "Every Living Breathing Moment", the user's upload (`audio/music_elbm.mp3`, the file as given; its tags
name no artist). v3 used "Power Pulse" by Christoffer Moe Ditlevsen (Epidemic Sound), in git at `797c965`.

**Sound effects:** the team's library (the Drive "SFX" folder), trimmed and converted to MP3, and one effect from the
user's Epidemic Sound account. v3.2 uses no transition sounds, so the whooshes, swings, flashes, shutters, riser,
glitch, sub drop and pencil of v3 are gone from `assets/sfx` (they are in git at `797c965`).

| File | Source file |
| --- | --- |
| `sfx/hit_cine.mp3` | cinematic_hit_1.wav (team) |
| `sfx/impact.mp3` | impact_02.wav (team) |
| `sfx/hit_low.mp3` | hit_1.mp3 (team) |
| `sfx/digital.mp3` | digital_text_01.wav (team) |
| `sfx/clock.mp3` | clock_ticking.mp4 (team) |
| `sfx/paper.mp3` | paper_1.mp3 (team) |
| `sfx/pop.mp3` | pop_up.wav (team) |
| `sfx/cash.mp3` | "Cash Register, Kaching, Money" (Epidemic Sound) |

**AI images** (the user's choice: Higgsfield), GPT Image 2.6, 16:9, quality high, 2k:
- `rules_page`: "Top-down overhead photograph of a single sheet of off-white cotton writing paper lying flat on a dark
  walnut desk. The sheet fills the centre two-thirds of the frame and is rotated about 2 degrees. Moody low-key window
  light from the upper left with a soft falloff; the desk around the paper falls into deep brown-black shadow. A black
  fountain pen lies diagonally across the lower right corner of the paper. Handwritten on the paper in confident black
  fountain-pen ink, natural slightly slanted handwriting, left-aligned with generous margins and generous space between
  lines: at the top a small underlined line 'Company No. 2', below it a large heading 'The rules', then three numbered
  lines: '1. Make people's lives better', '2. Millions of people, not one', '3. A hard problem'. Exact spelling, no
  other words, no logos, no watermark. Photorealistic, fine paper texture, subtle imperfections, 35mm."
- `ground_a`: "Seamless dark backdrop texture for a cinematic title card: a hand-plastered matte wall in neutral
  near-black charcoal grey (around #161514), subtle mottled tonal variation, fine film grain, faint hairline scratches,
  specks of dust and soft blotches, a very soft pool of light slightly above centre falling off to darker corners.
  Completely empty: no objects, no text, no symbols, no repeating pattern. Photographic, high detail, even and calm."
- `ground_b`: "Flat lay macro photograph of a sheet of dark charcoal cotton rag paper filling the whole frame, neutral
  warm black-grey (around #1a1817), visible paper fibres, gentle uneven tooth, a few faint creases and specks, soft
  raking light from the left that fades to darker edges. Completely empty: no objects, no text, no marks, no borders.
  Photographic, high detail, low contrast, moody."
- `faces`: "A photographic contact grid of 60 square portrait photos arranged in exactly 10 columns and 6 rows,
  separated by thin uniform near-black gaps. Every tile is a different real-looking person: older adults in their 70s
  and 80s and home caregivers, many ethnicities and genders, head-and-shoulders candid documentary portraits in warm
  natural window light inside homes, varied expressions, some smiling. Every face different. No text, no logos, no
  borders apart from the gaps. Photorealistic, consistent colour grade, high detail."
- `ambulance` (v3.2): "Cinematic night photograph, 2020: a modern white ambulance parked at the curb outside a modest
  single-storey suburban house. The ambulance sits in the right third of the frame, seen at a three-quarter rear
  angle, its red emergency lights glowing and throwing red light across the wet asphalt; its rear doors are open with
  a soft cool light inside. The centre and the left of the frame stay dark and calm: the empty wet street, a lawn and
  the house in deep shadow, one small warm porch light on the far left. Low-key, moody, deep blacks, shallow depth of
  field, 35mm film look, fine grain, photorealistic. The ambulance has only simple red stripe markings, no lettering,
  no numbers, no logos, no people."

The faces are generated people, not Honor's clients or caregivers.

**Map data:** Natural Earth land (world-atlas 2.0.2) and US Census state outlines (us-atlas 3.0.1), drawn with d3-geo
3.1.1. **Brush line:** p5.brush (MIT).

## Open items

- "SF 1/2/3" in the Drive folder are finished vertical Not Another CEO reels, not San Francisco footage. v3 uses three
  of their moments (young Seth at Meebo, Seth at the mic, Seth at a Meebo screen), cropped clear of their captions.
- The users chart runs from 0 to the script's 100M across 2005–2012 (Meebo's launch to its sale to Google); the
  curve between those points is illustrative, not data. "2,600 miles" is the great-circle distance San Francisco →
  Hartford (2,619 mi), rounded.
- The team's note #48 asked for a faster pace; v3 is 8 s shorter than v2 from the 115% voiceover and tighter gaps.
