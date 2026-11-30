# Seth Sternberg / Honor: spec (v1)

**GOAL:** the viewer ends on "that was a life worth living" understanding why a founder who already won (Meebo, sold
to Google) chose the hardest possible second company, nearly lost it twice, and stayed. It plays as a fast
documentary reel, not as a slideshow with subtitles.

**OUTPUT:** HyperFrames, 1920x1080 (16:9), 30 fps, 95.0 s (2850 frames). The person's earlier edits in this repo and their
posted Dimon reel are 16:9, and every interview source is 16:9.

## Audio clock (narrated: the voice is the clock)
Parakeet word times (`tools/data/`), cut on the waveform's pauses. `tools/clock.py` is the source of truth.

| Film time | Source | What is said |
| --- | --- | --- |
| 0.00–10.42 | VO 0.00–10.42 | "Marc Andreessen backed his first company … We're not even raising money yet." |
| 10.54–12.36 | `seth_1` 4.06–5.88 | "No, no, no, we are doing your Series A." |
| 12.50–20.83 | VO 10.70–19.03 | "This is Seth Sternberg … walked out 18 months later." |
| 21.03–26.26 | `seth_2` 0.05–5.28 | "By the time I was at kind of 18 months at Google … the playing field, right?" |
| 26.36–33.06 | `seth_3` 0.00–6.70 | "I'm reading these stories in TechCrunch … I'm just like jealous." |
| 33.31–58.75 | VO 19.18–44.62 | "So when he picked company number two … they nearly quit." |
| 58.85–61.98 | `seth_4` 0.00–3.13 | "We actually thought we might have to shut the company down …" |
| 62.18–69.28 | VO 44.78–51.88 | "They stayed. Then COVID hit …" |
| 69.43–77.58 | `seth_5` 0.10–8.25 | "Oh my god, are we potentially k^lling people? … you will k^ll them if you don't." |
| 77.88–87.95 | VO 52.08–62.15 | "85% of their customers … the largest in-home care network in the world." |
| 88.35–95.00 | no voice; music up | The closing quote as type (the clip of this line is not in the Drive folder). |

Music: "Origin" by Jakob Ahlbom (Epidemic Sound), entered at 36.4 s so its peak (track 120.4 s) lands on "Honor" (84.5 s).
Volume 0.22 under voice, 0.32 under the last VO line, 0.85 under the quote card, 2.2 s fade out. No SFX (the Dimon notes
record that preference).

## References and what each gives
- **The person's own Dimon reel** (Instagram `Dfr4A2KvsIj`, project `../jpm-dimon`): the whole type system. Instrument
  Serif glow words with the white box flashing for 2 frames where the word lands, then dim and blurred for a frame,
  then crisp in its glow. Small Helvetica (TeX Gyre Heros Bold) words blurring in 16→0 px in 0.24 s, expo.out.
  Hero words bloom in (blur 14→5→2.5→0, scale 1.04→1) over 4 frames. Quote marks on interview captions. The line
  leaves in the order it came. White flash frames on world changes. The footage grade is copied exactly from
  `jpm-dimon/compositions/s01.html`.
- **Not Another CEO reel** (Instagram `DgKsS7oRsCD`, the same podcast as the Seth clips): a new picture every 1–3
  words; photo cards landing on a light paper ground; location cards (pin, spaced caps, big serif name); document
  pages with a marker highlight; number counters. Censored "k^lling" as the user wrote it.

## LOOK
- **Ground:** the footage. Paper set pieces (Meebo, name card, the rules) use `assets/img/paper.jpg` (#F3F1EC → #D5D1C8).
- **Ink:** warm white #FBF8EC; #141414 on paper. **Accent:** Honor yellow #F5B81C, only on the rules page highlighter.
- **Type:** TeX Gyre Heros Bold 58 px (52 px in quotes) for the running words; Instrument Serif 150 px (104 px in
  quotes) for key words; Instrument Serif 240–300 px for hero words; Instrument Serif Italic 110 px for the
  narrator's quoted line and 96 px for the closing quote; Inter Tight 800 300 px outline for the name echo; IBM Plex
  Mono 50 px for the typed rules.
- **Grade:** contrast +0.16, highlights −0.16, saturation −0.2, warm +0.05, vignette 0.34, grain 0.07, scanlines 0.08,
  chromatic aberration 0.03; B&W variant for the COVID walker, the mosaic and "nearly quit"; a dimmed variant
  under big type; a digital glitch on "broken".

## MOTION
- Hard cuts on the spoken word. One slow push per shot (≈1.0 → 1.06, linear) or hard punch-ins (one-frame sets).
- Cards land from 1.25–1.35× to 1× in 0.2 s, expo.out. White flash (1–2 frames) on "Series A", the name card,
  "Google", "broken", "hit" and "Honor".

## BANNED
- Pop, bounce or slide-up text; slides or tilts between shots.
- Burned-in subtitles, channel bugs and lower thirds from the sources (cropped out: SV100, NFX Guild, Developers Live,
  the Not Another CEO captions and logo).
- Text over a speaker's face.

## QA frames
0.6, 2.1, 7.8, 9.9, 11.9, 13.6, 16.6, 18.2, 20.4, 23.5, 27.9, 32.2, 38.6, 40.3, 42.9, 44.9, 47.9, 49.9, 53.2, 54.3, 57.3,
60.3, 63.5, 67.9, 70.6, 76.9, 78.7, 84.8, 87.6, 93.0.
