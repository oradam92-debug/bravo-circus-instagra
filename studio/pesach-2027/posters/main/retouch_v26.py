"""Final polish of the main poster art (1440x2560), editing-room round 12. usage: python3 retouch_v26.py in.jpg out.jpg"""
import sys, numpy as np, cv2
from PIL import Image
I = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); H, W = I.shape[:2]
def fe(x0, y0, x1, y1, s):
    m = np.zeros((H, W), np.float32); m[y0:y1, x0:x1] = 1; return cv2.GaussianBlur(m, (0, 0), s)[..., None]
def grain(img, m, s, seed):
    return img + np.random.default_rng(seed).normal(0, s, (H, W, 1)).astype(np.float32)*m
# 1) dark gap between the knees -> soft warm inner-knee shadow
k = np.zeros((H, W), np.uint8); cv2.ellipse(k, (622, 1455), (14, 22), 0, 0, 360, 255, -1)
dark = (I.mean(2) < 95).astype(np.uint8)*255; km = cv2.dilate(k & dark, np.ones((5, 5), np.uint8))
fill = cv2.inpaint(np.clip(I, 0, 255).astype(np.uint8), km, 7, cv2.INPAINT_TELEA).astype(np.float32)
skin = I[1440:1467, 640:660].reshape(-1, 3).mean(0)
mk = cv2.GaussianBlur((km > 0).astype(np.float32), (0, 0), 3)[..., None]
I = I*(1-mk) + (fill*0.5 + skin*0.72*0.5)*mk
I = grain(I, mk, 4, 1)
# 2) stocking-top tone step above both knees: smooth the band vertically
band = fe(556, 1402, 716, 1442, 7)
I = I*(1-band) + cv2.GaussianBlur(I, (1, 0), sigmaX=0.1, sigmaY=9)*band if False else I*(1-band) + cv2.blur(I, (3, 31))*band
I = grain(I, band, 3.5, 2)
# 3) net: crisper cord in the lower net, soft contact shadow at the wrist
nm = fe(753, 667, 822, 935, 6)
I = I + (I - cv2.GaussianBlur(I, (0, 0), 1.2))*0.5*nm
sh = np.zeros((H, W), np.float32); cv2.ellipse(sh, (725, 975), (22, 4), 0, 0, 360, 1, -1); sh = cv2.GaussianBlur(sh, (0, 0), 3)[..., None]
# (a wrist contact shadow was tried and read as a dark bar across the sky - dropped)
# 4) legs a touch sharper (match the torso)
lm = fe(533, 1300, 868, 1635, 12)
I = I + (I - cv2.GaussianBlur(I, (0, 0), 1.5))*0.38*lm
# 5) light skin denoise on face/arm/chest (30%)
fm = np.zeros((H, W), np.float32); cv2.ellipse(fm, (815, 1120), (150, 170), 0, 0, 360, 1, -1); fm = cv2.GaussianBlur(fm, (0, 0), 20)[..., None]
dn = cv2.fastNlMeansDenoisingColored(np.clip(I, 0, 255).astype(np.uint8), None, 5, 5, 5, 15).astype(np.float32)
I = I*(1 - 0.3*fm) + dn*0.3*fm
# 6) left silks artist's nude leotard -> reads as a warm-gold costume
gm = fe(213, 773, 440, 933, 10)
hsv = cv2.cvtColor(np.clip(I, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
hsv[..., 1] = np.clip(hsv[..., 1]*(1 + 0.18*gm[..., 0]), 0, 255)
I = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)*gm + I*(1-gm)
Image.fromarray(np.clip(I, 0, 255).astype(np.uint8)).save(sys.argv[2], quality=95); print('saved', sys.argv[2])
