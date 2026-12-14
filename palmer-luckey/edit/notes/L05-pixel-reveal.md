# L05 pixel-reveal scene: what was measured, what was built

The script line is L05, "Now his weapons company is worth 61 billion dollars."
- Voiceover: 11.84–14.76 s.
- **Version 3 (mounted in `index.html`):** the card plays an 11-shot montage. Scene `compositions/l05-worth-montage.html`, render `renders/l05-worth-v3-montage.mp4`. See "Version 3" at the end.
- **Version 2:** the still photo. Scene `compositions/l05-worth.html`, render `renders/l05-worth-v2.mp4`.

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

## Version 3: an 11-shot montage on the card

The card plays `assets/video/l05-montage.mp4` instead of the photo. The matte, the camera, the type and the beats are the same as version 2.
- **Built by** `scripts/build_l05_montage.py`. The cut list it last wrote is `notes/l05-montage-edl.json`.
- **To rebuild:** `python3 scripts/build_l05_montage.py --raw <folder>`, where the folder holds the Drive footage saved under the keys in `palmer-luckey/notes/keys.tsv` (`tools/footage/drive_get.sh` downloads them).
- **Format:** 1696 × 1130 (the card at 2×), 30 fps, 105 frames = the scene's 3.5 s. Frame k is on screen at k/30 s.

**Rhythm.** Fast while the blocks reveal, then every shot is longer than the one before. Shot lengths in frames: 3, 3, 3, 3, 4, 4, then 6, 8, 12, 17, then Palmer for the last 37.
- The reveal shows nothing until frame 5 (0.167 s) and finishes at frame 21. So the first shot runs 8 frames, and only its last 3 show.
- Cuts land on the voiceover:
  - the fireball on "weapons";
  - the sign on "company" (0.833 s);
  - the Fury on "is" (1.300 s);
  - the Roadrunner on "$61" (1.700 s);
  - Palmer on "billion" (2.267 s).

**Slowing down.** Motion interpolation (ffmpeg `minterpolate` to 120 fps, then one frame picked per output frame) slows two shots:
- the Roadrunner plays at 0.85×;
- Palmer ramps from 1× to 0.4× over 0.55 s (smoothstep) and holds 0.4× into the burn.

| Frames | Shot | Source | Source time |
| --- | --- | --- | --- |
| 0–8 | Jet over the desert | anduril montage 2 | 0:38.30 |
| 8–11 | Drone swarm over a valley | anduril montage 2 | 0:07.70 |
| 11–14 | Sentry tower on a peak | anduril montage 2 | 0:01.60 |
| 14–17 | Rocket motor static fire | Anduril Fight Unfair | 0:16.90 |
| 17–21 | Bolt diving at the pickup | Introducing Bolt (4K) | 2:00.60 |
| 21–25 | Fireball | Introducing Bolt (4K) | 2:03.40 |
| 25–31 | ANDURIL sign | 60 Minutes US | 6:14.20 |
| 31–39 | Arsenal factory aerial (CG) | anduril fact | 0:00.50 |
| 39–51 | Fury takes off | Jake Paul vlog (1440p) | 0:25.40 |
| 51–68 | Roadrunner launch, 0.85× | anduril montage 2 | 0:28.49 |
| 68–105 | Palmer, arms up, 1× → 0.4× | Jake Paul vlog (1440p) | 0:54.17 |

**Crops.** All 3:2, centred, except two:
- **60 Minutes sign:** starts at x 282, so the 60 MINUTES bug (left of x 275) stays out and the whole logo stays in.
- **Fury:** a tight 1440 × 960 crop, because the jet is small in the full frame.

**Baked into the video, in step with scene time:**
- **Texture:** the version 2 photo's grain (same seed, same strength curve). It stays still on the card while the footage moves, like the reference's.
- **Exit burn:** the same Exposure ramp, 21 stops per second from 2.95 s. Version 3 exposes the clean frame and lays the grain on top. Dark areas stay solid, as in the reference, and the texture fades with the burn. Version 2 exposed the grain too, which left a noisy patch over the dark kiosk at the bottom right.
- The canvas now draws only the reveal matte and the white margin ring.
