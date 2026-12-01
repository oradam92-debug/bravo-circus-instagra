#!/usr/bin/env bash
# מדביק סטינג לוכד החלומות לרילס קיים (עמית).
#   studio/3d/apply_sting.sh intro STING.mp4 REEL.mp4 OUT.mp4   # פתיח לפני הרילס
#   studio/3d/apply_sting.sh outro STING.mp4 REEL.mp4 OUT.mp4   # סגיר אחרי הרילס
# מעבר "הבזק לבן" של 0.24 ש׳ (xfade fadewhite + acrossfade). כל הקבצים 1080x1920, 25fps, ‎-14 LUFS.
set -euo pipefail
MODE=$1; STING=$2; REEL=$3; OUT=$4; X=0.24
dur() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"; }
if [ "$MODE" = intro ]; then A=$STING; B=$REEL; else A=$REEL; B=$STING; fi
OFF=$(python3 -c "print(round($(dur "$A")-$X,3))")
ffmpeg -y -loglevel error -i "$A" -i "$B" -filter_complex \
 "[0:v]fps=25,scale=1080:1920,setsar=1,format=yuv420p[v0];[1:v]fps=25,scale=1080:1920,setsar=1,format=yuv420p[v1];\
[v0][v1]xfade=transition=fadewhite:duration=$X:offset=$OFF[v];\
[0:a]aformat=sample_rates=48000:channel_layouts=stereo[a0];[1:a]aformat=sample_rates=48000:channel_layouts=stereo[a1];\
[a0][a1]acrossfade=d=$X:c1=tri:c2=tri[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 17 -profile:v high -pix_fmt yuv420p \
 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
echo "$OUT $(dur "$OUT")s"
