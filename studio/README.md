# Raw Canvas Studio

A board for directing video edits with Claude. You choose the look for each line of a script; Claude reads the board and builds the edit in the chat with HyperFrames.

- **Open it:** https://claude.ai/artifact/D7By48N72AnMHJFAtKNbTg
- **Claude's instructions:** `.claude/skills/studio/SKILL.md` (say `/studio`, or "build from the studio board")

## What you do in the page

| Section | For |
|---|---|
| **Board** | One video: its script as lines, the look for the whole video, and for each line a reference part, a preset, or both. Each look has "take" (typography, motion, transition, layout, texture, colour, pacing, sound) and "match" (Exact or Feel). |
| **References** | Paste reel links or drop a video file. A reel in the page gets a filmstrip timeline with two handles: mark the part you want, name it, save it. A saved part can go on a line or become a preset. |
| **Presets** | Finished looks. Each keeps a demo clip, the reference it came from, how it is made, the lessons from your notes, and where the code lives. Edit, duplicate, archive or delete them here. |
| **Review** | Watch a cut and leave notes at exact moments, with a preset or reference part attached to say which look you want there. Claude answers under each note. |
| **Rules** | Things you never want to say twice. Claude follows every rule that is switched on. |

**Copy brief for Claude** (top right) gives the whole board as text to paste in the chat.

## What to say in the chat

| Say | Claude does |
|---|---|
| "Build from the studio board" | Reads the rules, the lines and their looks, builds what is not approved, adds the render to Review |
| "Fetch my references in the studio" | Downloads the reels marked Waiting and puts them in the page with their timelines |
| "Use the preset X on line 4" | Attaches and builds it |
| "Go through my notes" | Works through the open Review notes, renders, replies under each |
| "Save this as a preset" | Saves the approved part with its demo clip, recipe and lessons |

## What is in this folder

- `app/`: the page (HTML, CSS, JavaScript modules). The live copy is the artifact above.
- `presets/`: a copy of the library, one JSON file per preset, with demo clips in `presets/media/`.
- `seed/`: the rules, the Palmer Luckey board, and which uploaded file belongs to which preset.
- `tools/studio.py`: fetch a reel, make a small copy of a video, cut a part, make contact sheets of a part, print the board as text.
- `tools/library.py`: move the library between this folder and the page.
- `dev/preview.cjs`: opens the page in a headless browser with stand-in data, for checking a change before it goes live.

## What the library started with

Taken from the finished edits in this repo:

- 12 presets from Palmer Luckey 2.0, including the giant word behind the subject ("dangerous") and the photo grid with glowing words ("dressed like").
- The 8 looks already saved in the `edit-presets` skill from the BlackRock edit, with their write-ups and comparison sheets.
- One whole-video look each for Jamie Dimon, Warren Buffett, Ashton Kutcher, GTA and Robert Pattinson.
- 20 rules drawn from notes you gave more than once.
- The Palmer Luckey board as a worked example, with the published video in Review.

Reference reels from earlier edits are kept as links with their trimmed times. A reel is fetched into the page only when you ask for it.
