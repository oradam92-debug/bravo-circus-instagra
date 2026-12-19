# נדב · 19.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C55 ב-music-log.md)
# C56 "מדרגות אינסוף" – ל-tt-whats-inside. תיבת נגינה + פיצ'יקטו ברביעיות 0.32 ש׳. בכל שער הסולם עולה טרצה קטנה:
# C (0) ← Eb (1.60) ← F# (3.52) ← A (5.12) ← שוב C (7.04) – ארבע עליות = אוקטבה, ולכן הלולאה נסגרת. מתחת: צליל שפרד שעולה בלי סוף.
import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=7.04; B=0.32; n=int(D*SR); y=np.zeros((n+3*SR,2))
SEG=[(0.0,5,60,.92),(1.60,6,63,.88),(3.52,5,66,.96),(5.12,6,69,.92)]      # התחלה, רביעיות, טוניקה, אורך הזום
m=pm.PrettyMIDI(initial_tempo=60/B)
box=inst(10); piz=inst(45); bas=inst(32); cel=inst(8); dr=inst(0,True); har=inst(46)
PAT=[0,7,4,12,9,7,14,12,4,7,16,14]
for k,(t,nb,r,z) in enumerate(SEG):
    while r>66: r-=12
    for e in range(nb*2):
        x=t+e*B/2; p=r+12+PAT[e%12]
        add(box,p+12,x,.3,96 if e%2==0 else 76)
        if e%2==0:
            add(piz,r+(0 if e%4==0 else 7),x,.2,92); add(dr,76,x,.05,40)
        else: add(piz,r+12+4,x,.15,62); add(piz,r+12+7,x,.15,58)
        add(dr,42,x,.04,34 if e%2 else 46)
    add(bas,r-24,t,B*1.8,100); add(bas,r-17,t+2*B,B*1.6,84)
    if nb>4: add(bas,r-24,t+4*B,B*.9,90)
    for q,p in enumerate((0,4,7,12,16)): add(cel,r+12+p,t+q*.035,1.1,92)       # נוחתים בעולם חדש
    end=t+nb*B                                                                # נבל עולה לתוך השער הבא
    for q in range(8): add(har,r+[0,4,7,9,12,16,19,21][q]+12,end-.48+q*.06,.4,58+6*q)
m.instruments=[box,piz,bas,cel,dr,har]
x=render(m,gain=.7); x=loopfold(x,D); x*=.12/(np.sqrt((x**2).mean())+1e-9); place(y,x,0)
tt=np.arange(n)/SR; sh=np.zeros(n)                                            # שפרד: אוקטבה אחת לכל הלולאה
for o in range(8):
    pos=(o+tt/D); f=40*2**pos; w=np.exp(-.5*((pos-4)/1.5)**2); ph=2*np.pi*np.cumsum(f)/SR; sh+=w*np.sin(ph)
place(y,st(lp(sh,1800)*.016,.006),0)
for t,nb,r,z in SEG:                                                          # שאיבה אל תוך השער + "פופ" רך בנחיתה
    L=int(z*SR); u=np.arange(L)/L; nz=rng.standard_normal(L); a=bp(nz,300,1200); b=bp(nz,1500,6500)
    w=((1-u)*a+u*b)*u**2.6*np.minimum(1,(1-u)/.03)*.17; place(y,st(w,.009),t+nb*B-z)
    k=kick(.35,52)*.34; place(y,st(k),t)
y=loopfold(y,D); y=master(y); y=y[:n]
f=f'{out}/C56-endless-stairs.wav'; sf.write(f,y,SR,subtype='PCM_24'); print('C56',len(y)/SR,measure(f))
for s in np.arange(0,D-.1,.32): q=y[int(s*SR):int((s+.32)*SR)]; print(round(s,2),round(20*np.log10(np.sqrt((q**2).mean())+1e-9),1),end=' | ')
