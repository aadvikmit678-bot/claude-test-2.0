# Cut room

The edit board: a Claude artifact where a video is planned line by line, reviewed cut by cut, and where the
references, presets and house rules live. Claude works from it with the `cut-room` skill
(`.claude/skills/cut-room/SKILL.md`), which also describes its database.

Published at https://claude.ai/artifact/YMo34S1CZhS1NzgAAiLZ7F (private to its owner until shared).

| Part | What it does |
|---|---|
| Board | The script as lines. Each line takes pins (a trimmed part of a reference, Exact or Feel, or a preset), what to take from each, a direction and pictures. "The whole video" holds the look. "Send to Claude" hands the job to the chat. |
| Timeline | The whole edit on one timeline: the voiceover, the script line by line, marked sections, and clips on up to four tracks, black where nothing is. Add, move, trim, split and replace clips. Tracks are layers: the highest one that is on shows and sounds, the eye beside a track switches it off and on, and V switches one clip, so two versions of a part can lie over each other. The voiceover can start later than 0, after a cold open; when that opening is trimmed, one button moves the whole film behind it. Open a reel in the panel beside it and drag the part you take onto a line or a section, and leave notes that stay with their clip. The script is text: cut a line at the cursor or the playhead, join two, or push words into the next one, and each word stays at the moment it is said. |
| Review | Every cut Claude uploads, with a filmstrip timeline. Notes sit at a moment or a range, with drawings on the frame, pictures, pins and dictation. Claude answers under each note. A line's built part can be played beside its reference. |
| References | Paste one or many reel links; Claude downloads them. One card per reel. Open one, take a part on its filmstrip, and put it on a line (the script is beside it, and can be edited there) or save it as a preset. |
| Presets | Moments and whole-video looks from the finished edits, each with its demo clip, the reel it came from, how it was built, the numbers and the user's corrections. New, edit, archive, delete. |
| House rules | Always and never rules, each with an on/off switch. Claude reads them before every build. |

## Files

- `src/`: the page, in order: `shell.html`, `styles.css`, then `00-core.js` (store, writes, uploads, hand-off),
  `10-ui.js`, `20-player.js`, `30-pins.js`, `35-script.js` (the script as text), `40-board.js`, `50-review.js`, `54-shelf.js` (the panel beside the timeline),
  `55-timeline.js` (playback and the bars), `56-timeline-view.js` (the timeline page), `60-library.js`, `90-app.js`.
  React 18 and htm from a CDN, no build step beyond joining the files.
- `tools/build.py`: joins them into `board.html` (what is published). `--dev` also writes `dev/index.html` with a
  stand-in for the artifact runtime.
- `dev/serve.py`: serves the dev page with local media and a seed, for a look in a browser before publishing.

```bash
python3 cut-room/tools/build.py --dev
python3 cut-room/dev/serve.py --blobs BLOBS.json --seed SEED.js --port 8765
```
