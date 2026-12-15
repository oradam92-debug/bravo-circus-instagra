"""Round-11 spot retouch on the hero zone (1440x2560 art coords).
usage: python3 retouch_v25.py in.png out.png"""
import sys, numpy as np, cv2
from PIL import Image
I = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
H, W = I.shape[:2]
hsv = cv2.cvtColor(I.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
def box(x0, y0, x1, y1):
    m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = True; return m
def inpaint(img, m, r=6):
    return cv2.inpaint(np.clip(img, 0, 255).astype(np.uint8), m.astype(np.uint8)*255, r, cv2.INPAINT_TELEA).astype(np.float32)
def grain(img, m, s=6.5, seed=1):
    n = np.random.default_rng(seed).normal(0, s, (H, W, 1)).astype(np.float32)
    return img + n*cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)[..., None]
# 1) grey studio wedge between raised arm and hair -> warm sky
wedge = box(733, 1012, 768, 1090) & (hsv[..., 1] < 95) & (hsv[..., 2] > 140)
wedge = cv2.dilate(wedge.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
I = grain(inpaint(I, wedge, 8), wedge, 7, 2)
# 2) bright slit between the thighs -> inner-thigh shadow
slit = (box(620, 1352, 642, 1450) & ((hsv[..., 2] > 150) | (hsv[..., 1] > 200))) | (box(622, 1336, 642, 1352) & (hsv[..., 1] > 90) & (hsv[..., 2] > 170))
slit = cv2.dilate(slit.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
I = inpaint(I, slit, 4)
sf = cv2.GaussianBlur(slit.astype(np.float32), (0, 0), 2)[..., None]; I = I*(1 - 0.15*sf); I = grain(I, slit, 5, 3)
# 3) grey lace smudge on the skirt -> clone skirt fabric from just to the right
sm = np.zeros((H, W), np.float32); cv2.ellipse(sm, (589, 1290), (16, 26), 0, 0, 360, 1.0, -1)
src = np.roll(I, -34, axis=1)                         # fabric 34 px to the right
sm = cv2.GaussianBlur(sm, (0, 0), 4)[..., None]
I = I*(1-sm) + src*sm
# 4) thighs: soften the hard dark band and the stocking-top line, lift the deepest darks
skin = box(598, 1338, 718, 1455) & (hsv[..., 1] > 70) & (hsv[..., 2] < 205)      # legs only, never the skirt
skin = cv2.morphologyEx(skin.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
skin = cv2.erode((skin | slit).astype(np.uint8), np.ones((5, 5), np.uint8))
lm = cv2.GaussianBlur(skin.astype(np.float32), (0, 0), 2.5)
soft = cv2.bilateralFilter(I.astype(np.uint8), 0, 30, 7).astype(np.float32)
soft = cv2.GaussianBlur(soft, (0, 0), 2.2)
lum = soft.mean(2, keepdims=True); lift = np.clip((95 - lum)/95, 0, 1)*0.45
soft = soft + (np.array([150, 102, 66], np.float32) - soft)*lift
I = I*(1-lm[..., None]*0.6) + soft*lm[..., None]*0.6
I = grain(I, lm > 0.3, 4.5, 4)
# 5) face: match body grain (denoise) + gentle sharpen
fm = np.zeros((H, W), np.float32); cv2.ellipse(fm, (805, 1092), (58, 50), -25, 0, 360, 1.0, -1); fm = cv2.GaussianBlur(fm, (0, 0), 8)
dn = cv2.fastNlMeansDenoisingColored(np.clip(I, 0, 255).astype(np.uint8), None, 7, 7, 5, 21).astype(np.float32)
dn = dn + 0.45*(dn - cv2.GaussianBlur(dn, (0, 0), 1.2))
I = I*(1-fm[..., None]) + dn*fm[..., None]
Image.fromarray(np.clip(I, 0, 255).astype(np.uint8)).save(sys.argv[2]); print('saved', sys.argv[2])
