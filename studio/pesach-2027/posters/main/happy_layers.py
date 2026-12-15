"""Happy layer pass on the clean 9:16 plate (before the hero/logo composite).
Sky recolour (navy -> festive violet/pink/peach), coloured spotlight beams, circus bunting with bulbs, coloured bokeh lights.
usage: python3 happy_layers.py plate_clean.png out.png
"""
import sys, numpy as np, cv2
from PIL import Image
P = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
H, W = P.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; rng = np.random.default_rng(21)
lum = P.mean(2); r, g, b = P[..., 0], P[..., 1], P[..., 2]

# 1) sky: dark blue pixels -> festive gradient, keeping their texture (stars, haze, clouds)
def grad(y):
    stops = [(0, (86, 60, 200)), (520, (150, 70, 200)), (1000, (220, 100, 190)), (1450, (255, 150, 120)), (2560, (255, 170, 120))]
    ys = [s[0] for s in stops]; return np.stack([np.interp(y, ys, [s[1][c] for s in stops]) for c in range(3)], -1)
G = grad(yy.astype(np.float32))
blue = np.clip((b - r)/25, 0, 1)
dark = np.clip((95 - lum)/55, 0, 1)
mid = np.clip((170 - lum)/80, 0, 1)*blue
w_sky = np.clip(dark*np.maximum(blue, 0.6) + mid*0.55, 0, 1)
w_sky *= np.clip((1500 - yy)/200, 0, 1)                         # not on the stage floor
w_sky = cv2.GaussianBlur(w_sky, (0, 0), 3)[..., None]
tex = (0.62 + lum/95*0.75)[..., None]
P = P*(1-w_sky*0.85) + np.clip(G*tex, 0, 255)*w_sky*0.85

# 2) coloured spotlight beams from the top corners (additive, soft)
def beam(x0, y0, x1, y1, width, col, amt):
    d = np.array([x1-x0, y1-y0], np.float32); L = np.linalg.norm(d); d /= L
    px, py = xx-x0, yy-y0; t = px*d[0] + py*d[1]; perp = np.abs(px*d[1] - py*d[0])
    wdt = 20 + width*np.clip(t/L, 0, 1)
    m = np.exp(-(perp/wdt)**2)*np.clip(t/120, 0, 1)*np.clip(1 - t/(L*1.15), 0, 1)
    return m[..., None]*np.array(col)*amt
P += beam(0, 0, 640, 1250, 170, (255, 90, 170), 0.32) + beam(W, 0, 800, 1250, 170, (60, 220, 230), 0.30)
P += beam(150, 0, 700, 900, 90, (255, 220, 90), 0.22) + beam(W-150, 0, 740, 900, 90, (255, 220, 90), 0.22)

# 3) circus bunting + bulbs on catenary strings (top corners)
over = np.zeros_like(P); oa = np.zeros((H, W), np.float32)
COLS = [(232, 40, 60), (255, 200, 40), (40, 190, 210), (255, 110, 180), (250, 245, 235), (120, 200, 80)]
def garland(xa, ya, xb, yb, sag, n_flags, size):
    ts = np.linspace(0, 1, 200); xs = xa + (xb-xa)*ts; ys = ya + (yb-ya)*ts + sag*4*ts*(1-ts)
    pts = np.stack([xs, ys], 1).astype(np.int32)
    cv2.polylines(over, [pts], False, (60, 40, 30), 3, cv2.LINE_AA); cv2.polylines(oa, [pts], False, 1.0, 3, cv2.LINE_AA)
    for i, t in enumerate(np.linspace(0.06, 0.94, n_flags)):
        x, y = xa + (xb-xa)*t, ya + (yb-ya)*t + sag*4*t*(1-t)
        dx, dy = (xb-xa), (yb-ya) + sag*4*(1-2*t); nrm = np.hypot(dx, dy); dx, dy = dx/nrm, dy/nrm
        a = (x - dx*size*0.5, y - dy*size*0.5); b_ = (x + dx*size*0.5, y + dy*size*0.5); c = (x - dy*size*0.0 + dy*0, y + size*1.15)
        c = (x + (-dy)*0 , y + size*1.15)
        tri = np.array([a, b_, c], np.int32); col = COLS[i % len(COLS)]
        cv2.fillPoly(over, [tri], col, cv2.LINE_AA); cv2.fillPoly(oa, [tri], 1.0, cv2.LINE_AA)
        half = np.array([a, ((a[0]+b_[0])/2, (a[1]+b_[1])/2), c], np.int32)                # shade one half
        sh = np.zeros((H, W), np.float32); cv2.fillPoly(sh, [half], 1.0, cv2.LINE_AA)
        over[:] = over*(1 - sh[..., None]*0.18)
    for t in np.linspace(0.03, 0.97, n_flags+1):                                       # bulbs between flags
        x, y = xa + (xb-xa)*t, ya + (yb-ya)*t + sag*4*t*(1-t)
        cv2.circle(over, (int(x), int(y)+2), 7, (255, 246, 210), -1, cv2.LINE_AA); cv2.circle(oa, (int(x), int(y)+2), 7, 1.0, -1, cv2.LINE_AA)
        glow.append((x, y+2))
