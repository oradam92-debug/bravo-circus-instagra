import sys,numpy as np,cv2
from PIL import Image
def load(p):
    a=np.array(Image.open(p).convert('RGBA'))[...,3].astype(np.float32)/255
    ys,xs=np.where(a>0.02); return a[ys.min()-30:ys.max()+30, xs.min()-30:xs.max()+30]
def pad(a,n): return np.pad(a,n)
def bevel(a,width,soft=1.5):
    m=(a>0.5).astype(np.uint8)
    d=cv2.distanceTransform(m,cv2.DIST_L2,5)
    h=np.clip(d/width,0,1); h=np.sin(h*np.pi/2)  # rounded profile
    h=cv2.GaussianBlur(h,(0,0),soft)
    gy,gx=np.gradient(h*width*0.9)
    n=np.dstack([-gx,-gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    L=np.array([-0.45,-0.65,0.62]); L/=np.linalg.norm(L)
    diff=np.clip((n*L).sum(2),0,1)
    H=L+np.array([0,0,1]); H/=np.linalg.norm(H)
    spec=np.clip((n*H).sum(2),0,1)**70
    return diff,spec,h
def gradient(h,w,stops):
    y=np.linspace(0,1,h); out=np.zeros((h,3))
    ps=[s[0] for s in stops]; 
    for c in range(3): out[:,c]=np.interp(y,ps,[s[1][c] for s in stops])
    return np.repeat(out[:,None,:],w,1)
GOLD=[(0,(255,243,200)),(.25,(240,205,120)),(.47,(196,146,58)),(.53,(122,80,26)),(.7,(214,168,80)),(.88,(252,230,160)),(1,(170,120,45))]
RED=[(0,(214,40,58)),(.3,(186,16,40)),(.5,(150,8,30)),(.56,(112,4,22)),(.8,(166,12,36)),(.95,(200,34,52)),(1,(120,6,24))]
def shade(a,stops,width,spec_amt=1.0,rough=0):
    H,W=a.shape; base=gradient(H,W,stops)
    diff,spec,h=bevel(a,width)
    col=base*(0.72+0.42*diff[...,None])+255*spec_amt*spec[...,None]*np.array([1,.96,.85])
    if rough:
        n=cv2.GaussianBlur(np.random.randn(H,W).astype(np.float32),(0,0),1.2)*rough
        col+=n[...,None]
    return np.clip(col,0,255),a
def word(path,kind,scale):
    a=load(path); a=cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC); a=pad(a,40)
    if kind=='g':
        col,al=shade(a,GOLD,4,0.8,2.5)
        return col,al
    # red with gold rim
    rim=cv2.dilate((a>0.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype(np.float32)
    rim=cv2.GaussianBlur(rim,(0,0),0.8)
    gcol,_=shade(rim,GOLD,4,0.9,2)
    inner=cv2.erode((a>0.5).astype(np.uint8),np.ones((2,2),np.uint8)).astype(np.float32)
    inner=cv2.GaussianBlur(inner,(0,0),0.7)
    rcol,_=shade(inner,RED,3.5,0.35,1.5)
    col=gcol*(1-inner[...,None])+rcol*inner[...,None]
    return col,np.maximum(rim,a)
def compose(font,out,bg=True):
    g=word(f'm_{font}_g.png','g',1.0); r=word(f'm_{font}_r.png','r',1.0)
    em=np.array(Image.open('emblem.png').convert('RGBA')).astype(np.float32)
    gap=34
    W=g[0].shape[1]+r[0].shape[1]+gap; Hw=max(g[0].shape[0],r[0].shape[0])
    ew=int(W*0.5); eh=int(em.shape[0]*ew/em.shape[1]); em=cv2.resize(em,(ew,eh),interpolation=cv2.INTER_AREA)
    H=eh+Hw-40+120; CW=W+200
    canvas=np.zeros((H,CW,3),np.float32); A=np.zeros((H,CW),np.float32)
    def put(col,al,x,y):
        h,w=al.shape
        # shadow
        sh=cv2.GaussianBlur(al,(0,0),10)*0.75
        sA=np.zeros_like(A); sA[y+12:y+12+h,x:x+w]=sh[:H-y-12,:] if y+12+h>H else sh
        canvas[:]=canvas*(1-sA[...,None]); A[:]=A+sA*(1-A)
        c=canvas[y:y+h,x:x+w]; a=al[...,None]
        canvas[y:y+h,x:x+w]=col*a+c*(1-a); A[y:y+h,x:x+w]=al+A[y:y+h,x:x+w]*(1-al)
    top=eh-40
    # RTL: gold (קרקס) on right, red on left; align baselines by bottom of word boxes minus descender: align top instead
    x0=100
    put(r[0],r[1],x0,top+ (Hw-r[0].shape[0])//2 if False else top)
    put(g[0],g[1],x0+r[0].shape[1]+gap,top)
    ex=(CW-ew)//2; ea=em[...,3]/255
    put(em[...,:3],ea,ex,20)
    rgba=np.dstack([np.clip(canvas/np.maximum(A[...,None],1e-4),0,255),A*255]).astype(np.uint8)
    Image.fromarray(rgba,'RGBA').save(out)
for f in ['frl','bona','nsh','bel']: compose(f,f'W_{f}.png')
