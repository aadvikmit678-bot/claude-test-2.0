# Pulkit "Flow State"

A 2026 recap on Pulkit's own footage, horizontal (1920x1080, 60 fps, 12.84 s), after two reels the client sent:
[@artzenmedia](https://www.instagram.com/reel/DhNuUnWgc9H/) (Ben Aizen: the editor at his desk, clip rectangles aligned
around him) for the layout, and [@ethanjcoyne](https://www.instagram.com/reel/DhJ4DL9AIYn/) (Ethan Coyne: clips popping
in, the type, the cut to a montage under "thank you") for the motion and the ending. Both use the same music track,
which this reel uses too.

```bash
python3 tools/build.py              # prepare the media, write index.html, add the grain, check, render renders/pulkit-flow.mp4
python3 tools/build.py --no-render  # everything but the render
```

## Opening (0 to 6.93 s)

- **The plate.** IMG_7071 from 20.5 s: headphones already on, typing at the counter. It skips the part where he fixes
  his hair and headphones. The frame is a 16:9 slice of the 4K portrait original.
- **The clips.** There are 14 rectangles in fixed slots around him (`slots` in `tools/plan.json`), laid out after the
  desk reel.
  - Each is 200 to 420 px wide.
  - Each is a clean rectangle, with no outline, frame or shadow; the client asked for them gone.
  - One sits in front of him.
  - Each pops in over 0.1 s, as in the rooftop reel, between 0.15 and 1.3 s.
  - Each then swaps to another clip every 1.5 to 2.4 s with a quick cross-fade, as in the desk reel.
  - In all, 54 clips from his year play, with no repeats.
- **The cut-out.** Pulkit is cut out with `hyperframes remove-background`, so the slots behind him stay behind him.
- **The push.** One very slow push (7%) moves the plate, the clips and the cut-out together.
- **The title.** "2026" is 100 px, a little bigger than the end title, and sits dead centre. The IMG_7071 slice is set
  (yc 0.41) so the centre of the frame falls just under his beard.

## Montage (6.93 s to the end)

The cut lands where the reference cuts, on the music's build. From there it cuts once a beat (0.42 s). The rooftop
reel cuts every 0.1 s; the first version of this reel cut every 0.84 s, and the client asked for faster. There are
12 shots, then the terrace and hills hold for the last 0.9 s:

1. airport lounge
2. Japan village walk
3. wood-desk typing
4. Rainbow Bridge ferry
5. team huddle
6. night drive
7. balcony call
8. red-light studio
9. canal walk
10. team at night
11. Kyoto river
12. the airport sit-down

The title over them is "entering 2027 *flow state*", with "flow state" in TeX Gyre Heros Bold Italic. Each shot is
framed around its subject: the head is about 8% from the top and the body centred below, measured from a person cut-out
of the shot's own frames (`yc` in `tools/plan.json`). The centred title lands on the chest, not the face.

## Type, look and plan

- **Type.** TeX Gyre Heros Bold, the house Helvetica: tracked tight (-0.06 em), white, 77 px, which is 7% of the frame
  height, as in the references. The italic lives in `fonts/` (GUST Font License).
- **Look.** There is no colour grading; the client asked for the footage as shot. The HyperFrames media treatment
  adds fine grain everywhere and a faint film texture on the opening. Render-time motion blur is on.
- **Plan.** `tools/plan.json` holds the times, the base, the slot layout, the montage, the zoom and the text.
- **Footage.** The 4K originals come from `../pulkit-broll/.cache/originals` (or `$PULKIT_RAW`), and the slot clips
  from the B-roll library clips. Nothing under `assets/` is in git, and neither is the music.
