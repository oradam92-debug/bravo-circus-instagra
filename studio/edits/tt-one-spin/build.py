"""טיקטוק "סיבוב אחד – שישה עולמות" (סקאוט 8.12 #1, Spin-transition) · ישיבת בוקר 8.12 · צילום אמיתי בלבד (פרומו v01), קלינג 0.
6 סיבובים מתוך המופע, כל קאט בתוך תנועת סיבוב. פריים 0 = סלטה באוויר (לא הבדים, לא השוט של just-peek 53.00).
מוזיקה: C04 בילד אפי ומכה (נדב) מ-4.0 – המכה (10.0) נוחתת בדיוק בקאט לשוט האחרון (6.0 ש׳). C04 לא עלה אף פעם.
נקודות קאט במקור: 21.88, 23.44, 25.00, 35.88, 36.96, 45.48, 47.52, 54.32, 55.88 (+הבזק דלי ב-49.2).
שימוש: python3 -I build.py <out.mp4> [workdir]
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V1 = f"{R}/media/tiktok/real/promo-full-60s.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
MUS = f"{R}/studio/sound/cues/C04-epic-build-hit.m4a"; MUS_SS = 4.0
OUT = sys.argv[1]; T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/spin"
W, H, FPS = 1080, 1920, 25
SEGS = [(54.36, 35, 1),   # סלטה באוויר (הוק)
        (23.48, 37, 0),   # סיבוב עם דגל הקשת
        (22.85, 12, 0),   # כדורי הג'אגלר מסתובבים
        (35.92, 25, 0),   # רקדן מסתובב
        (45.56, 40, 0),   # הרקדן הצהוב – סיבוב על הרצפה
        (49.36, 27, 2)]   # אווירית מסתובבת הפוך ← חוזר לסלטה (לולאה)
CARDS = {0: [], 1: ["סיבוב אחד…"], 2: ["…שישה עולמות"]}
GRADE = "eq=contrast=1.05:saturation=1.06"
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base")
n0 = 0; cardof = []; cuts = [0]
for i, (src, nf, c) in enumerate(SEGS):
    d = f"{T}/s{i}"; os.makedirs(d)
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{src:.3f}", "-i", V1, "-frames:v", str(nf), "-vf",
        f"scale={W}:{H}:flags=lanczos,fps={FPS},{GRADE}", "-start_number", "0", f"{d}/%04d.png")
    fr = sorted(os.listdir(d)); assert len(fr) == nf, (i, len(fr))
    for j, x in enumerate(fr): shutil.move(f"{d}/{x}", f"{T}/base/{n0+j:04d}.png")
    cardof += [c] * nf; n0 += nf; cuts.append(n0)
N = n0; print("frames", N, "dur", N / FPS, "cuts", cuts)
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (46, 16, 72)
def layer(c):
    lay = Image.new("RGBA", (W, H)); bx = []
    if not CARDS[c]: return lay, bx
    f = ImageFont.truetype(FONT, 112, layout_engine=ImageFont.Layout.RAQM); d = ImageDraw.Draw(lay)
    for li, txt in enumerate(CARDS[c]):
        l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=9, direction="rtl")
        x = (W - 120 - (r - l)) / 2 - l; y = (1250 if c == 1 else 300) + li * 132  # כרטיס 2 למעלה: באחרון האווירית ממלאת את האמצע
        d.text((x, y), txt, font=f, fill=(GOLD if c == 2 else WHITE) + (255,), stroke_width=9, stroke_fill=INK + (255,), direction="rtl")
        bx.append((int(x + l), int(y + t), int(x + r), int(y + b)))
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh, bx
os.makedirs(f"{T}/out"); cache = {}
for fi in range(N):
    c = cardof[fi]
    if c not in cache: cache[c] = layer(c); print("card", c, cache[c][1])
    im = Image.open(f"{T}/base/{fi:04d}.png").convert("RGBA"); im.alpha_composite(cache[c][0]); im.convert("RGB").save(f"{T}/out/{fi:04d}.png")
dur = N / FPS
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-ss", str(MUS_SS), "-i", MUS,
    "-filter_complex", f"[1:a]atrim=0:{dur:.2f},afade=t=in:d=0.04,afade=t=out:st={dur-0.3:.2f}:d=0.3,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", f"{T}/pre.mp4")
# תיקון עוצמה: loudnorm בקטע קצר יוצא ‎-12.5 – הורדה של 1.5 dB ולימיטר ל-TP ≤ ‎-1.5
run("ffmpeg", "-v", "error", "-y", "-i", f"{T}/pre.mp4", "-c:v", "copy", "-af", "volume=-1.5dB,alimiter=limit=0.76:level=false:attack=1:release=20,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT)
print("ok")
