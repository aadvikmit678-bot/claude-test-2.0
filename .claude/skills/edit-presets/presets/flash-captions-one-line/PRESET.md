# flash-captions-one-line

Say "apply preset flash-captions-one-line". Bold Helvetica captions with italic serif accents, every phrase replacing the last on one baseline. Each word lands on a two-frame blur and glow flash; names cut straight in.

## Reference

- **Palmer Luckey reel (vertical)**: https://www.instagram.com/reel/DZnY8TWSZer/ (30 fps). Bold Helvetica-style sans, lowercase, centred, about 140 px, tight tracking, a faint RGB fringe; a phrase builds word by word and then resets.
- **Chalamet reel**: https://www.instagram.com/reel/DUn7EXmiHAH/ (30 fps). The same bold sans with italic serif accents and one big word in capitals; every word lands on a two-frame blur and glow flash.

## In our film

Max Verstappen opening v7: frames 0-183, lines 1 and 2.

The demo clip on the board is cut from max-verstappen/edit/renders/max-open-v7.mp4, 0-4.83 s.

## The numbers

| | |
|---|---|
| Sans | TeX Gyre Heros Bold (a free Helvetica), 120 px |
| Serif accent | Instrument Serif Italic, 150-190 px |
| Baseline | y 989 of 1920 |
| Flash | 6 px / 1.9x / 1.07, then 1.5 px / 1.25x / 1.02, then sharp |
| Big name | 236 px over 166 px, centred on x 540, hard cut |
| Capitals | 156 px with a soft dark shadow |

## How it is built

HTML text in compositions/open.html. A row's top is the baseline minus its tallest word's ascent (bold Helvetica 0.909 em, Instrument Serif italic 0.84 em), so mixed faces sit on one line. The flash is three sets a word: 6 px blur, 1.9x brightness, scale 1.07; then 1.5 px, 1.25x, 1.02; then sharp, with a faint glow left on.

## For next time

- Every caption of a line sits in one place: centred, on one baseline, each phrase replacing the last.
- Names cut straight in on their word, with no bounce and no animation.
- A two-word place name goes on screen together, not one word and then the pair.
- No fades. Fast flashes only.
- Words go black while the picture under them is white or negative.
- Check the baseline against the platform's safe zone before rendering.

## The user's notes that shaped it

- "Why is the text coming here and there? "For 7 years" is written at the center, then "nobody had one." ... "One" is written above, and "more" is written down when it comes next." Every caption on one baseline at y 989.
- "I want Max Verstappen to directly just come, outrightly cut, not come in any animation or something." "Max" and "Verstappen" hard cut on their words.
- "Why is "first Abu" written and then "Abu Dhabi collective" written? ... I want Abu Dhabi to be written together" ABU DHABI lands together on one line.
- "I don't want fade animation. I want that flash animation, fast." Every entrance is the two-frame flash.

## Inputs a new edit swaps

- The words and the frame each is spoken on
- Which word of each phrase takes the italic serif
- The baseline

## Files

- `max-verstappen/edit/compositions/open.html`
- `max-verstappen/edit/assets/fonts/TeXGyreHeros-Bold.otf`
- `max-verstappen/edit/notes/OPENING.md`
