# Warren Buffett film: where it stands (6 Dec 2026)

- **Version 3, both cuts:** every Frame.io note (all 26) and the user's later requests are in, in two projects that share
  every baked picture:
  - `buffett_v3a/`: version A, the user's idea. The cold open ends on "yourself", then the song question, "I did it
    my way", the mosaic and the voiceover over a soft My Way bed. My Way's bridge drops on "world" of the job clip.
  - `buffett_v3b/`: version B, in version 2's order. 4 Raws runs from the first frame to the song question, with its
    drop on the mosaic.
- **Renders:** the current renders carry every fix from the two render reviews: `renders/buffett_v3a_60fps_r2.mp4`
  and `renders/buffett_v3b_60fps_r2.mp4` in each project (not in git). Both were checked and sent to the user on
  6 Dec. The first renders (`renders/buffett_v3a_60fps.mp4`, `renders/buffett_v3b_60fps.mp4`) stay beside them.
- **Plan and notes:** `V3_PLAN.md` (scene clocks, both orders and their music, what changed on review). `README.md`
  holds the rebuild steps and the type notes, and `REFERENCES_v3.md` holds the Rick Rubin and Palmer Luckey reel studies.
- **Next:** the user's notes on the two r2 renders.
- **What the user already approved:**
  - version 1's caps over his own clips;
  - the counters ($150 billion, $600 million, 99%). In version 3 the $600 million and 99% counters sit in the lower
    third, under the faces.
- **Where the rules are:** `SPEC.md` (sizes, heights, colour and glow rules, cut timing) and `README.md` (rebuild,
  preview, render).

## Rendering on this machine

The machine has 4 cores and about 2 GB of free disk.

- **Frame cache:** the renderer extracts every frame of the backgrounds into `/tmp/hyperframes-extract-cache-0`
  (about 1.1 GB for version 3's 12 scenes), whatever `--start` / `--end` say. Its entries are keyed by each video's
  path in the project (HyperFrames 0.10.0), so version A's frames don't serve version B even though both read the same
  baked files: with about 2 GB free, delete the cache between the two versions' renders. Re-rendering the same version
  can keep it.
- **Render in one go:** a full-length render streams frames into the encoder. Set
  `PRODUCER_ENABLE_STREAMING_ENCODE=true` and, with more than one worker, `HF_DE_PARALLEL_STREAM=true`. Rendering in
  parts (`--start` / `--end`) turns streaming off and fills the disk.
- **Disk per render:** a render that builds the frame cache needs about 2.1 GB free (version B's r2 peaked at
  2078 MB). With that version's cache already built, about 1 GB (version A's r2: 959 MB). A render that runs out stops
  part-way, so run it under a free-space guard (version A's first r2 attempt was stopped at 72% for this).
- **Size:** files sent to the user must be under 400 MiB. `--max-bitrate 21M` keeps the 113.45 s film under it.

## Not in git

The downloads that the backgrounds are baked from live in this container's scratch folder (`<scratch>/wb`). If the
container is reset, they must be downloaded again before `tools/prep.py` can re-bake (see README, Rebuild).
