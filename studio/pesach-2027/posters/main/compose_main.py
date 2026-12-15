"""Main Pesach poster – photographic art layer.
Plate + backlit real performers coming out of the dream gate + finishing.
usage: python3 compose_main.py plate.jpg hero.png fairy.png girl.png out.png
Coordinates are in 1080x1920 poster px; the plate is any 9:16 size.
"""
import sys, os, numpy as np, cv2
from PIL import Image
plate_p, hero_p, fairy_p, girl_p, out_p = sys.argv[1:6]
P = np.array(Image.open(plate_p).convert('RGB')).astype(np.float32)
H, W = P.shape[:2]; k = W / 1080
yy, xx = np.mgrid[0:H, 0:W]

def load(path, left, top, height, top_fade=0.0, warm=(1.02, 0.99, 0.95), gain=0.84, net_top=0.0, fade_band=None, clean=False):
    im = Image.open(path).convert('RGBA'); im = im.crop(im.split()[3].getbbox())
    hh = int(height*k); ww = int(im.width*hh/im.height)
    im = im.resize((ww, hh), Image.LANCZOS)
    h = np.array(im).astype(np.float32); rgb, a = h[..., :3], h[..., 3]/255
    # matte: choke 1px + soften (no hard threshold -> no dark blobby hair edge)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((5, 5) if gain > 1 else (3, 3), np.uint8)), (0, 0), 0.8)
    if net_top:   # the net: make the gaps between the cords transparent (local-contrast key)
        L = rgb.mean(2); n = int(hh*net_top)
        key = np.clip((L - cv2.GaussianBlur(L, (0, 0), 3))/10 + 0.5, 0, 1)
        ramp = np.clip((np.arange(hh) - n*0.85)/(n*0.15), 0, 1)[:, None]      # blend back to solid below the net
        a = a*(key*(1-ramp) + ramp)
    if fade_band:   # alpha 0 above fade_band[0], full below fade_band[1] (fractions of the cutout height)
        a *= np.clip((np.arange(hh)/hh - fade_band[0])/(fade_band[1]-fade_band[0]), 0, 1)[:, None]
    elif top_fade:
        a *= np.clip((np.arange(hh)/hh - top_fade*0.2)/top_fade, 0, 1)[:, None]
    # detail: luminance sharpen inside the body
    inner = cv2.erode((a > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)[..., None]
    if not clean:   # a clean studio render is already sharp
        rgb = rgb + (0.4 if gain > 1 else 0.9)*(rgb - cv2.GaussianBlur(rgb, (0, 0), 1.6))*inner
    # grade: neutral-warm, calmer contrast, skin smoothing
    lum_ = (rgb.mean(2, keepdims=True)/255)
    tint = np.array([1.06, 1.0, 0.92])*(1-lum_) + np.array(warm)*lum_ if gain > 1 else np.array(warm)
    rgb = np.clip(rgb*tint, 0, 255); g = rgb.mean(2, keepdims=True); rgb = g+(rgb-g)*0.85
    rgb = np.clip(128+(rgb-128)*1.06, 0, 255)
    if gain > 1: rgb = np.clip(128+(rgb-128)*1.12, 0, 255)          # hero-only extra contrast
    hsv = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2HSV)
    skin = ((hsv[..., 0] >= 3) & (hsv[..., 0] <= 13) & (hsv[..., 1] > 60)).astype(np.float32)   # OpenCV hue = deg/2
    skin = cv2.GaussianBlur(skin, (0, 0), 2)[..., None]
    smooth = cv2.bilateralFilter(rgb.astype(np.uint8), 9, 30, 7).astype(np.float32)
    rgb = rgb*(1-skin*0.5) + smooth*skin*0.5
    rgb = rgb*gain + np.random.default_rng(3).normal(0, 3.0, rgb.shape)*inner   # own grain to match plate
    if gain > 1 and not clean:   # old stage-photo cutout only: warm-grey net, kill the blue cut-out leftover under the skirt hem
        rows = np.arange(hh)[:, None]
        g_ = rgb.mean(2, keepdims=True); net_rows = (np.arange(hh) < 0.46*hh)[:, None, None]
        rgb = np.where(net_rows, g_*(np.array([1.14, 0.98, 0.74]) if os.environ.get('SHOW_NET') else np.array([1.05, 0.98, 0.88])), rgb)   # net: warm gold when shown
        hsv_ = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
        green = (rows < 0.58*hh) & (hsv_[..., 0] >= 22) & (hsv_[..., 0] <= 45) & (hsv_[..., 1] > 35)     # olive net around the wrist -> rope beige
        rgb = np.where(green[..., None], g_*np.array([1.08, 0.96, 0.80]), rgb)
        hem = (rows > 0.55*hh) & (rows < 0.75*hh) & (rgb[..., 2] > rgb[..., 0])                          # bluish leftover under the hem -> warm grey
        rgb = np.where(hem[..., None], g_*np.array([1.03, 1.0, 0.95]), rgb)
        hsv2 = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
        olive = (rows > 0.66*hh) & (rows < 0.90*hh) & (hsv2[..., 0] >= 25) & (hsv2[..., 0] <= 50) & (hsv2[..., 1] > 15) & (hsv2[..., 2] < 175)
        rgb = np.where(olive[..., None], g_*np.array([1.06, 1.0, 0.92]), rgb)
        teal = (rows > 0.64*hh) & (rows < 0.90*hh) & (hsv2[..., 0] >= 75) & (hsv2[..., 0] <= 105) & (hsv2[..., 1] > 25)
        rgb = np.where(teal[..., None], g_*np.array([1.06, 1.0, 0.92]), rgb)                           # teal cut-out leftover at the hem -> warm                          # olive leftover under the hem -> warm (recolour, never cut)
        dark = (rows < 0.62*hh) & (rows > 0.45*hh) & (rgb.mean(2) < 70)                               # hard dark hair edge: choke + feather
        a = np.where(dark, cv2.GaussianBlur(cv2.erode(a, np.ones((9, 9), np.uint8)), (0, 0), 2.0), a)
        halo_ = (rows < 0.62*hh) & (rows > 0.45*hh) & (rgb.max(2) < 90) & (a < 0.98)                    # soft dark hair halo -> thinner
        a = np.where(halo_, a*0.6, a)
        lab = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
        hsv3 = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
        grn = ((hsv3[..., 0] >= 17) & (hsv3[..., 0] <= 42) & (rows > 0.48*hh)).astype(np.float32)
        grn = cv2.GaussianBlur(grn, (0, 0), 2)
        lab[..., 1] += 6*grn; lab[..., 2] += 4*grn                                                      # lime stage cast -> warm ivory
        rgb = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
        a = a*np.clip(1 - (np.arange(hh)/hh - 0.86)/0.13*0.8, 0.2, 1)[:, None]                         # feet dissolve into the light
        legs = cv2.bilateralFilter(np.clip(rgb, 0, 255).astype(np.uint8), 7, 30, 7).astype(np.float32)   # calm the blotchy stockings (gentle - stronger posterised them)
        lw = np.clip((np.arange(hh)/hh - 0.66)/0.04, 0, 1)[:, None, None]*0.25
        rgb = rgb*(1-lw) + legs*lw
        hue = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)[..., 0]
        band_ = ((np.arange(hh) > 0.55*hh) & (np.arange(hh) < 0.70*hh))[:, None]
        a = np.where(band_ & (hue >= 95) & (hue <= 130), 0, a)
    x0, y0 = int(left*k), int(top*k)
    A = np.zeros((H, W), np.float32); R = np.zeros((H, W, 3), np.float32)
    ys, xs = slice(y0, y0+hh), slice(x0, x0+ww)
    A[ys, xs] = a[:H-y0, :W-x0]; R[ys, xs] = rgb[:H-y0, :W-x0]
    return A, R, (x0, y0, ww, hh)

