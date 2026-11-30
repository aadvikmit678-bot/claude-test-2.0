# Ashton Kutcher, 16:9 (HyperFrames)

The whole voiceover, from "This Hollywood actor just turned a $435 million bet on Anthropic…" to "…long before the
money showed up.": 1920×1080, 30 fps, 2386 frames (79.5 s), Raw Canvas colours (near-black `#080808`, mint `#C9F9B8`,
white).

v6 follows the user's notes on v5 and adds the rest of the script (42–79.5 s).

- **Type** is reel DfMw6OWiKAF's, measured frame by frame. A word arrives 42% seen and 0.3 em right of its place, then
  steps to 80% and 0.08 em, then sits. The steps fall 2 and 5 frames after its spoken frame, because the reel runs at
  about 12 fps. The line then drifts left a little, also in steps. Inter Display, upright, tight tracking. Every word
  of the script is on screen on its frame.
- **Difference moments** come from the reel. Negative patches go over part of a line, so the words turn black inside
  them. A big word sits in difference blend over pictures that change behind it ("THEN something BREAKS" became
  "By 2016", "In 2010" and "Then comes 2023").
- **Footage and photos run at the full 30 fps** (the user's call, v6.1: the low frame rate made the pictures feel
  stuck). Only the words step in on the reel's ~12 fps clock; photo push-ins, logo drifts, the rival tiles, the
  starburst and the LED shimmer all move smoothly.
- **Cuts** are uneven, after the Attention Compound reel: 5–40 frames a shot, with one- and two-frame flashes and
  negatives. There are no black holds; the voice's pauses keep moving.
- **Photos** are animated as the reel animates its Creation of Adam. Each is pushed in in steps, cut to black-and-white
  blobs, then turned to LED dots that twinkle. This is used for Dario Amodei, the A-Grade stage and young Ashton.
  Claude's starburst is drawn in dots for "Anthropic".
