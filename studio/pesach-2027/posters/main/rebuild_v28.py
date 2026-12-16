"""Rebuild of the hero integration (consultation-room plan), 1440x2560 art.
usage: python3 rebuild_v28.py SCRATCH
plate  : Kling clean gate (no hero) registered to the layout; logo band + clowns + juggler from the approved art (original faces)
hero   : Kling-2 body with her real facial features, clean matte (pymatting), rope removed, her REAL net from the photo cutout
light  : backlit by the sun core in the gate - front darkened, rim + light-wrap from the sun side, haze, bloom, occluded rays,
         cloud wisps over the feet, sparkles in front, one grain for everything
"""
import sys, numpy as np, cv2
from PIL import Image
from pymatting import estimate_foreground_ml
S = sys.argv[1] + '/'; L = '/home/user/bravo-circus-instagra/studio/pesach-2027/posters/layers/'
W, H = 1440, 2560
f32 = lambda p: np.array(Image.open(p).convert('RGB')).astype(np.float32)
P = f32(S + 'r2/empty1_aligned.png')
OLD = f32(S + 'up/art_v27t.jpg')
def rect_mask(rects, s):
    m = np.zeros((H, W), np.float32)
    for x0, y0, x1, y1 in rects: m[y0:y1, x0:x1] = 1
    return cv2.GaussianBlur(m, (0, 0), s)[..., None]
# plate: a touch of denoise so its grain is clean, then the original logo band and side performers
P = cv2.fastNlMeansDenoisingColored(P.astype(np.uint8), None, 3, 3, 5, 15).astype(np.float32)
top = np.clip((480 - np.arange(H))/40, 0, 1)[:, None, None]
P = P*(1-top) + OLD*top
km = rect_mask([(195, 1440, 545, 1910), (1185, 1320, 1370, 1830)], 5)
P = P*(1-km) + OLD*km
SUN = np.array([728., 1108.])

