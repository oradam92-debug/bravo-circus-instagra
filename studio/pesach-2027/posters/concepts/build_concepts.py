"""Three new Passover-2027 poster directions (art layers, 1440x2560). Real faces only; Kling only for backgrounds/orb.
usage: python3 build_concepts.py SCRATCH_DIR
 c1 'מסתכלים למעלה'  : empty dream sky, the real aerialist high up, the real girl small below looking up
 c2 'מאחורי השער'     : open golden gate, the real girl as a backlit silhouette in the light path, aerialist in the gate
 c4 'כל הקרקס בכף היד': the real girl waist-up holding a glowing orb with a whole circus inside
"""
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

aer = rgba(L + 'hero-aerialist-kling2-realface.png')
# fade the rope's top so it disappears into the sky above her (no hard end)
ys = np.where(aer[..., 3].max(1) > 8)[0]; t0, t1 = ys.min(), ys.min() + int(0.30*(ys.max()-ys.min()))
f = np.clip((np.arange(aer.shape[0]) - t0)/(t1 - t0), 0, 1)**1.6; aer[..., 3] *= f[:, None]
girl = rgba(L + 'girl-shira-rembg.png')

# ---------- concept 1: looking up ----------
B = bg(N + 'sky1.png')
# Kling wrote fake gold letters into the sky (rows ~250-700): mask everything warm/bright that is not a star, inpaint
hsv = cv2.cvtColor(np.clip(B, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
med = cv2.medianBlur(np.clip(B, 0, 255).astype(np.uint8), 41).astype(np.float32)
diff = np.abs(B - med).sum(2)
m = np.zeros((H, W), np.uint8)
m[230:720] = (((hsv[230:720, ..., 0] < 35) & (hsv[230:720, ..., 1] > 50)) | (diff[230:720] > 60)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] > 25          # tiny dots are real stars: keep them
m = cv2.dilate(keep[lab].astype(np.uint8)*255, np.ones((17, 17), np.uint8))
B = cv2.inpaint(np.clip(B, 0, 255).astype(np.uint8), m, 20, cv2.INPAINT_TELEA).astype(np.float32)
B = np.where(m[..., None] > 0, cv2.GaussianBlur(B, (0, 0), 6), B)
B = B*np.linspace(0.78, 1.0, H)[:, None, None]                         # calmer, deeper top for the title
B, _ = place(B, aer, 900, 760, 1000)                                    # she flies high, upper right
B = glow(B, 1000, 1500, 260, (255, 210, 140), 0.18)
gw = girl.copy(); gw[..., :3] = gw[..., :3]*np.array([1.10, 1.0, 0.86], np.float32)   # warm her up to the stage light
B, gb = place(B, gw, 380, 1760, 680, rim=((255, 214, 150), 0.55))     # small girl on the ring, looking up at her
save(grain(B), 'c1_art.png')

# ---------- concept 2: behind the gate ----------
G = bg(N + 'gate1.png')
# remove Kling's own child silhouette from the light path
m = np.zeros((H, W), np.uint8); cv2.ellipse(m, (W//2, int(H*0.865)), (70, 190), 0, 0, 360, 255, -1)
dark = (cv2.cvtColor(np.clip(G, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY) < 120).astype(np.uint8)*255
m = cv2.dilate(m & dark, np.ones((15, 15), np.uint8))
G = cv2.inpaint(np.clip(G, 0, 255).astype(np.uint8), m, 15, cv2.INPAINT_TELEA).astype(np.float32)
G, _ = place(G, aer, 760, 830, 560)                                     # aerialist flying inside the gate light
sil = girl.copy(); sil[..., :3] = sil[..., :3]*0.04 + np.array([16, 10, 26], np.float32)   # backlit silhouette, face not shown
sil[..., 3] = np.clip((sil[..., 3]/255 - 0.35)*3.2, 0, 1)*255                              # crisp edge (soft rembg alpha)
_a = (sil[..., 3] > 128).astype(np.uint8); _f = _a.copy(); _h, _w = _a.shape
cv2.floodFill(_f, np.zeros((_h+2, _w+2), np.uint8), (0, 0), 1)                         # fill holes (the ball/gap inside her)
sil[..., 3] = np.maximum(sil[..., 3], (1 - _f)*255.0)
GH, GT = 640, 1800
# her long shadow toward the viewer (the light is behind her): the silhouette flipped down, stretched, blurred
st = trim(sil)[..., 3]; st = cv2.resize(st, (round(st.shape[1]*GH/st.shape[0]), GH))[::-1, ::-1]
st = cv2.resize(st, (st.shape[1], int(GH*0.75))); st = cv2.GaussianBlur(st, (0, 0), 6)/255
sh = np.zeros((H, W), np.float32); y0 = GT+GH-6; h2 = min(H-y0, st.shape[0]); x0 = W//2 - st.shape[1]//2
sh[y0:y0+h2, x0:x0+st.shape[1]] = st[:h2]*np.linspace(1, 0.35, h2)[:, None]
G = G*(1 - 0.72*sh[..., None])
# a soft glow of the gate light around her
G = glow(G, W//2, GT+GH*0.35, 230, (255, 200, 120), 0.22)
G, gb = place(G, sil, W//2, GT, GH, flip=True)
# second, wider halo rim on hair/shoulders (back light wrapping)
al = np.zeros((H, W), np.float32); X0, Y0, X1, Y1 = gb
tA = trim(sil); tA = cv2.resize(tA, (X1-X0, Y1-Y0))[:, ::-1]; al[Y0:Y1, X0:X1] = tA[..., 3]/255
halo = np.clip(cv2.GaussianBlur(al, (0, 0), 5) - al, 0, 1)*1.4*np.clip(1 - (np.arange(H)-GT)/(GH*0.8), 0, 1)[:, None]
G = G + halo[..., None]*np.array([255, 205, 130], np.float32)*0.9
# the glowing ball she really holds in the photo: let it shine through the silhouette
ss = (Y1-Y0)/2480; bxp, byp = X0 + (854-385)*ss, Y0 + 668*ss
pass  # (tried: a glowing ball through the silhouette reads as a light on her back - dropped)
save(grain(G), 'c2_art.png')

# ---------- concept 4: the whole circus in her hand ----------
O = np.array(Image.open(N + 'orb1.png').convert('RGB')).astype(np.float32)
# background: the orb render's own navy velvet + bokeh, sphere removed, stretched to 9:16
top, bot = np.array([10, 12, 40], np.float32), np.array([40, 28, 70], np.float32)
Bk = top + (bot - top)*np.linspace(0, 1, H)[:, None, None]*np.ones((1, W, 1), np.float32)
rng = np.random.default_rng(3); bok = np.zeros((H, W), np.float32)
for _ in range(70):
    cv2.circle(bok, (int(rng.uniform(0, W)), int(rng.uniform(0, H*0.75))), int(rng.uniform(10, 46)), float(rng.uniform(0.25, 1.0)), -1, cv2.LINE_AA)
bok = cv2.GaussianBlur(bok, (0, 0), 5)
Bk = Bk + bok[..., None]*np.array([255, 190, 100], np.float32)*0.55
# the girl, waist-up, big, lower part of the poster
gcrop = girl[0:1150].copy()
Bk, (gx0, gy0, gx1, gy1) = place(Bk, gcrop, 720, 860, 1330, rim=((255, 214, 160), 0.45))
s = 1330/ (np.where(gcrop[..., 3] > 8)[0].max() - np.where(gcrop[..., 3] > 8)[0].min() + 1)
ox = gx0 - np.where(gcrop[..., 3].max(0) > 8)[0].min()*s; oy = gy0 - np.where(gcrop[..., 3].max(1) > 8)[0].min()*s
bx, by, br = ox + 385*s, oy + 668*s, 72*s                               # her real ball, in poster coords
# sphere cut from the Kling orb (no base), larger than her small ball, resting on her fingers
cx, cy, R = 2048, 1790, 1640
sp = O[cy-R:cy+R, cx-R:cx+R]
r2 = int(br*2.9); sp = cv2.resize(sp, (2*r2, 2*r2), interpolation=cv2.INTER_AREA)
yy, xx = np.mgrid[-r2:r2, -r2:r2]; sa = np.clip((r2 - np.hypot(xx, yy))/3, 0, 1)[..., None]
scx, scy = int(bx), int(by + br - r2*0.92)
hand = (np.zeros((H, W), np.float32))
# keep her fingers in front of the sphere: skin pixels just under/around the old ball
reg = Bk.copy(); hsv = cv2.cvtColor(np.clip(reg, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
skin = ((hsv[..., 0] < 25) & (hsv[..., 1] > 50) & (hsv[..., 2] > 90)).astype(np.float32)
fm = np.zeros((H, W), np.float32); cv2.rectangle(fm, (int(bx-br*1.4), int(by+br*0.35)), (int(bx+br*1.6), int(by+br*1.9)), 1, -1)
hand = cv2.GaussianBlur(skin*fm, (0, 0), 1.5)[..., None]
before = Bk.copy()
glowk = glow(np.zeros_like(Bk), scx, scy, r2*1.6, (255, 196, 110), 0.55)
Bk = Bk + glowk                                                         # warm light from the orb on her face and hands
y0, x0 = scy - r2, scx - r2
Bk[y0:y0+2*r2, x0:x0+2*r2] = Bk[y0:y0+2*r2, x0:x0+2*r2]*(1-sa) + sp*sa
Bk = Bk*(1-hand) + (before + glowk*1.3)*hand
save(grain(Bk, 3.0), 'c4_art.png')
