---
name: pulkit-broll-text
description: Turn any line of text into a finished Pulkit Saini B-roll text video (9:16, plain white text over his own B-roll, aesthetic grade, no music). Use whenever the user sends an idea, a line, a hook or a list of lines "for Pulkit", says "B-roll text video", "make this a text video", "b roll + text", or drops text with no other instruction in a session about Pulkit's content.
---

# Pulkit B-roll text videos

The format: one, two or a montage of Pulkit's own B-roll clips, with one short plain white line of text on top.
No music: the user adds trending audio when posting. Everything lives in `pulkit-broll/` in the repo
`aadvikmit678-bot/claude-test-2.0` (branch `claude/vibrant-thompson-jjvz5u`, or wherever it has been merged).

## House style (fixed unless the user says otherwise)

- 1080x1920, 30 fps, 5-12 s (about 0.3 s a word + 2.5 s). Hard cuts only, no transitions, no zooms.
- Text: Inter 500, 56 px, white, centred, sentence case, line height 1.28, max width 690 px. Its bottom edge sits at
  y = 820, clear of TikTok/Reels/Shorts buttons and captions. No outline, box or animation: on screen from frame 0
  to the last frame. A soft shadow and an edgeless radial dimming behind the words keep it readable (contrast 3:1+).
- Break lines by hand with `\n`: 2-3 lines, about 3-5 words a line, never one orphan word.
- Grade: `aesthetic` in `grades.json` = the HyperFrames Film Memory treatment (`vintage-wash` 0.6, vignette 0.12,
  grain 0.12). It is applied through `hyperframes media-treatment`, never CSS filters.
- Footage is SDR. The iPhone clips are HDR (HLG); `tools/prep.py` tone-maps them to Rec.709 when it cuts them.

## Every request

1. **Footage present?** `ls pulkit-broll/footage/lib | wc -l` should be 62. If not (new container):
   `cd pulkit-broll && NODE_PATH=$(npm root -g) node tools/fetch_frameio.js https://f.io/rcEbOQEn` (about 1 GB,
   a few minutes), then `python3 -I tools/prep.py` (about 8 min on 4 cores; run it in the background).
2. **Pick clips** from `CATALOGUE.md` by mood, not by keyword:
   - one clip for a heavy, reflective line (`deck-bridge-fog`, `ferry-rail-mountains`, `river-night-phone`);
   - two clips for a statement and its turn;
   - a montage of 3-5 clips (at least 1.2 s each) for momentum lines.
   Prefer quality A and clips with Pulkit in frame. Use *low-res* clips only inside fast montages. Use the
   talking-to-camera clips only when the text is his own quote. Don't reuse the same lead clip in back-to-back
   videos of one batch. `id@3` starts 3 s into a clip.
3. **Make it:**
   `cd pulkit-broll && python3 -I tools/make.py --slug 06-name --text "Line one\nline two." --clips a,b@2,c [--duration 7]`
   It writes `videos/<slug>/` (index.html, compositions/text.html, assets/clips, spec.json) and grades each clip.
4. **Check and look:** in `videos/<slug>`: `npx --yes hyperframes@0.10.15 check` must pass, then
   `npx --yes hyperframes@0.10.15 snapshot --frames 4 --output snap` and read the frames: text placement, no orphan
   word, the face not hidden behind the text, the cut lands well.
5. **Render:** `npx --yes hyperframes@0.10.15 render --output renders/<slug>.mp4` (about 1 min per 5 s; one render
   at a time). Send the MP4 to the user, then commit the video folder (renders and clips are git-ignored) and push.
   For many lines at once, write them to a TSV (slug, text, clips, duration) and loop over it with `read -r`
   (without `-r` the shell eats the `\n`).

## Files

| File | What it is |
|---|---|
| `library.json` | Every usable moment: id, source file, in/out, quality, tags, description |
| `CATALOGUE.md` | The same as a readable table (`tools/catalogue.py` regenerates it) |
| `grades.json` | Named looks: `aesthetic` (default), `muted`, `none` |
| `template/compositions/text.html` | The text layer |
| `tools/fetch_frameio.js` | Re-downloads the Frame.io share |
| `tools/prep.py` | Cuts, tone-maps and reframes `library.json` into `footage/lib` |
| `tools/make.py` | Text + clips -> a HyperFrames project |
| `tools/libsheet.py` | First/middle/last-frame sheets of library clips, to check cuts |

New footage: add it to the Frame.io share (or `footage/raw`), look at it (`/watch-video`), add its moments to
`library.json`, run `tools/prep.py --only <ids>` and `tools/catalogue.py`.
