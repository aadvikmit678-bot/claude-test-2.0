# Warren Buffett film: where it stands (5 Dec 2026)

- **Handed over:** the HyperFrames projects for both versions, as two ZIPs built from commit 1837925:
  - `buffett_v1_hyperframes.zip` unzips to `buffett/`;
  - `buffett_v2_hyperframes.zip` unzips to `buffett_v2/`.
  - Each has its own backgrounds, mix and fonts.
- **Render:** the user is rendering version 2 on their own machine. Nothing was rendered here.
- **Next:** the user's notes, once they have looked at the changes.
- **Open question for the user:** in version 2 the job clip ("The world is a great movie to watch…", 40.40–57.03 s) uses the Rick Rubin reel's type, not version 1's caps, because it plays over walking and driving footage. Switch it back if they want version 1's caps.
- **What the user already approved:**
  - version 1's caps over his own clips;
  - the counters ($150 billion, $600 million, 99%).
  - Both are kept in version 2.
- **Where the rules are:** `SPEC.md` (sizes, heights, colour and glow rules, cut timing) and `README.md` (rebuild, preview, render).

## Rendering on this machine (learned on 5 Dec, not yet tried end to end)

The machine has 4 cores and about 2 GB of free disk.

- **Frame cache:** the renderer extracts every frame of the 14 backgrounds (8,307 frames, about 1.3 GB in `/tmp/hyperframes-extract-cache-0`), whatever `--start` / `--end` say. Keep the cache between parts so it is not rebuilt.
- **Rendering in parts:** with `--start` / `--end` the renderer turns streaming encode off and writes every captured frame to disk before encoding. A 12 s part with the cache filled the disk.
- **Rendering in one go:** a full-length render can stream frames into the encoder. Set `PRODUCER_ENABLE_STREAMING_ENCODE=true`; with more than one worker, also set `HF_DE_PARALLEL_STREAM=true`. It takes longer than one 10-minute command.
- **Size:** files sent to the user must be under 400 MiB. At CRF 14 the 138.5 s film is likely over that. `--max-bitrate 21M` keeps it under, and so does a two-pass copy.

## Not in git

The downloads that the backgrounds are baked from live in this container's scratch folder (`<scratch>/wb`). If the container is reset, they must be downloaded again before `tools/prep.py` can re-bake (see README, Rebuild). The handed-over ZIPs hold the baked backgrounds.
