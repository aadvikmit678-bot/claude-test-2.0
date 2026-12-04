# Palmer Luckey / Anduril (black and white)

A 13.03 s HyperFrames film (1920×1080, 30 fps, 391 frames) cut frame-for-frame on the user's reference, Pinterest
video #928304541956660973 ("Pinterest video #928304541956660973 [0-13s].mp4" in the Palmer Drive folder). Every cut,
negative flash, stipple frame, silhouette, whip, LED-dot frame, wire overlay, flare and fade lands on the reference's
own frame, and the HUD (reticles, brackets, timecodes, tracking rings, labels, call-outs, ID panel, fingerprint) sits
where the reference puts its HUD, re-worded for Palmer Luckey and Anduril. The soundtrack is the reference's own
score (music and sound only, no voice).

`REFERENCE.md` is the shot table: each frame range, the reference beat, our footage and its devices.

## Versions

- **v1** — first cut, some beats on photographs with slow pushes (the stage photo with the tracking rings, the SVVR
  panel photo, the Oculus still, a halftone logo hold, a halftone portrait).
- **v2 (this)** — the user's note: "change these photos, use more videos, more drones, from the Anduril ones". The five
  photo beats are now Anduril footage from the user's Drive:
  - 47–61 the YFQ-44A Fury under the hangar lights (motionandmattr reel, 23.60 s) under "Program / File No."
  - 122–144 a Bolt drone crossing the ridge against the evening sky (Bolt film, 52.90 s); the tracking rings follow
    the drone (its silhouette found frame by frame; the frames where it crosses the black ridge interpolated) and are
    drawn in difference so they read over the white sky and the black ridge alike
  - 157–158 Bolt from directly below, halftoned, under the C/D/E grid (Bolt film, 112.0 s)
  - 252–264 a drone swarm over a ridge, the first two frames in stipple (motionandmattr reel, 22.88 s)
  - 289–299 Bolt skimming the scrub, close and fast (Bolt film, 82.2 s)
- The colour version is `../palmer-anduril-color`, built from `tools/shots_color.py` (v1's shot table; the user asked
  for the video swap in black and white only for now).

## Layout

- `index.html` — the root: eight scene hosts (each starts half a frame early so every frame samples the middle of
  its video frame) and the score.
- `compositions/c_*.html` — one scene each: its baked background video and the HUD as timed SVG layers (a negative
  frame gets its own dark copy; the tracking rings and the halftone grid are in difference blend; the only animation
  is the rings' per-frame position on the GSAP timeline).
- `assets/bg/c_*.mp4` — the scene backgrounds, baked by `tools/prep.py`.
- `assets/audio/score.wav` — the reference's score. `assets/img/` — the Anduril mark and wordmark (from the
  "Anduril Fight Unfair" end card) and the glowing fingerprint.
- `tools/shots.py` — the shot table (source, time, crop, grade, per-frame devices); `tools/shots_color.py` — the colour
  film's table (v1); `tools/prep.py` — the baking
  (read, grade, devices, the reference's navy tint, grain, dust, vignette; `--color` for the colour version);
  `tools/build.py` — writes `index.html` and the compositions (`--variant color` writes the colour project).

## Rebuild

1. Put the sources in a scratch folder: `pl/src/<key>.mp4` for each key in `shots.SOURCES` (the Drive videos),
   `pl/img/` for the photos and plates' pictures, `pl/ref/ref.mp4` for the reference.
2. `python3 -I tools/prep.py <scratch> --audio --stills` once, then `python3 -I tools/prep.py <scratch>` (or name
   scenes: `c_seal c_track ...`).
3. `python3 tools/build.py`, then `npm run check` and `npm run render`.

## Notes

- The reference plays at an 18 fps cadence (frames held 2-2-1 inside its 30 fps file). This film keeps true 30 fps
  motion in the footage, as the user asked for smooth footage on the earlier edits; the cuts and one-frame devices
  still land on the reference's frames.
- The second clip in the folder, "1 sence referece.mp4" (a face collage), was looked at and not used.
