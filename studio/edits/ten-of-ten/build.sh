#!/usr/bin/env bash
# "הרגע הזה? 10/10" – טרנד 3.12 #1 · שוט אחד רציף מהקרש (v01 42.36–43.00), בלי AI, בלי קלינג
# שימוש: bash studio/edits/ten-of-ten/build.sh <out.mp4>
set -euo pipefail
R=/home/claude/bravo-circus-instagra
E=$R/studio/edits/ten-of-ten
SRC=$R/media/tiktok/real/promo-full-60s.mp4   # = v01 (1080x1920, 25fps)
OUT=${1:-$E/out.mp4}
T=$(mktemp -d)

# 1) וידאו: 42.36–43.00 במהירות רגילה (פריימים מקוריים בלבד – minterpolate יצר רוחות רפאים בפגיעה בקרש, נפסל)
#    → עצירה על 43.00 (פריים מקורי, המעופף בשיא הפתיחה) 3.8 ש׳ עם דחיפה 1.00→1.04
ffmpeg -v error -y -ss 40 -t 4 -i "$SRC" -an -c:v libx264 -crf 10 -preset veryfast -g 1 "$T/src.mp4"
ffmpeg -v error -y -ss 3.00 -i "$T/src.mp4" -frames:v 1 "$T/still.png"
ffmpeg -v error -y -i "$T/src.mp4" -loop 1 -t 3.8 -framerate 25 -i "$T/still.png" -filter_complex "
[0:v]trim=start=2.36:end=3.00,setpts=PTS-STARTPTS,fps=25[a];
[1:v]scale=2160:3840,zoompan=z='1+0.04*on/95':x='iw*0.62-iw/zoom*0.62':y='ih*0.36-ih/zoom*0.36':d=1:s=1080x1920:fps=25,trim=end=3.8,setpts=PTS-STARTPTS[c];
[a][c]concat=n=2:v=1,format=yuv420p[v]" -map "[v]" -c:v libx264 -crf 12 -preset veryfast "$T/base.mp4"

# 2) שכבת טקסט (Pillow + raqm, Secular One)
python3 "$E/overlay.py" "$T/ov" "$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 "$T/base.mp4")"

# 3) סאונד – מוזיקת המופע בלבד (v01): מצע 19.50 (אחרי הקריין) עד העצירה, ובעצירה – המכה + האקורד המסיים 55.38
FREEZE=1.44   # כניסת 10/10 (0.8 ש׳ אחרי העצירה)
ffmpeg -v error -y -i "$SRC" -filter_complex "
[0:a]atrim=start=19.50:end=$(python3 -c "print(19.50+$FREEZE+0.02)"),asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:d=0.15,afade=t=out:st=$(python3 -c "print($FREEZE-0.02)"):d=0.04[x];
[0:a]atrim=start=55.38:end=58.90,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=2.3:d=1.2[y];
[x][y]concat=n=2:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]" -map "[aout]" -t 4.44 "$T/mix.wav"

# 4) הרכבה
ffmpeg -v error -y -i "$T/base.mp4" -framerate 25 -i "$T/ov/%04d.png" -i "$T/mix.wav" -filter_complex "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -profile:v high -crf 17 -preset slow -pix_fmt yuv420p -r 25 -c:a aac -b:a 192k -ar 48000 -ac 2 -shortest -movflags +faststart "$OUT"
rm -rf "$T"
echo "$OUT"
