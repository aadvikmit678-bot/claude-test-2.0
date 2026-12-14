#!/bin/bash
# transcripts: Palmer-speaking and narrated files; base.en for shorter, tiny.en for the long ones
export OMP_NUM_THREADS=2
cd /tmp/claude-0/s/552539787023/scratchpad/pl/tx
for k in rogan billionaires headset_demo driving bolt bluechip fight_unfair secretlab socialnet ironman_cave ironman_mk2 fact edit2 edit1 montage2 nightvision jet zuck_fired min60_auto wsj ted china jakepaul circuit min60_putin; do
  [ -s /tmp/claude-0/s/552539787023/scratchpad/pl/tx/$k.json ] && continue
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 /tmp/claude-0/s/552539787023/scratchpad/pl/raw/$k.mp4 | cut -d. -f1)
  m=base.en; [ "$d" -gt 420 ] && m=tiny.en
  whisper /tmp/claude-0/s/552539787023/scratchpad/pl/raw/$k.mp4 --model $m --language en --output_format json --output_dir /tmp/claude-0/s/552539787023/scratchpad/pl/tx --fp16 False --threads 2 > /tmp/claude-0/s/552539787023/scratchpad/pl/tx/$k.log 2>&1 && echo "$k $m ok" >> /tmp/claude-0/s/552539787023/scratchpad/pl/tx.log || echo "$k FAIL" >> /tmp/claude-0/s/552539787023/scratchpad/pl/tx.log
done
echo TX_DONE >> /tmp/claude-0/s/552539787023/scratchpad/pl/tx.log
