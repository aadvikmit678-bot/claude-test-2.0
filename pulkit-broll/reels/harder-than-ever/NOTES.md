# harder-than-ever: horizontal lyric reel with Pulkit's B-roll

A 16:9 remake of an Instagram lyric reel (https://www.instagram.com/reel/DeZzFbfPCw-/): the same song, the same
words on the same frames, the same type style and cut rhythm, with Pulkit's own footage cropped to 1920x1080.

## What matches the reference exactly
- **Cuts:** all 17 land on the reference's frames (9, 16, 24, 32, 74, 94, 124, 127, 130, 132, 135, 160, 187, 203, 231, 242, 266). v2 adds one cut at frame 13 (the gym, on "harder"); the frame-16 and frame-24 flicker stays.
- **Words:** all 46 switch on the reference's frames (read frame by frame at 30 fps), including the one-frame blinks on relax, countless and wrong.
- **Sound:** the reference's own audio (`assets/reference.mp4`), sample-aligned (0 ms offset).
- **Text position and size:** measured from the reference's ink: sans baseline at y 599, x-height 66 px; script words sized to the reference's ink widths.
- **First shot:** flickers between a red night look and a grey day look on the same four frames as the reference.

## What is a substitute or approximate
- **Sans:** Inter Tight Bold, 116 px, letter-spacing -0.035em. The reference's font is narrower; this matches its height and is within about 3% of its widths.
- **Script:** Satisfy, the closest free match out of about 60 fonts; the reference's script is likely a paid CapCut font.
- **Chrome fill** on relax, countless and wrong: a generated texture (`make_texture.py`) that imitates the reference's ice/chrome look, not the original image.
- **Footage:** Pulkit's B-roll, shot for shot by content: desk, gym curls on "harder than ever", lounge (typing, not looking at the camera), ferry ("relax"), laptop, a 4-flash montage, the office, the deck and bridge, a night drive, neon at night, a steering wheel ("wrong"), standing at the desk under the HUSTLE poster ("they said that I can't"), and seated at the laptop ("but I know that I can").

## Changes in v2 (requested)
- "harder than ever": the gym (IMG_1043, preacher curls), with the red/grey flicker kept.
- Lounge: a later part of the clip (19 at 20.0 s), where he's typing and not looking at the camera.
- "they said that I can't": IMG_0084 at 0.95 s, standing at the desk, in place of the bent-over kitchen shot.

## Rebuild
1. Footage: `pulkit-broll/footage/raw` (Frame.io 1080p, `tools/fetch_frameio.js`) and `footage/raw4k` (Frame.io's 4K copies of FOR_SURE_USE_THIS_2, 19, IMG_2981, IMG_3027, IMG_7130 and IMG_7071_1).
2. `python3 -I tools/reframe.py reels/harder-than-ever/shots.json` (from `pulkit-broll/`) cuts and crops every shot.
3. Put the reference reel at `assets/reference.mp4` (`yt-dlp` the link above).
4. `python3 -I build.py` (from this folder) writes `index.html` and `compositions/lyrics.html` and grades the clips. Then `npx --yes hyperframes@0.10.15 render --fps 30 --output renders/harder-than-ever-v2.mp4`.

## Check
- `hyperframes check` passes with 0 errors.
- Its warnings are the reference's own style, kept on purpose: words held for 0.07-0.4 s, and 46 timed words in one file.