# ---------------- hero layer ----------------
Lr = np.array(Image.open(L + 'hero-aerialist-kling2-realface.png')).astype(np.float32)
a = Lr[..., 3]/255; a[:1880] = 0                                      # Kling rope above her fist removed
GRIP, TOE = 1880, 4760
s = 735/(TOE - GRIP)                                                   # hand-to-toe ~735 px
crop = slice(GRIP - 40, TOE + 1)
rgb = Lr[crop, :, :3]/255; al = a[crop]
small = (int(Lr.shape[1]*s), int((TOE + 1 - GRIP + 40)*s))
rgb = cv2.resize(rgb, small, interpolation=cv2.INTER_AREA); al = cv2.resize(al, small, interpolation=cv2.INTER_AREA)
# clean matte: body choked 1px, colours re-estimated at the edge (kills the cream fringe)
hard = cv2.erode((al > 0.5).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
al = np.where(al > 0.98, 1.0, al)*np.maximum(hard, (al < 0.98).astype(np.float32)*0 + hard)
al = cv2.GaussianBlur(al, (0, 0), 0.7)
fg = estimate_foreground_ml(np.clip(rgb, 0, 1).astype(np.float64), np.clip(al, 0, 1).astype(np.float64)).astype(np.float32)*255
# placement: face just left of the sun, fist at y~880, toes into the cloud tops
FACE_L = np.array([1290., 2560.])                                       # face centre in layer px
fx = (FACE_L[0])*s; fy = (FACE_L[1] - GRIP + 40)*s
ox, oy = int(SUN[0] + 95 - fx), int(850 - 40*s)                 # clear of the clowns; sun behind her head/shoulder
hh, ww = al.shape
HA = np.zeros((H, W), np.float32); HF = np.zeros((H, W, 3), np.float32)
y0, x0 = max(0, oy), max(0, ox); y1, x1 = min(H, oy + hh), min(W, ox + ww)
HA[y0:y1, x0:x1] = al[y0-oy:y1-oy, x0-ox:x1-ox]; HF[y0:y1, x0:x1] = fg[y0-oy:y1-oy, x0-ox:x1-ox]
print('hero placed at', ox, oy, 'size', ww, hh, 'face at', ox + fx, oy + fy)

# ---------------- her real net, from the photo cutout, gathered into her fist ----------------
N = np.array(Image.open(L + 'hero-net-aerialist-adobe.png')).astype(np.float32)
net = N[0:660]; na = net[..., 3]/255
cols = np.where(na.max(0) > 0.1)[0]; net = net[:, cols.min()-4:cols.max()+5]; na = net[..., 3]/255
ns = 0.62; net = cv2.resize(net, (int(net.shape[1]*ns), int(net.shape[0]*ns)), interpolation=cv2.INTER_AREA); na = net[..., 3]/255
nh, nw = na.shape
# funnel: the lowest 35% of the net narrows into the fist
yy, xx = np.mgrid[0:nh, 0:nw].astype(np.float32); t = np.clip((yy - 0.65*nh)/(0.35*nh), 0, 1); f = 1 - 0.7*t**1.3
cx = nw/2; mapx = (cx + (xx - cx)/f).astype(np.float32)
net = cv2.remap(net, mapx, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); na = net[..., 3]/255
# fist position = top of the forearm in poster space
fist = np.where(HA[:, :].max(1) > 0.5)[0].min(); fcols = np.where(HA[fist + 6] > 0.5)[0]; fcx = fcols.mean()
nx0, ny0 = int(fcx - nw/2), int(fist + 18 - nh)
NA = np.zeros((H, W), np.float32); NF = np.zeros((H, W, 3), np.float32)
ya, xa = max(0, ny0), max(0, nx0)
NA[ya:ny0+nh, xa:nx0+nw] = na[ya-ny0:, xa-nx0:]; NF[ya:ny0+nh, xa:nx0+nw] = net[ya-ny0:, xa-nx0:, :3]
NF = NF*np.array([1.0, 0.95, 0.85], np.float32)                        # rope colour into the gold light
# against the sun: strands get a thin bright edge
ne = np.clip(NA - cv2.erode(NA, np.ones((3, 3), np.uint8)), 0, 1)[..., None]
NF = NF*(1 - ne*0.35) + np.array([255, 236, 196], np.float32)*ne*0.35
NA *= 0.92

# ---------------- relight: backlit by the sun ----------------
lumP = cv2.GaussianBlur(P, (0, 0), 35)
dist_sun = np.hypot(*(np.mgrid[0:H, 0:W][::-1] - SUN[:, None, None]))
near = np.exp(-dist_sun/420)[..., None]
inside = cv2.distanceTransform((HA > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
# front darker (~0.6 stop), warmer, deepest blacks lifted (veiling glare)
lit = HF*0.78*np.array([1.04, 0.99, 0.90], np.float32)
lit = lit + (np.array([60, 38, 25], np.float32) - lit).clip(0, None)*0.5
# rim from the sun side: strongest within ~8px of the edge, more where she faces the sun
gy, gx = np.gradient(cv2.GaussianBlur(HA, (0, 0), 3))
dx, dy = (SUN[0] - np.mgrid[0:H, 0:W][1]), (SUN[1] - np.mgrid[0:H, 0:W][0]); dn = np.hypot(dx, dy) + 1e-3
facing = np.clip(-(gx*dx + gy*dy)/(np.hypot(gx, gy)*dn + 1e-6), 0, 1)
rim = (np.exp(-inside/5.0)*(0.35 + 0.65*facing)*(0.45 + 0.9*near[..., 0]))[..., None]
lit = lit*(1 - rim*0.75) + np.array([255, 240, 205], np.float32)*rim*0.75
# light wrap: the bright background bleeds over her edges
wrap = (np.exp(-inside/14.0)*(0.25 + 0.75*near[..., 0]))[..., None]
lit = lit*(1 - wrap*0.45) + lumP*wrap*0.45
# atmospheric haze toward the legs
hz = np.clip((np.mgrid[0:H, 0:W][0] - 1000)/700, 0, 1)*0.10 + 0.10
lit = lit*(1 - hz[..., None]) + lumP*hz[..., None]
O = P*(1 - HA[..., None]) + lit*HA[..., None]
O = O*(1 - NA[..., None]) + NF*NA[..., None]

# ---------------- integration ----------------
# occluded god-rays from the sun (her silhouette blocks them)
src = np.clip(P - 205, 0, None)*(1 - np.maximum(HA, NA))[..., None]
acc = np.zeros_like(src)
for k in range(28):
    sc = 1 + k*0.018
    M = np.float32([[sc, 0, SUN[0]*(1 - sc)], [0, sc, SUN[1]*(1 - sc)]])
    acc += cv2.warpAffine(src, cv2.invertAffineTransform(M), (W, H))
acc = cv2.GaussianBlur(acc/28, (0, 0), 3)
gate = np.zeros((H, W), np.float32); gate[700:1900, 280:1180] = 1; gate = cv2.GaussianBlur(gate, (0, 0), 60)[..., None]
O = 255 - (255 - O)*(1 - np.clip(acc/255*1.3, 0, 1)*0.22*gate)
# bloom: the sun eats into her outline
hi = np.clip(O - 225, 0, None)
bloom = cv2.GaussianBlur(hi, (0, 0), 27)*0.6 + cv2.GaussianBlur(hi, (0, 0), 80)*0.4
O = 255 - (255 - O)*(1 - np.clip(bloom/60, 0, 1)*0.30*gate)
# cloud wisps over her feet/shins (from the plate's cloud tops just below)
feet_y = int(np.where(HA.max(1) > 0.5)[0].max())
cl = P.copy(); wisp = np.clip((cl.mean(2) - 200)/40, 0, 1)
band = np.clip(1 - np.abs(np.arange(H) - (feet_y - 35))/70, 0, 1)[:, None]
wm = cv2.GaussianBlur(wisp*band*HA, (0, 0), 6)*0.6
O = O*(1 - wm[..., None]) + cl*wm[..., None]
# her glowing ball (find the bright round blob at her right hand)
Lb = cv2.GaussianBlur(O.mean(2)*HA, (0, 0), 4); Lb[:, :int(SUN[0]) + 170] = 0; Lb[:1050] = 0; Lb[1350:] = 0
by, bx = np.unravel_index(Lb.argmax(), Lb.shape)
yy2, xx2 = np.mgrid[0:H, 0:W]
for r, k in [(16, 0.55), (45, 0.35), (110, 0.18)]:
    g = np.exp(-((xx2-bx)**2 + (yy2-by)**2)/(2*r*r))[..., None]
    O = 255 - (255 - O)*(1 - g*k*np.array([1, 0.95, 0.82], np.float32))
print('ball at', bx, by)
# a few sparkles in front of her
rng = np.random.default_rng(5); sp = np.zeros((H, W), np.float32)
ys_, xs_ = np.where((HA > 0.6) & (np.random.default_rng(1).random((H, W)) < 0.00004))
for x, y in list(zip(xs_, ys_))[:6]:
    r = rng.uniform(3, 6); cv2.line(sp, (int(x - 3*r), y), (int(x + 3*r), y), 1, 1, cv2.LINE_AA); cv2.line(sp, (x, int(y - 3*r)), (x, int(y + 3*r)), 1, 1, cv2.LINE_AA)
    cv2.circle(sp, (x, y), int(r*0.6), 1, -1, cv2.LINE_AA)
sp = cv2.GaussianBlur(sp, (0, 0), 1.2)
O = 255 - (255 - O)*(1 - np.clip(sp, 0, 1)[..., None]*np.array([1, 0.92, 0.75], np.float32)*0.9)
# one grain for everything
O = O + np.random.default_rng(9).normal(0, 2.2, (H, W, 1)).astype(np.float32)
Image.fromarray(np.clip(O, 0, 255).astype(np.uint8)).save(S + 'up/art_v28.jpg', quality=95)
np.save(S + 'r2/hero_alpha.npy', np.maximum(HA, NA).astype(np.float16))
print('saved art_v28')
