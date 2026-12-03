#!/bin/bash
# אביב · תלת מימד לטרנד "ככה מצלמים את החנוכייה" (3.12). שני רינדורים מאותה מצלמה קבועה:
#  A = אור החדר דולק (still, ‏1080×1920) – "התמונה השטוחה"
#  D = אור החדר כבוי, רק הנרות (17 פריימים להבהוב, הלוך-חזור, ‏720×1280, ‏exposure +1.5) – ממנו נגזרים בעריכה גם "החשיפה האוטומטית" וגם "אחרי הורדת חשיפה"
# נר ראשון: השמש + הנר הימני (מנקודת מבט הצופה) – --lit 1
set -e
REPO=/home/claude/bravo-circus-instagra; OUT=${1:-/tmp/ph/3d}
R="python3 $REPO/studio/3d/hanukkiah.py --set room --cam room --lit 1 --flame-energy 6"
$R --room-light 0.6 --w 1080 --h 1920 --samples 16 --out $OUT/A
$R --room-light 0 --exposure 1.5 --w 720 --h 1280 --samples 10 --frames 17 --out $OUT/D
