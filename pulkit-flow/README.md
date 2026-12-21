# Pulkit "Flow State"

A vertical 2026 recap on Pulkit's own footage (1080x1920, 60 fps, 12.84 s), after two reels the client sent:
[@ethanjcoyne](https://www.instagram.com/reel/DhJ4DL9AIYn/) (Ethan Coyne: the structure, the popping clips, the type,
the cut to a montage under "thank you") and [@artzenmedia](https://www.instagram.com/reel/DhNuUnWgc9H/) (Ben Aizen:
the editor at his desk ringed by clips). Both use the same music track, which this reel uses too.

```bash
python3 tools/build.py              # prepare the media, write index.html, grade, check, render renders/pulkit-flow.mp4
python3 tools/build.py --no-render  # everything but the render
```

- **Opening (0 to 6.93 s).** IMG_7071 full frame: Pulkit sits at the kitchen counter and puts his headphones on.
  48 clips from his year pop in behind him. He is cut out with `hyperframes remove-background`
  (`assets/clips/cutout.webm`). Each clip fades in over 0.1 s and the field zooms toward the camera, then settles into a
  very slow drift. The nine bigger clips cross-fade to a second clip, and the field thins until 12 are left at the cut.
  "2026" sits dead centre. The plate and the cutout share one very slow push (5%). Fine film grain and texture are on
  the footage.
- **Montage (6.93 s to the end).** The cut lands where the reference cuts, on the music's build. There are seven B-roll
  shots of two beats each (0.84 s; the reference cuts every 0.1 s, and the client asked for slower):
  - airport lounge
  - ferry at Rainbow Bridge
  - whiteboard strategy
  - Miyajima walk
  - night drive
  - the team at night
  - the red-railing ferry by the mountains

  The title over them is "Entering 2027 / with Flow State". Every shot is framed so the title stays off faces.
- **Type.** TeX Gyre Heros Bold (the house Helvetica), tracked tight (-0.06 em), white, centred, 78 px. The references
  use a heavy Helvetica-style grotesque at about 7% of the frame height.
- **Look.** Per-channel tone curves are fitted to the references, quantile by quantile. The opening goes 85% of the way
  to the desk reel's warm olive film tone; the montage and the clips go 75% of the way to the rooftop reel's montage. On
  top: a little more saturation, a light teal and warm split tone, and grain. Render-time motion blur is on.
- **Plan.** `tools/plan.json` holds the times, the shots, the tile field (seeded), the zoom and the text.
- **Footage.** The 4K originals come from `../pulkit-broll/.cache/originals` (or `$PULKIT_RAW`), and the tiles from the
  B-roll library clips. Nothing under `assets/` is in git, and neither is the music.
