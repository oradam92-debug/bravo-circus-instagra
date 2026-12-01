#!/usr/bin/env bash
# רינדור מחדש של כל תוצרי התלת-מימד של 2.12 (יונתן/עמית/ליאור). דורש bpy 5.x, ffmpeg, Pillow+raqm.
# זמנים (2 ליבות CPU, Cycles, 20 דגימות + denoise): פתיח ~26 דק׳, סגיר ~32 דק׳, קמע ~15 דק׳, קומפוזיטינג ~2 דק׳ לכל אחד.
# בדיקה מהירה: python3 studio/3d/dreamcatcher_sting.py intro /tmp/t 0.25 12 8   (270x480, כל פריים שמיני)
set -euo pipefail
cd "$(dirname "$0")/../.."
W=${W:-/tmp/3d}; mkdir -p "$W"
python3 studio/3d/dreamcatcher_sting.py intro "$W/intro" 1.0 20
python3 studio/3d/dreamcatcher_sting.py outro "$W/outro" 1.0 20
python3 studio/3d/sting_composite.py intro "$W/intro" "$W/out"     # -> intro.mp4, intro_alpha.mov (ProRes 4444), intro_alpha.webm
python3 studio/3d/sting_composite.py outro "$W/outro" "$W/out"
python3 studio/3d/mascot_notzi.py "$W/mascot" 1080 24
python3 studio/3d/mascot_export.py "$W/mascot" "$W/out"            # -> notzi.mp4 / .gif / _alpha.webm / _png_720.zip
# להדביק לרילס:  studio/3d/apply_sting.sh intro|outro "$W/out/intro.mp4" REEL.mp4 OUT.mp4
