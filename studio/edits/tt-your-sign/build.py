"""tt-your-sign · טרנד "This is your sign" (שוט אחד + טקסט) · 8.12 · צילום אמיתי בלבד, קלינג 0.
מקור: media/incoming/raw/2026-12-03_IMG_7314_wings-to-stage.mov (מהקלעים לבמה, שוט רציף אחד).
מוזיקה: הפרומו האינסטרומנטלי בלבד (circus_music.m4a) 3.30 → הדרופ (7.05) נוחת כשהאווירית נכנסת לפריים.
שימוש: python3 -I build.py <out.mp4> [workdir]
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
SRC = f"{R}/media/incoming/raw/2026-12-03_IMG_7314_wings-to-stage.mov"
MUS = f"{R}/studio/templates/trends/assets/circus_music.m4a"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT = sys.argv[1]; T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/ys"
W, H, FPS = 1080, 1920, 30
SS, DUR = 0.50, 6.60          # שוט אחד, בלי קאטים
SWITCH = 3.40                 # מעבר כרטיס ← רגע לפני שהבמה נפתחת
MOFF = 3.30                   # הדרופ של הפרומו (7.05) ב-3.75 ש׳ בסרטון
CARDS = [["זה הסימן שלכם…"], ["…להחליף מסך", "בחלום אמיתי"]]
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base"); os.makedirs(f"{T}/out")
run("ffmpeg", "-v", "error", "-y", "-ss", f"{SS}", "-i", SRC, "-t", f"{DUR}", "-vf",
    f"fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,eq=contrast=1.06:saturation=1.10:brightness=0.02",
    "-start_number", "0", f"{T}/base/%04d.png")
N = len(os.listdir(f"{T}/base")); print("frames", N)
WHITE, GOLD, INK = (255, 255, 255), (246, 200, 76), (46, 16, 72)
def layer(lines, col, y0):
    f = ImageFont.truetype(FONT, 104, layout_engine=ImageFont.Layout.RAQM)
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); bx = []
    for li, txt in enumerate(lines):
        l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=9, direction="rtl")
        x = (W - (r - l)) / 2 - l; y = y0 + li * 140
        d.text((x, y), txt, font=f, fill=col + (255,), stroke_width=9, stroke_fill=INK + (255,), direction="rtl")
        bx.append((int(x + l), int(y + t), int(x + r), int(y + b)))
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh, bx
L = [layer(CARDS[0], WHITE, 1180), layer(CARDS[1], GOLD, 1180)]
print("boxes", L[0][1], L[1][1])
for i in range(N):
    c = 0 if i / FPS < SWITCH else 1
    im = Image.open(f"{T}/base/{i:04d}.png").convert("RGBA"); im.alpha_composite(L[c][0])
    im.convert("RGB").save(f"{T}/out/{i:04d}.png")
dur = N / FPS
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-ss", f"{MOFF}", "-i", MUS,
    "-filter_complex", f"[1:a]atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.15,afade=t=out:st={dur-0.5:.3f}:d=0.5,loudnorm=I=-14:TP=-1.5:LRA=11,volume=-0.8dB,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-t", f"{dur:.3f}", "-movflags", "+faststart", OUT)
print("ok", dur)
