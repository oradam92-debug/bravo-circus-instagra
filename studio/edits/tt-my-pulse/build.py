"""טיקטוק "הדופק שלי בקרקס" (17.12 · טרנד "Countdown that saves the best for last" – Volume, 16.12).
הוק ← מקום 3 ← מקום 2 ← מקום 1 (הדופק "נעלם" כשהמעופף יוצא מהפריים) ← שאלה. לב ומד דופק מסונכרנים ל-C54.
מקורות (100% צילום אמיתי, רק הבמה, בלי קהל): v03 18.92 · 32.16 · 49.36 · 31.32 | v04-naked 10.92 (720p מוגדל; ב-v03 יש כיתוב צרוב)
קלינג 0, אין AI. שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import math, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V3 = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"; V4 = f"{R}/studio/real/2026-12-15_bravo-v04-naked.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS = 1080, 1920, 25
GOLD, WHITE, INK, RED = (246, 200, 76), (255, 255, 255), (20, 12, 30), (235, 48, 66)
BEATS = [0, .6, 1.2, 1.852, 2.48, 2.909, 3.32, 3.653, 3.987, 4.32, 4.84, 5.04, 5.24, 5.84, 6.44]
# מזהה, מקור, התחלה, חיים, קפואים, שורות, (מספר, דופק, y של היחידה), עמעום
SHOTS = [
 ("a", V3, 18.92, 30, 0, [("דירגתי מה הכי", 128, 1070, WHITE), ("הקפיץ לי את הדופק", 112, 1215, GOLD)], None, 1),
 ("b", V3, 32.16, 31, 1, [], ("3", "92", 280), 1),
 ("c", V3, 49.36, 21, 0, [], ("2", "140", 280), 1),
 ("d", V4, 10.92, 48, 0, [], ("1", "180", 900), 1),
 ("e", V3, 31.32, 14, 29, [("ומה מקום 1", 140, 1060, WHITE), ("אצלכם?", 170, 1210, GOLD)], None, 0.72),
]
STOP = (4.36, 4.84)
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
F = lambda s: ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
def shadow(lay):
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.6)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh
def text(d, txt, size, cx, y, color):
    f = F(size); kw = dict(direction="rtl", stroke_width=11); l, t, r, b = d.textbbox((0, 0), txt, font=f, **kw)
    x = cx - (r - l) / 2 - l; d.text((x, y - t), txt, font=f, fill=color + (255,), stroke_fill=INK + (255,), **kw)
    bx = (int(x + l), y, int(x + r), y + b - t)
    assert bx[0] >= 30 and bx[2] <= 965 and bx[1] >= 250 and bx[3] <= 1500, (txt, bx); return bx
def layer(items):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for txt, s, y, c in items: print("box", txt, text(d, txt, s, 480, y, c))
    return shadow(lay)
def beat(t):                                           # 1 על הפעימה, דועך
    p = [t - b for b in BEATS if t - b >= -0.005]; return math.exp(-p[-1] / 0.09) if p else 0
def ecg(t):                                            # צורת גל ביחס לזמן הפעימות
    if STOP[0] - .02 <= t < STOP[1] - .04: return 0
    v = 0
    for b in BEATS:
        u = t - b
        if -.1 < u < .3:
            v += 1.0*math.exp(-(u/.012)**2) - .35*math.exp(-((u-.03)/.014)**2) + .18*math.exp(-((u-.13)/.035)**2) - .12*math.exp(-((u+.03)/.012)**2)
    return v
HB = 4
def heart(size):
    s = size * HB; im = Image.new("RGBA", (int(s*1.3), int(s*1.3))); d = ImageDraw.Draw(im); c = s*.65
    pts = [(c + 16*math.sin(a)**3 * s/34, c - (13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a)) * s/34) for a in [i*math.pi/60 for i in range(120)]]
    d.polygon(pts, fill=RED + (255,)); d.line(pts + pts[:2], fill=INK + (255,), width=9*HB, joint="curve")
    inner = [(c + (x-c)*.97, c + (y-c)*.97) for x, y in pts]; d.polygon(inner, fill=RED + (255,))
    return im.resize((im.width//HB, im.height//HB), Image.LANCZOS)
def line(im, t, x0, x1, y, amp):                        # מד דופק שנע – הקצה הימני הוא "עכשיו"
    lay = Image.new("RGBA", (W*2, 600)); d = ImageDraw.Draw(lay); span = 1.1
    pts = [(2*x, 300 - 2*amp*ecg(t - (x1 - x)/(x1 - x0)*span)) for x in [x0 + i*.5 for i in range(int((x1-x0)*2)+1)]]
    d.line(pts, fill=INK + (255,), width=26, joint="curve"); d.line(pts, fill=GOLD + (255,), width=12, joint="curve")
    ex, ey = pts[-1]; d.ellipse((ex-17, ey-17, ex+17, ey+17), fill=WHITE + (255,), outline=INK + (255,), width=5)
    im.alpha_composite(lay.resize((W, 300), Image.LANCZOS), (0, y - 150))
def zoom(im, z):
    w2, h2 = int(W*z), int(H*z); x, y = (w2-W)//2, (h2-H)//2; return im.resize((w2, h2), Image.LANCZOS).crop((x, y, x+W, y+H))
fi = 0
for k, src, ss, live, hold, items, hud, dim in SHOTS:
    os.makedirs(f"{T}/{k}")
    vf = "scale=1080:1920:flags=lanczos" + (",unsharp=5:5:0.6" if src == V4 else "")
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{live/FPS+.02:.3f}", "-i", src, "-an", "-vf", vf, "-frames:v", str(live), "-start_number", "0", f"{T}/{k}/%04d.png")
    got = len(os.listdir(f"{T}/{k}")); assert got == live, (k, got)
    L0 = layer(items) if items else None
    if hud:
        hl = Image.new("RGBA", (W, H)); text(ImageDraw.Draw(hl), hud[0], 400, 790, hud[2], GOLD); D0 = shadow(hl)
        B0 = {}
        for s in (hud[1], "???"):
            q = Image.new("RGBA", (W, H)); text(ImageDraw.Draw(q), s, 130, 845, hud[2] + 345, WHITE); B0[s] = shadow(q)
    for j in range(live + hold):
        t = fi / FPS; im = Image.open(f"{T}/{k}/{min(j, live-1):04d}.png").convert("RGB"); b = beat(t)
        z = 1 + .018*b + (.0016*(j-live+1) if j >= live else 0)
        if z > 1.001: im = zoom(im, z)
        im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.06)).enhance(1.04)
        if dim < 1: im = ImageEnhance.Brightness(im).enhance(max(dim, 1 - .05*j))
        im = im.convert("RGBA")
        if hud:
            stop = STOP[0] <= t < STOP[1]
            p = [1.25, 1.1, 1.0][min(j, 2)]; y = hud[2]
            if k != "d" or j < 43: im.alpha_composite(D0 if p == 1 else D0.transform((W, H), Image.AFFINE, (1/p, 0, 790*(1-1/p), 0, 1/p, (y+160)*(1-1/p)), Image.BICUBIC))
            im.alpha_composite(B0["???" if stop else hud[1]])
            h = heart(int(100*(1 + .28*b))); im.alpha_composite(h, (650 - h.width//2, y + 400 - h.height//2))
            line(im, t, 560, 955, y + 560, 75)
        else:
            im.alpha_composite(L0); line(im, t, 120, 840, 1440, 45)
        im.convert("RGB").save(f"{T}/out/{fi:04d}.png"); fi += 1
dur = fi / FPS; print("frames", fi, "dur", dur); assert abs(dur - 6.96) < 1e-6
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", MUS, "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT)
