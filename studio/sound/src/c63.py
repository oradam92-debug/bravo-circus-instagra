# נדב · 26.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C62 ב-music-log.md)
# C63 "12 צלצולים" – ל-tt-12-chimes. ‏125 BPM, ‏9.48 ש׳ בדיוק (237 פריימים).
# הרעיון: שעון חצות. בהוק (0–1.32) רק טיק-טק של שעון (וודבלוק גבוה/נמוך) ודרון נמוך של צ'לו – מחכים לחצות.
# מ-1.32: 12 מכות של פעמוני צינור (tubular bells), אחת על כל קאט, כל 0.48 ש׳. מתחת – פיציקטו ומיתרים שעולים
# כל שלוש מכות (Am ← F ← C ← G), ומ-9 סנר רול שמתעצם. המכה ה-12 = פעמון כפול באוקטבות + קראש + אקורד פליז D מז׳ור.
# על השאלה (7.08–9.48) הכול נחתך, ונשארת צלסטה שקטה שמנגנת את הפתיחה של "Auld Lang Syne" (עממי, 1788 – נחלת הכלל),
# ואז טיק-טק אחד ששב לפתיחה (לולאה).
import sys; sys.path.insert(0,'/tmp/sound')
from lib import *
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
B=0.48; D=9.48; n=int(D*SR); S0=1.32; Q=S0+12*B   # Q=7.08 השאלה
CH=[S0+k*B for k in range(12)]
y=np.zeros((n+3*SR,2))
lev=lambda x,r: x*r/(np.sqrt((x**2).mean())+1e-9)
def cut(x,L,f=.02):
    x=fit(x,int(L*SR)).copy(); k=int(f*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; return x
# --- הוק: טיק-טק + צ'לו ---
m=pm.PrettyMIDI(initial_tempo=125); wb=inst(115); vc=inst(42)
for k in range(int(S0/(B/2))+1): add(wb,82 if k%2==0 else 76,k*B/2,.05,92)
add(vc,45,0,S0,70); add(vc,57,0,S0,52)
m.instruments=[wb,vc]; place(y,lev(cut(render(m,gain=.6),S0,.01),.07),0)
# --- 12 מכות ---
PROG=[(57,60,64),(53,57,60),(48,52,55),(55,59,62)]          # Am · F · C · G – שלוש מכות לכל אקורד
m=pm.PrettyMIDI(initial_tempo=125); tb=inst(14); pz=inst(45); sx=inst(48); sn=inst(0,True); tk=inst(115)
for k,t in enumerate(CH):
    t-=S0; ch=PROG[k//3]
    add(tb,76 if k<11 else 76,t,.9,96+2*k)                     # אותו צליל של שעון, מתחזק
    add(pz,ch[0]-12,t,.2,90); add(pz,ch[0]-12,t+B/2,.15,70)
    for p in ch: add(sx,p,t,B*.95,50+5*k)
    add(tk,82 if k%2==0 else 76,t+B/2,.04,70)                  # הטיק-טק ממשיך באוף-ביט
for j in range(16):                                            # סנר רול מ-9 (k=8) עד 12, מתעצם
    t=8*B+j*(3*B/16); add(sn,38,t,.05,50+4*j)
m.instruments=[tb,pz,sx,sn,tk]
x=render(m,gain=.55); place(y,lev(cut(x,11*B,.015),.13),S0)
# המכה ה-12: פעמון כפול + קראש + פליז D מז׳ור (עד השאלה)
m=pm.PrettyMIDI(initial_tempo=125); tb,br,tp,dr=inst(14),inst(61),inst(47),inst(0,True)
for p in (64,76): add(tb,p,0,1.2,118)
for p in (50,62,66,69,74,78): add(br,p,0,.42,112)
add(tp,38,0,.45,118); add(dr,49,0,.45,120); add(dr,36,0,.2,110)
m.instruments=[tb,br,tp,dr]; place(y,lev(cut(render(m,gain=.6),Q-CH[11],.03),.2),CH[11])
y[int(Q*SR):]*=0
# --- השאלה: צלסטה "Auld Lang Syne" שקטה + טיק-טק ששב לפתיחה ---
m=pm.PrettyMIDI(initial_tempo=125); ce=inst(8); bs=inst(32); wb=inst(115)
mel=[(57,.24),(62,.36),(62,.12),(62,.24),(66,.24),(64,.36),(62,.12),(64,.24),(66,.24)]
t=.04
for p,d in mel: add(ce,p+12,t,d*.95,74); t+=d
add(ce,74,t,.18,70)
for t0,p in ((.28,50),(1.24,45),(1.72,50)): add(bs,p,t0,.4,60)
for k in range(2): add(wb,82 if k%2==0 else 76,D-Q-.48+k*.24,.05,80)   # טיק-טק → המכה הראשונה של הלולאה
m.instruments=[ce,bs,wb]; place(y,lev(cut(render(m,gain=.6),D-Q,.02),.07),Q)
y=y[:n]; y=master(y,circular=True); f=f'{out}/C63-12-chimes.wav'; sf.write(f,y,SR,subtype='PCM_24'); print('C63',len(y)/SR,measure(f))
for a,b in ((0,S0),(S0,CH[11]),(CH[11],Q),(Q,D)):
    z=y[int(a*SR):int(b*SR)]; print(round(a,2),round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1),end=' | ')
print(); print(stats(y))
