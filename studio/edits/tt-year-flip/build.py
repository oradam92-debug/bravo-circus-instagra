"""טיקטוק "היפוך שנה" (27.12 · טרנד "Year flip 2026 → 2027" – תבנית שנה חדשה שבה "2026" מתהפך ל-"2027";
media.io, אוסף תבניות CapCut לשנה החדשה 2027).
הגרסה שלנו: בלי תבנית – ההיפוך הוא סלטה אמיתית. הספרה האחרונה מסתובבת יחד עם הגוף של האקרובט (סיבוב מלא, נגד כיוון השעון),
ובשיא, כשהוא הפוך, ה-6 מתחלף ל-7. בנחיתה – "2027". אחר כך הקפאה על הנחיתה והשאלה "באיזה ציון תנחתו בשנה החדשה?".
100% צילום אמיתי מהמופע: v03-promo-master ‏52.86–54.26 (אקרובט בחליפה לבנה על כדור, סלטה לאחור, 36 פריימים), הקפאה על פריים הנחיתה.
אין קהל בשוט (טווחי הקהל ב-v03: ‏40.5–42.3, ‏43.9–45.5, ‏55.9–57.0). אין טקסט צרוב בקטע.
קלינג 0, אין AI. מוזיקה: C64 של נדב (studio/sound/src/c64.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir> [freeze_index]
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V3 = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS, T = sys.argv[1:4]
FRZ = int(sys.argv[4]) if len(sys.argv) > 4 else 35          # אינדקס פריים הנחיתה להקפאה (32–35)
W, H, FPS, CX = 1080, 1920, 25, 520
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (20, 12, 30)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out"); os.makedirs(f"{T}/src")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "52.855", "-i", V3, "-an", "-vf", "trim=start_frame=0:end_frame=36,setpts=PTS-STARTPTS",
                "-start_number", "0", f"{T}/src/%03d.png"], check=True)
src = [ImageEnhance.Contrast(ImageEnhance.Color(Image.open(f"{T}/src/{p}").convert("RGB")).enhance(1.05)).enhance(1.04)
       for p in sorted(os.listdir(f"{T}/src"))]
assert len(src) == 36, len(src)
def f(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
def shadow(lay, a=.6, r=12):
    sh = Image.new("RGBA", lay.size); sh.putalpha(lay.getchannel("A").point(lambda v: int(v*a)))
    sh = sh.filter(ImageFilter.GaussianBlur(r)); sh.alpha_composite(lay); return sh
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
# --- הספרות: כל ספרה כתמונה נפרדת, כדי שהאחרונה תוכל להסתובב סביב המרכז שלה ---
DS, CELL = 230, 300
def digit(ch, col=GOLD):
    im = Image.new("RGBA", (CELL, CELL)); d = ImageDraw.Draw(im); fn = f(DS)
    l, tp, r, b = d.textbbox((0, 0), ch, font=fn, stroke_width=14)
    d.text((CELL/2 - (r - l)/2 - l, CELL/2 - (b - tp)/2 - tp), ch, font=fn, fill=col + (255,), stroke_width=14, stroke_fill=INK + (255,))
    return im
G = {c: digit(c) for c in "20267"}
ADV = 150                                                           # מרחק בין מרכזי הספרות
NY = 395                                                            # מרכז אנכי של המספר (y ‏245–545 כולל קו מתאר)
def number(last, ang=0.0, scale=1.0, glow=0.0):
    lay = Image.new("RGBA", (W, H))
    xs = [CX - 1.5*ADV + k*ADV for k in range(4)]                   # "2026" משמאל לימין – מספר, לא עברית
    for k, ch in enumerate("202" + last):
        g = G[ch]
        if k == 3 and ang: g = g.rotate(ang, Image.BICUBIC)        # נגד כיוון השעון – כמו הגוף בסלטה
        if scale != 1.0:
            s = int(CELL*scale); g = g.resize((s, s), Image.LANCZOS)
            cx = CX + (xs[k] - CX)*scale
        else: cx = xs[k]
        lay.alpha_composite(g, (int(cx - g.width/2), int(NY - g.height/2)))
    out = shadow(lay, .7, 14)
    if glow:
        gl = Image.new("RGBA", (W, H), GOLD + (0,)); gl.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v*glow)))
        gl.alpha_composite(out); out = gl
    return out
def put(im, *lays):
    im = im.convert("RGBA")
    for lay in lays: im.alpha_composite(lay)
    return im.convert("RGB")
def view(im, x, y, z): return im.transform((W, H), Image.AFFINE, (1/z, 0, x, 0, 1/z, y), Image.BICUBIC)
def ang_at(i):                                                      # 0° ב-8 (עומד), ‏180° ב-20 (הפוך), ‏360° ב-32 (נחיתה)
    if i <= 8 or i >= 32: return 0.0
    return 360.0*(i - 8)/24
SUB = line("איך הופכים שנה?", 560, 92, WHITE)
DONE = line("ככה הופכים שנה", 575, 100, WHITE, box=True)
Q1 = line("ואתם?", 250, 120, GOLD, box=True)
Q2 = line("באיזה ציון תנחתו", 420, 96, WHITE)
Q3 = line("בשנה החדשה?", 530, 96, WHITE)
Q4 = line("ענו במספר אחד", 650, 76, GOLD)
out = []
for i, im in enumerate(src):                                        # 0–35 הסלטה
    a = ang_at(i); last = "6" if (i < 20) else "7"
    lays = []
    if i >= 32:                                                     # נחיתה: "2027" קופץ
        k = i - 32; lays.append(number("7", 0, 1.0 + .3*max(0, 1 - k/4), glow=max(0, .9 - .2*k)))
        if i <= 33: im = ImageEnhance.Brightness(im).enhance(1.18 - .09*(i - 32))
    else:
        lays.append(number(last, a))
    if i <= 10: lays.append(SUB)
    out.append(put(im, *lays))
# הקפאה על פריים הנחיתה, זום איטי לאורך כל הסוף (36–129)
fr = src[FRZ]; FX, FY = 520, 1150
N2 = 130 - 36
for j in range(N2):
    z = 1.0 + .08*(j/(N2 - 1))**.9; im = view(fr, FX*(1 - 1/z), FY*(1 - 1/z), z)
    if j < 24:                                                      # 36–59 "2027" + "ככה הופכים שנה"
        out.append(put(im, number("7", 0, 1.0, glow=.15), DONE))
    else:                                                           # 60–129 השאלה, התמונה מוחשכת קלות
        k = j - 24; im = ImageEnhance.Brightness(im).enhance(1 - .25*min(1, k/6))
        lays = [Q1] + ([Q2] if k >= 5 else []) + ([Q3] if k >= 9 else []) + ([Q4] if k >= 16 else [])
        out.append(put(im, *lays))
print("frames", len(out)); assert len(out) == 130
for i, im in enumerate(out): im.save(f"{T}/out/{i:03d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%03d.png", "-i", MUS, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-t", f"{len(out)/25:.2f}", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
