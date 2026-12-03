"""'הערב, בזמן שכולם מדליקים נרות בבית…' – טרנד 2.12 #3 · צילום טלפון של ישראל מהקלעים (3.12, IMG_7314).
צוות: דניאל (עריכה + speed-ramp) · נועה (גרייד) · אביב/יונתן/עמית (הקמע "נוצי" בתלת-מימד, Blender – משולב בצילום עם הילה וצל) ·
ליאור (תנועת הקמע) · נטע (ניצוצות והבזק האור) · שירה (טקסט) · מיכל (סאונד). בלי AI גנרטיבי, בלי קלינג.
שימוש: python3 build.py <out.mp4> [workdir]
"""
import math, os, random, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = "/home/claude/bravo-circus-instagra"
SRC = f"{R}/media/incoming/raw/2026-12-03_IMG_7314_wings-to-stage.mov"
NOTZI = f"{R}/media/incoming/2026-12-02_mascot-notzi_alpha.webm"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT = sys.argv[1]; T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/candles-backstage"
W, H, FPS = 1080, 1920, 25
# (התחלה, סוף, מהירות, גרייד) – מאחורי הקלעים איטי וקר, המעבר דרך הקרש מהיר, הבמה איטית וחמה ורוויה
GRADE_BACK = "eq=saturation=0.85:contrast=1.04:brightness=-0.02,colorbalance=bs=0.05:rs=-0.03"
GRADE_STAGE = "eq=saturation=1.25:contrast=1.10,colorbalance=rh=0.05:gh=0.02:bm=0.03"
SEGS = [(0.0, 1.4, 0.75, GRADE_BACK), (1.4, 3.0, 1.6, GRADE_BACK), (3.0, 7.1, 0.7, GRADE_STAGE)]
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base"); os.makedirs(f"{T}/nz"); os.makedirs(f"{T}/out")

# 1) בסיס (דניאל + נועה)
vf, af = [], []
for n, (s, e, sp, g) in enumerate(SEGS):
    vf.append(f"[0:v]trim=start={s}:end={e},setpts=(PTS-STARTPTS)/{sp},scale={W}:{H}:flags=lanczos,{g},fps={FPS}[v{n}];")
    af.append(f"[0:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS,atempo={sp}[a{n}];")
fc = "".join(vf + af) + "[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]"
run("ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[v]", "-start_number", "0", f"{T}/base/%04d.png",
    "-map", "[a]", "-ac", "2", "-ar", "48000", f"{T}/orig.wav")
N = len(os.listdir(f"{T}/base"))
b1 = round((SEGS[0][1] - SEGS[0][0]) / SEGS[0][2] * FPS)          # תחילת המעבר
REV = b1 + round((SEGS[1][1] - SEGS[1][0]) / SEGS[1][2] * FPS)    # הכניסה לבמה
run("ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-i", NOTZI, "-vf", "scale=330:330", "-start_number", "0", f"{T}/nz/%03d.png")
NZ = sorted(os.listdir(f"{T}/nz"))

# 2) טקסט (שירה)
font = ImageFont.truetype(FONT, 80, layout_engine=ImageFont.Layout.RAQM)
def block(lines, cy):
    lay = Image.new("RGBA", (W, H)); sh = Image.new("RGBA", (W, H)); boxes = []
    y = cy - 50 * len(lines)
    for line, col in lines:
        l, t, r, b = ImageDraw.Draw(lay).textbbox((0, 0), line, font=font, stroke_width=7, direction="rtl")
        x = (W - (r - l)) / 2 - l
        ImageDraw.Draw(sh).text((x + 5, y + 7), line, font=font, fill=(0, 0, 0, 150), stroke_width=7, stroke_fill=(0, 0, 0, 150), direction="rtl")
        ImageDraw.Draw(lay).text((x, y), line, font=font, fill=col + (255,), stroke_width=7, stroke_fill=(46, 16, 72, 255), direction="rtl")
        boxes.append((int(x + l), int(y + t), int(x + r), int(y + b))); y += 100
    out = sh.filter(ImageFilter.GaussianBlur(7)); out.alpha_composite(lay); return out, boxes
WHITE, GOLD = (255, 255, 255), (246, 200, 76)
HOOK, hb = block([("הערב, בזמן שכולם", WHITE), ("מדליקים נרות בבית…", WHITE)], 1340)
PUNCH, pb = block([("…אנחנו מדליקים", GOLD), ("את הבמה", GOLD)], 1340)
print("hook", hb, "punch", pb)
def fade(img, a):
    if a >= 1: return img
    c = img.copy(); c.putalpha(c.getchannel("A").point(lambda v: int(v * a))); return c

# 3) הקמע (תלת-מימד + תנועה): מרחף מאחורי הקלעים, טס עם המצלמה במעבר, ומתפוצץ לאור בכניסה לבמה
def ease(t): return t * t * (3 - 2 * t)
def notzi_pos(i):
    if i < b1: return (30, 40 + 14 * math.sin(i / 6)), 0.8       # למעלה משמאל – לא על הפנים של האמנית בשמלה
    if i < REV:
        t = ease((i - b1) / (REV - b1)); return (30 + t * 600, 40 + t * 150), 0.8 + 0.2 * t
    return None, 0
