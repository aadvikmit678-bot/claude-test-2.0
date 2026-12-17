# pal-word-rise

Say "apply preset pal-word-rise". Bold lowercase words stacked beside the speaker, each rising into place on its spoken word: half-seen, blurred and low on its first frame, then one smooth settle. The line used for "What is your favorite all-time song? Warren?".

## Reference

- **Palmer Luckey reel (Metro Media House)**: https://www.instagram.com/reel/DfNWN82R0wR/ at 0-8 s (24 fps). "We were competing against", "so it's us", "toe to toe with the big guys": each word on its onset, half-seen and blurred, then one exponential settle.

## In our film

Warren Buffett v3: the cold open and the song question.

The demo clip on the board is cut from the posted Warren Buffett film, 0-3.6 s.

## Frame by frame

| When | What happens |
|---|---|
| -1/24 s | Nothing |
| 0 | Opacity about 0.5, blur 7 px, 17 px low |
| then | One exponential settle with a 0.15 s time constant: u = .50 .35 .27 .21 .16 .13 .10 .07 .055 .04 .02 on the next frames |

## The numbers

| | |
|---|---|
| Face | TeX Gyre Heros Bold 125 px, letter-spacing -0.07 em, the block scaled 1.067 wide |
| Line pitch | 101 px |
| Ink | #E6E3E5 with text-shadow 0 0 18px rgba(255,255,255,0.14); on light shots #262123 |
| Tween | opacity 0 to 1, y 34 to 0, blur(14px) to 0, 0.75 s |
| Curve | PAL = x => { t = x*0.75; v = t < 1/24 ? 12*t : 1 - 0.5*exp(-(t - 1/24)/0.15); return min(1, v/0.995552) } |
| Place | right-aligned at about x 1685 of 1920, beside the speaker |

## How it is built

HTML text in buffett_v3a/compositions/captions.html (class .pal). One tween a word, starting a frame before its onset: opacity 0 to 1, y 34 px to 0, blur 14 px to 0 over 0.75 s on a custom curve that makes half the move in the first 1/24 s and then settles exponentially.

## For next time

- One style in a caption. Never three fonts in one line.
- One or two words a line, two to four lines a group, lowercase with the sentence's first word capitalised.
- Move the block off the speaker's face, shot by shot.
- On a light shot use the dark ink.
- A group change is a plain 0.18 s fade, ending on the next group's first word.

## The user's notes that shaped it

- "three different fonts in one single line" A caption of mixed styles is split where the style changes, each part shown alone in its place.

## Inputs a new edit swaps

- The words, their line breaks and their onset times
- Where the block sits in each shot

## Files

- `buffett_v3a/compositions/captions.html`
- `buffett/REFERENCES_v3.md`
- `buffett/tools/build_v3.py`
