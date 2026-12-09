"""טיקטוק "3 רגעים בלי סוף" (טרנד Cliffhanger hook – Virlo 9.12: הוק עם אחוז הפגיעה הגבוה ביותר, 33.5%) · סבב אחה"צ 9.12.
צילום אמיתי בלבד (פרומו v01 = media/tiktok/real/promo-full-60s.mp4), קלינג 0, אין קהל.
שלושה רגעים שנחתכים שנייה לפני הסוף: (1) קרש קפיצה – המעופף נעלם למעלה, (2) מימ על רולה-בולה – קופץ מהקרש, (3) דלי מעל הראש של המימ.
כל רגע נעצר בפריים קפוא + מספר. מוזיקה: הפרומו האינסטרומנטלי בלבד (circus_music.m4a) P4→P5 מ-22.50; בעצירות המוזיקה "נחנקת" (‎-20 dB).
שימוש: python3 -I build.py <out.mp4> [workdir]
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
R = "/home/claude/bravo-circus-instagra"
V1 = f"{R}/media/tiktok/real/promo-full-60s.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
MUS = f"{R}/studio/templates/trends/assets/circus_music.m4a"; MUS_SS = 22.50
OUT = sys.argv[1]; T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/noend"
W, H, FPS = 1080, 1920, 25
GRADE = "eq=contrast=1.05:saturation=1.06"
FREEZE = 12          # פריימים קפואים אחרי כל רגע (0.48 ש׳)
END_FREEZE = 38      # פריים קפוא אחרון עם הטקסט המסכם
# (התחלה, פריימים, האטה x) – כל רגע בנוי מחלקים; האטה דרך minterpolate
MOMENTS = [
    [(42.44, 24, 1), (43.40, 12, 2)],   # 1 קרש: נחיתה על הקרש ← המעופף עף ונעלם למעלה (האטה x2 בסוף)
    [(51.24, 36, 1)],                   # 2 מימ על רולה-בולה – נחתך באמצע הקפיצה מהקרש
    [(47.56, 4, 2), (47.72, 3, 3)],     # 3 דלי מעל הראש – נחתך לפני שהמים נופלים (האטה x3 בסוף)
]
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base")
frames = []   # (path, moment, is_freeze)
k = 0
for mi, parts in enumerate(MOMENTS):
    for pi, (ss, nf, slow) in enumerate(parts):
        d = f"{T}/m{mi}p{pi}"; os.makedirs(d)
        vf = f"scale={W}:{H}:flags=lanczos,{GRADE}"
        if slow > 1:
            vf = f"trim=start_frame=0:end_frame={nf+2},setpts={slow}*PTS,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir," + vf
        else:
            vf = f"fps={FPS}," + vf
        run("ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-i", V1, "-frames:v", str(nf * slow), "-vf", vf,
            "-start_number", "0", f"{d}/%04d.png")
        fr = sorted(os.listdir(d))[:nf * slow]; assert len(fr) == nf * slow, (mi, pi, len(fr))
        for x in fr:
            p = f"{T}/base/{k:04d}.png"; shutil.move(f"{d}/{x}", p); frames.append((p, mi, False)); k += 1
    last = frames[-1][0]
    for _ in range(END_FREEZE if mi == len(MOMENTS) - 1 else FREEZE):
        frames.append((last, mi, True))
N = len(frames); print("frames", N, "dur", N / FPS)
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (46, 16, 72)
F_BIG = ImageFont.truetype(FONT, 104, layout_engine=ImageFont.Layout.RAQM)
F_NUM = ImageFont.truetype(FONT, 150, layout_engine=ImageFont.Layout.RAQM)
def text(d, txt, f, y, color, cx=None):
    l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=9, direction="rtl")
    x = ((W - (r - l)) / 2 - l) if cx is None else cx - (r - l) / 2 - l
    d.text((x, y), txt, font=f, fill=color + (255,), stroke_width=9, stroke_fill=INK + (255,), direction="rtl")
    return (int(x + l), int(y + t), int(x + r), int(y + b))
def layer(mi, frz):
    # טקסט רק בעצירות (הפריים מעומעם) – בתנועה אין טקסט על האמנים
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); bx = []
    if not frz: return lay, bx
    bx.append(text(d, str(mi + 1), F_NUM, 700, GOLD))
    lines = {0: ["שלושה רגעים"], 1: ["בלי סוף"], 2: ["את הסוף", "רואים רק באולם"]}[mi]
    for li, t in enumerate(lines): bx.append(text(d, t, F_BIG, 900 + li * 130, WHITE))
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh, bx
os.makedirs(f"{T}/out"); cache = {}
for fi, (p, mi, frz) in enumerate(frames):
    key = (mi, frz)
    if key not in cache: cache[key] = layer(mi, frz); print("card", key, cache[key][1])
    im = Image.open(p).convert("RGB")
    if frz: im = ImageEnhance.Brightness(im).enhance(0.5)   # עצירה: הפריים מתעמעם
    im = im.convert("RGBA"); im.alpha_composite(cache[key][0]); im.convert("RGB").save(f"{T}/out/{fi:04d}.png")
# עוצמת מוזיקה: 1 בתנועה, ‎-20 dB בעצירות
vol = []; i = 0
while i < N:
    j = i
    while j < N and frames[j][2] == frames[i][2]: j += 1
    if frames[i][2]: vol.append(f"between(t,{i/FPS:.3f},{j/FPS:.3f})")
    i = j
expr = "if(" + "+".join(vol) + ",0.1,1)"
dur = N / FPS
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-ss", str(MUS_SS), "-i", MUS,
    "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,volume='{expr}':eval=frame,afade=t=in:d=0.04,afade=t=out:st={dur-0.4:.2f}:d=0.4,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT)
print("ok", OUT)
