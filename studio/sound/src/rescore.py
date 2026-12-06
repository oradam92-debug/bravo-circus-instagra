import sys, json, subprocess, os, hashlib
sys.path.insert(0,'/tmp/sound'); from gen import *
import librosa
from scipy.ndimage import maximum_filter1d, uniform_filter1d
R='/home/claude/bravo-circus-instagra'
def ffa(p):
    o=subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(o,np.float32).reshape(-1,2).astype(np.float64)
REF={}
def ref(name):
    if name not in REF:
        REF[name]=ffa(f'{R}/studio/real/bravo_v01.mov' if name=='v01' else f'{R}/studio/templates/trends/assets/circus_music.m4a')
    return REF[name]
def probe(p):
    o=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p],capture_output=True,text=True).stdout)
    v=[s for s in o['streams'] if s['codec_type']=='video'][0]; a=[s for s in o['streams'] if s['codec_type']=='audio']
    return float(v.get('duration',o['format']['duration'])), (float(a[0]['duration']) if a else None)
def grid(x,dur):
    y=librosa.resample(x.mean(1).astype(np.float32),orig_sr=SR,target_sr=22050)
    oe=librosa.onset.onset_strength(y=y,sr=22050,hop_length=256); t=librosa.frames_to_time(np.arange(len(oe)),sr=22050,hop_length=256)
    tempo,b=librosa.beat.beat_track(onset_envelope=oe,sr=22050,hop_length=256); bt=t[b]
    tempo=float(np.atleast_1d(tempo)[0])
    if len(bt)>3:
        per=np.median(np.diff(bt)); bpm=60/per
    else: per=60/max(tempo,60); bpm=60/per
    while bpm<95: bpm*=2; per/=2
    while bpm>165: bpm/=2; per*=2
    phase=float(np.median((bt%per))) if len(bt) else 0.0
    lo=int(0.25*len(oe)); hi=max(lo+1,int((dur-0.8)/dur*len(oe)))
    k=lo+int(np.argmax(oe[lo:hi])); H=float(t[k]); ratio=float(oe[k]/(np.percentile(oe,99)+1e-9))
    return bpm,phase,H,ratio
def subtract(x,refname,coarse):
    """coarse: list of (item_t0, item_t1, ref_offset) ; returns est music, residual, explained ratio"""
    r=ref(refname); n=len(x); est=np.zeros_like(x); wsum=np.zeros(n); B=int(0.4*SR); H_=B//2; win=np.hanning(B)
    expl=[]
    for s in range(0,n-B,H_):
        t=s/SR; off=None
        for a,b,o in coarse:
            if a-0.2<=t<=b+0.2: off=o; break
        if off is None: continue
        rs=int((t+off)*SR); L=int(0.03*SR)
        if rs-L<0 or rs+B+L>len(r): continue
        seg=x[s:s+B]; best=(1e18,0,None)
        mseg=seg.mean(1); rr=r[rs-L:rs+B+L].mean(1)
        c=np.correlate(rr,mseg,'valid'); lag=int(np.argmax(np.abs(c)))-L
        ra=r[rs+lag:rs+lag+B]
        g=np.array([ (seg[:,ch]*ra[:,ch]).sum()/((ra[:,ch]**2).sum()+1e-12) for ch in range(2)])
        res=seg-ra*g; e0=(seg**2).sum()+1e-12; e1=(res**2).sum(); expl.append(10*np.log10(e1/e0))
        if e1/e0<0.3:
            est[s:s+B]+=(ra*g)*win[:,None]; wsum[s:s+B]+=win
    m=wsum>1e-3; est[m]/=wsum[m,None]; est[~m]=0
    # blocks not covered: keep est 0 (all residual)
    return est, x-est, float(np.median(expl)) if expl else 0.0, float(np.mean(np.array(expl)<-10)) if expl else 0.0
def gate(res,floor_db=-42):
    e=np.sqrt(uniform_filter1d((res**2).mean(1),int(0.01*SR)))
    db=20*np.log10(e+1e-9); thr=max(floor_db,np.percentile(db,50)+12)
    g=(db>thr).astype(float); g=maximum_filter1d(g,int(0.15*SR)); g=uniform_filter1d(g,int(0.02*SR))
    return res*g[:,None], thr, float(g.mean())
def coarse_fp(x):
    import fp_lite
    return fp_lite.match(x)
def write_txt(path,lines): open(path,'w').write('\n'.join(lines)+'\n')
def md5(p): return hashlib.md5(open(p,'rb').read()).hexdigest()
def mux(src,wav,out,t=None):
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-i',wav,]+(['-t',f'{t:.3f}'] if t else [])+['-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out],check=True)
def vmd5(p): return subprocess.run(['ffmpeg','-v','error','-i',p,'-map','0:v','-c','copy','-f','md5','-'],capture_output=True,text=True).stdout.strip()
def qa(src,out,H):
    vd,ad=probe(out); vd0,ad0=probe(src)
    a=ffa(out); I,tp=measure(out)
    d=np.abs(np.diff(a,axis=0)).max(1); click=float(d.max()/(np.percentile(d,99.9)+1e-9))
    hs=None
    if H is not None:
        y=librosa.resample(a.mean(1).astype(np.float32),orig_sr=SR,target_sr=22050); oe=librosa.onset.onset_strength(y=y,sr=22050,hop_length=256)
        t=librosa.frames_to_time(np.arange(len(oe)),sr=22050,hop_length=256); w=(t>H-0.25)&(t<H+0.25); hs=float(t[w][np.argmax(oe[w])]-H) if w.any() else None
    return dict(I=I,tp=tp,vdur=vd,adur=ad,vdur0=vd0,adur0=ad0,vmd5_same=vmd5(src)==vmd5(out),click_ratio=round(click,2),hit_offset=None if hs is None else round(hs,3))
