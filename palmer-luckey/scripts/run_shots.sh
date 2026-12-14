#!/bin/bash
# shortest first, so sheets arrive early
cd /tmp/claude-0/s/552539787023/scratchpad/pl/raw
for f in $(ls -S -r *.mp4 | grep -v geo_doc); do
  k=${f%.mp4}
  [ -s /tmp/claude-0/s/552539787023/scratchpad/pl/sheets/$k.json ] && continue
  python3 -I /tmp/claude-0/s/552539787023/scratchpad/pltools/shots.py /tmp/claude-0/s/552539787023/scratchpad/pl/raw/$f /tmp/claude-0/s/552539787023/scratchpad/pl/sheets $k 0.30 >> /tmp/claude-0/s/552539787023/scratchpad/pl/shots.log 2>&1 || echo "FAIL $k" >> /tmp/claude-0/s/552539787023/scratchpad/pl/shots.log
done
echo SHOTS_DONE >> /tmp/claude-0/s/552539787023/scratchpad/pl/shots.log
