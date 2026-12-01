"""יונתן · VFX – מרכיב פתיח תלת מימד (אביב) לפני פרק נרות קיים.

וידאו: פתיח (1.6 ש׳, הנר החדש נדלק בפריים 18 = 0.72 ש׳, יחד עם ה"דינג" של מיכל ב-0.7)
       ← חיתוך לפרק המקורי מ-1.6 ש׳. אודיו: הפסקול המקורי של הפרק כולו, בלי שינוי (סנכרון נשמר).
כותרת "נר N מתוך 8" בדיוק כמו בפרק (Secular One, לבן עם קו סגול) – שירה.
הרצה: python3 studio/3d/candle_opener.py N OPENER.mp4 EPISODE.mp4 OUT.mp4
"""
import subprocess, sys, tempfile, os
from PIL import Image, ImageDraw, ImageFont

n, opener, episode, out = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(ROOT, "brand/fonts/SecularOne-Regular.ttf")
CUT = 1.6

tmp = tempfile.mkdtemp()
title = os.path.join(tmp, "title.png")
img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
text = f"נר {n} מתוך 8"
size = 120
f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
# מכיילים לרוחב הכותרת בפרק (492 פיקסלים, 292–784)
w = d.textbbox((0, 0), text, font=f, direction="rtl", features=["-liga"])
size = int(size * 492 / (w[2] - w[0])); f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
b = d.textbbox((0, 0), text, font=f, direction="rtl")
x = 540 - (b[0] + b[2]) / 2; y = 308.5 - (b[1] + b[3]) / 2
d.text((x, y), text, font=f, fill=(255, 255, 253), stroke_width=7, stroke_fill=(60, 10, 80), direction="rtl")
img.save(title)

fc = (f"[0:v]scale=1080:1920:flags=lanczos,fps=25,trim=0:{CUT},setpts=PTS-STARTPTS,"
      f"noise=alls=4:allf=t,format=yuv420p[op];"
      f"[op][2:v]overlay=0:0,format=yuv420p[opt];"
      f"[1:v]trim=start={CUT},setpts=PTS-STARTPTS,format=yuv420p[ep];"
      f"[opt][ep]concat=n=2:v=1:a=0[v]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", opener, "-i", episode, "-loop", "1", "-t", str(CUT), "-i", title,
                "-filter_complex", fc, "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "slow",
                "-r", "25", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
print(out)
