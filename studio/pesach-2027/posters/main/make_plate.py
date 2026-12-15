"""Build a 9:16 plate from the full 3:4 background so no side artist is cut.
plate.png (clean, old 3D title) + v5 top band (chosen logo 2) -> fit width 1080 -> extend sky/floor.
usage: python3 make_plate.py plate.png v5.jpg out.png [shrink]   (out 1440x2560)
"""
import sys, numpy as np, cv2
from PIL import Image
pl = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)   # 3584x4800
v5 = np.array(Image.open(sys.argv[2]).convert('RGB')).astype(np.float32)
H0 = pl.shape[0]; y = np.arange(H0)[:, None, None]
m = np.clip((1500 - y) / 150, 0, 1)                       # v5 rows 0..1350 full, fade to 1500
src = v5*m + pl*(1-m)
W, H = 1440, 2560
SHRINK = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0      # <1 pulls the side artists inward
iw = int(W*SHRINK); s = iw / src.shape[1]
core = cv2.resize(src, (iw, int(src.shape[0]*s)), interpolation=cv2.INTER_AREA)
pad = (W-iw)//2
img = cv2.copyMakeBorder(core, 0, 0, pad, W-iw-pad, cv2.BORDER_REPLICATE)
if pad:   # soften the replicated side strips so they read as dark haze
    side = cv2.GaussianBlur(img, (0, 0), 14)*0.8
    xr = np.arange(W)[None, :, None]
    m = np.clip(np.maximum(pad+30-xr, xr-(W-pad-30))/30, 0, 1)
    img = img*(1-m) + side*m
TOP = 160
out = np.zeros((H, W, 3), np.float32)
out[TOP:TOP+img.shape[0]] = img
# sky above: stretched + heavily blurred top rows, image fades in over 120 rows
B = 120
sky = cv2.resize(img[:6], (W, TOP+B), interpolation=cv2.INTER_LINEAR)
sky = cv2.GaussianBlur(sky, (0, 0), 30)*0.9
out[:TOP] = sky[:TOP]
r = (np.arange(B)/B)[:, None, None]**1.2
out[TOP:TOP+B] = img[:B]*r + sky[TOP:TOP+B]*(1-r)
# floor below: fade the image bottom into deep navy
b0 = TOP+img.shape[0]
navy = np.array([20, 18, 58], np.float32)
fade_start = b0-260
yy = np.arange(H)[:, None, None]
t = np.clip((yy-fade_start)/(b0-fade_start), 0, 1)
out = out*(1-t*0.85) + navy*t*0.85
out[b0:] = navy
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[3])
print('plate', (W, H), 'image rows', TOP, b0, 'scale', s, '-> in 1080 px: top', TOP*0.75, 'bottom', b0*0.75)
