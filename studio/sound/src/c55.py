# נדב · 18.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C54 ב-music-log.md)
# C55 "סטומפ של רצפה" – ל-tt-floor-recap. ג'אז ניו-אורלינס, סי במול, 166.7 BPM (פעימה = 9 פריימים). הרצפה היא התוף: רקיעות רגליים על עץ.
# 0 להקה (Bb) · 1.32 נחיתה · 1.44 כמעט ריק: טיקים + שריקה נופלת · 2.80 נחיתה · 2.88 להקה מלאה (Eb) + שפלאש 3.24
# 4.32 ברייק (F7) · 5.04 הלהקה נעצרת ל"חיבוק" – אקורד רך · 5.76 סטרייד רגוע על השאלה, נגמר על F7 כדי לחזור להתחלה
import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=7.92; B=0.36; n=int(D*SR); y=np.zeros((n+3*SR,2))
def stomp(g,t):                                     # רגל על רצפת עץ
    L=int(.3*SR); tt=np.arange(L)/SR
    w=np.sin(2*np.pi*np.cumsum(70+80*np.exp(-tt/.02))/SR)*np.exp(-tt/.09)+bp(rng.standard_normal(L),180,1400)*np.exp(-tt/.018)*.8
    place(y,st(w*g,.004),t)
def thud(t,g=1.0):
    place(y,st(kick(.5,42)*g),t); stomp(g*.8,t)
m=pm.PrettyMIDI(initial_tempo=60/B)
tub=inst(58); pno=inst(3); ban=inst(105); cla=inst(71); tbn=inst(57); dr=inst(0,True); cel=inst(8); strg=inst(48)
def bar(t,root,ch,v=90,nb=4):
    for k in range(nb):
        x=t+k*B
        if k%2==0: add(tub,root-(5 if k%4==2 else 0),x,B*.8,v+12); stomp(.55,x)
        else:
            for p in ch: add(pno,p,x,.12,v-6); add(ban,p+12,x,.1,v-14)
            add(dr,39,x,.1,v-8)
        add(dr,42,x+B*.64,.05,v-30)
def mel(i,t,ns,v=100):
    for b,p,d in ns: add(i,p,t+b*B,d*B*.92,v)
S=.64                                               # סווינג
bar(0,46,[62,65,68]); mel(cla,0,[(0,'D5',S),(S,'F5',1-S),(1,'G5',S),(1+S,'G#5',1-S),(2,'A5',S),(2+S,'A#5',1-S),(3,'D6',.6)]); mel(tbn,0,[(0,'A#3',1.5),(2,'G#3',1)],78)
thud(1.32)
for k in range(4): add(dr,76,1.44+k*B,.05,66); add(dr,77,1.44+k*B+B/2,.05,44)
add(cel,'D6',1.44+B,.3,70); add(cel,'A5',1.44+2*B,.3,58)
L=int(.62*SR); tt=np.arange(L)/SR; f=1500*np.exp(-tt/.62*1.5); place(y,st(np.sin(2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*7*tt)))/SR)*.10*np.minimum(1,np.minimum(tt/.04,(.62-tt)/.04))),2.18)
thud(2.80)
bar(2.88,51,[67,70,73],98); mel(cla,2.88,[(0,'A#5',S),(S,'C6',1-S),(1,'C#6',S),(1+S,'D6',1-S),(2,'D#6',1.2),(3.3,'A#5',.6)],106); mel(tbn,2.88,[(0,'D#3',1),(1,'G3',1),(2,'A#3',1.6)],92)
L=int(.7*SR); tt=np.arange(L)/SR; place(y,st(bp(rng.standard_normal(L),900,9000)*np.minimum(1,tt/.03)*np.exp(-tt/.16)*.30,.008),3.24)
bar(4.32,53,[63,66+3,72],92,2); mel(cla,4.32,[(0,'C6',S),(S,'A5',1-S),(1,'F5',.8)],100)
for k,p in enumerate(('A#4','D5','F5','A5')): add(cel,p,5.04+k*.06,.9,88)
for p in ('A#2','F3','D4','A4'): add(strg,p,5.04,.66,74)
def soft(t,root,ch):
    add(tub,root,t,B*.8,82); stomp(.32,t)
    for p in ch: add(pno,p,t+B,.16,74)
    add(dr,42,t+B,.05,60); add(dr,42,t+B+B*S,.05,44)
soft(5.76,46,[62,65,69]); soft(6.48,43,[62,65,71]); soft(7.20,41,[63,69,72])
mel(cla,5.76,[(0,'F5',1.5),(1.64,'G5',.36),(2,'D5',1.5),(3.64,'C5',.36),(4,'D#5',1),(5,'A4',.64),(5.64,'C5',.36)],84)
m.instruments=[tub,pno,ban,cla,tbn,dr,cel,strg]
x=fit(render(m,gain=.7),n).copy(); x*=.12/(np.sqrt((x**2).mean())+1e-9)
env=np.ones(n)
for a,b,g in ((1.40,2.80,1.9),(5.0,5.74,1.5),(5.74,D,1.35)): env[int(a*SR):int(b*SR)]=g
x*=env[:,None]; place(y,x,0)
y=hall(y[:n],.10)[:n]; fo=np.linspace(1,0,int(.12*SR))[:,None]; y[-len(fo):]*=fo
y=master(y); f=f'{out}/C55-floor-stomp.wav'; sf.write(f,y,SR,subtype='PCM_24'); print('C55',len(y)/SR,measure(f))
for s in np.arange(0,D-.1,.36): q=y[int(s*SR):int((s+.36)*SR)]; print(round(s,2),round(20*np.log10(np.sqrt((q**2).mean())+1e-9),1),end=' | ')
