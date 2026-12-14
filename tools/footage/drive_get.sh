#!/bin/bash
# drive_get.sh TREE_TSV OUT_DIR [PARALLEL]
# Downloads every file listed in tree.tsv (written by drive_walk.py) into OUT_DIR/<folder path>/<name>.
# Skips files already downloaded, retries 4 times, and treats an HTML page (no access, or Drive's
# quota page) as a failure. The folder must be shared as "anyone with the link".
set -u
TREE=$1
OUT=$2
PAR=${3:-4}
get() {
  local id=$1 dst=$2 i
  [ -s "$dst" ] && return 0
  mkdir -p "$(dirname "$dst")"
  for i in 1 2 3 4; do
    if curl -sSL -m 3600 -o "$dst.part" "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" \
      && ! head -c 300 "$dst.part" | grep -qi '<!doctype html\|<html'; then
      mv "$dst.part" "$dst"
      return 0
    fi
    sleep $((i * 3))
  done
  rm -f "$dst.part"
  echo "FAILED $dst ($id)"
}
export -f get
awk -F'\t' -v out="$OUT" '$2 == "file" { p = ($1 == "" ? "" : $1 "/"); print $3 "\t" out "/" p $4 }' "$TREE" |
  xargs -P "$PAR" -d '\n' -n 1 bash -c 'IFS=$'"'"'\t'"'"' read -r id dst <<< "$1"; get "$id" "$dst"' _
echo "done: $(find "$OUT" -type f | wc -l) files in $OUT"
