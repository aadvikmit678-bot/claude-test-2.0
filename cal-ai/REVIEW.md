# Review: Seth Sternberg / Honor v1

## Creative calls
- **16:9, 1920x1080, 30 fps, 95 s.** The interview sources and the user's own Dimon reel are 16:9; the Not Another
  CEO reel they shared is 9:16. A 9:16 cut can be made from the same compositions.
- **The house style is the Dimon edit's**, read from its code rather than imitated: the same fonts, glow values,
  2-frame box flash on serif words, blur-in sans words, hero bloom, quote marks, exit order and footage grade.
  From the Not Another CEO reel: photo cards on paper (Meebo), the name card, the typed rules page with a
  highlighter, location cards with pins, and counters (100,000,000; 18 months; 85%).
- **Seth's four podcast lines are on camera**, with cutaways only where he names something: Google (I/O 2013),
  TechCrunch (the TechCrunch TV logo assembling), and a masked caregiver on "a personal care aide".
- **"k^lling" / "k^ll"** are spelled the way the script wrote them; the audio is untouched.
- **The closing quote is a type card** over Seth on stage, because its clip is not in the Drive folder.
- **Music** is "Origin" (Jakob Ahlbom) from the user's Epidemic Sound account, placed so its peak lands on "Honor".
  No SFX.

## What was measured, what was only looked at
- `npx hyperframes check`: ok, no errors. Warnings kept on purpose:
  - `line_unread` on the in-between values of the 100,000,000 / 18 / 85% counters (they are meant to roll);
  - `nested_media_start_basis_ambiguous` (every scene's `data-start` is scene-local, as intended);
  - composition size and track density on the generated captions file.
- Looked at in stills: every shot of the film, at about 60 moments, in `npx hyperframes snapshot` sheets.
- Audio levels: VO −17.1 LUFS, Seth's lines −19 LUFS before the +1.9 dB clip gain, music bed under them.
  Nobody has listened to the mix; it was measured, not heard.
- The render, `renders/seth-sternberg-v1.mp4` (not in git: the repo ignores `renders/`): 1920x1080, 30 fps,
  95.0 s, 78 MB, AAC stereo. Its mix measures −14.8 LUFS integrated, LRA 3.1 LU, sample peak −2.7 dBFS.
  29 frames pulled from the file match the preview snapshots (grade, captions, cards, counters, end card).
  It took 41 min on this machine's single software-GPU worker.

## Weakest moments and what I would change with more time
- 33.3–43.9 s, the rules page, holds one set piece for 10.6 s (the faces mosaic breaks it once). A second cutaway
  on "a hard problem" would help.
- The Andreessen pub clip is 640x360, so its three shots are soft.
- The COVID stills are crops from a vertical reel (1080 px wide, upscaled 1.78x).
- The end card would be stronger with Seth's own voice on the line.
