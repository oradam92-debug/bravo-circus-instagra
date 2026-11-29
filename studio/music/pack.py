# Sound package builder for reels 01/03 - Michal. usage: python3 -I pack.py
import numpy as np, soundfile as sf, subprocess, json, re, os
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
SR=48000; P=0.4445; rng=np.random.default_rng(2026)
ST='/home/claude/bravo-circus-instagra/studio/music'
A15='/tmp/ed/audio15.m4a'
def ff(*a): subprocess.run(['ffmpeg','-y','-v','error',*a],check=True)
def lufs(path):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',path,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]); tp=float(re.findall(r'Peak:\s+(-?[\d.inf]+) dBFS',o)[-1]); return I,tp
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hpf(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def pink(n):
    w=rng.standard_normal(n); X=np.fft.rfft(w); f=np.arange(len(X)); f[0]=1; return np.fft.irfft(X/np.sqrt(f),n)
def norm(x): return x/(np.abs(x).max()+1e-12)
# hall IR (RT60 2.0s, predelay 25ms, decorrelated stereo)
L=int(2.6*SR); tt=np.arange(L)/SR; IR=np.zeros((L,2))
for c in range(2):
    n=rng.standard_normal(L)*np.exp(-6.91*tt/2.0); n=sosfiltfilt(butter(2,[180,6000],'band',fs=SR,output='sos'),n); n[:int(0.025*SR)]=0
    IR[:,c]=n/np.sqrt((n**2).sum())
def hall(m,wet=0.35,width=0.0):
    m=np.asarray(m,float)
    dry=np.stack([m,m],1) if m.ndim==1 else m
    w=np.stack([fftconvolve(dry[:,c],IR[:,c]) for c in range(2)],1)
    w*=np.sqrt((dry**2).mean()/((w**2).mean()+1e-12))
    out=np.zeros_like(w); out[:len(dry)]+=(1-wet)*dry; out+=wet*w; return out
# ---- SFX synthesis (no human voice) ----
def whoosh(pre=0.5,post=0.25):
    n=int((pre+post)*SR); t=np.arange(n)/SR; x=pink(n)
    lo=bp(x,250,1500); hi=bp(x,1500,7000)
    k=np.clip(t/pre,0,1); env=np.where(t<pre,(t/pre)**2.2,np.exp(-(t-pre)/0.07))
    y=(lo*(1-k)+hi*k*1.3)*env
    s=np.stack([y*(0.6+0.4*np.cos(np.pi*k)), y*(0.6+0.4*np.sin(np.pi*k/2+0.2))],1)  # pan L->R
    return hall(s,0.3), pre
def hit(dur=0.9):
    n=int(dur*SR); t=np.arange(n)/SR
    f=45+50*np.exp(-t/0.08); ph=2*np.pi*np.cumsum(f)/SR; sub=np.sin(ph)*np.exp(-t/0.28)
    cl=lp(rng.standard_normal(n),2500)*np.exp(-t/0.012)*0.5
    return hall(hpf(sub+cl,38),0.25), 0.0
def subhit(dur=0.8):
    n=int(dur*SR); t=np.arange(n)/SR; f=42+35*np.exp(-t/0.06)
    return hall(hpf(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.25),35),0.2), 0.0
