#!/bin/bash
# transcribe.sh OUT_DIR FILE [FILE ...]
# One Whisper JSON per file (segments with start/end times), one file at a time on every core.
# base.en for files up to 7 minutes, tiny.en (about 3x faster) for longer ones. Skips files already done.
# For a voiceover you need word timings for, run whisper yourself with --word_timestamps True.
set -u
OUT=$1
shift
mkdir -p "$OUT"
for f in "$@"; do
  k=$(basename "${f%.*}")
  [ -s "$OUT/$k.json" ] && continue
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" | cut -d. -f1)
  m=base.en
  [ "${d:-0}" -gt 420 ] && m=tiny.en
  if whisper "$f" --model "$m" --language en --output_format json --output_dir "$OUT" --fp16 False \
    --threads "$(nproc)" > "$OUT/$k.log" 2>&1; then
    echo "$k $m ok"
  else
    echo "$k FAILED (see $OUT/$k.log)"
  fi
done
echo TRANSCRIBE_DONE
