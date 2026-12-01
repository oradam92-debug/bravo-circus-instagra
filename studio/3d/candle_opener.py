"""יונתן · VFX – מרכיב פתיח תלת מימד (אביב) לפני פרק נרות קיים. לשני הצוותים.

אינסטגרם (ברירת מחדל):
  פתיח 1.6 ש׳ (הנר החדש נדלק בפריים 18 = 0.72 ש׳, על ה"דינג" של מיכל ב-0.7) ← חיתוך לפרק מ-1.6 ש׳.
  פסקול: הפרק המקורי כולו, בלי שינוי. אורך זהה למקור.
  python3 studio/3d/candle_opener.py N OPENER.mp4 media/incoming/2026-12-01_candle-N.mp4 OUT.mp4

טיקטוק (--tiktok IG_EPISODE):
  פרק הטיקטוק קצר (5.3 ש׳, צילום אמיתי) – לא חותכים ממנו. פתיח 1.6 ש׳ + הפרק כולו.
  סאונד הפתיח = 1.6 השניות הראשונות של פרק האינסטגרם (מוזיקה + דינג), דעיכה קצרה, ואז הסאונד של הטיקטוק.
  python3 studio/3d/candle_opener.py N OPENER.mp4 media/tiktok/real/candle-N.mp4 OUT.mp4 --tiktok media/incoming/2026-12-01_candle-N.mp4

כותרת "נר N מתוך 8" באותו מיקום וגודל כמו בפרק (נמדד), Secular One – שירה.
"""
import argparse, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("n", type=int); ap.add_argument("opener"); ap.add_argument("episode"); ap.add_argument("out")
ap.add_argument("--tiktok", metavar="IG_EPISODE", help="מצב טיקטוק: מקור הסאונד לפתיח")
ap.add_argument("--title-y", type=float, help="מרכז הכותרת בפתיח (ברירת מחדל: כמו בפרק). אינסטגרם: פרקים 7–8 ‏299;"
                " פרק 4 – הכותרת בפרק באמצע המסך (y≈878) ובפתיח היא נשארת למעלה כדי לא לכסות את החנוכייה")
a = ap.parse_args()

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(ROOT, "brand/fonts/SecularOne-Regular.ttf")
CUT = 1.6
# (רוחב טקסט, מרכז x, מרכז y, עובי קו, צבע קו) – נמדדו מפריימים של הפרקים; בטיקטוק y=440 ולא 590 כדי לא לעלות על השמש בתלת מימד
STYLE = list({"ig": (492, 540, 308.5, 7, (60, 10, 80)), "tt": (338, 537, 440, 5, (25, 20, 22))}[("tt" if a.tiktok else "ig")])
if a.title_y:
    STYLE[2] = a.title_y

tmp = tempfile.mkdtemp()
title = os.path.join(tmp, "title.png")
img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
text = f"נר {a.n} מתוך 8"
f = ImageFont.truetype(FONT, 120, layout_engine=ImageFont.Layout.RAQM)
b = d.textbbox((0, 0), text, font=f, direction="rtl")
f = ImageFont.truetype(FONT, int(120 * STYLE[0] / (b[2] - b[0])), layout_engine=ImageFont.Layout.RAQM)
b = d.textbbox((0, 0), text, font=f, direction="rtl")
d.text((STYLE[1] - (b[0] + b[2]) / 2, STYLE[2] - (b[1] + b[3]) / 2), text, font=f, fill=(255, 255, 253),
       stroke_width=STYLE[3], stroke_fill=STYLE[4], direction="rtl")
img.save(title)

OP = (f"[0:v]scale=1080:1920:flags=lanczos,fps=25,trim=0:{CUT},setpts=PTS-STARTPTS,"
      f"noise=alls=4:allf=t,format=yuv420p[op0];[op0][2:v]overlay=0:0,format=yuv420p,setsar=1[op];")
if not a.tiktok:
    fc = OP + f"[1:v]trim=start={CUT},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[ep];[op][ep]concat=n=2:v=1:a=0[v]"
    inputs = ["-i", a.opener, "-i", a.episode, "-loop", "1", "-t", str(CUT), "-i", title]
    amap = ["-map", "1:a", "-c:a", "copy"]
else:
    fc = (OP + "[1:v]fps=25,format=yuv420p,setsar=1[ep];[op][ep]concat=n=2:v=1:a=0[v];"
          f"[3:a]atrim=0:{CUT},asetpts=PTS-STARTPTS,afade=t=out:st={CUT - 0.15}:d=0.15,aresample=48000[a0];"
          "[1:a]aresample=48000,asetpts=PTS-STARTPTS[a1];[a0][a1]concat=n=2:v=0:a=1,alimiter=limit=0.79:level=false[a]")  # ‎-2 dBFS – גם אם המקור חם
    inputs = ["-i", a.opener, "-i", a.episode, "-loop", "1", "-t", str(CUT), "-i", title, "-i", a.tiktok]
    amap = ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", fc, "-map", "[v]", *amap,
                "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-r", "25", "-movflags", "+faststart", a.out], check=True)
print(a.out)
