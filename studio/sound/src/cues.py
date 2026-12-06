import sys; sys.path.insert(0,'/tmp/sound'); from lib import *
import json
OUT='/tmp/sound/cues'; RES={}
N=pm.note_name_to_number
def fin(x,name,title,circular,**meta):
    x=master(x,circular=circular)
    wav,m4a=save(x,name,OUT); spectro(x,f'{W}/{name}.png',title)
    s=stats(x); s['wav']=measure(wav); s['m4a']=measure(m4a); s.update(meta); RES[name]=s; print(name,s,flush=True)
def drum(i,n,t,v=90): add(i,n,t,0.1,v)

def c01():
    # Maoz Tzur (traditional, public domain) - festive circus oom-pah, D major, 4/4, 132 BPM
    bpm=132; B=60/bpm; BAR=4*B
    l1=[('D5',1),('A4',1),('D5',1),('G5',1),('E5',1),('D5',1),('A4',2)]
    l2=[('B4',1),('E5',1),('G5',1),('F#5',1),('E5',1),('D5',1),('D5',2)]
    ch=[['D','G'],['A','D'],['Em','A'],['A','D']]
    CH={'D':('D3',['F#4','A4','D5']),'G':('G2',['G4','B4','D5']),'A':('A2',['E4','G4','C#5']),'Em':('E3',['E4','G4','B4'])}
    m=pm.PrettyMIDI(initial_tempo=bpm)
    glock=inst(9); bells=inst(14); strm=inst(48); pizz=inst(45); tuba=inst(58); brass=inst(61); dr=inst(0,True)
    intro=2*B  # pickup: snare roll + glock run
    for k in range(8): add(glock,['A4','B4','C#5','D5','E5','F#5','G5','A5'][k],k*B/4,B/4,70)
    for k in range(16): drum(dr,38,k*B/8,30+4*k)
    t0=intro
    for rep in range(2):
        t=t0
        for n,d in l1+l2:
            add(glock,n,t,d*B*0.9,95 if rep==0 else 85)
            if rep==0: add(bells,n,t,d*B,55)
            else: add(strm,n,t,d*B*0.95,85); add(strm,N(n)-12,t,d*B*0.95,70); add(brass,N(n)-12,t,d*B*0.8,60)
            t+=d*B
        for b,(c1,c2) in enumerate(ch):
            for h,c in enumerate((c1,c2)):
                bs,tri=CH[c]; tt=t0+b*BAR+h*2*B
                add(tuba,bs,tt,B*0.8,95); 
                for n in tri: add(pizz,N(n)-12,tt+B,B*0.4,70)
                drum(dr,36,tt,85); drum(dr,42 if rep==0 else 46,tt+B,55); drum(dr,81,tt+B,45 if rep else 30)
                if rep==1: drum(dr,38,tt+B,60)
        t0+=4*BAR
    # ta-da ending: D major hit
    for n in ['D3','A3','D4','F#4','A4','D5']: add(brass,n,t0,2.2,78); add(strm,n,t0,2.6,70)
    add(tuba,'D2',t0,1.5,90); add(glock,'D6',t0,1.5,90); add(bells,'D5',t0,3,70)
    drum(dr,49,t0,70); drum(dr,36,t0,85)
    m.instruments=[glock,bells,strm,pizz,tuba,brass,dr]
    x=render(m,gain=0.6); L=t0+3.4; x=fit(x,int(L*SR)); fo=int(0.5*SR); x[-fo:]*=np.linspace(1,0,fo)[:,None]
    sp=shimmer_bed(2.0,['D6','F#6','A6'],dens=10,amp=0.04,seed=3); place(x,sp,t0)
    fin(hall(x,0.12)[:len(x)],'C01-maoz-tzur-festive','C01 Maoz Tzur festive',False,bpm=bpm,hit=round(t0,3))

