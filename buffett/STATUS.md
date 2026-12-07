# Warren Buffett film: where it stands (7 Dec 2026)

- **Version A r8, two versions** (the user on 7 Dec; V3_PLAN.md, "Version A, eighth round"):
  - version 2 is `buffett_v3a/` itself (107.33 s): the cold open at 1.2x on the Hemant strips, the Frame.io notes on
    r6 applied (two type families, the shorter ledger B-roll, the 1965 year roll, the counters, the zoom into the song
    question, the Rubin kicker over 99%), the song question whole, the sung lines one line a group;
  - version 1 (101.38 s) is `tools/hooks.py song` on version 2's render: the song question and "I did it my way"
    first, no music until "Through all of it";
  - both with `tools/sfx8.py`'s sound effects (220 and 200 events) through the real-sfx skill, its odd picks
    swapped by `tools/sfx8_fix.py`;
  - the four changed scenes are baked into `assets/bg3a8/` (RAM, linked; the other eight copied from `bg3a/`), the
    mix is `assets/audio/mix_v3a8.wav` (RAM, linked). Renders are made from a RAM mirror of the project.
  - sent on 7 Dec: `buffett_r8_version2_fast-open_sfx.mp4` (107.33 s) and `buffett_r8_version1_song-hook_sfx.mp4`
    (101.38 s), both 1920×1080 at 60 fps, −14 LUFS (V3_PLAN.md has the table and checks).

- **Version 3, two cuts.** Every Frame.io note on version 2 (all 26) is in both projects. Version A has also had a
  third and a fourth round.
  - `buffett_v3a/`, version A r7 (107.35 s):
    - r5's cold open, the user's clip and the Rubin wall;
    - r6: no music before the sung "I did it my way"; the user's own Berkshire Hathaway clip for the mill line; the
      sung lines in the cold open's type;
    - r7: the second "Charlie" cut; the line under "greatest" painted out; one style per caption (the Rubin reel
      re-watched, REFERENCES_v3.md);
    - an SFX cut from the user's Drive packs, two CC0 Openverse whooshes and the mill clip's own effects (real-sfx
      skill; `tools/sfx_cues.py`, `sfx_pin.py`, `user_clip_sfx.py`).

    Its 12 scenes are baked into `assets/bg3a/`.
  - `buffett_v3a_test/`, A r7 with the "Testing, one million, two million" mic check as its hook (BUFFETT_HOOK=test,
    101.58 s). Its cold open is in `assets/bg3a_test/`, its mix in `assets/audio/mix_v3a_test.wav`.
  - The favourite-song hook version (99.38 s) has no project of its own: `tools/hooks.py` cuts it from r7's render,
    stems and SFX sheet.
  - `buffett_montage/`, version M r2 (70.1 s: no music; "It's undoubtedly"; "Testing, one million, two million";
    "a wonderful business at a fair price"), the montage the user asked for on A r7: A's hook, six of his
    lines over Leanin (Slowed), the song question and the sung "I did it my way" halfway, "The world is a great
    movie", A's sung end; every line in the cold open's type, one line a group, two at most (V3_PLAN.md, "Version M").
    Its scenes are in `assets/bg3m/`, its mix in `assets/audio/mix_v3m.wav` (both in RAM, linked).
  - `buffett_v3b/`, version B r2 (113.45 s), in version 2's order. 4 Raws runs from the first frame to the song
    question, with its drop on the mosaic. Its scenes are in `assets/bg3/`.
- **Renders** (in each project's `renders/`, not in git):
  - A: five r7 files, checked and sent to the user on 6 Dec (V3_PLAN.md has the table):
    - `buffett_v3a_60fps_r7.mp4` and `_r7_sfx.mp4`;
    - `_r7_hook-testing_sfx.mp4`;
    - `_r7_hook-song_sfx.mp4` and `_r7_hook-song_nomusic_sfx.mp4`.

    They live in RAM (`/dev/shm/renders`) because the disk is full, so a container restart loses them;
    `buffett_v3a/renders/` holds links to them. r6 and the earlier renders stay in `renders/`.
  - B: `buffett_v3b_60fps_r2.mp4` is current; the first render stays beside it.
  - M: `buffett_montage_60fps_r1.mp4` (60.35 s, 155 MiB, −14.1 LUFS), checked and sent to the user on 6 Dec. It
    lives in RAM (`/dev/shm/hf-out`), and `buffett_montage/renders/` links to it.
- **Plan and notes:**
  - `V3_PLAN.md`: scene clocks, both orders and their music, what changed on review, and version A's third and
    fourth rounds.
  - `README.md`: the rebuild steps and the type notes.
  - `REFERENCES_v3.md`: the Rick Rubin and Palmer Luckey reel studies.
- **Next:** the user's notes on the montage, and their choice among the r7 versions (no SFX, SFX, Testing hook,
  song hook with or without music).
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
