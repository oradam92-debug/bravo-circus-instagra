"""טיקטוק "פלוט טוויסט" (21.12 · פורמט Plot-twist comedy – Lightreel; תפנית בסוף שמשנה את מה שראינו).
חבר'ה רוקדים (רק פלג גוף עליון) ← "רגע…" המצלמה יורדת לרגליים ← פלוט טוויסט: קביים ← הבעיטה מהצד ← שאלה.
מקור: v03-promo-master בלבד (26.00–26.84, 35.88–36.96), 100% צילום אמיתי, רק הבמה. קלינג 0, אין AI.
שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"; V = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS, CX = 1080, 1920, 25, 520
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (20, 12, 30)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
def grab(name, f0, n, slow=1):
    d = f"{T}/{name}"; os.makedirs(d)
    vf = f"trim=start_frame=0:end_frame={n},setpts=PTS-STARTPTS"
    if slow > 1: vf += f",setpts={slow}*PTS,minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=none"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{f0/FPS - .005:.3f}", "-i", V, "-an", "-vf", vf, "-start_number", "0", f"{d}/%03d.png"], check=True)
    o = []
    for p in sorted(os.listdir(d)):
        im = Image.open(f"{d}/{p}").convert("RGB"); o.append(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.06)).enhance(1.04))
    return o
A = grab("dance", 650, 21, 3)        # 26.00–26.84 – שלושה על קביים, מבט מקדימה
B = grab("kick", 897, 27, 1.5)       # 35.88–36.96 – הבעיטה מהצד
print({"A": len(A), "B": len(B)})
def text(lines, y, size=150, cols=(WHITE, GOLD)):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for n, t in enumerate(lines):
        s = size
        while True:
            f = ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM); kw = dict(font=f, direction="rtl", stroke_width=12)
            l, tp, r, b = d.textbbox((0, 0), t, **kw)
            if r - l <= 880: break
            s -= 4
        d.text((CX - (r - l)/2 - l, y + n*int(size*1.1)), t, fill=cols[n % len(cols)] + (255,), stroke_fill=INK + (255,), **kw)
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v*.6)))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(lay); return sh
def box(lay):
    b = lay.getbbox(); o = Image.new("RGBA", (W, H)); ImageDraw.Draw(o).rounded_rectangle((b[0] - 18, b[1] - 10, b[2] + 18, b[3] + 6), 44, fill=INK + (200,)); o.alpha_composite(lay); return o
def put(im, lay, a=1, pop=1):
    if a <= 0: return im
    if pop != 1:
        bb = lay.getbbox(); c = lay.crop(bb); w, h = c.size; c = c.resize((int(w*pop), int(h*pop)), Image.BICUBIC)
        lay = Image.new("RGBA", (W, H)); lay.paste(c, ((bb[0] + bb[2] - c.width)//2, (bb[1] + bb[3] - c.height)//2))
    if a < 1: lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v*a)))
    im = im.convert("RGBA"); im.alpha_composite(lay); return im.convert("RGB")
POP = [.72, 1.07, 1.0]
def view(im, x, y, z): return im.transform((W, H), Image.AFFINE, (1/z, 0, x, 0, 1/z, y), Image.BICUBIC)
def ring(p, c, rx, ry):                  # עיגול ביד סביב הרגליים
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); n = int(84*p)
    pts = [(c[0] + rx*(1 + .05*math.sin(t/9))*math.cos(-1.4 + t*.0873), c[1] + ry*(1 + .04*math.cos(t/7))*math.sin(-1.4 + t*.0873)) for t in range(n)]
    for col, w in ((INK, 26), (GOLD, 14)):
        if len(pts) > 1: d.line(pts, fill=col + (255,), width=w, joint="curve")
    return lay
out = []
Z0, X0, Y0 = 2.2, 230, 290            # רק פלג גוף עליון – הקביים מחוץ לפריים
t1 = box(text(["סתם חבר׳ה", "רוקדים במסיבה."], 1390, 140))
N1 = 34
for j in range(N1):                                                                   # S1 34
    im = view(A[j], X0 + 10*j/N1, Y0, Z0 + .04*j/N1)
    if j >= 3: im = put(im, t1, 1, POP[min(2, j - 3)])
    out.append(im)
t2 = box(text(["רגע…"], 1390, 150, (GOLD,)))
for j in range(16):                                                                   # S2 16 – המצלמה יורדת לרגליים
    e = (1 - math.cos(math.pi*min(1, j/13)))/2; z = Z0 + .04 + (1 - Z0 - .04)*e
    x, y = (X0 + 10)*(1 - e), Y0 + (1920 - 1920/z - Y0)*e
    im = view(A[N1 + j], max(0, x), min(max(0, y), 1920 - 1920/z), z)
    if 3 <= j: im = put(im, t2, 1, POP[min(2, j - 3)])
    out.append(im)
for j in range(24): out.append(B[j])                                               # S3 24 – הבעיטה מהצד, בלי טקסט
FB = 23                                                                               # הקב (מוט שחור) מתחת לרגל ימין
t3 = box(text(["פלוט טוויסט:", "הם על קביים."], 1480, 140, (GOLD, WHITE)))
for j in range(28):                                                                   # S4 28 – קפיאה, זום קל אל הקב, עיגול
    e = 1 - (1 - min(1, j/8))**3; z = 1 + .1*e
    im = view(B[FB], 0, 112*e, z)
    if j >= 4: im = put(im, ring(min(1, (j - 3)/9), (528, 1285), 150, 150))
    if j >= 2: im = put(im, t3, 1, POP[min(2, j - 2)])
    out.append(im)
t5 = box(text(["ומי אצלכם", "רוקד ככה בחתונות?"], 1440, 130))
for j in range(44):                                                                   # S5 44 – שאלה
    k = FB + 1 + j
    if k < len(B): im = B[k]
    else: z = 1 + .05*(k - len(B))/20; im = view(B[-1], 540 - 540/z, 700 - 700/z, z)
    out.append(put(im, t5, min(1, (44 - j)/3), POP[min(2, j)]))
for i, im in enumerate(out): im.save(f"{T}/out/{i:04d}.png")
dur = len(out)/FPS; print("frames", len(out), dur, "cuts", N1, N1 + 16, N1 + 40, N1 + 68)
if MUS != "-":
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%04d.png", "-i", MUS, "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,aresample=48000[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT], check=True)
