---
name: studio
description: Raw Canvas Studio, the user's board for directing video edits. It holds each video's script line by line with the look chosen for every line (a trimmed part of a reference reel, a saved preset, or both), the look for the whole video, the preset library, review notes on cuts, and standing rules. Use when the user says "build from the studio board", "read the board", "fetch my references", "use preset X on line N", "save this as a preset", "add the render to review", "go through my notes", pastes text starting with "STUDIO BRIEF", or runs /studio.
---

# Raw Canvas Studio

The studio is a page the user keeps open beside the chat. They choose looks there; you build in the chat with HyperFrames. Everything they set is in the page's database, which you read and write with the `mcp__claude-artifacts__*` tools (find them with ToolSearch if they are not loaded).

- **Page:** https://claude.ai/artifact/D7By48N72AnMHJFAtKNbTg
- **Slug (for every tool call):** `620ae285-b6f5-4eb0-8e95-1848dbc8285b`
- **Page source:** `studio/app/` in this repo. **Library copy:** `studio/presets/` and `studio/seed/`. **Tools:** `studio/tools/`.

If the artifact tools are missing in a session, work from the brief the user pastes and from `studio/presets/*.json`, and say that you could not read the live board.

## What is in the database

One document per item. Read a collection with `db_list` (add `as_file: true` for large ones), one document with `db_get`, a filtered set with `db_query`.

| Collection | What a document is | Fields that matter |
|---|---|---|
| `projects` | One video | `name`, `aspect`, `fps`, `notes` (overall direction), `style` (the look for the whole video: `typography`, `motion`, `texture`, `color`, `sound`, `pacing`, each `{kind, id, match, note}`) |
| `lines` | One script line | `projectId`, `idx` (order), `text`, `start`, `end` (voiceover seconds), `cues` (the looks for this line), `note` (direction), `status` (`todo`, `built`, `approved`) |
| `refs` | A reference reel | `url`, `title`, `status` (`link`, `queued`, `ready`, `failed`), `assetId`, `assetUrl`, `duration` |
| `clips` | A trimmed part of a reference | `refId`, `in`, `out` (seconds), `name`, `take`, `note` |
| `presets` | A saved look | `name`, `category`, `status` (`draft`, `final`, `archived`), `summary`, `project`, `ref` (`url`, `title`, `in`, `out`), `recipe` (`typography`, `motion`, `layout`, `texture`, `color`, `sound`, `pacing`), `lessons`, `code` (`branch`, `files`, `snippet`), `doc` (full write-up), `demoId`/`demoUrl`, `posterId`/`posterUrl` |
| `rules` | A standing rule | `text`, `scope`, `on`, `why` |
| `cuts` | A render to review | `projectId`, `label`, `assetId`, `assetUrl`, `duration` |
| `notes` | A review note | `cutId`, `projectId`, `t`, `tEnd`, `text`, `cue`, `status` (`open`, `done`), `reply` |

A **cue** is `{kind: "clip" | "preset", id, take: [...], match: "exact" | "feel", note}`.

- `take` lists what to take from it: `typography`, `motion`, `transition`, `layout`, `texture`, `color`, `pacing`, `sound`. An empty list means everything.
- `match: "exact"` means measure the reference and reproduce its timing, sizes and motion values on the user's own content, then compare frame by frame before showing it. `match: "feel"` means the same idea, adapted to the line.

To get the whole board as text: export the collections with `db_list ... as_file: true` into one folder named `<collection>.jsonl`, then

```bash
python3 -I studio/tools/studio.py brief <folder> --project "<name or id>"
```

## Before any build

1. Read `rules` and follow every rule with `on` not false. A rule the user set wins over a reference.
2. Read the project, its lines in `idx` order, and every clip and preset the cues point at. For a preset, read `recipe`, `lessons`, `doc` and the files in `code.files` (on `code.branch`: `git show origin/<branch>:<path>`).
3. A preset with `status: "draft"` is used only where a cue or the user names it. Never pick a draft or an archived preset on your own.
4. If a line has no cue, follow the look for the whole video (`projects.style`).

## The jobs

### Build from the board

For each line that is not `approved`: gather its cues, analyse any reference part (below), build it in HyperFrames following the `hyperframes` skill, run `npm run check`, snapshot the moment and compare with the reference frames. Set the line's `status` to `built`. Then add the render to Review (below) and tell the user which lines changed.

Take the *look* from a reference: type treatment, motion, timing, layout, transitions, texture, colour treatment, pacing. The script, the footage, the words on screen, the logos, the voice and the music are the user's own. Do not carry a reference's footage, captions, logos or audio into the edit. The one exception is a remake the user asks for with the same words and music (`pulkit-remake`): there the text and the sound are the reel's, the footage never is.

### Fetch references

Fetch a reel only when the user asked for that reel: its `status` is `queued` in the board, or they named it in the chat. Do not fetch `link` references on your own.

```bash
python3 -I studio/tools/studio.py fetch "<url>" --out studio-work/refs
```

It downloads into a new folder per reel and makes `proxy.mp4` (small, plays in a browser). `studio-work/` is git-ignored: never commit a reel. Then:

