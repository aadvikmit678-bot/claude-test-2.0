#!/bin/bash
# watch_reel.sh URL OUT_DIR
# Steps 1-3 of the watch-video skill for one reel, in one go: download, post caption, probe, dense 15 fps sheets of the
# whole reel (12 per row, frame numbers at 15 fps), cut list, and the audio (wav for whisper + a stream copy for the edit).
# Read every sheet afterwards; the transcript runs in the background-safe order (last), so sheets can be read at once.
set -u
URL=$1; W=$2; mkdir -p "$W/sheets"; cd "$W" || exit 1
[ -s video.mp4 ] || yt-dlp -q --no-progress --no-warnings -o video.mp4 -f "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b" --merge-output-format mp4 "$URL" || { echo "DOWNLOAD FAILED"; exit 1; }
yt-dlp -q --no-warnings --skip-download --print "%(description)s" "$URL" > caption.txt 2>/dev/null
yt-dlp -q --no-warnings --skip-download --print "%(title)s | %(uploader)s" "$URL" 2>/dev/null
echo "--- caption"; cat caption.txt; echo "---"
ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames -of compact video.mp4
P=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 video.mp4)
[ "${P%%,*}" -gt "${P##*,}" ] && T="scale=300:-2" && G=6x7 || { T="scale=150:-2"; G=12x4; }
rm -f sheets/*.jpg
ffmpeg -v error -y -i video.mp4 -vf "fps=15,$T,drawtext=text='%{eif\:n\:d}':x=3:y=3:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=$G:margin=3:padding=3:color=white" -an sheets/s_%02d.jpg &
ffmpeg -v info -i video.mp4 -vf "scale=360:-2,select='gt(scene,0.18)',showinfo" -an -f null - 2>&1 | grep -oE 'pts_time:[0-9.]+' | sed 's/pts_time://' | awk '{printf "%s(f%d) ", $1, $1*30+0.5}' > cuts.txt &
ffmpeg -v error -y -i video.mp4 -ar 16000 -ac 1 audio.wav &
wait
echo "cuts: $(cat cuts.txt)"; ls sheets | tr '\n' ' '; echo
