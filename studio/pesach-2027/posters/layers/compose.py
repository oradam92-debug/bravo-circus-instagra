"""Layered poster compositor – Cirque-level finishing.
Layers: plate -> glow behind hero -> real hero (graded, rim light, shadow) -> Ahinoam fairy (graded)
-> plaque (raised) -> Kupat logo (bottom center) -> finishing (bloom, vignette, grain) -> AI label.
"""
import sys, numpy as np, cv2
from PIL import Image, ImageFilter, ImageDraw, ImageFont

R = '/tmp/claude-0/-home-claude-bravo-circus-instagra/2da11b58-911c-5dd5-80de-00b56276f8d7/scratchpad/poster/'
plate_path, out_path = sys.argv[1], sys.argv[2]
cfg = dict(hero_h=0.40, hero_cx=0.50, hero_top=0.255, fairy_h=0.15, fairy_cx=0.30, fairy_bottom=0.80,
           plaque_w=0.46, plaque_cy=0.835, logo_w=0.27, logo_bottom=0.035)
for kv in sys.argv[3:]:
    k, v = kv.split('='); cfg[k] = float(v)

plate = Image.open(plate_path).convert('RGB')
W, H = plate.size
canvas = plate.convert('RGBA')

def grade(img, warm=(1.08, 1.0, 0.86), lift=6, sat=1.0):
    a = np.array(img).astype(float)
    rgb = a[..., :3]
    rgb = rgb * np.array(warm) + lift
    if sat != 1.0:
        g = rgb.mean(axis=2, keepdims=True); rgb = g + (rgb - g) * sat
    a[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

def rim(img, color=(255, 236, 190), strength=0.55, width=9):
    a = np.array(img).astype(float)
    alpha = a[..., 3]
    inner = cv2.erode((alpha > 128).astype(np.uint8), np.ones((width, width), np.uint8))
    edge = ((alpha > 128).astype(np.uint8) - inner).astype(float)
    edge = cv2.GaussianBlur(edge, (0, 0), width / 2)
    for i, c in enumerate(color):
        a[..., i] = a[..., i] * (1 - edge * strength) + c * edge * strength
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')

def place(layer, x, y):
    canvas.alpha_composite(layer, (int(x), int(y)))

# glow behind hero
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
cx, cy = W * cfg['hero_cx'], H * (cfg['hero_top'] + cfg['hero_h'] * 0.45)
rr = W * 0.30
gd.ellipse([cx - rr, cy - rr * 1.25, cx + rr, cy + rr * 1.25], fill=(255, 244, 215, 120))
glow = glow.filter(ImageFilter.GaussianBlur(W * 0.08))
canvas.alpha_composite(glow)

# hero
hero = Image.open(R + 'real/hero-cut.png').convert('RGBA')
hh = int(H * cfg['hero_h']); hw = int(hero.width * hh / hero.height)
hero = hero.resize((hw, hh), Image.LANCZOS)
hero = rim(grade(hero, warm=(1.03, 1.0, 0.93), lift=2, sat=1.03))
# fade top of rope into the light
a = np.array(hero); fade = np.clip(np.arange(hh) / (hh * 0.18), 0, 1); a[..., 3] = (a[..., 3] * fade[:, None]).astype(np.uint8)
hero = Image.fromarray(a, 'RGBA')
place(hero, W * cfg['hero_cx'] - hw / 2, H * cfg['hero_top'])

# fairy (Ahinoam)
fairy = Image.open(R + 'real/fairy-cut.png').convert('RGBA')
fa = np.array(fairy); al = fa[..., 3].astype(float)
fairy = Image.fromarray(fa, 'RGBA')
fh = int(H * cfg['fairy_h']); fw = int(fairy.width * fh / fairy.height)
fairy = fairy.resize((fw, fh), Image.LANCZOS)
fairy = rim(grade(fairy, warm=(1.30, 1.08, 0.78), lift=22, sat=0.9), strength=0.5, width=6)
# contact shadow
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
fx, fb = W * cfg['fairy_cx'], H * cfg['fairy_bottom']
sd.ellipse([fx - fw * 0.45, fb - fh * 0.03, fx + fw * 0.45, fb + fh * 0.03], fill=(0, 0, 0, 140))
canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
place(fairy, fx - fw / 2, fb - fh)

# bottom darkening band for logo
band = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = np.zeros((H, W, 4), np.uint8)
ys = np.arange(H); t = np.clip((ys - H * 0.86) / (H * 0.07), 0, 1)
bd[..., 0], bd[..., 1], bd[..., 2] = 8, 8, 26; bd[..., 3] = (t[:, None] * 235).astype(np.uint8)
canvas.alpha_composite(Image.fromarray(bd, 'RGBA'))

# plaque
pl = Image.open(R + 'real/plaque.png').convert('RGBA')
pw = int(W * cfg['plaque_w']); ph = int(pl.height * pw / pl.width)
pl = pl.resize((pw, ph), Image.LANCZOS)
ps = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ps.paste((0, 0, 0, 150), (int(W / 2 - pw / 2 + 8), int(H * cfg['plaque_cy'] - ph / 2 + 14)), pl.split()[3])
canvas.alpha_composite(ps.filter(ImageFilter.GaussianBlur(14)))
place(pl, W / 2 - pw / 2, H * cfg['plaque_cy'] - ph / 2)

# kupat logo
lg = Image.open('/home/claude/bravo-circus-instagra/brand/logos/kupat-tlv-white.png').convert('RGBA')
lw = int(W * cfg['logo_w']); lh = int(lg.height * lw / lg.width)
lg = lg.resize((lw, lh), Image.LANCZOS)
place(lg, W / 2 - lw / 2, H * (1 - cfg['logo_bottom']) - lh)

# finishing: bloom, vignette, grain
img = np.array(canvas.convert('RGB')).astype(float)
bright = np.clip((img - 200) * 2.2, 0, 255)
bloom = cv2.GaussianBlur(bright, (0, 0), W * 0.012)
img = img + bloom * 0.35
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.48) / (H * 0.62)) ** 2)
img *= np.clip(1.08 - 0.32 * d ** 2, 0.55, 1)[..., None]
rng = np.random.default_rng(7); img += rng.normal(0, 3.2, img.shape)
out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
out.save(out_path)
print('saved', out_path, out.size)
