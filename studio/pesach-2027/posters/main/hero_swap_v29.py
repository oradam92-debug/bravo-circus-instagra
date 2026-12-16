"""Put a Kling/NBP-rendered central hero (rendered INTO the clean gate) into the poster layout.
usage: python3 hero_swap_v29.py SCRATCH render.png out_art.jpg
Only the gate zone comes from the render (registered to the layout); the logo band, the clowns and the juggler
stay from the approved art (original faces).
"""
import sys, numpy as np, cv2
from PIL import Image
S = sys.argv[1] + '/'; W, H = 1440, 2560
A = np.array(Image.open(S + 'up/art_v27t.jpg').convert('RGB'))
E = np.array(Image.open(sys.argv[2]).convert('RGB'))
sift = cv2.SIFT_create(8000)
ga = cv2.cvtColor(A, cv2.COLOR_RGB2GRAY); sc = 0.5
ge = cv2.cvtColor(cv2.resize(E, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
# match only on the stable surroundings (columns, floor, clowns, juggler) - not the gate centre
mask_a = np.full(ga.shape, 255, np.uint8); mask_a[480:1750, 300:1160] = 0
ka, da = sift.detectAndCompute(ga, mask_a); ke, de = sift.detectAndCompute(ge, None)
m = cv2.BFMatcher().knnMatch(de, da, k=2); good = [a for a, b in m if a.distance < 0.7*b.distance]
src = np.float32([ke[g.queryIdx].pt for g in good])/sc; dst = np.float32([ka[g.trainIdx].pt for g in good])
Mx, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=4)
print('matches', len(good), 'inliers', int(inl.sum()), 'scale', np.hypot(Mx[0, 0], Mx[0, 1]))
R = cv2.warpAffine(E, Mx, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
Af = A.astype(np.float32)
z = np.zeros((H, W), np.float32); z[470:1880, 250:1200] = 1            # gate opening + hero + her silks
for x0, y0, x1, y1 in [(195, 1440, 545, 1910), (1185, 1320, 1370, 1830)]:
    z[y0:y1, x0:x1] = 0                                                 # never the clowns / juggler
z = cv2.GaussianBlur(z, (0, 0), 18)
ring = (z > 0.05) & (z < 0.4)
for c in range(3):
    R[..., c] += Af[..., c][ring].mean() - R[..., c][ring].mean()
O = Af*(1 - z[..., None]) + R*z[..., None]
O = O + np.random.default_rng(3).normal(0, 1.8, (H, W, 1)).astype(np.float32)
Image.fromarray(np.clip(O, 0, 255).astype(np.uint8)).save(sys.argv[3], quality=95); print('saved', sys.argv[3])
