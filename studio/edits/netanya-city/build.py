"""סטורי/רילס עיר – נתניה (מופע 11.12 12:00) · ישיבת בוקר 9.12 · נבנה על התבנית של rishon-city
מוזיקה: C05 פסנתר רך (72 BPM, נדב) – לא עלה אף פעם. שוטים: אש 2.12–3.48, אווירית סגולה 16.00–16.56 (לפני הטקסט הצרוב ב-16.58), הנסיכות 1.10, הפיה 33.45, רצועות 49.40.
לולאה: השוט האחרון = תחילת שוט האש (2.14) שממשיך ישר לפריים 0 (2.62).
---- התבנית המקורית: רילס עיר – ראשון לציון (מופע 10.12) · ישיבת בוקר 8.12 · צילום אמיתי בלבד (פרומו v01 + 2 סטילס Alena), קלינג 0.
מוזיקה: C07 דרבוקה ועוד (100 BPM, נדב) – לא היה בשימוש. קאט כל ~1.2 ש׳ (2 פעמות).
שוטים שונים מרילס באר שבע (7.12). לולאה: השוט האחרון (נחיתה על הקרש) ממשיך לשיגור שבפריים 0.

נקודות קאט במקור (select scene>0.25): 25.96, 28.64, 39.00, 40.52, 42.36, 44.00, 51.24, 52.88 – כל שוט מתחיל ≥0.04 אחרי קאט.
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V1 = f"{R}/media/tiktok/real/promo-full-60s.mp4"
PH = f"{R}/studio/real/photos"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
MUS = f"{R}/studio/sound/cues/C05-tender-piano.m4a"
OS = sys.argv[1]; OF = None; T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/nt"
W, H, FPS = 1080, 1920, 25
SEGS = [("v", 2.62, 21, 1),   # הוק: להטוטן האש באמצע תנועה
        ("v", 16.08, 12, 2),  # אווירית בסגול (16.00–16.04 עוד יש טקסט צרוב מהשוט הקודם; נגמר לפני 16.58)
        ("v", 1.10, 20, 3),   # הילדה והפיה הולכות יד ביד
        ("v", 33.45, 32, 3),  # הפיה (הכרטיס למטה – לא על הפנים)
        ("v", 49.40, 28, 4),  # רצועות – הפוך באוויר
        ("v", 2.14, 12, 4)]   # תחילת שוט האש ← ממשיך לפריים 0 (לולאה)
CARDS = {0: [], 1: ["נתניה,", "מחר בצהריים"], 2: ["היכל התרבות", "12:00"], 3: ["ילדה, פיה", "וחלום אחד"], 4: ["להטוטים, אוויר", "או קסם?"]}
GRADE = "eq=contrast=1.05:saturation=1.06"
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base")
n0 = 0; cardof = []; cuts = [0]
for i, (k, src, nf, c) in enumerate(SEGS):
    d = f"{T}/s{i}"; os.makedirs(d)
    if k == "v":
        run("ffmpeg", "-v", "error", "-y", "-ss", f"{src:.3f}", "-i", V1, "-frames:v", str(nf), "-vf",
            f"scale={W}:{H}:flags=lanczos,fps={FPS},{GRADE}", "-start_number", "0", f"{d}/%04d.png")
    else:
        im = Image.open(f"{PH}/{src}").convert("RGB")
        sc = max(W / im.width, H / im.height); im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
        x0 = (im.width - W) // 2; y0 = (im.height - H) // 2; im = im.crop((x0, y0, x0 + W, y0 + H)); im.save(f"{d}/src.png")
        run("ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{d}/src.png", "-frames:v", str(nf), "-vf",
            f"scale={W*2}:{H*2},zoompan=z='1+0.003*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},{GRADE}",
            "-start_number", "0", f"{d}/%04d.png"); os.remove(f"{d}/src.png")
    fr = sorted(os.listdir(d)); assert len(fr) == nf, (i, len(fr))
    for j, x in enumerate(fr): shutil.move(f"{d}/{x}", f"{T}/base/{n0+j:04d}.png")
    cardof += [c] * nf; n0 += nf; cuts.append(n0)
N = n0; print("frames", N, "dur", N / FPS, "cuts", cuts)
WHITE, GOLD, INK = (255, 255, 255), (246, 200, 76), (46, 16, 72)
def layer(c, w, h, y0):
    sz = 110
    while True:
        f = ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)
        if not CARDS[c]: break
        ww = max(ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), t_, font=f, stroke_width=9, direction="rtl")[2] for t_ in CARDS[c])
        if ww <= 760: break
        sz -= 4
    lay = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(lay); bx = []
    for li, txt in enumerate(CARDS[c]):
        col = GOLD if c in (1, 4) else WHITE
        l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=9, direction="rtl")
        x = (w - 120 - (r - l)) / 2 - l; y = y0 + li * 132
        d.text((x, y), txt, font=f, fill=col + (255,), stroke_width=9, stroke_fill=INK + (255,), direction="rtl")
        bx.append((int(x + l), int(y + t), int(x + r), int(y + b)))
    sh = Image.new("RGBA", (w, h)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh, bx
FY = 1350; CROP = (H - FY) // 2 - 60
for tag, (w, h, top, ty) in {"story": (W, H, 0, 300)}.items():
    os.makedirs(f"{T}/{tag}"); cache = {}; boxes = {}
    for fi in range(N):
        c = cardof[fi]
        if c not in cache: cache[c] = layer(c, w, h, 1240 if c in (1, 3) else ty); boxes[c] = cache[c][1]
        im = Image.open(f"{T}/base/{fi:04d}.png").convert("RGBA").crop((0, top, W, top + h))
        im.alpha_composite(cache[c][0]); im.convert("RGB").save(f"{T}/{tag}/{fi:04d}.png")
    print(tag, "boxes", boxes)
dur = N / FPS
for tag, out in (("story", OS),):
    run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/{tag}/%04d.png", "-i", MUS,
        "-filter_complex", f"[1:a]atrim=0:{dur:.2f},afade=t=in:d=0.04,afade=t=out:st={dur-0.3:.2f}:d=0.3,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
        "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", f"{T}/pre_{tag}.mp4")
    run("ffmpeg", "-v", "error", "-y", "-i", f"{T}/pre_{tag}.mp4", "-c:v", "copy", "-af", "volume=-0.2dB,alimiter=limit=0.79:level=false,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
print("ok")
