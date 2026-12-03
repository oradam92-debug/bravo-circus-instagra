"""'3 אמנים, 3 קפיצות' – טרנד 3.12 #3 (Chipmunks Dance) · מסך מפוצל לשלוש עמודות, צילום אמיתי בלבד (v01), בלי AI, בלי קלינג.
שימוש: python3 build.py <out.mp4> [workdir]
"""
import os, subprocess, sys, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

R = "/home/claude/bravo-circus-instagra"
SRC = f"{R}/media/tiktok/real/promo-full-60s.mp4"   # = v01, 1080x1920, 25fps
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT = sys.argv[1]
T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/three-jumps"
W, H, FPS = 1080, 1920, 25
COL_W, COL_H, TOP = 360, 1440, 330          # עמודות 360x1440 מ-y 330 עד 1770
# (שם, התחלה, סוף, x של החיתוך 480 רוחב)  – כל הטווחים בתוך שוט אחד, בלי קהל
SHOTS = {
    "A": (35.96, 36.84, 200),   # זברה על מקפצות – קפיצה (S36)
    "B": (45.96, 47.08, 300),   # הצמד הצהוב – מכופף ← קפיצת כוכב (S46) – אחרי חיתוך הקהל ב-45.5
    "C": (52.96, 53.68, (330, 110)),   # סלטה מול השער (S53) – החיתוך עוקב אחרי האמן (x 330 → 110)
}
COLX = {"A": 720, "B": 360, "C": 0}          # סדר קריאה RTL: ימין → אמצע → שמאל

def run(*a): subprocess.run(a, check=True)

os.makedirs(T, exist_ok=True)
frames = {}
for k, (s, e, cx) in SHOTS.items():
    d = f"{T}/{k}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{s-1:.2f}", "-i", SRC, "-ss", "1", "-t", f"{e-s+0.001:.3f}",
        "-start_number", "0", f"{d}/%03d.png")
    frames[k] = sorted(os.listdir(d))
    x0, x1 = cx if isinstance(cx, tuple) else (cx, cx)
    for n, fn in enumerate(frames[k]):
        x = round(x0 + (x1 - x0) * n / max(1, len(frames[k]) - 1))
        Image.open(f"{d}/{fn}").crop((x, 0, x + 480, 1920)).resize((COL_W, COL_H), Image.LANCZOS).save(f"{d}/{fn}")

nA, nB, nC = (len(frames[k]) for k in "ABC")
# ציר זמן (פריימים)
HOOK_END = 30
startA = 30; startB = startA + nA + 4; startC = startB + nB + 4
END_TOG = startC + nC + 8 + 23              # הביט האחרון: שלושתם יחד ונגמרים באוויר באותו פריים
N = END_TOG + 63                             # עצירה ~2.5 ש׳
HITS = [startA, startB, startC, END_TOG - 22, END_TOG]

def col_frame(k, i):
    n = len(frames[k]); start = {"A": startA, "B": startB, "C": startC}[k]
    if END_TOG - min(n, 23) < i <= END_TOG:        # ביחד – מסתיימים יחד בשיא
        j = n - 1 - (END_TOG - i)
        return j, True
    if i < start: return 0, False
    if i < start + n: return i - start, True
    if i > END_TOG: return n - 1, True
    return n - 1, False
    
font = ImageFont.truetype(FONT, 84, layout_engine=ImageFont.Layout.RAQM)
LINES = [("כשאומרים לאמני קרקס", (255, 255, 255)), ("״רק קפיצה קטנה״", (246, 200, 76))]
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); boxes = []
dr = ImageDraw.Draw(txt); y = 150
for line, col in LINES:
    l, t, r, b = dr.textbbox((0, 0), line, font=font, stroke_width=7, direction="rtl")
    x = (W - (r - l)) / 2 - l
    dr.text((x, y), line, font=font, fill=col + (255,), stroke_width=7, stroke_fill=(46, 16, 72, 255), direction="rtl")
    boxes.append((int(x + l), int(y + t), int(x + r), int(y + b))); y += 100
print("text boxes", boxes)

od = f"{T}/out"; shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
cache = {}
for i in range(N):
    fr = Image.new("RGB", (W, H), (14, 6, 24))
    for k in "ABC":
        j, active = col_frame(k, i)
        im = Image.open(f"{T}/{k}/{frames[k][j]}").convert("RGB")
        if i >= HOOK_END and not active and i < END_TOG:
            im = ImageEnhance.Brightness(im).enhance(0.45)
        if i > END_TOG:                                  # דחיפה קלה בעצירה
            z = 1 + 0.04 * (i - END_TOG) / (N - END_TOG)
            w2, h2 = int(COL_W * z), int(COL_H * z)
            im = im.resize((w2, h2), Image.LANCZOS).crop(((w2 - COL_W) // 2, (h2 - COL_H) // 2, (w2 - COL_W) // 2 + COL_W, (h2 - COL_H) // 2 + COL_H))
        fr.paste(im, (COLX[k], TOP))
    d = ImageDraw.Draw(fr)
    for x in (358, 718):
        d.rectangle((x, TOP, x + 3, TOP + COL_H), fill=(246, 200, 76))
    # הבזק קטן על כל היט
    for h in HITS:
        if 0 <= i - h < 3:
            box = (0, TOP, W, TOP + COL_H)
            reg = fr.crop(box)
            fr.paste(Image.blend(reg, Image.new("RGB", reg.size, (255, 245, 220)), [0.22, 0.12, 0.05][i - h]), box[:2])
    fr = fr.convert("RGBA"); fr.alpha_composite(txt)
    fr.convert("RGB").save(f"{od}/{i:04d}.png")

# סאונד: מוזיקת המופע (v01 19.50, אחרי הקריין) מואצת 6%, + "היט" סינתטי על כל ביט, אקורד המסיים 55.38 בעצירה
dur = N / FPS
hits = "".join(f"[h{n}]" for n in range(len(HITS)))
fc = f"[0:a]atrim=start=19.50:end={19.5+(END_TOG/FPS)*1.06+0.1:.2f},asetpts=PTS-STARTPTS,atempo=1.06,volume=0.55,afade=t=in:d=0.1[m];"
fc += f"[0:a]atrim=start=55.38:end=58.9,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=1.8:d=0.9,adelay={int(END_TOG/FPS*1000)}|{int(END_TOG/FPS*1000)}[e];"
for n, h in enumerate(HITS):
    ms = int(h / FPS * 1000)
    fc += f"aevalsrc='0.9*sin(2*PI*(55+90*exp(-25*t))*t)*exp(-9*t)|0.9*sin(2*PI*(55+90*exp(-25*t))*t)*exp(-9*t)':s=48000:d=0.35,adelay={ms}|{ms}[h{n}];"
fc += f"[m][e]{hits}amix=inputs={2+len(HITS)}:normalize=0,atrim=end={dur:.2f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"
run("ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[a]", "-ac", "2", f"{T}/mix.wav")
run("ffmpeg", "-v", "error", "-y", "-framerate", "25", "-i", f"{od}/%04d.png", "-i", f"{T}/mix.wav",
    "-c:v", "libx264", "-profile:v", "high", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "25",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart", OUT)
print("frames", N, "dur", dur, "hits", HITS, "n", nA, nB, nC)