def c03():
    # playful pizzicato + woodblock, C major, 4/4 at 120 (2-feel), 8 bars = 16 s, loop
    bpm=120; B=0.5; BAR=2.0; L=8*BAR
    m=pm.PrettyMIDI(initial_tempo=bpm); pz=inst(45); bsn=inst(70); pic=inst(72); xy=inst(13); dr=inst(0,True)
    bass=['C3','G2','C3','G2','F2','C3','G2','G2']
    chords=[['E4','G4','C5'],['E4','G4','C5'],['F4','A4','C5'],['E4','G4','C5'],['F4','A4','C5'],['E4','G4','C5'],['D4','F4','B4'],['D4','F4','G4','B4']]
    # melody 8ths ('-' rest) per bar
    mel=['E5 - G5 - E5 D#5 E5 -','C5 - - G4 A4 B4 C5 -','A5 - F5 - A5 G#5 A5 -','G5 - E5 - C5 - - -',
         'F5 E5 F5 A5 - C6 - A5','G5 F#5 G5 E5 - C5 - -','D5 - F5 - B4 - D5 -','G4 A4 B4 C5 D5 E5 F5 G5']
    for k in range(8):
        t0=k*BAR; add(bsn,bass[k],t0,B*0.4,90); add(bsn,bass[k],t0+2*B,B*0.4,80)
        for b in (1,3):
            for n in chords[k]: add(pz,n,t0+b*B,0.2,62)
        for j,n in enumerate(mel[k].split()):
            if n!='-': add(pz,n,t0+j*B/2,0.2,95); add(xy,N(n)+12,t0+j*B/2,0.15,40 if k%2 else 0+1)
        drum(dr,76,t0,85); drum(dr,77,t0+1.5*B,70); drum(dr,76,t0+2*B,80); drum(dr,77,t0+3.5*B,75)
        if k in (3,7): drum(dr,77,t0+3.75*B,70)
    add(pic,'G6',3*BAR+1*B,0.15,60); add(pic,'C7',3*BAR+1.5*B,0.15,60); add(pic,'E6',7*BAR+3.5*B,0.1,45)
    m.instruments=[pz,bsn,pic,xy,dr]
    x=loopfold(render(m,gain=0.7),L)
    fin(x,'C03-playful-pizzicato','C03 playful pizzicato',True,bpm=bpm,loop=True)

def c04():
    # epic build: D minor, strings tremolo + brass + timpani riser -> big hit (D major) at 10.0
    H=10.0; m=pm.PrettyMIDI(initial_tempo=90); tr=inst(44); br=inst(61); hn=inst(60); ch=inst(52); dr=inst(0,True); tp=inst(47)
    prog=[(0,['D3','A3','D4','F4']),(2.5,['Bb2','F3','Bb3','D4']),(5,['G2','D3','G3','Bb3']),(7.5,['A2','E3','A3','C#4'])]
    for i,(t,cs) in enumerate(prog):
        for n in cs: add(tr,n,t,2.5,78+12*i); add(tr,N(n)+12,t,2.5,64+14*i)
        add(hn,cs[1],t,2.5,60+16*i); add(ch,cs[2],t,2.5,55+16*i)
    for k,t in enumerate(np.arange(7.5,H,0.125)): add(br,'A3' if k%2 else 'E3',t,0.11,45+int(30*(t-7.5)/2.5))
    for t in np.arange(0,H,1.25): drum(dr,36,t,80); add(tp,'D2',t,0.5,95)
    for t in np.arange(8.75,H,0.125): drum(dr,38,t,int(35+45*(t-8.75)/1.25))
    hit=['D2','D3','A3','D4','F#4','A4','D5']
    for n in hit: add(br,n,H,3.0,120); add(tr,n,H,4.5,110); add(hn,n,H,3.0,110); add(ch,n,H,3.5,90)
    drum(dr,49,H,127); drum(dr,57,H,120); drum(dr,36,H,127); add(tp,'D2',H,1,127)
    m.instruments=[tr,br,hn,ch,dr,tp]
    x=render(m,gain=0.55); L=H+5.0; x=fit(x,int(L*SR))
    roll=timp_roll(hz('D2'),4.0,0.3); place(x,st(roll),H-4.0)
    n=int(3.0*SR); tt=np.arange(n)/SR; rise=hpf(pink(n),1500)*((tt/3.0)**3)*0.12; place(x,st(rise,0.003),H-3.0)
    place(x,st(kick(1.5,38)*2.5),H); place(x,st(timp_roll(hz('D2'),0.06,3.0)),H)
    fo=int(1.2*SR); x[-fo:]*=np.linspace(1,0,fo)[:,None]
    x=hall(x,0.22)[:len(x)]; t=np.arange(len(x))/SR
    g=np.interp(t,[0,6,9.75,9.93,H-0.005,H],[1.6,1.0,0.32,0.08,0.08,1.0]); x=x*g[:,None]
    fin(x,'C04-epic-build-hit','C04 epic build + hit',False,hit=H)

