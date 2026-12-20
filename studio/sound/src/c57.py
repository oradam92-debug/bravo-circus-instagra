# נדב · 20.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C56 ב-music-log.md)
# C57 "מחט על התקליט" – ל-tt-come-itll-be-fun. גאלופ קרקס ב-A ‏(187.5 BPM) שנעצר בשריטת תקליט על ההקפאה ← קונטרבס וקלרינט "בלשיים" ←
# גלגול לאחור ← יוקללי ושריקה תמימים ("יהיה כיף") ← הגאלופ חוזר, משרוקית החלקה יורדת, בום בנחיתה ← טה-דה ← טרמולו תופים שמוביל שוב לזינוק.
import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=9.60; B=0.32; n=int(D*SR)
FZ,RW,PL,GO,LD,JOY,QU=.72,2.56,3.36,5.04,6.72,6.96,8.08      # הקפאה, אחורה, "בוא", זינוק, נחיתה, שמחה, שאלה
gal=np.zeros((n+3*SR,2)); y=np.zeros((n+3*SR,2))
def galop(t,e,k0=0):                                            # גאלופ: טובה-אקורד, פיקולו וטרומבון
    m=pm.PrettyMIDI(initial_tempo=60/B); tu,tb,pc,tp,dr=inst(58),inst(57),inst(72),inst(56),inst(0,True)
    RUN=[69,73,76,81,80,81,83,85,86,85,83,81,80,78,76,74,73,76,81,85,83,80,76,80]; j=0
    while t+j*B/2<e-.03:
        x=t+j*B/2; c=(57,61,64) if (j//8)%2==0 else (56,59,64); p=RUN[(j+k0)%24]
        if j%2==0: add(tu,(45 if j%4==0 else 40),x,.16,112); add(dr,35,x,.1,100)
        else:
            for q in c: add(tb,q,x,.09,82)
            add(dr,38,x,.08,78)
        add(pc,p+12,x,.13,96); add(tp,p,x,.11,84); add(pc,p+14 if j%3==0 else p+12,x+B/4,.07,70); j+=1
    if k0==0: add(dr,49,t,.6,96)
    m.instruments=[tu,tb,pc,tp,dr]; return render(m,gain=.55)
def cut(x,L,f=.015): x=fit(x,int(L*SR)).copy(); k=int(f*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; return x
lev=lambda x,r: x*r/(np.sqrt((x**2).mean())+1e-9)
g1=lev(cut(galop(0,FZ),FZ),.17); place(y,g1,0)
L=int(.34*SR); u=np.arange(L)/L; nz=rng.standard_normal(L)       # שריטת מחט: הלוך-חזור
f=np.abs(np.sin(2*np.pi*1.5*u))*2600+300; sc=np.sin(2*np.pi*np.cumsum(f)/SR)*.35+bp(nz,900,5200)*np.abs(np.sin(2*np.pi*1.5*u)); place(y,st(sc*(1-u)**.6*.30,.003),FZ-.02)
m=pm.PrettyMIDI(); cb,cl,vb,dr=inst(32),inst(71),inst(11),inst(0,True)         # בלש: קונטרבס הולך, קלרינט נמוך, מברשות
for j,p in enumerate([45,48,50,51,52]): add(cb,p-12 if j<0 else p-5,1.12+j*.28,.26,112)
for j,(p,d) in enumerate([(57,.2),(60,.12),(63,.34),(62,.12),(57,.28)]): add(cl,p,[1.12,1.4,1.60,2.02,2.16][j],d,94)
for j in range(5): add(dr,42,1.26+j*.28,.05,62)
for p in (57,60,63,66): add(vb,p,1.60,.8,66)
m.instruments=[cb,cl,vb,dr]; x=render(m,gain=.8); place(y,lev(cut(x,RW,.03)[int(FZ*SR):],.085),FZ)
L=int((PL-RW)*SR); u=np.arange(L)/L                                # גלגול לאחור: הגאלופ הפוך ומואץ + סרט
src=galop(0,1.7,5)[:int(1.6*SR)][::-1]; idx=np.clip((u**.9*(len(src)-2)).astype(int),0,len(src)-1); place(y,lev(src[idx],.10),RW)
wh=np.sin(2*np.pi*np.cumsum(500+1900*u+160*np.sin(2*np.pi*17*u))/SR)*.05+bp(rng.standard_normal(L),1800,7000)*.05; place(y,st(wh*np.minimum(1,(1-u)/.05),.005),RW)
k=kick(.3,60)*.45; place(y,st(k),PL-.02)                           # "קלאנק" של עצירת הסרט
m=pm.PrettyMIDI(); uk,wi,gl=inst(24),inst(78),inst(9)               # תמימות: יוקללי, שריקה, גלוקנשפיל
for j in range(10):
    c=[(69,73,76),(69,73,76),(66,69,74),(68,71,76),(69,73,76)][j//2]
    for q,p in enumerate(c): add(uk,p,PL+.04+j*.16+q*.008,.14,92 if j%2==0 else 66)
for j,(p,t,d) in enumerate([(88,0,.28),(85,.32,.14),(88,.48,.14),(90,.64,.28),(88,.96,.14),(83,1.12,.14),(85,1.28,.3)]): add(wi,p,PL+.04+t,d,92); add(gl,p+12,PL+.04+t,.2,56)
m.instruments=[uk,wi,gl]; x=render(m,gain=.8); place(y,lev(cut(x,GO,.02)[int(PL*SR):],.10),PL)
g2=lev(cut(galop(0,LD-GO,8),LD-GO),.165); place(y,g2,GO)
place(y,st(kick(.4,70)*.5),GO)
L=int(.78*SR); u=np.arange(L)/L; place(y,st(np.sin(2*np.pi*np.cumsum(1900*np.exp(-1.55*u)+25*np.sin(2*np.pi*7*u*.78))/SR)*.10*np.minimum(1,u/.04)*np.minimum(1,(1-u)/.05),.004),LD-.79)
b=kick(.6,48); place(y,st(b)*.75,LD); place(y,st(lp(rng.standard_normal(int(.3*SR)),700)*np.exp(-np.arange(int(.3*SR))/SR/.06)*.5),LD)
m=pm.PrettyMIDI(); tp,tb,tu,dr,pc=inst(56),inst(57),inst(58),inst(0,True),inst(72)   # טה-דה
for t,d,v in ((JOY,.12,104),(JOY+.16,.12,100),(JOY+.32,.62,118)):
    up=0 if t<JOY+.3 else 5 if False else 0
    for p in (69,73,76,81): add(tp,p if t>JOY+.3 else p-1,t,d,v)
    for p in (57,61,64): add(tb,p if t>JOY+.3 else p-1,t,d,v-10)
    add(tu,33 if t>JOY+.3 else 32,t,d,112); add(dr,35,t,.1,104)
add(dr,49,JOY+.32,1.2,104)
for j,p in enumerate((81,85,88,93)): add(pc,p,JOY+.34+j*.05,.5,80)
m.instruments=[tp,tb,tu,dr,pc]; x=render(m,gain=.6); place(y,lev(cut(x,JOY+1.5,.4)[int(JOY*SR):],.10),JOY)
m=pm.PrettyMIDI(); dr,cl,cb=inst(0,True),inst(71),inst(45)           # טרמולו סנר גדל + פיציקטו על השאלה, נפתר בזינוק הראשון
t=QU
while t<D-.02: add(dr,38,t,.05,34+int(62*((t-QU)/(D-QU))**1.4)); t+=.04
for j,p in enumerate((64,68,71,74,76,80,83,86,88)): add(cb,p-12,QU+.04+j*.16,.12,88+3*j)
for p,t,d in ((68,QU+.04,.28),(71,QU+.36,.28),(74,QU+.68,.7)): add(cl,p,t,d,80)
m.instruments=[dr,cl,cb]; x=render(m,gain=.8); place(y,lev(cut(x,D,.01)[int(QU*SR):],.11),QU)
y=y[:n]; y=master(y); f=f'{out}/C57-record-scratch.wav'; sf.write(f,y,SR,subtype='PCM_24'); print('C57',len(y)/SR,measure(f))
for a,b,c in ((0,FZ,'A'),(FZ,RW,'B'),(RW,PL,'C'),(PL,GO,'D'),(GO,LD,'E'),(LD,QU,'F'),(QU,D,'G')): q=y[int(a*SR):int(b*SR)]; print(c,round(20*np.log10(np.sqrt((q**2).mean())+1e-9),1),end=' | ')
