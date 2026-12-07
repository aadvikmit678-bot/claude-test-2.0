# Warren Buffett (16:9, 60 fps; versions 1 and 2: 138.5 s, version 3: A 107.35 s, B 113.45 s; the montage: 70.1 s)

This is a HyperFrames project. A short film on Warren Buffett, made from video footage only (no photographs):
- a cold open of his own answers to students;
- the voiceover (the greatest investor of all time, the $20 flip phone, Berkshire, the house he bought in 1958, the 99% pledge, his last letter);
- his favourite-song answer;
- My Way to the end card, "1930 – 2026".

There are four versions of the film. Versions 1 and 2 share the same pictures, sound and counters. Version 3 is the
re-edit from the Frame.io notes (all 26), in two cuts that share every picture and differ only in the music and in
where the song question and "I did it my way" sit.

| Version | Folder | Type |
|---|---|---|
| 1 | `buffett/` | Uses the type of the Metro Media cut and the edit references. Over his own clips: bold Helvetica caps (TeX Gyre Heros Bold) that build word by word. Over the voiceover: Instrument Serif with a white glow. |
| 2 | `buffett_v2/` | Uses the type of the two Version Zero reels (the Ralph Lauren / Virgil Abloh reel and the Rick Rubin reel). One to three words at a time, centred, with Helvetica, Times, bold italic and typed-in money mixed in each line. His clips keep version 1's caps, and the counters ($150 billion, $600 million, 99%) are the same in both versions. |
| 3A | `buffett_v3a/` | The notes' edit, third round (the user's 18 Frame.io notes on its second render and two later requests). The cold open starts on Buffett and Munger at the 2022 meeting, Buffett saying "The best thing you can do". The user's own clip carries "Warren Buffett was the greatest investor of all time … a man worth around $150 billion" (in place of the mosaic). The job clip's "The world is a great movie" is a centred white title with the Dario reel's white glow over five flash clips. No music until "world" of the job clip, where My Way's bridge drops in, 3 dB lower, and runs through the Charlie calls; the song question and "I did it my way" are back before "Through all of it". Less texture throughout, none on the full-quality shots. |
| 3A r8 | `buffett_v3a/` (and `tools/hooks.py song`) | The user's two versions of 7 Dec (V3_PLAN.md, "Version A, eighth round"). Both: two type families only (Heros and upright Termes, the "Cherry Coke" serif); the song question whole ("Warren?", "It's undoubtedly"); the sung lines one line a group; "1965" rolled in as the crisis-date-grid year; the $600 million and 99% counters ticking in Termes under tight kickers; a zoom through the white into the song question; about twice r7's sound effects, louder (`tools/sfx8.py`). Version 2 (the film itself): the cold open at 1.2x on the Hemant Taneja reel's strips. Version 1: the song question and "I did it my way" first, cut from version 2's render. |
| 3B | `buffett_v3b/` | The notes' edit in version 2's order: 4 Raws from the first frame (its drop on the mosaic) until the song question, then My Way as in version 2. |
| M | `buffett_montage/` | The one-minute montage (the user on A r7, after Metro Media House's Buy Beacons reel): A's hook, six of his lines on luck, love and kindness over Leanin (Slowed), the song question and the sung "I did it my way" at the halfway mark, "The world is a great movie", and A's sung end. Every line is in the cold open's Palmer type, one line a group, two at most (V3_PLAN.md, "Version M"). |

Version 3's type: version 2's groups for the voiceover, the job clip and the song's lines; the Palmer Luckey reel's type
(`REFERENCES_v3.md`) for the cold open and the song question and answer; "Charlie" at the centre on each of his calls.
Its pictures add the Rick Rubin reel's devices (`REFERENCES_v3.md`): soft white flashes with a camera click on "The
world is a great movie", the wall of Berkshire's world built round him on "a trillion-dollar empire", and the
$600 million and 99% counters rolling up across a run of cuts (Buffett through the decades; what he gave to), in the
lower third under the faces.

Version A's third round mixes the Rick Rubin reel's two kinds of caption: the serif words of the voiceover, the job
clip and the end's sung lines come in with the reel's blur and glow (`build_v3.rubin_in`: 45% opacity, a little low and
soft, settling over 0.32 s), and three kicker lines in the reel's "won • nine Grammys" form ("in • 1965", "in • 1958",
"to • charity"). The cold open's Palmer type, the song question and "I did it my way" are unchanged; Charlie's calls take
the cold open's type, and "trillion-dollar" and "empire" sit at the centre of the wall, big, in the Dario glow.

