# cal-ai: Seth Sternberg / Honor edit

A 77.7 s 16:9 documentary reel built in HyperFrames from the user's script, voiceover (`david_1.mp3`), the five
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

v4 answers the user's notes on the v3.2 render:
- the narrator back at normal speed (`vo.wav`; the film is 76.9 s, from 68.6 s);
- at 7 s the zoomed-in close-up of young Seth (a vertical reel enlarged 1.8x) is now the Techonomy interview's own
  two-shot of Seth and Sandy Jen;
- a camera shutter as "Seth" is introduced, and a digital camera click when the white flicker highlights his mom;
- no paper-unfold sound on the rules page, and no pops on the globe or in the Bay Area;
- a jet taking off, very low, under the line from San Francisco to Connecticut;
- the Bay Area as three world-famous landmarks (the Golden Gate Bridge, Alcatraz, the Transamerica Pyramid) in place of
  the map;
- in place of Seth's 2015 slide, people in masks walking through London, Hong Kong and Nara during COVID;
- the music edited to end on its high point: its biggest re-entry lands on "Today", a cut on the beat jumps to the
  track's final hit, which lands just after "in the world", and the music swells into it as the voice ends.

v4.1 fixes what the review of the v4 render found: the new shot at 7 s made a jump cut into a second two-shot from
the same interview, so "He said, 'We're not even raising money yet'" is now one take of Seth talking.

v5 answers the user's notes on v4.1 ("add SFX … at 1:12 play the BGM normally … add a riser at the end"):
- the music plays straight through: v4's jump in the track at 1:12 (84.91 → 97.42 s) is gone, so the film is one
  uncut stretch of the track (12.2–89.0 s) and is 76.8 s long;
- the end: two of the team's risers build from "in the world" and peak on the last frame, and the film stops in the
  track's breath just before its next downbeat (v4's end flash and the final hit are gone);
- nine more sound effects, each a quiet, literal sound for what is on screen or said: a cup on its saucer on
  "breakfast" (3.1 s), a desk phone ringing in the office (43.2 s), a foghorn under the Golden Gate Bridge (44.6 s), a
  front door opening on "going into real homes" (46.8 s), a city street under the masked crowds (54.7 s), a distant
  siren fading in to the ambulance (58.3 s), a bed creak and a footstep on "get out of bed" (69.6 s), and the two
  risers (74.3 s). Still no transition sounds, pens, papers, pops or clicks, and nothing on "Series A" or "broken"; the
  siren is a pre-lap under the ambulance, not a hit on "die".

