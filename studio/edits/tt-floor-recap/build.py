"""טיקטוק "הסיכום השנתי של הרצפה" (18.12 · טרנד "Wrapped" – SocialPilot, 14.12).
הוק: סלטה ונחיתה ← "זמן איכות ביחד: כמעט אפס" ← "מה שפכו עליי: הכול" ← "חיבוקים: אחד" ← שאלה.
מקורות (100% צילום אמיתי, רק הבמה, בלי קהל): v03 52.88 · 54.32 · 47.78 · 45.46 | v04-naked 8.44 (720p מוגדל; ב-v03 יש כיתוב צרוב)
קלינג 0, אין AI. שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V3 = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"; V4 = f"{R}/studio/real/2026-12-15_bravo-v04-naked.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS, CX = 1080, 1920, 25, 500
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (20, 12, 30)
# מזהה, מקור, התחלה, חיים, חזרות לכל פריים, סה"כ, (תווית, ערך, y, גודל ערך, פריים כניסת הערך), פריימי מכה
SHOTS = [
 ("a", V3, 52.88, 36, 1, 36, ("הסיכום השנתי", "של הרצפה", 1180, 190, 0), 33),
 ("b", V3, 54.32, 36, 1, 36, ("זמן איכות ביחד", "כמעט אפס", 830, 150, 9), 34),
 ("c", V3, 47.78, 33, 1, 36, ("מה שפכו עליי", "הכול", 1130, 240, 9), None),
 ("d", V3, 45.46, 13, 1, 36, ("חיבוקים", "אחד", 290, 240, 18), None),
 ("e", V4, 8.46, 16, 2, 54, ("ומה סיכמה", "הרצפה שלכם?", 250, 145, 0), None),
]
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
F = lambda s: ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
def shadow(lay):
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * .6)))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(lay); return sh
def label(txt, y, CX):                                      # תווית "כרטיס סיכום": פס זהב מוטה קלות
    f = F(88); lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    l, t, r, b = d.textbbox((0, 0), txt, font=f, direction="rtl"); w = r - l
    d.rounded_rectangle((CX - w/2 - 42, y, CX + w/2 + 42, y + 138), 34, fill=GOLD + (255,))
    d.text((CX - w/2 - l, y + 69 - (t + b)/2), txt, font=f, fill=INK + (255,), direction="rtl")
    return shadow(lay.rotate(2, Image.BICUBIC, center=(CX, y + 69)))
def value(txt, y, size, CX):
    f = F(size); lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); kw = dict(direction="rtl", stroke_width=13)
    l, t, r, b = d.textbbox((0, 0), txt, font=f, **kw); assert r - l < 880, (txt, r - l)
    d.text((CX - (r - l)/2 - l, y + 165 - t), txt, font=f, fill=WHITE + (255,), stroke_fill=INK + (255,), **kw)
    return shadow(lay), y + 165 + (b - t)/2
def scaled(lay, p, cy, CX): return lay if p == 1 else lay.transform((W, H), Image.AFFINE, (1/p, 0, CX*(1 - 1/p), 0, 1/p, cy*(1 - 1/p)), Image.BICUBIC)
def cam(im, z, dy=0):
    w2, h2 = int(W*z), int(H*z); x, y = (w2 - W)//2, max(0, min(h2 - H, (h2 - H)//2 + dy)); return im.resize((w2, h2), Image.LANCZOS).crop((x, y, x + W, y + H))
fi = 0
for k, src, ss, live, rep, tot, (lt, vt, y, vs, vin), hit in SHOTS:
    os.makedirs(f"{T}/{k}")
    vf = "scale=1080:1920:flags=lanczos" + (",unsharp=5:5:0.6" if src == V4 else "")
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{ss - .01:.3f}", "-i", src, "-an", "-vf", vf, "-frames:v", str(live), "-start_number", "0", f"{T}/{k}/%04d.png")
    assert len(os.listdir(f"{T}/{k}")) == live
    cx = 625 if k == "b" else CX                          # ב-b הטקסט מימין, כדי לא לכסות את המעופף
    L0 = label(lt, y, cx); V0, cy = value(vt, y, vs, cx)
    for j in range(tot):
        q = j//rep if k != "d" or j < 8 else 8 + (j - 8)//2      # d: האטה ל-50% אל ה"חיבוק", ואז קפוא מפריים 18
        im = Image.open(f"{T}/{k}/{min(q, live - 1):04d}.png").convert("RGB")
        z, dy = 1.0, 0; fz = j - (18 if k == "d" else live*rep)
        if fz >= 0: z = 1 + (.05 if k == "d" and fz == 0 else .03 if k == "d" else 0) + .0022*fz
        if k == "e": z = 1.09 + .0016*max(fz, 0); dy = -200        # מוריד את הרקדנית מתחת לשאלה
        if hit is not None and j >= hit: z, dy = 1.035, [26, -18, 10][min(j - hit, 2)]
        if z > 1.001: im = cam(im, z, dy)
        im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.06)).enhance(1.04)
        if k == "e": im = ImageEnhance.Brightness(im).enhance(.9)
        im = im.convert("RGBA"); im.alpha_composite(L0)
        if j >= vin: im.alpha_composite(scaled(V0, 1 if vin == 0 else [1.3, 1.12, 1][min(j - vin, 2)], cy, cx))
        im.convert("RGB").save(f"{T}/out/{fi:04d}.png"); fi += 1
dur = fi / FPS; print("frames", fi, "dur", dur); assert fi == 198
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", MUS, "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT)
