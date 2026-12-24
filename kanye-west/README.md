# Kanye West edit

1920x1080, 30 fps, 85.17 s (film v13). It opens on "This is the most hated man in the music industry". Its timeline is in Cut room, and every moment of it has a picture.

There are two recordings: the new first lines (`edit-hated/assets/audio/vo-new.mp3`, 12.12 s) and the first one (`edit-yeezy/assets/audio/vo.mp3`, 81.63 s), whose own times are in the table. `film/cut_vo5.py` joins them into the film's voice, `film/vo-v5.flac`: the new lines at the first recording's level and tone, then "until 2022, when he lost all of it", then everything from "Back in 2002" on with the 0.4 s pause after "drop him" (53.14 s) out and 3.1 s of room at 63.67 s for the user's concert shots. "From rapping … Kanye West had it all" and "to the only man who could ever beat him" are cut. Up to v12 the voice was `film/vo-v4.flac` (`film/cut_vo.py`).

| Part | Voiceover | Folder |
|---|---|---|
| "This is the most hated man … stadiums packed worldwide" | the new recording, 0-11.99 s | `edit-hated/` |
| "until 2022, when he lost all of it" (the user's own clip) | 8.62-11.26 s | `edit-v6/` |
| "Back in 2002, this college dropout walks into Roc-A-Fella" | 13.70-17.17 s | `edit-2002/` |
| "in a pink polo … not him" | 17.17-20.97 s | `edit-polo/` |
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

Not in the film any more, but kept: the cold opens (`edit-cold-open-beat/`, `edit-cold-open/`, `edit-cold-open-montage/`), the first opening, "From rapping…" to "until 2022" (`edit/`), and the rest of the user's own clip of those lines (`edit-v6/`).

`film/assemble.py` joins all of it, exactly as the board plays it, into three files with the same picture: voices and effects, no sound at all, and (with `--music`) the user's music under it.

**The music** is the user's own, and not in this repo, which is public: "Black Skinhead (Instrumental)" as their file, the rest only in their mix, a WhatsApp video of film v5. `film/music.py` lays both under the cut of v10 to v12 (`film/music-v3.flac`; it has not been fitted to v13, which was asked for without music): the song comes from the clean file, on the drums the opening is cut to and at their level under the voice; from the second riser on their mix takes over, with the film's own sound subtracted. What has to stay on its word there: the drop on "From", the riser into "And every time", the bass hit under "near him", the quote over the concert shots with silence under "you're a fan of yourself", the last track from "But".

`film/compare.py` holds a finished film against the clips the board plays, block by block. Run it on every film.

**The master prompt** (`master-prompt/MASTER-PROMPT.md`) carries this film's level over to another video: what changed between the first and the last version, every effect with its numbers, where words stand and how they move (never which font or colour), pace, sound and checks. It belongs to a folder, `edit-pack`, that also holds the backgrounds, pictures, clips and sounds, a strip of frames per effect, and `kit/`, the effects as code. The pack itself is not in this repo, which is public. With the footage in place, `bash kanye-west/master-prompt/tools/pack.sh` builds it again, and two zips of it.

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