v6 answers the user's notes on v5 ("remove the riser … the last frame instead of half screen use the full visual of
the b roll and put the text in the center in big bold letters") and the team's 16 Frame.io comments on v4.1
(https://f.io/L7Q_2Mqf):
- no riser: the music plays on through the track's next downbeat (76.83 s) to the peak of its swell (77.00 s) and
  fades out by the last frame, so the film is 77.7 s;
- the end card is the B-roll full frame (Seth on stage, a CarePro's hands, Seth smiling), graded down, with "is the
  largest / in-home care network / in the world" centred in bold white type at 144 px; no panel, no half screen;
- the captions the team marked are centred, moved into the frame's empty side and set bigger, or put on one line,
  and the narrator's quote "We're not even raising money yet" has its quote marks;
- the breakfast shot (3 s) is reframed with room on the left, so the caption is clear of Seth's face, and "So when
  he picked" (26.4 s) plays over a wider moment of the same stage take, so the centred line sits beside him.

v7 answers the user's note on v6 ("remove the weird music shift at the end keep it normal"). v6 lifted the music
10 dB the moment the voice ended, then faded it out fast after the track's next downbeat. In v7 the music keeps the
level it has under the last words and fades out smoothly over the last 2.2 s, to silence on the last frame. The
picture and the length are v6's.

`SPEC.md` has the brief, the audio clock, the set pieces and the type system; `REVIEW.md` has the delivery note.
v6 is in git at `ee90fb8`, v5 at `36b424a`, v4.1 at `d9d3f9a`, v3.2 at `c375c08`, v3 (Power Pulse, 96 effects) at `797c965`, v2 (76.6 s) at `d634f62`, v1 (95 s) at
`82caa29`.

## Render

```bash
cd cal-ai
npx --yes hyperframes@0.9.2 render --fps 30 --workers 3 -o renders/seth-sternberg-v7.mp4
```

`npm run check` validates the project first. In a container without a GPU the full check can time out; run it in
ranges instead (`check --range 0,27`, `27,54`, `54,77.7`).

## Rebuild from the sources

Everything under `assets/` is committed, so the steps below are only needed to change a cut or remake a plate.

1. Download the Drive folder and save each file under the name in `tools/drive_files.tsv` (one folder, `$SRC`).
2. Audio: `SRC=<folder> VO=<path to david_1.mp3> python3 -I tools/prep_audio.py` levels the VO and Seth's lines and
   makes the 115% voiceover that v3 played (`--fast` remakes only that, from `vo.wav`; needs ffmpeg with rubberband).
   v4 plays `vo.wav` at normal speed (`SPEED` in `tools/clock.py`).
   Sound effects (v5): `ES=<folder> python3 -I tools/prep_sfx.py` cuts v5's seven Epidemic Sound effects (trims,
   baked fades, the foghorn tuned 25 cents down to the music's F, the office filtered to its phone ring) from the
   WAVs (`$ES`, saved under the names its docstring lists). v6 dropped the two risers it also cut from the team's
   library (in git at `36b424a`).
3. Pictures: v4's six stock shots come from Pexels (the free Pexels licence; no attribution required). Save each in
   `$SRC` as `pexels_<id>.mp4` from `https://videos.pexels.com/video-files/<id>/<id>-<size>_<fps>fps.mp4`:

   | id | size_fps | Shot | Page |
   | --- | --- | --- | --- |
   | 6093821 | hd_1920_1080_30 (720p inside) | London, Oxford Street at night, masks | https://www.pexels.com/video/people-walking-on-the-sidewalk-6093821/ |
   | 8469243 | hd_1920_1080_25 | Hong Kong, a crossing, masks | https://www.pexels.com/video/people-wearing-face-mask-outdoors-8469243/ |
   | 17431547 | hd_1920_1080_60 | Nara, Japan, a crowded street, masks | https://www.pexels.com/video/people-wearing-face-masks-walk-through-a-crowded-area-17431547/ |
   | 8320073 | uhd_2560_1440_25 | the Golden Gate Bridge (drone) | https://www.pexels.com/video/drone-footage-of-the-golden-gate-bridge-8320073/ |
   | 20070524 | hd_1920_1080_30 | Alcatraz (from a San Francisco show reel, at 58.6 s) | https://www.pexels.com/video/san-francisco-show-reel-20070524/ |
   | 10689266 | hd_1920_1080_30 | the Transamerica Pyramid (aerial) | https://www.pexels.com/video/aerial-cityscape-of-san-francisco-10689266/ |

   Then `SRC=<folder> python3 -I tools/prep_media.py --v4` cuts the v4 clips (`--v3`, `--v2` the earlier lists; crops
   are in source pixels); with no flag it makes every list, `--only=id,id` just the named ones. `--v6` makes v6's
   two: `rb_wide3` (the stage wide, 4.8 s earlier in the take than `rb_wide2`) and `sf3_right`, the breakfast shot
   with Seth moved to the right of the frame and his wall carried out to the left edge (its own left strip, mirrored,
   stretched and blurred, feathered into the shot over 240 px), then `--only=next` for its preview still.
4. AI plates: generate the five images below with Higgsfield (GPT Image 2.6, 16:9, high, 2k), save them as
   `rules_page.png`, `ground_a.png`, `ground_b.png`, `faces.png`, `ambulance.png` in one folder, then
   `HF=<folder> python3 -I tools/make_plates.py` (the rules page with and without its ink, the two grounds, the faces
   clip, the negative of Seth's slide that v3 used, and the ambulance; `--only=faces` remakes one).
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
| `index.html` | the voice, Seth's lines, the music (one clip, uncut, with its volume lane), the 23 sound effects, and one host per scene |
| `compositions/s01.html` … `s12.html` | one scene per section of the script (footage, set pieces, counters) |
| `compositions/captions.html` | every caption group, on the captions track |
| `assets/clips`, `assets/img` | the cut shots, stills and plates (graded in the composition with `data-color-grading`) |
| `assets/audio` | `vo.wav` (v4), `vo_fast.wav` (115%, v3), `seth_1-5.wav` (levelled), `music_elbm.mp3` |
| `assets/sfx` | the team's sound effects, a cash register, a digital camera, a jet taking off, and v5's cup, phone, foghorn, door, street, siren and bed |
| `assets/fonts` | Instrument Serif, TeX Gyre Heros Bold, Inter Tight 800 (copied from `../jpm-dimon`) |
| `tools/data` | word times, the head track, the globe's pin positions, the rules page's line bands |

## Credits

**Music:** "Every Living Breathing Moment", the user's upload (`audio/music_elbm.mp3`, the file as given; its tags
name no artist). v5 and v6 play it from 12.2 s straight through, uncut, so its biggest re-entry (83.42 s in the
track) lands on "Today". v7 keeps it at its running level after the last word and fades it out over the film's
last 2.2 s, to 89.93 s in the track; v6 lifted it 10 dB after the last word and faded it out from the swell after the
next downbeat (89.03 s); v5 stopped at 89.0 s, in the breath just before that downbeat, on two risers. v4 cut
from 84.91 s to 97.42 s at 1:12 so the final hit landed after the last word (in git at `d9d3f9a`). v3 used "Power
Pulse" by Christoffer Moe Ditlevsen (Epidemic Sound), in git at `797c965`.

**Sound effects:** the team's library (the Drive "SFX" folder), trimmed and converted to MP3, and ten effects from the
user's Epidemic Sound account (v5's are cut by `tools/prep_sfx.py`). v3.2 uses no transition sounds, so the whooshes,
swings, flashes, shutters, riser, glitch, sub drop and pencil of v3 are gone from `assets/sfx` (they are in git at
`797c965`); v4 removed the paper and the pops (in git at `c375c08`). v5 brought a riser back only at the end, where
the user asked for one; v6 removed it at the user's request (`riser.mp3` and `riser_air.mp3` are in git at
`36b424a`).

