# Ashton Kutcher, 16:9 (HyperFrames)

The voiceover from "This Hollywood actor just turned a $435 million bet on Anthropic…" to "…backed the ideas
everyone else called stupid": 1920×1080, 30 fps, 1260 frames (42.0 s), Raw Canvas colours (near-black `#080808`,
mint `#C9F9B8`, white).

| Frames | Line | How |
|---|---|---|
| 0–533 | "This Hollywood actor … smartest investors in tech" | Reel DfMw6OWiKAF's opening, beat for beat, on Ashton's footage (see SHOTLIST.md) |
| 533–774 | "He's been so early … Skype, Spotify, Uber, Airbnb" | The earlier Remotion edit re-laid for 16:9: CNBC card and whip, the trading floor, the polaroid wall (`assets/js/wall.js`). The company names have no full stops |
| 774–950 | "By 2016, he'd turned $30 million into over $250 million" | The year typed on black, Ashton at Disrupt, a counter that rides a rising line |
| 950–1028 | "So how does a Hollywood guy end up here?" | A red carpet, then the Disrupt stage with "here?" |
| 1028–1168 | "In 2010, he started A-Grade Investments with Madonna's manager, Guy Oseary," | The reel's "Days later" page, Ashton and Oseary on the A-Grade stage, the A-Grade logo on white, Madonna (*Truth or Dare*), Guy Oseary |
| 1168–1260 | "and backed the ideas everyone else called stupid" | After reel DQu2ju9AXoN: pitch decks on grey, logos every two frames, stacked "are you sure?" dialogs, "stupid." in Instrument Serif Italic |

## Files

- `index.html`: the root, the scene hosts and the voice, written by `tools/build.py`.
- `compositions/`: one scene per file, written by `tools/build.py`.
- `tools/prep.py`: makes every clip and still from the sources. Run it as `python3 -I tools/prep.py <scratch dir> <step>...`.
  - `v2stills`, `v2clips`, `v2overlays`, `v2dots`: the opening.
  - `v3stills`, `v3clips`, `v3audio`: 25.8–42 s.
  - The steps before them made the wall, the card and the fonts.
- `tools/build.py`: the scene helpers (`Comp`: clips, words with the reel's three-frame fade-in, difference-blend type, flash boxes, typed lines, the wiggle). It also writes the K–M scenes and applies the grades (`media-treatment`).
- `tools/scenes_open.py`: the opening, A–J.
- `tools/scenes_next.py`: the new section, N1–N4.

## Preview, check, render

```bash
npx hyperframes preview --background
```

```bash
npx hyperframes check --json
```

```bash
npx hyperframes render --quality delivery -o renders/ashton_16x9_v4.mp4
```

In this cloud session the CLI runs as `node /root/.claude/skills/hyperframes/scripts/plugin-cli.mjs` with
`HYPERFRAMES_BROWSER_PATH` unset.

## Notes

- **Words** appear on their spoken frame and fade in over three frames (0.38, 0.72, 1), as in the reel. Word
  times are force-aligned to the voice; the voice is the original ElevenLabs file, and its first 25.8 s match the
  earlier edit sample for sample.
- **Difference type:** white type in `mix-blend-mode: difference`. It is light over dark footage and black where it
  crosses the white card, which is how the reel's word turns teal on its red page and black on its card.
- **Wiggle:** only on still frames (`Comp.wig`). See the `wiggle` preset in `.claude/skills/edit-presets`.
- **Grades** go through `hyperframes media-treatment`, by class: `pop`, `bw`, `bwd`, `bwn`, `teal`, `fade`.
- **Overlays** are the user's Drive overlays (light leak, film burn, tracking boxes, HUD lines), screen-blended
  at 0.2–0.5.
- **Not in git:** the source footage. It is the user's Drive videos, the Anthropic IPO clip, YouTube interviews
  (CNBC, ET, CONAN, the Disrupt compilation) and *A Lot Like Love*. The project ships the cut clips in `assets/`.
