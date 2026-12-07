"""רילס עיר – באר שבע (מופע 9.12) · ישיבת בוקר 7.12 · צילום אמיתי בלבד (v01 + 2 סטילס Alena), קלינג 0.
מוזיקה: C06 גרוב תופים ומחיאות (נדב) – לא היה בשימוש.
שימוש: python3 -I build.py <out_feed.mp4> <out_story.mp4> [workdir]
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V1 = f"{R}/media/tiktok/real/promo-full-60s.mp4"
PH = f"{R}/studio/real/photos"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
MUS = f"{R}/studio/sound/cues/C06-upbeat-groove-120.m4a"
OF, OS = sys.argv[1], sys.argv[2]; T = sys.argv[3] if len(sys.argv) > 3 else "/tmp/bs"
W, H, FPS = 1080, 1920, 25
# (מקור, התחלה, פריימים, כרטיס טקסט)
SEGS = [("v", 3.48, 23, 1),   # אווירית עם כנפיים – באוויר (הוק)
        ("v", 27.10, 32, 1),  # אקרובטית ברשת
        ("p", "2026-12-01_ahinoam-feather.jpg", 25, 2),  # סלטה של הזברות (Alena) – push-in
        ("v", 38.12, 22, 2),  # ג'אגלר בלבן
        ("v", 20.20, 35, 3),  # מימ בפסים (אחרי הבזק צהוב ב-20.0)
        ("v", 32.20, 30, 3),  # איזון על הקובייה
        ("p", "2026-12-01_silks-dreamcatcher.jpg", 25, 4),  # בדים (Alena)
        ("v", 0.00, 22, 4)]   # בדים כתומים – חוזר להוק (לולאה)
CARDS = {1: ["באר שבע,"], 2: ["מחר החלום"], 3: ["מגיע אליכם"], 4: ["מי בא", "איתנו?"]}
# שוטים עם פס שחור בתחתית המקור (cropdetect): הגדלה מהחלק העליון
ZB = {1: "crop=940:1672:70:0,scale=1080:1920:flags=lanczos,setsar=1", 3: "crop=998:1776:41:0,scale=1080:1920:flags=lanczos,setsar=1"}
GRADE = "eq=contrast=1.05:saturation=1.08"
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base")
n0 = 0; cardof = []; cuts = [0]
for i, (k, src, nf, c) in enumerate(SEGS):
    d = f"{T}/s{i}"; os.makedirs(d)
    if k == "v":
        run("ffmpeg", "-v", "error", "-y", "-ss", f"{src:.3f}", "-i", V1, "-frames:v", str(nf), "-vf",
            f"scale={W}:{H}:flags=lanczos,{ZB.get(i,'null')},fps={FPS},{GRADE}", "-start_number", "0", f"{d}/%04d.png")
    else:
        im = Image.open(f"{PH}/{src}").convert("RGB")
        sc = W / im.width; im = im.resize((W, round(im.height * sc)), Image.LANCZOS)
        y0 = (im.height - H) // 2; im = im.crop((0, y0, W, y0 + H)); im.save(f"{d}/src.png")
        run("ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{d}/src.png", "-frames:v", str(nf), "-vf",
            f"scale={W*2}:{H*2},zoompan=z='1+0.0025*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},{GRADE}",
            "-start_number", "0", f"{d}/%04d.png"); os.remove(f"{d}/src.png")
    fr = sorted(os.listdir(d)); assert len(fr) == nf, (i, len(fr))
    for j, x in enumerate(fr): shutil.move(f"{d}/{x}", f"{T}/base/{n0+j:04d}.png")
    cardof += [c] * nf; n0 += nf; cuts.append(n0)
N = n0; print("frames", N, "dur", N / FPS, "cuts", cuts)
WHITE, GOLD, INK = (255, 255, 255), (246, 200, 76), (46, 16, 72)
def layer(c, w, h, y0):
    f = ImageFont.truetype(FONT, 118, layout_engine=ImageFont.Layout.RAQM)
    lay = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(lay); bx = []
    for li, txt in enumerate(CARDS[c]):
        col = GOLD if c in (1, 4) else WHITE
        l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=9, direction="rtl")
        x = (w - 120 - (r - l)) / 2 - l + 0; y = y0 + li * 140
        d.text((x, y), txt, font=f, fill=col + (255,), stroke_width=9, stroke_fill=INK + (255,), direction="rtl")
        bx.append((int(x + l), int(y + t), int(x + r), int(y + b)))
    sh = Image.new("RGBA", (w, h)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh, bx
FY = 1350; CROP = (H - FY) // 2 - 60  # חיתוך 4:5 קצת מעל המרכז (האמנים באוויר)
for tag, (w, h, top, ty) in {"story": (W, H, 0, 300), "feed": (W, FY, CROP, 270)}.items():
    os.makedirs(f"{T}/{tag}"); cache = {}; boxes = {}
    for fi in range(N):
        c = cardof[fi]
        if c not in cache: cache[c] = layer(c, w, h, ty); boxes[c] = cache[c][1]
        im = Image.open(f"{T}/base/{fi:04d}.png").convert("RGBA").crop((0, top, W, top + h))
        im.alpha_composite(cache[c][0]); im.convert("RGB").save(f"{T}/{tag}/{fi:04d}.png")
    print(tag, "boxes", boxes)
dur = N / FPS
for tag, out in (("feed", OF), ("story", OS)):
    run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/{tag}/%04d.png", "-i", MUS,
        "-filter_complex", f"[1:a]atrim=0:{dur:.2f},afade=t=in:d=0.04,afade=t=out:st={dur-0.3:.2f}:d=0.3,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
        "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", out)
print("ok")
