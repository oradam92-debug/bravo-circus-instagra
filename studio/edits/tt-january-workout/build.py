"""טיקטוק "אימון ינואר · יום 1" (1.1.2027 · טרנד #newyearnewme – "חדר כושר בינואר"; que.es / SocialPilot, 30.12.2026).
הגרסה שלנו: אפליקציית אימון עם "תרגיל X מתוך 3" – והאמנים של הקרקס עושים את התרגילים בדרך שלהם. 100% צילום אמיתי, בלי אינטרפולציה, בלי קהל:
  1 v04-naked 1151–1186  הצמד הצהוב – מתכופף ואז קפיצות פיסוק        ← 0–35    "קפיצות פיסוק" + "חזרה 1/2/3"
  2 v04 1060–1095        קפיצה מהבסקולה, עף עד התקרה                 ← 36–71   "קפיצה במקום" + "(בערך)"
  3 v04 1192–1227        ליצן הדליים – דלי מים על הראש                ← 72–107  "מקלחת קרה" (נכנס ב-80, רגע שהמים נופלים)
  4 v04 1219–1227        הליצן הרטוב, בומרנג עדין                     ← 108–191 "מתחילים מחר / או מחכים לפברואר? / מחר · פברואר"
גבולות נבדקו פריים-פריים: 1150 מתכופף / 1151 · 1186 צמד / 1187 מעבר · 1058 קהל במעבר (ילדים!) / 1059 בסקולה · 1099 / 1100 קהל (ילדים!) ·
1188–1233 דליים / 1234 אקרובטית בחבל. אין קהל באף פריים. קאטים 1.44 · 2.88 · 4.32 (כל 3 רבעים ב-125 BPM, משרוקית מאמן על כל קאט).
סוף 7.68 ש׳ (192 פריימים, 4 תיבות). קלינג 0, אין AI. מוזיקה: C69 של נדב (studio/sound/src/c69.py).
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
HEAD = text("אימון ינואר · יום 1", 300, 88, WHITE, box=True, boxa=150)
STEPS = [text(f"תרגיל {n} מתוך 3", 1150, 60, GOLD, stroke=5) for n in (1, 2, 3)]
def step(n): return STEPS[n - 1]
L1, L2, L3 = (text("קפיצות פיסוק", 1270, 100, WHITE, box=True), text("קפיצה במקום", 1270, 100, WHITE, box=True),
              text("מקלחת קרה", 1270, 104, WHITE, box=True))
CNT = [text(f"חזרה {k}", 1385, 72, GOLD, stroke=5) for k in (1, 2, 3)]
ABOUT = text("(בערך)", 1385, 72, GOLD, stroke=5)
Q1 = text("מתחילים מחר", 1000, 104, WHITE); Q2 = text("או מחכים לפברואר?", 1130, 100, WHITE)
Q3 = text("מחר · פברואר", 1300, 104, GOLD, box=True)
A = grab("a", 1151, 1186); B = grab("b", 1060, 1095); C = grab("c", 1192, 1227); QQ = grab("q", 1219, 1227)
assert len(A) == len(B) == len(C) == 36 and len(QQ) == 9
cyc = QQ + QQ[-2:0:-1]                       # 9 קדימה + 7 אחורה = 16 (טווח רגוע: הדלי כמעט מחוץ לפריים, בלי "מים שעולים למעלה")
SRC = A + B + C + (cyc*6)[:84]
assert len(SRC) == 192
out = []
for j, im in enumerate(SRC):
    im = im.convert("RGBA")
    if j < 108:
        im.alpha_composite(HEAD)
        s = j // 36; t0 = 36*s; L = (L1, L2, L3)[s]
        im.alpha_composite(pop(step(s + 1), (j - t0) / 6))
        ls = t0 + 2 if s < 2 else 80
        if j >= ls: im.alpha_composite(pop(L, (j - ls) / 6))
        if s == 0:
            k = sum(j >= f for f in (8, 18, 28))
            if k: im.alpha_composite(pop(CNT[k - 1], (j - (8, 18, 28)[k - 1]) / 6))
        if s == 1 and j >= 52: im.alpha_composite(pop(ABOUT, (j - 52) / 6))
    else:
        p = (j - 108) / 6
        for L in (Q1, Q2): im.alpha_composite(pop(L, p))
        if j >= 116: im.alpha_composite(pop(Q3, (j - 116) / 6))
    out.append(im.convert("RGB"))
for i, im in enumerate(out): im.save(f"{T}/out/{i:03d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%03d.png", "-i", MUS, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "veryfast", "-b:v", "9M", "-maxrate", "11M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", "7.68", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
