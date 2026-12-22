# נדב · 22.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C58 ב-music-log.md)
# C59 "סולם של שעשועון" – ל-tt-word-ladder. סווינג של שעשועון טלוויזיה (קסילופון, קונטרבס מהלך, מברשות, 150 BPM).
# כל שלב בסולם = הכול עולה טון שלם (B♭ ← C ← D) עם גליסנדו קסילופון כלפי מעלה ←
# "חבל" = שפריץ מים + טרומבון עצוב "וואה-וואה-וואה-וואאאה" יורד ← השאלה: ואמפ "חושבים…" שקט ורץ קסילופון שעולה אל הפתיחה (לולאה).
import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=7.60; B=0.4; n=int(D*SR)
R1,R2,SPL,R3,Q=0.0,1.60,2.80,3.20,5.00                 # שלב 1 גבר, שלב 2 חבר, השפריץ, שלב 3 חבל, השאלה
y=np.zeros((n+3*SR,2))
lev=lambda x,r: x*r/(np.sqrt((x**2).mean())+1e-9)
def cut(x,L,f=.02): x=fit(x,int(L*SR)).copy(); k=int(f*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; return x
def swing(root,t1,amp=1.0,think=False):
    m=pm.PrettyMIDI(initial_tempo=150); xy,bs,dr,pn=inst(13),inst(32),inst(0,True),inst(0)
    walk=[0,4,7,9,12,9,7,4] if not think else [0,7,0,7,0,7,0,7]
    for k in range(int(t1/B)+1):
        t=k*B
        if t>t1-.02: break
        add(bs,root-12+walk[k%8],t,B*.9,100 if not think else 70)
        add(dr,42,t,.05,60); add(dr,42,t+B*.66,.05,48)               # היי-האט בסווינג
        if k%2==1: add(dr,40 if not think else 37,t,.08,70 if not think else 50)   # מברשת / רים
        if not think and k%2==0:
            for p in (root+12,root+16,root+19): add(pn,p,t+B*.66,.12,58)
    mel=[(0,7),(.66,9),(1,12),(2,9),(2.66,7),(3,4)] if not think else [(0,12),(1,14),(2,12),(3,7)]
    for o,s in mel:
        if o*B<t1-.05: add(xy,root+12+s,o*B,.2,96 if not think else 66)
    m.instruments=[xy,bs,dr,pn]; return render(m,gain=.6*amp)
def gliss(root,t,y):                                          # גליסנדו קסילופון עולה – "עוד שלב"
    m=pm.PrettyMIDI(); xy=inst(13)
    for j,s in enumerate((0,2,4,5,7,9,11,12,14,16)): add(xy,root+12+s,.028*j,.18,82+3*j)
    m.instruments=[xy]; g=render(m,gain=.55); place(y,lev(cut(g,.7,.1),.13),max(0,t-.24))
# שלב 1 (B♭) ושלב 2 (C) – אותו ריף, טון שלם למעלה
place(y,lev(cut(swing(58,R2-R1+.05),R2-R1),.15),R1)
gliss(58,R1+.24,y)
place(y,lev(cut(swing(60,SPL-R2+.05),SPL-R2-.02,.04),.16),R2)
gliss(60,R2,y)
# שאיבה לפני השפריץ, השפריץ עצמו (רעש מים)
L=int(.32*SR); u=np.arange(L)/L; place(y,st(bp(rng.standard_normal(L),500,4000)*u**2*.10),SPL-.32)
L=int(1.1*SR); u=np.arange(L)/L
sp=bp(rng.standard_normal(L),900,9000)*np.exp(-u*4.5)*(1-np.exp(-u*60))*.5
place(y,st(hall(np.c_[sp,sp],.25)[:,0]),SPL)
m=pm.PrettyMIDI(); dr=inst(0,True); add(dr,49,SPL,1.0,96); m.instruments=[dr]; place(y,lev(cut(render(m,gain=.5),1.0,.3),.07),SPL)
# "חבל" – טרומבון עצוב (D ← C# ← C ← B ארוך עם ויברטו של כתף)
m=pm.PrettyMIDI(); tb,tu=inst(57),inst(58)
for k,(p,d) in enumerate(((62,.36),(61,.36),(60,.36),(59,1.0))):
    x=R3+k*.38; add(tb,p,x,d,104); add(tu,p-24,x,d,90)
    if k==3:
        for j in range(14): tb.pitch_bends.append(pm.PitchBend(int(700*np.sin(j*1.6)),x+.06+j*.06))
tb.pitch_bends.append(pm.PitchBend(0,R3+2.2))
m.instruments=[tb,tu]; tr=render(m,gain=.65); place(y,lev(cut(tr[int(R3*SR):],Q-R3+.1,.2),.15),R3)
# השאלה – ואמפ "חושבים…" ב-D, שקט, ובסוף ריצת קסילופון שמובילה לפתיחה
th=swing(62,D-Q+.1,think=True); th=lev(cut(th,D-Q,.02),.13)
L=len(th); u=np.arange(L)/L; th=th*np.minimum(1,u/.08)[:,None]; place(y,th,Q)
m=pm.PrettyMIDI(); xy=inst(13)
for j,s in enumerate((0,2,4,5,7,9,11,12)): add(xy,58+s,D-.42+.05*j,.15,70+4*j)
m.instruments=[xy]; place(y,lev(cut(render(m,gain=.5)[int((D-.42)*SR):],.42,.01),.09),D-.42)
y=y[:n]; y=master(y); f=f'{out}/C59-word-ladder.wav'; sf.write(f,y,SR,subtype='PCM_24'); print('C59',len(y)/SR,measure(f))
for a,b,c in ((R1,R2,'A'),(R2,SPL,'B'),(SPL,R3,'C'),(R3,Q,'D'),(Q,D,'E')): q=y[int(a*SR):int(b*SR)]; print(c,round(20*np.log10(np.sqrt((q**2).mean())+1e-9),1),end=' | ')
