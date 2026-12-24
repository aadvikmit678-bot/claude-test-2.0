#!/bin/bash
# Builds the folder edit-pack and its two zips out of the film. The footage and the finished film must be in place.
# usage: bash tools/pack.sh          everything (about ten minutes)
#        bash tools/pack.sh quick    leaves pictures, clips, sounds and strips as they are; renews the text, the code, the tables, the lists and the zips
set -euo pipefail
cd "$(dirname "$0")/.."; K=..; P=renders/edit-pack; FILM=$K/film/renders/kanye-west-film-v13.mp4; mkdir -p $P/kit $P/data $P/look $P/source
if [ "${1:-}" != quick ]; then
  python3 tools/build_pack.py $P plates photos thumbs opening y2002 polo dropout yeezy gone nike album sfx
  python3 tools/strips.py $FILM $P/look
  ffmpeg -v error -y -i $FILM -vf "scale=1280:720:flags=lanczos" -c:v libx264 -preset slow -crf 27 -c:a aac -b:a 128k -movflags +faststart $P/look/film-v13-small.mp4
fi
cp MASTER-PROMPT.md START-HERE.txt $P/; rm -rf $P/kit/cache $P/kit/__pycache__; cp kit/*.py kit/style.json kit/requirements.txt $P/kit/
python3 tools/tables.py $P/data; mkdir -p data; cp $P/data/*.json data/
for d in hated 2002 polo dropout yeezy gone nike fill; do mkdir -p $P/source/$d; cp $K/edit-$d/scripts/*.py $P/source/$d/; done
mkdir -p $P/source/lib; cp $K/lib/*.py $K/edit-cold-open/scripts/look.py $P/source/lib/; cp tools/source-readme.txt $P/source/README.txt
python3 tools/overview.py $P & python3 tools/assets_md.py $P & wait %1; wait %2; cp $P/ASSETS.md ASSETS.md
python3 tools/check_prompt.py $P | tee /dev/stderr | grep -qx "all right"
cd renders; rm -f edit-pack-1-start-here.zip edit-pack-2-clips.zip
zip -q -r -X edit-pack-1-start-here.zip edit-pack -x "edit-pack/assets/clips/*" "*/__pycache__/*" "edit-pack/kit/cache/*"
zip -q -r -X -0 edit-pack-2-clips.zip edit-pack/assets/clips
du -m edit-pack-*.zip
