# Palmer Luckey edit: working files

The raw footage stays in the Drive folder "Palmer Lucky": https://drive.google.com/drive/folders/1FG2mvw3V_pAl9GxR2660SrYRrZ2QUxTy. That's about 3 GB, with single files up to 647 MB, which is too big for git. Download it with `tools/footage/drive_walk.py` and `tools/footage/drive_get.sh`.

| Path | What it is |
|---|---|
| `CATALOGUE.md` | Start here: script line → best clip and backups, gaps, Palmer's own soundbites, every file scene by scene, and the photos |
| `vo_lines.tsv` | Start and end of each of the voiceover's 29 lines in `Palmer luckey.mp3` (79.8 s) |
| `notes/NOTES.md` | The raw per-file notes the catalogue was written from |
| `notes/tree.tsv`, `notes/keys.tsv` | The Drive folder listing (path, kind, file ID, name), and each file's short key mapped to its Drive name |
| `transcripts/<key>.json` | Whisper transcripts of every file with speech (read them with `tools/footage/tx.py`, search them with `find.py`). `vo.json` has word timings. |
| `sheets/sheets/<key>_sheetNN.jpg` | One thumbnail per shot, with its cut time and length (`shots.py`) |
| `sheets/grid/`, `sheets/tsheets/` | A frame every few seconds through the long interviews and the dark films (`grid.py`) |
| `sheets/imgsheets/` | Contact sheets of the photo folders, with file names |

`Anduril - The Startup Reshaping Geopolitics.mp4` in the Drive folder is broken: it was cut off during upload. Ask for a re-upload.
