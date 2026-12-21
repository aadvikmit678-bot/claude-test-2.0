# Pulkit Saini: B-roll text videos

Text in, video out: Pulkit's own B-roll (one clip, two clips or a montage) with plain white Helvetica-style text,
one consistent grade, 1080x1920, no sound (music goes on in Instagram). Claude's instructions are in
`.claude/skills/pulkit-broll/SKILL.md`.

```bash
python3 -I tools/make.py "the clients that complain the most // are the ones you should fire"
python3 -I tools/make.py "start a creative agency in your 20s | not because it's easy" --layout two
python3 -I tools/make.py "line one | line two | line three" --layout montage --clips japan-oldtown-walk,ferry-rail,desk-arrive
```

| Path | What |
|---|---|
| `catalogue/CATALOGUE.md` | The 49 usable moments (selects), what is in each, ratings, and the files left out |
| `catalogue/selects.json` | The same as data: source, in, out, rating, tags, frame rate, brightness behind the text |
| `catalogue/sources.json` | The 62 source files and their Frame.io ids |
| `catalogue/grades.json` | The looks (media-treatment payloads); `moody-editorial` is the default |
| `catalogue/usage.json`, `made.json` | Which selects each video used, so later videos pick fresh footage |
| `tools/fetch.cjs` | Downloads the sources from the Frame.io share |
| `tools/prep_selects.py` | Cuts the selects into `assets/selects/` (1080x1920, standard colour, no sound) |
| `tools/make.py` | Makes one video from text |
| `videos/` | The composition of every video made, to re-render with `--rerender <slug>` |

New session, empty `assets/selects/`: `node tools/fetch.cjs work/sources` then `python3 -I tools/prep_selects.py work/sources`.

## Measuring new selects

After adding selects and cutting them, measure frame rate and the brightness behind the text (the generator uses both):

```bash
python3 -I tools/measure.py
```
