# Footage tools

Small scripts for going through a folder of raw footage before an edit: download it, see every shot, transcribe it, find quotes, and check picks. They were written for the Palmer Luckey catalogue (`palmer-luckey/CATALOGUE.md`).

They need `ffmpeg`/`ffprobe`, `curl`, Python 3 with `numpy` and `Pillow`, and `whisper` (openai-whisper). Run the Python ones with `python3 -I`.

| Script | What it does |
|---|---|
| `drive_walk.py FOLDER_ID OUT_DIR` | Walks a public Google Drive folder and its subfolders. Writes `OUT_DIR/tree.tsv` (path, kind, id, name). |
| `drive_get.sh TREE_TSV OUT_DIR [PARALLEL]` | Downloads every file in `tree.tsv`, 4 at a time. Skips finished files and retries failures. |
| `shots.py VIDEO OUT_DIR KEY [THRESHOLD]` | Finds the cuts (ffmpeg scene score, default 0.30) and makes contact sheets with one labelled thumbnail per shot. Folds repeats of the same interview angle together. Also writes `KEY.json` with the shot list. |
| `motion.py VIDEO SHOTS.json` | Marks each shot in a `shots.py` list as moving footage or a photo with a slow zoom. Needs OpenCV. A locked-off shot can read as a photo, so look before ruling one out. |
| `grid.py VIDEO OUT_PREFIX STEP [T0] [T1]` | Takes a frame every STEP seconds and lays them out as labelled 8×6 sheets. Use it for long interviews, and for dark films where scene detection misses cuts. |
| `imgsheet.py DIR OUT_PREFIX` | Makes contact sheets of a folder of photos, each labelled with its file name and size. |
| `transcribe.sh OUT_DIR FILE...` | Writes a Whisper JSON for each file: base.en up to 7 minutes, tiny.en for longer files. Runs one file at a time on every core. |
| `tx.py JSON` | Prints a transcript as `m:ss text`, in chunks of about 25 seconds. |
| `find.py JSON "phrase" ...` | Finds phrases in a transcript and prints each match's time and its sentence. |
| `picks.py OUT.jpg VIDEO@SECONDS ...` | Saves exact frames at the given times on one sheet. Use it to check a pick before you quote its timecode. |

Typical run:

```bash
python3 -I tools/footage/drive_walk.py <FOLDER_ID> work
bash tools/footage/drive_get.sh work/tree.tsv work/raw 4
mkdir -p work/sheets work/grid work/tx
python3 -I tools/footage/shots.py work/raw/clip.mp4 work/sheets clip
python3 -I tools/footage/grid.py work/raw/interview.mp4 work/grid/interview 6
bash tools/footage/transcribe.sh work/tx work/raw/*.mp4
python3 -I tools/footage/find.py work/tx/interview.json "flip-flops" "fired"
python3 -I tools/footage/picks.py work/check.jpg work/raw/interview.mp4@383 work/raw/clip.mp4@12.5
```
