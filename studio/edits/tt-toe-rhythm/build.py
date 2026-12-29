"""טיקטוק "משחק קצב לבהונות" (29.12 · טרנד "Curl your toes rhythm game" – Virlo, Fresh, 64 יוצרים, נראה לראשונה ~22.12).
הטרנד: משחק קצב – מכווצים את הבהונות בכל פעם שהתו נוחת על הביט. הגרסה שלנו (בלי צליל הטרנד): משחק קצב על הרגליים של אמן הרולה-בולה,
עם מסלול תווים בצד שמאל ו"בום" על כל פגיעה. שלוש רמות שהולכות ומאיצות – וברמה 3 גם האמן עצמו יורד מהקרש.
100% צילום אמיתי מהמופע, רק הבמה, בלי קהל:
  A v04-naked פריימים 353–397 (רגליים בגרביים מפוספסות על הקרש, 45 פר׳) – רמה 1
  B v03-promo-master פריימים 1282–1309 (רולה-בולה רחב, 28) – רמה 2 · C 1310–1320 (11) – רמה 3, יורד מהקרש
  D v04 397←353 (הרגליים בהיפוך, 45) – "אפילו הוא לא עבר את רמה 3" · E v03 1320←1282 (חוזר לקרש בהיפוך, 39) – השאלה
טקסט בשוט הרחב יושב נמוך (y≈1240–1480) כדי לא לכסות את הפנים של האמן. החיתוכים: 1.80 · 2.92 · 3.36 · 5.16; סוף 6.72 ש׳ (168 פריימים). קלינג 0, אין AI. מוזיקה: C66 של נדב (studio/sound/src/c66.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import math, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V3 = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"; V4 = f"{R}/studio/real/2026-12-15_bravo-v04-naked.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS, CX = 1080, 1920, 25, 520
GOLD, WHITE, INK, RED = (246, 200, 76), (255, 255, 255), (20, 12, 30), (240, 80, 80)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
def grab(name, src, f0, f1):
    d = f"{T}/{name}"; os.makedirs(d)
    vf = f"select='between(n,{f0},{f1})',scale={W}:{H}:flags=lanczos,setsar=1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-an", "-vf", vf, "-vsync", "0", "-start_number", "0", f"{d}/%03d.png"], check=True)
    o = []
    for p in sorted(os.listdir(d)):
        im = Image.open(f"{d}/{p}").convert("RGB"); o.append(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.05)).enhance(1.04))
    assert len(o) == f1 - f0 + 1, (name, len(o)); return o
FEET = grab("feet", V4, 353, 397); WIDE = grab("wide", V3, 1282, 1320)
def fo(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
def shadow(lay):
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v*.6)))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(lay); return sh
def line(t, y, size, col, maxw=800, box=False, cx=CX, rot=0):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); s = size
    while True:
        kw = dict(font=fo(s), direction="rtl", stroke_width=max(6, s//12)); l, tp, r, b = d.textbbox((0, 0), t, **kw)
        if r - l <= maxw: break
        s -= 4
    x = cx - (r - l)/2 - l
    if box: d.rounded_rectangle((x + l - 34, y + tp - 22, x + r + 34, y + b + 22), 36, fill=INK + (195,))
    d.text((x, y), t, fill=col + (255,), stroke_fill=INK + (255,), **kw)
    if rot: lay = lay.rotate(rot, center=(cx, y + (tp + b)/2), resample=Image.BICUBIC)
    return shadow(lay)
LX, Y0, YH, RR = 175, 700, 1180, 64            # מסלול התווים: x, התחלה, טבעת הפגיעה, רדיוס
HITS = [(.48, .48), (.96, .48), (1.44, .48), (2.04, .30), (2.28, .30), (2.52, .30), (2.76, .30)] + [(t, .16) for t in (2.96, 3.04, 3.12, 3.20, 3.28)]
def lane(t):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((LX - 52, Y0 - 70, LX + 52, YH + 20), 52, fill=INK + (120,))
    flash = max([0] + [1 - (t - h)/.12 for h, _ in HITS if 0 <= t - h < .12])
    rr = RR + 18*flash
    d.ellipse((LX - rr, YH - rr, LX + rr, YH + rr), outline=(GOLD if flash == 0 else WHITE) + (255,), width=10 + int(6*flash))
    for h, tr in HITS:
        if 0 < h - t <= tr:
            yy = YH - (h - t)/tr*(YH - Y0); r = 44
            d.ellipse((LX - r, yy - r, LX + r, yy + r), fill=GOLD + (255,), outline=INK + (255,), width=6)
            d.ellipse((LX - 14, yy - 14, LX + 14, yy + 14), fill=INK + (255,))
    lay = shadow(lay)
    if flash > .3: lay.alpha_composite(line("בום!", YH - 80, 92, WHITE, cx=LX + 250))
    return lay
def put(im, *lays):
    im = im.convert("RGBA")
    for lay in lays: im.alpha_composite(lay)
    return im.convert("RGB")
H1 = line("כווצו את הבהונות", 270, 100, GOLD, box=True)
H2 = line("על כל בום", 410, 96, WHITE)
L1 = line("רמה 1", 540, 84, WHITE)
L2 = line("רמה 2", 1300, 112, GOLD, box=True)
F1 = line("אפילו הוא", 290, 100, WHITE)
F2 = line("לא עבר את רמה 3", 420, 104, GOLD, box=True)
Q1 = line("עד איזו רמה הגעתם?", 1240, 100, GOLD, box=True)
Q2 = line("ענו 1, 2 או 3", 1390, 92, WHITE)
out = []
for j, im in enumerate(FEET): out.append(put(im, H1, H2, L1, lane(j/FPS)))                      # 0–44 רמה 1 (הוק: תנועה + כותרת מהפריים הראשון)
for j, im in enumerate(WIDE[:28]): out.append(put(im, L2, lane((45 + j)/FPS)))                    # 45–72 רמה 2
for j, im in enumerate(WIDE[28:]):                                                                 # 73–83 רמה 3 – הכותרת רועדת
    out.append(put(im, line("רמה 3!!!", 1300, 120, RED, box=True, rot=(4 if j % 2 else -4)), lane((73 + j)/FPS)))
REV = FEET[::-1]
for j, im in enumerate(REV): out.append(put(im, *((F1, F2) if j < 28 else (Q1, Q2))))           # 84–128 (שאלה מ-112 = 4.48)
for im in WIDE[::-1]: out.append(put(im, Q1, Q2))                                                  # 129–167
print("frames", len(out)); assert len(out) == 168
for i, im in enumerate(out): im.save(f"{T}/out/{i:03d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%03d.png", "-i", MUS, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-t", f"{len(out)/25:.2f}", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
