"""Keep the Kling whole-poster improvement but restore the original faces.
For each face: take the patch from the source composite, find it in the Kling render (multi-scale
template match in a small window), match colour/light to Kling's local patch (LAB mean/std), blend
with a feathered ellipse.
usage: python3 face_restore.py kling.png src_side.jpg src_hero.jpg out.png
"""
import sys, numpy as np, cv2
from PIL import Image
W, H = 1440, 2560
K = np.array(Image.open(sys.argv[1]).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
SIDE = np.array(Image.open(sys.argv[2]).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
HERO = np.array(Image.open(sys.argv[3]).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
# (source, centre x, centre y, half size) on the 1440x2560 plate
FACES = [('hero', 817, 1039, 50), ('side', 273, 800, 22), ('side', 233, 1407, 22), ('side', 253, 1487, 26),
         ('side', 513, 1520, 28), ('side', 1093, 1167, 24), ('side', 1340, 1120, 24), ('side', 1307, 1360, 26)]
gK = cv2.cvtColor(K.astype(np.uint8), cv2.COLOR_RGB2GRAY)
out = K.copy()
for src, cx, cy, h in FACES:
    S = HERO if src == 'hero' else SIDE
    patch = S[cy-h:cy+h, cx-h:cx+h]
    gp = cv2.cvtColor(patch.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    best = (-2, None)
    R = 70
    win = gK[max(0, cy-h-R):cy+h+R, max(0, cx-h-R):cx+h+R]; ox, oy = max(0, cx-h-R), max(0, cy-h-R)
    for sc in np.linspace(0.85, 1.2, 15):
        t = cv2.resize(gp, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
        if t.shape[0] >= win.shape[0] or t.shape[1] >= win.shape[1]: continue
        r = cv2.matchTemplate(win, t, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
        if mv > best[0]: best = (mv, (sc, ml[0]+ox, ml[1]+oy))
    sc, x0, y0 = best[1]
    p = cv2.resize(patch, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
    ph, pw = p.shape[:2]; tgt = out[y0:y0+ph, x0:x0+pw]
    # colour/light match to Kling's local patch
    la = cv2.cvtColor(np.clip(p, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    lb = cv2.cvtColor(np.clip(tgt, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    for c in range(3):
        la[..., c] = (la[..., c]-la[..., c].mean())/(la[..., c].std()+1e-3)*(lb[..., c].std()*0.6 + la[..., c].std()*0.4) + lb[..., c].mean()
    p2 = cv2.cvtColor(np.clip(la, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
    m = np.zeros((ph, pw), np.float32); cv2.ellipse(m, (pw//2, ph//2), (int(pw*0.36), int(ph*0.44)), 0, 0, 360, 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), max(2, pw*0.08))[..., None]
    out[y0:y0+ph, x0:x0+pw] = tgt*(1-m) + p2*m
    print(f'{src} face ({cx},{cy}) -> ({x0+pw//2},{y0+ph//2}) scale {sc:.2f} match {best[0]:.2f}')
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[4])

def restore_hero_face(out_png, photo_jpg, src_pts, dst_pts, centre, axes, angle, result_png):
    """Landmark-aligned real face (affine from ear / eye / nose tip) for the aerialist."""
    O = np.array(Image.open(out_png).convert('RGB')).astype(np.float32)
    Pht = np.array(Image.open(photo_jpg).convert('RGB')).astype(np.float32)
    A = cv2.getAffineTransform(np.float32(src_pts), np.float32(dst_pts))
    warped = cv2.warpAffine(Pht, A, (O.shape[1], O.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    m = np.zeros(O.shape[:2], np.float32); cv2.ellipse(m, centre, axes, angle, 0, 360, 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 6)
    ys, xs = np.where(m > 0.5)
    la = cv2.cvtColor(np.clip(warped, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    lb = cv2.cvtColor(np.clip(O, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    for c in range(3):
        a_, b_ = la[ys, xs, c], lb[ys, xs, c]
        la[..., c] = (la[..., c]-a_.mean())/(a_.std()+1e-3)*(0.5*b_.std()+0.5*a_.std()) + b_.mean()
    w2 = cv2.cvtColor(np.clip(la, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
    O = O*(1-m[..., None]) + w2*m[..., None]
    Image.fromarray(np.clip(O, 0, 255).astype(np.uint8)).save(result_png)
