#!/bin/bash
# אביב · נרות 2–8: רינדור אחד לכל ערב = פתיח (הנר החדש נדלק + דחיפה אל הלהבה) + סגיר (הפריים הרחב, כל הנרות של הערב דולקים).
# ממשיך מאיפה שנעצר (מנות של 6 פריימים; מנה שהפריים האחרון שלה קיים – מדולגת).
# שימוש: bash render_3d.sh 2 3 4 ...
REPO=/home/claude/bravo-circus-instagra
FR=54; IGN=8; PUSH=34; LAST=${LAST:-54}   # LAST=33: רק הפריים הרחב (בלי הדחיפה) – לערבים שלא משתמשים בדחיפה
declare -A ARGS=(
 [2]="--az -16 --elev 0.62 --bokeh-seed 21 --warm 0.33"
 [3]="--az 14 --elev 0.45 --bokeh-seed 33 --warm 0.5"
 [4]="--az -6 --elev 0.80 --bokeh-seed 44 --warm 0.15"
 [5]="--az 20 --elev 0.36 --bokeh-seed 55 --warm 0.33"
 [6]="--az -22 --elev 0.60 --bokeh-seed 66 --warm 0.6"
 [7]="--az 8 --elev 0.70 --bokeh-seed 77 --warm 0.4"
 [8]="--az 0 --elev 0.58 --bokeh-seed 88 --warm 0.45 --drift 10"
)
for N in "$@"; do
  OUT=/tmp/candles/3d/n$N; mkdir -p $OUT
  for ((s=1; s<=LAST; s+=6)); do
    e=$((s+5)); [ $e -gt $LAST ] && e=$LAST
    [ -f $OUT/f_$(printf %04d $e).png ] && continue
    python3 $REPO/studio/3d/hanukkiah.py --out $OUT --w 540 --h 960 --samples 10 --frames $FR \
      --lit $N --ignite $IGN --push-start $PUSH --cam hero --dist 2.6 ${ARGS[$N]} --range $s $e >> $OUT/render.log 2>&1
    echo "n$N $s-$e $(date +%H:%M)"
  done
  echo "DONE n$N"
done
