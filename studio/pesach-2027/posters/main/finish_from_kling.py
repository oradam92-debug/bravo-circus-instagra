"""Final art layer from a Kling whole-poster render: resize to the 1440x2560 working plate,
then put back the compass emblem + Blender 3D logo exactly as in compose_main.py.
usage: python3 finish_from_kling.py kling_render.png out.jpg
"""
import sys, os, numpy as np, cv2
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
W, H = 1440, 2560; k = W/1080
out = np.array(Image.open(sys.argv[1]).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W]
def paste(img, rgba, cx, top, width):
    im = Image.open(rgba).convert('RGBA'); im = im.crop(im.split()[3].getbbox())
    hh_ = int(im.height*width/im.width); im = np.array(im.resize((int(width), hh_), Image.LANCZOS)).astype(np.float32)
    x0, y0 = int(cx-width/2), int(top); al = im[..., 3:]/255
    sh = cv2.GaussianBlur(im[..., 3]/255, (0, 0), 14*k)[..., None]*0.32
    o_ = int(6*k); img[y0+o_:y0+o_+hh_, x0:x0+int(width)] *= (1-sh)
    img[y0:y0+hh_, x0:x0+int(width)] = img[y0:y0+hh_, x0:x0+int(width)]*(1-al) + im[..., :3]*al
gl = np.exp(-(((xx-W/2)/(W*0.34))**2 + ((yy-340)/(115))**2))
out += (gl*40)[..., None]*np.array([1, 0.8, 0.45])
paste(out, os.path.join(here, '..', '..', '..', '..', 'brand', 'logos', 'bravo-candidates', 'typo-round4', 'emblem-C.png'), W/2, 92, 300)
paste(out, os.path.join(here, 'logo3d', os.environ.get('LOGO', 'bravo-logo-3d-gold.png')), W/2, 228, 780)   # owner: all gold, like 'קרקס החלומות'
out += np.random.default_rng(7).normal(0, 2.0, (H, W))[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[2], quality=95)
print('saved', sys.argv[2])
