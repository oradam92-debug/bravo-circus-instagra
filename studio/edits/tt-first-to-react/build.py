"""טיקטוק "מי שמגיב ראשון – מפסיד" (24.12 · טרנד "First to react loses challenge" – Virlo, רשימת דצמבר 2026).
הגרסה שלנו: אתגר מול המסך. שלושה רגעים אמיתיים מהמופע, כל אחד מפחיד יותר, ובשיא – הקפאה באוויר והשאלה.
100% צילום אמיתי מהמופע, רק הבמה, בלי קהל. רגעים שכמעט לא עלו:
  1  v03 49.36–50.48 – אקרובטית הפוכה על חבל, מסתובבת (28 פריימים)
  2  v03 52.88–54.28 – סלטה לאחור מהבסקולה, בתלבושת הלבנה (35 פריימים)
  3  v03 42.36–43.12 – המעוף הגבוה של הצמד הצהוב מהבסקולה (20 פריימים), ואז הקפאה בשיא, כשהוא באוויר
     (43.80 ואילך = קהל עם פני ילדים – לא נכנס)
קלינג 0, אין AI. מוזיקה: C61 של נדב (studio/sound/src/c61.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import math, os, shutil, subprocess, sys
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
A = grab("rope", 49.36, 28); B = grab("flip", 52.88, 35); C = grab("fly", 42.36, 20)
print(len(A), len(B), len(C)); assert (len(A), len(B), len(C)) == (28, 35, 20)
def f(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
def shadow(lay):
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v*.6)))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(lay); return sh
def line(t, y, size, col, maxw=780, box=False, a=1.0):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); s = size
    while True:
        kw = dict(font=f(s), direction="rtl", stroke_width=max(6, s//12)); l, tp, r, b = d.textbbox((0, 0), t, **kw)
        if r - l <= maxw: break
        s -= 4
    x = CX - (r - l)/2 - l
    if box: d.rounded_rectangle((x + l - 34, y + tp - 22, x + r + 34, y + b + 22), 36, fill=INK + (190,))
    d.text((x, y), t, fill=col + (255,), stroke_fill=INK + (255,), **kw)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v*a)))
    return shadow(lay)
def put(im, lay):
    im = im.convert("RGBA"); im.alpha_composite(lay); return im.convert("RGB")
def view(im, x, y, z): return im.transform((W, H), Image.AFFINE, (1/z, 0, x, 0, 1/z, y), Image.BICUBIC)
H1 = line("מי שמגיב ראשון", 320, 124, GOLD, box=True)
H2 = line("מפסיד!", 500, 120, WHITE)
H3 = line("אתגר מול המסך", 680, 72, WHITE)
S2 = line("עדיין לא?", 340, 96, WHITE)
S3 = line("ועכשיו?", 1250, 104, GOLD)
Q1 = line("הגבתם? הפסדתם", 960, 110, GOLD, box=True)
Q2 = line("איפה נשברתם?", 1130, 92, WHITE)
Q3 = line("חבל · סלטה · מעוף", 1290, 84, GOLD, box=True)
out = []
for j, im in enumerate(A):                                       # 0–27 אקרובטית על חבל + ההוק
    z = 1.18 + .04*j/28; out.append(put(put(put(view(im, 540*(1 - 1/z), 1150*(1 - 1/z), z), H1), H2), H3))
for j, im in enumerate(B):                                       # 28–62 סלטה
    im = view(im, 540*(1 - 1/1.08), 300*(1 - 1/1.08), 1.08); out.append(put(im, S2) if j >= 2 else im)
for j, im in enumerate(C):                                       # 63–82 מעוף (מהירות אמיתית)
    out.append(put(im, S3) if j >= 2 else im)
last = C[-1]; FX, FY = 620, 650                                 # הזום נשאר על המעופף
for j in range(97):                                              # 83–179 הקפאה באוויר + השאלה
    z = 1.0 + .10*min(1, j/60)**.8; im = view(last, FX*(1 - 1/z), FY*(1 - 1/z), z)
    if j >= 3: im = put(im, Q1)
    if j >= 22: im = put(im, Q2)
    if j >= 40: im = put(im, Q3)
    out.append(im)
print("frames", len(out))
for i, im in enumerate(out): im.save(f"{T}/out/{i:03d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%03d.png", "-i", MUS, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-t", f"{len(out)/25:.2f}", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
