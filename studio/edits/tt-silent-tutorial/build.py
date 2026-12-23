"""טיקטוק "מדריך בלי מילים: איך עומדים על מגדל?" (23.12 · פורמט "Wordless demo, payoff named in hook" – Volume, נמדד 22.12).
הגרסה שלנו: ההוק אומר מה התוצאה (מגדל), ואז רק מספרים 1 ← 2 ← 3 בלי אף מילה, והשאלה "באיזה שלב הייתם נופלים? ענו במספר אחד".
100% צילום אמיתי מהמופע, רק הבמה, בלי קהל. נאמבר הרולה-בולה (כמעט לא היה בשימוש):
  1  v04-naked 14.14–15.94 – הרגליים עולות על הקרש שעל הגליל ×1 (720p ← 1080, lanczos; v03 צרוב בטקסט בקטע הזה)
  2  v03-promo-master 51.30–52.30 – כל הגוף על הקרש, ידיים לצדדים ×2 (האטה)
  3  v03-promo-master 32.22–33.38 – על מגדל (קופסה + גליל + קופסה), רגל אחת באוויר, מהירות אמיתית (האטה יצרה רגל כפולה), ואז הקפאה עם זום
קלינג 0, אין AI. מוזיקה: C60 של נדב (studio/sound/src/c60.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import math, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V3 = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"; V4 = f"{R}/studio/real/2026-12-15_bravo-v04-naked.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS, CX = 1080, 1920, 25, 520
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (20, 12, 30)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
def grab(name, V, t0, n, slow=1, take=None):
    d = f"{T}/{name}"; os.makedirs(d)
    vf = f"trim=start_frame=0:end_frame={n},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos"
    if slow > 1: vf += f",setpts={slow}*PTS,minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=none"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0 - .005:.3f}", "-i", V, "-an", "-vf", vf, "-start_number", "0", f"{d}/%03d.png"], check=True)
    o = []
    for p in sorted(os.listdir(d))[:take]:
        im = Image.open(f"{d}/{p}").convert("RGB"); o.append(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.06)).enhance(1.04))
    return o
A = grab("feet", V4, 14.14, 45, take=45)
C = grab("body", V3, 51.30, 25, 2.0, take=45)
B = grab("tower", V3, 32.22, 29, take=29)
print({k: len(v) for k, v in dict(A=A, C=C, B=B).items()})
assert len(A) == len(C) == 45 and len(B) == 29
def f(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
def shadow(lay):
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v*.6)))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(lay); return sh
def line(t, y, size, col, maxw=780, box=False):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); s = size
    while True:
        kw = dict(font=f(s), direction="rtl", stroke_width=max(6, s//12)); l, tp, r, b = d.textbbox((0, 0), t, **kw)
        if r - l <= maxw: break
        s -= 4
    x = CX - (r - l)/2 - l
    if box: d.rounded_rectangle((x + l - 34, y + tp - 22, x + r + 34, y + b + 22), 36, fill=INK + (190,))
    d.text((x, y), t, fill=col + (255,), stroke_fill=INK + (255,), **kw); return shadow(lay)
BX, BY, BR = 215, 440, 108
def badge(num, p=1.0, a=1.0):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); r = BR*p
    d.ellipse((BX - r - 10, BY - r - 10, BX + r + 10, BY + r + 10), fill=INK + (230,))
    d.ellipse((BX - r, BY - r, BX + r, BY + r), fill=INK + (200,), outline=GOLD + (255,), width=max(2, int(12*p)))
    fo = f(max(8, int(170*p))); t = str(num); l, tp, rr, b = d.textbbox((0, 0), t, font=fo)
    d.text((BX - (l + rr)/2, BY - (tp + b)/2), t, font=fo, fill=GOLD + (255,), stroke_width=6, stroke_fill=INK + (255,))
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v*a)))
    return shadow(lay)
def put(im, lay):
    im = im.convert("RGBA"); im.alpha_composite(lay); return im.convert("RGB")
def view(im, x, y, z): return im.transform((W, H), Image.AFFINE, (1/z, 0, x, 0, 1/z, y), Image.BICUBIC)
POP = [.55, .9, 1.12, 1.04, 1.0]
def pop(j): return POP[j] if 0 <= j < len(POP) else 1.0
H1 = line("איך עומדים על מגדל?", 560, 120, GOLD, box=True)
H2 = line("מדריך בלי מילים", 760, 84, WHITE)
Q1 = line("באיזה שלב הייתם נופלים?", 600, 104, GOLD, maxw=800, box=True)
Q2 = line("ענו במספר אחד", 790, 100, WHITE)
out = []
for j, im in enumerate(A):                                       # 0–44: שלב 1 + ההוק
    im = view(im, 0, 0, 1.0); im = put(im, H1); im = put(im, H2); out.append(put(im, badge(1, pop(j))))
for j, im in enumerate(C):                                       # 45–89: שלב 2 (בלי מילים)
    z = 1.04 + .03*j/45; im = view(im, 20 + 450*(z - 1.04), 30, z); out.append(put(im, badge(2, pop(j))))
def tv(im, z): return view(im, 140 + 300*(z - 1.22), H*(1 - 1/z)*.8, z)   # בלי איש הצוות בצד שמאל, בסיס המגדל נשאר בפריים
for j, im in enumerate(B):                                       # 90–118: שלב 3 במהירות אמיתית (בלי האטה – בלי רוחות רפאים)
    out.append(put(tv(im, 1.22 + .02*j/45), badge(3, pop(j))))
last = B[-1]
for j in range(16):                                              # 119–134: הקפאה, רק "3"
    out.append(put(tv(last, 1.233 + .02*j/45), badge(3)))
for j in range(45):                                              # 135–179: הקפאה + השאלה
    z = 1.24 + .05*j/45; im = tv(last, z)
    im = put(im, badge(3, 1 + .04*math.sin(j/2.2)))
    im = put(im, Q1 if j >= 2 else line("באיזה שלב הייתם נופלים?", 600, 104, GOLD, maxw=800, box=True))
    out.append(put(im, Q2) if j >= 6 else im)
print("frames", len(out))
for i, im in enumerate(out): im.save(f"{T}/out/{i:03d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%03d.png", "-i", MUS, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-t", f"{len(out)/25:.2f}", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
