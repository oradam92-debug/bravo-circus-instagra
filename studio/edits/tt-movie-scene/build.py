"""טיקטוק "סצנה מסרט" (30.12 · טרנד "Movie & series edits" – TrendRole, עודכן 29.12: ‎+18% בשבוע, 676.8M צפיות; שוט קולנועי איטי, פסי קולנוע, כתוביות).
הגרסה שלנו: "אם המופע שלנו היה סרט…" – ארבעה רגעים אמיתיים מהמופע בהילוך איטי (אינטרפולציה), גרייד קולנועי, פסי לטרבוקס, גרעין פילם,
כתוביות דיאלוג בסגנון סרט, כותרת "קרקס החלומות" על פתיחת הכנפיים, ושאלה לקהל בסוף. 100% צילום אמיתי, רק הבמה, בלי קהל:
  A v04-naked פריימים 399–429 (אווירית על חבל, סיבוב) ← 0–59
  B v04 1234–1263 (אווירית הפוכה בחושך עם פנס) ← 60–119
  C v04 874–888 ← 120–149 ו-889–896 ← 150–179 (אחינומי פותחת כנפיים; ראמפ מהירות: ×2 ואז ×3.75 על הכנפיים, כותרת ב-150)
  D v04 430–457 (האווירית ממשיכה עם החבל, השיער עף) ← 180–239 (השאלה)
גבולות נבדקו פריים-פריים: 398 רולה-בולה / 399 חבל · 457 חבל / 458 צהוב · 1233 ליצן / 1234 אווירית · 1263 אווירית / 1264 גיטרה · 896 פיה / 897 זברות.
קאטים: 2.40 · 4.80 · 7.20 (על תחילת תיבה ב-C67). סוף 9.60 ש׳ (240 פריימים). קלינג 0, אין AI. מוזיקה: C67 של נדב (studio/sound/src/c67.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V4 = f"{R}/studio/real/2026-12-15_bravo-v04-naked.mp4"
SERIF = "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"
SANS = "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS, BAR = 1080, 1920, 25, 190
GOLD, WHITE, INK = (232, 196, 120), (255, 255, 255), (8, 6, 10)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
GRADE = ("colorbalance=rs=-0.04:gs=-0.01:bs=0.07:rm=0.02:bm=-0.02:rh=0.07:gh=0.02:bh=-0.06,"
         "eq=contrast=1.10:saturation=0.92:gamma=0.97,vignette=PI/5")
def seg(name, f0, f1, nout):
    """פריימים f0..f1 מהמקור, מואטים בדיוק ל-nout פריימים (minterpolate mci) ומוגדלים ל-1080x1920"""
    d = f"{T}/{name}"; os.makedirs(d); n = f1 - f0 + 1
    k = (nout - 1) / (n - 1)   # הפריים האחרון של המקור נוחת בדיוק על הפריים האחרון של הקטע
    vf = (f"select='between(n,{f0},{f1})',setpts=N/{FPS}/TB*{k:.5f},"
          f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,"
          f"scale={W}:{H}:flags=lanczos,setsar=1,{GRADE}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V4, "-an", "-vf", vf, "-frames:v", str(nout), "-start_number", "0",
                    f"{d}/%03d.png"], check=True)
    o = [Image.open(f"{d}/{p}").convert("RGB") for p in sorted(os.listdir(d))]
    while len(o) < nout: o.append(o[-1])   # לא אמור לקרות – נבדק ב-assert למטה
    assert len(o) == nout, (name, len(o)); return o
A = seg("a", 399, 429, 60); B = seg("b", 1234, 1263, 60)
C1 = seg("c1", 874, 888, 30); C2 = seg("c2", 889, 896, 30); D = seg("d", 430, 457, 60)
rng = np.random.default_rng(30)
def grain(im, j):
    a = np.asarray(im).astype(np.int16)
    g = np.random.default_rng(1000 + j).normal(0, 5.5, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    a = np.clip(a + g, 0, 255).astype(np.uint8); return Image.fromarray(a)
def fo(path, s): return ImageFont.truetype(path, s, layout_engine=ImageFont.Layout.RAQM)
def text(t, y, size, col, path=SANS, maxw=900, stroke=5, alpha=1.0, box=False):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); s = size
    while True:
        kw = dict(font=fo(path, s), direction="rtl", stroke_width=stroke); l, tp, r, b = d.textbbox((0, 0), t, **kw)
        if r - l <= maxw: break
        s -= 4
    x = W/2 - (r - l)/2 - l
    if box: d.rounded_rectangle((x + l - 40, y + tp - 26, x + r + 40, y + b + 26), 30, fill=INK + (int(150*alpha),))
    d.text((x, y), t, fill=col + (int(255*alpha),), stroke_fill=INK + (int(255*alpha),), **kw)
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v*.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh
def fade(t, a, b, f=0.24):
    if t < a or t >= b: return 0.0
    return min(1.0, (t - a)/f, (b - t)/f)
cache = {}
def T_(key, *args, **kw):
    a = round(kw.pop("alpha", 1.0), 2)
    if a <= 0: return None
    k = (key, a)
    if k not in cache: cache[k] = text(*args, alpha=a, **kw)
    return cache[k]
def bars(im):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, W, BAR), fill=INK); d.rectangle((0, H - BAR, W, H), fill=INK); return im
SRC = A + B + C1 + C2 + D
out = []
for j, im in enumerate(SRC):
    t = j / FPS
    im = grain(im, j).convert("RGBA")
    lays = [
        T_("hook", "אם המופע שלנו היה סרט…", 290, 88, WHITE, SERIF, stroke=4, alpha=fade(t, -1, 2.36)),
        T_("s1", "– את לא מפחדת?", 1400, 66, WHITE, SANS, alpha=fade(t, 0.72, 2.36)),
        T_("s2", "– רק כשאני על הרצפה.", 1400, 66, WHITE, SANS, alpha=fade(t, 2.64, 4.76)),
        T_("title", "קרקס החלומות", 1230, 150, GOLD, SERIF, stroke=6, alpha=fade(t, 6.0, 7.16, 0.20)),
        T_("sub", "צילום אמיתי מהמופע", 1420, 54, WHITE, SANS, stroke=4, alpha=fade(t, 6.2, 7.16, 0.20)),
        T_("q1", "איזה שם הייתם", 1250, 96, GOLD, SERIF, stroke=5, box=True, alpha=fade(t, 7.32, 9.60 + 1, 0.20)),
        T_("q2", "נותנים לסרט?", 1400, 96, GOLD, SERIF, stroke=5, alpha=fade(t, 7.32, 9.60 + 1, 0.20)),
    ]
    for L in lays:
        if L is not None: im.alpha_composite(L)
    out.append(bars(im.convert("RGB")))
print("frames", len(out)); assert len(out) == 240
for i, im in enumerate(out): im.save(f"{T}/out/{i:03d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%03d.png", "-i", MUS, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "veryfast", "-b:v", "9M", "-maxrate", "11M", "-bufsize", "18M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-t", f"{len(out)/25:.2f}", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
