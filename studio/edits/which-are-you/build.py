"""רילס/טיקטוק "איזה מהם אתם?" (סקאוט 11.12 #1 – Category-labelled picks: 4 תוויות, 4 רגעים).
צילום אמיתי בלבד (פרומו v01 = media/tiktok/real/promo-full-60s.mp4). קלינג 0, אין קהל, אין AI.
1 מעופף  – הצהוב באוויר מעל הקרש (v01 54.32, פריים 0 כבר באוויר; קאט לקהל ב-55.9)
2 מסתובבת – הבד בצבעי הקשת (v01 23.56–25.00)
3 מאזן   – רולה-בולה על המשבצות (v01 32.24, האטה x1.5; קאט לפיה ב-33.4)
4 מצחיק  – הדלי הכתום מעל הראש (v01 28.76–29.88)
סיום: הפריים האחרון של 4 מעומעם + "איזה מהם אתם? 1·2·3·4" → לולאה לפריים 0 (באוויר).
מוזיקה: C45 של נדב (studio/sound/src/c45.py), פעמון על כל קאט.
שימוש: python3 -I build.py <out.mp4> <music.wav> [workdir]
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
R = "/home/claude/bravo-circus-instagra"
V1 = f"{R}/media/tiktok/real/promo-full-60s.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS = sys.argv[1], sys.argv[2]; T = sys.argv[3] if len(sys.argv) > 3 else "/tmp/which"
W, H, FPS = 1080, 1920, 25
# (התחלה, פריימים במקור, האטה, תווית, תיקון צבע לשוט)
SHOTS = [(54.32, 36, 1.0, "1 · מעופף", "eq=contrast=1.08:saturation=1.05:brightness=0.03:gamma=1.05"),
         (23.56, 36, 1.0, "2 · מסתובבת", "eq=contrast=1.04:saturation=0.98:brightness=0.0"),
         (32.24, 26, 1.5, "3 · מאזן", "eq=contrast=1.08:saturation=1.08:brightness=0.02:gamma=1.04"),
         (28.76, 28, 1.0, "4 · מצחיק", "eq=contrast=1.04:saturation=1.0:brightness=0.0")]
END_FREEZE = 40
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base")
frames = []; k = 0; cuts = []
for si, (ss, nf, slow, lab, grade) in enumerate(SHOTS):
    d = f"{T}/s{si}"; os.makedirs(d); n_out = int(round(nf * slow))
    mi = f"setpts={slow}*PTS,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1," if slow > 1 else ""
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-i", V1, "-an", "-vf",
        f"fps={FPS},trim=start_frame=0:end_frame={nf+2},{mi}scale={W}:{H}:flags=lanczos,{grade}",
        "-frames:v", str(n_out), "-start_number", "0", f"{d}/%04d.png")
    fr = sorted(os.listdir(d)); assert len(fr) >= n_out, (si, len(fr))
    cuts.append(k / FPS)
    for x in fr[:n_out]:
        p = f"{T}/base/{k:04d}.png"; shutil.move(f"{d}/{x}", p); frames.append((p, si)); k += 1
cuts.append(k / FPS)
frames += [(frames[-1][0], 4)] * END_FREEZE
N = len(frames); dur = N / FPS; print("frames", N, "dur", dur, "cuts", [round(c, 2) for c in cuts])
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (46, 16, 72)
F_L = ImageFont.truetype(FONT, 150, layout_engine=ImageFont.Layout.RAQM)
F_Q = ImageFont.truetype(FONT, 104, layout_engine=ImageFont.Layout.RAQM)
F_N = ImageFont.truetype(FONT, 120, layout_engine=ImageFont.Layout.RAQM)
def text(d, txt, f, y, color, sw=10):
    l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=sw, direction="rtl")
    x = (W - 120 - (r - l)) / 2 + 0 - l + 0  # ממורכז בתוך האזור הבטוח (120px מימין)
    d.text((x, y), txt, font=f, fill=color + (255,), stroke_width=sw, stroke_fill=INK + (255,), direction="rtl")
    return (int(x + l), int(y + t), int(x + r), int(y + b))
def layer(i):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); bx = []
    if i < 4: bx.append(text(d, SHOTS[i][3], F_L, 1280, GOLD if i % 2 == 0 else WHITE))
    else:
        bx.append(text(d, "איזה מהם אתם?", F_Q, 760, WHITE))
        bx.append(text(d, "1 · 2 · 3 · 4", F_N, 905, GOLD))
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(lay); return sh, bx
os.makedirs(f"{T}/out"); cache = {}
for fi, (p, i) in enumerate(frames):
    if i not in cache: cache[i] = layer(i); print("card", i, cache[i][1])
    im = Image.open(p).convert("RGB")
    if i == 4: im = ImageEnhance.Brightness(im).enhance(0.42)
    im = im.convert("RGBA"); im.alpha_composite(cache[i][0]); im.convert("RGB").save(f"{T}/out/{fi:04d}.png")
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", MUS,
    "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,afade=t=out:st={dur-0.5:.2f}:d=0.5,loudnorm=I=-14:TP=-2:LRA=11,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT)
print("ok", OUT)
