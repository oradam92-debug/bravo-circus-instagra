"""טיקטוק "צפיתי 3 פעמים" (שקד 10.12 ערב, טרנד #1: "Paid Me No Mind" – אותו רגע חוזר 3 פעמים, ובכל פעם הטקסט משתנה).
צילום אמיתי בלבד: האווירית תלויה הפוך ברצועה ומסתובבת (פרומו v01 = media/tiktok/real/promo-full-60s.mp4, 49.42–50.54). קלינג 0, אין קהל.
3 צפיות באותו רגע: (1) מהירות רגילה, (2) האטה x2, (3) האטה x3 + זום 1.25 על הרגליים והרצועה. סיום: פריים קפוא + שאלה.
מוזיקה: הפרומו האינסטרומנטלי בלבד (circus_music.m4a) 24.0–32.0 (P4→P5→P6) – הלפט של P5 נכנס עם הצפייה השלישית.
שימוש: python3 -I build.py <out.mp4> [workdir]
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
R = "/home/claude/bravo-circus-instagra"
V1 = f"{R}/media/tiktok/real/promo-full-60s.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
MUS = f"{R}/studio/templates/trends/assets/circus_music.m4a"; MUS_SS = 24.0
OUT = sys.argv[1]; T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/w3x"
W, H, FPS = 1080, 1920, 25
SS, NF = 49.42, 28          # 1.12 ש׳ של הרגע
GRADE = "eq=contrast=1.06:saturation=1.08:brightness=0.02"
END_FREEZE = 36             # 1.44 ש׳
# (האטה, זום)
PASSES = [(1, 1.0), (2, 1.0), (3, 1.25)]
LINES = [["צפייה 1:", "וואו"], ["צפייה 2:", "רגע... רק ברגליים?"], ["צפייה 3:", "עדיין לא הבנתי איך"], ["איך היא מחזיקה?", ""]]
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base")
frames = []; k = 0
for pi, (slow, zoom) in enumerate(PASSES):
    d = f"{T}/p{pi}"; os.makedirs(d)
    crop = ""
    if zoom > 1:
        cw, ch = int(W / zoom) // 2 * 2, int(H / zoom) // 2 * 2
        crop = f",crop={cw}:{ch}:{(W-cw)//2}:{int(H*0.04)},scale={W}:{H}:flags=lanczos"
    vf = f"scale={W}:{H}:flags=lanczos{crop},{GRADE}"
    if slow > 1:
        vf = f"trim=start_frame=0:end_frame={NF+2},setpts={slow}*PTS,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1," + vf
    else:
        vf = f"fps={FPS}," + vf
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{SS:.3f}", "-i", V1, "-an", "-frames:v", str(NF * slow), "-vf", vf,
        "-start_number", "0", f"{d}/%04d.png")
    fr = sorted(os.listdir(d))[:NF * slow]; assert len(fr) == NF * slow, (pi, len(fr))
    for x in fr:
        p = f"{T}/base/{k:04d}.png"; shutil.move(f"{d}/{x}", p); frames.append((p, pi)); k += 1
last = frames[NF - 1][0]   # פריים הסיום = סוף הצפייה הראשונה (כל הגוף בפריים, בלי זום)
frames += [(last, 3)] * END_FREEZE
N = len(frames); print("frames", N, "dur", N / FPS)
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (46, 16, 72)
F_A = ImageFont.truetype(FONT, 96, layout_engine=ImageFont.Layout.RAQM)
F_B = ImageFont.truetype(FONT, 84, layout_engine=ImageFont.Layout.RAQM)
def text(d, txt, f, y, color):
    l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=8, direction="rtl")
    x = (W - (r - l)) / 2 - l
    d.text((x, y), txt, font=f, fill=color + (255,), stroke_width=8, stroke_fill=INK + (255,), direction="rtl")
    return (int(x + l), int(y + t), int(x + r), int(y + b))
def layer(i):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); bx = []
    a, b = LINES[i]
    if i == 3:
        bx.append(text(d, a, F_A, 150, GOLD)); bx.append(text(d, "כתבו בתגובות", F_B, 270, WHITE))
    else:
        bx.append(text(d, a, F_A, 150, GOLD)); bx.append(text(d, b, F_B, 270, WHITE))
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh, bx
os.makedirs(f"{T}/out"); cache = {}
for fi, (p, i) in enumerate(frames):
    if i not in cache: cache[i] = layer(i); print("card", i, cache[i][1])
    im = Image.open(p).convert("RGB")
    if i == 3: im = ImageEnhance.Brightness(im).enhance(0.45)
    im = im.convert("RGBA"); im.alpha_composite(cache[i][0]); im.convert("RGB").save(f"{T}/out/{fi:04d}.png")
dur = N / FPS
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-ss", str(MUS_SS), "-i", MUS,
    "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={dur-0.6:.2f}:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT)
print("ok", OUT)
