#!/usr/bin/env bash
# מיכל · סאונד בסגנון הטרנד ("while they're out partying btw" = נשימות קצובות) – נשימות מסונתזות, לא הצליל המקורי.
# הסאונד מהקלעים נשאר מתחת, וושש במעבר, "דינג" ניצוץ בכניסה לבמה (2.88 ש׳).
# שימוש: bash sound.sh <in.mp4> <out.mp4>
set -euo pipefail
IN=$1; OUT=$2
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
P=0.9   # נשימה כל 0.9 ש׳: שאיפה (בהירה) 0.45 ← נשיפה (עמומה) 0.45
ffmpeg -v error -y -i "$IN" -filter_complex "
anoisesrc=d=$D:c=pink:a=0.9:r=48000,bandpass=f=1400:w=1600,volume='if(lt(mod(t,$P),$P/2),pow(sin(PI*mod(t,$P)/($P/2)),2),0)':eval=frame[in];
anoisesrc=d=$D:c=brown:a=0.9:r=48000:seed=3,bandpass=f=700:w=900,volume='if(gte(mod(t,$P),$P/2),0.8*pow(sin(PI*(mod(t,$P)-$P/2)/($P/2)),2),0)':eval=frame[ex];
[in][ex]amix=inputs=2:normalize=0,volume=1.6,aformat=channel_layouts=stereo[br];
[0:a]volume=0.35[o];
[o][br]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ac 2 -shortest -movflags +faststart "$OUT"
