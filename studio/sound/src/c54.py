# נדב · 17.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C53 ב-music-log.md)
# C54 "דופק" – ל-tt-my-pulse. הלב הוא התוף: 100 ← 92 ← 140 ← 180 פעימות, וכל פעימה יושבת על הלב שעל המסך.
# 0 פתיחה · 1.20 מקום 3 (Am, 92) · 2.48 מקום 2 (Bm, 140) · 3.32 מקום 1 (C#m, 180) · 4.36 הלב "נעצר" (כינור גבוה + קו שטוח)
# 4.84/5.04 שתי פעימות · 5.24 אנחת רווחה – E מז׳ור רגוע + פעמונים על השאלה
import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=6.96; n=int(D*SR); y=np.zeros((n+3*SR,2))
BEATS=[0,.6,1.2,1.852,2.48,2.909,3.32,3.653,3.987,4.32,4.84,5.04,5.24,5.84,6.44]
for i,b in enumerate(BEATS):                       # לב: לאב-דאב
    g=0.62+0.03*min(i,10); g=0.5 if b>5.2 else g
    place(y,st(kick(0.4,50)*g),b); place(y,st(kick(0.3,62)*g*0.55),b+(0.11 if 3.3<b<5.2 else 0.15))
m=pm.PrettyMIDI(initial_tempo=120)
mar=inst(12); cel=inst(48); tre=inst(44); hi=inst(48); piz=inst(45); gl=inst(9); dr=inst(0,True)
def part(t0,t1,step,key,v,arp):                    # מרימבה רצה בקצב הלב + אקורד כלי קשת קצר על כל פעימה
    k=0; t=t0
    while t<t1-0.02:
        add(mar,key+arp[k%len(arp)],t,step*0.9,v+(14 if k%4==0 else 0)); add(dr,42,t,0.04,40+(v-70)//2)
        if k%4==0:
            for p in (key-24,key-12,key-5,key+3-12): add(cel,p,t,0.22,v+8)
        k+=1; t=t0+k*step
for p in ('A3','E4','A4'): add(tre,p,0,1.18,70)
for k,p in enumerate(('A4','C5','E5','A5')): add(mar,p,0.6+k*0.15,0.14,74+k*6)
part(1.2,2.48,60/92/4,69,78,[0,3,7,3,12,7,3,7])
part(2.48,3.32,60/140/4,71,88,[0,3,7,12,7,3,10,7])
part(3.32,4.34,60/180/4,73,98,[0,3,7,12,15,12,7,3])
for p in ('C#4','G#4','E5'): add(tre,p,3.32,1.02,92)
add(hi,'B6',4.32,0.92,62); add(hi,'G#6',4.32,0.92,50)
for t,ps in ((4.84,('B2','F#3','D#4')),(5.04,('B2','A3','D#4'))):
    for p in ps: add(cel,p,t,0.14,104)
B=0.6                                              # רגוע: E מז׳ור, פיציקטו
for k,c in enumerate((('E2','B3','E4','G#4'),('A2','C#4','E4','A4'),('E2','B3','E4','B4'))):
    t=5.24+k*B; add(piz,c[0],t,0.5,96)
    for p in c[1:]: add(piz,p,t+B/2,0.3,78)
for k,p in enumerate(('E5','G#5','B5','E6')): add(gl,p,5.24+k*0.3,0.8,80)
for p in ('E3','B3','G#4'): add(cel,p,5.24,1.6,52)
m.instruments=[mar,cel,tre,hi,piz,gl,dr]
x=render(m,gain=0.7); x=fit(x,n).copy()
env=np.ones(n); env[int(5.23*SR):]=1.45; x*=env[:,None]; x*=0.11/(np.sqrt((x**2).mean())+1e-9); place(y,x,0)
L=int(0.46*SR); tt=np.arange(L)/SR; place(y,st(np.sin(2*np.pi*988*tt)*0.05*np.minimum(1,np.minimum(tt/.02,(0.46-tt)/.02))),4.36)   # קו שטוח
L=int(0.5*SR); w=bp(rng.standard_normal(L),400,3500)*np.linspace(0,1,L)**2*0.22; place(y,st(w,0.006),3.34)                      # וושש אל ההזנקה
y=y[:n]; y=hall(y,0.12)[:n]; fo=np.linspace(1,0,int(0.25*SR))[:,None]; y[-len(fo):]*=fo
y=master(y); f=f'{out}/C54-pulse.wav'; sf.write(f,y,SR,subtype='PCM_24'); print('C54',len(y)/SR,measure(f))
for s in np.arange(0,D-0.2,0.4): q=y[int(s*SR):int((s+.4)*SR)]; print(round(s,1),round(20*np.log10(np.sqrt((q**2).mean())+1e-9),1),end=' | ')
