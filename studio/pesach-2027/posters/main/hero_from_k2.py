"""Kling environment + Kling-2 studio body with her REAL face (face_k2_realface.py) + her REAL aerial net.
usage: python3 hero_from_k2.py kling_faces.png art_k2f.png art_real_net.png out.png
 - body/dress/legs/ball zone comes from the Kling-2 composite (sharp, clean)
 - above her fist the Kling rope is replaced by the real net from the photo composite; the rope stays inside
   her hand as the gathered net, so there is no flat end and no grey wrist halo
"""
import sys, numpy as np, cv2
from PIL import Image
W, H = 1440, 2560
ld = lambda p: np.array(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
K, A, N = ld(sys.argv[1]), ld(sys.argv[2]), ld(sys.argv[3])
N = cv2.fastNlMeansDenoisingColored(np.clip(N, 0, 255).astype(np.uint8), None, 3, 3, 5, 15).astype(np.float32)
mb = np.zeros((H, W), np.float32)
cv2.rectangle(mb, (390, 700), (975, 1500), 1.0, -1)      # body, ball, legs (Kling-2)
cv2.rectangle(mb, (630, 600), (830, 700), 1.0, -1)       # column top up under the ribbon
cv2.rectangle(mb, (900, 1080), (1015, 1320), 1.0, -1)    # p4's own ball near the door
mb = cv2.GaussianBlur(mb, (0, 0), 38)
# gather the net into her fist: rows 780..940 are squeezed toward the rope centre (like a net bunched in a hand)
CX, Y0, Y1, YS = 718.0, 780, 940, 890          # YS: source row the bottom of the funnel samples (above the grey wrist)
mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
t = np.clip((my - Y0)/(Y1 - Y0), 0, 1)
f = 1 - 0.78*t**1.4
mapx = CX + (mx - CX)/f
mapy = np.where(my > Y0, Y0 + (my - Y0)*(YS - Y0)/(Y1 - Y0), my).astype(np.float32)
N = cv2.remap(N, mapx.astype(np.float32), mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
half = np.where(my < Y0, 54, 54*f)            # mask follows the funnel
mn = ((np.abs(mx - CX) < half) & (my > 560) & (my < 945)).astype(np.float32)
mn = cv2.GaussianBlur(mn, (0, 0), 5)
Z = A*(1-mn[..., None]) + N*mn[..., None]
ring = (mb > 0.05) & (mb < 0.5)
for c in range(3):
    Z[..., c] = Z[..., c] - Z[..., c][ring].mean() + K[..., c][ring].mean()
out = K*(1-mb[..., None]) + Z*mb[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[4])
print('saved', sys.argv[4])
