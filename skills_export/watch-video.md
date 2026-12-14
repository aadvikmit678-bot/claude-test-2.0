---
name: watch-video
description: Use when the user gives a video URL (YouTube, Instagram, Loom, TikTok, Google Drive, direct link), a video file or a Drive folder of footage and wants Claude to actually SEE it — a scene-by-scene / frame-by-frame breakdown, not just the transcript. Triggers on "/watch-video URL", "watch this video", "break this reel down", "go through these clips".
---

# watch-video — see the video, not just the transcript

Claude has no native video model, so this skill splits a video into images + text and reads both with
timestamps aligned. Run every step; never skip the dense-hook sampling. Work in the session's scratchpad
directory when there is one (else `/tmp/watch-video`).

## Step 1 — Get the video

```bash
mkdir -p "$W" && cd "$W"     # W = <scratchpad>/watch-video
# YouTube / Instagram / TikTok / Loom / direct link (best mp4 video + m4a audio, merged):
yt-dlp -o video.mp4 -f "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b" --merge-output-format mp4 "<URL>"
# A Google Drive file shared "anyone with the link" (FILE_ID is the part after /d/ in the link):
curl -L -o video.mp4 "https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download&confirm=t"
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate -of compact video.mp4
```

- A whole Drive folder: walk it with `tools/footage/drive_walk.py` and download it with `tools/footage/drive_get.sh`
  (both in the repo `aadvikmit678-bot/claude-test-2.0`).
- If yt-dlp says "Sign in to confirm you're not a bot", cloud IPs are blocked for that video. Stop and ask the user
  to upload the file (chat or Drive). Never describe a video you could not download.
- A Drive download that starts with `<!DOCTYPE html>` is an access or quota page, not the video.
- A file ffprobe can't read ("moov atom not found") was cut off during upload. Ask for a re-upload.

## Step 2 — Two-stage frame sampling (the important part)

The hook holds the most motion and decides retention — sample it densely; sample the body sparsely.

```bash
# HOOK: first 15s at 15 fps → tiled contact sheets (5 cols x 9 rows = 45 frames = 3s per sheet)
mkdir -p hook && ffmpeg -y -t 15 -i video.mp4 \
  -vf "fps=15,scale=200:-1,tile=5x9:margin=6:padding=4:color=white" -an hook/sheet_%02d.jpg
# BODY: 1 frame / 3.5s across the whole video
mkdir -p body && ffmpeg -y -i video.mp4 -vf "fps=1/3.5,scale=360:-1" body/f_%02d.jpg
```

Read the sheets in order; frame N in the hook is at t = N / 15 seconds (sheet k, cell i → frame (k-1)*45 + i).

For raw footage and long videos (more than about 3 minutes), use the footage tools instead of the body pass:

- `shots.py` gives one thumbnail per shot, with its cut time and length.
- `grid.py VIDEO PREFIX 6` gives a frame every 6 s. Use it for interviews and documentaries, and for dark films,
  where scene detection misses cuts.

## Step 3 — Transcribe the audio (free, local)

```bash
ffmpeg -y -i video.mp4 -ar 16000 -ac 1 audio.wav
whisper audio.wav --model base.en --language en --output_format json --fp16 False --word_timestamps True
```

- That's openai-whisper, which the setup installs. Use `--model tiny.en` for files over about 7 minutes: it's about
  3× faster, and good enough to find quotes.
- If whisper.cpp is installed instead: `whisper-cli -m ~/.claude/models/ggml-base.en.bin -f audio.wav -otxt -of transcript`.
- If the platform has captions, use those (free, exact):
  `yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "en.*" --convert-subs srt "<URL>"`.
- Always sanity-check the transcript against the frames: local models mishear names (they'll hear "Claude" as
  "plot", and "Anduril" as "Andrew").

## Step 4 — Read frames + transcript together, then output

Look at the hook sheets and body frames, line them up with the transcript timestamps, and produce:

1. **Transcript** (corrected against what's on screen).
2. **Scene-by-scene breakdown** — for each chapter: time, what's on screen, the on-screen text, the cut.
3. **Why it works** — 2–3 concrete mechanisms (hook structure, cut cadence, the one visual payoff, the CTA).
4. **Steal-the-structure notes** — what to lift into your own video (change the content, keep the structure).

For a folder of raw footage meant for an edit, produce a catalogue instead. For each file, note:

- its specs;
- anything burned in: channel logos and where they sit, captions, titles;
- its format: vertical, square or letterboxed;
- its scenes, with timecodes;
- its best moments;
- quotes, with timecodes.

If there's a script, map each line to clips. Before quoting any pick's timecode, check it with an exact frame
(`picks.py`): sheet and grid times are sample times, so a pick can be a few seconds off.

Clean up the working folder when done (keep the catalogue).
