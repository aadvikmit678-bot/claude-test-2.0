# Pulkit B-roll text videos

Claude Code loads the workflow as the `pulkit-broll-text` skill (`.claude/skills/pulkit-broll-text/SKILL.md`):
in a chat on this branch, send a line of text and ask for a B-roll text video.

Text in, finished reel out. Pulkit's own B-roll with a line of plain white text on it, 1080x1920, 30 fps,
**muted** (no voice, no original sound, no music: the trending audio is added in Instagram).

```bash
cd pulkit-broll
python3 tools/make_video.py "your line here"
```

The MP4 lands in `renders/<id>.mp4`, and `videos/<id>/` is the editable HyperFrames project behind it (open it in
the HyperFrames desktop app or `npx hyperframes preview` to nudge the text or swap a shot).

## Formats

| You want | Command |
| --- | --- |
| One shot, text on it | `make_video.py "line"` (default for short text) |
| Two shots, text changes at the cut | `make_video.py "first part \|\| second part"` |
| A montage of short cuts, text stays | `make_video.py "line" --mode montage` |
| Steer the footage | `--tags gym,night` (work, call, podcast, team, gym, night, travel, reflect, home) |
| Exact shots | `--shots kyoto-river-alone,gym-preacher-curl` (ids from `CATALOG.md`) |
| Line breaks | write `\n` in the text |
| Text lower / centre | `--position middle` or `--position low` |
| Length | `--duration 7` (default: from the number of words, 5 to 11 s) |
| Slow motion | `--slowmo on` (60 fps clips play at half speed; on by default for single 60 fps shots) |

The text is used exactly as written (case, punctuation, emoji). Without `--shots`, the picker matches the text's
words to the clips' tags, prefers higher-quality and calmer shots, avoids shots used in the last ~40 videos
(`catalog/usage.json`), and in a montage takes each cut from a different place.

## The look

* Footage: iPhone HDR tone-mapped to SDR once (`tools/make_proxy.py`), then the house grade from
  `catalog/style.json` applied per shot with `hyperframes media-treatment`: highlights pulled down, a little
  contrast, warm highlights and teal shadows, -15% saturation, and fine grain (no vignette: house rule). Each shot's
  exposure is balanced from its measured brightness, so white-walled rooms and night streets come out alike.
* Text: TeX Gyre Heros Regular (free Helvetica clone, GUST Font License), 58 px, white, centred, no box or
  outline. Where the footage behind the words is bright or busy, a faint dark gradient sits under them, never a
  shape you can see.

## The footage

`CATALOG.md` lists every usable moment (id, what happens, in/out, quality), from the Frame.io share
*B roll + Text vid assets* (62 clips, December 2026). Talking-to-camera recordings are left out: muted, they look
like a man talking with no voice. `catalog/segments.jpg` shows one frame of each moment.

New machine or new chat: the clips are not in git. `python3 tools/build_library.py` fetches fresh links from the
share and rebuilds `assets/clips` (only what the catalogue uses, about 10 minutes the first time).

New B-roll: add it to the Frame.io share, run `python3 tools/build_library.py --all`, watch it, add its good
moments to `catalog/segments.json`, then `python3 tools/measure_segments.py` and `python3 tools/catalog_sheet.py`.

Needs: Python 3 with numpy and Pillow, ffmpeg with zscale, Node with Playwright (for the share), and the
HyperFrames CLI (`hyperframes` skill launcher, or `npx hyperframes@0.10.58`).
