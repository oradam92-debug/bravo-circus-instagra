"""טיקטוק "מה יש בתוך הכדור?" (19.12 · טרנד "Photo Inside a Photo Recap" – NewEngen, 18.12).
זום אינסופי: כדור ← גליל ← קובייה ← לוכד החלומות ← שוב הכדור. הפריים האחרון נכנס לראשון (לולאה).
מקורות (100% צילום אמיתי, רק הבמה): v03 38.12 · v04-naked 14.4 (720p מוגדל) · v03 39.12–40.12 (מנוגן לאחור) · v03 33.40
קלינג 0, אין AI. שימוש: python3 -I build.py <out.mp4> <music.wav> <workdir>
"""
import math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"
V3 = f"{R}/studio/real/2026-12-13_bravo-v03-promo-master.mp4"; V4 = f"{R}/studio/real/2026-12-15_bravo-v04-naked.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS, T = sys.argv[1:4]
W, H, FPS, CX = 1080, 1920, 25, 490
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (20, 12, 30)
ell = lambda cx, cy, a, b: [(cx + a*math.cos(t*math.pi/36), cy + b*math.sin(t*math.pi/36)) for t in range(72)]
# מקור, התחלה, רשימת פריימים, פריימים חיים (אחרי הזום הקודם), פריימי זום, שער (מצולע), מלבן יעד (x0, y0, רוחב), כיתוב, y
S = [
 (V3, 38.11, list(range(0, 17)),      17, 23, ell(145, 505, 50, 50),     (95, 416, 100),  ("מה יש", "בתוך הכדור?"), 1120),
 (V4, 14.07, list(range(0, 36)),      26, 22, ell(701, 1694, 108, 106),  (593, 1502, 216), ("ובתוך", "הגליל?"), 330),
 (V3, 38.99, list(range(28, 2, -1)),  16, 24, [(412, 705), (690, 605), (772, 890), (522, 985)], (412, 475, 360), ("ובתוך", "הקובייה?"), 1130),
 (V3, 33.39, list(range(0, 35)),      25, 23, ell(975, 520, 162, 185),   (812, 283, 268), ("ואתם – על מה", "חלמתם הלילה?"), 1010),
]
PRE = 10                                                    # כמה פריימים של הסצנה הבאה רצים כבר בתוך השער
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/out")
FR = []
for i, (src, ss, idx, *_r) in enumerate(S):
    os.makedirs(f"{T}/{i}")
    vf = "scale=1080:1920:flags=lanczos" + (",unsharp=5:5:0.6" if src == V4 else "")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-i", src, "-an", "-vf", vf, "-frames:v", str(max(idx) + 1), "-start_number", "0", f"{T}/{i}/%03d.png"], check=True)
    def g(p):
        im = Image.open(p).convert("RGB"); return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.06)).enhance(1.04)
    FR.append([g(f"{T}/{i}/{k:03d}.png") for k in idx])
def text(lines, y):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for n, (t, c) in enumerate(zip(lines, (WHITE, GOLD))):
        size = 150
        while True:
            f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM); kw = dict(font=f, direction="rtl", stroke_width=12)
            l, tp, r, b = d.textbbox((0, 0), t, **kw)
            if r - l <= 860: break
            size -= 4
        d.text((CX - (r - l)/2 - l, y + n*170), t, fill=c + (255,), stroke_fill=INK + (255,), **kw)
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v*.6)))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(lay); return sh
TX = [text(s[7], s[8]) for s in S]
def view(im, x, y, w):                                      # חלון (x,y,w) מתוך התמונה ← מסך מלא
    k = w/W; return im.transform((W, H), Image.AFFINE, (k, 0, x, 0, k, y), Image.BICUBIC)
def zoomed(base, inner, poly, rect, p):
    x0, y0, w0 = rect; e = p**1.5*(1 - .25*p) / .75          # התחלה איטית, נחיתה מהירה
    w = W*(w0/W)**e; a = (W - w)/(W - w0); x, y = x0*a, y0*a   # הומותטיה: החלון תמיד בתוך המקור
    out = view(base, x, y, w); k = W/w
    scr = lambda q: ((q[0] - x)*k, (q[1] - y)*k)
    m = 1 + 1.6*max(0, (p - .55)/.45)**1.6                   # השער נפתח לקראת הסוף, והסצנה הבאה גדלה איתו (בלי קצה מלבני)
    wi = min(w, m*w0); hi = wi*H/W; h = w*H/W; lim = lambda v, a, b: max(a, min(b, v))
    ix, iy = scr((lim(x0 + w0/2 - wi/2, x, x + w - wi), lim(y0 + w0*H/W/2 - hi/2, y, y + h - hi))); iw = wi*k
    lay = inner.transform((W, H), Image.AFFINE, (W/iw, 0, -ix*W/iw, 0, W/iw, -iy*W/iw), Image.BICUBIC)
    cx, cy = sum(q[0] for q in poly)/len(poly), sum(q[1] for q in poly)/len(poly)
    pts = [scr((cx + (q[0] - cx)*m, cy + (q[1] - cy)*m)) for q in poly]
    M = Image.new("L", (W, H)); ImageDraw.Draw(M).polygon(pts, fill=255)
    if p < 1: M = M.filter(ImageFilter.GaussianBlur(2 + 5*p))
    box = Image.new("L", (W, H)); ImageDraw.Draw(box).rectangle((ix, iy, ix + iw, iy + iw*H/W), fill=255); M = ImageChops.multiply(M, box)
    fade = min(1, p/.28); M = M.point(lambda v: int(v*fade))
    ring = Image.new("L", (W, H)); ImageDraw.Draw(ring).line(pts + pts[:2], fill=255, width=int(8 + 10*p))
    glow = ring.filter(ImageFilter.GaussianBlur(16 + 14*p)); ga = min(1, p/.15)*max(0, 1 - max(0, p - .6)/.35)
    out.paste(lay, (0, 0), M)
    for g, s in ((glow, 1.0), (ring.filter(ImageFilter.GaussianBlur(2)), .55)): out.paste(Image.new("RGB", (W, H), (255, 226, 150)), (0, 0), g.point(lambda v: int(min(255, v*1.5)*s*ga)))
    return out
def blend(ims): return Image.fromarray(np.mean([np.asarray(i, np.float32) for i in ims], 0).round().astype(np.uint8))
fi = 0
for i, (_s, _a, idx, live, nz, poly, rect, _t, _y) in enumerate(S):
    off = PRE if i else 0; nx = FR[(i + 1) % 4]; assert off + live <= len(idx), i
    for j in range(live + nz):
        if j < live: im = FR[i][off + j].copy()
        else:
            q = j - live; inner = nx[min(q*PRE//nz, PRE - 1) if i < 3 else 0]
            sub = [(q + .45 + .55*d/8)/nz for d in range(1, 9)] if q/nz > .4 else [(q + 1)/nz]
            im = blend([zoomed(FR[i][off + live - 1], inner, poly, rect, p) for p in sub])
        im = im.convert("RGBA"); gone = live + int(nz*(.80 if i == 3 else .62))
        al = min(1, (j + 1)/3) if i else 1
        al *= max(0, min(1, (gone + 4 - j)/4)); L = TX[i]
        if al > 0:
            L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v*al))) if al < 1 else None; im.alpha_composite(L)
        im.convert("RGB").save(f"{T}/out/{fi:04d}.png"); fi += 1
dur = fi/FPS; print("frames", fi, dur); assert fi == 176
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", MUS, "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT], check=True)