Type notes (version 3): every block of type is kept off his face, shot by shot. `python3 tools/facecheck_v3.py . B`
builds the captions in memory, finds the faces in the baked scenes (OpenCV) and lists each block that covers one, with
the brightness under it and the positions it could take instead. The Palmer groups and the voiceover's groups also pick
their ink from the picture under them: grey-white, or dark over a bright picture, switching at a cut.

In this repository `buffett_v2/assets`, `buffett_v3a/assets` and `buffett_v3b/assets` are links to `buffett/assets`, so every version reads the same baked backgrounds, mix and fonts. A packed copy of either version holds the files themselves and opens on its own.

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
BUFFETT_V3=B python3 -I tools/prep.py <scratch>/wb --jobs 3   # version 3B's 12 scenes (assets/bg3)
BUFFETT_V3=A python3 -I tools/prep.py <scratch>/wb --jobs 3   # version 3A's 12 scenes (assets/bg3a; needs wb/user/oracle3_v6.mp4)
BUFFETT_V3=A python3 -I tools/prep.py <scratch>/wb --mg       # version 3A's mill graphic pictures (assets/mg; needs
                                                              # wb/user/paper_ref4.webp, wb/dots/dots.mp4, the user's
                                                              # photo packs in wb/photos1, photos3, photos4 and the
                                                              # cut-out wb/cut/buffett12_cut_bw.png)
BUFFETT_V3=A python3 -I tools/prep.py <scratch>/wb --audio    # version 3A's mix (assets/audio/mix_v3a.wav; needs
                                                              # wb/music_in/succession.mp3)
BUFFETT_V3=B python3 -I tools/prep.py <scratch>/wb --audio    # version 3B's mix (assets/audio/mix_v3b.wav)
python3 tools/build_v3.py                            # version 3: ../buffett_v3a/ and ../buffett_v3b/
BUFFETT_V3=M python3 -I tools/prep.py <scratch>/wb --jobs 3   # the montage's 11 scenes (assets/bg3m)
BUFFETT_V3=M python3 -I tools/prep.py <scratch>/wb --audio    # the montage's mix (assets/audio/mix_v3m.wav; needs
                                                              # the quotes' voice stems in wb/sep/out/htdemucs/q_*)
