# Pulkit "Zero"

The "if i lost it all ... I aint even Slept" reel (https://www.instagram.com/reel/DgmZsFRs7nX/) rebuilt on Pulkit's own
B-roll, horizontal: 1920x1080, 60 fps, 7.4 s, the reel's own music. Every cut and every word sits on the reference's
own frame.

```bash
python3 tools/build.py              # conform the shots, write the project, grade, check, render renders/pulkit-zero.mp4 (+ muted)
python3 tools/calibrate.py --match  # refit each shot's tone curves to the reference shot it replaces (then build again)
python3 tools/calibrate.py --report # snapshot every shot next to the reference and print brightness and colour
```

- `tools/shotlist.json`: which B-roll moment plays under each reference shot, and where the 16:9 slice sits in the
  vertical frame.
- `tools/grades.json`: the looks (black and white open with fitted curves per shot; the natural house grade for
  everything from "Zero" on, with per-shot exposure from `calibrate.py --natural`).
- The middle ("what would i do to become my best?") is four different B-rolls cut on hits of the music: kitchen
  podcast, espresso machine, office desk, gym. The one negative frame each side of the first cut comes from the
  reference; a flash pop opens "become", "my best?" and the cut into "i'm working".
- Footage comes from `../pulkit-broll` (catalogue) and the original downloads (`$PULKIT_RAW` or
  `../pulkit-broll/.cache/originals`); nothing under `assets/` is in git.
- Fonts: TeX Gyre Heros Bold (house bold Helvetica, in `../pulkit-broll/assets/fonts`), Pinyon Script and Great Vibes
  (`fonts/`, SIL Open Font License, licence files beside them).

## Shutter clicks

Three camera-shutter clicks, one under each flash pop (frames 67, 76 and 90), 3 dB under the first click pass. The client asked for fewer, quieter clicks after a version with 11. Real recordings from Epidemic Sound (Nikon F4 shutter, a different take each time), placed and mastered with the real-sfx skill; the recipe is `tools/sfx_cues.json` (times, gains, Epidemic ids). The mixed soundtrack is `assets/audio/zero-ref-sfx.m4a`, which `tools/build.py` uses when it exists; the clicks alone are `renders/pulkit-zero_sfx_track.wav`.
