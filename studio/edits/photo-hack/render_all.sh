#!/bin/bash
# הרכבה מלאה: וידאו (build.py) + סאונד (music.py) → mux (H.264/AAC, faststart). רינדורי התלת מימד: render_3d.sh
set -e
D=$(dirname "$0"); OUT=${1:-/tmp/ph/out.mp4}
python3 $D/build.py /tmp/ph/video.mp4
python3 $D/music.py /tmp/ph/video.mp4.json /tmp/ph/music.wav
ffmpeg -v error -y -i /tmp/ph/video.mp4 -i /tmp/ph/music.wav -map 0:v -map 1:a -c:v libx264 -crf 19 -maxrate 14M -bufsize 20M -preset slow \
  -pix_fmt yuv420p -r 25 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -A12 Summary | grep -E "I:|Peak:"
