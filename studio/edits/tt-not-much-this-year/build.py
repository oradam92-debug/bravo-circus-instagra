"""טיקטוק "השנה לא עשינו הרבה…" (25.12 · טרנד "Haven't done much this year" – The Influencer Program, שבוע 22.12, "Best before December 31").
הטרנד: שורה על המסך "לא עשיתי הרבה השנה" ← מונטאז' שסותר אותה. הגרסה שלנו: אנדרסטייטמנט – כל רגע מטורף מקבל כיתוב צנוע ("קצת עפנו").
100% צילום אמיתי מהמופע, רק הבמה, בלי קהל. רגעים שכמעט לא עלו (מפת v04: 22, 27–28, 39, 45–47, 54–55, 57–58):
  1  v03 21.92–23.36 – ג'אגלר בגלימה, ניאון ירוק (36 פריימים) + ההוק
  2  v03 26.90–27.86 – אקרובטית ברשת (24)
  3  v03 45.56–46.52 – הצמד הצהוב מתגלגל (24)   (קהל ב-44.00–45.48 – לא נכנס)
  4  v03 39.04–40.00 – קובייה מוארת (24)
  5  v03 54.36–55.32 – סלטה גבוהה של הצהוב מהבסקולה (24)  (קהל מ-55.88 – לא נכנס)
  6  v03 56.84–57.32 – השתחוות, ידיים למעלה (4) + הקפאה על 56.96 – הפריים החד ביותר בשוט (לפי מדידת חדות) – עם זום איטי (56)  (הקהל נגמר ב-~56.6; אחרי 57.4 הם מתכופפים והתמונה מחשיכה)
קלינג 0, אין AI. מוזיקה: C62 של נדב (studio/sound/src/c62.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V3 = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS, CX = 1080, 1920, 25, 520
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (20, 12, 30)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
def grab(name, t0, n):
    d = f"{T}/{name}"; os.makedirs(d)
    vf = f"trim=start_frame=0:end_frame={n},setpts=PTS-STARTPTS"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0 - .005:.3f}", "-i", V3, "-an", "-vf", vf, "-start_number", "0", f"{d}/%03d.png"], check=True)
    o = []
    for p in sorted(os.listdir(d)):
        im = Image.open(f"{d}/{p}").convert("RGB"); o.append(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.05)).enhance(1.04))
    return o
SEG = [("jug", 21.92, 36), ("net", 26.90, 24), ("duo", 45.56, 24), ("cube", 39.04, 24), ("flip", 54.36, 24), ("bow", 56.84, 4)]
C = {k: grab(k, t, n) for k, t, n in SEG}
print({k: len(v) for k, v in C.items()}); assert all(len(C[k]) == n for k, _, n in SEG)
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
def put(im, *lays):
    im = im.convert("RGBA")
    for lay in lays: im.alpha_composite(lay)
    return im.convert("RGB")
def view(im, x, y, z): return im.transform((W, H), Image.AFFINE, (1/z, 0, x, 0, 1/z, y), Image.BICUBIC)
H1 = line("השנה", 1080, 96, WHITE)
H2 = line("לא עשינו הרבה…", 1220, 120, GOLD, box=True)
LAB = {"net": line("קצת התנדנדנו", 1300, 104, WHITE, box=True),
       "duo": line("קצת התגלגלנו", 1300, 104, WHITE, box=True),
       "cube": line("קצת הדלקנו אורות", 1300, 100, WHITE, box=True),
       "flip": line("קצת עפנו", 1300, 110, WHITE, box=True)}
B1 = line("וזהו. בערך.", 1250, 112, GOLD, box=True)
Q1 = line("ואתם?", 1130, 110, GOLD, box=True)
Q2 = line("מה עשיתם השנה?", 1290, 96, WHITE)
Q3 = line("ענו במילה אחת", 1420, 74, GOLD)
out = []
for j, im in enumerate(C["jug"]):                                # 0–35 ג'אגלר + ההוק (תנועה מהפריים הראשון)
    out.append(put(im, H1, H2))
for k in ("net", "duo", "cube", "flip"):                          # 36–131 ארבעה רגעים, כיתוב צנוע לכל אחד
    for j, im in enumerate(C[k]):
        if k == "net": im = view(im, 540*(1 - 1/1.12), 500*(1 - 1/1.12), 1.12)
        out.append(put(im, LAB[k]) if j >= 1 else im)
bow = C["bow"]; last = bow[-1]; FX, FY = 540, 700                # הזום נשאר על השורה של האמנים
for j in range(60):                                               # 132–191 השתחוות (4) + הקפאה (56)
    if j < 4: im = bow[j]
    else:
        z = 1.0 + .08*min(1, (j - 4)/48)**.8; im = view(last, FX*(1 - 1/z), FY*(1 - 1/z), z)
    if j < 20: out.append(put(im, B1))
    else:
        lays = [Q1] + ([Q2] if j >= 26 else []) + ([Q3] if j >= 33 else [])
        out.append(put(im, *lays))
print("frames", len(out))
for i, im in enumerate(out): im.save(f"{T}/out/{i:03d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%03d.png", "-i", MUS, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-t", f"{len(out)/25:.2f}", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
