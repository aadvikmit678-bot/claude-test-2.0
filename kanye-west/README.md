# Kanye West edit

A 7.67 s cold open and the voiceover "From rapping with his jaw wired shut…", 1920x1080, 91.4 s in all. Its timeline is in Cut room, and every moment of it has a picture.

The times below are in the recording as it came (`edit-yeezy/assets/audio/vo.mp3`, 81.63 s). `film/cut_vo.py` takes two pauses out of it, 0.33 s at 6.44 s (after "sneaker line") and 0.4 s at 53.14 s (after "drop him"), makes 3.1 s of room at 63.67 s for the user's concert shots, and writes the film's voice, `film/vo-v4.flac`, 83.9 s. On the timeline the voice starts at 7.533 s (`vo.at`), so that "From" lands on the cut.

| Part | Voiceover | Folder |
|---|---|---|
| Cold open on the beat: his lines with a reel's cuts on the drums between them (version C, the one in the film) | before it, 7.67 s | `edit-cold-open-beat/` |
| Cold open, his speech alone: "Everybody want to know what I would do if I didn't win … I guess we'll never know" (version A, under C) | before it, 5.13 s | `edit-cold-open/` |
| The same as a montage with footage from the Drive (version B, switched off) | the same | `edit-cold-open-montage/` |
| "From rapping with his jaw wired shut": one photo on black (over the studio scene of `edit/`) | 0.13-2.07 s | `edit-rapping/` |
| "From rapping…" to "who want his beats, not him" (the user's own clip, on a layer above the next one) | 0-21.07 s | `edit-v6/` |
| Opening, "From rapping…" to "until 2022" | 0-10 s | `edit/` |
| "So he calls the album" | 21.00-21.98 s | `edit-fill/album/` |
| The College Dropout, to "he came back bigger" | 21.98-30.11 s | `edit-dropout/` |
| "Nike said no to royalties" | 30.11-31.70 s | `edit-nike/` |
| "So he walked to Adidas and Yeezy went nuclear" | 31.70-34.80 s | `edit-yeezy/` |
| "The 350s, the 700s … was Yeezy" (the user's own clip) | 34.80-42.72 s | `edit-350s/` |
| "At that point … Kanye himself" (the user's own clip) | 42.40-47.43 s | `edit-cancel/` |
| "And he does … No brand wants its logo anywhere near him" | 47.33-63.87 s | `edit-gone/` |
| "If you're a Kanye West fan …", the user's concert shots | between the two, 3.1 s | `edit-fan/` |
| "But while the whole world … when he doesn't win" (the user's own clip) | 63.75-80.42 s | `edit-comeback/` |
| "I guess now we know" | 80.42-81.63 s | `edit-fill/know/` |

`film/assemble.py` joins all of it, exactly as the board plays it, into three files with the same picture: voices and effects, no sound at all, and (with `--music`) the user's music under it.

**The music** is the user's own, and not in this repo, which is public: "Black Skinhead (Instrumental)" as their file, the rest only in their mix, a WhatsApp video of film v5. `film/music.py` lays both under the current cut (`film/music-v3.flac`): the song comes from the clean file, on the drums the opening is cut to and at their level under the voice; from the second riser on their mix takes over, with the film's own sound subtracted. What has to stay on its word there: the drop on "From", the riser into "And every time", the bass hit under "near him", the quote over the concert shots with silence under "you're a fan of yourself", the last track from "But".

`film/compare.py` holds a finished film against the clips the board plays, block by block. Run it on every film.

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