| File | Source file |
| --- | --- |
| `sfx/hit_cine.mp3` | cinematic_hit_1.wav (team) |
| `sfx/impact.mp3` | impact_02.wav (team) |
| `sfx/hit_low.mp3` | hit_1.mp3 (team) |
| `sfx/digital.mp3` | digital_text_01.wav (team) |
| `sfx/clock.mp3` | clock_ticking.mp4 (team) |
| `sfx/shutter.mp3` | camera_shutter.wav (team), on "Seth" (v4) |
| `sfx/cash.mp3` | "Cash Register, Kaching, Money" (Epidemic Sound) |
| `sfx/digicam.mp3` | "Communications, Camera, Digital, Take Picture, Shutter 02" (Epidemic Sound), its first 0.5 s, on the mom highlight (v4) |
| `sfx/plane.mp3` | "Aircraft, Jet, Boeing 737, Take Off" (Epidemic Sound), 6.2–8.6 s of it with fades, under the globe (v4) |
| `sfx/cup.mp3` | "Food & Drink, Glassware, Cup, Placed On Saucer 01" (Epidemic Sound), on "breakfast" (v5) |
| `sfx/office.mp3` | "Ambience, Office, Walla, Phones Ringing, Low Activity 03" (Epidemic Sound), 1.44–2.96 s, high-passed to its phone ring, the office shot (v5) |
| `sfx/foghorn.mp3` | "Boats, Horn, Light House, Blasts" (Epidemic Sound), one blast (0.10–1.55 s), 25 cents down, under the Golden Gate Bridge (v5) |
| `sfx/door.mp3` | "Doors, Wood, Front, Open, Internal" (Epidemic Sound), its latch on the house cut (v5) |
| `sfx/street.mp3` | "Ambience, Urban, City, Street, Pedestrians, Busy, Queen Street, Brisbane" (Epidemic Sound), 73.9–75.6 s, under the masked crowds (v5) |
| `sfx/siren.mp3` | "Vehicles, Siren, Ambulance, Siren Wailing, Clean, Medium, Distant" (Epidemic Sound), 4.4–6.2 s, faded in to the ambulance (v5) |
| `sfx/bed.mp3` | "Bed, Person Getting Out" (Epidemic Sound), 0–1.65 s, the feet shot (v5) |

**Stock footage** (v4): six Pexels videos under the free Pexels licence, listed with their pages in "Rebuild from
the sources" above.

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

- "SF 1/2/3" in the Drive folder are finished vertical Not Another CEO reels, not San Francisco footage. v3 used three
  of their moments (young Seth at Meebo, Seth at the mic, Seth at a Meebo screen), cropped clear of their captions;
  v4 drops the young-Seth crop (the "zoomed in" note) and keeps the other two.
- The users chart runs from 0 to the script's 100M across 2005–2012 (Meebo's launch to its sale to Google); the
  curve between those points is illustrative, not data. "2,600 miles" is the great-circle distance San Francisco →
  Hartford (2,619 mi), rounded.
- The team's note #48 asked for a faster pace; v3 was 8 s shorter than v2 from the 115% voiceover and tighter gaps.
  v4 has the narrator back at normal speed (the user's note), so it is 76.9 s (v5: 76.8 s; v6 and v7, which hold
  the end card 2.7 s after the last word, 77.7 s); the gaps stay tight.
- The COVID shots are Pexels stock of people in masks in London, Hong Kong and Nara, not Honor's own; their pages
  give no dates.
