"""Declutter + hero emphasis (1440x2560 art).
usage: python3 declutter_v27.py art_v26.jpg kling_clean.png out.jpg
 - takes ONLY the regions of the removed elements (left silks artist+silks, neon cube, top-right balancer+pole,
   flipping duo, matzah) from the Kling-cleaned render; everything else (hero, clowns, juggler, faces) stays original
 - hero 12% larger around her centre, soft spotlight + gentle edge vignette so the eye goes to her
"""
import sys, numpy as np, cv2
from PIL import Image
W, H = 1440, 2560
A = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
K = np.array(Image.open(sys.argv[2]).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
m = np.zeros((H, W), np.float32)
for (x0, y0, x1, y1) in [(40, 170, 480, 1520),      # left silks artist + her silks
                         (110, 1300, 395, 1580),     # neon cube
                         (1090, 480, 1360, 1620),    # balancer + pedestal pole
                         (990, 880, 1380, 1215),     # flipping duo
                         (1030, 1245, 1215, 1430)]:  # matzah
    m[y0:y1, x0:x1] = 1
# never touch the clowns, the juggler, the hero
keep = np.zeros((H, W), np.float32)
for (x0, y0, x1, y1) in [(195, 1478, 345, 1900), (345, 1440, 545, 1900), (1185, 1320, 1370, 1820), (540, 600, 1000, 1580)]:
    keep[y0:y1, x0:x1] = 1
keep = cv2.GaussianBlur(keep, (0, 0), 6)
m = cv2.GaussianBlur(m, (0, 0), 14)*(1 - keep)
# match Kling's tone to the original around the edited zones
ring = (m > 0.02) & (m < 0.3)
for c in range(3):
    K[..., c] += A[..., c][ring].mean() - K[..., c][ring].mean()
O = A*(1-m[..., None]) + K*m[..., None]
# hero 12% larger, feathered ellipse around her
cx, cy, s = 770, 1240, 1.12
M = cv2.getRotationMatrix2D((cx, cy), 0, s)
Z = cv2.warpAffine(O, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
e = np.zeros((H, W), np.float32); cv2.ellipse(e, (cx, cy - 40), (285, 470), 0, 0, 360, 1, -1)
e = cv2.GaussianBlur(e, (0, 0), 30)*(1 - cv2.GaussianBlur(keep*0 + np.pad(np.zeros((H, W)), 0), (0, 0), 1))
cl = np.zeros((H, W), np.float32)
for (x0, y0, x1, y1) in [(195, 1478, 345, 1900), (345, 1440, 545, 1900), (1185, 1320, 1370, 1820)]:
    cl[y0:y1, x0:x1] = 1
e = e*(1 - cv2.GaussianBlur(cl, (0, 0), 8))
O = O*(1-e[..., None]) + Z*e[..., None]
# soft spotlight on her + gentle darkening of the edges (only inside the scene, not the text bands)
yy, xx = np.mgrid[0:H, 0:W]
spot = np.exp(-(((xx-cx)/420)**2 + ((yy-cy)/620)**2))
vig = 1 - 0.16*np.clip(1 - spot*1.6, 0, 1)*((yy > 520) & (yy < 1980))
O = O*vig[..., None] + spot[..., None]*np.array([20, 14, 6], np.float32)*0.6
Image.fromarray(np.clip(O, 0, 255).astype(np.uint8)).save(sys.argv[3], quality=95); print('saved', sys.argv[3])
# last remnants: purple sliver of the cube's performer behind the left clown's head, matzah edge by the juggler
O = np.array(Image.open(sys.argv[3]).convert('RGB'))
hsv = cv2.cvtColor(O, cv2.COLOR_RGB2HSV)
r = np.zeros((H, W), np.uint8)
r[1300:1410, 1165:1215] = ((hsv[1300:1410, 1165:1215, 2] > 120) & (hsv[1300:1410, 1165:1215, 1] < 120)).astype(np.uint8)*255  # pale matzah
r = cv2.dilate(r, np.ones((7, 7), np.uint8))
O = cv2.inpaint(O, r, 9, cv2.INPAINT_TELEA)
# purple sliver left of the clown's face: take the Kling-cleaned background there (clown's face itself untouched)
pm = np.zeros((H, W), np.float32); pm[1448:1532, 165:226] = 1; pm = cv2.GaussianBlur(pm, (0, 0), 5)[..., None]
O = (O.astype(np.float32)*(1-pm) + K*pm).clip(0, 255).astype(np.uint8)
Image.fromarray(O).save(sys.argv[3], quality=95); print('remnants cleaned', int((r > 0).sum()))
