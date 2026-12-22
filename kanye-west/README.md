# Kanye West edit

The 81.6 s voiceover "From rapping with his jaw wired shut…", 1920x1080. Its timeline is in Cut room; everything between the parts is still black.

| Part | Voiceover | Folder |
|---|---|---|
| Opening, "From rapping…" to "until 2022" | 0-10 s | `edit/` |
| The College Dropout, to "he came back bigger" | 21.98-30.11 s | `edit-dropout/` |
| "So he walked to Adidas and Yeezy went nuclear" | 31.70-34.80 s | `edit-yeezy/` |
| "The 350s, the 700s … was Yeezy" (the user's own clip) | 34.80-42.72 s | `edit-350s/` |

The rest of this page is the footage review the plan was made from.

| Path | What it is |
|---|---|
| `CATALOGUE.md` | Start here: the script, the clips for each line, what the folder lacks, then all 34 videos shot by shot |
| `picks.tsv` | The 54 picks as data: line, voiceover second, word, file, in, out, what, burn-ins |
| `boards/picks-1..3.jpg` | The same picks as pictures, line by line |
| `notes/vo-words.json` | The voiceover with a time for every word |
| `notes/tree.tsv` | Drive id and local name of every file, for downloading again |
| `tx/` | Transcripts of every video |
| `scripts/` | What was run: shot lists, transcripts, the photo check, the pick check |

The raw footage (6.4 GB) is not in the repo. To fetch it again:

```bash
bash tools/footage/drive_get.sh kanye-west/notes/tree.tsv kanye-src/raw 4
```

File 13 is 4K AV1 and needs a proxy before editing:

```bash
mkdir -p kanye-src/proxy && ffmpeg -fflags +discardcorrupt -c:v libaom-av1 -i kanye-src/raw/13_edit-i-guess-well-never-know.mp4 -map 0:v:0 -map 0:a:0 -vf scale=1920:-2 -c:v libx264 -crf 18 -c:a aac kanye-src/proxy/13_edit-i-guess-well-never-know.mp4
```
