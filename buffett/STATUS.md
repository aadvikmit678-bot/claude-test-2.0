# Warren Buffett film: where it stands (6 Dec 2026)

- **Version 3, two cuts.** Every Frame.io note on version 2 (all 26) is in both projects. Version A has also had a
  third and a fourth round.
  - `buffett_v3a/`, version A r5 (107.77 s), r4 with the cold open the user asked for on the r4 render:
    - the 16 Frame.io notes on A r3 (f.io/8aCLDQiJ);
    - the cold open on Buffett and Munger speaking up to "exceptionally", then r3's B-roll exactly as it was, cut
      on the end of "yourself";
    - the Succession theme from its track 15 s until "flip phone", then My Way's instrumental, steady until the
      sung "I did it my way";
    - "The same man took Berkshire Hathaway, a failing textile mill" as the opening graphic of reel DgiKYN7IpUS
      (`compositions/millmg.html`), its BERKSHIRE HATHAWAY part frame by frame on the reel's MATHEMATICS, with
      the user's photos;
    - the song's last lines big and centred.

    Its 12 scenes are baked into `assets/bg3a/`, the graphic's pictures into `assets/mg/`. r3's changes (the user's
    clip, the cold open, the Rubin wall and type) are kept.
  - `buffett_v3b/`, version B r2 (113.45 s), in version 2's order. 4 Raws runs from the first frame to the song
    question, with its drop on the mosaic. Its scenes are in `assets/bg3/`.
- **Renders** (in each project's `renders/`, not in git):
  - A: `buffett_v3a_60fps_r5.mp4` is current; it was checked and sent to the user on 6 Dec. r4 (sent earlier that
    day), r3, r2 and the first render stay beside it.
  - B: `buffett_v3b_60fps_r2.mp4` is current; the first render stays beside it.
- **Plan and notes:**
  - `V3_PLAN.md`: scene clocks, both orders and their music, what changed on review, and version A's third and
    fourth rounds.
  - `README.md`: the rebuild steps and the type notes.
  - `REFERENCES_v3.md`: the Rick Rubin and Palmer Luckey reel studies.
- **Next:** the user's notes on A r4.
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
- **Temp files and output in RAM (A r4):** with the frame cache, `TMPDIR=/dev/shm/hf-tmp` and the output under
  `/dev/shm`, A r4 used 5 MB of disk (Chromium's held-open temp files went to RAM); move the MP4 into `renders/` after.
  The CLI refuses to start a render with about 1 GB or less free beside its output, so an output on the disk needs more.
- **Size:** files sent to the user must be under 400 MiB. `--max-bitrate 21M` keeps a film of this length under it.

## Not in git

The downloads that the backgrounds are baked from live in this container's scratch folder (`<scratch>/wb`). That
includes what the user sent in the chat:

- their clip, `wb/user/oracle3_v6.mp4`;
- the Succession theme, `wb/music_in/succession.mp3`;
- the paper for the mill graphic, `wb/user/paper_ref4.webp`;
- the dot overlay from their Drive, `wb/dots/dots.mp4`;
- their two Drive photo packs, `wb/photos1`, `wb/photos3` and `wb/photos4`.

If the container is reset:

- the downloads must be fetched again before `tools/prep.py` can re-bake (see README, Rebuild);
- what the user sent in the chat must be sent again;
- `assets/mg/` must be rebuilt with `tools/prep.py --mg` (see README, Rebuild).
