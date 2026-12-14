# L05 pixel-reveal scene: what was measured, what was built

The script line is L05, "Now his weapons company is worth 61 billion dollars."
- Voiceover: 11.84–14.76 s.
- **Version 7 (mounted in `index.html`):** the card plays a 6-clip montage at normal pace, with "$61 billion" in bold. On "dollars" the money counter takes the full screen on a camera flash, then burns out to white. Scene `compositions/l05-worth-montage.html`, render `renders/l05-worth-v7-montage.mp4`. See "The montage" at the end.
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

## The montage (version 7)

The card plays `assets/video/l05-montage.mp4` instead of the photo. The matte, the camera and the beats are the same as version 2.
- **Built by** `scripts/build_l05_montage.py`. The cut list it last wrote is `notes/l05-montage-edl.json`.
- **To rebuild:** `python3 scripts/build_l05_montage.py --raw <folder> --check`. The folder holds:
  - the Drive footage, saved under the keys in `palmer-luckey/notes/keys.tsv` (`tools/footage/drive_get.sh` downloads them);
  - your ooffaxis clip, saved as `ooffaxis.mp4`;
  - your bill-counter clip, saved as `money.mp4` (Drive file `1D1zhl2AuxRUD_Dy87LgEglVkGzV84noY`).
- **Format:** 1696 × 1130 (the card at 2×), 30 fps, 105 frames = the scene's 3.5 s. Frame k is on screen at k/30 s.

**What you asked for, in order:**
- **Version 3:** clips, not a photo.
- **Version 4:**
  - every clip visibly moving;
  - no rocket;
  - no plain landscapes;
  - your two clips in;
  - the ooffaxis clip turned to landscape.
- **Version 5:**
  - fewer clips;
  - every clip at normal pace;
  - the dark windscreen shot out;
  - the Palmer close-up kept.
- **Version 6:**
  - "$61 billion" in bold;
  - your money clip on "dollars", brief, with a camera flash and the same texture.
- **Version 7:**
  - the money clip full screen, exactly on "dollars", not on "billion";
  - everything before it as it was.

**Rules now:**
- Every clip plays at its own normal speed (1×). Nothing is sped up or slowed down.
- Every clip has a clear moving subject.
- 24 fps footage at normal pace in this 30 fps file shows one frame in four or five twice, as on any editor's timeline.
- `--check` measures every clip in the finished file. It fails a clip if any frame shows three times in a row, or if frames repeat more often than one pair in four.

**Cuts on the voiceover.** Whisper's first pass wrote the end as "$61 billion." (14.10–14.76 s). Re-run with the script as a prompt, and checked against the waveform, it is "billion" to 14.50 s, an 80 ms gap, then "dollars" from its "d" at 14.59 s to its "s" at about 15.1 s. In scene time, the cuts are:
- the Fury under the pixel reveal on "Now,";
- Palmer on "his" (0.5 s);
- the sign on "company" (0.833 s);
- the ooffaxis jet on "is" (1.300 s);
- the strike on "$61" (1.700 s);
- Palmer on "billion" (2.267 s);
- the money on "dollars" (2.767 s).

| Frames | Clip | Source | Source time | Motion: mean / fastest 5% (px per frame) |
| --- | --- | --- | --- | --- |
| 0–15 | Fury taking off at dusk ('Now,') | anduril edit montage | 0:03.73–0:04.20 | 3.1 / 15.8 |
| 15–25 | Palmer, close ('his') | BlueChip (4K) | 1:12.74–1:13.04 | 2.1 / 9.7 |
| 25–39 | tracking past the ANDURIL sign ('company') | I Visited A Secret Tech Lab | 0:04.80–0:05.23 | 7.2 / 16.1 |
| 39–51 | ooffaxis: jet in tracking boxes ('is') | your ooffaxis clip, turned to landscape | 0:03.00–0:03.37 | 2.0 / 11.8 |
| 51–68 | Bolt strike fireball over the pickup ('$61') | Introducing Bolt (4K), with your curiosity_films1 clip's grade | 2:02.12–2:02.66 | 0.4 / 2.9 |
| 68–105 | Palmer, arms up ('billion'), inside the card (covered from frame 83) | Jake Paul vlog (1440p) | 0:54.17–0:55.37 | 1.9 / 8.7 |
| 83–105 | **Full screen:** money counter flipping $100 bills ('dollars') | your Drive clip (bill counter) | 0:01.00–0:01.70 | 7.1 / 23.8 |