glow = []
garland(-20, 40, 330, 120, 110, 7, 46)
garland(W+20, 40, W-330, 120, 110, 7, 46)
oa = cv2.GaussianBlur(oa, (0, 0), 0.6)[..., None]
P = P*(1-oa) + over*oa
for x, y in glow:
    d2 = (xx-x)**2 + (yy-y)**2; P += (np.exp(-d2/(2*22**2))*60)[..., None]*np.array([1, 0.9, 0.6])

# 4) balloons (glossy, with strings)
def balloon(cx, cy, rad, col):
    rx, ry = rad, rad*1.18
    m = (((xx-cx)/rx)**2 + ((yy-cy)/ry)**2) <= 1
    if not m.any(): return
    nx, ny = (xx-cx)/rx, (yy-cy)/ry; nz = np.sqrt(np.clip(1-nx**2-ny**2, 0, 1))
    Ld = np.array([-0.45, -0.55, 0.7]); Ld /= np.linalg.norm(Ld)
    diff = np.clip(nx*Ld[0] + ny*Ld[1] + nz*Ld[2], 0, 1)
    spec = np.clip(nx*Ld[0]*0.6 + ny*Ld[1]*0.6 + nz, 0, 1)**40
    c = np.array(col)[None, None]*(0.45 + 0.65*diff[..., None]) + 255*spec[..., None]*0.7
    mm = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)[..., None]
    P[:] = P*(1-mm) + np.clip(c, 0, 255)*mm
    tip = (int(cx), int(cy+ry)); cv2.fillPoly(P, [np.array([(tip[0]-6, tip[1]+8), (tip[0]+6, tip[1]+8), tip])], tuple(float(v)*0.8 for v in col), cv2.LINE_AA)
    pts = np.array([(cx + 10*np.sin(t*7), cy+ry+8+t*170) for t in np.linspace(0, 1, 40)], np.int32)
    cv2.polylines(P, [pts], False, (235, 230, 220), 2, cv2.LINE_AA)
# coloured bokeh lights in the sky corners (out-of-focus stage lights) instead of balloons
BOK = [(255, 90, 170), (60, 220, 230), (255, 205, 70), (255, 140, 60), (190, 120, 255)]
for _ in range(46):
    side = rng.integers(2); x = rng.uniform(20, 330) if side == 0 else rng.uniform(W-330, W-20)
    y = rng.uniform(150, 1150); rad = rng.uniform(14, 42); col = np.array(BOK[rng.integers(len(BOK))], np.float32)
    d = np.sqrt((xx-x)**2 + (yy-y)**2)
    disc = np.clip((rad - d)/2.0, 0, 1)*0.32 + np.clip(1 - np.abs(d-rad+1.5)/2.0, 0, 1)*0.18      # flat disc + bright rim
    P += (disc*rng.uniform(0.7, 1.1))[..., None]*col
Image.fromarray(np.clip(P, 0, 255).astype(np.uint8)).save(sys.argv[2])
print('happy plate', sys.argv[2])
