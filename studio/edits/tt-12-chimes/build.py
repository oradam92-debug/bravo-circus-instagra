"""טיקטוק "12 צלצולים" (26.12 · טרנד "12 Grapes at Midnight" – New Engen, מדריך שנה חדשה, + מכניקת "חיתוך על הביט" של
"Sunshine Moonlight Good Times Boogie slideshow" – Virlo, Fresh, ‏×22 בשבוע).
הטרנד: בחצות אוכלים 12 ענבים, אחד לכל צלצול. הגרסה שלנו: 12 צלצולים של שעון = 12 רגעים אמיתיים מהמופע, קאט על כל צלצול,
מונה גדול 1…12 ושורת 12 "ענבים" שמתמלאת. בסוף התמונה קופאת על המעופף הצהוב: "איזה צלצול לוקחים איתכם לשנה החדשה?".
100% צילום אמיתי מהמופע (v03-promo-master, רק קטעים בלי טקסט צרוב), רק הבמה, בלי קהל:
  הוק  v03 2.12–3.44 – המכשף על רקע אדום (33 פריימים)
  1  3.60 אקרובטית מול השער · 2  23.56 רקדנית עם דגל · 3  26.12 זברות על קביים · 4  28.80 ליצני הדליים
  5  30.40 ג'אגלינג UV · 6  31.40 הצמד הצהוב · 7  36.20 רקדן על קביים · 8  38.20 ג'אגלר לבן
  9  47.70 שפיכת הדלי · 10  37.20 במה רחבה – כל הלהקה (האקרובטית על החבל ב-49.50 נפסלה: המונה כיסה אותה) · 11  50.64 אחינומי עם גיטרה · 12  19.36 המעופף הצהוב
  (12 פריימים לכל צלצול = 0.48 ש׳ = פעמה ב-125 BPM) + הקפאה על 19.76 (הפריים החד ביותר באוויר) עם זום איטי (60) – מוקטנת על רקע מטושטש של עצמה.
  טווחי הקהל ב-v03 (40.5–42.3, ‏43.9–45.5, ‏55.9–57.0) לא נכנסו.
קלינג 0, אין AI. מוזיקה: C63 של נדב (studio/sound/src/c63.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V3 = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS, CX = 1080, 1920, 25, 520
GOLD, WHITE, INK, GRAPE = (246, 200, 76), (255, 255, 255), (20, 12, 30), (150, 70, 200)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
def grab(name, t0, n):
    d = f"{T}/{name}"; os.makedirs(d)
    vf = f"trim=start_frame=0:end_frame={n},setpts=PTS-STARTPTS"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0 - .005:.3f}", "-i", V3, "-an", "-vf", vf, "-start_number", "0", f"{d}/%03d.png"], check=True)
    o = []
    for p in sorted(os.listdir(d)):
        im = Image.open(f"{d}/{p}").convert("RGB"); o.append(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.05)).enhance(1.04))
    return o
CH = [3.60, 23.56, 26.12, 28.80, 30.40, 31.40, 36.20, 38.20, 47.70, 37.20, 50.64, 19.36]
hook = grab("hook", 2.12, 33)
clips = [grab(f"c{k+1:02d}", t, 12) for k, t in enumerate(CH)]
freeze = grab("frz", 19.76, 1)[0]
assert len(hook) == 33 and all(len(c) == 12 for c in clips)
def f(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
def shadow(lay):
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v*.6)))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(lay); return sh
def line(t, y, size, col, maxw=780, box=False):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); s = size
    while True:
        kw = dict(font=f(s), direction="rtl", stroke_width=max(6, s//12)); l, tp, r, b = d.textbbox((0, 0), t, **kw)
        if r - l <= maxw: break
        s -= 4
    x = CX - (r - l)/2 - l
    if box: d.rounded_rectangle((x + l - 34, y + tp - 22, x + r + 34, y + b + 22), 36, fill=INK + (190,))
    d.text((x, y), t, fill=col + (255,), stroke_fill=INK + (255,), **kw)
    return shadow(lay)
def counter(k):                                                   # מונה גדול בעיגול זהב
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); r = 112; cy = 1250
    d.ellipse((CX - r, cy - r, CX + r, cy + r), fill=INK + (200,), outline=GOLD + (255,), width=10)
    t = str(k); fn = f(150 if k < 10 else 128); l, tp, rr, b = d.textbbox((0, 0), t, font=fn)
    d.text((CX - (rr - l)/2 - l, cy - (b - tp)/2 - tp), t, font=fn, fill=GOLD + (255,))
    return shadow(lay)
def grapes(filled, y=1430):                                       # 12 "ענבים" – מתמלאים מימין לשמאל
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); r, gap = 22, 54
    x0 = CX + gap*5.5
    for i in range(12):
        x = x0 - i*gap
        if i < filled:
            d.ellipse((x - r, y - r, x + r, y + r), fill=GRAPE + (255,), outline=INK + (255,), width=4)
            d.ellipse((x - r*.55, y - r*.6, x - r*.1, y - r*.15), fill=(230, 200, 255, 220))
        else:
            d.ellipse((x - r, y - r, x + r, y + r), fill=INK + (120,), outline=WHITE + (200,), width=4)
    return shadow(lay)
def put(im, *lays):
    im = im.convert("RGBA")
    for lay in lays: im.alpha_composite(lay)
    return im.convert("RGB")
def view(im, x, y, z): return im.transform((W, H), Image.AFFINE, (1/z, 0, x, 0, 1/z, y), Image.BICUBIC)
H1 = line("בספרד: 12 ענבים בחצות", 1070, 92, WHITE)
H2 = line("אצלנו: 12 צלצולים", 1210, 112, GOLD, box=True)
CNT = [counter(k) for k in range(1, 13)]; GR = [grapes(k) for k in range(13)]
M1 = line("חצות!", 330, 140, GOLD, box=True)
Q1 = line("איזה צלצול", 240, 104, GOLD, box=True)
Q2 = line("לוקחים איתכם לשנה החדשה?", 385, 84, WHITE)
Q3 = line("ענו במספר אחד", 490, 74, GOLD)
out = []
for j, im in enumerate(hook):                                    # 0–32 הוק (המכשף, תנועה מהפריים הראשון)
    out.append(put(im, H1, H2, *([GR[0]] if j >= 14 else [])))
for k, c in enumerate(clips):                                    # 33–176 צלצול בכל קאט
    for im in c:
        if k == 9: im = view(im, 82, 0, 1.18)                      # במה רחבה: זום מעוגן למעלה – גבות הראש של הקהל בתחתית יוצאים מהפריים
        out.append(put(im, CNT[k], GR[k + 1]))
# הקפאה: הפריים מוקטן ל-0.86 ויורד 260 פ׳ על רקע מטושטש של עצמו, כדי שהשאלה למעלה לא תכסה את הראש של המעופף
bg = freeze.resize((int(W*1.3), int(H*1.3)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(28))
bg = ImageEnhance.Brightness(bg.crop(((bg.width - W)//2, (bg.height - H)//2, (bg.width - W)//2 + W, (bg.height - H)//2 + H))).enhance(.6)
fg = freeze.resize((int(W*.86), int(H*.86)), Image.LANCZOS); bg.paste(fg, ((W - fg.width)//2, 260)); freeze = bg
FX, FY = 540, 980                                                # הזום נשאר על המעופף
for j in range(60):                                              # 177–236 הקפאה + השאלה
    z = 1.0 + .07*min(1, j/56)**.8; im = view(freeze, FX*(1 - 1/z), FY*(1 - 1/z), z)
    if j < 12: out.append(put(im, M1))
    else: out.append(put(im, Q1, *([Q2] if j >= 18 else []), *([Q3] if j >= 25 else [])))
print("frames", len(out)); assert len(out) == 237
for i, im in enumerate(out): im.save(f"{T}/out/{i:03d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%03d.png", "-i", MUS, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-t", f"{len(out)/25:.2f}", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
