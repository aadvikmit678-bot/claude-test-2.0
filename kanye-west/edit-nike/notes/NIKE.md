# "Nike said no to royalties"
48 frames, 1.6 s, 1920x1080, 30 fps, voiceover 30.1133-31.70 s, then a hard cut into "so he walked to Adidas". On the timeline it is `clips/nike` at 43.313 s. Now v3.

**What the user asked for** (23 Dec 2026)
- About v1: not "exactly like the next part", "simple Kanye West 2-3 clips and then caption typography on top of it", and no red Nike animation. v1 had copied the Adidas and Yeezy part. It is in git (commit 96cac70) and in the clip's version menu on the board.
- About v2: "I odnt want this black shadow on text". v2 darkened the picture softly behind the letters. v3 has nothing behind them; the shots are chosen and cropped so that the words fall on dark picture.

| Frames | Picture | From | Why this one |
|---|---|---|---|
| 0-12 "Nike" | He leans into the mic | `12_nike-issues-adidas-deal.mp4` 2:56.47 (Hot 97, 2015) | He is telling this very story: "Nike told me, we can't give you a royalty" |
| 13-22 "said no" | He pulls a face | `04_how-kanye-built-yeezy.mp4` 5:14.80 (BBC Radio 1) | His complaint about the Nike deal. v2 had Sway here; his white shirt needed the shadow |
| 23-47 "to royalties" | Alone on the Yeezus stage | `06_kanye-and-fashion-doc.mp4` 27:18.30 | The tour where he ranted about Nike every night |

- The crops keep out every channel mark (Hot 97, CNBC Make It, BBC).
- **Caption:** thin Helvetica, "no" in the heavy serif, one line centred on baseline 966 that never changes place; each word fades in over three frames on its spoken word.
- **Look:** dot mesh, colour fringe and grain from `edit-cold-open/scripts/look.py`.
- **Sound:** only a soft shutter on the two cuts.

```bash
python3 scripts/build_nike.py FOOTAGE_DIR WORK OUT && python3 scripts/sound_nike.py EARSHOT_DIR
```
