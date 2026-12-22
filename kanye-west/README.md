# Kanye West edit

Footage review for the 81.6 s voiceover "From rapping with his jaw wired shut…". Nothing is built yet: this is the material for
the plan.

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