def bell(freq,dur=1.6,amp=1.0):
    n=int(dur*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for r,a,d in [(1,1,0.9),(2.0,0.5,0.6),(2.76,0.35,0.4),(5.4,0.2,0.2)]:
        y+=a*np.sin(2*np.pi*freq*r*t)*np.exp(-t/d)
    y*=np.minimum(1,t/0.002); return y*amp
NOTES=[880.0,1318.5,1760.0,2637.0,3520.0]   # A5 E6 A6 E7 A7 - key of the music (A/E)
def sparkle(dur=0.6,start_density=6,end_density=40,pre_noise=True):
    n=int((dur+1.6)*SR); y=np.zeros(n); t0=0
    while t0<dur:
        dens=start_density+(end_density-start_density)*(t0/dur)
        f=NOTES[rng.integers(1,5)]; b=bell(f,1.0,0.15+0.25*t0/dur); i=int(t0*SR); y[i:i+len(b)]+=b[:n-i]
        t0+=rng.exponential(1/dens)
    if pre_noise:
        m=int(dur*SR); tt=np.arange(m)/SR; y[:m]+=hpf(rng.standard_normal(m),6000)*0.08*(tt/dur)**2
    s=np.stack([y,np.roll(y,int(0.004*SR))],1)
    return hall(s,0.4), dur
def puff():
    n=int(0.6*SR); t=np.arange(n)/SR; x=lp(pink(n),1100)*np.minimum(1,t/0.015)*np.exp(-t/0.16)
    sp,_=sparkle(0.35,30,10,False)
    y=np.zeros((len(sp)+n,2)); y[:n]+=hall(x,0.25)[:n]*1.0; y[int(0.04*SR):int(0.04*SR)+len(sp)]+=sp*0.55
    return y, 0.0
def room(total):
    n=int(total*SR); s=np.stack([hpf(lp(pink(n),450),45), hpf(lp(pink(n),450),45)],1)
    return s
def place(buf,clip,t,gain_db,anchor=0.0):
    i=int(round((t-anchor)*SR)); clip=clip*10**(gain_db/20)
    a=max(0,i); b=min(len(buf),i+len(clip))
    if b>a: buf[a:b]+=clip[a-i:b-i]
def rms_db(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-12)
def load_applause(name):
    x,sr=sf.read(f'{ST}/applause/cuts/{name}.wav')
    ff('-i',f'{ST}/applause/cuts/{name}.wav','-af','aresample=48000:resampler=soxr','-c:a','pcm_f32le','/tmp/michaltest/_ap.wav')
    y,_=sf.read('/tmp/michaltest/_ap.wav'); return y
def build(reel,length,vm_filter,events,applause,notes):
    d=f'{ST}/{reel}'; os.makedirs(d,exist_ok=True)
    ff('-i',A15,'-filter_complex',vm_filter+',aresample=48000:resampler=soxr','-c:a','pcm_f32le',f'/tmp/michaltest/vm{reel}.wav')
    vm,_=sf.read(f'/tmp/michaltest/vm{reel}.wav'); N=len(vm)
    sfx=np.zeros((N,2)); ap=np.zeros((N,2)); vref=rms_db(vm)
    for kind,t,g in events:
        clip,anc={'whoosh':whoosh,'hit':hit,'subhit':subhit,'sparkle':sparkle,'puff':puff}[kind]()
        clip=norm(clip)*10**((vref+6)/20)      # peak ~ voice rms +6 dB before relative gain
        place(sfx,clip,t,g,anc)
    for name,t,g,fi in applause:
        c=load_applause(name); c=c/ (10**(rms_db(c)/20)) * 10**(vref/20)
        tmpb=np.zeros((N,2)); place(tmpb,c,t,g)
        if fi:  # fade from fi to end so the applause stays under the music ending
            a=int(fi*SR); e=np.ones(N); e[a:]=np.linspace(1,0.25,N-a)**2; tmpb*=e[:,None]
        ap+=tmpb
    rm=room(N/SR); rm=rm/10**(rms_db(rm)/20)*10**((vref-34)/20)
    # end fade shared with voice_music
    fo=int(0.4*SR); env=np.ones(N); env[-fo:]=np.linspace(1,0,fo)
    sfx*=env[:,None]; ap*=env[:,None]; rm*=env[:,None]
    fi=int(0.06*SR); rm[:fi]*=np.linspace(0,1,fi)[:,None]
    mix=vm+sfx+ap+rm; tmp='/tmp/michaltest/_mix.wav'; sf.write(tmp,mix.astype(np.float32),SR,subtype='FLOAT')
    I,_=lufs(tmp); g=10**((-14.0-I)/20)
    stems={'voice_music':vm,'sfx':sfx,'applause':ap,'room':rm}
    for k,v in stems.items(): sf.write(f'{d}/{reel}_{k}.wav',(v*g).astype(np.float32),SR,subtype='FLOAT')
    sf.write(tmp,(mix*g).astype(np.float32),SR,subtype='FLOAT')
    ff('-i',tmp,'-af','aresample=192000,alimiter=limit=0.84:attack=1:release=50:level=disabled,aresample=48000:resampler=soxr','-c:a','pcm_s24le',f'{d}/{reel}_mix_ref.wav')
    I2,tp=lufs(f'{d}/{reel}_mix_ref.wav')
    rel={k:round(rms_db(v)-rms_db(vm),1) for k,v in stems.items() if k!='voice_music'}
    info={'reel':reel,'length_s':round(N/SR,3),'gain_applied_db':round(20*np.log10(g),2),'mix_ref':{'I_LUFS':I2,'TP_dBTP':tp},
          'stem_rms_vs_voice_music_db':rel,'events':[{'type':k,'t':t,'gain_db':gg} for k,t,gg in events],
          'applause':[{'cut':a,'t':t,'gain_db':gg} for a,t,gg,_ in applause],'notes':notes,
          'how_to_mix':'sum 4 stems at 0 dB from t=0 (amix=inputs=4:normalize=0), then aresample=192000,alimiter=limit=0.84:attack=1:release=50:level=disabled,aresample=48000 - level=disabled is REQUIRED (alimiter auto-gains by default); or simply use mix_ref.wav'}
    json.dump(info,open(f'{d}/{reel}_cues.json','w'),ensure_ascii=False,indent=1); print(json.dumps(info,ensure_ascii=False))
X='acrossfade=d=0.14:c1=tri:c2=tri'
# ---- 03 : A+B continuous 0.70-8.01 + D 11.87-15.00 (10.30) ; beat phase 0.19
build('03',10.30,f"[0]atrim=0.70:8.01,asetpts=N/SR/TB,afade=t=in:d=0.08[a];[0]atrim=11.87:15.0,asetpts=N/SR/TB[d];[a][d]{X},alimiter=limit=0.89",
  [('whoosh',0.55,0),      # POV launch: rises from frame 0, peak 0.55 (beat 0.19+0.8)
   ('whoosh',2.86,-6),      # whip 1->2, peak on cut 2.86 (beat)
   ('hit',2.86,-9),         # hit 1: shot 2 lands
   ('subhit',5.97,-10),     # hit 2: landing on "עולה" - sub only (<100Hz), does not mask the word
   ('puff',7.30,-7),        # sugar puff on beat 7.30, before "כרטיסים" 7.72
   ('hit',8.19,-8),         # hit 3: logo (beat 8.19)
   ('sparkle',8.19,-14)],   # logo glow shimmer (A/E)
  [('applause_tail_logo_3.8s',8.10,-19,9.4)],
  ['ducking before the 6.86 cut is not possible on the combined narrator+music track; the natural dip before D (7.17) does that job',
   'applause only under the logo; no applause on the landing (it falls inside the narrator sentence)'])
# ---- 01 : B 3.45-8.01 + D 11.87-15.00 (7.55) ; beat phase 0.114
build('01',7.55,f"[0]atrim=3.45:8.01,asetpts=N/SR/TB,afade=t=in:d=0.06[b];[0]atrim=11.87:15.0,asetpts=N/SR/TB[d];[b][d]{X},alimiter=limit=0.89",
  [('sparkle',0.40,-9),     # ignition swell from frame 0 to 0.40 (tuned A/E)
   ('whoosh',2.34,-7),      # feather flies to the lens, peak on zoom-through 2.34 (beat)
   ('hit',4.56,-8),         # light-leak hit 4.56 (beat)
   ('sparkle',5.00,-15)],   # small bell on logo 5.00 (beat)
  [('applause_tail_logo_3.8s',4.95,-19,6.6)],
  ['no riser: sound starts at frame 0 with the sparkle swell','hit + bell at 4.56 = the "צלצול" of the script (bell partials inside the hit tail via sparkle at 5.00)'])
# ---- 01-ad (Daniel v4-ad): hard cut 1->2 moved to 1.4475 (beat 0.114+3P); leak 4.49-4.61, logo 5.00 unchanged
build('01-ad',7.55,f"[0]atrim=3.45:8.01,asetpts=N/SR/TB,afade=t=in:d=0.06[b];[0]atrim=11.87:15.0,asetpts=N/SR/TB[d];[b][d]{X},alimiter=limit=0.89",
  [('sparkle',0.40,-9),     # wand flares at frame 0, feather 0.2-0.4
   ('whoosh',1.4475,-7),    # feather -> hard cut to the curtains, peak exactly on the cut
   ('hit',4.56,-8),         # light-leak peak 4.55 (beat)
   ('sparkle',5.00,-15)],   # bell on logo
  [('applause_tail_logo_3.8s',4.95,-19,6.6)],
  ['v4-ad: cut 1->2 is a hard cut at 1.4475 (was zoom-through 2.34)'])
