# נדב · 25.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C61 ב-music-log.md)
# C62 "לא עשינו הרבה" – ל-tt-not-much-this-year. 125 BPM, ‏C מז׳ור, 16 פעמות = 7.68 ש׳ בדיוק.
# הבדיחה במוזיקה: הטקסט אומר "קצת", והמוזיקה עושה את ההפך – מתחילה ביוקלילי (גיטרת ניילון גבוהה) עצלן ואדיש,
# ובכל קאט נכנסת עוד שכבה (מיתרים ← סטאבים של פליז ← טימפני ← מקהלה "אהה") עד פנפרה מלאה עם מצילה על "וזהו. בערך.".
# על "ואתם?" הכול נחתך בבת אחת, טובה עושה "מֶה" (שני תווים יורדים, משיכת כתפיים), והיוקלילי העצלן חוזר לבד – לולאה לפתיחה.
import sys; sys.path.insert(0,'/tmp/sound')
from lib import *
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
B=0.48; D=7.68; n=int(D*SR)
S=[0.0,1.44,2.40,3.36,4.32,5.28,6.08]    # הוק · רשת · צהובים · קובייה · סלטה · "וזהו" · השאלה
y=np.zeros((n+3*SR,2))
lev=lambda x,r: x*r/(np.sqrt((x**2).mean())+1e-9)
def cut(x,L,f=.02):
    x=fit(x,int(L*SR)).copy(); k=int(f*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; return x
PROG=[(60,64,67),(57,60,64),(53,57,60),(55,59,62)]   # C · Am · F · G – פעמיים לכל אקורד
def uke(m,t0,t1,vel=70):
    g=inst(24); t=t0; k=0
    while t<t1-.01:
        ch=PROG[int((t+1e-6)//(2*B))%4]
        for j,p in enumerate(ch+(ch[0]+12,)):                       # סטרום עצלן: למטה על הפעמה, למעלה על האוף-ביט
            add(g,p+12,t+.012*j,B*.42,vel)
        for j,p in enumerate(reversed(ch+(ch[0]+12,))):
            add(g,p+12,t+B/2+.01*j+.02,B*.3,vel-14)
        t+=B; k+=1
    m.instruments.append(g)
def layer(t0,t1,strings=False,brass=False,timp=False,choir=False):
    m=pm.PrettyMIDI(initial_tempo=125); uke(m,t0,t1)
    sn=inst(0,True)
    for k in range(int(round((t1-t0)/B))): add(sn,37,t0+k*B+B/2,.05,58)   # סייד-סטיק על האוף
    m.instruments.append(sn)
    beats=np.arange(t0,t1-.01,B)
    if strings:
        s=inst(48)
        for t in beats[::2]:
            ch=PROG[int((t+1e-6)//(2*B))%4]
            for p in ch: add(s,p,t,2*B,64)
        m.instruments.append(s)
    if brass:
        b=inst(61)
        for t in beats:
            ch=PROG[int((t+1e-6)//(2*B))%4]
            for p in ch: add(b,p,t,.16,96)
        m.instruments.append(b)
    if timp:
        tp=inst(47)
        for t in beats: add(tp,48 if int((t+1e-6)//(2*B))%2==0 else 43,t,.3,100)
        m.instruments.append(tp)
    if choir:
        c=inst(52)
        for t in beats[::2]:
            ch=PROG[int((t+1e-6)//(2*B))%4]
            for p in ch: add(c,p+12,t,2*B,78)
        m.instruments.append(c)
    # מרנדרים מ-0 כדי שהגריד יישאר זהה, וחותכים
    x=render(m,gain=.55); return x[int(t0*SR):]
lvl=[.085,.10,.12,.135,.15]
cfg=[dict(),dict(strings=True),dict(strings=True,brass=True),dict(strings=True,brass=True,timp=True),dict(strings=True,brass=True,timp=True,choir=True)]
for i in range(5):
    a,b=S[i],S[i+1]; place(y,lev(cut(layer(a,b,**cfg[i]),b-a-.005,.012),lvl[i]),a)
# סוויפ מצילה אל הפנפרה
L=int(.96*SR); u=np.arange(L)/L
place(y,st(hpf(rng.standard_normal(L),5000)*(u**2.4)*.3),S[5]-.96)
# "וזהו. בערך." – פנפרה מלאה: אקורד C של פליז + טימפני + קראש, נחתכת בדיוק ב-"ואתם?"
m=pm.PrettyMIDI(initial_tempo=125); br,tb,tp,dr=inst(61),inst(57),inst(47),inst(0,True)
for p in (48,60,64,67,72,76): add(br,p,0,.78,112)
for j,p in enumerate((67,72)): add(tb,p,j*.12,.66-j*.12,110)
add(tp,36,0,.6,120); add(dr,49,0,.6,118); add(dr,36,0,.2,110)
m.instruments=[br,tb,tp,dr]; place(y,lev(cut(render(m,gain=.6),S[6]-S[5],.03),.2),S[5])
y[int(S[6]*SR):]*=0
# "ואתם?" – טובה "מֶה" (משיכת כתפיים) + היוקלילי העצלן חוזר לבד, עם ריצה קטנה לפתיחה
m=pm.PrettyMIDI(initial_tempo=125); tu=inst(58)
add(tu,43,.10,.22,96); add(tu,41,.38,.5,90)
m.instruments=[tu]; place(y,lev(cut(render(m,gain=.6),1.2,.2),.12),S[6])
m=pm.PrettyMIDI(initial_tempo=125); uke(m,0,D-S[6]-.48,vel=62)
g=inst(24)
for j,p in enumerate((67,69,71,72)): add(g,p+12,D-S[6]-.48+j*.12,.11,64+4*j)   # G-A-B-C חזרה לפתיחה
m.instruments.append(g)
q=render(m,gain=.55); place(y,lev(cut(q,D-S[6],.015),.075),S[6]+.0)
y=y[:n]; y=master(y,circular=True); f=f'{out}/C62-not-much.wav'; sf.write(f,y,SR,subtype='PCM_24'); print('C62',len(y)/SR,measure(f))
for i in range(6): z=y[int(S[i]*SR):int((S[i+1] if i<6 else D)*SR)]; print(i,round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1),end=' | ')
z=y[int(S[6]*SR):]; print('Q',round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1)); print(stats(y))
