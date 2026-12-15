"""Clear the flat logo (for the 3D one) and, optionally, the LED cube from the 9:16 plate.
usage: python3 clean_plate.py in.png out.png [--cube]
"""
import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]; cube = '--cube' in sys.argv
P = np.array(Image.open(src).convert('RGB')); f = P.astype(np.int32)
r, g, b = f[..., 0], f[..., 1], f[..., 2]; lum = f.mean(2)
yy, xx = np.mgrid[0:P.shape[0], 0:P.shape[1]]
M = np.zeros(P.shape[:2], np.uint8)
# logo + emblem + 'מציג': red or bright gold pixels in the title box
box = (xx > 240) & (xx < 1180) & (yy > 165) & (yy < 492)
logo = box & (((r - g > 45) & (r > 90)) | ((lum > 80) & (r - b > 35)))
M |= logo.astype(np.uint8)
if cube:   # neon cube + the purple artist inside it, above the mime's hat
    cb = (xx > 95) & (xx < 385) & (yy > 1295) & (yy < 1455)
    neon = cb & ((lum > 120) | ((b - g > 25) & (r > 60)))
    M |= neon.astype(np.uint8)
M = cv2.dilate(M, np.ones((11, 11), np.uint8))
if cube: M[1295:1452, 95:385] = cv2.morphologyEx(M[1295:1452, 95:385], cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
out = cv2.inpaint(P, M*255, 15, cv2.INPAINT_TELEA).astype(np.float32)
soft = cv2.GaussianBlur(out, (0, 0), 9); mm = cv2.GaussianBlur(M.astype(np.float32), (0, 0), 6)[..., None]
out = out*(1-mm) + soft*mm
# wide soft hand-over back to the original sky so no rectangle edge shows (the spotlights fade back in)
wide = cv2.GaussianBlur(cv2.dilate(M, np.ones((61, 61), np.uint8)).astype(np.float32), (0, 0), 28)
wide = np.maximum(wide, M.astype(np.float32))[..., None]
big = cv2.GaussianBlur(out, (0, 0), 22)
fill = out*0.5 + big*0.5
out = fill*wide + P.astype(np.float32)*(1-wide)
# keep overall brightness of the cleared band equal to its surroundings
ring = (cv2.dilate(M, np.ones((121, 121), np.uint8)) > 0) & (wide[..., 0] < 0.2)
core = wide[..., 0] > 0.8
if ring.any() and core.any():
    gain = out[ring].mean(0)/np.maximum(out[core].mean(0), 1)
    out = out*(1 + (np.clip(gain, 0.8, 1.4)-1)*wide)
# put a few stars back into the cleared sky
rng = np.random.default_rng(11)
for _ in range(60):
    x, y = rng.integers(260, 1170), rng.integers(170, 490)
    if M[y, x]:
        s = rng.uniform(0.6, 1.6); cv2.circle(out, (int(x), int(y)), int(round(s)), (255, 245, 220), -1, cv2.LINE_AA)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
print('cleaned', dst, 'cube' if cube else '')