Motion is the optical flow between consecutive frames at the card's on-screen size, measured before the burn. The fireball scores low on the mean because only part of the frame moves.

**"dollars": full screen, with a camera flash, then the burn-out**
- **The insert:** a second file, `assets/video/l05-dollars.mp4` (1920 × 1080, 22 frames), on the scene's top layer as `#l05-dollars`. It covers the card and the type from frame 83 (2.767 s, the "d" of "dollars") to the end. It shows the whole frame of your clip: the bill counter and the notes flipping through it.
- **The cut:** everything before it is as it was. The card's last clip (Palmer, arms up) runs underneath to the end.
- **The flash:** an exposure pop on the insert's first frame, in the same linear light as the burn. It is +6 stops on frame 83, decaying with a 0.04 s time constant (+2.6, +1.1, +0.5 stops on the next frames). Frame 83 is almost white, and the notes come out of it by frame 85.
- **The burn:** starts at 3.12 s, so the money is clear for about a third of a second. The exposure ramp is the same 21 stops per second. A neutral lift in linear light eases in (cubic) and reaches white on the last frame. Without it, the counter's black housing and the shadows between the notes would still be dark when the scene ends.
- **The texture:** the same grain at full-screen scale (one noise sample per screen pixel, the same blur and strength curve).
- **The check:** the video carries `data-layout-allow-occlusion`, because it is meant to cover the title.

**The title.** "is worth" is Inter Medium (500), as in the reference; "$61 billion" is Inter Bold (700). Bold makes that line 12.4 px wider at 93 px (445.4 → 457.8, measured in Chromium). So the block sits 12 px further right (`right: 271px`), which keeps the reference's 60 px gap to the card. The end zoom stays centred on that gap. The words still arrive light and thin, and settle to Medium, or to Bold for "$61" and "billion".

**Your clips:**
- **ooffaxis (`is`):** the part at 0:02.92–0:03.83. That edit is a landscape piece turned on its side inside a vertical file (its tracking labels run sideways), so it is turned back 90° counter-clockwise to 1920 × 1080 and cropped like any 16:9 source.
- **curiosity_films1 (`$61`):** the Bolt strike over the pickup. That edit is the same 4K Bolt shot at real speed, scaled to 720p, with a colour grade. The geometry matches to 0.4 px and the timing frame for frame. So the clip comes from the 4K original with that edit's grade fitted (a 3 × 3 colour matrix plus offset, mean error 1.8 of 255). It opens on the flash, passes through your frame (the spiky burst), and runs on into the fireball.
- **Bill counter (`dollars`, full screen):** 0:01.00–0:01.70 of your Drive clip, where the notes flip fastest. It is native 30 fps, with no repeated frames, and scaled from 1280 × 720 to the full frame.

**Crops.** All 3:2. The Palmer close-up is shifted left to centre his face; the rest are centred. The money insert is the full 16:9 frame.

**Baked into the video, in step with scene time:**
- **Texture:** the version 2 photo's grain (same seed, same strength curve), on every clip, the money included. It stays still on the card while the footage moves, like the reference's.
- **Flash and burn:** both expose the clean frame and lay the grain on top. Dark areas stay solid, as in the reference, and the texture fades out as the frame goes white.
- The canvas now draws only the reveal matte and the white margin ring.
