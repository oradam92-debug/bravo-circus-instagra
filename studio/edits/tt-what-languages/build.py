"""טיקטוק "באילו שפות אתם מדברים?" (15.12 · טרנד "What languages do you speak" – Later, 11.12).
הגרסה שלנו: "שפות" מומצאות של הקרקס, שוט לכל שפה ← שאלה פתוחה של מילה אחת.
מקורות (100% צילום אמיתי, רק הבמה, בלי קהל):
  A v04-naked 4.48 – סלטה כפולה בלי כיתוב (ב-v03 יש פה טקסט צרוב) · 720p מוגדל ל-1080
  B v03 38.12 – ג'אגלר לבן · C v03 26.00 – זברות על קביים · D v03 51.26 – רולה-בולה, מאבד שיווי משקל
  E v03 20.32 – ליצן · F v03 23.48 – דגל הקשת (מעומעם, מתחת לשאלה)
קלינג 0, אין AI. מוזיקה: C52 של נדב (studio/sound/src/c52.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> [workdir]
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
R = "/home/claude/bravo-circus-instagra"
V3 = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"
V4 = f"{R}/studio/real/2026-12-15_bravo-v04-naked.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS = sys.argv[1], sys.argv[2]; T = sys.argv[3] if len(sys.argv) > 3 else "/tmp/lang-build"
W, H, FPS = 1080, 1920, 25
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (20, 12, 30)
# מזהה, מקור, התחלה, פריימים ביציאה, מהירות, שורות (טקסט, גודל, y, צבע), עמעום
SHOTS = [
 ("a", V4, 4.48, 35, 1.0, [("באילו שפות", 140, 1150, WHITE), ("אתם מדברים?", 140, 1310, GOLD)], 1),
 ("b", V3, 38.12, 20, 1.0, [("כדורית", 170, 1090, GOLD), ("בשתי ידיים", 104, 1310, WHITE)], 1),
 ("c", V3, 26.00, 25, 0.7, [("זברית", 170, 1090, GOLD), ("רמת שפת אם", 104, 1310, WHITE)], 1),
 ("d", V3, 51.28, 35, 1.0, [("שיווי־משקלית", 140, 1110, GOLD), ("עדיין מתרגלים", 104, 1310, WHITE)], 1),
 ("e", V3, 20.32, 35, 1.0, [("פנטומימית", 150, 1100, GOLD), ("(שקט)", 104, 1310, WHITE)], 1),
 ("f", V3, 23.48, 45, 1.0, [("ומה מדברים", 130, 1010, WHITE), ("אצלכם בבית?", 130, 1170, WHITE), ("מילה אחת", 130, 1330, GOLD)], 0.6),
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
        assert bx[0] >= 30 and bx[2] <= 960 and bx[3] <= 1500, bx
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh
fi = 0
for k, src, ss, n, sp, items, dim in SHOTS:
    os.makedirs(f"{T}/{k}")
    vf = "scale=1080:1920:flags=lanczos"
    if src == V4: vf = "crop=iw/1.2:ih/1.2:(iw-iw/1.2)*0.35:0," + vf + ",unsharp=5:5:0.6"   # חותך את צללית הקהל מלמטה
    if sp != 1: vf += f",setpts=PTS/{sp},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1"
    mv = 37 if k == "f" else n          # F: 37 פריימים חיים (עד הקאט ב-24.96) + 8 פריימים קפואים עם דחיפה
    dur = mv / FPS * sp + (0.12 if sp != 1 else 0.02)
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", src, "-an", "-vf", vf,
        "-frames:v", str(mv), "-start_number", "0", f"{T}/{k}/%04d.png")
    got = len(os.listdir(f"{T}/{k}")); assert got == mv, (k, got, mv)
    lay = layer(items)
    for j in range(n):
        im = Image.open(f"{T}/{k}/{min(j, mv-1):04d}.png").convert("RGB")
        if j >= mv:
            z = 1 + 0.004 * (j - mv + 1); w2, h2 = int(W * z), int(H * z)
            im = im.resize((w2, h2), Image.LANCZOS).crop(((w2-W)//2, (h2-H)//2, (w2-W)//2 + W, (h2-H)//2 + H))
        im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.06)).enhance(1.04)
        if dim < 1: im = ImageEnhance.Brightness(im).enhance(max(dim, 1 - 0.1 * j))
        im = im.convert("RGBA")
        im.alpha_composite(lay); im.convert("RGB").save(f"{T}/out/{fi:04d}.png"); fi += 1
dur = fi / FPS; print("frames", fi, "dur", dur)
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", MUS,
    "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT)
print("ok", OUT)
