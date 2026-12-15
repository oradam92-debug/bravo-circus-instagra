import numpy as np,cv2,sys
from PIL import Image
P='/tmp/claude-0/-home-claude-bravo-circus-instagra/2da11b58-911c-5dd5-80de-00b56276f8d7/scratchpad/poster/'
src=open(P+'type/metal.py').read().split("for f in ['frl'")[0]; exec(src)
base=cv2.cvtColor(cv2.imread(P+'layers/clean_top2.png'),cv2.COLOR_BGR2RGB).astype(np.float32); H,W=base.shape[:2]
def over(img,rgb,a,x,y):
    h,w=a.shape; a=a[...,None]; img[y:y+h,x:x+w]=rgb*a+img[y:y+h,x:x+w]*(1-a)
yy,xx=np.mgrid[0:H,0:W]; e=((xx-W/2)/1600)**2+((yy-500)/430)**2
base*=(1-(np.clip(1-e,0,1)**1.3*0.5)[...,None])
wm=np.array(Image.open(P+'type/wordmark_nsh.png')).astype(np.float32)
wm=cv2.resize(wm,None,fx=0.86,fy=0.86,interpolation=cv2.INTER_AREA)
wa=wm[...,3]/255; wx=(W-wm.shape[1])//2; wy=330
em=np.array(Image.open(P+'type/emblem.png')).astype(np.float32); ew=660; eh=int(em.shape[0]*ew/em.shape[1])
em=cv2.resize(em,(ew,eh),interpolation=cv2.INTER_AREA); over(base,em[...,:3],em[...,3]/255,(W-ew)//2,wy-eh+30)
over(base,np.zeros(3),cv2.GaussianBlur(wa,(0,0),14)*0.8,wx,wy+16)
over(base,wm[...,:3],wa,wx,wy)
pm=np.array(Image.open(P+'type/presents_m.png'))[...,3].astype(np.float32)/255
ys,xs=np.where(pm>0.02); pm=pm[ys.min()-8:ys.max()+8,xs.min()-8:xs.max()+8]; pm=np.pad(pm,20)
pc,_=shade(pm,GOLD,2.5,0.6,1.5); py=wy+wm.shape[0]-5
over(base,np.zeros(3),cv2.GaussianBlur(pm,(0,0),6)*0.7,(W-pm.shape[1])//2,py+6)
over(base,pc,pm,(W-pm.shape[1])//2,py)
Image.fromarray(np.clip(base,0,255).astype(np.uint8)).save(P+'layers/final4.png')
