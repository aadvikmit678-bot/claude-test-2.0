# Warren Buffett (16:9, 60 fps, 138.5 s)

This is a HyperFrames project. A short film on Warren Buffett, made from video footage only (no photographs):
- a cold open of his own answers to students;
- the voiceover (the greatest investor of all time, the $20 flip phone, Berkshire, the house he bought in 1958, the 99% pledge, his last letter);
- his favourite-song answer;
- My Way to the end card, "1930 – 2026".

There are two versions of the film. They share the same pictures, sound and counters.

| Version | Folder | Type |
|---|---|---|
| 1 | `buffett/` | Uses the type of the Metro Media cut and the edit references. Over his own clips: bold Helvetica caps (TeX Gyre Heros Bold) that build word by word. Over the voiceover: Instrument Serif with a white glow. |
| 2 | `buffett_v2/` | Uses the type of the two Version Zero reels (the Ralph Lauren / Virgil Abloh reel and the Rick Rubin reel). One to three words at a time, centred, with Helvetica, Times, bold italic and typed-in money mixed in each line. His clips keep version 1's caps, and the counters ($150 billion, $600 million, 99%) are the same in both versions. |

In this repository `buffett_v2/assets` is a link to `buffett/assets`, so both versions read the same baked backgrounds, mix and fonts. A packed copy of either version holds the files themselves and opens on its own.

## Rebuild

The sources are downloaded into a scratch folder, `<scratch>/wb`, which is not in git:
- `src/` and `doc/`: the interview clips and the documentary segments;
- `music/`;
- `vo/`: the voiceover;
- `sep/`: Demucs stems.

The scripts need numpy, pillow, opencv-python-headless and fontTools. `tools/align.py` also needs torch and torchaudio.

```
python3 tools/align.py <scratch>/wb                  # word times of every spoken piece -> tools/words/*.json
python3 -I tools/prep.py <scratch>/wb --audio --jobs 3   # 14 backgrounds (assets/bg, 60 fps) and the mix (assets/audio)
python3 tools/build.py                               # version 1: index.html, compositions/{titles,captions,grain}.html
python3 tools/build_v2.py                            # version 2: ../buffett_v2/index.html and its compositions
```

`build_v2.py` reads the baked backgrounds, because it chooses white or dark type for each shot from the picture under the words. Run it after `prep.py`.

## Preview and render

```
npx --yes hyperframes@0.10.0 preview
npx --yes hyperframes@0.10.0 render --fps 60 --quality delivery --crf 14 -o renders/buffett_v1_60fps.mp4
```

Run the same commands in `buffett_v2/` for version 2.

On this machine the film is rendered in parts (`--start` / `--end`), which are then joined and muxed with `assets/audio/mix.wav`. Parts are needed because of disk space.

## Files

- `tools/edl.py`: the edit list. It has every shot (source, in-point, crop, push, speed, devices), the scenes, the counters and the clock landmarks.
- `tools/prep.py`: bakes the pictures (frame blending for 24/25/29.97 fps sources, the look, the devices) and the sound.
- `tools/build.py`: version 1's type.
- `tools/build_v2.py`: version 2's type. It reuses version 1's caps over his clips.
- `tools/align.py`: forced alignment of each spoken word (wav2vec2, about 20 ms).
- `SPEC.md`: the numbers.

## Sources and credits

- **Yahoo Finance:** the favourite-song answer ("What is your favorite all-time song?" "It's undoubtedly, it's My Way."). Source: https://finance.yahoo.com/news/warren-buffett-wallet-american-express-card-400-cash-131943350.html
- **Fortune:** Buffett and My Way. Source: https://fortune.com/2014/05/06/warren-buffett-sings-my-way-his-way/
- **The user's Google Drive:**
  - documentary segments and interviews, including Becoming Warren Buffett (HBO), CBS, CNBC, Bloomberg, the Berkshire meetings and the student Q&As (channel bugs, credits and burned-in subtitles are cropped or cleaned off);
  - the paper and dust textures, resized to 1080p in `assets/tex/`;
  - the music: Leanin (Slowed) and My Way;
  - the voiceover.
- **Fonts:**
  - TeX Gyre Heros and TeX Gyre Termes (GUST Font License, `assets/fonts/TeXGyre-LICENSE-GUST.txt`);
  - Instrument Serif (SIL Open Font License).

The backgrounds, the mix, the stills, the textures and the renders are derived files and are not in git. `tools/prep.py` rebuilds them from the sources.
