"""Concept 2 round 2 art layer. usage: python3 concept2.py SCRATCH"""

import sys, os, numpy as np, cv2
from PIL import Image
S = sys.argv[1]; N = S + '/new/'
L = '/home/user/bravo-circus-instagra/studio/pesach-2027/posters/layers/'
W, H = 1440, 2560
def rgba(p): return np.array(Image.open(p).convert('RGBA')).astype(np.float32)
def bg(p):
    im = Image.open(p).convert('RGB'); s = max(W/im.width, H/im.height)
    im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    x, y = (im.width-W)//2, (im.height-H)//2
    return np.array(im.crop((x, y, x+W, y+H))).astype(np.float32)
def trim(A):
    ys, xs = np.where(A[..., 3] > 8); return A[ys.min():ys.max()+1, xs.min():xs.max()+1]
def place(base, A, cx, top, h, shadow=0.0, rim=None, flip=False):
    A = trim(A)
    if flip: A = A[:, ::-1]
    s = h/A.shape[0]; A = cv2.resize(A, (max(1, round(A.shape[1]*s)), round(h)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    x0, y0 = int(cx - A.shape[1]/2), int(top)
    out = base.copy(); hh, ww = A.shape[:2]
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0+ww), min(H, y0+hh)
    a = A[Y0-y0:Y1-y0, X0-x0:X1-x0]; al = a[..., 3:4]/255.0; rgb = a[..., :3]
    if rim is not None:                                   # warm back-light on the silhouette edge
        e = al[..., 0] - cv2.erode(al[..., 0], np.ones((7, 7), np.uint8)); e = cv2.GaussianBlur(e, (0, 0), 2)[..., None]
        rgb = rgb*(1-e*rim[1]) + np.array(rim[0], np.float32)*e*rim[1]
    out[Y0:Y1, X0:X1] = out[Y0:Y1, X0:X1]*(1-al) + rgb*al
    return out, (X0, Y0, X1, Y1)
def glow(base, cx, cy, r, col, k):
    yy, xx = np.mgrid[0:H, 0:W]; g = np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*r*r))[..., None]
    return base + g*np.array(col, np.float32)*k
def grain(img, s=3.5, seed=7):
    return img + np.random.default_rng(seed).normal(0, s, (H, W, 1)).astype(np.float32)
def save(img, name): Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(N+name); print('saved', name)
def text_cleanup(img, y0, y1):
    """Kling wrote fake letters into the sky: inpaint bright warm strokes in that band."""
    hsv = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
    m = np.zeros((H, W), np.uint8); band = hsv[y0:y1]
    m[y0:y1] = ((band[..., 2] > 110) & (band[..., 1] > 60)).astype(np.uint8)*255
    m = cv2.dilate(m, np.ones((9, 9), np.uint8))
    return cv2.inpaint(np.clip(img, 0, 255).astype(np.uint8), m, 12, cv2.INPAINT_TELEA).astype(np.float32)


