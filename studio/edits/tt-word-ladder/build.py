"""טיקטוק "סולם מילים" (22.12 · טרנד Word Ladder Challenge – Virlo, עודכן 22.12: משנים אות אחת בכל שלב עד מילה חדשה).
הגרסה שלנו: הסולם מספר את הבדיחה של המיימים – גבר ← חבר ← חבל (דלי מים) ← "ומה השלב הבא?" (תשובה במילה אחת).
מקור: studio/real/2026-12-13_bravo-v03-promo-master.mp4 בלבד, 100% צילום אמיתי, רק הבמה, בלי קהל:
  A 20.24–21.84 – המיים בתנוחת "גבר" (נשיקות לקהל, ידיים למעלה) ×1
  B 47.52–47.96 – החבר מגיע עם הדלי מעל הראש ×3 (האטה)
  C 47.96–48.60 – השפריץ ×1
  D 48.60–49.16 – הפנים הרטובות ×5 (האטה), ואז הקפאה עם זום איטי
קלינג 0, אין AI. מוזיקה: C59 של נדב (studio/sound/src/c59.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import math, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"; V = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS, CX = 1080, 1920, 25, 520
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (20, 12, 30)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
def grab(name, t0, n, slow=1):
    d = f"{T}/{name}"; os.makedirs(d)
    vf = f"trim=start_frame=0:end_frame={n},setpts=PTS-STARTPTS"
    if slow > 1: vf += f",setpts={slow}*PTS,minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=none"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0 - .005:.3f}", "-i", V, "-an", "-vf", vf, "-start_number", "0", f"{d}/%03d.png"], check=True)
    o = []
    for p in sorted(os.listdir(d)):
        im = Image.open(f"{d}/{p}").convert("RGB"); o.append(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.06)).enhance(1.04))
    return o
A = grab("pose", 20.24, 40)          # 40
B = grab("bucket", 47.52, 11, 3)     # ~33
C = grab("splash", 47.96, 16)        # 16
D = grab("wet", 48.60, 14, 5)        # ~70
print({k: len(v) for k, v in dict(A=A, B=B, C=C, D=D).items()})
def f(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
def shadow(lay):
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v*.6)))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(lay); return sh
def line(t, y, size, col, maxw=780):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); s = size
    while True:
        kw = dict(font=f(s), direction="rtl", stroke_width=max(6, s//12)); l, tp, r, b = d.textbbox((0, 0), t, **kw)
        if r - l <= maxw: break
        s -= 4
    d.text((CX - (r - l)/2 - l, y), t, fill=col + (255,), stroke_fill=INK + (255,), **kw); return shadow(lay)
# הסולם: שתי מסילות זהב ושלבים; על כל שלב מילה (אות שהשתנתה בזהב)
RAIL_L, RAIL_R, Y0, STEP = 330, 710, 1440, 124
RUNGS = [("גבר", None), ("חבר", 0), ("חבל", 2), ("?", "all")]   # אינדקס האות שהשתנתה (מימין)
def rung_y(i): return Y0 - i*STEP
def ladder(k, pops, dim):
    """k = כמה שלבים גלויים; pops[i] = קנה מידה לאנימציית כניסה; dim[i] = שקיפות"""
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    top = rung_y(k - 1) - 60 if k else Y0
    for x in (RAIL_L, RAIL_R):
        d.line((x, top, x, Y0 + 60), fill=INK + (255,), width=26); d.line((x, top, x, Y0 + 60), fill=GOLD + (255,), width=14)
    for i in range(k):
        word, ch = RUNGS[i]; y = rung_y(i); a = dim[i]; p = pops[i]
        pl = Image.new("RGBA", (W, H)); pd = ImageDraw.Draw(pl)
        pd.rounded_rectangle((RAIL_L - 6, y - 50, RAIL_R + 6, y + 50), 30, fill=INK + (215,), outline=GOLD + (255,), width=6)
        letters = list(word); font = f(92); ws = [pd.textbbox((0, 0), c, font=font)[2] for c in letters]; gap = 10
        tw = sum(ws) + gap*(len(ws) - 1); x = CX + tw/2
        for j, c in enumerate(letters):              # מימין לשמאל
            x -= ws[j]; col = GOLD if (ch == "all" or ch == j) else WHITE
            pd.text((x, y - 60), c, font=font, fill=col + (255,), stroke_width=6, stroke_fill=INK + (255,)); x -= gap
        if p != 1:
            bb = pl.getbbox(); cimg = pl.crop(bb); cimg = cimg.resize((max(1, int(cimg.width*p)), max(1, int(cimg.height*p))), Image.BICUBIC)
            pl = Image.new("RGBA", (W, H)); pl.paste(cimg, ((bb[0] + bb[2] - cimg.width)//2, (bb[1] + bb[3] - cimg.height)//2))
        if a < 1: pl.putalpha(pl.getchannel("A").point(lambda v: int(v*a)))
        lay.alpha_composite(pl)
    return shadow(lay)
def put(im, lay):
    im = im.convert("RGBA"); im.alpha_composite(lay); return im.convert("RGB")
def view(im, x, y, z): return im.transform((W, H), Image.AFFINE, (1/z, 0, x, 0, 1/z, y), Image.BICUBIC)
POP = [.6, 1.12, 1.0]
def pop(j): return POP[j] if 0 <= j < len(POP) else 1.0
HEAD = line("משנים רק אות אחת", 790, 92, WHITE)
Q1 = line("ומה השלב הבא?", 700, 128, GOLD); Q2 = line("אות אחת. מילה אחת.", 850, 84, WHITE)
out = []
for j, im in enumerate(A):                                       # 0–39: גבר
    im = view(im, 30, 40, 1.06); im = put(im, HEAD); out.append(put(im, ladder(1, [pop(j)], [1])))
for j, im in enumerate(B):                                       # חבר – הדלי מעל הראש
    z = 1.08 + .03*j/len(B); im = view(im, 20 + 400*(z - 1.08), 60, z); im = put(im, HEAD)
    out.append(put(im, ladder(2, [1, pop(j)], [.75, 1])))
for j, im in enumerate(C):                                       # השפריץ; "חבל" נכנס ב-3.20
    im = view(im, 20, 60, 1.08); im = put(im, HEAD); s = len(out)
    k = 3 if s >= 80 else 2; jj = s - 80
    out.append(put(im, ladder(k, [1, 1, pop(jj)], [.6, .75, 1])))
for j, im in enumerate(D):                                       # הפנים הרטובות (האטה)
    im = view(im, 20, 60, 1.08); s = len(out)
    if s < 125: im = put(im, HEAD)
    else: q = s - 125; im = put(im, Q1); im = put(im, Q2)
    k = 3 if s < 125 else 4
    out.append(put(im, ladder(k, [1, 1, 1, pop(s - 125) * (1 + .05*math.sin((s - 125)/2.2))], [.55, .65, 1, 1])))
last = D[-1]; n_hold = 190 - len(out)
for j in range(n_hold):                                          # הקפאה עם זום איטי
    s = len(out); z = 1.08 + .05*j/n_hold; im = view(last, 20 + 400*(z - 1.08), 60 + 300*(z - 1.08), z)
    im = put(im, Q1); im = put(im, Q2)
    out.append(put(im, ladder(4, [1, 1, 1, 1 + .06*math.sin((s - 125)/2.2)], [.55, .65, 1, 1])))
print("frames", len(out))
for i, im in enumerate(out): im.save(f"{T}/out/{i:03d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{T}/out/%03d.png", "-i", MUS, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-t", f"{len(out)/25:.2f}", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
