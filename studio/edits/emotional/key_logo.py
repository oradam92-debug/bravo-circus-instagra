"""Key the gold 'קרקס החלומות' lettering + compass ornament out of brand/templates/logo_band.jpg
(no slogan ribbon, no string lights). Output: RGBA PNG. Usage: python3 key_logo.py out.png"""
import sys
from PIL import Image
import numpy as np
REPO='/home/claude/bravo-circus-instagra'
a=np.asarray(Image.open(f'{REPO}/brand/templates/logo_band.jpg').convert('RGB')).astype(np.float32)
crop=a[62:292,150:1105].copy()
R,G,B=crop[...,0],crop[...,1],crop[...,2]
s=np.clip((((R+G)/2-B)-40)/60,0,1)*np.clip(((R*0.3+G*0.6+B*0.1)-70)/60,0,1)
h,w=s.shape
yy,xx=np.mgrid[0:h,0:w]
s[(yy<75)&((xx<130)|(xx>825))]=0          # string lights
s[:,:24]=0; s[:,930:]=0
s[(yy>212)&((xx<150)|(xx>800))]=0         # ribbon tails / figures
out=np.dstack([crop,s*255]).astype(np.uint8)
Image.fromarray(out,'RGBA').save(sys.argv[1])
