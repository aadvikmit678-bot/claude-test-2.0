---
name: pulkit-broll
description: Turn any line of text into a finished B-roll text video for Pulkit Saini, using his own B-roll: 9:16, plain white Helvetica-style text, one consistent grade, no music (music is added on Instagram). Use whenever the user sends text or an idea for Pulkit ("make a video: ...", "pulkit: ...", "b-roll text video", "text video for Pulkit"), asks for several at once, asks to change the look, or runs /pulkit-broll.
---

# Pulkit B-roll text videos

Any text the user sends becomes a video at once: his B-roll (one clip, two clips or a montage) with the text on it.
The project is `pulkit-broll/` (HyperFrames). The catalogue of usable moments is `pulkit-broll/catalogue/CATALOGUE.md`.

## The look (the user's brief; keep it unless they ask otherwise)

- 1080x1920, 30 fps, no sound. The user adds trending music on Instagram.
- Text: plain white, TeX Gyre Heros Regular (a Helvetica clone), 60 px, centred, 720 px wide, line height 1.28. No stroke, no box, no outline. Each card's text is exactly as the user typed it (keep their case and punctuation).
- The first card is on screen from frame 0 (it is the thumbnail). Later cards fade in over 0.35 s; the card before fades out over 0.2 s.
- Text goes in the darkest of four bands (y 560, 740, 900 or 1060) across the clips used; inside the Instagram Reels safe area.
- Grade: `moody-editorial` (Muted Editorial preset at 0.75, slightly darker, soft vignette, fine grain), applied with `hyperframes media-treatment`. Clips that are bright behind the text are pulled down further, in proportion (`bright_fix` in `catalogue/grades.json`).
- `--style auto` (default) adds a faint soft shadow (not a stroke) only when the footage behind the text is still bright (band brightness over 0.6). `--style plain` never adds it. Tell the user when a video got the shadow.

## Make a video

```bash
cd pulkit-broll
python3 -I tools/make.py "first card | second card // forced line break" [--layout single|two|montage] [--clips id,id] [--name slug]
```

- Cards are separated by `|` or new lines; `//` breaks a line inside a card.
- Layout `auto` (default): 1 card is one clip, 2 cards two clips (cut on the card change), 3 or more a montage (a cut every 1.4-1.8 s).
- Clips are picked by matching words in the text to the tags in `catalogue/selects.json`, by rating, by how dark they are behind the text, and by how often they were used before (`catalogue/usage.json`), so videos don't repeat footage. `--clips` names them; `--avoid` excludes some; `--seed N` gives a different pick.
- It writes `index.html` and `compositions/text.html`, keeps copies in `videos/<slug>.html` and `videos/<slug>.text.html`, runs `hyperframes check` (with `--safe-zone reels`) and renders `renders/<slug>.mp4` (about 75 s for a 6 s video). `--rerender <slug>` renders a kept one again.
- If it prints `NOTE: the text is hard to read` (the check measured contrast under 3:1), make it again with other footage (`--avoid <id>`) before sending; keep the clip only if the user chose it.
- Then look at the result before sending it: one frame per second as a strip (`ffmpeg -i renders/<slug>.mp4 -vf "fps=1,scale=300:-2,tile=8x1" -frames:v 1 strip.jpg`), and check that the text is readable on every clip. Send the MP4 with SendUserFile.

For a batch ("make 5 from these lines"), run make.py once per video, one at a time (renders are CPU-heavy), then send them together.

Choosing a layout when the user doesn't say: a short punchy line is best on one strong clip (`single`); a setup and a payoff on two clips (`two`); a list or a three-beat thought as a `montage`. Suggest the clip when the text names something visible (gym, travel, whiteboard, calls, night, car).

## If assets/selects is empty (a new session)

The footage is not in git. Rebuild it (about 2 minutes to download and 10-15 minutes to cut):

```bash
cd pulkit-broll
node tools/fetch.cjs work/sources                   # downloads the 62 files from the Frame.io share
python3 -I tools/prep_selects.py work/sources        # cuts the 49 selects into assets/selects/
```

`fetch.cjs` needs the Frame.io share (https://f.io/rcEbOQEn) to stay public. If it is gone, ask the user for the files (Drive or upload) and put each as `work/sources/<key>.mp4` using the key-to-name table in `catalogue/CATALOGUE.md`.

## Changing the look

- Another grade: `--grade warm-memory` (warmer, faded) or `--grade editorial-soft` (lighter). Add or tune looks in `catalogue/grades.json`; looks must stay `media-treatment` payloads (never CSS filters). Compare before and after on frames before making a new look the default.
- Text size or position: `--size`, `--text-y`. For a change the user wants every time, change the default in `tools/make.py` and say so.
- New footage: download it, add selects to `catalogue/selects.json` (id, src key, in, out, rating, tags, what), add the source to `catalogue/sources.json`, run `prep_selects.py`, then run `python3 -I tools/measure.py --only <ids>` (frame rate and brightness behind the text), and update `CATALOGUE.md`.

## Rules

- Only Pulkit's own footage from this catalogue. Never generated footage.
- Normal B-roll: no cut-outs, masks, relighting or mirrored shots. The user turned those down.
- Clips marked `private` in `catalogue/selects.json` show readable messages or email. They are never picked on their own; don't use them without checking the screen at full size.
- Clips flagged "check: person" (`desk-studio-wide`, `lounge-laptop`, `lounge-sitdown`) may not show Pulkit: say so if one is used.
- Don't commit `assets/selects/`, `work/` or `renders/` (they are large and rebuilt). Commit the catalogue, tools, `videos/*.html` and the logs (`catalogue/usage.json`, `catalogue/made.json`).