1. `upload_asset` with the slug and the `proxy.mp4`.
2. `db_get refs/<id>` for its version, then `db_write` a `merge` with `ifVersion`: `{status: "ready", assetId, assetUrl, duration, width, height, title}`.
3. If the download fails, merge `{status: "failed", error: "<plain reason>"}` and tell the user they can drop their own copy of the file into the page.

References are for the user's own study. If they talk about sharing the page with others, say that the page holds the reels that were fetched into it.

### Analyse a reference part

Work on the trimmed range only, at a density that shows the motion:

```bash
python3 -I studio/tools/studio.py sheet studio-work/refs/<key>/source.mp4 <in> <out> studio-work/sheets/<clip id> --fps 12
```

Read every sheet (each frame carries its time). Use the reel's own frame rate for anything fast (`studio.py probe` gives it; `--fps 24` or `30`). Write down, before building: frame numbers, sizes in pixels at 1080p, positions, colours, the order things land in, how long each step holds. Measure; do not estimate. For a whole reel, use the `watch-video` skill.

### Add a render to Review

```bash
python3 -I studio/tools/studio.py proxy renders/<file>.mp4 --out studio-work/cuts/<label>.mp4
```

`upload_asset` the proxy, then `db_write` a `set` on `cuts/<new id>`: `{projectId, label: "v7", assetId, assetUrl, duration, note}`. Number labels in order (`v1`, `v2`, ...).

### Go through review notes

`db_query notes where projectId == <id>`, keep `status != "done"`, sorted by `t`. For each: do what it says at that moment; if it carries a `cue`, that preset or reference part is the look to use there. After the new render is in Review, `merge` each note with `{reply: "<one or two sentences: what changed>"}`. Leave `status` for the user to tick, unless they asked you to close notes.

When a note says to keep something as it was, change nothing else about it.

### Save a preset

Do this when the user says a part is right ("save this as a preset", "save the dangerous one"), never before approval.

1. Cut the demo from the approved render and upload it and its poster:
   ```bash
   python3 -I studio/tools/studio.py clip renders/<file>.mp4 <in> <out> studio/presets/media/<id>.mp4 --height 480
   ```
2. Write the document (`db_write` `set` on `presets/<id>`, id in kebab-case): `name`, `category`, `status: "final"`, `summary` (what the viewer sees), `project`, `usedAt`, `ref` (the reel's `url`, `title`, `in`, `out`, `what`), `recipe` with concrete values from the code (font, weight, size in px at the composition's size, colours as hex, durations in frames or seconds, eases, blend modes), `lessons` (every correction the user gave on the way, as "what was wrong, then the fix"), `code` (`branch`, `files` with line ranges, `snippet`: the smallest piece that makes the effect), and the uploaded `demoId`, `demoUrl`, `posterId`, `posterUrl`.
3. Keep the repo copy in step: write `studio/presets/<id>.json` with the same fields plus `"demo": {"file": "media/<id>.mp4", "poster": "media/<id>.jpg"}`, and commit.

The lessons are the point of a preset: they are what stops the same notes coming back. Take them from the conversation, the commit messages and the project's spec.

The eight looks from the BlackRock edit also live in the `edit-presets` skill with their working code (`.claude/skills/edit-presets/presets/<name>/`): `PRESET.md`, `frames.jpg` (reference above, ours below), `recipe.py`. Their studio documents point there in `code.files`. For a new preset with code worth reusing, add the same three files there too.

### Apply a preset

Read the whole document first, lessons included. Rebuild it for the new line from `recipe`, `code.snippet` and `code.files`, swapping in the new words, word times and footage. If it came from `edit-presets`, follow that skill's "Applying a preset" steps. Show a snapshot next to the preset's demo before rendering.

### Edit or delete from the chat

The user can edit and delete presets, parts, references, rules and notes in the page. When they ask you to do it: `db_get` for the version, then `db_write` `merge` or `delete` with `ifVersion`. To bring page edits back into the repo: export `presets` with `db_list ... as_file: true` as `presets.jsonl` and run `python3 -I studio/tools/library.py pull <folder>`.

## Writing to the database

- A new document: `db_write` with `op: "set"`. An existing one: `db_get` first, then `merge` with `ifVersion`. Send one `db_write` at a time.
- Many documents from files: `python3 -I studio/tools/library.py docs --assets <map.json> --out studio/.build/docs`, then `db_write_files` with the entries in `_calls.json` (files must be inside the repo folder).
- Ids: letters, digits, `_` and `-`. Times are seconds as numbers.
- Set `createdAt` and `updatedAt` (ISO time) on documents you create.

## Changing the page itself

Edit `studio/app/`, look at it with the stand-in data, then update the artifact:

```bash
python3 -I studio/tools/library.py files > studio/.build/files.json     # then map each key to "/_blob/<key>" as an assets file
python3 -I studio/tools/library.py state --assets <map.json> > studio/.build/state.json
node studio/dev/preview.cjs --state studio/.build/state.json --files studio/.build/files.json --out studio/.build/shots
```

Then `get_artifact` for the live version and `publish_files` with `slug`, `base_version` and only the files that changed. The page declares `db`, `assets` and `ui`; keep those when publishing.
