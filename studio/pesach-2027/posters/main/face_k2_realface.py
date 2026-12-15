import numpy as np, cv2, sys
from PIL import Image
L='/home/user/bravo-circus-instagra/studio/pesach-2027/posters/layers/'
R=np.load('real_0.npy')+[700,580]; K=np.load('k2_0.npy')+[850,2200]
M,inl=cv2.estimateAffinePartial2D(R.astype(np.float32),K.astype(np.float32),method=cv2.RANSAC,ransacReprojThreshold=6)
s=np.hypot(M[0,0],M[0,1]); print('scale',s,'rot',np.degrees(np.arctan2(M[1,0],M[0,0])),'inliers',inl.sum())
k=np.array(Image.open(L+'hero-aerialist-kling2.png')).astype(np.float32); H,W=k.shape[:2]
photo=np.array(Image.open('../alena/stori17_aerial-net-gate.jpg').convert('RGB')).astype(np.float32)
photo=cv2.fastNlMeansDenoisingColored(photo.astype(np.uint8),None,3,3,5,15).astype(np.float32)
from skimage.transform import PiecewiseAffineTransform, warp
# mesh warp: the real face's own pixels, laid onto the Kling head geometry (no doubled brows/eyes)
x0,y0,x1,y1=900,2250,1600,2950
Rs=R@M[:,:2].T+M[:,2]                      # real landmarks after similarity (for anchors far from face)
ys,xs=np.mgrid[y0:y1:70,x0:x1:70]; anch=np.c_[xs.ravel(),ys.ravel()].astype(np.float64)
cen=K.mean(0); far=np.hypot(*(anch-cen).T)>1.25*np.hypot(*(K-cen).T).max()
anch=anch[far]; Minv=cv2.invertAffineTransform(M)
src_anch=anch@Minv[:,:2].T+Minv[:,2]
t=PiecewiseAffineTransform(); t.estimate(np.r_[K,anch]-[x0,y0], np.r_[R,src_anch])
crop=warp(photo/255.0, t, output_shape=(y1-y0,x1-x0), order=3, mode='reflect')*255
wr=np.zeros((H,W,3),np.float32); wr[y0:y1,x0:x1]=crop
# inner-face mask from Kling mesh: face oval minus hairline/forehead top, shrunk & feathered
OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
FORE={10,338,297,332,284,251,21,54,103,67,109,151,108,69,104,68,71,337,299,333,298,301,9,107,66,105,63,70,336,296,334,293,300,46,53,52,65,55,285,295,282,283,276,139,162,127,34,143,156,389,356,264,368,383}
keep=[i for i in range(len(K)) if i not in FORE]
m=np.zeros((H,W),np.float32); cv2.fillConvexPoly(m,cv2.convexHull(K[keep].astype(np.int32)),1.0)
mr=np.zeros((H,W),np.float32); cv2.fillPoly(mr,[(R[OVAL]@M[:,:2].T+M[:,2]).astype(np.int32)],1.0)
m=cv2.erode(m,np.ones((9,9),np.uint8)); m=cv2.GaussianBlur(m,(0,0),9)
# LAB match real -> kling inside the mask
lab_k=cv2.cvtColor(np.clip(k[...,:3],0,255).astype(np.uint8),cv2.COLOR_RGB2LAB).astype(np.float32)
lab_r=cv2.cvtColor(np.clip(wr,0,255).astype(np.uint8),cv2.COLOR_RGB2LAB).astype(np.float32)
sel=m>0.5
for c in range(3):
    a,b=lab_r[...,c][sel],lab_k[...,c][sel]
    lab_r[...,c]=(lab_r[...,c]-a.mean())*(b.std()/max(a.std(),1) if c==0 else 1)*1.0+b.mean()
wr=cv2.cvtColor(np.clip(lab_r,0,255).astype(np.uint8),cv2.COLOR_LAB2RGB).astype(np.float32)
# re-add a little Kling-like fine grain so the upscaled face isn't waxy
SIG=float(__import__('os').environ.get('SIG','14'))
lowK=cv2.GaussianBlur(k[...,:3],(0,0),SIG); hiR=wr-cv2.GaussianBlur(wr,(0,0),SIG)
LOWMIX=float(__import__('os').environ.get('LOWMIX','0.35'))   # some of her real skin tone/shading too
lowR=cv2.GaussianBlur(wr,(0,0),SIG)
face=lowK*(1-LOWMIX)+lowR*LOWMIX+hiR*float(__import__("os").environ.get("HI","1.0"))
out=k.copy(); out[...,:3]=k[...,:3]*(1-m[...,None])+face*m[...,None]
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(L+'hero-aerialist-kling2-realface.png')
x0,y0=900,2250
def flat(a): bg=np.full(a.shape[:2]+(3,),120.,np.float32); al=a[...,3:4]/255; return bg*(1-al)+a[...,:3]*al
c=np.concatenate([flat(k)[y0:y0+650,x0:x0+650],flat(out)[y0:y0+650,x0:x0+650],np.dstack([m[y0:y0+650,x0:x0+650]*255]*3)],1)
Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save('face_cmp.jpg')

sm=lambda a: np.array(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).resize((a.shape[1]//4,a.shape[0]//4),Image.LANCZOS).resize((a.shape[1]//2,a.shape[0]//2),Image.NEAREST))
y0,x0=2150,850
c=np.concatenate([sm(flat(k)[y0:y0+800,x0:x0+800]),sm(flat(out)[y0:y0+800,x0:x0+800]),sm(np.dstack([m]*3)[y0:y0+800,x0:x0+800]*255)],1)
Image.fromarray(c).save('face_final_scale.png')
