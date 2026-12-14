"""טיקטוק "מחקר שהמצאתי עכשיו" (14.12 · טרנד "A Study I Just Made Up" – NewEngen Instagram Trends, עודכן 11.12).
הגרסה שלנו: סטטיסטיקה מומצאת וגלויה כבדיחה על רגע אמיתי מהמופע ← פאנץ' ← שאלה של מילה אחת.
מקור: studio/real/2026-12-13_bravo-v03-promo-master.mp4 (צילום אמיתי, 1080x1920, בלי טקסט צרוב בטווחים שנבחרו, בלי קהל):
  A 54.30–55.46 – המעופף הצהוב באוויר מעל המקפצה (הוק: יוצא מהפריים למעלה וחוזר), ×1  [נגמר לפני הקאט לקהל ב-55.9]
  B 52.92–54.28 – סלטה לאחור (לבן) מתחת לשלט "קרקס החלומות", ×1
  C 47.52 +1.08 ש׳ – הליצן מקבל דלי מים
  D 48.60–49.02 – הפנים המופתעות, מואט ×0.4, ואז פריים קפוא עם דחיפה איטית   [נגמר לפני שהדלי עף למצלמה ב-49.1]
קלינג 0, אין AI, אין קהל. מוזיקה: C51 של נדב (studio/sound/src/c51.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> [workdir]
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
R = "/home/claude/bravo-circus-instagra"
SRC = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS = sys.argv[1], sys.argv[2]; T = sys.argv[3] if len(sys.argv) > 3 else "/tmp/study-build"
W, H, FPS = 1080, 1920, 25
NA, NB, NC, ND_MOV, ND = 29, 34, 27, 23, 70      # A 1.16 · B 1.36 · C 1.08 · D 2.80 (תנועה 0.92 + קפוא)
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True)
for d in "abcd": os.makedirs(f"{T}/{d}")
os.makedirs(f"{T}/out")
def grab(d, ss, dur, vf, n):
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", SRC, "-an", "-vf", vf,
        "-frames:v", str(n), "-start_number", "0", f"{T}/{d}/%04d.png")
    k = len(os.listdir(f"{T}/{d}")); assert k == n, (d, k, n)
grab("a", 54.30, 1.20, f"fps={FPS}", NA)
grab("b", 52.92, 1.40, f"fps={FPS}", NB)   # ×1 – בהאטה היה גוסטינג ברגליים (רוני, סבב 1)
grab("c", 47.52, 1.20, f"fps={FPS}", NC)
grab("d", 48.60, 0.42, f"setpts=PTS/0.4,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1", ND_MOV)
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (20, 12, 30)
F = lambda s: ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
F_H, F_BIG, F_M, F_Q = F(96), F(190), F(104), F(118)
def text(d, txt, f, y, color, sw=9, rtl=True):
    kw = {"direction": "rtl"} if rtl else {}
    l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=sw, **kw)
    x = (W - 120 - (r - l)) / 2 - l       # ממורכז בתוך האזור הבטוח (120px מימין)
    d.text((x, y), txt, font=f, fill=color + (255,), stroke_width=sw, stroke_fill=INK + (255,), **kw)
    return (int(x + l), int(y + t), int(x + r), int(y + b))
def layer(items):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); bx = [text(d, *it) for it in items]
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh, bx
L_A = layer([("מחקר שהמצאתי", F_H, 1180, WHITE), ("עכשיו:", F_H, 1310, GOLD)])
L_B = layer([("9 מתוך 10", F_BIG, 1060, GOLD, 12), ("אומרים ״וואו״ פה", F_M, 1290, WHITE)])
L_C = layer([("והעשירי?", F_BIG, 1220, GOLD, 12)])
L_D1 = layer([("נשאר בלי מילים", F_M, 1260, WHITE)])
L_D2 = layer([("ומה אתם אמרתם?", F_Q, 1150, WHITE), ("מילה אחת", F_Q, 1310, GOLD, 10)])
for L in (L_A, L_B, L_C, L_D1, L_D2): print("boxes", L[1])
def zoom(im, z):
    if z == 1: return im
    w2, h2 = int(W * z), int(H * z); im2 = im.resize((w2, h2), Image.LANCZOS)
    x0, y0 = (w2 - W) // 2, int((h2 - H) * 0.35)
    return im2.crop((x0, y0, x0 + W, y0 + H))
GRADE = lambda im: ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.06)).enhance(1.04)
fi = 0
def save(im, lay=None):
    global fi
    im = GRADE(im).convert("RGBA")
    if lay: im.alpha_composite(lay)
    im.convert("RGB").save(f"{T}/out/{fi:04d}.png"); fi += 1
fr = lambda d, j: Image.open(f"{T}/{d}/{j:04d}.png").convert("RGB")
for j in range(NA): save(fr("a", j), L_A[0])
for j in range(NB): save(fr("b", j), L_B[0])
for j in range(NC): save(fr("c", j), L_C[0] if j >= 3 else None)
last = fr("d", ND_MOV - 1)
for j in range(ND):
    im = fr("d", j) if j < ND_MOV else zoom(last, 1.0 + 0.06 * (j - ND_MOV) / (ND - ND_MOV))
    if j >= 34: im = ImageEnhance.Brightness(im).enhance(max(0.55, 1 - 0.09 * (j - 33)))
    save(im, L_D1[0] if j < 32 else (L_D2[0] if j >= 36 else None))
N = fi; dur = N / FPS; print("frames", N, "dur", dur)
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", MUS,
    "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT)
print("ok", OUT)
