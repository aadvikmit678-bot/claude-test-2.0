# Palmer Luckey edit: working files

The raw footage stays in the Drive folder "Palmer Lucky": https://drive.google.com/drive/folders/1FG2mvw3V_pAl9GxR2660SrYRrZ2QUxTy. That's about 3 GB, with single files up to 647 MB, which is too big for git. Download it with `tools/footage/drive_walk.py` and `tools/footage/drive_get.sh`. A session that has it puts it in `palmer-src/raw/`, with short-name links in `palmer-src/k/<key>.<ext>` (both git-ignored).

| Path | What it is |
|---|---|
| `CATALOGUE.md` | Start here: script line → best clip and backups, gaps, Palmer's own soundbites, every file scene by scene, and the photos |
| `SCENES.md` | The second pass: every file scene by scene, a finder by subject (Palmer's looks, the Oculus story, his toys, each product, explosions, ready-made cards, Tony Stark), the five style references decoded, formats and crops |
| `vo_lines.tsv` | Start and end of each of the voiceover's 29 lines in `Palmer luckey.mp3` (79.8 s) |
| `notes/NOTES.md` | The raw per-file notes the catalogue was written from |
| `notes/tree.tsv`, `notes/keys.tsv` | The Drive folder listing (path, kind, file ID, name), and each file's short key mapped to its Drive name |
| `transcripts/<key>.json` | Whisper transcripts of every file with speech (read them with `tools/footage/tx.py`, search them with `find.py`). `vo.json` has word timings. The rest are music or effects only: anduril_16, anduril_87, drones, edit_montage, fact, montage2, jet, ironman_cave, pinterest_ref, ref_1scene, furyssv and shock_vfx (the last two carry a song). |
| `sheets/sheets/<key>_sheetNN.jpg` | One thumbnail per shot, with its cut time and length (`shots.py`) |
| `sheets/grid/`, `sheets/tsheets/` | A frame every few seconds through the long interviews and the dark films (`grid.py`) |
| `sheets/imgsheets/` | Contact sheets of the photo folders, with file names |
| `sheets/dense/` | The five style references at 2–10 frames a second, each frame stamped with its time |
| `sheets/shotlists/<key>.json` | Each file's specs and shot list (every cut's start and end time), from `shots.py` |
| `checks/picks1–10.jpg` | The exact frames used to verify the best picks, each labelled with file and time |
| `checks/` (other) | Frame proof for the "This guy is Tony Stark" subtitle, the subtitle-free fireball, the headset-demo layout, the Mk II workprint burn-in, and photo 32 |
| `checks/f_*.jpg` | Frames of the "NO OPEN TOE SHOES" floor sign in 60 Minutes (US), at 10:18.8–10:20 |
| `transcripts/ted_2m30-3m02_base.en.txt` | A cleaner (base.en) re-transcription of TED 2:30–3:02, where Palmer tells the story in his own words |
| `notes/logs/` | Logs of the download, shot detection and transcription runs |
| `scripts/` | The Palmer-specific scripts. `dl.sh` downloads the folder; `keys.py` gives each file its short key; `run_*.sh` batch the shot detection and transcription; `timesheet.py` makes one sheet at a fixed step; `carve264.py` was the failed attempt to recover the broken file. Their paths point at the old session's scratch folder, so edit them before reuse. The general-purpose versions are in `tools/footage/`. |

The photos (139 images, 50 MB) also stay in Drive. Their contact sheets are in `sheets/imgsheets/`.

`Anduril - The Startup Reshaping Geopolitics.mp4` in the Drive folder is broken: it was cut off during upload. Ask for a re-upload.
