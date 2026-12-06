# Sound library - Nadav. Synthesis + FluidSynth (FluidR3_GM, MIT) + mastering.
import numpy as np, soundfile as sf, subprocess, re, os, tempfile, pretty_midi as pm
import pyloudnorm as pyln
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
SR=48000; SF2='/usr/share/sounds/sf2/FluidR3_GM.sf2'; W='/tmp/sound/work'
rng=np.random.default_rng(612)
def note(n): return pretty_midi_note(n)
def pretty_midi_note(n): return pm.note_name_to_number(n) if isinstance(n,str) else n
def inst(prog,drum=False,name=''): return pm.Instrument(program=prog,is_drum=drum,name=name)
def add(i,p,s,d,v=80): i.notes.append(pm.Note(velocity=int(np.clip(v,1,127)),pitch=pretty_midi_note(p),start=float(s),end=float(s+d)))
def cc(i,num,val,t=0.0): i.control_changes.append(pm.ControlChange(number=num,value=int(val),time=t))
def render(m,tail=4.0,gain=0.6,reverb=True):
    fd,mid=tempfile.mkstemp(suffix='.mid',dir=W); os.close(fd); wav=mid[:-4]+'.wav'
    m.write(mid)
    a=['fluidsynth','-ni','-q','-g',str(gain),'-r',str(SR),'-F',wav]
    if not reverb: a+=['-R','0']
    else: a+=['-o','synth.reverb.room-size=0.6','-o','synth.reverb.level=0.5','-o','synth.reverb.width=1.0']
    subprocess.run(a+['-o','synth.chorus.active=0',SF2,mid],check=True,capture_output=True)
    x,sr=sf.read(wav,always_2d=True); os.remove(mid); os.remove(wav)
    return x
def fit(x,n):
    if len(x)>=n: return x[:n]
    return np.vstack([x,np.zeros((n-len(x),x.shape[1]))])
