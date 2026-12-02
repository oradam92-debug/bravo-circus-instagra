#!/bin/bash
# סדרה מרגשת 2.12 – "הכירו את הלהקה" · מרנדר את שלושת הפרקים מאפס (ללא AI, ללא קלינג).
# קבצי ביניים ב-/tmp/emo. זמן: ~10 דק׳ על 2 ליבות.
set -e
R=/home/claude/bravo-circus-instagra; E=$R/studio/edits/emotional; SRC=$R/studio/real/bravo_v01.mov; I=$R/media/incoming
mkdir -p /tmp/emo
python3 $E/key_logo.py /tmp/emo/logo_key.png
# סלואו אמיתי מהצילום (minterpolate, 25fps -> 8x / 6x). v01 49.36-50.56 = רצועות, 27.08-28.64 = רשת
ffmpeg -v error -y -ss 49.36 -t 1.20 -i $SRC -an -vf "minterpolate=fps=200:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,setpts=8*PTS" -r 25 -c:v libx264 -crf 12 -pix_fmt yuv420p /tmp/emo/straps_slow.mp4
ffmpeg -v error -y -ss 27.08 -t 1.56 -i $SRC -an -vf "minterpolate=fps=150:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,setpts=6*PTS" -r 25 -c:v libx264 -crf 12 -pix_fmt yuv420p /tmp/emo/net_slow.mp4
# מוזיקה: OUT TOTAL PAD_START PAD_END PAD_TEMPO OUTRO_AT  (TOTAL/T_LOGO מ: build_emotional.py <piece> --plan x)
python3 $E/music_bed.py /tmp/emo/a_net.wav 15.82 25.0 32.0 0.55 10.9
python3 $E/music_bed.py /tmp/emo/a_straps.wav 15.9 36.0 42.5 0.55 11.0
python3 $E/music_bed.py /tmp/emo/a_ahinoam.wav 17.3 0.3 4.2 0.28 12.4
python3 $E/build_emotional.py straps  $I/2026-12-02_meet-cast-straps.mp4  /tmp/emo/a_straps.wav
python3 $E/build_emotional.py net     $I/2026-12-02_meet-cast-net.mp4     /tmp/emo/a_net.wav
python3 $E/build_emotional.py ahinoam $I/2026-12-02_meet-cast-ahinoam.mp4 /tmp/emo/a_ahinoam.wav
