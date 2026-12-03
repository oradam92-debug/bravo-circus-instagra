#!/bin/bash
# נרות 2–8, סבב 2 (צורה אחרת לכל ערב): python3 nN.py → music2.py → mux. שימוש: bash render2.sh N OUT.mp4
set -e
N=$1; OUT=$2; HERE=/home/claude/bravo-circus-instagra/studio/edits/candles-nights; T=/tmp/candles/r2n$N; mkdir -p $T
python3 $HERE/n$N.py $T/silent.mp4 $T/timeline.json
python3 $HERE/music2.py $T/timeline.json $T/music.wav
ffmpeg -v error -y -i $T/silent.mp4 -i $T/music.wav -map 0:v -map 1:a -c:v libx264 -crf 20 -preset slow -maxrate 14M -bufsize 28M -profile:v high -pix_fmt yuv420p -r 25 -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
md5sum "$OUT" | cut -c1-8
