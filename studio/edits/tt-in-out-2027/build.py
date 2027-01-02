"""טיקטוק "IN / OUT · 2027" (2.1.2027 · טרנד Ins & Outs 2027 – on4t, 1.1.2027).
הגרסה שלנו: שלושה זוגות. OUT = הדבר הרגיל, על פריים קפוא ואפור של השוט, עם קו אדום שמוחק אותו ← IN = הגרסה של הקרקס, בצבע ובתנועה.
100% צילום אמיתי, בלי אינטרפולציה, בלי האטה, בלי קהל. חומר שכמעט לא היה בשימוש (לפי v04-naked.txt): רולה-בולה, זברות על קביים, אקרובטית ברשת.
  1 OUT "ללכת ברגל"      (פריים 352 קפוא, אפור)   ← IN "ללכת על גליל"   v04 352–398 (רולה-בולה, רגליים)      ← 0–71
  2 OUT "נעליים שטוחות"  (פריים 649 קפוא, אפור)   ← IN "קביים של זברה"  v04 649–670 + 897–922 (זברות על קביים) ← 72–143
  3 OUT "ערסל בגינה"     (פריים 671 קפוא, אפור)   ← IN "ערסל באוויר"    v04 671–715 (אקרובטית ברשת)         ← 144–215
  4 השאלה על רולה-בולה על שני גלילים, בומרנג 804–834                                                        ← 216–287
גבולות נבדקו פריים-פריים: 351 זמרת בכובע / 352 רולה · 398 רולה / 399 חבל · 648 מפעיל חבלים / 649 זברות · 670 זברה / 671 רשת ·
715 רשת / 716 ליצן הדליים · 896 אחינומי / 897 זברה בקפיצה · 923 זברות / 924 במה רחבה · 803 צמד צהוב / 804 רולה · 834 רולה / 835 אחינומי.
IN נכנס ב-1.00 · 3.84 · 6.84 ש׳ (קליקים של מצלמות ב-C70), השאלה ב-8.64. סוף 11.52 ש׳ (288 פריימים, 6 תיבות ב-125 BPM). קלינג 0, אין AI.
מוזיקה: C70 של נדב (studio/sound/src/c70.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageEnhance
R = "/home/claude/bravo-circus-instagra"
V4 = f"{R}/studio/real/2026-12-15_bravo-v04-naked.mp4"
SANS = "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS = 1080, 1920, 25
GOLD, WHITE, INK, RED = (246, 200, 90), (255, 255, 255), (10, 8, 14), (235, 52, 60)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
def grab(name, f0, f1):
    """פריימים אמיתיים בלי אינטרפולציה"""
    d = f"{T}/{name}"; os.makedirs(d)
    vf = f"select='between(n,{f0},{f1})',setpts=N/{FPS}/TB,scale={W}:{H}:flags=lanczos,setsar=1,unsharp=5:5:0.6,eq=contrast=1.05:saturation=1.08"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V4, "-an", "-vf", vf, "-start_number", "0", f"{d}/%03d.png"], check=True)
    o = [Image.open(f"{d}/{p}").convert("RGB") for p in sorted(os.listdir(d))]
    assert len(o) == f1 - f0 + 1, (name, len(o)); return o
def fo(s): return ImageFont.truetype(SANS, s, layout_engine=ImageFont.Layout.RAQM)
def text(t, y, size, col, maxw=760, stroke=6, box=False, boxa=165, direction="rtl", strike=False):
    """מחזיר שכבה; אם strike – מחזיר גם שכבת קו מחיקה נפרדת (לאנימציה)"""
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); s = size
    while True:
        kw = dict(font=fo(s), direction=direction, stroke_width=stroke); l, tp, r, b = d.textbbox((0, 0), t, **kw)
        if r - l <= maxw: break
        s -= 4
    x = W/2 - (r - l)/2 - l
    bx = (x + l - 36, y + tp - 22, x + r + 36, y + b + 22)
    assert bx[0] >= 120 and bx[2] <= 960 and bx[1] >= 250 and bx[3] <= 1500, (t, bx)
    if box: d.rounded_rectangle(bx, 28, fill=INK + (boxa,))
    d.text((x, y), t, fill=col + (255,), stroke_fill=INK + (255,), **kw)
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v*.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(9)); sh.alpha_composite(lay)
    if not strike: return sh
    return sh, (x + l - 14, (y + tp + y + b)/2 - 2, x + r + 14)
def strike_layer(geom, p):
    """קו אדום שנמתח מימין לשמאל (כיוון הקריאה), p בין 0 ל-1"""
    x0, ym, x1 = geom; lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    if p > 0:
        xa = x1 - (x1 - x0)*min(1, p)
        d.line([(xa, ym), (x1, ym)], fill=INK + (255,), width=18); d.line([(xa, ym), (x1, ym)], fill=RED + (255,), width=10)
    return lay
def pop(img, p):
    """כניסה קופצנית: קנה מידה 0.6→1.08→1 סביב מרכז הטקסט, ב-6 פריימים"""
    if p >= 1: return img
    sc = [0.6, 0.85, 1.05, 1.08, 1.03, 1.0][int(p*6)]
    bb = img.getbbox(); cx, cy = (bb[0] + bb[2])/2, (bb[1] + bb[3])/2
    im2 = img.resize((int(W*sc), int(H*sc)), Image.LANCZOS)
    out = Image.new("RGBA", (W, H)); out.alpha_composite(im2, (int(cx - cx*sc), int(cy - cy*sc)))
    return out
def grey(im):
    g = ImageOps.grayscale(im).convert("RGB"); g = ImageEnhance.Brightness(g).enhance(0.55)
    return g.filter(ImageFilter.GaussianBlur(3))
HEAD = text("IN / OUT · 2027", 300, 96, WHITE, box=True, boxa=150, direction="ltr")
OUTW = text("OUT", 760, 150, RED, direction="ltr", stroke=8)
INW = text("IN", 1130, 120, GOLD, direction="ltr", stroke=7)
PAIRS = [("ללכת ברגל", "ללכת על גליל"), ("נעליים שטוחות", "קביים של זברה"), ("ערסל בגינה", "ערסל באוויר")]
OT = [text(o, 960, 100, WHITE, box=True, boxa=150, strike=True) for o, _ in PAIRS]
IT = [text(i, 1290, 100, WHITE, box=True) for _, i in PAIRS]
Q1 = text("מה IN אצלכם?", 1000, 110, WHITE, box=True, boxa=150)
Q2 = text("גליל · קביים · ערסל", 1170, 96, GOLD, box=True)
A = grab("a", 352, 398); B1 = grab("b1", 649, 670); B2 = grab("b2", 897, 922); C = grab("c", 671, 715); QQ = grab("q", 804, 834)
B = B1 + B2
assert (len(A), len(B), len(C), len(QQ)) == (47, 48, 45, 31)
NOUT = [72 - len(A), 72 - len(B), 72 - len(C)]          # 25 · 24 · 27 → IN ב-1.00 · 3.84 · 6.84
cyc = QQ + QQ[-2:0:-1]                                   # 31 קדימה + 29 אחורה = 60
out = []
for s, shot in enumerate((A, B, C)):
    no = NOUT[s]; ot, geom = OT[s]; g0 = grey(shot[0])
    for j in range(72):
        if j < no:                                       # OUT: קפוא ואפור
            im = g0.convert("RGBA"); im.alpha_composite(HEAD)
            im.alpha_composite(pop(OUTW, j/6))
            if j >= 3: im.alpha_composite(pop(ot, (j - 3)/6))
            if j >= 11: im.alpha_composite(strike_layer(geom, (j - 11)/6))
        else:                                            # IN: צבע ותנועה
            k = j - no; im = shot[k].convert("RGBA")
            if k < 2:                                    # פלאש של מצלמה – 2 פריימים
                im = Image.blend(im.convert("RGB"), Image.new("RGB", (W, H), (255, 255, 255)), 0.55 if k == 0 else 0.22).convert("RGBA")
            im.alpha_composite(HEAD); im.alpha_composite(pop(INW, k/6))
            if k >= 2: im.alpha_composite(pop(IT[s], (k - 2)/6))
        out.append(im.convert("RGB"))
for j in range(72):
    im = cyc[j % len(cyc)].convert("RGBA"); im.alpha_composite(HEAD)
    im.alpha_composite(pop(Q1, j/6))
    if j >= 8: im.alpha_composite(pop(Q2, (j - 8)/6))
    out.append(im.convert("RGB"))
assert len(out) == 288
for i, im in enumerate(out): im.save(f"{T}/out/{i:03d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%03d.png", "-i", MUS, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "veryfast", "-b:v", "9M", "-maxrate", "11M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", "11.52", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