python3 tools/build_v3.py M                          # the montage: ../buffett_montage/
```

With `BUFFETT_V3` set, `tools/edl.py` hands over to `tools/edl3.py`: the same names in that version's film time.

`build_v2.py` and `build_v3.py` read the baked backgrounds, because it chooses white or dark type for each shot from the picture under the words. Run it after `prep.py`.

## Preview and render

```
npx --yes hyperframes@0.10.0 preview
npx --yes hyperframes@0.10.0 render --fps 60 --quality delivery --crf 14 -o renders/buffett_v1_60fps.mp4
```

Run the same commands in `buffett_v2/`, `buffett_v3a/` or `buffett_v3b/` for the other versions.

On this machine a full-length render streams its frames into the encoder (`PRODUCER_ENABLE_STREAMING_ENCODE=true`,
and `HF_DE_PARALLEL_STREAM=true` with more than one worker) with `--max-bitrate 21M`, which keeps the file under
400 MiB. Rendering in parts (`--start` / `--end`) turns streaming off and fills the disk.

## Files

- `tools/edl.py`: the edit list. It has every shot (source, in-point, crop, push, speed, devices), the scenes, the counters and the clock landmarks.
- `tools/prep.py`: bakes the pictures (frame blending for 24/25/29.97 fps sources, the look, the devices) and the sound.
- `tools/build.py`: version 1's type.
- `tools/build_v2.py`: version 2's type. It reuses version 1's caps over his clips.
- `tools/edl3.py`: version 3's edit list, both cuts (each scene on its own clock, placed in the version's order).
- `tools/build_v3.py`: version 3's type, both cuts.
- `V3_PLAN.md`, `REFERENCES_v3.md`: version 3's plan, and the Rick Rubin and Palmer Luckey reels measured.
- `tools/align.py`: forced alignment of each spoken word (wav2vec2, about 20 ms).
- `SPEC.md`: the numbers.

## Sources and credits

- **Yahoo Finance:** the favourite-song answer ("What is your favorite all-time song?" "It's undoubtedly, it's My Way."). Source: https://finance.yahoo.com/news/warren-buffett-wallet-american-express-card-400-cash-131943350.html
- **Fortune:** Buffett and My Way. Source: https://fortune.com/2014/05/06/warren-buffett-sings-my-way-his-way/
- **The user's Google Drive:**
  - documentary segments and interviews, including Becoming Warren Buffett (HBO), CBS, CNBC, Bloomberg, the Berkshire meetings and the student Q&As (channel bugs, credits and burned-in subtitles are cropped or cleaned off);
  - the paper and dust textures, resized to 1080p in `assets/tex/`;
  - the music: Leanin (Slowed), My Way and, in version 3, 4 Raws (instrumental, from the user's link); in version A
    r4, the Succession theme the user sent;
  - for version A r4's mill graphic, the user's paper background and dot-matrix overlay, and two photo packs the user
    put together (their `sources.txt` lists each photo's origin and licence):
    - the Hathaway Mills in New Bedford and the Berkshire Cotton engraving (Wikimedia Commons, public domain);
    - Kiewit Plaza (Wikimedia Commons, CC BY-SA 3.0);
    - the 2025 annual meeting (Wikimedia Commons, CC0);
    - the annual report covers of 1955, 1962 and 1965 and the 2025 report (© Berkshire Hathaway Inc.);
    - editorial news photographs of Buffett (his 1970s office, the safe-deposit boxes, a 1980s portrait, his office,
      the share certificate) and the historic BERKSHIRE HATHAWAY sign, for this edit only;
  - the voiceover;
  - version 3's footage: Lasting Lessons, Becoming Warren Buffett (the full documentary), the archive interviews
    (Charlie Rose, CNBC, the Goldman stage, Bloomberg), 60 Minutes, the blue-wall conversation, and the unreel (Munger
    and Buffett in the clouds).
- **Version A's sound effects (r6 and r7, the SFX cuts):**
  - from the user's SFX Drive folder: Botanica v4 (the "Magnetic, Button" clicks, "Mini list" ticks, "Deep, Mini,
    Whoosh", "Riser Granular", "Glitch, Flicker, Text") and the PRISFX packs (Quick Whoosh, the whooshes, the hits
    "Impact 02", "Hit 1" and "Cinematic Hit 1", the "Shutter 5Dm4" camera), under the packs' own terms;
  - from Openverse, both CC0 on Freesound: "whoosh.wav" by LloydEvans09 (freesound.org/s/332003) and "Whoosh 1" by
    Kinoton (freesound.org/s/427823);
  - the user's Berkshire Hathaway clip's own effects (its clicks on the photo cards, the "Same" glitch), lifted out of
    the clip by `tools/user_clip_sfx.py` and played as the clip has them;
  - placed, mixed and critiqued with the Real SFX skill, and listened to with earshot (critique, timeline); neither
    adds a sound of its own to the film.
- **The montage's lines** (version M), from the user's Drive clips:
  - "I was lucky…" and "there's no power on earth like unconditional love" from the White House interview
    (`src/advisor.mp4`, its WH.GOV bug cropped off);
  - "I get to do what I love…" from "Warren Buffett's Words of Advice, From the Archives" (`src/archives.mp4`);
  - "If you really want to measure how rich you are…" from the CBS interview (`src/cbs560.mp4`, its logo cropped off);
  - "I've never known anybody that was basically kind…" from "Warren Buffett's Life Advice … Berkshire 2023"
    (`src/advice2023.mp4`, its subtitles and watermark cropped off);
  - "I just got very very very lucky" from `src/life307.mp4` (its HBO credit cropped off);
  - r2: "I would rather buy a wonderful business at a fair price ..." from Lasting Lessons (`new/lasting.mp4`), and
    the "Testing. One million, two million." mic check (`src/testing.mp4`);
  - B-roll from Becoming Warren Buffett (his boyhood portrait, the photo with his wife) and Lasting Lessons.
- **The "Testing" hook (A r7's second hook version):** Buffett's mic check at the University of Georgia's Terry
  College of Business (`src/testing.mp4`, from the user's Drive; "Testing. One million, two million.").
- **References (studied, not used in the film):** the Rick Rubin reel (Version Zero, Instagram DgGimxlsfU8) for the
  layering, the Palmer Luckey reel (metromedia.house, Instagram DfNWN82R0wR) for version 3's cold-open and song
  type, and the mahincreate reel (Instagram DgiKYN7IpUS) for version A r4's mill graphic.
- **Fonts:**
  - TeX Gyre Heros and TeX Gyre Termes (GUST Font License, `assets/fonts/TeXGyre-LICENSE-GUST.txt`);
  - Instrument Serif (SIL Open Font License);
  - Short Stack, the mill graphic's hand-lettered words (SIL Open Font License, `assets/fonts/ShortStack-OFL.txt`).

The backgrounds, the mix, the stills, the textures and the renders are derived files and are not in git. `tools/prep.py` rebuilds them from the sources.
