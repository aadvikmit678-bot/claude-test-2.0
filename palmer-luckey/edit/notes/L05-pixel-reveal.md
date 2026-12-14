# L05 pixel-reveal scene: what was measured, what was built

The script line is L05, "Now his weapons company is worth 61 billion dollars."
- Voiceover: 11.84–14.76 s.
- Scene file: `compositions/l05-worth.html`.
- Render: `renders/l05-worth-v2.mp4`.

The reference is Floww's "pixel reveal" reel: https://www.instagram.com/reel/DeRssdegQgm/ (`reference/pixel-reveal-reel.mp4`).
- **Format:** 1920×1080 (padded to 1088), 30 fps.
- **Demo:** 0–3.5 s.
- **After Effects tutorial:** 3.5–28 s.

## The After Effects recipe (from the tutorial)

1. Duplicate the photo layer.
2. Give the **bottom** copy this effect stack, in order:
   - **Gradient Ramp:** Radial Ramp, start (1.7, −11.4) black, end (2175.3, 1214.2) white, scatter 0, blend 0%.
   - **Turbulent Noise.**
   - **Mosaic:** 55 × 55 blocks, Sharp Colors off.
   - **Exposure.**
   - **Posterize:** 2 levels.
3. Set the **top** copy's track matte to the bottom copy, Luma.
4. Keyframe **Exposure** linearly, −2.53 → +5.51 over about 1.57 s (about 5 stops per second).

## Measured on the demo (content px, seconds)

- **Card.** A 3:2 photo, 848 × 565, centred at y = 540. Pure white background, no shadow, no rounded corners.
- **Texture.** Static grain baked into the photo (frame-to-frame correlation 0.97). High-pass std about 11 levels in darks and mids, about 1.5 in highlights, specks 2–3 px.
- **Blocks.** 55 × 55 over the card (15.4 × 10.3 px). Binary, hard-edged. The photo inside visible blocks stays sharp.
- **Reveal.** Starts at the bottom-right corner and finishes at the top-left. The threshold halves every 0.21 s (that's the linear Exposure through Posterize).
  - First blocks appear at about 0.10 s; the reveal completes at about 0.8 s.
  - The front is ragged by ±0.08 of the ramp, from small-scale noise of 2–4 blocks.
- **Camera.** One rigid group (lead-in text + card + title), two summed moves, plus motion blur with a 180° shutter (13–15 px smear at 26–34 px per frame):
  - **M1:** exponential ease-out (k = 4), 629 px left over 1.5 s from t = 0.
  - **M2:** power2 in-out, 200 px over 0.65 s.
- **Zoom.** Exponential push-in during the exit (scale − 1 grows ×e every 0.14 s), centred on the gap between the card and the title.
- **Exit.** An Exposure burn on the photo, about 21 stops per second in linear light: bright areas clip to white first, colours are kept, and everything is gone in about 0.37 s.
- **Type.** Inter Medium (500), text optical size.
  - **Title:** 93 px, line-height 1.0, 0 tracking, right-aligned 60 px right of the card. Its widths match the reference to within 2 px.
  - **Lead-in:** 54–58 px, −0.08em tracking, 20 px left of the card.
  - **Word entrance:** each word appears very light (#e4e4e4), thin (weight 200) and slightly wide (scaleX 1.06), and settles to black Medium in 0.18 s (power2.out) at its final position.
  - **Word exit:** the words fade to white. The title starts about 0.05 s into the burn and takes 0.45 s.

## What differs from the reference, and why

- **The lead-in sits on two lines** ("Now, his" / "weapons company"). It is about twice as long as "This is called", and the reference's exact camera move would push a single line off the left edge while it is still being spoken.
- **Beats are timed to our voiceover words** rather than the reference's. The push starts at 0.98 s, so that "is" lands as the camera arrives. Each move's ease, distance and duration are the reference's own.
- **The texture is baked into the photo** (`assets/img/palmer-lobby-arms-up.jpg`, seeded) rather than added with the `media-treatment` grain. That grain cannot reach the reference's texture: it is half the strength at maximum and turns into square cells at large sizes.
- **The burn reads brightness from the clean photo** (`…-clean.jpg`), so burned areas go pure white without specks.

## Photo

Jake Paul / Anti Fund vlog at 0:54.5, 2560×1440. Palmer has his arms up in the Anduril HQ lobby, with the Fury model behind him. It is cropped to 3:2 around him.
