"""טיקטוק "בבניין שלי כולם… חוץ ממני" (16.12 · טרנד "In My Hood, everybody ___, except me" – SocialPilot, 15.12).
משפט רגיל על הבניין ← "חוץ ממני" + הקפאת פריים ודינג של מעלית ← שכן הבא.
מקורות (100% צילום אמיתי, רק הבמה, בלי קהל):
  A v03 42.36 – קרש הקפיצה: אחד נוחת, השני עף   [42.28 ומטה = קהל, אסור]
  B v04-naked 15.96 – אקרובטית על רצועות, מתהפכת (ב-v03 יש כיתוב צרוב מ-16.5) · 720p מוגדל
  C v03 28.64 – ליצן מרים דלי ומתחתיו ראש · D v03 46.24 – הצמד הצהוב בריצה (מעומעם, מתחת לשאלה)
קלינג 0, אין AI. מוזיקה: C53 של נדב. שימוש: python3 -I build.py <out.mp4> <music.wav> [workdir]
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
R = "/home/claude/bravo-circus-instagra"
V3 = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"
V4 = f"{R}/studio/real/2026-12-15_bravo-v04-naked.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS = sys.argv[1], sys.argv[2]; T = sys.argv[3]
W, H, FPS = 1080, 1920, 25
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (20, 12, 30)
ME = "חוץ ממני"
# מזהה, מקור, התחלה, פריימים קפואים בהתחלה, פריימים חיים, קפואים בסוף, שורות קבועות, (פריים של "חוץ ממני", y), עמעום
SHOTS = [
 ("a", V3, 42.36, 0, 26, 18, [("בבניין שלי כולם", 122, 1020, WHITE), ("עולים במעלית", 122, 1148, WHITE)], (26, 1285), 1),
 ("b", V4, 15.96, 0, 24, 14, [("כולם יושבים", 122, 290, WHITE), ("על הספה", 122, 418, WHITE)], (24, 555), 1),
 ("c", V3, 28.64, 10, 30, 0, [("כולם דופקים בדלת", 112, 270, WHITE)], (17, 880), 1),
 ("d", V3, 46.24, 0, 29, 21, [("ואצלכם בבניין?", 130, 900, WHITE), ("כולם ____", 140, 1080, GOLD), (ME, 140, 1250, GOLD)], None, 0.55),
]
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
F = lambda s: ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
def layer(items):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for txt, size, y, color in items:
        f = F(size); kw = dict(direction="rtl", stroke_width=11)
        l, t, r, b = d.textbbox((0, 0), txt, font=f, **kw)
        x = (W - 120 - (r - l)) / 2 - l
        d.text((x, y), txt, font=f, fill=color + (255,), stroke_fill=INK + (255,), **kw)
        bx = (int(x + l), y + t, int(x + r), y + b); print("box", txt, bx)
        assert bx[0] >= 30 and bx[2] <= 960 and bx[1] >= 250 and bx[3] <= 1500, bx
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh
def zoom(im, z, cy=0.5):
    w2, h2 = int(W * z), int(H * z); x, y = (w2 - W) // 2, int((h2 - H) * cy)
    return im.resize((w2, h2), Image.LANCZOS).crop((x, y, x + W, y + H))
fi = 0
for k, src, ss, pre, live, post, items, me, dim in SHOTS:
    os.makedirs(f"{T}/{k}")
    vf = "scale=1080:1920:flags=lanczos" + (",unsharp=5:5:0.6" if src == V4 else "")
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{live/FPS+0.02:.3f}", "-i", src, "-an", "-vf", vf,
        "-frames:v", str(live), "-start_number", "0", f"{T}/{k}/%04d.png")
    got = len(os.listdir(f"{T}/{k}")); assert got == live, (k, got, live)
    L0 = layer(items); LM = layer([(ME, 170, me[1], GOLD)]) if me else None
    for j in range(pre + live + post):
        s = min(max(j - pre, 0), live - 1)
        im = Image.open(f"{T}/{k}/{s:04d}.png").convert("RGB")
        q = j - (pre + live) + 1                           # מונה פריימים בהקפאה
        if q > 0: im = zoom(im, (1.06 if me else 1.0) + 0.003 * q, 0.1 if k == "a" else 0.5)
        im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.06)).enhance(1.04)
        if dim < 1: im = ImageEnhance.Brightness(im).enhance(max(dim, 0.75 - 0.05 * j))
        im = im.convert("RGBA"); im.alpha_composite(L0)
        if me and j >= me[0]:
            p = j - me[0]; z = [1.22, 1.08, 1.0][min(p, 2)]
            lm = LM if z == 1 else LM.resize((int(W*z), int(H*z)), Image.LANCZOS).crop(
                (int((W-120)/2*(z-1)), int((me[1]+110)*(z-1)), int((W-120)/2*(z-1))+W, int((me[1]+110)*(z-1))+H))
            im.alpha_composite(lm)
        im.convert("RGB").save(f"{T}/out/{fi:04d}.png"); fi += 1
dur = fi / FPS; print("frames", fi, "dur", dur)
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", MUS,
    "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT)
print("ok", OUT)
