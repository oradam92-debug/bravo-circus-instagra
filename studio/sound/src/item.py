import sys, json; sys.path.insert(0,'/tmp/sound')
from rescore import *
import fp_lite
def run(spec):
    src=f"{R}/media/{spec['src']}"; base=os.path.splitext(os.path.basename(spec['src']))[0]
    outrel=f"incoming/{base}-m2.mp4"; out=f"{R}/media/{outrel}"
    vd,ad=probe(src); x=ffa(src); n=len(x); dur=n/SR
    gsrc=fit(sf.read(spec['bedraw'])[0],n) if spec.get('bedraw') else x
    bpm,phase,H,ratio=grid(gsrc,dur)
    if spec.get('bpm'): bpm=spec['bpm']
    if 'hit' in spec and spec['hit']!='last_sfx_hit': H=spec['hit']
    elif ratio<1.15: H=None
    sfx=None; info={}
    if spec.get('sfx')=='subtract':
        m=fp_lite.match(x,{'v01':ref('v01'),'cmf':ref('cmf')})
        segs=[]
        for t,sc,name,off in m:
            if sc>0.45: segs.append((t,t+1.0,off,name))
        names=[s[3] for s in segs]; refname=max(set(names),key=names.count) if names else 'v01'
        coarse=[(a,b,o) for a,b,o,nm in segs if nm==refname]
        est,res,med,frac=subtract(x,refname,coarse)
        sfx,thr,gfrac=gate(res); info=dict(sub_ref=refname,sub_median_db=round(med,1),explained=round(frac,2),gate_open=round(gfrac,2))
        mus_ref=est
    elif spec.get('sfx','').startswith('raw:'):
        sfx=fit(sf.read(spec['sfx'][4:])[0],n); mus_ref=fit(sf.read(spec['bedraw'])[0],n); info=dict(sfx='rebuilt from timeline')
    elif spec.get('sfx')=='hits3j':
        lo=sosfilt(butter(4,160,'low',fs=SR,output='sos'),x.mean(1)); e=np.sqrt(uniform_filter1d(lo**2,480)); d=np.diff(e,prepend=0)
        from scipy.signal import find_peaks
        pk,_=find_peaks(d,distance=int(0.3*SR)); pk=sorted(pk[np.argsort(d[pk])[-6:]]); tt=np.arange(int(0.35*SR))/SR
        h=0.9*np.sin(2*np.pi*np.cumsum(55+90*np.exp(-25*tt))/SR)*np.exp(-9*tt)
        sfx=np.zeros((n,2)); hts=[]
        for p in pk[:5]:
            i=max(0,p-int(0.005*SR)); k=min(len(h),n-i); sfx[i:i+k]+=st(h)[:k]; hts.append(round(i/SR,3))
        mus_ref=x*0.55; info=dict(hits=hts)
        if spec.get('hit')=='last_sfx_hit': H=max(hts)
    else: mus_ref=x
    new=compose(spec['style'],spec['key'],spec.get('cbpm',bpm),dur,phase=phase,hit=H,seed=spec['seed'],mode=spec.get('mode','maj'),half=spec.get('half',False),intensity=spec.get('int',1.0))
    if sfx is not None:
        meter=pyln.Meter(SR); Lr=meter.integrated_loudness(mus_ref) if np.abs(mus_ref).max()>0 else -30; Ln=meter.integrated_loudness(new)
        new=new*10**((Lr-Ln)/20)+sfx
    y=master(new)
    wav=f'/tmp/sound/work/{base}-m2.wav'; sf.write(wav,np.vstack([y,np.zeros((int(0.25*SR),2))]),SR,subtype='PCM_24')
    mux(src,wav,out,max(vd,ad or 0)); q=qa(src,out,H); os.remove(wav)
    q.update(dict(bpm=round(bpm,2),phase=round(phase,3),hit=None if H is None else round(H,3),hit_ratio=round(ratio,2),**info))
    return outrel,q
if __name__=='__main__':
    spec=json.loads(sys.argv[1]); o,q=run(spec); print(json.dumps({'out':o,'qa':q},ensure_ascii=False))
