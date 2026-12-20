"""טיקטוק "בוא, יהיה כיף" (20.12 · פורמט "Show the payoff first, then rewind and explain" – Volume, 19.12).
זינוק ← הקפאה באוויר ("כן. זה אני.") ← גלגול לאחור ← "בוא, יהיה כיף" ← המעוף והנחיתה ← שאלה שמתחברת לזינוק הראשון (לולאה).
מקור: v03-promo-master בלבד, 100% צילום אמיתי, רק הבמה. קלינג 0, אין AI.
שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"; V = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS, CX = 1080, 1920, 25, 490
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (20, 12, 30)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
def grab(name, f0, n, slow=1):
    """n פריימים רצופים החל מפריים f0 במקור; slow = האטה עם אינטרפולציית תנועה"""
    d = f"{T}/{name}"; os.makedirs(d)
    vf = f"trim=start_frame=0:end_frame={n},setpts=PTS-STARTPTS"
    if slow > 1: vf += f",setpts={slow}*PTS,minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=none"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{f0/FPS - .005:.3f}", "-i", V, "-an", "-vf", vf, "-start_number", "0", f"{d}/%03d.png"], check=True)
    o = []
    for p in sorted(os.listdir(d)):
        im = Image.open(f"{d}/{p}").convert("RGB"); o.append(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.06)).enhance(1.04))
    return o
L = grab("launch", 1059, 40)          # 42.36 – הקרש
P = grab("pull", 783, 19, 3)          # 31.32 – "בוא"
A = grab("land", 1358, 39)            # 54.32 – מעוף ונחיתה
J = grab("joy", 1137 + 35, 15, 2)     # 46.88 – ידיים לצדדים
Q = grab("quest", 1059, 6, 9)        # 42.36 בהילוך איטי – רגע לפני הזינוק
print({k: len(v) for k, v in dict(L=L, P=P, A=A, J=J, Q=Q).items()})
def text(lines, y, size=150, cols=(WHITE, GOLD)):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for n, t in enumerate(lines):
        s = size
        while True:
            f = ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM); kw = dict(font=f, direction="rtl", stroke_width=12)
            l, tp, r, b = d.textbbox((0, 0), t, **kw)
            if r - l <= 860: break
            s -= 4
        d.text((CX - (r - l)/2 - l, y + n*165), t, fill=cols[n % len(cols)] + (255,), stroke_fill=INK + (255,), **kw)
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v*.6)))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(lay); return sh
def put(im, lay, a=1, pop=1):
    if a <= 0: return im
    if pop != 1:
        bb = lay.getbbox(); c = lay.crop(bb); w, h = c.size; c = c.resize((int(w*pop), int(h*pop)), Image.BICUBIC)
        lay = Image.new("RGBA", (W, H)); lay.paste(c, ((bb[0] + bb[2] - c.width)//2, (bb[1] + bb[3] - c.height)//2))
    if a < 1: lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v*a)))
    im = im.convert("RGBA"); im.alpha_composite(lay); return im.convert("RGB")
POP = [.72, 1.07, 1.0]
def view(im, x, y, z): return im.transform((W, H), Image.AFFINE, (1/z, 0, x, 0, 1/z, y), Image.BICUBIC)
def vhs(im, k):
    a = np.asarray(im).copy(); g = np.random.default_rng(k)
    a[..., 0] = np.roll(a[..., 0], 14, 1); a[..., 2] = np.roll(a[..., 2], -14, 1)
    for _ in range(3):
        y = int(g.integers(0, H - 90)); h = int(g.integers(30, 90)); a[y:y+h] = np.roll(a[y:y+h], int(g.integers(-120, 120)), 1)
        a[y:y+6] = np.maximum(a[y:y+6], 190)
    a = a.astype(np.float32); a[::4] *= .72; return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def rew():
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for x in (330, 490): d.polygon([(x + 150, 800), (x + 150, 1020), (x, 910)], fill=WHITE + (235,), outline=INK + (255,), width=8)
    return lay
def scribble(p, c, r):                  # עיגול ביד סביב המעופף
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); n = int(84*p)
    pts = [(c[0] + r*(1 + .05*math.sin(t/9))*math.cos(-1.2 + t*.0873), c[1] + r*.92*(1 + .04*math.cos(t/7))*math.sin(-1.2 + t*.0873)) for t in range(n)]
    for col, w in ((INK, 26), (GOLD, 14)):
        if len(pts) > 1: d.line(pts, fill=col + (255,), width=w, joint="curve")
    return lay
out = []
FZ = 21; FX, FY = 535, 375              # המעופף בפריים ההקפאה
for k in range(4, FZ + 1): out.append(L[k])                                              # A  18
t1, t2 = text(["כן. זה אני."], 1060, 170), text(["איך הגעתי", "לפה?"], 1060, 160)
for j in range(46):                                                                        # B  46
    e = 1 - (1 - min(1, j/7))**3; z = 1 + .62*e + .14*j/46
    tx, ty = FX + (500 - FX)*e, FY + (620 - FY)*e
    x = min(max(0, FX - tx/z), W - W/z); y = max(0, FY - ty/z)
    bg = view(L[FZ], x, y, z); c = ((FX - x)*z, (FY - y)*z)
    g = ImageEnhance.Brightness(ImageEnhance.Color(bg).enhance(.15)).enhance(.62)          # הרקע מאבד צבע, המעופף נשאר
    m = Image.new("L", (W, H)); rr = 205*z; ImageDraw.Draw(m).ellipse((c[0]-rr, c[1]-rr, c[0]+rr, c[1]+rr), fill=255); m = m.filter(ImageFilter.GaussianBlur(26))
    im = Image.blend(bg, Image.composite(bg, g, m), e)
    if j >= 5: im = put(im, scribble(min(1, (j - 4)/9), c, 205*z))
    if 3 <= j < 22: im = put(im, t1, 1, POP[min(2, j - 3)])
    if j >= 22: im = put(im, t2, 1, POP[min(2, j - 22)])
    out.append(im)
rw, seq = rew(), [L[k] for k in range(FZ, -1, -2)][:13] + [A[k] for k in (34, 30, 26, 22, 18)] + [J[k] for k in (20, 8)] + [P[k] for k in (40, 20)]
for j, im in enumerate(seq): out.append(put(vhs(im, j), rw, 1 if j % 8 < 6 else .35))      # C  20
def box(lay):                              # תיבה כהה: הבגדים צהובים, והטקסט נבלע בלעדיה
    b = lay.getbbox(); o = Image.new("RGBA", (W, H)); ImageDraw.Draw(o).rounded_rectangle((b[0] + 4, b[1] + 8, b[2] - 4, b[3] - 4), 44, fill=INK + (205,)); o.alpha_composite(lay); return o
t3, t3a = box(text(["5 דקות קודם:", "״בוא, יהיה כיף״"], 1120, 140)), box(text(["5 דקות קודם:"], 1120, 140))
for j in range(42): out.append(put(P[j], t3a if j < 12 else t3, 1, POP[min(2, j)] if j < 12 else 1))   # D  42
for k in range(5, 27): out.append(L[k])                                                    # E1 22
for k in range(13, 39): out.append(A[k])                                                   # E2 26
t4 = text(["טוב, היה כיף."], 1180, 160, (GOLD,))
for j in range(28): out.append(put(J[min(j, len(J) - 1)], t4, 1, POP[min(2, j)]))                           # F  28
t5 = text(["ומי גרר", "אתכם ככה?"], 1090, 155)
for j in range(38): out.append(put(Q[min(j*len(Q)//39, len(Q) - 1)], t5, min(1, (38 - j)/3), POP[min(2, j)]))   # G  38
for i, im in enumerate(out): im.save(f"{T}/out/{i:04d}.png")
dur = len(out)/FPS; print("frames", len(out), dur)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%04d.png", "-i", MUS, "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT], check=True)
