"""טיקטוק "תעתיקו את התנוחה" (13.12 · טרנד Copy the Monkey – NewEngen 11.12: משהו "נוחת" וכולם קופאים בתנוחה שלו).
הגרסה שלנו: 3 אמנים קופצים (צילום אמיתי, המונטאז' של ישראל 15.40) ← "נחיתה" על 3 תנוחות מהמופע (צילומי Alena Circus Photo)
← שאלה: "איזו הכי קשה להחזיק 10 שניות? 1 · 2 · 3". רק תנוחות עמידה על הרצפה – בלי סלטות/אוויר (בטוח לילדים בבית).
קלינג 0, אין AI, אין פני קהל (רק גב הקהל בפתיח, חתוך ברובו). מוזיקה: C49 של נדב (studio/sound/src/c49.py).
שימוש: python3 -I build.py <out.mp4> <music.wav> [workdir]
"""
import os, shutil, subprocess, sys, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
R = "/home/claude/bravo-circus-instagra"
MON = f"{R}/media/incoming/2026-12-07_israel-show-montage-hd.mp4"
PH = f"{R}/studio/real/photos"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS = sys.argv[1], sys.argv[2]; T = sys.argv[3] if len(sys.argv) > 3 else "/tmp/pose-build"
W, H, FPS = 1080, 1920, 25
OPEN_SS, OPEN_N = 15.62, 19            # 0.76 ש׳: שלושה אמנים קופצים (באוויר 15.70–16.20), הקאט לתנוחה בירידה
# ⚠️ שמות הקבצים בתיקיית התמונות מוחלפים: acro-flip.jpg = הפיה עם הנוצה, ahinoam-feather.jpg = הזוג ההפוך (לא בשימוש – לא בטוח לחיקוי)
# (קובץ, מספר, שם, זום, מרכז x, מרכז y, y של הכותרת או None, y של התווית)
POSES = [("2026-12-01_acro-flip.jpg", "1", "הנוצה", 1.0, 0.5, 0.5, 300, 1350),
         ("2026-12-01_ledcube.jpg", "2", "הקובייה", 1.0, 0.5, 0.5, None, 300),
         ("2026-12-01_juggler-table.jpg", "3", "הכדורים", 1.0, 0.5, 0.5, None, 1330)]
POSE_N, END_N = 40, 71                 # 1.6 ש׳ לכל תנוחה (תיבה של C49) · סיום 2.84 ש׳
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/open"); os.makedirs(f"{T}/out")
run("ffmpeg", "-v", "error", "-y", "-ss", f"{OPEN_SS:.3f}", "-i", MON, "-an", "-vf", f"fps={FPS}",
    "-frames:v", str(OPEN_N), "-start_number", "0", f"{T}/open/%04d.png")
assert len(os.listdir(f"{T}/open")) == OPEN_N
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (20, 12, 30)
F_H = ImageFont.truetype(FONT, 92, layout_engine=ImageFont.Layout.RAQM)
F_N = ImageFont.truetype(FONT, 230, layout_engine=ImageFont.Layout.RAQM)
F_N2 = ImageFont.truetype(FONT, 124, layout_engine=ImageFont.Layout.RAQM)
F_L = ImageFont.truetype(FONT, 96, layout_engine=ImageFont.Layout.RAQM)
F_Q = ImageFont.truetype(FONT, 116, layout_engine=ImageFont.Layout.RAQM)
def text(d, txt, f, y, color, sw=9, rtl=True):
    kw = {"direction": "rtl"} if rtl else {}
    l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=sw, **kw)
    x = (W - 120 - (r - l)) / 2 - l       # ממורכז בתוך האזור הבטוח (120px מימין)
    d.text((x, y), txt, font=f, fill=color + (255,), stroke_width=sw, stroke_fill=INK + (255,), **kw)
    return (int(x + l), int(y + t), int(x + r), int(y + b))
def layer(items):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); bx = [text(d, *it) for it in items]
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh, bx
L_HEAD = layer([("תעתיקו את התנוחה!", F_H, 300, WHITE)])
L_POSE = [layer(([("תעתיקו את התנוחה!", F_H, hy, WHITE)] if hy is not None else []) + [(f"{name} · {n}", F_N2, ly, GOLD, 11)])
          for _, n, name, _, _, _, hy, ly in POSES]
L_END = layer([("איזו הכי קשה", F_Q, 700, WHITE), ("להחזיק 10 שניות?", F_Q, 850, WHITE), ("1 · 2 · 3", F_Q, 1060, GOLD, 10, False)])
for L in [L_HEAD] + L_POSE + [L_END]: print("boxes", L[1])
def cover(path, z, cx, cy):
    im = Image.open(path).convert("RGB"); s = max(W / im.width, H / im.height) * z
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    top = int(min(max(0, im.height * cy - H / 2), im.height - H)); left = int(min(max(0, im.width * cx - W / 2), im.width - W))
    return im.crop((left, top, left + W, top + H))
def zoom(im, z, dx=0, dy=0):
    if z == 1 and dx == 0 and dy == 0: return im
    w2, h2 = int(W * z), int(H * z); im2 = im.resize((w2, h2), Image.LANCZOS)
    x0, y0 = (w2 - W) // 2 + dx, (h2 - H) // 2 + dy
    return im2.crop((x0, y0, x0 + W, y0 + H))
GRADE_OPEN = lambda im: ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.05)).enhance(1.04)
random.seed(49); fi = 0
def save(im, lay=None):
    global fi
    im = im.convert("RGBA")
    if lay: im.alpha_composite(lay)
    im.convert("RGB").save(f"{T}/out/{fi:04d}.png"); fi += 1
# פתיח: punch-in ×1.30 אל הבמה (מוריד את רוב גב הקהל), עם דחיפה איטית
for j in range(OPEN_N):
    im = Image.open(f"{T}/open/{j:04d}.png").convert("RGB")
    save(GRADE_OPEN(zoom(im, 1.30 + 0.004 * j, 0, -70)), L_HEAD[0])
# תנוחות: "נחיתה" = זום 1.14→1.0 בארבעה פריימים + רעידה קטנה, אחר כך דחיפה איטית 1.0→1.03
base = [cover(f"{PH}/{p[0]}", p[3], p[4], p[5]) for p in POSES]
for k, im0 in enumerate(base):
    for j in range(POSE_N):
        if j < 4: z = [1.14, 1.07, 1.03, 1.0][j]; dx, dy = [(0, 0), (-10, 8), (7, -5), (-3, 2)][j]
        else: z = 1.0 + 0.03 * (j - 4) / (POSE_N - 4); dx = dy = 0
        save(zoom(im0, z, dx, dy), L_POSE[k][0])
# סיום: התנוחה הראשונה מעומעמת + שאלה (לולאה חזרה לפתיח)
for j in range(END_N):
    im = ImageEnhance.Brightness(base[0]).enhance(max(0.42, 1 - 0.2 * (j + 1)))
    save(im, L_END[0] if j >= 2 else None)
N = fi; dur = N / FPS; print("frames", N, "dur", dur)
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", MUS,
    "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT)
print("ok", OUT)
