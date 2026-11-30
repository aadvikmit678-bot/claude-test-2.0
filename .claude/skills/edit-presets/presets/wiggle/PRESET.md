# wiggle

Say "apply preset wiggle". It is a setting, not a look: a very small, slow shake on the whole frame, so a still
frame never sits dead. The user's words: "a setting on how we can make edits look good, that very minimal
movement shake", "only where necessary, not everywhere".

![reference on top, ours below](frames.jpg)

## Reference

Reel https://www.instagram.com/reel/DcbRA_hhCVE/ (an After Effects tutorial).

| Time | What happens |
|---|---|
| 0–10 s | The same edit with and without the movement; "now turn that movement off and the whole thing goes flat". |
| 12.6 s | Add an adjustment layer over everything. |
| 15.1 s | Effect > Distort > Transform. |
| 18.5–23.4 s | Open Position, Alt-click the stopwatch. |
| 27–31 s | Type `wiggle(3,12)`: "the first number is how often it moves, the second is how far it can move". |

## The numbers

- **3** moves a second.
- **12 px** at most on each axis, measured at 1080 px height.
- The layer is scaled **1.03** so no edge shows while it moves. At 1920×1080 that leaves 28 px of room on each
  side and 16 px top and bottom.
- The path is a smooth random curve: Catmull-Rom through seeded random knots, 3 knots a second. It is a pure
  function of film time, so every render and every seek is identical. There is no `Math.random` and no timer.
- It is continuous across scenes: each scene passes its first film frame (`f0`).

## Where it goes, and where it doesn't

The user asked for it "only where necessary". In the Ashton 16:9 edit it floats:

- the photo flurry and the cut-out on mint (0–0.7 s);
- the black and white type pages: the card page, the Anthropic lockup, the "$7.5 billion dollars" page, "you might
  know him as", the Kelso stills, "BUT IN / REAL LIFE";
- the dot-matrix hold;
- the "2016" page, the counter, "In 2010", the A-Grade logo and the "stupid." motion graphic.

It does not float:

- footage that already moves: the black-and-white and teal clips, *That '70s Show*, CONAN, the Disrupt and red-carpet
  clips, Madonna, Guy Oseary;
- the CNBC card's push and whip, the trading floor and the polaroid wall, which have their own camera.

## Build it

**HyperFrames (this repo).** `wiggle.js` has `wiggleLayer(tl, sel, ranges, f0, dur)`.

- In a build script, wrap the scene's content in a full-frame layer and call it with the scene's still ranges.
  The Ashton edit's `ashton-16x9/tools/build.py` does this for any scene with `Comp.wig = [(from, to), ...]`.
- On an existing scene file, run `python3 recipe.py compositions/<scene>.html 0:80 --f0 <first frame>`.

Two things the wrapper needs. Both are learned the hard way, and `recipe.py` adds both:

1. `data-motion-blur="off"` on the wrapper. HyperFrames' page motion blur, on a layer that moves this slowly,
   dropped glyphs from a typed line ("$7.5" rendered as "$").
2. The scene's background as the wrapper's first child. Without it, difference-blend type and `backdrop-filter`
   negative patches inside the wrapper don't see the page colour: an inverted band stayed black instead of white.

**After Effects.** Adjustment layer over the edit > Effect > Distort > Transform > Position > Alt-click the
stopwatch > `wiggle(3,12)`. Raise Transform's Scale to 103 so the edges never show. Trim the adjustment layer to
the still parts only.

## Inputs a new edit swaps

- `ranges`: the still parts of each scene, in local frames.
- `amp`: 12 by default. Use 8 for a quieter float, or 16 for handheld.
- `freq`: 3 by default.
- `seed`: change it to get a different path.
