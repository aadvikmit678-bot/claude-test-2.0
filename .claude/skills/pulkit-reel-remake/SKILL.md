---
name: pulkit-reel-remake
description: Remake an Instagram reel for Pulkit Saini with his own B-roll - same music, text, font, texture, cuts and feel. Use whenever the user pastes an Instagram (or TikTok/YouTube) link in a session about Pulkit, alone or with "this also", "make this for Pulkit", "exactly like this", or drops several links to be made one after another.
---

# Pulkit reel remakes

The user drops links. Each one becomes one finished video: the reel rebuilt exactly, with Pulkit's footage.

## The user's standing rules

- Run the `watch-video` skill for **every** link. Never describe or build from a reel that did not download.
- One render per link. Make them one after another, then **send all the renders together, once**.
- "I need the caption" for a link: paste that post's caption, word for word, under its video (`caption.txt` from the watch script).
- **Vertical 1080x1920** unless they ask for another shape, even when the reel is not vertical.
- Same music (the reel's own audio track), same words, same font, same texture and feel.
- Pulkit never looks into the lens. Keep him centred. Text never sits on his eyes.
- Not wanted: the bent-over standing part of `IMG_7071_1` (before 8 s), and the first part of the lounge clip `19` (4-9 s), where he looks at the camera.
- Liked: the gym (`IMG_1043`) on energetic words, the lounge from 16.6 s on, the seated kitchen shot.
- Don't repeat a lead clip across a batch: check `pulkit-broll/reels/USED.md`, and add to it.

## For each link (from `pulkit-broll/`)

1. **Watch.** `bash tools/watch_reel.sh URL <scratch>/reelN`, then read every sheet and transcribe `audio.wav`. Decide which kind it is:
   one locked shot, a montage, or a lyric edit. Get the exact numbers: cut frames at the reel's own fps, every text switch, the ink box of the text,
   text colour, darkness (luma percentiles), average colour.
2. **Type.** Fit fonts by ink width and cap height, not by eye. Helvetica-class: TeX Gyre Heros / Nimbus Sans (`apt install fonts-texgyre fonts-urw-base35`).
   When only a few letters differ, re-cut a small font as `reels/last-quarter/make_font.py` does.
3. **Footage.** Match shot for shot by content and mood (`CATALOGUE.md`). Look at strips before choosing, and at first/middle/last frames after cutting.
   - montage: `tools/conform.py shots.json` (frame-exact, conformed to the reel's fps, HDR cleaned)
   - time-lapse: `tools/timelapse.py spec.json` (needs a locked-off clip; `19` from 16.6 to 29.9 s does not move a pixel)
   - horizontal crops: `tools/reframe.py`
4. **Build** in HyperFrames under `reels/<name>/`. Audio is the downloaded reel itself (`assets/reference.mp4`, git-ignored).
   Grade through `hyperframes media-treatment` until the luma percentiles and average colour land on the reel's. An animated
   `--hf-color-grading-exposure` replaces the grade's own exposure, so set it to the value you want.
5. **Check** (`hyperframes check`), look at every shot, render at the reel's fps (`--fps 25` or `30`), then verify: cut frames, audio offset 0 ms, text overlap.

Paint out signs or lights that read into the text when the camera is locked (`patch` in the time-lapse spec).
