"""Main Pesach poster – photographic art layer.
Plate + backlit real performers coming out of the dream gate + finishing.
usage: python3 compose_main.py plate.jpg hero.png fairy.png girl.png out.png
Coordinates are in 1080x1920 poster px; the plate is any 9:16 size.
"""
import sys, numpy as np, cv2
from PIL import Image
plate_p, hero_p, fairy_p, girl_p, out_p = sys.argv[1:6]
P = np.array(Image.open(plate_p).convert('RGB')).astype(np.float32)
H, W = P.shape[:2]; k = W / 1080
yy, xx = np.mgrid[0:H, 0:W]

def load(path, left, top, height, top_fade=0.0, warm=(1.07, 0.97, 0.86), gain=0.93):
    im = Image.open(path).convert('RGBA'); im = im.crop(im.split()[3].getbbox())
    hh = int(height*k); ww = int(im.width*hh/im.height)
    im = im.resize((ww, hh), Image.LANCZOS)
    h = np.array(im).astype(np.float32); rgb, a = h[..., :3], h[..., 3]/255
    a[a < 0.25] = 0
    if top_fade:
        a *= np.clip((np.arange(hh)/hh - top_fade*0.2)/top_fade, 0, 1)[:, None]
    rgb = rgb*np.array(warm); g = rgb.mean(2, keepdims=True); rgb = g+(rgb-g)*0.9
    rgb = np.clip(128+(rgb-128)*1.16, 0, 255)*gain
    x0, y0 = int(left*k), int(top*k)
    A = np.zeros((H, W), np.float32); R = np.zeros((H, W, 3), np.float32)
    ys, xs = slice(y0, y0+hh), slice(x0, x0+ww)
    A[ys, xs] = a[:H-y0, :W-x0]; R[ys, xs] = rgb[:H-y0, :W-x0]
    return A, R, (x0, y0, ww, hh)

def comp(base, A, R, rim=0.55, wrap=0.18, halo=8):
    inner = cv2.erode((A > 0.5).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
    edge = cv2.GaussianBlur(np.clip(A-inner, 0, 1), (0, 0), 3.5)
    bgb = cv2.GaussianBlur(base, (0, 0), 18)
    wr = cv2.GaussianBlur(np.clip(A-cv2.erode(A, np.ones((25, 25), np.uint8)), 0, 1), (0, 0), 8)
    lit = R*(1-edge[..., None]*rim) + np.array([255, 240, 205])*edge[..., None]*rim
    lit = lit*(1-wr[..., None]*wrap) + bgb*wr[..., None]*wrap
    out = base*(1-A[..., None]) + lit*A[..., None]
    hl = cv2.GaussianBlur(cv2.dilate(A, np.ones((15, 15), np.uint8)), (0, 0), 22)
    return out + (hl*halo)[..., None]*np.array([1, 0.93, 0.78])

def floor_shadow(base, cx, fy, w):
    # backlit: soft shadow stretched toward the viewer
    d = ((xx-cx*k)/(w*k*0.55))**2 + ((yy-(fy+10)*k)/(18*k))**2
    s = np.clip(1-d, 0, 1)**1.5*0.35
    return base*(1-s[..., None])

# soft back-glow in the doorway
d = np.sqrt(((xx-W*0.5)/(W*0.26))**2 + ((yy-H*0.47)/(H*0.19))**2)
P = P + (np.clip(1-d, 0, 1)**2*14)[..., None]*np.array([1.0, 0.92, 0.75])

# --- aerialist (hero), a bit smaller so the walkers fit under her
HERO = dict(left=0, top=518, height=650)
_im = Image.open(hero_p); _bb = _im.split()[3].getbbox(); _w = (_bb[2]-_bb[0])*HERO['height']/(_bb[3]-_bb[1])
HERO['left'] = 540 - 0.4*_w
Ah, Rh, (hx, hy, hw, hh) = load(hero_p, **HERO, top_fade=0.16)
out = comp(P, Ah, Rh)
# --- optional walkers (girl / Ahinoam); pass "-" to leave them out
FLOOR = 1312
Ag = np.zeros((H, W), np.float32); Af = np.zeros((H, W), np.float32)
if girl_p != '-':
    Ag, Rg, (gx, gy, gw, gh) = load(girl_p, left=384, top=FLOOR-215, height=215, gain=0.86)
    out = floor_shadow(out, (gx+gw/2)/k, FLOOR, gw/k); out = comp(out, Ag, Rg, rim=0.6, halo=6)
if fairy_p != '-':
    Af, Rf, (fx, fy, fw, fh) = load(fairy_p, left=690, top=FLOOR-240, height=240, gain=0.88)
    out = floor_shadow(out, (fx+fw/2)/k, FLOOR, fw/k*0.8); out = comp(out, Af, Rf, rim=0.6, halo=6)

# --- emissive ball in the aerialist's hand
bx, by = hx+int(0.905*hw), hy+int(0.685*hh)
db = np.sqrt((xx-bx)**2 + (yy-by)**2)
A_all = np.clip(Ah+Ag+Af, 0, 1)
out *= (1-np.exp(-((db-30*k)/(34*k))**2)*0.30*(1-A_all))[..., None]
out += (np.exp(-(db/(14*k))**2)*25 + np.exp(-(db/(70*k))**2)*30)[..., None]*np.array([1, 0.95, 0.82])

# --- floor: deepen bottom gently, keep the compass floor visible
t = np.clip((yy/H-0.74)/0.10, 0, 1)
out = out*(1-t[..., None]*0.35) + np.array([20, 18, 58])*t[..., None]*0.35
# --- finishing: bloom, vignette, grain
bright = np.clip((out-215)*1.8, 0, 255)
out += cv2.GaussianBlur(bright, (0, 0), W*0.014)*0.18
dv = np.sqrt(((xx-W/2)/(W/2))**2 + ((yy-H*0.45)/(H*0.62))**2)
out *= np.clip(1.06-0.26*dv**2, 0.62, 1.0)[..., None]
out += np.random.default_rng(7).normal(0, 2.6, out.shape)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(out_p)
print('saved', out_p, (W, H), 'hero', hx/k, hy/k, hw/k, hh/k, 'ball', bx/k, by/k)
