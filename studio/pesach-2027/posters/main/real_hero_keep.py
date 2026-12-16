"""Keep the REAL aerialist (face, body, net) from the original stage photo inside the Kling-enhanced version of the same photo.
usage: python3 real_hero_keep.py original.jpg enhanced.png out.png
The two frames are registered (SIFT, similarity), the hero zone of the original is colour-matched to the enhanced
render and blended in with a soft mask; everything else (light, clowns, juggler) stays from the enhanced render.
"""
import sys, numpy as np, cv2
from PIL import Image
O = np.array(Image.open(sys.argv[1]).convert('RGB')); E = np.array(Image.open(sys.argv[2]).convert('RGB'))
H, W = E.shape[:2]
sift = cv2.SIFT_create(10000)
go = cv2.cvtColor(O, cv2.COLOR_RGB2GRAY); ge = cv2.cvtColor(cv2.resize(E, (W//2, H//2)), cv2.COLOR_RGB2GRAY)
ko, do = sift.detectAndCompute(go, None); ke, de = sift.detectAndCompute(ge, None)
m = cv2.BFMatcher().knnMatch(do, de, k=2); good = [a for a, b in m if a.distance < 0.7*b.distance]
src = np.float32([ko[g.queryIdx].pt for g in good]); dst = np.float32([ke[g.trainIdx].pt for g in good])*2
Mx, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=5)
print('matches', len(good), 'inliers', int(inl.sum()), 'scale', np.hypot(Mx[0, 0], Mx[0, 1]))
R = cv2.warpAffine(O, Mx, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
R = cv2.fastNlMeansDenoisingColored(R.astype(np.uint8), None, 5, 5, 7, 21).astype(np.float32)
R = R + (R - cv2.GaussianBlur(R, (0, 0), 2.5))*0.5
Ef = E.astype(np.float32)
# hero zone: where the original and the enhanced differ around the aerialist (upper-middle), as a soft blob
d = cv2.GaussianBlur(np.abs(R - Ef).mean(2), (0, 0), 6)
zone = np.zeros((H, W), np.float32); zone[int(H*0.02):int(H*0.50), int(W*0.30):int(W*0.80)] = 1
hm = ((d > 18) & (zone > 0)).astype(np.uint8)
hm = cv2.morphologyEx(hm, cv2.MORPH_CLOSE, np.ones((61, 61), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(hm); big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); hm = (lab == big).astype(np.uint8)
hm = cv2.dilate(hm, np.ones((41, 41), np.uint8)).astype(np.float32)
hm = cv2.GaussianBlur(hm, (0, 0), 22)
# colour match the original hero zone to the enhanced render's grade
ring = (hm > 0.1) & (hm < 0.6)
lr = cv2.cvtColor(np.clip(R, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
le = cv2.cvtColor(E, cv2.COLOR_RGB2LAB).astype(np.float32)
inner = hm > 0.6
for c in range(3):
    s = le[..., c][inner].std()/max(lr[..., c][inner].std(), 1) if c == 0 else 1.0
    lr[..., c] = (lr[..., c] - lr[..., c][inner].mean())*s + le[..., c][inner].mean()
R = cv2.cvtColor(np.clip(lr, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
out = Ef*(1 - hm[..., None]) + R*hm[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[3]); print('saved', sys.argv[3])
np.save(sys.argv[3] + '.mask.npy', hm.astype(np.float16))
