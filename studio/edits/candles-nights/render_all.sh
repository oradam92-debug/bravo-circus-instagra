#!/bin/bash
# נרות חנוכה 2–8 – ערב אחד מאפס (אחרי render_3d.sh N): לוגו → תמונה → סאונד → mux.
# שימוש: bash studio/edits/candles-nights/render_all.sh N OUT.mp4
set -e
N=$1; OUT=$2
REPO=/home/claude/bravo-circus-instagra; HERE=$REPO/studio/edits/candles-nights; T=/tmp/candles/n$N; mkdir -p $T /tmp/fc
[ -f /tmp/fc/logo_key.png ] || python3 $REPO/studio/edits/emotional/key_logo.py /tmp/fc/logo_key.png
python3 $HERE/build.py $N $T/silent.mp4 $T/timeline.json
python3 $HERE/music.py $T/timeline.json $T/music.wav
ffmpeg -v error -y -i $T/silent.mp4 -i $T/music.wav -map 0:v -map 1:a -c:v libx264 -crf 20 -preset slow -maxrate 14M -bufsize 28M -profile:v high -pix_fmt yuv420p -r 25 -c:a aac -b:a 192k -ar 48000 \
  -shortest -movflags +faststart "$OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
echo "$OUT"
