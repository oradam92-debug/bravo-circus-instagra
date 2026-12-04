#!/bin/bash
# נר ראשון v2 · 4.12 – מעבר קולנועי. דורש: /tmp/fc/close (סגיר תלת מימד, לא מרנדרים מחדש), /tmp/fc2/kling_transition.mp4 (שוט המעבר של נועה;
# בלעדיו build_v2 עובר לגיבוי דיגיטלי). שימוש: bash render_v2.sh [--fast]
set -e
REPO=/home/claude/bravo-circus-instagra; HERE=$REPO/studio/edits/first-candle
OUT=$REPO/media/incoming/2026-12-04_first-candle-v2.mp4
[ "$1" == "--fast" ] && OUT=/tmp/fc2/preview.mp4
mkdir -p /tmp/fc2
[ -f /tmp/fc/logo_key.png ] || python3 $REPO/studio/edits/emotional/key_logo.py /tmp/fc/logo_key.png
python3 $HERE/build_v2.py /tmp/fc2/silent.mp4 /tmp/fc2/timeline.json $1
python3 $HERE/music_v2.py /tmp/fc2/timeline.json /tmp/fc2/music.wav
ffmpeg -v error -y -i /tmp/fc2/silent.mp4 -i /tmp/fc2/music.wav -map 0:v -map 1:a -c:v libx264 -crf 20 -preset slow -maxrate 14M -bufsize 28M -profile:v high -pix_fmt yuv420p -r 25 -c:a aac -b:a 192k -ar 48000 \
  -shortest -movflags +faststart "$OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
echo "$OUT"
