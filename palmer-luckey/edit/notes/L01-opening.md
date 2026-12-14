# L01–L02 opening, in the style of the v1_forge reel

The opening covers script lines L01 and L02: "This is the most dangerous man in Silicon Valley, and he walks into the Pentagon dressed like he's headed to the beach."

| | |
| --- | --- |
| Voiceover | 0.00–5.98 s. Scene time is VO time. |
| Scene length | 0–6.64 s. L03, "Flip-flops", starts at 6.64. |
| Scene file | `compositions/l01-opening.html`, mounted in `index.html` as host `l01-opening` at 0 s |
| Render | `renders/l01-opening-v1.mp4`, made with `render --start 0 --end 6.64` (199 frames, with the VO) |
| Side by side | `renders/l01-opening-v1-vs-reference.jpg`: five matched moments, reference against ours |

The reference is https://www.instagram.com/reel/Dgw_pwbzHzD/. We used its first 4.95 s, up to the walking men and the table. It is 1920×1080 at 60 fps, music only, no VO. It was measured frame by frame at 60 fps.

## Reference beat → our beat

| Reference | What happens | Ours |
| --- | --- | --- |
| 0–1.22 s | B&W cut-out portraits, cut every 8 frames at 60 fps, on a lighter spotlight disc, all under a 45° round-dot halftone. | 0–1.70 s: 10 Palmer portraits, cut every 5 frames at 30 fps (the last one 6 frames). |
| 0.05 s | "Great content" strobes in. Each word: a bright scanlined light bar for 2 frames, a dim bar for 2 frames, then the glowing word. | "most" (bar on frame 17, word on 19) and "dangerous" (bar on 22, word on 24), at left. |
| 0.05–0.45 s | A hand-drawn ellipse draws round "Great content": clockwise from the top, marker-weight, overshooting its start. | The ellipse draws round "most dangerous" over frames 17–31. |
| 0.8 s | "means", bigger, at right. | "man" (bar on frame 32, word on 34). |
| 1.22 s | A cut to a new close-up. The ellipse lingers, a negative frame follows, then a huge outline title fades up over huge blurred letters behind the head. | Frame 51: the close-up, with only the ellipse left. Frame 52: negative. "Silicon" (frame 56) and "Valley" (frame 64) in outline over a blurred "Silicon" behind his head. |
| 1.55 s | A glitch: a cyan-tinted collage frame with light panels. | Frames 84–85: cyan, with a light panel. |
| 1.6–2.73 s | A photo card on an enlarged, blurred copy of itself: a dark circle, the person cut out in front, palm-leaf shadow on the left. Italic serif glow words arrive one at a time, bright and soft, then sharpen. Light panels and a whitened box flash on the face. | 2.80–4.33 s: TED Palmer in front of the Pentagon aerial in the circle. "and he walks into the Pentagon" (frames 93, 95, 97, 104, 110, 115). Panels on frames 84–85, 88 and 90–91. Face boxes on 86–87 and 122–125. A negative block on 118–119. |
| 2.8 s | A bright band wipes down into the grid scene. | Frames 126–129: a 4-frame wipe from the top with a bright leading edge. |
| 2.8–4.93 s | Warm paper with scanlines and a 3×3 grid of hand-drawn lines, the top one rough, which fade by about 3.4 s. Vintage cut-out men walk to a table. | Palmer's full body, cut out of TED footage (Hawaiian shirt, shorts, flip-flops), muted and warmed, with a contact shadow. The grid lines fade out over 4.9–5.3 s. |
| about 3.0 s | Red Playfair-like italic, "That's where": soft with a red halo, then sharp. | "dressed" (frame 129), "like" (frame 139). Red #b0101e at 96 px. |
| 3.38 s | One dark frame. The red words go. | Frame 149: black at 62% over everything. The red words go on frame 150. |
| 3.4 s on | Small black words, widely spaced: "Great Editing Comes In". | "he's headed to the beach." (frames 150, 153, 159, 163, 166). Inter 400, 33 px. |

Every word is shown about one frame ahead of the VO, as the reference's text leads its beat. Two kinds of frame are excluded: a bar frame comes 2 frames before its word, and a red or collage word starts soft.

## Footage layers (`scripts/build_l01_opening.py`)

Everything is 1920×1080 at 30 fps and baked to MP4. Cut-outs are made with `hyperframes remove-background` (the local model) and cached in `--work`.

**`assets/video/l01-portraits.mp4`** (frames 0–83)
- Ten 5-frame shots, then a 33-frame close-up. The sources (Blue Chip, WSJ, Rogan, The Circuit, 60 Minutes, Billionaires…) are listed in `PORTRAITS`.
- Each cut-out is scaled so the head is 820 px tall at (960, 450).
- The matte is pulled in 2 px. Without that, the old bright background shows as a glowing outline, for example along the arm in the Oculus shot.
- B&W tone curve. Spotlight disc background. Blurred "Silicon" letters behind the close-up.