glow = Image.new("RGBA", (W, H)); ImageDraw.Draw(glow).ellipse((0, 0, 1, 1))
def radial(cx, cy, r, color, alpha):
    g = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(g)
    for k in range(12, 0, -1):
        rr = r * k / 12; a = int(alpha * (1 - k / 13) ** 1.6)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=color + (a,))
    return g.filter(ImageFilter.GaussianBlur(r / 8))

# 4) ניצוצות (נטע): פרץ מנקודת הקמע בכניסה לבמה, נופלים לאט עם נצנוץ
random.seed(7)
BURST = (630 + 165, 190 + 165)
sparks = [dict(a=random.uniform(0, 2 * math.pi), v=random.uniform(6, 26), s=random.uniform(3, 8), tw=random.uniform(0, 6),
               life=random.randint(30, 70)) for _ in range(90)]
def draw_sparks(img, k):
    d = ImageDraw.Draw(img)
    for p in sparks:
        if k > p["life"]: continue
        x = BURST[0] + math.cos(p["a"]) * p["v"] * k * (1 - k / 160)
        y = BURST[1] + math.sin(p["a"]) * p["v"] * k * (1 - k / 160) + 0.18 * k * k
        a = int(255 * (1 - k / p["life"]) * (0.6 + 0.4 * math.sin(k * 0.8 + p["tw"])))
        s = p["s"]
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 226, 140, max(a, 0)))
        d.line((x - 2.2 * s, y, x + 2.2 * s, y), fill=(255, 245, 210, max(a // 2, 0)), width=2)
        d.line((x, y - 2.2 * s, x, y + 2.2 * s), fill=(255, 245, 210, max(a // 2, 0)), width=2)

for i in range(N):
    fr = Image.open(f"{T}/base/{i:04d}.png").convert("RGBA")
    pos, sc = notzi_pos(i)
    if pos:
        nz = Image.open(f"{T}/nz/{NZ[i % len(NZ)]}").convert("RGBA")
        if sc != 1: nz = nz.resize((int(330 * sc), int(330 * sc)), Image.LANCZOS)
        x, y = int(pos[0]), int(pos[1])
        fr.alpha_composite(radial(x + nz.width // 2, y + nz.height // 2, 230, (255, 210, 140), 110))   # הילה על הצילום (עמית)
        if b1 <= i < REV:                                                                         # שובל תנועה
            for k in (3, 2, 1):
                ghost = fade(nz, 0.12 * k); fr.alpha_composite(ghost, (max(0, x - 40 * k), y + 8 * k))
        fr.alpha_composite(nz, (x, y))
    k = i - REV
    if 0 <= k < 8:                                                                                # הבזק האור (נטע)
        fr.alpha_composite(radial(*BURST, 900, (255, 236, 190), int(230 * (1 - k / 8))))
    if k >= 0:
        sp = Image.new("RGBA", (W, H)); draw_sparks(sp, k); fr.alpha_composite(sp.filter(ImageFilter.GaussianBlur(0.6)))
    if i < REV - 3: fr.alpha_composite(HOOK)
    elif i < REV: fr.alpha_composite(fade(HOOK, (REV - i) / 4))
    elif k < 4: fr.alpha_composite(fade(PUNCH, (k + 1) / 4))
    else: fr.alpha_composite(PUNCH)
    fr.convert("RGB").save(f"{T}/out/{i:04d}.png")

# 5) סאונד (מיכל): הסאונד המקורי מהקלעים + וושש במעבר + "דינג" ניצוץ בכניסה לבמה
t1, tr = b1 / FPS, REV / FPS; dur = N / FPS
fc = (f"[0:a]volume=1.0[o];"
      f"anoisesrc=d={tr - t1 + 0.1:.2f}:c=pink:a=0.5,highpass=f=600,lowpass=f=6000,afade=t=in:d={(tr - t1) * 0.8:.2f},afade=t=out:st={(tr - t1) * 0.8:.2f}:d={(tr - t1) * 0.2 + 0.1:.2f},adelay={int(t1 * 1000)}|{int(t1 * 1000)},volume=0.35[w];"
      f"aevalsrc='0.5*sin(2*PI*1568*t)*exp(-3*t)+0.35*sin(2*PI*2349*t)*exp(-4*t)+0.25*sin(2*PI*3136*t)*exp(-5*t)':s=48000:d=1.6,adelay={int(tr * 1000)}|{int(tr * 1000)}[d];"
      f"[o][w][d]amix=inputs=3:normalize=0,atrim=end={dur:.2f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
run("ffmpeg", "-v", "error", "-y", "-i", f"{T}/orig.wav", "-filter_complex", fc, "-map", "[a]", "-ac", "2", f"{T}/mix.wav")
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", f"{T}/mix.wav",
    "-c:v", "libx264", "-profile:v", "high", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS),
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart", OUT)
print("N", N, "dur", dur, "b1", b1, "REV", REV)