# ================= concept 2, round 2 ("behind the gate", no slogan) =================
aer = rgba(L + 'hero-aerialist-kling2-realface.png')
ys = np.where(aer[..., 3].max(1) > 8)[0]; t0 = ys.min(); t1 = t0 + int(0.10*(ys.max()-t0))
aer[..., 3] *= (np.clip((np.arange(aer.shape[0]) - t0)/(t1 - t0), 0, 1)**1.3)[:, None]     # rope fades only at its very top
# rope: warm gold fabric instead of a grey rod
hsv = cv2.cvtColor(np.clip(aer[..., :3], 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
rope = np.zeros(aer.shape[:2], bool); rope[:int(t0 + 0.38*(ys.max()-t0))] = True
aer[..., :3] = np.where(rope[..., None], aer[..., :3]*np.array([1.12, 0.98, 0.72], np.float32), aer[..., :3])
aer[..., :3] *= np.array([1.06, 1.0, 0.9], np.float32)                                    # into the gold light
girl = rgba(L + 'girl-shira-rembg.png')
BGF = os.environ.get('BG', 'gate1.png')
G = bg(N + BGF)
if BGF == 'gate1.png':        # the first gate render had Kling's own child on the path: remove it
    m = np.zeros((H, W), np.uint8); cv2.ellipse(m, (W//2, int(H*0.865)), (70, 190), 0, 0, 360, 255, -1)
    dark = (cv2.cvtColor(np.clip(G, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY) < 120).astype(np.uint8)*255
    m = cv2.dilate(m & dark, np.ones((15, 15), np.uint8))
    G = cv2.inpaint(np.clip(G, 0, 255).astype(np.uint8), m, 15, cv2.INPAINT_TELEA).astype(np.float32)
# happier: lift the dark side columns and warm the floor
xx = np.abs(np.arange(W) - W/2)/(W/2); side = np.clip((xx - 0.55)/0.45, 0, 1)[None, :, None]
G = G*(1 + 0.18*side) + side*np.array([18, 10, 4], np.float32)
fl = np.clip((np.arange(H) - 1750)/600, 0, 1)[:, None, None]
G = G*(1 + 0.12*fl*np.array([1.0, 0.85, 0.6], np.float32))
# aerialist: twice as big, centred in the arch, glowing ball
if not os.environ.get('NO_AER'):     # (with the silks render, the artist is already in the Kling image)
    AH, AT, ACX = 1020, 470, 700
    G = glow(G, ACX, AT + AH*0.55, 300, (255, 214, 150), 0.20)
    G, ab = place(G, aer, ACX, AT, AH)
    tA = trim(aer); sA = AH/tA.shape[0]
    bx, by = ab[0] + 0.90*tA.shape[1]*sA, ab[1] + 0.67*AH
    G = glow(G, bx, by, 22, (255, 250, 230), 0.9); G = glow(G, bx, by, 70, (255, 214, 150), 0.45); G = glow(G, bx, by, 160, (255, 200, 120), 0.15)
# golden confetti drifting out of the gate toward her
rng = np.random.default_rng(11); cf = np.zeros((H, W), np.float32)
for _ in range(140):
    t = rng.uniform(0, 1); x = W/2 + rng.normal(0, 140 + 260*t); y = 900 + t*1250 + rng.normal(0, 60)
    cv2.ellipse(cf, (int(x), int(y)), (int(rng.uniform(3, 7)), int(rng.uniform(1, 3))), rng.uniform(0, 180), 0, 360, float(rng.uniform(0.5, 1)), -1, cv2.LINE_AA)
cf = cv2.GaussianBlur(cf, (0, 0), 0.8)
G = G*(1-cf[..., None]*0.8) + cf[..., None]*np.array([255, 214, 120], np.float32)*0.8 + glow(np.zeros_like(G), 0, 0, 1, (0, 0, 0), 0)
# girl: smaller and younger-reading, crisp silhouette, contact + long shadow, back-light halo
sil = girl.copy()
a = cv2.GaussianBlur(sil[..., 3], (0, 0), 2.2)/255; a = np.clip((a - 0.45)*4, 0, 1)
_f = (a > 0.5).astype(np.uint8).copy(); h_, w_ = _f.shape
cv2.floodFill(_f, np.zeros((h_+2, w_+2), np.uint8), (0, 0), 1); a = np.maximum(a, 1 - _f)
# close interior gaps (the gold book/ball corner showed through) and smooth the feet
cl = cv2.morphologyEx((a > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((35, 35), np.uint8))
inner = cv2.erode(cl, np.ones((9, 9), np.uint8)).astype(np.float32)
a = np.maximum(a, inner)
fy = int(0.93*a.shape[0]); foot = cv2.morphologyEx((a[fy:] > 0.5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((21, 21), np.uint8))
a[fy:] = cv2.GaussianBlur(foot.astype(np.float32), (0, 0), 3)
n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.3).astype(np.uint8))
big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); a = a*(lab == big)
sil[..., 3] = a*255; sil[..., :3] = np.array([14, 9, 24], np.float32)
GH, GT = 520, 1640
st = trim(sil)[..., 3]; st = cv2.resize(st, (round(st.shape[1]*GH/st.shape[0]), GH))[::-1, ::-1]
st = cv2.resize(st, (st.shape[1], int(GH*0.8))); st = cv2.GaussianBlur(st, (0, 0), 7)/255
sh = np.zeros((H, W), np.float32); y0 = GT+GH-14; h2 = min(H-y0, st.shape[0]); x0 = W//2 - st.shape[1]//2
sh[y0:y0+h2, x0:x0+st.shape[1]] = st[:h2]*np.linspace(0.9, 0.3, h2)[:, None]
yy, xg = np.mgrid[0:H, 0:W]; sh = np.maximum(sh, 0.8*np.exp(-(((xg-W/2)/95)**2 + ((yy-(GT+GH-10))/12)**2)))
G = G*(1 - 0.7*sh[..., None])
G = glow(G, W//2, GT+GH*0.35, 220, (255, 205, 130), 0.22)
G, gb = place(G, sil, W//2, GT, GH, flip=True)
al = np.zeros((H, W), np.float32); X0, Y0, X1, Y1 = gb
tS = trim(sil); tS = cv2.resize(tS, (X1-X0, Y1-Y0))[:, ::-1]; al[Y0:Y1, X0:X1] = tS[..., 3]/255
halo = np.clip(cv2.GaussianBlur(al, (0, 0), 5) - al, 0, 1)*1.8*(np.clip(1 - (np.arange(H)-GT)/(GH*0.75), 0, 1)**1.6)[:, None]
G = G + halo[..., None]*np.array([255, 210, 140], np.float32)
save(grain(G), os.environ.get('OUT', 'c2r2_art.png'))
