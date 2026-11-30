# From the Remotion edit (ashton-insider, 9:16) to this project (16:9)

| Part | Level | What a person can change in Studio |
|---|---|---|
| 0–533: the opening | Native HTML and GSAP, rebuilt to reel DfMw6OWiKAF (the user asked for that reel's opening, not the vertical edit's) | Every clip, word, box, flash, negative and grade |
| 533–774: "he's been so early … Skype, Spotify, Uber, Airbnb" | Media: a Remotion composition (`ashton-insider/remotion/src/mg16/MG1.tsx`) rendered to `assets/clips/mg1.mp4` with real motion blur | Cut, place, layer the clip. The camera, polaroids and words are edited in the Remotion source and re-rendered |
| 774–1168: "By 2016 … Guy Oseary" | Native | Everything |
| 1168–1260: "and backed the ideas everyone else called stupid" | Media: Remotion `MG2.tsx` rendered to `assets/clips/mg2.mp4` | Cut, place, layer; the logos and words in the Remotion source |
| Footage | Media: clips cut by `tools/prep.py` | Cut, place, layer |

## Why the motion graphics are media

The user asked for the motion graphics to be made in Remotion with the smoothness of the first (Remotion) version,
whose render does its own motion blur: each moving frame is rendered 12–40 times across its interval (a 360° shutter)
and averaged in float (`scripts/render16.mjs` with `tools/accumulate.py`). HyperFrames' page motion blur (the filter tier)
can't match that smear on a whip, so MG1 and MG2 come in as clips. The card, wall and logos are still fully editable,
in their Remotion source.

## What didn't translate one to one

- **Aspect.** 1080×1920 became 1920×1080. The polaroid wall was laid out again for the wide frame (30 polaroids so the
  frame is full) with the same pinhole-camera maths as the first version.
- **Fonts.** Inter Display (Regular, Medium, SemiBold, Bold) stands in for the reel's neo-grotesque, upright only.
- **Grades.** Remotion's CSS-filter looks became `hyperframes media-treatment` grades.

## Frame-by-frame comparison

A diff against the Remotion render isn't meaningful: the frame changed shape (9:16 to 16:9), the opening was rebuilt to
a different reference, and the user asked for new motion graphics. Instead, every beat was checked against its reel:
DfMw6OWiKAF for the opening (cut cadence, type, negatives) and DAUZEZkvW5R for the card and the polaroid wall.