**`assets/video/l01-collage.mp4`** (frames 84–129)
- The card is 900×530 at (510, 275), with a dark circle of radius 300 holding The Circuit's Pentagon aerial.
- TED Palmer, facing the camera, is in front.
- Palm crowns: one at the top left, plus a second, flipped, coming up from the bottom left, so "and he" sits on leaf shadow as in the reference.
- **Deviation:** his Hawaiian shirt is darkened below the chin (`BODY_DARK`, y 565–612). The reference's man wears black, and that is what makes white words readable there. On the bright shirt the line was unreadable.
- The background is the card itself, enlarged 2.3×, blurred and darkened.

**`assets/video/l01-grid.mp4`** (frames 126–199)
- Warm paper with faint 6 px scanlines.
- One walker (TED 152.2 s, mirrored), muted to 42% saturation and warmed, with a soft contact shadow.
- The dot screen is mixed at 28%.

**`assets/img/l01-screen.png`** (the `screen` target)
- Dark dots, alpha up to about 0.24, laid over the whole scene, type included, so the type looks printed, as in the reference.

**Halftone**
- The dots are AM round dots on a 45° grid, 5.5 px apart (measured on the reference).
- The overlay uses the same grid and phase as the dots baked into the footage, so the two never beat against each other.

**Camera pushes are baked into the footage before the dots are applied:**
- portraits: 1→1.05 through the montage, then 1→1.065 through the close-up;
- collage: 1→1.045;
- grid: 1→1.03.

They were first done as HTML scaling. That scaled the baked dots against the fixed overlay and the pixel grid, and produced strong moiré. Done this way, the camera moves and the print stays still, as in the reference. The SVG grid lines follow the grid's push in HTML; they are vectors, so they don't cause moiré.

## Type and marks (HTML)

**Fonts** (`@font-face` in `index.html`)
- Inter (`Inter HF`).
- Playfair Display Italic, variable (`Playfair HF`; OFL, `assets/fonts/OFL-PlayfairDisplay.txt`).
- `Inter Black Outline HF`: `assets/fonts/Inter-Black-NoOverlap.ttf`, a static Inter Black (opsz 32) with its overlapping contours merged. It is made with fontTools: `instancer.instantiateVariableFont(..., overlap=REMOVE)`. The outline title needs it, because the variable font's overlaps draw inner lines under `-webkit-text-stroke`.

**Glow words**
- White with a 3-layer white `text-shadow`.
- The light bar is a scanlined white box with a bloom.

**Ellipse and grid lines** (paths from `scripts/l01_svg_paths.py`, deterministic)
- The ellipse is a filled marker stroke that is thin at touch-down, full in the run, and lifts off. It is revealed by an SVG mask: a 13 px line along its centre with a dash-offset draw, 0.46 s, power1.inOut.
- The grid lines are filled, wobbly strokes. The top horizontal one is heavier and rough, like a torn edge.

**Collage and red words**
- Collage words arrive with a 7 px blur, 1.06× scale and a bright halo, and settle in 0.18 s.
- Red words arrive with a 9 px blur and settle in 0.16 s. Their red halo fades over 0.36 s.

## The film timeline (`index.html`)

`index.html` now holds the film on the VO's clock:
- `l01-opening` at 0 s;
- `l05-worth-montage` from frame 355 (11.8333 s; "Now" is at VO 11.84);
- one `<audio id="vo">`.

**Hosts start on a frame.** At 11.84 s, frame 355.2, every L05 frame came out one frame late against its standalone render.

**The pixel-reveal canvases** (`compositions/l05-worth-montage.html`, and v2's `l05-worth.html`)
- `hf-seek` carries the film's time, so these canvases now subtract their host's `data-start`.
- Before this, the reveal was skipped when L05 was nested.
- Rendered from the film timeline with `--start 11.8333 --end 15.3333`, L05 matches `renders/l05-worth-v7-montage.mp4` on every checked frame. The worst mean difference was 0.14 levels, which is encoder noise. The VO level is identical.

## Rebuild and render (from `palmer-luckey/edit`)

Rebuild everything:

```bash
python3 scripts/build_l01_opening.py --raw <footage folder> --work <cache dir> --only portraits,collage,grid,screen
```

Rewrite the paths into a fresh copy of the scene. This only works where the `__TOKENS__` are still present:

```bash
python3 scripts/l01_svg_paths.py --into compositions/l01-opening.html
```

Render the opening:

```bash
node <skills>/hyperframes/scripts/plugin-cli.mjs render --start 0 --end 6.64 --output renders/l01-opening-v1.mp4
```

The footage folder holds the session's downloads: `bluechip`, `wsj`, `rogan`, `circuit`, `edit2`, `min60_auto`, `zuck_fired`, `billionaires` and `ted`, each as `.mp4`.
