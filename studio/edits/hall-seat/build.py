"""טיקטוק + רילס "ככה זה נראה מהכיסא באולם" · מהמונטאז' של ישראל (2026-12-07_israel-show-montage-hd.mp4, צילום אמיתי מהאולם, הוגדל ב-AI מ-360x640)
פריים 0 = שיגור מהקרש (flip B). 5 שוטים של 1.0–2.2 ש׳ על הביט של C03 (120 BPM). לולאה: ההכנה על הקרש ← השיגור שבפריים 0.
מוזיקה: C03 פיציקטו שובב (נדב) – לא עלה אף פעם. בלי סאונד האולם (יש בו מוזיקת מופע – לא מערבבים שתי מוזיקות).
שימוש: python3 -I build.py <out.mp4> [workdir]
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
SRC = f"{R}/media/incoming/2026-12-07_israel-show-montage-hd.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
MUS = f"{R}/studio/sound/cues/C03-playful-pizzicato.m4a"
OUT = sys.argv[1]; T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/hall"
W, H, FPS = 1080, 1920, 30
# (התחלה, פריימים, כרטיס) – כל התחלה אחרי קאט/דיזולב במקור (scene: 1.80, 2.30, 3.53, 7.83, 14.37; דיזולב 19.5→20.8)
# QA סבב 1 (7.75): המעופף קטן וב"כתם" צהוב של ההגדלה, פריים 0 עוד לפני השיגור, הפנים של המימ "מצויירות".
# תיקון: הוק מתחיל כשהמעופף כבר באוויר, punch-in ‏×1.25 על שוטי הקרש, מימ קצר יותר, גרעין עדין שמסתיר את מראה ה"ציור".
SEGS = [(21.00, 63, 1),   # המעופף כבר באוויר – סלטה (הוק)
        (7.93, 51, 0),    # מימ עם הכוסות
        (14.47, 30, 0),   # במה אדומה – אקרובטיקה
        (0.50, 38, 0),    # סלטה נוספת על הקרש
        (18.43, 58, 2)]   # ההכנה על הקרש ← חוזר לשיגור (לולאה)
CARDS = {0: [], 1: ["ככה זה נראה", "מהכיסא באולם"], 2: ["ואתם – באיזו", "שורה תשבו?"]}
GRADE = "eq=contrast=1.04:saturation=1.05,unsharp=3:3:-0.3"  # מרכך מעט את ה"ציור" של ההגדלה
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base")
n0 = 0; cardof = []; cuts = [0]
PUNCH = "crop=864:1536:108:230,"  # שוטי הקרש: ‏×1.25 (flip A נגמר ב-1.77 – לפני הקאט לקוביית הלד ב-1.80), הבמה במרכז, הקהל נשאר בתחתית
GRAIN = ",noise=alls=7:allf=t"
for i, (st, nf, c) in enumerate(SEGS):
    d = f"{T}/s{i}"; os.makedirs(d)
    pc = PUNCH if st in (21.00, 0.50, 18.43) else ""
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{st:.3f}", "-i", SRC, "-frames:v", str(nf), "-vf",
        f"{pc}scale={W}:{H}:flags=lanczos,fps={FPS},{GRADE}{GRAIN}", "-start_number", "0", f"{d}/%04d.png")
    fr = sorted(os.listdir(d)); assert len(fr) == nf, (i, len(fr))
    for j, x in enumerate(fr): shutil.move(f"{d}/{x}", f"{T}/base/{n0+j:04d}.png")
    cardof += [c] * nf; n0 += nf; cuts.append(n0)
N = n0; print("frames", N, "dur", N / FPS, "cuts", cuts)
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (46, 16, 72)
def layer(c):
    lay = Image.new("RGBA", (W, H)); bx = []
    if not CARDS[c]: return lay, bx
    f = ImageFont.truetype(FONT, 104, layout_engine=ImageFont.Layout.RAQM); d = ImageDraw.Draw(lay)
    for li, txt in enumerate(CARDS[c]):
        l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=9, direction="rtl")
        x = (W - 120 - (r - l)) / 2 - l; y = 290 + li * 124
        d.text((x, y), txt, font=f, fill=(GOLD if c == 2 else WHITE) + (255,), stroke_width=9, stroke_fill=INK + (255,), direction="rtl")
        bx.append((int(x + l), int(y + t), int(x + r), int(y + b)))
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh, bx
os.makedirs(f"{T}/out"); cache = {}
for fi in range(N):
    c = cardof[fi]
    if c not in cache: cache[c] = layer(c); print("card", c, cache[c][1])
    im = Image.open(f"{T}/base/{fi:04d}.png").convert("RGBA"); im.alpha_composite(cache[c][0]); im.convert("RGB").save(f"{T}/out/{fi:04d}.png")
dur = N / FPS
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", MUS,
    "-filter_complex", f"[1:a]atrim=0:{dur:.3f},afade=t=in:d=0.04,afade=t=out:st={dur-0.3:.3f}:d=0.3,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p",  # תקרת קצב: הגרעין מנפח את הקובץ (110MB ב-crf 17)
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", "-movflags", "+faststart", f"{T}/pre.mp4")
run("ffmpeg", "-v", "error", "-y", "-i", f"{T}/pre.mp4", "-c:v", "copy", "-af", "alimiter=limit=0.79:level=false:attack=1:release=20,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT)
print("ok")
