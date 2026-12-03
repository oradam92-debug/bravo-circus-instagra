#!/bin/bash
# נר ראשון 3.12 – מרנדר הכול מאפס: פתיח תלת מימד → לוגו → תמונה → מוזיקה → mux.
# שימוש: bash studio/edits/first-candle/render_all.sh [--skip-3d]
set -e
REPO=/home/claude/bravo-circus-instagra; HERE=$REPO/studio/edits/first-candle
OUT=$REPO/media/incoming/2026-12-03_first-candle-backstage.mp4
mkdir -p /tmp/fc
if [ "$1" != "--skip-3d" ]; then
  # אביב: מאקרו על הנר הראשון, השמש בבוקה, הדלקה בפריים 14, דחיפה אל הלהבה מ-32 (~30 ש׳ לפריים על 2 ליבות)
  rm -rf /tmp/fc/open
  python3 $REPO/studio/3d/hanukkiah.py --out /tmp/fc/open --w 540 --h 960 --samples 10 --frames 66 \
    --lit 1 --ignite 14 --push-start 32 --cam macro
fi
python3 $REPO/studio/edits/emotional/key_logo.py /tmp/fc/logo_key.png
python3 $HERE/build.py /tmp/fc/silent.mp4 /tmp/fc/timeline.json
python3 $HERE/music.py /tmp/fc/timeline.json /tmp/fc/music.wav
ffmpeg -v error -y -i /tmp/fc/silent.mp4 -i /tmp/fc/music.wav -map 0:v -map 1:a -c:v libx264 -crf 20 -preset slow -maxrate 14M -bufsize 28M -profile:v high -pix_fmt yuv420p -r 25 -c:a aac -b:a 192k -ar 48000 \
  -shortest -movflags +faststart "$OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
echo "$OUT"
