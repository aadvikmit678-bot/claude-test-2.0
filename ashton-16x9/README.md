# Ashton Kutcher, 16:9 (HyperFrames)

The voiceover from "This Hollywood actor just turned a $435 million bet on Anthropic…" to "…backed the ideas
everyone else called stupid": 1920×1080, 30 fps, 1260 frames (42.0 s), Raw Canvas colours (near-black `#080808`,
mint `#C9F9B8`, white).

v5 follows the user's notes on v4. The rule throughout, from reel DfMw6OWiKAF: a line of type stays while the pictures
under it keep changing. There are several pictures or several videos under every line, never one still with a zoom.
Cuts are hard, with one-frame negatives; there are no zooms or bouncing type, and no wiggle. Type is Inter Display,
upright, at least 100 px, white with a soft white glow over footage.

| Frames | Line | How |
|---|---|---|
| 0–48 | "This Hollywood actor just turned" | Interview stills every 3–4 frames under the user's tracking-box overlay; a clean Prime Quadrant close-up; "Hollywood actor" over three of his films |
| 48–128 | "a $435 million bet on" | The reel's black page with the dotted cards, "$435" typed; Sound Ventures' AI fund on CNBC (OpenAI, Anthropic, Stability) under "BET ON" |
| 128–151 | "Anthropic" | The logo on the off-white page |
| 151–246 | "into $7.5 billion dollars" | Black-and-white Nasdaq listing, *A Lot Like Love*, the *Jobs* premiere, then flipping money with negative flashes under the figure |
| 246–306 | "his name is Ashton Kutcher" | Six clean interviews: The Tonight Show, CNBC, Prime Quadrant, ET, CONAN |
| 306–358 | "you might know him as Michael Kelso" | That '70s Show on video: the credits and the gang under the typing, then Kelso close up, with Fez, at the diner |
| 358–432 | "the dim-witted guy from That '70s Show" | A Kelso montage (four pictures, a negative at each cut), the basement gang, then the show's own title card on "Show" |
| 432–460 | "but in real life" | "BUT IN" on black, then photos of him with founders and investors |
| 460–533 | "he's one of the smartest investors in tech" | CONAN, then seven interviews eight frames apart under the line |
| 533–774 | "he's been so early … Skype, Spotify, Uber, Airbnb" | Remotion motion graphic MG1 (after reel DAUZEZkvW5R): the full-frame CNBC interview closes into a rounded card; the card whips back into a wall of 30 polaroids that fly in; "it almost feels like insider trading"; the camera swoops onto each company as it is named |
| 774–950 | "By 2016, he'd turned $30 million into over $250 million" | "2016" typed over stage photos; five interviews under "$30 million"; a counter climbing over his stages on a rising mint line |
| 950–1028 | "So how does a Hollywood guy end up here?" | Four red carpets, then two tech stages under "end up here?" |
| 1028–1168 | "In 2010, he started A-Grade Investments with Madonna's manager, Guy Oseary," | The "In 2010" page; three photos of Ashton and Oseary on the A-Grade stage; the A-Grade logo; Madonna (*Truth or Dare*); Guy Oseary |
| 1168–1260 | "and backed the ideas everyone else called stupid" | Remotion motion graphic MG2: the six companies' logos fly in on curves, orbit the words and burst on "stupid" |

## Files

- `index.html`: the root, the scene hosts and the voice, written by `tools/build.py`.
- `compositions/`: one scene per file, written by `tools/build.py`. `c_mg1` and `c_mg2` play the motion graphics as clips.
- `tools/prep.py`: makes every clip and still from the sources. Run it as `python3 -I tools/prep.py <scratch dir> <step>...`.
  - `v5clips`, `v5stills`: v5's footage and photo montages.
  - `v5mg`: the motion graphics' media (polaroid photos, brand cards, logos, paper, grain, the CNBC clip), written to
    `ashton-insider/remotion/public/mg16`.
  - The earlier steps made the rest.
- `tools/build.py`: the scene helpers (`Comp`: clips, words with the reel's three-frame fade-in, flash boxes, typed lines,
  negatives) and the grades (`media-treatment`).
- `tools/scenes_open.py`: 0–17.77 s. `tools/scenes_next.py`: 25.8–42 s.
- The motion graphics' source: `ashton-insider/remotion/src/mg16/` (`MG1.tsx`, `MG2.tsx`, `common16.ts`).

## Preview, check, render

```bash
npx hyperframes preview --background
```

```bash
npx hyperframes check --json
```

```bash
npx hyperframes render --quality delivery -o renders/ashton_16x9_v5.mp4
```

The motion graphics render with real motion blur: each moving frame is rendered many times across its interval and
averaged (`scripts/render16.mjs` and `tools/accumulate.py` in `ashton-insider`).

```bash
cd ../ashton-insider/remotion && node scripts/render16.mjs MG1 /tmp/mg1f
```

```bash
ffmpeg -framerate 30 -i /tmp/mg1f/f%04d.jpg -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p -movflags +faststart ../../ashton-16x9/assets/clips/mg1.mp4
```

In this cloud session the CLI runs as `node /root/.claude/skills/hyperframes/scripts/plugin-cli.mjs` with
`HYPERFRAMES_BROWSER_PATH` unset.

## Notes

- **Words** appear on their spoken frame and fade in over three frames (0.38, 0.72, 1), as in the reel. Word times are
  force-aligned to the voice.
- **Type:** Inter Display, upright only, 100 px or more, tracking −0.015 to −0.035 em so no double letters touch.
  White over footage has a soft white glow; a light shade under the lines keeps it readable on bright shots.
- **Difference type** is kept only on the black page with the white card, where the reel uses it.
- **Grades** go through `hyperframes media-treatment`: `pop` on the opening stills, black-and-white on the cinema and
  the money. Interviews and That '70s Show are in natural colour.
- **Overlays:** the user's tracking boxes and light leak at 0.2–0.35.
- **Not in git:** the source footage (the user's Drive videos, the Anthropic IPO clip, YouTube interviews, the
  documentary with That '70s Show, *A Lot Like Love*). The project ships the cut clips in `assets/`.
