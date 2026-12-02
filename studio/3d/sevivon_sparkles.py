# נטע · מושן – ניצוצות זהב מסביבון התלת מימד + הילה + גרעין. בלי טקסט (הטקסט של שירה בשכבה נפרדת).
import sys, os, glob, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
fr = sorted(glob.glob(src + '/f_*.png')); rng = np.random.default_rng(11)
W, H = 1080, 1920; SH = 200; CX, CY = 560, 900 + SH   # מרכז הסביבון (בערך) בפריים 1080
parts = []
def star(d, x, y, r, a):
    c = (255, 214, 120, int(255 * a))
    d.line([(x - r, y), (x + r, y)], fill=c, width=max(1, int(r / 5))); d.line([(x, y - r), (x, y + r)], fill=c, width=max(1, int(r / 5)))
    d.ellipse([x - r / 3.5, y - r / 3.5, x + r / 3.5, y + r / 3.5], fill=(255, 240, 200, int(255 * a)))
for i, f in enumerate(fr):
    im0 = np.asarray(Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS))
    top = Image.fromarray(np.ascontiguousarray(im0[:SH][::-1])).filter(ImageFilter.GaussianBlur(10))
    im = Image.fromarray(np.concatenate([np.asarray(top), im0[:-SH]], 0))
    for _ in range(9 if i < 34 else 3):   # פרץ ניצוצות שנרגע לקראת החיתוך
        ang = rng.uniform(0, 2 * math.pi); sp = rng.uniform(9, 26)
        parts.append([CX + 170 * math.cos(ang), CY - 120 + 220 * rng.uniform(-1, 1), sp * math.cos(ang) + 6, sp * math.sin(ang) - rng.uniform(4, 12), rng.uniform(8, 22), 0, rng.uniform(14, 30)])
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    nxt = []
    for p in parts:
        p[0] += p[2]; p[1] += p[3]; p[3] += 0.6; p[2] *= 0.97; p[5] += 1
        if p[5] < p[6]:
            a = (1 - p[5] / p[6]) * (0.6 + 0.4 * math.sin(p[5] * 1.7) ** 2)
            star(d, p[0], p[1], p[4] * (1 - 0.4 * p[5] / p[6]), a); nxt.append(p)
    parts = nxt
    glow = L.filter(ImageFilter.GaussianBlur(14))
    base = np.asarray(im).astype(np.float32)
    add = (np.asarray(glow).astype(np.float32)[..., :3] * (np.asarray(glow)[..., 3:4] / 255.0) * 1.3 +
           np.asarray(L).astype(np.float32)[..., :3] * (np.asarray(L)[..., 3:4] / 255.0))
    # הילה עדינה לאזורים בהירים
    hi = Image.fromarray(np.clip(base - 170, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(22))
    o = base + add + np.asarray(hi).astype(np.float32) * 0.8
    o += rng.normal(0, 4.0, o.shape[:2])[..., None]   # גרעין
    Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(f'{out}/c_{i:03d}.png')
print(len(fr))
