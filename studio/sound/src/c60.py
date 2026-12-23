# נדב · 23.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C59 ב-music-log.md)
# C60 "מדריך שקט" – ל-tt-silent-tutorial. פסנתר של סרט אילם (הונקי-טונק) על קצות האצבעות, 133.3 BPM, ‏F מז׳ור.
# שלב 1 (0–1.80): פיציקטו "על קצות האצבעות" + וודבלוק בכל רבע, כמו מטרונום של שיווי משקל.
# שלב 2 (1.80–3.60): נכנס פסנתר הונקי-טונק רגטיים, טון למעלה (G), עם "התנודדות" (טרמולו) על כל חצי תיבה.
# שלב 3 (3.60–5.40): משרוקית החלקה עולה (סינתזה) + טרמולו מיתרים מתוח ב-A, טימפני רול קטן – הכי גבוה.
# השאלה (5.40–7.20): "הממ…" – בסון סטקטו יורד + פסנתר שקט, ובסוף "דינג" וריצה שמחזירה לפתיחה (לולאה).
import sys; sys.path.insert(0,'/tmp/sound')
from lib import *
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
B=0.45; D=16*B; n=int(D*SR)
S1,S2,S3,Q=0.0,4*B,8*B,12*B
y=np.zeros((n+3*SR,2))
lev=lambda x,r: x*r/(np.sqrt((x**2).mean())+1e-9)
def cut(x,L,f=.02):
    x=fit(x,int(L*SR)).copy(); k=int(f*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; return x
def tiptoe(root,t0,beats,amp,piano=False,think=False):
    m=pm.PrettyMIDI(initial_tempo=133.3); pz,wb,pn,bs=inst(45),inst(0,True),inst(3),inst(32)
    tip=[0,4,7,4,0,4,9,7] if not think else [7,5,4,2]
    for k in range(beats):
        t=t0+k*B
        add(wb,76 if k%2==0 else 77,t,.05,70 if not think else 45)               # וודבלוק טיק-טק
        add(bs,root-24+(0 if k%2==0 else 7),t,B*.5,90 if not think else 60)
        if not think:
            add(pz,root+tip[(2*k)%8],t,.12,92); add(pz,root+tip[(2*k+1)%8],t+B/2,.12,80)
        if piano and not think:
            add(pn,root-12,t,.15,70)
            for p in (root+4,root+7,root+12): add(pn,p,t+B/2,.12,64)                # אום-פה רגטיים
            if k%2==1:
                for j in range(4): add(pn,root+16+(j%2)*3,t+j*B/8,.05,58)          # "התנודדות"
    if think:
        bn=inst(70)
        for k,s in enumerate((12,11,9,7,5,4)): add(bn,root+s-12,t0+k*B*.5+B*.25,.12,88)
        for k in range(beats): add(pn,root+(0,4,7,12)[k%4],t0+k*B,.3,50)
        m.instruments=[wb,bs,pn,bn]
    else: m.instruments=[pz,wb,bs]+([pn] if piano else [])
    x=render(m,gain=.6*amp); return x
# שלב 1 – F
s1=tiptoe(65,0,4,1.0); place(y,lev(cut(s1[:int((S2+.05)*SR)],S2-.01),.12),0)
# שלב 2 – G, עם פסנתר
s2=tiptoe(67,0,4,1.0,piano=True); place(y,lev(cut(s2,S3-S2-.01),.15),S2)
# "דינג" בכניסה לכל שלב
def ding(t,p):
    m=pm.PrettyMIDI(); gl=inst(9); add(gl,p,0,.6,100); m.instruments=[gl]
    place(y,lev(cut(render(m,gain=.5),.9,.3),.06),t)
ding(S1+.01,89); ding(S2,91); ding(S3,93)
# שלב 3 – משרוקית החלקה עולה + טרמולו מיתרים ב-A
L=int(1.2*SR); u=np.arange(L)/L; f=hz(81)*2**(u*1.0); ph=2*np.pi*np.cumsum(f)/SR
sw=np.sin(ph)*(1+.25*np.sin(2*np.pi*6*u*1.2))*np.minimum(1,u/.06)*np.minimum(1,(1-u)/.1)*.25
place(y,st(hall(np.c_[sw,sw],.2)[:,0]),S3-.05)
m=pm.PrettyMIDI(initial_tempo=133.3); tr,wb,bs=inst(44),inst(0,True),inst(32)
for p in (69,73,76,81): add(tr,p,0,4*B,78)
for k in range(4):
    add(wb,76 if k%2==0 else 77,k*B,.05,72); add(bs,45+(0 if k%2==0 else 7),k*B,B*.5,88)
m.instruments=[tr,wb,bs]; s3=render(m,gain=.6); place(y,lev(cut(s3,S3+4*B-S3-.01),.15),S3)
place(y,st(timp_roll(hz(45),1.6,.5)*.10),S3+.15)
# השאלה – "הממ…" בסון ופסנתר שקט ב-C, ריצה בסוף חזרה ל-F
q=tiptoe(60,0,4,.8,think=True); q=lev(cut(q,D-Q,.02),.11); L=len(q); u=np.arange(L)/L; q=q*np.minimum(1,u/.06)[:,None]; place(y,q,Q)
m=pm.PrettyMIDI(); pn=inst(3)
for j,s in enumerate((0,2,4,5,7,9,11,12)): add(pn,65+s-12,.045*j,.12,64+4*j)
m.instruments=[pn]; place(y,lev(cut(render(m,gain=.5),.4,.02),.08),D-.38)
y=y[:n]; y=master(y,circular=True); f=f'{out}/C60-silent-tutorial.wav'; sf.write(f,y,SR,subtype='PCM_24'); print('C60',len(y)/SR,measure(f))
for a,b,c in ((S1,S2,'S1'),(S2,S3,'S2'),(S3,Q,'S3'),(Q,D,'Q')): z=y[int(a*SR):int(b*SR)]; print(c,round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1),end=' | ')
print(stats(y))