def c05():
    # tender piano + pad, D major, 4/4 at 72 BPM, 6 bars = 20 s, loop
    bpm=72; B=60/bpm; BAR=4*B; L=6*BAR
    m=pm.PrettyMIDI(initial_tempo=bpm); pn=inst(0); sg=inst(49)
    prog=[('D2',['D3','A3','F#4','A4']),('C#2',['A2','E3','A3','C#4']),('B1',['B2','F#3','B3','D4']),('G1',['G2','D3','B3','D4']),
          ('E2',['E3','B3','D4','G4']),('A1',['A2','E3','G3','C#4'])]
    mel=[[('F#5',2),('E5',1),('D5',1)],[('E5',3),('A4',1)],[('D5',2),('C#5',1),('B4',1)],[('B4',3),('D5',1)],[('E5',2),('G5',1),('F#5',1)],[('E5',3),('C#5',1)]]
    for k,(bs,cs) in enumerate(prog):
        t0=k*BAR; add(pn,bs,t0,BAR,58)
        arp=[cs[0],cs[1],cs[2],cs[3],cs[2],cs[1],cs[2],cs[3]]
        for j,n in enumerate(arp): add(pn,n,t0+j*B/2,B*1.2,42+(6 if j==0 else 0))
        t=t0
        for n,d in mel[k]: add(pn,n,t,d*B,66); t+=d*B
        for n in cs[1:]: add(sg,n,t0,BAR,30)
    cc(pn,64,127,0)
    for k in range(6): cc(pn,64,0,k*BAR-0.02 if k else 0); cc(pn,64,127,k*BAR+0.02)
    m.instruments=[pn,sg]
    x=loopfold(render(m,gain=0.7),L)
    p=np.zeros((int(L*SR)+SR*2,2))
    for k,(bs,cs) in enumerate(prog): place(p,pad([hz(n) for n in cs[1:]],BAR+1.0,0.25,cut=1400,a=1.2,r=1.0),k*BAR)
    x=x+loopfold(p,L)*0.8
    x=loopfold(hall(x,0.25),L)
    fin(x,'C05-tender-piano','C05 tender piano + pad',True,bpm=bpm,loop=True)

def c06():
    # upbeat groove 120 BPM, D, 8 bars = 16 s, loop; synth drums + GM bass + brass stabs
    bpm=120; B=0.5; BAR=2.0; L=8*BAR
    m=pm.PrettyMIDI(initial_tempo=bpm); bs=inst(36); stab=inst(61); org=inst(17); gl=inst(9)
    roots=['D2','D2','B1','B1','G1','G1','A1','A1']; ch={'D2':['F#4','A4','D5'],'B1':['F#4','B4','D5'],'G1':['G4','B4','D5'],'A1':['E4','A4','C#5']}
    for k,r in enumerate(roots):
        t0=k*BAR
        for j,o in enumerate([0,0,12,0,0,12,0,7]): add(bs,N(r)+o,t0+j*B/2,B*0.4,100 if j%2==0 else 80)
        for j in (1,3):
            for n in ch[r]: add(stab,n,t0+j*B+B/2,0.18,95)
        for n in ch[r]: add(org,n,t0,BAR*0.95,30)
        if k%2==1: [add(gl,n,t0+2*B+i*B/2,0.2,70) for i,n in enumerate(['A5','B5','D6','F#6'])]
    m.instruments=[bs,stab,org,gl]
    x=render(m,gain=0.55,reverb=False)
    drums=np.zeros((len(x)+SR,2))
    for k in range(8):
        for j in range(4):
            t=k*BAR+j*B; place(drums,st(kick()),t,0.55)
            if j in (1,3): place(drums,st(clap(),0.004),t,0.4)
        for j in range(8): place(drums,np.stack([hat(),hat()*0.6],1) if j%2 else np.stack([hat()*0.5,hat()],1),k*BAR+j*B/2,0.12 if j%2 else 0.08)
        if k%4==3: place(drums,st(hat(open_=True)),k*BAR+3.5*B,0.15)
    x=loopfold(x+fit(drums,len(x)),L)
    x=loopfold(hall(x,0.08),L)
    fin(x,'C06-upbeat-groove-120','C06 upbeat groove 120',True,bpm=bpm,loop=True)

def ks(f,dur,bright=0.5,amp=1.0,seed=0):
    r=np.random.default_rng(seed); n=int(dur*SR); P=int(SR/f); buf=r.uniform(-1,1,P)
    buf=lp(buf,2000+6000*bright,1) if P>20 else buf
    y=np.zeros(n); d=0.996
    for i in range(n):
        y[i]=buf[i%P]; buf[i%P]=d*0.5*(buf[i%P]+buf[(i+1)%P])
    body=bp(y,90,4000,1)+0.3*bp(y,250,450,2)
    return body*amp*np.minimum(1,np.arange(n)/(0.001*SR))
def dum(amp=1.0):
    n=int(0.5*SR); t=np.arange(n)/SR; f=88+40*np.exp(-t/0.02)
    return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.22)+lp(rng.standard_normal(n),1200)*np.exp(-t/0.008)*0.3)*amp
def tek(amp=1.0):
    n=int(0.12*SR); t=np.arange(n)/SR
    return (bp(rng.standard_normal(n),2000,7000)*np.exp(-t/0.015)+0.4*np.sin(2*np.pi*620*t)*np.exp(-t/0.03))*amp