def comp(base, A, R, rim=0.75, wrap=0.32, halo=8, pull=0.1, rim_col=(255, 236, 196)):
    inner = cv2.erode((A > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    edge = cv2.GaussianBlur(np.clip(A-inner, 0, 1), (0, 0), 1.5)
    bgb = cv2.GaussianBlur(base, (0, 0), 18)
    R = R*(1-pull) + bgb*pull                             # pull her toward the scene colour
    wr = cv2.GaussianBlur(np.clip(A-cv2.erode(A, np.ones((25, 25), np.uint8)), 0, 1), (0, 0), 5)
    lit = R*(1-edge[..., None]*rim) + np.array(rim_col)*edge[..., None]*rim
    lit = lit*(1-wr[..., None]*wrap) + bgb*wr[..., None]*wrap
    out = base*(1-A[..., None]) + lit*A[..., None]
    hl = cv2.GaussianBlur(cv2.dilate(A, np.ones((15, 15), np.uint8)), (0, 0), 22)
    return out + (hl*halo*0.5)[..., None]*np.array([1, 0.93, 0.78])

def floor_shadow(base, cx, fy, w):
    # backlit: soft shadow stretched toward the viewer
    d = ((xx-cx*k)/(w*k*0.55))**2 + ((yy-(fy+10)*k)/(18*k))**2
    s = np.clip(1-d, 0, 1)**1.5*0.35
    return base*(1-s[..., None])

# soft back-glow in the doorway
d = np.sqrt(((xx-W*0.5)/(W*0.26))**2 + ((yy-H*0.45)/(H*0.19))**2)
BURN = 0.70   # dim the doorway light behind the hero so she is not swallowed by it
db_ = np.sqrt(((xx-W*0.5)/(W*0.24))**2 + ((yy-H*0.43)/(H*0.17))**2)
P = P*(1 - (np.clip(1-db_, 0, 1)**1.1*BURN)[..., None]*np.array([0.55, 0.85, 1.15]))   # deeper amber behind her -> pale figure pops   # warm dim: pull blue more than red

# --- Passover cue: the juggled matza, 1.8x and a touch of glow
MZ = (1120, 1389, 46)          # centre x, y, radius on the 1440x2560 plate
mx, my, mr = MZ; big = int(mr*1.8)
src_ = P[my-mr:my+mr, mx-mr:mx+mr].copy()
mz = cv2.resize(src_, (2*big, 2*big), interpolation=cv2.INTER_CUBIC)
mm_ = np.zeros((2*big, 2*big), np.float32); cv2.circle(mm_, (big, big), big-3, 1.0, -1, cv2.LINE_AA); mm_ = cv2.GaussianBlur(mm_, (0, 0), 2.2)[..., None]
rimc = np.zeros((2*big, 2*big), np.float32); cv2.circle(rimc, (big, big), big-4, 1.0, 3, cv2.LINE_AA); rimc = cv2.GaussianBlur(rimc, (0, 0), 1.0)[..., None]*0.4
mz = mz*(1-rimc) + np.array([200, 150, 90])*rimc
cy_ = my+mr-big-4
gd = np.sqrt((xx-mx)**2 + (yy-cy_)**2); P += (np.exp(-(gd/(big*1.25))**2)*26)[..., None]*np.array([1, 0.85, 0.55])
sh_ = np.zeros((H, W), np.float32); cv2.circle(sh_, (mx+8, cy_+12), big, 1.0, -1, cv2.LINE_AA); sh_ = cv2.GaussianBlur(sh_, (0, 0), 10)*0.35
P *= (1-sh_[..., None])
P[cy_-big:cy_+big, mx-big:mx+big] = P[cy_-big:cy_+big, mx-big:mx+big]*(1-mm_) + mz*mm_

# --- stage spotlight: the side acts drop to ~72% so only the hero and her ball are fully lit
spot = np.exp(-(((xx-W*0.5)/(W*0.30))**2 + ((yy-H*0.50)/(H*0.30))**2))
band = np.clip((yy/H - 0.22)/0.08, 0, 1)                      # leave the logo / ribbon zone untouched
dim = (1 - (1-spot)*0.28*band)
P = P*dim[..., None] + (1-dim[..., None])*np.array([40, 26, 70])*0.35

# --- aerialist (hero), a bit smaller so the walkers fit under her
import os
CLEAN = 'kling' in os.path.basename(hero_p)       # studio re-render (Kling 2) vs. the old stage-photo cutout
if CLEAN:
    HERO = dict(left=403, top=386, height=790)    # same body size/position as before; real rope fades in under the ribbon
    BALL = (0.90, 0.67)
    Ah, Rh, (hx, hy, hw, hh) = load(hero_p, **HERO, gain=0.98, warm=(1.0, 0.99, 0.97), fade_band=(0.20, 0.27), clean=True)
else:
    HERO = dict(left=0, top=296, height=880)
    BALL = (0.905, 0.685)
    _im = Image.open(hero_p); _bb = _im.split()[3].getbbox(); _w = (_bb[2]-_bb[0])*HERO['height']/(_bb[3]-_bb[1])
    HERO['left'] = 540 - 0.4*_w
    NET = os.environ.get('SHOW_NET')            # show her full aerial net from under the ribbon down to her hand
    Ah, Rh, (hx, hy, hw, hh) = load(hero_p, **HERO, net_top=0.46 if NET else 0.50, gain=1.02, warm=(1.0, 0.98, 1.0), fade_band=(0.17, 0.19) if NET else (0.47, 0.50))
# separation: a soft warm-dark halo around her silhouette so she does not melt into the light
sep = cv2.GaussianBlur(Ah, (0, 0), 90*k); sep = sep/sep.max()*0.32          # broad soft pool, no visible ring
P = P*(1 - sep[..., None]*np.array([0.8, 0.85, 0.95]))
# golden rope from her wrist up to the arch (replaces the cut-off net stub)
rx0, ry0 = int(hx + 0.43*hw), int(hy + 0.478*hh); rx1, ry1 = int(hx + 0.445*hw), int(760)
rope = np.zeros_like(P); ra = np.zeros((H, W), np.float32)
cv2.line(rope, (rx0, ry0), (rx1, ry1), (150, 118, 72), int(14*k), cv2.LINE_AA); cv2.line(ra, (rx0, ry0), (rx1, ry1), 1.0, int(14*k), cv2.LINE_AA)
cv2.line(rope, (rx0-int(3*k), ry0), (rx1-int(3*k), ry1), (236, 208, 150), int(4*k), cv2.LINE_AA)
ra = cv2.GaussianBlur(ra, (0, 0), 1.2)*np.clip((yy-ry1)/(80*k), 0, 1)                              # fades in under the ribbon
if not CLEAN and not os.environ.get('SHOW_NET'):
    P = P*(1-ra[..., None]) + cv2.GaussianBlur(rope, (0, 0), 1.0)*ra[..., None]
if CLEAN:   # the studio render already carries its own backlight: a gentler, less orange rim (round-11 note)
    out = comp(P, Ah, Rh, rim=0.32, wrap=0.18, halo=0, pull=0.03, rim_col=(255, 222, 178))
else:
    out = comp(P, Ah, Rh, rim=0.7, wrap=0.22, halo=0, pull=0.03, rim_col=(255, 196, 110))
# contact shadows under the baked-in side artists (mimes, juggler) on the 0.95 plate
for cx, fy, w in [(190, 1398, 120), (344, 1410, 120), (962, 1342, 95)]:
    out = floor_shadow(out, cx, fy, w)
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
bx, by = hx+int(BALL[0]*hw), hy+int(BALL[1]*hh)
db = np.sqrt((xx-bx)**2 + (yy-by)**2)
A_all = np.clip(Ah+Ag+Af, 0, 1)
out *= (1-np.exp(-((db-30*k)/(34*k))**2)*0.30*(1-A_all))[..., None]
out += (np.exp(-(db/(14*k))**2)*25 + np.exp(-(db/(70*k))**2)*30)[..., None]*np.array([1, 0.95, 0.82])

# --- floor: blend the bottom into a warm royal purple (happier than navy)
t = np.clip((yy/H-0.70)/0.20, 0, 1); t = t*t*(3-2*t)
top_c, bot_c = np.array([92, 34, 120]), np.array([54, 20, 86])
plum = top_c*(1-np.clip((yy/H-0.78)/0.22, 0, 1))[..., None] + bot_c*np.clip((yy/H-0.78)/0.22, 0, 1)[..., None]
out = out*(1-t[..., None]*0.55) + plum*t[..., None]*0.55
# --- happy grade: brighter, more colour, lighter edges
out = 255*np.clip(out/255, 0, 1)**0.88          # lift shadows + mids, keep highlights
gm = out.mean(2, keepdims=True); out = gm + (out-gm)*1.18
bright = np.clip((out-215)*1.8, 0, 255)
out += cv2.GaussianBlur(bright, (0, 0), W*0.014)*0.10
dv = np.sqrt(((xx-W/2)/(W/2))**2 + ((yy-H*0.45)/(H*0.62))**2)
out *= np.clip(1.04-0.12*dv**2, 0.82, 1.0)[..., None]
# --- festive confetti (gold, red, turquoise, pink) in the sky, away from the logo and the hero
PERFORMERS = [(50, 740, 460, 1010), (90, 1290, 570, 1910), (1100, 490, 1350, 790), (990, 930, 1390, 1210), (1140, 1290, 1370, 1830)]   # baked-in side acts (plate px)
rng = np.random.default_rng(5); conf = np.zeros_like(out); ca = np.zeros((H, W), np.float32)
cols = [(255, 214, 90), (240, 60, 70), (40, 200, 200), (255, 120, 190), (255, 240, 200)]
for _ in range(60):
    x, y = rng.uniform(0, W), rng.uniform(H*0.05, H*0.62)
    if abs(x-W/2) < W*0.32 and H*0.06 < y < H*0.21: continue      # logo area
    if abs(x-W/2) < W*0.20 and H*0.19 < y < H*0.66: continue       # hero
    if any(x0_ <= x <= x1_ and y0_ <= y <= y1_ for x0_, y0_, x1_, y1_ in PERFORMERS): continue
    if np.hypot(x-mx, y-cy_) < big*1.3: continue
    w_, h_ = rng.uniform(5, 13)*k, rng.uniform(3, 6)*k; ang = rng.uniform(0, 180)
    pts = cv2.boxPoints(((x, y), (w_, h_), ang)).astype(np.int32)
    c = cols[rng.integers(len(cols))]
    cv2.fillPoly(conf, [pts], c, cv2.LINE_AA); cv2.fillPoly(ca, [pts], 1.0, cv2.LINE_AA)
ca = cv2.GaussianBlur(ca, (0, 0), 0.7)[..., None]*0.9; conf = cv2.GaussianBlur(conf, (0, 0), 0.7)
out = out*(1-ca) + conf*ca
# --- logo: compass emblem + 3D wordmark (Blender render, logo3d/), warm glow behind
import os
here = os.path.dirname(os.path.abspath(__file__))
def paste(img, rgba, cx, top, width):
    im = Image.open(rgba).convert('RGBA'); im = im.crop(im.split()[3].getbbox())
    hh_ = int(im.height*width/im.width); im = np.array(im.resize((int(width), hh_), Image.LANCZOS)).astype(np.float32)
    x0, y0 = int(cx-width/2), int(top); al = im[..., 3:]/255
    sh = cv2.GaussianBlur(im[..., 3]/255, (0, 0), 14*k)[..., None]*0.32       # soft drop shadow
    o_ = int(6*k); img[y0+o_:y0+o_+hh_, x0:x0+int(width)] *= (1-sh[:H-y0-o_])
    img[y0:y0+hh_, x0:x0+int(width)] = img[y0:y0+hh_, x0:x0+int(width)]*(1-al) + im[..., :3]*al
    return y0+hh_
if not os.environ.get('NO_LOGO'):
    gl = np.exp(-(((xx-W/2)/(W*0.34))**2 + ((yy-340)/(115))**2))
    out += (gl*55)[..., None]*np.array([1, 0.8, 0.45])
    paste(out, os.path.join(here, '..', '..', '..', '..', 'brand', 'logos', 'bravo-candidates', 'typo-round4', 'emblem-C.png'), W/2, 92, 300)
    paste(out, os.path.join(here, 'logo3d', 'bravo-logo-3d.png'), W/2, 228, 780)
gn = np.random.default_rng(7).normal(0, 3.5, (H, W))
gn *= 1 + 0.45*np.clip((yy/H-0.78)/0.05, 0, 1)
out += gn[..., None]
out += np.random.default_rng(9).uniform(-0.5, 0.5, out.shape)   # dither against banding
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(out_p)
print('saved', out_p, (W, H), 'hero', hx/k, hy/k, hw/k, hh/k, 'ball', bx/k, by/k)
