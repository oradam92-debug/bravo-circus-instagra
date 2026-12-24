# נדב · 24.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C60 ב-music-log.md)
# C61 "פוקר פייס" – ל-tt-first-to-react. צ'מבלו (הרפסיכורד) אוסטינטו של תחרות מבטים, E מינור פריגי, 120 BPM.
# שוט 1 (0–1.12, אקרובטית על חבל): צ'מבלו לבד + טיק של וודבלוק – "אל תזוזו".
# שוט 2 (1.12–2.52, סלטה): חצי טון למעלה (F), נכנס פולס של צ'לו/קונטרבס.
# שוט 3 (2.52–3.32, מעוף מהבסקולה): עוד חצי טון (F#), כינורות טרמולו + סוויפ מצילה עד השיא.
# הקפאה + השאלה (3.32–7.20): הכול נעצר בבת אחת. חצוצרה עם עמעם "צוחקת" (הה-הה-הה יורד) – מי שהגיב הפסיד –
# ואז צ'מבלו שקט ב-E על "איפה נשברתם?" ומהלך קטן שחוזר לפתיחה (לולאה).
import sys; sys.path.insert(0,'/tmp/sound')
from lib import *
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
B=0.5; D=7.20; n=int(D*SR)
T1,T2,T3,Q=0.0,1.12,2.52,3.32
y=np.zeros((n+3*SR,2))
lev=lambda x,r: x*r/(np.sqrt((x**2).mean())+1e-9)
def cut(x,L,f=.02):
    x=fit(x,int(L*SR)).copy(); k=int(f*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; return x
PHRY=[0,1,0,3,0,1,7,6]          # אוסטינטו פריגי: ה-1 ה"עוקץ" נותן מתח
def stare(root,L,strings=False,trem=False,amp=1.0):
    m=pm.PrettyMIDI(initial_tempo=120); hp,wb,cb=inst(6),inst(0,True),inst(42)
    k=0; t=0.0
    while t<L+.3:
        add(hp,root+PHRY[k%8],t,.11,92 if k%2==0 else 76)
        if k%2==0: add(wb,77,t,.04,64)
        if strings and k%2==0: add(cb,root-24,t,.2,96); add(cb,root-12,t+B/4,.12,70)
        t+=B/4*1.0; k+=1        # שש-עשריות
    ins=[hp,wb]+([cb] if strings else [])
    if trem:
        vn=inst(44)
        for p in (root+12,root+15,root+19): add(vn,p,0,L+.2,74)
        ins.append(vn)
    m.instruments=ins; return render(m,gain=.6*amp)
place(y,lev(cut(stare(64,T2-T1),T2-T1-.01),.11),T1)
place(y,lev(cut(stare(65,T3-T2,strings=True),T3-T2-.01),.14),T2)
place(y,lev(cut(stare(66,Q-T3,strings=True,trem=True),Q-T3,.01),.17),T3)
# סוויפ מצילה עולה אל השיא (נעצר בדיוק בהקפאה)
L=int((Q-T3+.1)*SR); u=np.arange(L)/L
cy=hpf(rng.standard_normal(L),4000)*(u**2.2)*.35; place(y,st(cy),T3-.1)
# "דינג" קטן בכל קאט (מספר הסיבוב בלי מספרים)
def blip(t,p,g=.05):
    m=pm.PrettyMIDI(); gl=inst(11); add(gl,p,0,.4,96); m.instruments=[gl]
    place(y,lev(cut(render(m,gain=.5),.6,.2),g),t)
blip(T2,76); blip(T3,78)
# ההקפאה: עצירה מוחלטת + צחוק חצוצרה עם עמעם (הה-הה-הה-האאא יורד)
y[int(Q*SR):]*=0
m=pm.PrettyMIDI(); tp=inst(59)
for j,(p,d) in enumerate(((71,.12),(70,.12),(69,.12),(66,.45))): add(tp,p,.30+j*.16,d,100)
m.instruments=[tp]; place(y,lev(cut(render(m,gain=.6),1.6,.2),.13),Q)
place(y,st(kick(.3,48))*.35,Q)                                     # "בום" קטן של עצירה
# השאלה: צ'מבלו שקט ב-E + קונטרבס פיציקטו, ומהלך עולה שחוזר לפתיחה
m=pm.PrettyMIDI(initial_tempo=120); hp,cb=inst(6),inst(45)
t0=1.7
for k in range(int((D-Q-t0)/(B/2))):
    add(hp,(64,67,71,76,71,67)[k%6],t0+k*B/2,.14,58)
    if k%2==0: add(cb,40 if k%4==0 else 47,t0+k*B/2,.3,72)
for j,s in enumerate((0,1,3,5,7,8,10,12)): add(hp,64+s-12,D-Q-.42+.05*j,.08,60+4*j)
m.instruments=[hp,cb]; q=render(m,gain=.55); place(y,lev(cut(q,D-Q,.02),.07),Q)
y=y[:n]; y=master(y,circular=True); f=f'{out}/C61-poker-face.wav'; sf.write(f,y,SR,subtype='PCM_24'); print('C61',len(y)/SR,measure(f))
for a,b,c in ((T1,T2,'S1'),(T2,T3,'S2'),(T3,Q,'S3'),(Q,D,'Q')): z=y[int(a*SR):int(b*SR)]; print(c,round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1),end=' | ')
print(stats(y))
