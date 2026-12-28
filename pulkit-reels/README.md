# Pulkit reels

Instagram reels remade on Pulkit's own B-roll: same cuts, same music, same lettering, vertical 1080x1920. One folder
per reel, one shared builder.

| Folder | After | Length |
|---|---|---|
| `5-rules` | https://www.instagram.com/reel/DgWZnJLxoUj/ "5 rules I run my agency by" | 7.4 s, 6 shots |

## A new reel
1. Watch the reference with the `watch-video` skill. Note the cut frames, whether shots move, the title, and each
   shot's brightness and warmth.
2. Static title: `python3 tools/lift_title.py ref.mp4 <cuts> <box> <reel>/title.svg "words"` traces the reel's own lettering.
3. Pick a B-roll per shot by what happens in it and by its natural light (`../pulkit-broll/catalog/`), fetch missing
   originals with `../pulkit-broll/tools/share_get.cjs`, and judge them with `python3 tools/sheet.py`.
4. Write `<reel>/plan.json` (the keys are explained at the top of `tools/build_reel.py`) and run
   `python3 tools/build_reel.py <reel>`.
5. `python3 tools/verify_reel.py <reel>` checks the cuts, the length and the music against the reference.

Clips, music and renders are not in git; they are rebuilt from the originals and the reference link.

## House rules
- Subject well inside the frame: head clear of the top, never cut or sitting low.
- Title off faces. No looking at the lens, no fixing hair or headphones.
- Light comes from choosing the right clip. At most a small exposure, contrast or warmth change; no filter looks,
  no vignette, no outlines or shadows, no grain unless the reference has it.
- A shot appears once per reel. No money shots.
- Other people's faces and names on screens are softened.
- Every version gets a new file name.