- **Texture:** a fine CRT/LCD grid and a faint halftone lie over the film in overlay mode at low opacity (not over the
  user's video).

| Frames | Line | How |
|---|---|---|
| 0–48 | "This Hollywood actor just turned" | Interview stills every 3–4 frames under the tracking boxes, negatives, then three of his films; both lines on screen |
| 48–117 | "a $435 million" | The black page with the dotted $100 cards, "$435" typed in difference type (kept, as the user asked) |
| 117–155 | "bet on Anthropic" | The Anthropic IPO video: the podium, the whole stage with the ANTHROPIC wordmark (letterboxed), then the logo on the white page |
| 155–246 | "into $7.5 billion dollars" | Black-and-white cinema, then flipping money cut unevenly with negatives, carried through the voice's pause |
| 246–306 | "His name is Ashton Kutcher" | Six interviews, cut 13/6/10/15/5/11 frames |
| 306–358 | "You might know him as Michael Kelso" | That '70s Show: the typed line with its mint box, then Kelso |
| 358–432 | "the dim-witted guy from That '70s Show" | Kelso on video, a negative at each cut, the gang, the title card |
| 432–533 | "But in real life, he's one of the smartest investors in tech" | One continuous run of six interview takes (14–33 frames) with flashes, the line staying |
| 533–774 | "he's been so early … Skype, Spotify, Uber, Airbnb" | MG1 (Remotion). The card closes in, then one smooth pull-back into the polaroid wall (no hold, no tilt). More blur on the swoops, more grain |
| 774–948 | "By 2016, he'd turned $30 million into over $250 million" | One Disrupt take under the year in difference blend; three interviews under "$30 million"; a money burst while the count climbs in 12 fps steps, landing on a WIRED take |
| 948–1028 | "So how does a Hollywood guy end up here?" | Red carpets; "end up here?" in black on the light Disrupt wall, clear of his face, with a negative flash |
| 1028–1168 | "In 2010, he started A-Grade Investments with Madonna's manager, Guy Oseary," | "2010" in difference blend over shots changing every 2–4 frames; the A-Grade photo to LED dots; the logo on the white page; *Truth or Dare*; Guy Oseary |
| 1168–1244 | "and backed the ideas everyone else called stupid" | MG2 (Remotion) |
| 1244–1596 | "But he wasn't just bringing money … websites would literally crash." | The user's own video (`ashton_distribution_v2`), untouched, muted. Its sound is the voice: frame 0 = voice 41.450 s (cross-correlation 1.000) |
| 1596–1658 | "Then comes 2023." | "THEN COMES" over "2023" in difference blend, over two takes of the 2023 CNBC interview on his AI fund (wide, then Ashton) |
| 1658–1791 | "Ashton sits down with Dario Amodei in Beverly Hills to invest in Anthropic." | The Disrupt stage, everyone seated; Dario's photo to LED dots; the Beverly Hills signs; Claude's starburst in dots bursting on "Anthropic" with the wordmark |
| 1791–1832 | "But there's one problem." | Typed on the black page with the mint box (the reel's "No warning!") |
| 1832–1911 | "His fund is already in OpenAI." | Ashton in the CNBC interview under "His fund"; Sound Ventures' "(((SOUND)))" opening out from its centre under "is already"; OpenAI's mark on the white page drifting left |
| 1911–2025 | "So he asks Sam Altman for permission to back his biggest rival." | CNBC; OpenAI's mark in LED dots beside "Sam Altman"; Prime Quadrant with the white box on "permission"; the two companies' tiles sliding in to face each other |
| 2025–2070 | "And Sam says yes." | Prime Quadrant, then "yes." huge with the reel's white box flash |
| 2070–2195 | "Today, that stake is worth $7.5 billion." | The IPO stage; then new B-roll (a money counter flicking through bills, the WALL ST sign, the tickers) under "$7.5 billion" typed as at the start |
| 2195–2251 | "So call him lucky if you want." | Kelso again, then CONAN under "lucky" |
| 2251–2386 | "But he was betting on the impossible long before the money showed up." | Disrupt 2011; young Ashton to LED dots under "impossible"; Disrupt, WIRED and the money under the last line, which holds on black |

No footage of Sam Altman or the 2009 Twitter race could be fetched here: YouTube refuses this machine and
Wikimedia rate-limits it. The user's distribution video covers the Twitter part; Sam Altman is shown through OpenAI's
mark and type.

## Files

- `renders/ashton_16x9_v6.mp4`: the full film (not in git).
- `index.html`: the root, the scene hosts, the texture host and the voice, written by `tools/build.py`.
- `compositions/`: one scene per file, written by `tools/build.py`. `c_mg1` and `c_mg2` play the motion graphics,
  `c_dist` the user's video, `c_tex` the texture.
- `tools/build.py`: the type system (`Comp.words`: the reel's stepped entrance and drift), negatives, flashes, typed
  lines, `bake()` (a run of two or more cuts is joined into one clip, `assets/clips/run_*.mp4`, re-joined whenever a
  source clip changes, so the page loads 41 videos instead of 121, which crashed the browser's media stack), the
  grades (`media-treatment`).
- `tools/scenes_v6a.py` (0–17.77 s), `tools/scenes_v6b.py` (25.8–38.93 s), `tools/scenes_v6c.py` (53.2–79.5 s): the
  cut lists, words and devices, scene by scene.
- `tools/prep.py`: every clip and still, at 30 fps. v6 steps: `v6audio` (the whole voice), `v6clips` (the new cuts),
  `v6stills` (the LED-dot and blob versions of the photos, the Beverly Hills signs, the logos, Sound Ventures'
  wordmark), `v6texture` (the CRT/LCD/halftone plate). Run as
  `python3 -I tools/prep.py <scratch dir> <step>...`.
- The motion graphics' source: `ashton-insider/remotion/src/mg16/` (`MG1.tsx`, `MG2.tsx`, `common16.ts`).

## Preview, check, render

```bash
npx hyperframes preview --background
```

```bash
npx hyperframes check --json --timeout 120s
```

```bash
npx hyperframes render --quality delivery -o renders/ashton_16x9_v6.mp4
```

MG1 renders with real motion blur. Each moving frame is rendered many times across its interval and averaged (a
1.8-frame shutter on the swoops), by `scripts/render16.mjs` and `tools/accumulate.py` in `ashton-insider`.

```bash
cd ../ashton-insider/remotion && node scripts/render16.mjs MG1 /tmp/mg1f
```

```bash
ffmpeg -framerate 30 -i /tmp/mg1f/f%04d.jpg -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p -movflags +faststart ../../ashton-16x9/assets/clips/mg1.mp4
```

In this cloud session the CLI runs as `node /root/.claude/skills/hyperframes/scripts/plugin-cli.mjs` with
`HYPERFRAMES_BROWSER_PATH` unset.

## Notes

- **Words** appear on their spoken frame, force-aligned to the voice (wav2vec2 + torchaudio `forced_align`); the table
  is `T` in `tools/build.py`.
- **Type:** Inter Display, upright only, 104 px or more on screen; white with a faint white glow over footage, black
  where it sits on a light picture (the IPO sky, the Disrupt wall, the CNBC graphic), never a black shadow.
- **The voice** is untouched: the user's distribution video keeps its natural pauses, so the rest does too, and the
  pictures keep moving through every pause.
- **Not in git:** the source footage (the user's Drive videos, the Anthropic IPO clip, YouTube interviews, the
  documentary with That '70s Show, *A Lot Like Love*). The project ships the cut clips in `assets/`.
