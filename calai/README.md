# Cal AI edit

The next edit: 16:9, horizontal only, about Alfie Dickens, who scaled Cal AI's influencer program, over the voiceover
`00_vo-elevenlabs.mp3` (84 s). Nothing is built yet: this folder holds the footage review.

| Path | What it is |
|---|---|
| `CATALOGUE.md` | Start here: every file of the Drive folder, the script line by line with footage for each line, every clean shot of Alfie with what he says, his quotes word-timed, and a check of the script's facts |
| `notes/onscreen01.json` | What is on screen in the main interview (01), every 0.25 s: Alfie alone, split screen, slide, screen recording, the host |
| `tx/` | Transcripts of every file, with word timings (faster-whisper; small.en for the voiceover and Alfie's videos, base.en for the rest) |
| `scripts/onscreen01.py` | Rebuilds `notes/onscreen01.json` from the video |

The raw files stay local in `calai-src/` (git-ignored): `raw/` under their Drive names, `k/` the same files under short
keys (`00_vo-elevenlabs.mp3` … `22_ig10_…mp4`). The repo is public, so the Drive links are not kept here.
Rebuild the transcripts with `tools/footage/fw.py OUT MODEL --words FILES`, keyframe sheets of the 4K files with
`tools/footage/keyframes.py`.
