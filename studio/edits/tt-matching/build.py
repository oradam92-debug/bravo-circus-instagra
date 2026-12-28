"""טיקטוק "תואמים" (28.12 · טרנד "If y'all ain't matching, y'all ain't together" – Virlo, Fresh, 184 יוצרים, +3580%).
הטרנד: זוגות ומשפחות בבגדים תואמים על "אם אתם לא תואמים – אתם לא ביחד". הגרסה שלנו (בלי הצליל המורשה):
הלהקה כבר לבושה תואם – זברות, צהובים, פסים, אפילו הגרביים – והטוויסט: בהשתחוות אף אחד לא תואם, ועדיין כולם מחזיקים ידיים.
100% צילום אמיתי מהמופע (v03-promo-master, קטעים בלי טקסט צרוב), רק הבמה, בלי קהל:
  A 25.96 זברות על קביים (22 פר׳) · B 31.34 הצמד הצהוב, מעמד (18) · C 47.52 דלי מים על ליצן הפסים (24)
  D 32.16 רולה-בולה – גרביים מפוספסות (24) · E 46.36 שלושה בצהוב רוקדים (24) · F 56.64 השתחוות – ידיים למעלה (20)
  G 57.44 קידה משותפת + השאלה (32)
  טווח הקהל בסוף v03 (~55.9–56.5) לא נכנס – F מתחיל ב-56.64 (ב-56.60 עוד רואים את הקהל – נפסל), נבדק פריים-פריים.
החיתוכים: 0.88 · 1.60 · 2.56 · 3.52 · 4.48 · 5.28; סוף 6.56 ש׳ (164 פריימים). קלינג 0, אין AI. מוזיקה: C65 של נדב (studio/sound/src/c65.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V3 = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS, CX = 1080, 1920, 25, 520
GOLD, WHITE, INK, GREEN = (246, 200, 76), (255, 255, 255), (20, 12, 30), (90, 210, 120)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
def grab(name, t0, n):
    d = f"{T}/{name}"; os.makedirs(d)
    vf = f"trim=start_frame=0:end_frame={n},setpts=PTS-STARTPTS"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0 - .005:.3f}", "-i", V3, "-an", "-vf", vf, "-start_number", "0", f"{d}/%03d.png"], check=True)
    o = []
    for p in sorted(os.listdir(d)):
        im = Image.open(f"{d}/{p}").convert("RGB"); o.append(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.05)).enhance(1.04))
    return o
SEG = [("A", 25.96, 22), ("B", 31.34, 18), ("C", 47.52, 24), ("D", 32.16, 24), ("E", 46.36, 24), ("F", 56.64, 20), ("G", 57.44, 32)]
CL = {k: grab(k, t, n) for k, t, n in SEG}
for k, t, n in SEG: assert len(CL[k]) == n, (k, len(CL[k]))
def f(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
def shadow(lay):
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v*.6)))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(lay); return sh
def line(t, y, size, col, maxw=800, box=False, check=False):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); s = size
    while True:
        kw = dict(font=f(s), direction="rtl", stroke_width=max(6, s//12)); l, tp, r, b = d.textbbox((0, 0), t, **kw)
        if r - l + (s if check else 0) <= maxw: break
        s -= 4
    cw = int(s*.9) if check else 0                                  # וי ירוק משמאל לטקסט (סוף המשפט ב-RTL)
    x = CX - (r - l + cw)/2 - l + cw
    if box: d.rounded_rectangle((x + l - 34 - cw, y + tp - 22, x + r + 34, y + b + 22), 36, fill=INK + (195,))
    d.text((x, y), t, fill=col + (255,), stroke_fill=INK + (255,), **kw)
    if check:
        cy = y + (tp + b)/2; x0 = x + l - cw - 6; u = cw/10
        pts = [(x0 + 1.5*u, cy), (x0 + 4*u, cy + 2.8*u), (x0 + 9*u, cy - 3.2*u)]
        d.line(pts, fill=INK + (255,), width=int(2.6*u), joint="curve")
        d.line(pts, fill=GREEN + (255,), width=int(1.5*u), joint="curve")
    return shadow(lay)
def put(im, *lays):
    im = im.convert("RGBA")
    for lay in lays: im.alpha_composite(lay)
    return im.convert("RGB")
def dark(im, k): return ImageEnhance.Brightness(im).enhance(k)
H1 = line("אם אתם לא תואמים…", 1130, 100, WHITE)
H2 = line("אתם לא באמת ביחד", 1270, 112, GOLD, box=True)
LB = line("צהוב + צהוב", 1300, 104, GOLD, box=True, check=True)
LC = line("פסים + פסים", 1300, 104, GOLD, box=True, check=True)
LD = line("אפילו הגרביים", 300, 104, GOLD, box=True, check=True)
LE = line("גם בשלישייה", 1300, 104, GOLD, box=True, check=True)
T1 = line("ואצלנו?", 270, 112, GOLD, box=True)
T1b = line("אף אחד לא תואם", 420, 96, WHITE)
T2 = line("ועדיין ביחד", 545, 104, GOLD)
Q1 = line("עם מי אתם מתלבשים תואם?", 300, 96, GOLD, box=True)
Q2 = line("ענו במילה אחת", 450, 84, WHITE)
out = []
for j, im in enumerate(CL["A"]): out.append(put(im, H1, *([H2] if j >= 7 else [])))     # 0–21 הוק (תנועה מהפריים הראשון)
for im in CL["B"]: out.append(put(im, LB))                                                # 24–41
for im in CL["C"]: out.append(put(im, LC))                                                # 42–65
for im in CL["D"]: out.append(put(im, LD))                                                # 66–89
for im in CL["E"]: out.append(put(im, LE))                                                # 90–113
for j, im in enumerate(CL["F"]): out.append(put(im, T1, T1b, *([T2] if j >= 8 else [])))      # 112–131 הטוויסט
for j, im in enumerate(CL["G"]):                                                          # 132–163 קידה + השאלה (הבמה מחשיכה – מפצים בבהירות)
    out.append(put(dark(im, 1 + .9*max(0, (j - 14)/17)), Q1, *([Q2] if j >= 6 else [])))
print("frames", len(out)); assert len(out) == 164
for i, im in enumerate(out): im.save(f"{T}/out/{i:03d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%03d.png", "-i", MUS, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-t", f"{len(out)/25:.2f}", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
