# L02: "and he walks into the Pentagon dressed like he's headed to the beach."

## Summary

| | |
| --- | --- |
| Voiceover | 3.12–5.98 s |
| Scene | 3.0–6.64 s (VO frames 90–199). It is mounted in `index.html` as host `l02-pentagon` at 3 s. |
| Scene file | `compositions/l02-pentagon.html` |
| Builder | `scripts/build_l02_pentagon.py` |
| Renders | `renders/l02-pentagon-v2-different.mp4` (three different Palmers) and `renders/l02-pentagon-v2-same.mp4` (the TED Palmer three times). Both were made with `render --start 3 --end 6.64`. |
| Side by side | `renders/l02-pentagon-v2-vs-reference.jpg` |

**L01 has been removed.** The user cut "This is the most dangerous man in Silicon Valley," so the film is blank from 0 to 3 s until that line is rebuilt. They will send a second reference for "and he walks into the Pentagon".

The style reference is https://www.instagram.com/reel/Dgw_pwbzHzD/ (v1_forge), from 1.6 to 4.9 s. Its content is 30 fps, encoded at 60 fps: every state is held for two 60 fps frames. It was measured frame by frame.

## The transition ("rectangle flash", reference 2.45–2.92 s)

| VO frame | Our build | Reference |
| --- | --- | --- |
| 113–114 | A negative box over the face (HTML, `mix-blend-mode: difference`). | 2.45 s |
| 115–116 | A taller negative box. | |
| 117 | The grid's top-centre cell flashes in, overexposed, over a negative card. | 2.58 s |
| 118 | The old scene darkens (×0.55). The top-centre cell is still new. | |
| 119 | The old scene only, darkened. | |
| 120 | Top centre. | |
| 121 | Top left and top right. | |
| 122 | Middle left. | |
| 123 | Middle centre. | |
| 124 | Middle right. | |
| 125 | Bottom left. | |
| 126 | Bottom centre. | |
| 127 | Bottom right. | |

How the cells come in:

- Each cell cuts in on a frame. The cells follow the grid lines exactly (verticals at x 620 and 1245, horizontals at y 348 and 698).
- While they arrive, the new scene has no edge vignette. The reference has one (0.57 → 0), but the user asked for no dark oval anywhere.
- The collage words go dark with the old scene, and are clipped away as their cells turn over.

## The grid scene

- **Paper:** flat warm grey at the reference's centre tone (about 205/197/189). The reference darkens to 167/160/153 at the corners; that oval is removed at the user's request. The collage card's background has no vignette either.
- **Lines:** the 3×3 grid lines are rough. The top line is heavier, like a torn edge. They go on the dark frame.
- **Centre:** the Pentagon, from the user's image (`assets/img/l02-pentagon-source.png`), stands where the reference has the table.
  - It is cut out with `remove-background`. The holes the model left (the portico steps) are filled with the convex hull of the confident matte.
  - It is 440 px wide, centred at x 1008, with its base at y 742 and a soft shadow underneath.
- **Walkers:** three Palmers stand far away until the dark frame. Then they walk in toward the Pentagon and grow as they come closer.
  - A and C follow tracks measured on the reference's walkers. B is our own path, so that he ends behind the Pentagon's centre and leaves the small words clear.
  - They keep their own colours (saturation 0.92, a touch warm), with contact shadows.

**The "different" cast** (`assets/video/l02-scene.mp4`, the default):

| Walker | Source | Outfit | What he does |
| --- | --- | --- | --- |
| A | TED (`ted`, 913.4 s) | Yellow/black Hawaiian shirt, khaki shorts | Walks off stage, side on. One step, frames 44–59, looped. The talk's fade-out is undone before the cut-out. |
| B | 60 Minutes (`min60_auto`, 570.4 s) | Pink Hawaiian shirt, black shorts, flip-flops | Walks toward the camera across Anduril's hall. The cut-out runs on a 2× crop around him; at full frame it lost him. Frames 0–80. |
| C | The Circuit (`circuit`, 367.9 s) | White floral shirt | Walks toward the camera on a lawn. Full stride, loop found automatically (frames 30–61). |

- **Rejected:** The Circuit's corridor walk (749 s) was dropped because his legs were out of frame.

**The "same" cast** (`assets/video/l02-scene-same.mp4`) is the TED walk three times, at different points in the step. C is mirrored.

Which cast plays is a scene variable, `walkers`. Set it on the host in `index.html`:
`data-variable-values='{"walkers":"assets/video/l02-scene-same.mp4"}'`.

## Type

**Collage words** ("and he walks into the Pentagon"):

- Playfair Display Italic 600, 56 px, white glow.
- Each word arrives soft and bright, and sharpens over about 0.18 s.

**Red words** ("dressed" at frame 129, "like" at 138):

- Playfair Display Italic, 96 px, #b0101e. The steps were measured on the reference's "That's where".
- Each word cuts in heavy (weight 860) and blurred by 5 px, inside a big red glow that tints the paper. It holds that for 3–4 frames, then snaps sharp in two steps (weight 600) while sliding about 26 px left.
- The glow lingers a few frames more.
  - It is a copy of the word with a 30 px stroke, blurred by 40 px. A plain text-shadow is far too faint on thin italic strokes.
  - The words are out of the render-time motion blur (`data-motion-blur="off"`), which clipped the glow to the moving box.

**The dark frame:** frame 145, black at 76% over everything. The red words and the grid lines go after it.

**Small words** ("he's headed to the beach."):

- Inter 400, 33 px, #121212, spaced across the frame.
- They cut on one by one: he's at 147, headed 151, to 158, the 163, beach. 166.

## Texture

`assets/img/l02-screen.png` is laid over everything, type included. It matches the reference's screen:

- dark mesh lines on a 5.0 px grid at 30°;
- faint 15 px horizontal scan lines;
- a gentle diagonal wave and grain.

On flat paper the result is about 9 levels of high-pass texture. The reference has about 10–12; the v1 dot screen was about 35 and read far too strong.

## Rebuild (from `palmer-luckey/edit`)

Build every layer:

```bash
python3 scripts/build_l02_pentagon.py --raw <footage folder> --work <cache dir> --only pentagon,screen,scene --cast different,same
```

Render the default (different) cast:

```bash
node <skills>/hyperframes/scripts/plugin-cli.mjs render --start 3 --end 6.64 --output renders/l02-pentagon-v2-different.mp4
```

For the "same" render, set the host variable above and render again.
