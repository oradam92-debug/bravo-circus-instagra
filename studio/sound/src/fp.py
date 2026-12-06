import yaml, numpy as np, librosa, subprocess, os, json, sys
R='/home/claude/bravo-circus-instagra'; SRf=16000; HOP=320  # 50 fps
def load(p):
    o=subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','1','-ar',str(SRf),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(o,np.float32)
def feat(y):
    if len(y)<SRf: return None
    S=librosa.feature.melspectrogram(y=y,sr=SRf,n_fft=1024,hop_length=HOP,n_mels=40,fmin=60,fmax=7000)
    F=np.log(S+1e-6); F=(F-F.mean(0))/(F.std(0)+1e-6); return F
refs={'v01':feat(load(f'{R}/studio/real/bravo_v01.mov')),'cmf':feat(load('/home/claude/music/circus_music_full.mp3'))}
def match(F,w=100):
    out=[]
    for s in range(0,F.shape[1]-w+1,50):
        q=F[:,s:s+w]; best=(0,None,None)
        for name,Rf in refs.items():
            if Rf.shape[1]<w: continue
            sc=np.array([ (q*Rf[:,k:k+w]).mean() for k in range(0,Rf.shape[1]-w+1,1)])
            k=sc.argmax()
            if sc[k]>best[0]: best=(sc[k],name,k)
        out.append((s/50,round(float(best[0]),2),best[1],best[2]/50 if best[2] is not None else None))
    return out
def segs(m,thr=0.45):
    res=[];cur=None
    for t,sc,name,off in m:
        if sc<thr: 
            if cur: res.append(cur); cur=None
            continue
        st=off-t
        if cur and cur[0]==name and abs(cur[1]-st)<0.15: cur[3]=t+2; continue
        if cur: res.append(cur)
        cur=[name,st,t,t+2]
    if cur: res.append(cur)
    return [f"{n} {s+a:.1f}–{s+b:.1f} (בסרטון {a:.0f}–{b:.0f})" for n,s,a,b in res]
files=json.load(open('/tmp/sound/work/active.json'))
out={}
for p in files:
    y=load(p); F=feat(y)
    if F is None: out[p]={'dur':len(y)/SRf,'segs':['אין אודיו']}; continue
    m=match(F); sc=[x[1] for x in m]
    out[p]={'dur':round(len(y)/SRf,1),'segs':segs(m),'match_ratio':round(float(np.mean(np.array(sc)>=0.45)),2),'rms_db':round(float(20*np.log10(np.sqrt((y**2).mean())+1e-9)),1)}
    print(os.path.basename(p),out[p],flush=True)
json.dump(out,open('/tmp/sound/work/fp.json','w'),ensure_ascii=False,indent=1)