def c07():
    # D Hijaz, maqsum at 100 BPM, 8 bars 4/4 = 19.2 s, loop. darbuka + riq (synth), oud-like pluck (Karplus-Strong), soft flute
    bpm=100; B=0.6; BAR=4*B; L=8*BAR; n=int((L+3)*SR); x=np.zeros((n,2))
    # maqsum: D T - T D - T - (8ths)
    pat=['D','T','-','T','D','-','T','-']
    for k in range(8):
        for j,p in enumerate(pat):
            t=k*BAR+j*B/2
            if p=='D': place(x,st(dum()),t,0.5)
            if p=='T': place(x,st(tek(),0.002),t,0.45)
            if p=='-' and k%2: place(x,st(tek(),0.002),t,0.15)
            place(x,np.stack([hat()*0.4,hat()],1),t+B/4,0.05)  # riq jingles
    sc={'D3':146.83,'Eb3':155.56,'F#3':185.0,'G3':196.0,'A3':220.0,'Bb3':233.08,'C4':261.63,'D4':293.66,'Eb4':311.13,'F#4':369.99,'G4':392.0,'A4':440.0}
    phr=[['D4','-','Eb4','F#4','G4','-','F#4','Eb4'],['D4','-','-','C4','D4','Eb4','D4','-'],['A3','Bb3','C4','D4','Eb4','-','D4','C4'],['Bb3','A3','-','G3','A3','-','-','-'],
         ['G4','-','F#4','Eb4','F#4','G4','A4','-'],['G4','F#4','Eb4','D4','Eb4','-','D4','-'],['C4','D4','Eb4','D4','C4','Bb3','A3','-'],['Bb3','A3','G3','F#3','A3','-','D3','-']]
    s=0
    for k,ph in enumerate(phr):
        for j,nm in enumerate(ph):
            if nm=='-': continue
            s+=1; y=ks(sc[nm],1.2,0.55,0.55,seed=s); p=0.35+0.3*((j%3)/2); place(x,np.stack([y*(1-p),y*p],1)*2.4,k*BAR+j*B/2)
            if j in (0,4): y2=ks(sc[nm]/2,1.0,0.3,0.25,seed=s+99); place(x,st(y2),k*BAR+j*B/2)
    # drone D2+A2 soft
    t=np.arange(n)/SR; dr=0.03*(np.sin(2*np.pi*73.42*t)+0.5*np.sin(2*np.pi*110*t)+0.25*np.sin(2*np.pi*146.83*t))
    x+=st(dr)
    m=pm.PrettyMIDI(initial_tempo=bpm); fl=inst(75)
    for k,(nm,tt) in enumerate([('A4',4*BAR),('G4',5*BAR),('F#4',6*BAR),('D4',7*BAR)]): add(fl,nm,tt,BAR*0.95,48)
    m.instruments=[fl]; x=x+fit(render(m,gain=0.5),n)*0.7
    x=loopfold(hall(x,0.2),L)
    fin(x,'C07-mizrahi-hijaz-darbuka','C07 Middle-Eastern darbuka + oud-like pluck',True,bpm=bpm,loop=True)

def c08():
    # shimmer ambient bed: Dmaj9 <-> Gmaj7#11, 16 s loop, no beat
    L=16.0; n=int((L+4)*SR); x=np.zeros((n,2))
    place(x,pad([hz(f) for f in ['D3','A3','E4','F#4','C#5']],8.8,0.3,cut=1800,a=2.0,r=2.0),0)
    place(x,pad([hz(f) for f in ['G2','D3','B3','F#4','C#5']],8.8,0.3,cut=1800,a=2.0,r=2.0),8.0)
    x+=fit(shimmer_bed(L+1,['D5','E5','F#5','A5','C#6'],dens=4,amp=0.07,seed=11),n)
    nn=int((L+4)*SR); tt=np.arange(nn)/SR; air=hpf(pink(nn),5000)*0.012*(1+0.5*np.sin(2*np.pi*tt/L))
    x+=st(air,0.011)
    x=loopfold(hall(x,0.45,make_ir(3.5)),L)
    fin(x,'C08-shimmer-ambient','C08 shimmer ambient bed',True,loop=True)

for f in sys.argv[1:]: globals()[f]()
old=json.load(open(f'{W}/res.json')) if os.path.exists(f'{W}/res.json') else {}
old.update({k:{kk:(vv if not isinstance(vv,(np.floating,)) else float(vv)) for kk,vv in v.items()} for k,v in RES.items()}); json.dump(old,open(f'{W}/res.json','w'),ensure_ascii=False,indent=1,default=float)
