#!/bin/bash
# only the long interviews' transcripts (for Palmer's soundbites), fast model, all cores
cd /tmp/claude-0/s/552539787023/scratchpad/pl/tx
for k in zuck_fired wsj min60_auto circuit min60_putin jakepaul ted socialnet china; do
  [ -s /tmp/claude-0/s/552539787023/scratchpad/pl/tx/$k.json ] && continue
  whisper /tmp/claude-0/s/552539787023/scratchpad/pl/raw/$k.mp4 --model tiny.en --language en --output_format json --output_dir /tmp/claude-0/s/552539787023/scratchpad/pl/tx --fp16 False --threads 4 > /tmp/claude-0/s/552539787023/scratchpad/pl/tx/$k.log 2>&1 && echo "$k ok" >> /tmp/claude-0/s/552539787023/scratchpad/pl/tx2.log || echo "$k FAIL" >> /tmp/claude-0/s/552539787023/scratchpad/pl/tx2.log
done
echo TX2_DONE >> /tmp/claude-0/s/552539787023/scratchpad/pl/tx2.log
