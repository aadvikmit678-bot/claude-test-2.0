# From the Remotion edit (ashton-insider, 9:16) to this project (16:9)

| Part | Level | What a person can change in Studio |
|---|---|---|
| 0–533: the opening | Rebuilt natively in HTML and GSAP, not translated, because the user asked for reel DfMw6OWiKAF's opening instead of the vertical edit's | Every clip, word, box, flash and grade |
| 533–673: the CNBC card, the trading floor | Translated natively. The layout was re-made for 16:9. "insider trading" has new type, as the user asked | Clips, captions and timing |
| 648–774: the polaroid wall | Hosted: `shared/scene.js` as `assets/js/wall.js`, driven from the scene's timeline (`W.sampleAt(frame)`) | Timing and the photos. The camera path is code |
| 774–1260: the new section | New, native | Everything |
| Footage | Media: clips cut by `tools/prep.py` | Cut, place, layer |

## What didn't translate one to one

- **Motion blur.** The Remotion render did its own: 12–40 sub-frame renders averaged in float (`render.mjs` with
  `accumulate.py`). Here the page motion blur (filter tier, shutter 300) streaks the fast moves.
  - The whip into the Jobs premiere has its streak baked into the clip (`gblur` on its first four frames). Its
    scene floats with the wiggle, and the page blur is off on floating layers.
- **Aspect.** 1080×1920 became 1920×1080. The wall camera keeps its focal length at ×0.8, with the polaroids set
  beside their labels. Every caption was re-laid.
- **Fonts.** Inter Display (Light, Regular, Medium, SemiBold, Bold) stands in for the reel's neo-grotesque. Inter
  ExtraBold is kept for the card's captions and the wall's labels. Instrument Serif Italic is used for "stupid.".
- **Grades.** Remotion's CSS-filter looks became `hyperframes media-treatment` grades: mono-clean, deep-contrast,
  mono-fade and a dark teal.

## Frame-by-frame comparison

A diff against the Remotion render isn't meaningful. The frame changed shape (9:16 to 16:9), and the first 17.8 s
were rebuilt to a different reference at the user's request. Instead, every beat was checked against reel
DfMw6OWiKAF's frames at the same point in the line (SHOTLIST.md): type sizes, positions, cut lengths, flashes and
the three-frame word entrance.
