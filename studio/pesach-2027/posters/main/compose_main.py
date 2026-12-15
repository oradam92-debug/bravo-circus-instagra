"""Main Pesach poster – photographic art layer (plate + backlit hero + finishing).
usage: python3 compose_main.py plate.jpg hero.png out.png
"""
import sys, numpy as np, cv2
from PIL import Image
plate_p, hero_p, out_p = sys.argv[1:4]
P = np.array(Image.open(plate_p).convert('RGB')).astype(np.float32)
H, W = P.shape[:2]                                   # 1440x2560
k = W / 1080
# --- hero placement (same as canvas: left 380, top 540, 401x920 @1080)
hx, hy, hw, hh = int(380*k), int(540*k), int(401*k), int(920*k)
hero = Image.open(hero_p).convert('RGBA').resize((hw, hh), Image.LANCZOS)
h = np.array(hero).astype(np.float32); rgb, a = h[..., :3], h[..., 3]/255
a[a < 0.25] = 0
ramp = np.clip((np.arange(hh)/hh - 0.04)/0.16, 0, 1)[:, None]; a *= ramp
# grade: kill green cast, warm, gentle contrast
rgb = rgb * np.array([1.07, 0.97, 0.86])
g = rgb.mean(2, keepdims=True); rgb = g + (rgb-g)*0.9
rgb = np.clip(128 + (rgb-128)*1.16, 0, 255) * 0.93
# full-size alpha & bg sample
A = np.zeros((H, W), np.float32); A[hy:hy+hh, hx:hx+hw] = a
R = P.copy(); R[hy:hy+hh, hx:hx+hw] = rgb
# 1) remove nothing from bg; soft back-glow behind her (light source)
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx-W*0.5)/(W*0.30))**2 + ((yy-H*0.55)/(H*0.22))**2)
P = P + (np.clip(1-d, 0, 1)**2 * 14)[..., None] * np.array([1.0, 0.92, 0.75])
# 2) rim light: edges of the silhouette glow warm-white (backlight)
inner = cv2.erode((A > 0.5).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
edge = np.clip(A - inner, 0, 1); edge = cv2.GaussianBlur(edge, (0, 0), 3.5)
rim_c = np.array([255, 240, 205], np.float32)
# 3) light wrap: blurred background bleeding onto her edges
bgblur = cv2.GaussianBlur(P, (0, 0), 18)
wrap = cv2.GaussianBlur(np.clip(A - cv2.erode(A, np.ones((25, 25), np.uint8)), 0, 1), (0, 0), 8)
comp = R*(1) ; comp = R
hero_lit = R*(1-edge[..., None]*0.55) + rim_c*edge[..., None]*0.55
hero_lit = hero_lit*(1-wrap[..., None]*0.18) + bgblur*wrap[..., None]*0.18
# slight shadow-side darkening on her front (away from light) for depth
out = P*(1-A[..., None]) + hero_lit*A[..., None]
# 4) outer glow halo around silhouette
halo = cv2.GaussianBlur(cv2.dilate(A, np.ones((15, 15), np.uint8)), (0, 0), 22)
out += (halo*8)[..., None]*np.array([1, 0.93, 0.78])
# 5) emissive ball (hand) – ball center from cutout coords (0.905, 0.685)
bx, by = hx + int(0.905*hw), hy + int(0.685*hh)
db = np.sqrt((xx-bx)**2 + (yy-by)**2)
ring = np.exp(-((db-30*k)/(34*k))**2)*0.30*(1-A)
out *= (1-ring)[..., None]
out += (np.exp(-(db/(14*k))**2)*25 + np.exp(-(db/(70*k))**2)*30)[..., None]*np.array([1, 0.95, 0.82])
# 6) floor: deepen bottom gently, keep compass floor visible
t = np.clip((yy/H - 0.70)/0.30, 0, 1)
out = out*(1-t[..., None]*0.62) + np.array([20, 18, 58])*t[..., None]*0.62
# 7) finishing: bloom, vignette, grain
bright = np.clip((out-215)*1.8, 0, 255)
out += cv2.GaussianBlur(bright, (0, 0), W*0.014)*0.18
dv = np.sqrt(((xx-W/2)/(W/2))**2 + ((yy-H*0.45)/(H*0.62))**2)
out *= np.clip(1.06 - 0.26*dv**2, 0.62, 1.0)[..., None]
out += np.random.default_rng(7).normal(0, 2.6, out.shape)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(out_p)
print('saved', out_p, (W, H), 'ball', bx, by)
