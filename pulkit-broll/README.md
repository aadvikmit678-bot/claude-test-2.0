# Pulkit Saini: B-roll text videos

Short vertical videos: Pulkit's own B-roll, one plain white line of text, an aesthetic grade, and no music
(trending audio goes on in the app when posting). The full workflow is in the
`pulkit-broll-text` skill (`.claude/skills/pulkit-broll-text/SKILL.md`). The short version:

```bash
cd pulkit-broll
python3 -I tools/make.py --slug 06-example --text "Line one\nline two." --clips deck-bridge-fog
cd videos/06-example && npx --yes hyperframes@0.10.15 check && npx --yes hyperframes@0.10.15 render --output renders/06-example.mp4
```

- `CATALOGUE.md`: all 62 usable moments from the Frame.io share, grouped by mood.
- `videos/`: one HyperFrames project per video (footage and renders are not committed).
- Footage is rebuilt from Frame.io with `tools/fetch_frameio.js` and `tools/prep.py` (see the skill).
