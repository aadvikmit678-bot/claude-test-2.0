#!/bin/bash
# dl.sh: every top-level file (by key) and every photo (by folder) from the Palmer Drive folder
P=/tmp/claude-0/s/552539787023/scratchpad/pl
get() { # id dst
  [ -s "$2" ] && return 0
  for i in 1 2 3 4; do
    curl -sSL -m 1800 -o "$2" "https://drive.usercontent.google.com/download?id=$1&export=download&confirm=t" && \
      [ "$(head -c 15 "$2")" != "<!DOCTYPE html>" ] && return 0
    sleep $((i * 3))
  done
  echo "FAILED $2"
}
export -f get
awk -F'\t' '{ext=$3; sub(/.*\./,"",ext); print $2"\t'"$P"'/raw/"$1"."ext}' $P/keys.tsv | \
  xargs -P 4 -d '\n' -I{} bash -c 'IFS=$'"'"'\t'"'"' read id dst <<< "{}"; get "$id" "$dst"'
awk -F'\t' '$1!="" && $2=="file"{print $3"\t'"$P"'/img/"$1"/"$4}' $P/tree.tsv | while IFS=$'\t' read id dst; do
  mkdir -p "$(dirname "$dst")"; printf '%s\t%s\n' "$id" "$dst"; done | \
  xargs -P 6 -d '\n' -I{} bash -c 'IFS=$'"'"'\t'"'"' read id dst <<< "{}"; get "$id" "$dst"'
echo DL_DONE
