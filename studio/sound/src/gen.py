# Nadav - procedural composer for re-scoring (styles x keys x seeds). All original.
import sys; sys.path.insert(0,'/tmp/sound')
from lib import *
N_=pm.note_name_to_number
MAJ=[0,2,4,5,7,9,11]; MIN=[0,2,3,5,7,8,10]; FREY=[0,1,4,5,7,8,10]; HIJ=[0,1,4,5,7,8,10]
PROGS={'maj':[[1,5,6,4],[1,4,5,1],[1,6,2,5],[1,3,4,5],[4,5,3,6],[1,4,1,5]],'min':[[1,6,7,1],[1,4,5,1],[1,7,6,5],[1,4,7,3]],'frey':[[1,7,1,4],[1,4,7,1]]}
def chord(key,scale,deg,inv=0):
    r=key+scale[(deg-1)%7]+12*((deg-1)//7); t=r+scale[(deg+1)%7]-scale[(deg-1)%7]+(12 if (deg+1)%7<(deg-1)%7 else 0)
    f=r+scale[(deg+3)%7]-scale[(deg-1)%7]+(12 if (deg+3)%7<(deg-1)%7 else 0)
    return [r,t,f]
STY={ # name: (meter, programs..., feel)
 'calliope':3,'march':2,'musette':3,'klezmer':2,'harp6':3,'marimba':4,'guitar':4,'funk':4,'chip':4,'vibes':4,'strings16':4,'fanfare':4,
 'celesta':3,'choir':4,'piano_pop':4,'synthpop':4,'tango':4,'banjo':2,'steel':4,'musicbox4':4,'pizz':4,'hijaz':4,'shimmer':4,'epic':4,'ballad':4}
def compose(style,key,bpm,dur,phase=0.0,hit=None,seed=1,mode='maj',prog=None,half=False,ending=None,tail_chord=True,intensity=1.0):
    r=np.random.default_rng(seed); beat=60/bpm*(2 if half else 1); meter=STY[style]; bar=beat*meter
    scale={'maj':MAJ,'min':MIN,'frey':FREY}[mode]; P=prog or PROGS[mode][seed%len(PROGS[mode])]
    if hit is not None: phase=hit
    b0=phase-np.ceil(phase/bar+1e-9)*bar   # first downbeat <=0
    end_music=hit if hit is not None else dur+bar
    OFS=-b0
    m=pm.PrettyMIDI(initial_tempo=bpm); I={}
    def add(i,p,s_,d_,v_=80): globals()['add'](i,p,s_+OFS,d_,v_)
    def place(buf,x_,t_,g_=1.0): globals()['place'](buf,x_,t_+OFS,g_)
    def ins(name,prog,drum=False):
        if name not in I: I[name]=inst(prog,drum,name)
        return I[name]
    nb=int(np.ceil((end_music-b0)/bar))
    # melody motif (rhythm in beats, degrees offsets on chord tones)
    rhy_bank={2:[[1,0.5,0.5],[0.5,0.5,1],[1.5,0.5],[0.5,0.5,0.5,0.5]],3:[[2,1],[1,1,1],[1.5,0.5,1],[1,0.5,0.5,1]],4:[[1,1,1,1],[1.5,0.5,2],[0.5,0.5,1,2],[1,0.5,0.5,1,1],[2,1,1]]}
    motifA=[rhy_bank[meter][r.integers(len(rhy_bank[meter]))] for _ in range(2)]
    pitchA=[[int(r.integers(0,3)) for _ in range(6)] for _ in range(2)]
    drums=np.zeros((int((dur+OFS+4)*SR),2))
    for k in range(nb):
        t0=b0+k*bar; deg=P[k%len(P)]; ch=chord(key,scale,deg); prog_pos=(k%8)
        inten=intensity*(0.6+0.4*min(1,(t0+bar)/max(end_music,1e-3))) if style in('epic','strings16','fanfare') else intensity
        v=lambda x:int(np.clip(x*inten,1,127))
        def mel(prog,octv,vel,leg=0.95,name='mel'):
            mi=ins(name,prog); rh=motifA[(k//2)%2 if k%4!=3 else 1]; pc=pitchA[k%2]; t=t0
            for j,d in enumerate(rh):
                p=ch[pc[j%6]]+12*octv
                if k%4==3 and j==len(rh)-1: p=ch[0]+12*octv
                if t>=-OFS: add(mi,p,t,d*beat*leg,v(vel))
                t+=d*beat
        def bass_oompah(prog,vel,oct_=-2):
            bi=ins('bass',prog)
            for j in range(meter):
                if j==0 or (meter==4 and j==2): add(bi,ch[0]+12*oct_ if j==0 else ch[2]+12*(oct_-1),t0+j*beat,beat*0.8,v(vel))
        def chords_offbeat(prog,vel,beats,octv=0,length=0.4):
            ci=ins('chords',prog)
            for j in beats:
                for p in ch: add(ci,p+12*octv,t0+j*beat,beat*length,v(vel))
        def pad(prog,vel,octv=0):
            pi=ins('pad',prog)
            for p in ch: add(pi,p+12*octv,max(t0,-OFS),bar,v(vel))
        def dr(t,kind,g):
            if t<-OFS or t>=end_music: return
            x={'k':st(kick()),'c':st(clap(),0.004),'h':np.stack([hat(),hat()*0.6],1),'o':st(hat(open_=True))}[kind]
            place(drums,x,t,g*inten)
        if style=='calliope':
            bass_oompah(58,95); chords_offbeat(16,60,[1,2]); mel(82,1,90); mel(9,2,55,0.5,'glock')
        elif style=='march':
            bass_oompah(58,100); chords_offbeat(61,70,[1]); mel(72,2,85,0.7); mel(56,1,70,0.8,'tpt')
            ins('dr',0,True); add(I['dr'],38,t0+beat*1.5,0.1,v(55)) if t0>=-OFS else None
            [dr(t0+j*beat,'k',0.35) for j in range(meter)]
        elif style=='musette':
            bass_oompah(32,90); chords_offbeat(21,55,[1,2]); mel(21,1,95)
        elif style=='klezmer':
            bass_oompah(32,95); chords_offbeat(45,70,[0.5,1.5]); mel(71,1,100,0.8); mel(40,1,45,0.9,'vln')
            [dr(t0+j*beat,'k',0.3) for j in range(meter)]
        elif style=='harp6':
            hi=ins('harp',46)
            for j in range(meter*2):
                p=[ch[0],ch[1],ch[2],ch[0]+12,ch[2],ch[1]][j%6]
                if t0+j*beat/2>=-OFS: add(hi,p,t0+j*beat/2,beat*1.5,v(70))
            pad(48,45,-1); mel(73,1,80)
        elif style=='marimba':
            mi=ins('mar',12)
            for j,(o,p) in enumerate([(0,0),(0.75,1),(1.5,2),(2.5,1),(3.0,2)]):
                if t0+o*beat>=-OFS: add(mi,ch[p]+12,t0+o*beat,beat*0.5,v(85))
            bi=ins('bass',33); add(bi,ch[0]-24,max(t0,-OFS),beat*1.5,v(95)); add(bi,ch[0]-24,t0+2.5*beat,beat,v(80))
            mel(13,2,60,0.4,'xyl'); [dr(t0+j*beat/2,'h',0.06) for j in range(8)]; [dr(t0+j*beat,'k',0.3) for j in (0,2)]
        elif style=='guitar':
            gi=ins('gtr',24)
            for j,(o,dn) in enumerate([(0,1),(1,0),(1.5,1),(2.5,0),(3,1),(3.5,0)]):
                for q,p in enumerate(ch+[ch[0]+12]):
                    tt=t0+o*beat+q*0.012*(1 if dn else -1)
                    if tt>=-OFS: add(gi,p,tt,beat*0.9,v(70))
            bi=ins('bass',32); add(bi,ch[0]-24,max(t0,-OFS),beat*1.8,v(85)); add(bi,ch[2]-36,t0+2*beat,beat*1.8,v(75))
            mel(78,2,70,0.9); [dr(t0+j*beat,'c',0.2) for j in (1,3)]
        elif style=='funk':
            ci=ins('clav',7)
            for o in (0,0.75,1.5,2.25,3,3.5):
                for p in ch:
                    if t0+o*beat>=-OFS: add(ci,p,t0+o*beat,beat*0.2,v(80))
            bi=ins('bass',37)
            for o,p in ((0,0),(0.75,0),(1.5,12),(2,0),(2.75,7),(3.5,10)):
                if t0+o*beat>=-OFS: add(bi,ch[0]-24+p,t0+o*beat,beat*0.3,v(100))
            mel(61,1,75,0.4,'brass'); [dr(t0+j*beat,'k',0.45) for j in (0,2)]; [dr(t0+j*beat,'c',0.35) for j in (1,3)]; [dr(t0+j*beat/4,'h',0.05) for j in range(16)]
        elif style=='chip':
            pass
        elif style=='vibes':
            vi=ins('vib',11)
            for o in (0,1.5,2.5):
                for p in ch: 
                    if t0+o*beat>=-OFS: add(vi,p+12,t0+o*beat,beat*0.9,v(60))
            bi=ins('bass',32)
            for j in range(4): add(bi,(ch[[0,1,2,1][j]]-24),t0+j*beat,beat*0.9,v(85)) if t0+j*beat>=-OFS else None
            mel(11,2,75,0.8,'vibmel'); [dr(t0+j*beat+(0.33*beat if j%2 else 0),'h',0.05) for j in range(4)]
        elif style=='strings16':
            si=ins('str',48)
            for j in range(meter*4):
                p=[ch[0],ch[1],ch[2],ch[1]][j%4]+12
                if t0+j*beat/4>=-OFS: add(si,p,t0+j*beat/4,beat/4*0.8,v(70+(j%4==0)*15))
            bi=ins('bass',43); add(bi,ch[0]-24,max(t0,-OFS),bar,v(90)); pad(60,55,0)
            ti=ins('timp',47); add(ti,key-24 if deg==1 else ch[0]-24,max(t0,-OFS),beat,v(90))
        elif style=='fanfare':
            mel(56,1,100,0.75,'tpt'); chords_offbeat(57,80,[0,2.5],-1,0.6); pad(60,60)
            ti=ins('timp',47); [add(ti,key-24,t0+o*beat,beat*0.5,v(85)) for o in (0,0.5,1) if t0+o*beat>=-OFS]
        elif style=='celesta':
            ci=ins('cel',8)
            for j in range(meter):
                for p in (ch if j else [ch[0]-12]): 
                    if t0+j*beat>=-OFS: add(ci,p,t0+j*beat,beat*0.9,v(50 if j else 70))
            mel(8,2,85); pad(49,35,-1)
        elif style=='choir':
            pad(52,70,0); bi=ins('bass',48); add(bi,ch[0]-24,max(t0,-OFS),bar,v(70))
            ti=ins('bells',14)
            if k%2==0 and t0>=-OFS: add(ti,ch[0]+12,t0,bar,v(70))
            mel(73,1,60,1.0,'flute')
        elif style=='piano_pop':
            pi=ins('pno',0)
            for j in range(meter*2):
                for p in ch:
                    if t0+j*beat/2>=-OFS: add(pi,p,t0+j*beat/2,beat*0.45,v(55+(j%2==0)*15))
            bi=ins('bass',33); add(bi,ch[0]-24,max(t0,-OFS),beat*2,v(90)); add(bi,ch[0]-24,t0+2*beat,beat*2,v(85))
            mel(0,1,90,0.9,'pmel'); [dr(t0+j*beat,'k',0.35) for j in (0,2)]; [dr(t0+j*beat,'c',0.3) for j in (1,3)]
        elif style=='synthpop':
            pad(89,60,0); bi=ins('bass',38)
            for j in range(8): add(bi,ch[0]-24,t0+j*beat/2,beat*0.4,v(95)) if t0+j*beat/2>=-OFS else None
            mel(81,1,80,0.8); [dr(t0+j*beat,'k',0.5) for j in range(4)]; [dr(t0+j*beat,'c',0.35) for j in (1,3)]; [dr(t0+j*beat/2+beat/4,'h',0.07) for j in range(8)]
        elif style=='tango':
            ai=ins('acc',23)
            for o,l in ((0,0.7),(1.5,0.4),(2,0.7),(3,0.3)):
                for p in ch:
                    if t0+o*beat>=-OFS: add(ai,p,t0+o*beat,beat*l,v(85))
            bi=ins('bass',45); [add(bi,ch[0]-24,t0+o*beat,beat*0.3,v(100)) for o in (0,1.5,2) if t0+o*beat>=-OFS]
            mel(40,1,80,0.6,'vln')
        elif style=='banjo':
            bj=ins('banjo',105)
            for j in range(meter*4):
                p=[ch[0],ch[2],ch[1]+12,ch[0]+12][j%4]
                if t0+j*beat/4>=-OFS: add(bj,p,t0+j*beat/4,beat/4,v(75))
            bass_oompah(32,90); mel(22,1,70,0.8,'harm')
        elif style=='steel':
            si=ins('steel',114)
            for o in (0,0.75,1.5,2.5,3.25):
                for p in ch[1:]:
                    if t0+o*beat>=-OFS: add(si,p+12,t0+o*beat,beat*0.5,v(75))
            bi=ins('bass',33); add(bi,ch[0]-24,max(t0,-OFS),beat*1.5,v(90)); add(bi,ch[2]-36,t0+2*beat,beat*1.5,v(85))
            mel(114,2,85,0.6,'smel'); ins('dr',0,True); [add(I['dr'],70,t0+j*beat/2,0.05,v(50)) for j in range(8) if t0+j*beat/2>=-OFS]
            [dr(t0+j*beat,'k',0.3) for j in (0,2)]
        elif style=='musicbox4':
            mi=ins('mb',10)
            for j in range(meter*2):
                p=[ch[0],ch[2],ch[1],ch[2]][j%4]+12
                if t0+j*beat/2>=-OFS: add(mi,p,t0+j*beat/2,beat*0.5,v(55))
            mel(10,2,95); pad(89,35,-1)
        elif style=='pizz':
            bass_oompah(70,90); chords_offbeat(45,65,[1,3] if meter==4 else [1]); mel(45,1,95,0.3)
            ins('dr',0,True); [add(I['dr'],76 if j%2==0 else 77,t0+j*beat,0.1,v(80)) for j in range(meter) if t0+j*beat>=-OFS]
        elif style=='ballad':
            pi=ins('pno',0)
            for j in range(meter*2):
                p=[ch[0]-12,ch[2]-12,ch[1],ch[2]][j%4]
                if t0+j*beat/2>=-OFS: add(pi,p,t0+j*beat/2,beat*1.2,v(48))
            mel(0,1,70,1.0,'pmel'); pad(49,40,-1)
        elif style=='epic':
            si=ins('str',44); [add(si,p,max(t0,-OFS),bar,v(80)) for p in ch]; [add(si,p+12,max(t0,-OFS),bar,v(70)) for p in ch]
            hi=ins('horn',60); add(hi,ch[1],max(t0,-OFS),bar,v(70)); ti=ins('timp',47)
            for j in range(meter): add(ti,key-24,t0+j*beat,beat*0.5,v(85)) if t0+j*beat>=-OFS else None
            mel(61,0,80,0.8,'brass')
        elif style=='shimmer':
            pad(89,70,0); pad(52,40,1)
        elif style=='hijaz':
            pass
    if style=='chip' or style=='hijaz' or style=='shimmer':
        pass
    # stinger + tail
    if hit is not None:
        tc=chord(key,scale,1); big=[tc[0]-24,tc[0]-12]+tc+[p+12 for p in tc]
        main={'calliope':82,'march':61,'musette':21,'klezmer':71,'harp6':48,'marimba':12,'guitar':24,'funk':61,'vibes':11,'strings16':48,'fanfare':61,'celesta':8,'choir':52,'piano_pop':0,'synthpop':81,'tango':23,'banjo':105,'steel':114,'musicbox4':10,'pizz':48,'ballad':0,'epic':61,'shimmer':89,'chip':80,'hijaz':104}[style]
        si=ins('sting',main); s2=ins('sting2',48)
        tl=max(0.6,dur-hit)
        for p in big: add(si,p,hit,min(2.5,tl),110); add(s2,p,hit,tl,85)
        ins('dr',0,True); add(I['dr'],49,hit,0.5,110); add(I['dr'],57,hit,0.5,80)
        bl=ins('bells',14); add(bl,tc[0]+12,hit+0.02,tl,70)
        place(drums,st(kick(1.2,40))*1.3,hit,1.0)
    m.instruments=list(I.values())
    x=render(m,gain=0.6) if m.instruments else np.zeros((int((dur+OFS)*SR),2))
    NN=int((dur+OFS)*SR); x=fit(x,NN)+fit(drums,NN); x=x[int(round(OFS*SR)):][:int(dur*SR)]; x=fit(x,int(dur*SR))
    if style=='shimmer' or style=='celesta' or style=='choir':
        sh=shimmer_bed(dur,[key+12+scale[i] for i in (0,2,4,6)],dens=3,amp=0.05,seed=seed); x+=fit(sh,len(x))
    if style=='chip':
        x+=chip(key,scale,P,bar,beat,b0,end_music,dur,r,meter)
    if style=='hijaz':
        x+=hij(key,P,bar,beat,b0,end_music,dur,r)
    x=hall(x,0.18)[:int(dur*SR)]
    if ending=='fade' or hit is None:
        fo=int(min(0.5,dur*0.08)*SR); x[-fo:]*=np.linspace(1,0,fo)[:,None]
    else:
        fo=int(min(0.6,(dur-hit)*0.4)*SR)
        if fo>0: x[-fo:]*=np.linspace(1,0,fo)[:,None]
    fi=int(0.02*SR); x[:fi]*=np.linspace(0,1,fi)[:,None]
    return x
def sq(f,n,duty=0.5):
    t=np.arange(n)/SR; return np.where((t*f)%1<duty,1.0,-1.0)
def chip(key,scale,P,bar,beat,b0,end,dur,r,meter):
    n=int(dur*SR); y=np.zeros(n)
    k=0; t0=b0
    while t0<end:
        ch=chord(key,scale,P[k%len(P)])
        for j in range(meter*4):
            tt=t0+j*beat/4
            if 0<=tt<end:
                p=ch[j%3]+12; m=int(beat/4*SR*0.9); s=sq(hz(p),m,0.25)*0.12*np.exp(-np.arange(m)/SR/0.08); i=int(tt*SR); y[i:i+m]+=s[:max(0,min(m,n-i))]
        for j in range(meter):
            tt=t0+j*beat
            if 0<=tt<end:
                m=int(beat*SR*0.9); p=ch[int(r.integers(3))]+24 if j%2==0 else ch[0]+24; s=sq(hz(p),m,0.5)*0.1*np.minimum(1,np.arange(m)/200); i=int(tt*SR); y[i:i+m]+=s[:max(0,min(m,n-i))]
                bb=sq(hz(ch[0]-12),m,0.5)*0.12*np.exp(-np.arange(m)/SR/0.2); y[i:i+m]+=bb[:max(0,min(m,n-i))]
                nz=rng.standard_normal(int(0.05*SR))*np.exp(-np.arange(int(0.05*SR))/SR/0.01)*(0.15 if j%2 else 0.05); y[i:i+len(nz)]+=nz[:max(0,min(len(nz),n-i))]
        t0+=bar; k+=1
    return st(lp(y,9000))
def hij(key,P,bar,beat,b0,end,dur,r):
    import importlib; y=np.zeros((int(dur*SR),2)); sc=[0,1,4,5,7,8,10]
    t0=b0; k=0
    while t0<end:
        for j,p in enumerate(['D','T','-','T','D','-','T','-']):
            tt=t0+j*beat/2
            if 0<=tt<end:
                if p=='D': place(y,st(dum()),tt,0.5)
                if p=='T': place(y,st(tek(),0.002),tt,0.45)
        for j in range(8):
            tt=t0+j*beat/2
            if 0<=tt<end and r.random()<0.7:
                deg=int(r.integers(0,7)); f=hz(key+12+sc[deg]); s=ks(f,1.0,0.55,0.6,seed=int(r.integers(1e6))); place(y,st(s),tt,1.6)
        t0+=bar; k+=1
    return y
def ks(f,dur,bright=0.5,amp=1.0,seed=0):
    rr=np.random.default_rng(seed); n=int(dur*SR); P=int(SR/f); buf=rr.uniform(-1,1,P); y=np.zeros(n)
    for i in range(n): y[i]=buf[i%P]; buf[i%P]=0.996*0.5*(buf[i%P]+buf[(i+1)%P])
    return bp(y,90,4000,1)*amp
def dum(amp=1.0):
    n=int(0.5*SR); t=np.arange(n)/SR; f=88+40*np.exp(-t/0.02)
    return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.22))*amp
def tek(amp=1.0):
    n=int(0.12*SR); t=np.arange(n)/SR
    return (bp(rng.standard_normal(n),2000,7000)*np.exp(-t/0.015)+0.4*np.sin(2*np.pi*620*t)*np.exp(-t/0.03))*amp
