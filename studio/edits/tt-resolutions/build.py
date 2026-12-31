"""טיקטוק "ההחלטות שלנו ל-2027" (31.12 · טרנד "Tongue-in-cheek resolution" – New Engen, מדריך טרנדים לשנה החדשה; רשימת החלטות מצחיקות/כנות).
הגרסה שלנו: כל אמן "מקבל" החלטה לשנה החדשה שהיא בדיוק ההפך ממה שהוא עושה על הבמה. 100% צילום אמיתי מהמופע, רק הבמה, בלי קהל:
  1 v04-naked 953–974  ג'אגלר בלבן, שלושה כדורים            ← 0–39    "להפיל פחות כדורים"   (×1, בומרנג 953→974→956; סבב 1 עם אינטרפולציה נפסל – "רוחות" בכדורים)
  2 v04 1282–1321      רולה-בולה – מתנדנד ואז קופץ מהקרש     ← 40–79   "לעמוד יציב"          (×1, פריימים אמיתיים; סבב 1 נפסל – רוחות בקפיצה)
  3 v04 649–670        זברות על קביים צועדים                 ← 80–119  "להנמיך פרופיל"       (×1.86)
  4 v04 671–715        אקרובטית מסתובבת בתוך רשת             ← 120–199 "פחות זמן ברשת" (120–159) ואז השאלה (160–199) (×1.80)
גבולות נבדקו פריים-פריים: 952 קביים / 953 ג'אגלר · 974 ג'אגלר / 975 קובייה · 1282 פיה בגיטרה → 1281 רולה-בולה; 1321 רולה-בולה / 1322 בסקולה ·
648 הפעלת חבל / 649 זברות · 670 זברות / 671 רשת · 715 רשת / 716 ליצני הדליים. אין קהל באף פריים (קהל ב-v04 רק ~40.5–42.3, ~43.9–45.5, ~55.9–57.0).
קאטים: 1.60 · 3.20 · 4.80 (כל שתי תיבות ב-C68), שאלה ב-6.40. סוף 8.00 ש׳ (200 פריימים). קלינג 0, אין AI. מוזיקה: C68 של נדב (studio/sound/src/c68.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V4 = f"{R}/studio/real/2026-12-15_bravo-v04-naked.mp4"
SANS = "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS = 1080, 1920, 25
GOLD, WHITE, INK = (246, 200, 90), (255, 255, 255), (10, 8, 14)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
def seg(name, f0, f1, nout):
    d = f"{T}/{name}"; os.makedirs(d); n = f1 - f0 + 1
    k = (nout + 1) / (n - 1)   # מכסה בדיוק nout פריימים; הפריים האחרון ≈ סוף הקטע (בלי פריימים קפואים)
    vf = (f"select='between(n,{f0},{f1})',setpts=N/{FPS}/TB*{k:.5f},"
          f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,"
          f"scale={W}:{H}:flags=lanczos,setsar=1,unsharp=5:5:0.6,eq=contrast=1.05:saturation=1.08")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V4, "-an", "-vf", vf, "-frames:v", str(nout), "-start_number", "0",
                    f"{d}/%03d.png"], check=True)
    o = [Image.open(f"{d}/{p}").convert("RGB") for p in sorted(os.listdir(d))]
    assert len(o) == nout, (name, len(o)); return o
def grab(name, f0, f1):
    """פריימים אמיתיים בלי אינטרפולציה"""
    d = f"{T}/{name}"; os.makedirs(d)
    vf = f"select='between(n,{f0},{f1})',setpts=N/{FPS}/TB,scale={W}:{H}:flags=lanczos,setsar=1,unsharp=5:5:0.6,eq=contrast=1.05:saturation=1.08"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V4, "-an", "-vf", vf, "-start_number", "0", f"{d}/%03d.png"], check=True)
    o = [Image.open(f"{d}/{p}").convert("RGB") for p in sorted(os.listdir(d))]
    assert len(o) == f1 - f0 + 1, (name, len(o)); return o
JF = grab("j", 953, 974); J = JF + JF[-2:2:-1]          # בומרנג: 22 קדימה + 18 אחורה = 40, בלי אינטרפולציה (כדורים בלי "רוחות")
RB = grab("r", 1282, 1321)                               # 40 פריימים אמיתיים, ×1
assert len(J) == 40 and len(RB) == 40, (len(J), len(RB))
S = seg("s", 649, 670, 40); N = seg("n", 671, 715, 80)
def fo(s): return ImageFont.truetype(SANS, s, layout_engine=ImageFont.Layout.RAQM)
def text(t, y, size, col, maxw=760, stroke=6, box=False, boxa=165):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); s = size
    while True:
        kw = dict(font=fo(s), direction="rtl", stroke_width=stroke); l, tp, r, b = d.textbbox((0, 0), t, **kw)
        if r - l <= maxw: break
        s -= 4
    x = W/2 - (r - l)/2 - l
    bx = (x + l - 36, y + tp - 22, x + r + 36, y + b + 22)
    assert bx[0] >= 120 and bx[2] <= 960 and bx[1] >= 250 and bx[3] <= 1500, (t, bx)
    if box: d.rounded_rectangle(bx, 28, fill=INK + (boxa,))
    d.text((x, y), t, fill=col + (255,), stroke_fill=INK + (255,), **kw)
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v*.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(9)); sh.alpha_composite(lay); return sh
def pop(img, p):
    """כניסה קופצנית: קנה מידה 0.6→1.08→1 סביב מרכז הטקסט, ב-6 פריימים"""
    if p >= 1: return img
    sc = [0.6, 0.85, 1.05, 1.08, 1.03, 1.0][int(p*6)]
    bb = img.getbbox(); cx, cy = (bb[0] + bb[2])/2, (bb[1] + bb[3])/2
    im2 = img.resize((int(W*sc), int(H*sc)), Image.LANCZOS)
    out = Image.new("RGBA", (W, H)); out.alpha_composite(im2, (int(cx - cx*sc), int(cy - cy*sc)))
    return out
HEAD = text("ההחלטות שלנו ל-2027:", 300, 84, WHITE, box=True, boxa=150)
ITEMS = [(text("1", 1080, 150, GOLD), text("להפיל פחות כדורים", 1290, 92, WHITE, box=True)),
         (text("2", 1080, 150, GOLD), text("לעמוד יציב", 1290, 100, WHITE, box=True)),
         (text("3", 1080, 150, GOLD), text("להנמיך פרופיל", 1290, 100, WHITE, box=True)),
         (text("4", 1080, 150, GOLD), text("פחות זמן ברשת", 1290, 100, WHITE, box=True))]
Q1 = text("איזו החלטה", 1020, 104, WHITE); Q2 = text("לא תחזיק?", 1150, 104, WHITE)
Q3 = text("1 · 2 · 3 · 4", 1310, 108, GOLD, box=True)
SRC = J + RB + S + N
starts = [8, 40, 80, 120]   # פריט 1 נכנס ב-0.32 (אחרי שהתנועה כבר רצה), השאר על הקאט
out = []
for j, im in enumerate(SRC):
    im = im.convert("RGBA"); im.alpha_composite(HEAD)
    if j < 160:
        i = max(k for k, s0 in enumerate(starts) if j >= s0 or k == 0)
        if j >= starts[i]:
            p = (j - starts[i]) / 6
            for L in ITEMS[i]: im.alpha_composite(pop(L, p))
    else:
        p = (j - 160) / 6
        for L in (Q1, Q2): im.alpha_composite(pop(L, p))
        if j >= 166: im.alpha_composite(pop(Q3, (j - 166) / 6))
    out.append(im.convert("RGB"))
assert len(out) == 200
for i, im in enumerate(out): im.save(f"{T}/out/{i:03d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%03d.png", "-i", MUS, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "veryfast", "-b:v", "9M", "-maxrate", "11M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", "8.00", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
