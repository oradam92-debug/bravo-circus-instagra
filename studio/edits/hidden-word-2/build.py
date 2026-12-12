"""מצאו את המילה #2 – "תודה" · ישיבת בוקר 12.12 · דניאל + מיכל + נדב
צילום אמיתי בלבד (פרומו v01 = media/tiktok/real/promo-full-60s.mp4), קלינג 0, אין קהל בפריים (v01 44.0/55.85 = קהל – לא נכנסים).
4 אותיות מוסתרות (ת-ו-ד-ה), כל אחת 7 פריימים. פותח במקפץ הצהוב על הקרש ונגמר במעופף הצהוב שנוחת ליד הקרש = לולאה.
שימוש: python3 build.py <out.mp4> <music.wav> [workdir]"""
import os, sys, shutil, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
R = "/home/claude/bravo-circus-instagra"
V1 = f"{R}/media/tiktok/real/promo-full-60s.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS = sys.argv[1], sys.argv[2]; T = sys.argv[3] if len(sys.argv) > 3 else "/tmp/hw"
W, H, FPS = 1080, 1920, 25
GRADE = "eq=contrast=1.05:saturation=1.04:brightness=0.01"
# (התחלה במקור, פריימים, אות או None, מיקום אות (x,y) לפינה ימנית-עליונה)
CROP = {}
SHOTS = [(42.50, 34, ("ת", 12, (700, 760))),   # מקפץ צהוב – הוק: כבר באוויר מעל הקרש
         (45.60, 30, ("ו", 10, (470, 300))),    # הצמד הצהוב – ריקוד מצחיק
         (33.60, 25, None),                     # הפיה בפרחים – הסחה
         (51.40, 36, ("ד", 15, (110, 360))),    # ליצן הפסים על רולה-בולה
         (53.25, 24, ("ה", 3, (600, 1150))),    # סלטה מול השער
         (54.35, 31, None)]                     # המעופף הצהוב נופל לקרש – שאלה; חוזר להוק
LETTER_LEN = 7
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
frames = []
for si, (ss, nf, let) in enumerate(SHOTS):
    d = f"{T}/s{si}"; os.makedirs(d)
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-i", V1, "-an", "-frames:v", str(nf),
        "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos,{CROP.get(si, '')}{GRADE}", "-start_number", "0", f"{d}/%04d.png")
    fr = sorted(os.listdir(d)); assert len(fr) == nf, (si, len(fr))
    for j, x in enumerate(fr): frames.append((f"{d}/{x}", si, j))
N = len(frames); print("frames", N, "dur", N / FPS)
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (46, 16, 72)
F_T = ImageFont.truetype(FONT, 92, layout_engine=ImageFont.Layout.RAQM)
F_S = ImageFont.truetype(FONT, 80, layout_engine=ImageFont.Layout.RAQM)
F_L = ImageFont.truetype(FONT, 300, layout_engine=ImageFont.Layout.RAQM)
def ctext(d, txt, f, y, color, sw=8):
    l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=sw, direction="rtl")
    x = (W - (r - l)) / 2 - l
    d.text((x, y), txt, font=f, fill=color + (255,), stroke_width=sw, stroke_fill=INK + (255,), direction="rtl")
    return (int(x + l), int(y + t), int(x + r), int(y + b))
def shadow(lay):
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh
BOXES = []
def card(kind, let=None):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    if kind == "hook":
        BOXES.append(("hook", ctext(d, "עוד מילה מוסתרת", F_T, 1240, GOLD)))
        BOXES.append(("hook2", ctext(d, "4 אותיות", F_S, 1360, WHITE)))
    if kind == "q":
        BOXES.append(("q1", ctext(d, "נו? מה המילה?", F_T, 1210, GOLD)))
        BOXES.append(("q2", ctext(d, "כתבו בתגובות", F_S, 1340, WHITE)))
    if let:
        ch, (x, y) = let
        d.text((x, y), ch, font=F_L, fill=GOLD + (235,), stroke_width=10, stroke_fill=INK + (255,))
        BOXES.append(("letter " + ch, d.textbbox((x, y), ch, font=F_L, stroke_width=10)))
    return shadow(lay)
cache = {}
HOOK_END = 34 + 30          # כרטיס ההוק עד סוף שוט 2
Q_START = 34 + 30 + 25 + 36 + 12   # השאלה מתחילה אחרי האות ה
for fi, (p, si, j) in enumerate(frames):
    let = SHOTS[si][2]; show_let = let and let[1] <= j < let[1] + LETTER_LEN
    kind = "q" if fi >= Q_START else ("hook" if fi < HOOK_END else None)
    key = (kind, let[0] if show_let else None)
    if key not in cache: cache[key] = card(kind, (let[0], let[2]) if show_let else None)
    im = Image.open(p).convert("RGB")
    if kind == "q": im = ImageEnhance.Brightness(im).enhance(0.55)
    im = im.convert("RGBA"); im.alpha_composite(cache[key]); im.convert("RGB").save(f"{T}/out/{fi:04d}.png")
print("boxes", BOXES)
dur = N / FPS
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", MUS,
    "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT)