def loopfold(x,L):
    """seamless loop: fold everything after L back onto the start"""
    n=int(round(L*SR)); x=fit(x,max(len(x),n)); out=x[:n].copy(); t=x[n:]
    while len(t): k=min(len(t),n); out[:k]+=t[:k]; t=t[k:]
    return out
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x,axis=0)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x,axis=0)
def hpf(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
def pink(n):
    w=rng.standard_normal(n); X=np.fft.rfft(w); f=np.arange(len(X)); f[0]=1; return np.fft.irfft(X/np.sqrt(f),n)
def make_ir(rt=2.2,pre=0.02):
    L=int((rt*1.3)*SR); tt=np.arange(L)/SR; IR=np.zeros((L,2))
    for c in range(2):
        n=rng.standard_normal(L)*np.exp(-6.91*tt/rt); n=sosfiltfilt(butter(2,[200,7000],'band',fs=SR,output='sos'),n); n[:int(pre*SR)]=0
        IR[:,c]=n/np.sqrt((n**2).sum())
    return IR
IR=make_ir()
def hall(x,wet=0.3,ir=None):
    ir=IR if ir is None else ir
    x=np.asarray(x,float); x=np.stack([x,x],1) if x.ndim==1 else x
    w=np.stack([fftconvolve(x[:,c],ir[:,c]) for c in range(2)],1)
    w*=np.sqrt((x**2).mean()/((w**2).mean()+1e-12))
    out=np.zeros_like(w); out[:len(x)]+=(1-wet)*x; out+=wet*w; return out
def st(y,d=0.0):  # mono->stereo with small haas
    y=np.asarray(y,float); k=int(d*SR); return np.stack([y,np.roll(y,k)],1)
def place(buf,x,t,g=1.0):
    i=int(round(t*SR)); x=np.asarray(x,float); x=np.stack([x,x],1) if x.ndim==1 else x
    if i>=len(buf): return
    k=min(len(x),len(buf)-i); buf[i:i+k]+=g*x[:k]
def env_adsr(n,a=0.01,d=0.1,s=0.7,r=0.2):
    t=np.arange(n)/SR; T=n/SR; e=np.where(t<a,t/a,np.where(t<a+d,1-(1-s)*(t-a)/d,s))
    rel=np.clip((T-t)/r,0,1); return e*rel
def hz(n): return 440*2**((pretty_midi_note(n)-69)/12)
# ---------- synth voices ----------
def bell(f,dur=1.8,amp=1.0):
    n=int(dur*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for r,a,d in [(1,1,dur*0.5),(2.0,0.45,dur*0.3),(2.76,0.3,dur*0.2),(5.4,0.15,dur*0.1),(8.9,0.06,0.05)]:
        y+=a*np.sin(2*np.pi*f*r*t+rng.uniform(0,6))*np.exp(-t/d)
    return y*np.minimum(1,t/0.002)*amp
def pad(freqs,dur,amp=0.2,det=0.12,cut=2500,a=0.8,r=1.0):
    n=int(dur*SR); t=np.arange(n)/SR; L=np.zeros(n); R=np.zeros(n)
    for f in freqs:
        for k,dd in enumerate([-det,0,det]):
            ff=f*2**(dd/12*0.1); ph=rng.uniform(0,6)
            saw=sum(np.sin(2*np.pi*ff*h*t+ph*h)/h for h in range(1,8))
            (L if k!=2 else R)[:]+=saw; (R if k!=0 else L)[:]+=saw*0.7
    y=np.stack([L,R],1); y=lp(y,cut,2); e=env_adsr(n,a,0.2,1.0,r)
    return y*e[:,None]*amp/ (len(freqs)*3)
def shimmer_bed(dur,chord,dens=5,amp=0.12,seed=1):
    r=np.random.default_rng(seed); n=int(dur*SR); y=np.zeros((n,2)); t=0
    while t<dur:
        f=hz(chord[r.integers(len(chord))])*r.choice([2,4]); b=bell(f,1.4,amp*r.uniform(0.4,1))
        p=r.uniform(0.2,0.8); place(y,np.stack([b*(1-p),b*p],1)*1.4,t); t+=r.exponential(1/dens)
    return y
def kick(dur=0.4,f0=55):
    n=int(dur*SR); t=np.arange(n)/SR; f=f0+90*np.exp(-t/0.03)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.18)
def clap(dur=0.3):
    n=int(dur*SR); t=np.arange(n)/SR; e=np.zeros(n)
    for o in [0,0.008,0.017,0.026]: e+=np.where(t>=o,np.exp(-(t-o)/0.006),0)*(t>=o)
    e+=np.exp(-t/0.09)*0.5*(t>0.026)
    return bp(rng.standard_normal(n),900,5000)*e
def hat(dur=0.08,open_=False):
    n=int((0.35 if open_ else dur)*SR); t=np.arange(n)/SR
    return hpf(rng.standard_normal(n),7000)*np.exp(-t/(0.12 if open_ else 0.02))
def timp_roll(f,dur,amp=1.0):
    n=int(dur*SR); t=np.arange(n)/SR; y=np.zeros(n)
    tt=0.0
    while tt<dur:
        g=(tt/dur)**1.6; m=int(0.6*SR); s=np.arange(m)/SR
        h=(np.sin(2*np.pi*f*s)+0.5*np.sin(2*np.pi*f*1.5*s)+0.3*np.sin(2*np.pi*f*1.99*s))*np.exp(-s/0.35)
        h+=lp(rng.standard_normal(m),900)*np.exp(-s/0.01)*0.3
        place_m(y,h*(0.15+0.85*g),tt); tt+=0.055
    return y*amp
def place_m(buf,x,t):
    i=int(t*SR); k=min(len(x),len(buf)-i)
    if k>0: buf[i:i+k]+=x[:k]
# ---------- mastering ----------
def tp_db(x):
    o=resample_poly(x,4,1,axis=0); return 20*np.log10(np.abs(o).max()+1e-12)
def limiter(x,ceil_db=-1.5,look=0.005,rel=0.08,circular=False):
    c=10**(ceil_db/20); o=resample_poly(x,4,1,axis=0); pk=np.abs(o).max(1).reshape(-1,4).max(1)[:len(x)]
    pk=np.pad(pk,(0,len(x)-len(pk)),constant_values=0)
    g=np.minimum(1,c/np.maximum(pk,1e-9))
    la=int(look*SR); from scipy.ndimage import minimum_filter1d
    g=minimum_filter1d(g,2*la+1,mode='wrap' if circular else 'nearest')
    a=np.exp(-1/(rel*SR)); out=np.empty_like(g); s=1.0
    for _ in range(2 if circular else 1):
        for i in range(len(g)):
            s=g[i] if g[i]<s else a*s+(1-a)*g[i]; out[i]=s
    return x*out[:,None]
def master(x,target=-14.0,ceil=-2.2,circular=False):
    x=hpf(x,30,2); meter=pyln.Meter(SR)
    for _ in range(4):
        L=meter.integrated_loudness(x); x=x*10**((target-L)/20)
        if tp_db(x)>ceil: x=limiter(x,ceil-0.2,circular=circular)
        else: break
    L=meter.integrated_loudness(x); x=x*10**((target-L)/20)
    return x
def measure(path):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',path,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]); tp=float(re.findall(r'Peak:\s+(-?[\d.inf]+) dBFS',o)[-1]); return I,tp
def save(x,name,outdir):
    wav=f'{W}/{name}.wav'; sf.write(wav,x,SR,subtype='PCM_24')
    m4a=f'{outdir}/{name}.m4a'
    subprocess.run(['ffmpeg','-y','-v','error','-i',wav,'-c:a','aac','-b:a','192k','-ar','48000',m4a],check=True)
    return wav,m4a
def spectro(x,path,title):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    m=x.mean(1); fig,ax=plt.subplots(2,1,figsize=(10,5),sharex=True)
    t=np.arange(len(m))/SR; ax[0].plot(t[::40],m[::40],lw=0.4); ax[0].set_ylim(-1,1); ax[0].set_title(title)
    ax[1].specgram(m,NFFT=2048,Fs=SR,noverlap=1024,cmap='magma',vmin=-120); ax[1].set_ylim(0,12000)
    fig.savefig(path,dpi=70); plt.close(fig)
def stats(x):
    m=x.mean(1); fr=int(0.1*SR); rms=[np.sqrt((m[i:i+fr]**2).mean()) for i in range(0,len(m)-fr,fr)]
    rdb=20*np.log10(np.array(rms)+1e-9)
    return dict(dur=round(len(x)/SR,3),peak=round(20*np.log10(np.abs(x).max()),2),silent_100ms=int((rdb<-50).sum()),
                clip=int((np.abs(x)>=0.999).sum()),edge_jump=round(float(np.abs(x[0]-x[-1]).max()),4),corrLR=round(float(np.corrcoef(x[:,0],x[:,1])[0,1]),2))
