# סטורי תודה – סיום סבב חנוכה 12.12 (בקשת ישראל 15:14). צילום אמיתי מה-recap. מוזיקה: C48 (studio/sound/src/c48.py) נוספה אחרי הבילד.
import subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.abspath(__file__)) + "/../../.."
SRC = f"{R}/media/real/2026-12-12-0830-recap.mp4"; OUT = f"{R}/media/incoming/2026-12-12_thank-you-story.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"; W, H = 1080, 1920; T = "/tmp/tyb"; os.makedirs(T, exist_ok=True)
GOLD, WHITE, INK = (255, 205, 70), (255, 255, 255), (46, 16, 72)
segs = [(0.3, 2.7, 1.0), (12.2, 2.0, 1.0), (15.8, 1.1, 1.0), (17.1, 2.6, 1.5)]  # הסוף לפני כרטיס 'קופת תלאביב' שצרוב במקור (19.9)  # start, src len, slow factor
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
parts = []
for i, (st, ln, sl) in enumerate(segs):
    o = f"{T}/s{i}.mp4"
    ff("-ss", str(st), "-t", str(ln), "-i", SRC, "-an", "-vf", f"setpts={sl}*(PTS-STARTPTS),eq=contrast=1.06:saturation=1.15,fps=30",
       "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", o); parts.append(o)
open(f"{T}/l.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
ff("-f", "concat", "-safe", "0", "-i", f"{T}/l.txt", "-c", "copy", f"{T}/seq.mp4")
dur = round(sum(l * s for _, l, s in segs), 2)
def card(lines, path, y0, size=112, tags=False):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for li, (t, col) in enumerate(lines):
        f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
        l, tp, rr, b = d.textbbox((0, 0), t, font=f, stroke_width=10, direction="rtl")
        d.text(((W - (rr - l)) / 2 - l, y0 + li * int(size * 1.25)), t, font=f, fill=col + (255,), stroke_width=10, stroke_fill=INK + (255,), direction="rtl")
    if tags:
        f = ImageFont.truetype(FONT, 58)
        t = "@or_adam   @ahinoamporat"; l, tp, rr, b = d.textbbox((0, 0), t, font=f, stroke_width=6)
        d.text(((W - (rr - l)) / 2 - l, 1480), t, font=f, fill=WHITE + (255,), stroke_width=6, stroke_fill=INK + (255,))
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * .5))); sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); sh.save(path)
cards = [([("תודה לכל מי", GOLD), ("שהגיע!", GOLD)], 0.0, 2.7, 300, False),
         ([("סבב החנוכה של", WHITE), ("קרקס החלומות", GOLD), ("הסתיים", WHITE)], 2.7, 5.8, 280, False),
         ([("נתראה", GOLD), ("בהופעה הבאה!", GOLD)], 5.8, dur, 300, False)]  # ישראל 15:22: תיוג בלתי נראה – רק user_tags]
ins, fc, last = ["-i", f"{T}/seq.mp4"], [], "[0:v]"
for k, (ln, a, b, y0, tg) in enumerate(cards):
    p = f"{T}/c{k}.png"; card(ln, p, y0, tags=tg); ins += ["-loop", "1", "-t", f"{b - a:.2f}", "-i", p]
    fc.append(f"[{k+1}:v]format=rgba,fade=t=in:st=0:d=0.2:alpha=1,setpts=PTS-STARTPTS+{a}/TB[t{k}]")
    fc.append(f"{last}[t{k}]overlay=x=0:y='18*max(0,1-(t-{a})/0.2)':enable='between(t,{a},{b})':eof_action=pass[v{k}]"); last = f"[v{k}]"
ins += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
ff(*ins, "-filter_complex", ";".join(fc), "-map", last, "-map", f"{len(cards)+1}:a", "-t", str(dur), "-r", "30",
   "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart", OUT)
print("ok", OUT, dur)
