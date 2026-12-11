"""טיקטוק "העצה מול אני" (שקד 11.12 סבב 2, טרנד #1: "I can't be Nikki soulmates" – טקסט על המסך: העצה ↔ התגובה המוגזמת שלי).
צילום אמיתי בלבד (פרומו v01 = media/tiktok/real/promo-full-60s.mp4). קלינג 0, אין קהל.
שוט A: אקרובטית ברשת שמתנדנדת כמו ערסל (v01 27.12–27.92, מואט x2.4; הקאט מהזברה ב-27.08, ומ-27.95 התמונה זזה ונכנס פס כהה) – "העצה: תנוחי".
שוט B: הצמד הצהוב – גלגלון, נפילה, ידיים באוויר (v01 45.50–47.18, מואט x1.6; קהל נגמר ב-45.3, קאט לדלי ב-47.50) – "אני ביום השמיני".
סיום: הפריים האחרון של B (חיוך, ידיים פתוחות) מעומעם + שאלה במספר.
מוזיקה: הפרומו האינסטרומנטלי בלבד (circus_music.m4a) – הריסר P1 על הערסל, והדרופ של P2 (7.05) נוחת בדיוק על הקאט לבלגן.
שוט A בזום 1.22 מלמעלה – מסתיר פס כהה בתחתית המקור.
שימוש: python3 -I build.py <out.mp4> [workdir]
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
R = "/home/claude/bravo-circus-instagra"
V1 = f"{R}/media/tiktok/real/promo-full-60s.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
MUS = f"{R}/studio/templates/trends/assets/circus_music.m4a"
OUT = sys.argv[1]; T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/advice"
W, H, FPS = 1080, 1920, 25
GRADE = "eq=contrast=1.06:saturation=1.08:brightness=0.02"
# (התחלה, פריימים במקור, האטה, כרטיס)
SHOTS = [(27.12, 20, 2.4, 0), (45.50, 42, 1.6, 1)]
END_FREEZE = 62             # 2.48 ש׳
DROP = 7.05                 # הדרופ בפרומו
CARDS = [["העצה לחופש:", "״תנוחי קצת בערסל״"], ["אני ביום השמיני עם הילדים:", ""], ["ואצלכם היום?", "1 ערסל · 2 בלגן"]]
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base")
frames = []; k = 0; cut_at = None
for si, (ss, nf, slow, card) in enumerate(SHOTS):
    d = f"{T}/s{si}"; os.makedirs(d)
    n_out = int(round(nf * slow))
    zoom = f",crop={int(W/1.22)//2*2}:{int(H/1.22)//2*2}:{(W-int(W/1.22)//2*2)//2}:0,scale={W}:{H}:flags=lanczos" if si == 0 else ""
    vf = (f"trim=start_frame=0:end_frame={nf+2},setpts={slow}*PTS,"
          f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
          f"scale={W}:{H}:flags=lanczos{zoom},{GRADE}")
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-i", V1, "-an", "-vf", f"fps={FPS}," + vf,
        "-frames:v", str(n_out), "-start_number", "0", f"{d}/%04d.png")
    fr = sorted(os.listdir(d)); assert len(fr) >= n_out - 1, (si, len(fr))
    if si == 1: cut_at = k / FPS
    for x in fr[:n_out]:
        p = f"{T}/base/{k:04d}.png"; shutil.move(f"{d}/{x}", p); frames.append((p, card)); k += 1
last = frames[-1][0]
frames += [(last, 2)] * END_FREEZE
N = len(frames); dur = N / FPS; print("frames", N, "dur", dur, "cut", cut_at)
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (46, 16, 72)
F_A = ImageFont.truetype(FONT, 92, layout_engine=ImageFont.Layout.RAQM)
F_B = ImageFont.truetype(FONT, 84, layout_engine=ImageFont.Layout.RAQM)
F_C = ImageFont.truetype(FONT, 76, layout_engine=ImageFont.Layout.RAQM)
def text(d, txt, f, y, color):
    l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=8, direction="rtl")
    x = (W - (r - l)) / 2 - l
    d.text((x, y), txt, font=f, fill=color + (255,), stroke_width=8, stroke_fill=INK + (255,), direction="rtl")
    return (int(x + l), int(y + t), int(x + r), int(y + b))
def layer(i):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); bx = []
    a, b = CARDS[i]
    # מתחת לגוף ולפנים (רצפה/אורות), מעל האזור הבטוח התחתון (1500)
    if i == 1: bx.append(text(d, a, F_C, 1385, GOLD))
    else:
        y0 = 1265 if i == 0 else 760
        bx.append(text(d, a, F_A, y0, GOLD)); bx.append(text(d, b, F_B, y0 + 125, WHITE))
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh, bx
os.makedirs(f"{T}/out"); cache = {}
for fi, (p, i) in enumerate(frames):
    if i not in cache: cache[i] = layer(i); print("card", i, cache[i][1])
    im = Image.open(p).convert("RGB")
    if i == 2: im = ImageEnhance.Brightness(im).enhance(0.45)
    im = im.convert("RGBA"); im.alpha_composite(cache[i][0]); im.convert("RGB").save(f"{T}/out/{fi:04d}.png")
mus_ss = DROP - cut_at
print("music", round(mus_ss, 2), "→", round(mus_ss + dur, 2))
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-ss", f"{mus_ss:.3f}", "-i", MUS,
    "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={dur-0.6:.2f}:d=0.6,loudnorm=I=-13.4:TP=-2.2:LRA=11,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT)
print("ok", OUT)
