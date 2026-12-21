# נדב · 21.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C57 ב-music-log.md)
# C58 "ענקים בדיסקו" – ל-tt-plot-twist. דיסקו ב-F ‏(120 BPM: קיק על כל רבע, היי-האט באוף-ביט, בס אוקטבות, סטאבים של כלי קשת) ←
# "רגע…" = עצירת סרט (טייפ-סטופ) ← הבעיטה: אותו ריף בדיוק, אוקטבה למטה ובחצי מהירות על טובה וטימפני – "הבס גדל רגליים" ←
# "פלוט טוויסט": דאם-דאם-דאאאם של כלי נשיפה (F מינור) ← השאלה: הדיסקו חוזר בשקט עם פעמונים, וסוויפ שמוביל שוב לפתיחה (לולאה).
import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=5.84; B=0.5; n=int(D*SR)
WAIT,KICK,TW,QU=1.36,2.00,2.96,4.08                               # "רגע…", הבעיטה, פלוט טוויסט, שאלה
y=np.zeros((n+3*SR,2))
RIFF=[(0,41),(.25,53),(.5,41),(.75,53),(1.0,44),(1.25,56),(1.5,46),(1.75,48)]   # F-F'-F-F'-Ab-Ab'-Bb-C
def disco(t0,t1,amp=1.0,light=False):
    m=pm.PrettyMIDI(initial_tempo=120); bs,sg,ep,dr,gl=inst(33),inst(48),inst(4),inst(0,True),inst(9)
    t=t0; k=0
    while t<t1-.02:
        for o,p in RIFF:
            if t+o<t1-.02 and not light: add(bs,p,t+o,.2,108)
        for q in range(4):
            x=t+q*B
            if x>=t1-.02: break
            add(dr,36,x,.1,112 if not light else 70); add(dr,42,x+B/2,.06,84)
            if q%2==1 and not light: add(dr,39,x,.1,92)
        ch=[(65,69,72,76),(68,72,75,79)][k%2]                         # Fmaj7 ← Abmaj7
        for p in ch: add(sg,p,t+.75,.22,86 if not light else 60); add(ep,p-12,t,.9,64)
        if light:
            for j,p in enumerate((77,81,84,88)): add(gl,p,t+j*.25,.3,70)
        t+=2.0; k+=1
    m.instruments=[bs,sg,ep,dr,gl]; return render(m,gain=.6*amp)
def cut(x,L,f=.015): x=fit(x,int(L*SR)).copy(); k=int(f*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; return x
lev=lambda x,r: x*r/(np.sqrt((x**2).mean())+1e-9)
g=disco(0,WAIT+.2); g1=lev(cut(g,WAIT+.2),.16); place(y,g1[:int(WAIT*SR)],0)
L=int((KICK-WAIT)*SR); seg=g[int(WAIT*SR):int(WAIT*SR)+int(L*1.6)]       # טייפ-סטופ: המהירות יורדת לאפס
u=np.arange(L)/L; pos=np.cumsum((1-u)**1.4)*1.0; pos=np.clip(pos,0,len(seg)-2).astype(int)
ts=lp(seg[pos],1800)*np.minimum(1,(1-u)/.08)[:,None]; place(y,lev(ts,.12),WAIT)
m=pm.PrettyMIDI(); tu,ti,cb=inst(58),inst(47),inst(43)                 # ענקים: הריף אוקטבה למטה ובחצי מהירות
for o,p in RIFF[:4]:
    x=KICK+o*2
    if x<TW-.05: add(tu,p,x,.42,118); add(cb,p-12 if p-12>=28 else p,x,.42,104)
for x in (KICK,KICK+.5): add(ti,41,x,.4,120)
m.instruments=[tu,ti,cb]; gi=render(m,gain=.8); place(y,lev(cut(gi[int(KICK*SR):],TW-KICK,.03),.15),KICK)
for x in (KICK,KICK+.5): place(y,st(kick(.5,42))*.6,x)
L=int(.5*SR); u=np.arange(L)/L; place(y,st(bp(rng.standard_normal(L),400,3000)*u**2*.12),TW-.5)   # שאיבת אוויר לפני הטוויסט
m=pm.PrettyMIDI(); tp,tb,tu,dr,ti=inst(61),inst(57),inst(58),inst(0,True),inst(47)  # דאם-דאם-דאאאם
for x,d,s in ((TW,.14,0),(TW+.18,.14,0),(TW+.38,.7,1)):
    for p in ((65,68,72) if s else (64,67,71)): add(tp,p,x,d,112)
    add(tb,(53 if s else 52),x,d,108); add(tu,(29 if s else 28),x,d,116); add(ti,(41 if s else 40),x,.3,118)
add(dr,49,TW+.38,1.2,110)
m.instruments=[tp,tb,tu,dr,ti]; x=render(m,gain=.6); place(y,lev(cut(x[int(TW*SR):],QU-TW+.3,.25),.14),TW)
g3=disco(0,D-QU+.1,light=True); g3=lev(cut(g3,D-QU,.02),.12)              # השאלה: דיסקו קל, פעמונים
L=len(g3); u=np.arange(L)/L; g3=g3*np.minimum(1,u/.06)[:,None]; place(y,g3,QU)
L=int(.8*SR); u=np.arange(L)/L; sw=bp(rng.standard_normal(L),300+2500*u,800+6000*u) if False else hpf(rng.standard_normal(L),900)*u**2.2*.05
place(y,st(sw),D-.8)                                                     # סוויפ שמוביל לפתיחה
y=y[:n]; y=master(y); f=f'{out}/C58-giant-disco.wav'; sf.write(f,y,SR,subtype='PCM_24'); print('C58',len(y)/SR,measure(f))
for a,b,c in ((0,WAIT,'A'),(WAIT,KICK,'B'),(KICK,TW,'C'),(TW,QU,'D'),(QU,D,'E')): q=y[int(a*SR):int(b*SR)]; print(c,round(20*np.log10(np.sqrt((q**2).mean())+1e-9),1),end=' | ')
