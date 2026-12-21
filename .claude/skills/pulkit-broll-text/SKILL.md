---
name: pulkit-broll-text
description: Make Pulkit Saini's B-roll text videos - his own B-roll footage with a line of plain white Helvetica-style text on it, muted (he adds trending audio in Instagram). Use when the person gives a line, an idea or a list of lines for a "B-roll text video", "b-roll + text", "text reel" or "trial reel" for Pulkit / RawCanvas, or asks which of Pulkit's B-roll clips to use.
---

# Pulkit B-roll text videos

The whole workflow lives in `pulkit-broll/` (README.md for the details). One command turns a line of text into a
finished 1080x1920 MP4: `python3 tools/make_video.py "<text>"`.

## Rules the person set

- **Muted.** No voice, no original sound, no music. They put the trending audio on in Instagram. Never add audio.
- **Plain text.** White, Helvetica-style (TeX Gyre Heros), centred, no box, outline or animation. Use their words
  exactly (case, emoji, line breaks), except that commas and full stops are dropped: a house rule from the Cut room
  board (abbreviation dots like U.S. and ? ! stay; `--keep-punctuation` turns it off for one video).
- **Aesthetic grade.** The house look in `catalog/style.json`, applied per shot through `hyperframes
  media-treatment` by the generator. Do not swap it for CSS filters or LUTs, and never add a vignette (house rule).
- **Other house rules** (Cut room board): videos, not photos; no zoom pushes, pans or zoom-blur whips on B-roll; no
  money B-roll; no equal-length montages.
- **His footage only.** The 69 moments in `catalog/segments.json` / `CATALOG.md`. Shots where he talks to camera
  are left out on purpose (muted, they look wrong).
- When they send an idea, make the video straight away; no need to ask which clips unless they want to choose.

## Making a video

1. `cd pulkit-broll`. If `assets/clips/` is empty (new machine or chat), run `python3 tools/build_library.py`
   first (fetches the Frame.io share, about 10 minutes).
2. Pick the format from the text, or as asked:
   - one shot (short line): `python3 tools/make_video.py "line"`
   - two shots, the text changes at the cut: `"first part || second part"`
   - montage of short cuts: `--mode montage`
   - steer the footage with `--tags` (work, call, podcast, team, gym, night, travel, reflect, home) or name the
     shots with `--shots id1,id2` (ids in `CATALOG.md`). Read `CATALOG.md` to choose shots that fit the line.
3. Read the JSON it prints: `layout_notes` say when text had to shrink or reaches him; `check_warnings` come from
   `hyperframes check`.
4. Look before you send: pull 3-4 frames (`ffmpeg -ss <t> -i renders/<id>.mp4 -frames:v 1 ...`) and read them.
   Fix anything that reads badly (swap a shot with `--shots`, move the words with `--position low`).
5. Send `renders/<id>.mp4` with SendUserFile. Each render takes about a minute; several lines can go in one go.

## Keeping it fresh

`catalog/usage.json` records which shots each video used; the picker avoids recent ones. With ~10 posts a day the
footage repeats within a couple of weeks: mention it when the same shots keep coming up, and suggest new B-roll
(they add clips to the Frame.io share, then `build_library.py --all`, watch the new clips, add their moments to
`catalog/segments.json` with `text_zone`/`text_bottom`, run `measure_segments.py` and `catalog_sheet.py`).
