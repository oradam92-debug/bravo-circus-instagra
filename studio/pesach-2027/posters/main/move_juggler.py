"""Move the juggler (with his balls and matza) inward on the 9:16 plate.
usage: python3 move_juggler.py plate_in.jpg plate_out.jpg dx
"""
import sys, numpy as np, cv2
from PIL import Image
from rembg import remove, new_session
src, dst, dx = sys.argv[1], sys.argv[2], int(sys.argv[3])
P = np.array(Image.open(src).convert('RGB'))
X0, Y0, X1, Y1 = 1090, 1290, 1440, 1920          # juggler region (1440x2560 plate)
crop = Image.fromarray(P[Y0:Y1, X0:X1])
a = np.array(remove(crop, session=new_session('isnet-general-use')))[..., 3].astype(np.float32)/255
# props he juggles: matza + balls (centres/radii in plate px)
Pc = P[Y0:Y1, X0:X1].astype(np.float32); lum = Pc.mean(2)
for cx, cy, r, thr in [(1145, 1445, 50, 120), (1162, 1346, 14, 150), (1278, 1322, 15, 150), (1257, 1461, 15, 150)]:
    c = np.zeros_like(a); cv2.circle(c, (cx-X0, cy-Y0), r, 1.0, -1)
    a = np.maximum(a, c*(lum > thr))
a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
a = cv2.GaussianBlur(a, (0, 0), 1.2)
M = np.zeros(P.shape[:2], np.float32); M[Y0:Y1, X0:X1] = a
# clean background where he stood
hole = (cv2.dilate((M > 0.1).astype(np.uint8), np.ones((7, 7), np.uint8))*255)
bg = cv2.inpaint(P, hole, 5, cv2.INPAINT_TELEA).astype(np.float32)
# body hole: clone sharp texture from just right of him (no wrap past the frame)
xs = np.clip(np.arange(P.shape[1]) + 62, 0, P.shape[1]-1)
clone = P[:, xs].astype(np.float32)
body = (hole > 0) & (np.arange(P.shape[0])[:, None] > 1480)
cl = cv2.GaussianBlur(body.astype(np.float32), (0, 0), 3)[..., None]
bg = bg*(1-cl) + clone*cl
# soften the inpainted patch so it reads as smoke/dark sky
blur = cv2.GaussianBlur(bg, (0, 0), 4); hm = (cv2.GaussianBlur(hole.astype(np.float32)/255, (0, 0), 6)*(1-cl[..., 0]))[..., None]
bg = bg*(1-hm) + blur*hm
# paste him shifted
Ms = np.roll(M, dx, axis=1); Ps = np.roll(P.astype(np.float32), dx, axis=1)
out = bg*(1-Ms[..., None]) + Ps*Ms[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst, quality=92)
print('moved juggler by', dx)
