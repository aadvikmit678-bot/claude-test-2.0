# Warren Buffett film: where it stands (6 Dec 2026)

- **Version 3, two cuts.** Every Frame.io note on version 2 (all 26) is in both projects. Version A has also had a
  third round.
  - `buffett_v3a/`, version A r3 (109.45 s):
    - the 18 Frame.io notes on A r2;
    - the user's own clip for "Warren Buffett was the greatest investor of all time … $150 billion";
    - the cold open on Buffett and Munger ("The best thing you can do");
    - "a trillion-dollar empire" as the Rick Rubin reel's wall;
    - the Rubin reel's type mix;
    - a white glow on "The world is a great movie".

    Its 12 scenes are baked into `assets/bg3a/`.
  - `buffett_v3b/`, version B r2 (113.45 s), in version 2's order. 4 Raws runs from the first frame to the song
    question, with its drop on the mosaic. Its scenes are in `assets/bg3/`.
- **Renders** (in each project's `renders/`, not in git):
  - A: `buffett_v3a_60fps_r3.mp4` is current; it was checked and sent to the user on 6 Dec. r2 and the first render
    stay beside it.
  - B: `buffett_v3b_60fps_r2.mp4` is current; the first render stays beside it.
- **Plan and notes:**
  - `V3_PLAN.md`: scene clocks, both orders and their music, what changed on review, and version A's third round.
  - `README.md`: the rebuild steps and the type notes.
  - `REFERENCES_v3.md`: the Rick Rubin and Palmer Luckey reel studies.
- **Next:** the user's notes on A r3.
  - Open point: with no music before "world" (note 3), the 1.24 s pause between voiceover piece 1 and "The world"
    (23.02–24.27) is now silent. It can be tightened to about 0.4 s if they want.
- **What the user already approved:**
  - version 1's caps over his own clips;
  - the counters ($150 billion, $600 million, 99%). In version 3 the $600 million and 99% counters sit in the lower
    third, under the faces.
- **Where the rules are:** `SPEC.md` (sizes, heights, colour and glow rules, cut timing) and `README.md` (rebuild,
  preview, render).

## Rendering on this machine

The machine has 4 cores, 16 GB of RAM and about 1 GB of free disk.

- **Frame cache:**
  - The renderer extracts every frame of the backgrounds into a cache (about 0.8 to 1.1 GB for 12 scenes), whatever
    `--start` / `--end` say.
  - By default the cache is `/tmp/hyperframes-extract-cache-0`, on the disk. The render's help calls it
    content-addressed, but in r2 version A's frames did not serve version B, so treat it as per project.
  - A r3 put it in RAM instead, with `--frames-cache-dir /dev/shm/hf-frames-cache` (the RAM disk holds 16 GB). A later
    render can reuse it while the container runs.
- **Render in one go:**
  - A full-length render streams frames into the encoder.
  - Set `PRODUCER_ENABLE_STREAMING_ENCODE=true` and, with more than one worker, `HF_DE_PARALLEL_STREAM=true`.
  - Rendering in parts (`--start` / `--end`) turns streaming off and fills the disk.
- **Disk per render:**
  - With the frame cache in RAM, A r3 used at most 930 MB of disk. About 570 MB of that was Chromium's temporary
    files, which are deleted but held open, so `du` does not show them; the rest was the 276 MiB output.
  - With the cache on disk, a render needs about 2.1 GB (B r2 peaked at 2078 MB).
  - A render that runs out stops part-way, so run it under the free-space guard:
    `bash <scratch>/render_guarded.sh <project> <out.mp4> <log> [render flags]`. It stops the render below 90 MB free.
- **Size:** files sent to the user must be under 400 MiB. `--max-bitrate 21M` keeps a film of this length under it.

## Not in git

The downloads that the backgrounds are baked from live in this container's scratch folder (`<scratch>/wb`). That
includes the user's clip, `wb/user/oracle3_v6.mp4`, which they uploaded in the chat.

If the container is reset:

- the downloads must be fetched again before `tools/prep.py` can re-bake (see README, Rebuild);
- the user's clip must be uploaded again.
