# נדב · 27.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C63 ב-music-log.md)
# C64 "היפוך שנה" – ל-tt-year-flip. ‏5.20 ש׳ בדיוק (130 פריימים).
# הרעיון: לוח ספרות מתהפך (split-flap) + "קשת" של תרמין שמציירת את הסלטה, ומודולציה של חצי טון בנחיתה – השנה עולה מדרגה.
#   0–0.32   שלוש "קלאק" של לוח מתהפך שמאיצים + בס C נמוך (האקרובט מתכופף על הכדור)
#   0.32–1.28 תרמין (גל סינוס עם ויברטו) שעולה אוקטבה עד 0.80 (כשהוא הפוך) ויורד חזרה – הקשת של הסיבוב,
#            מתחתיו טרטור של הלוח (קלאק כל 0.04) שמאט לקראת הנחיתה; ב-0.80 קלאק חזק + פעמון: ה-6 הופך ל-7
#   1.28     נחיתה: מכה של כל התזמורת ב-D♭ מז׳ור (חצי טון מעל ה-C של ההתחלה = "שנה חדשה") – פליז, מיתרים, טימפני, קראש
#   1.28–2.40 קלימבה "טה-דה" ב-D♭ על "ככה הופכים שנה"
#   2.40–5.20 השאלה: קלימבה רגועה + בס פרטלס D♭–G♭–A♭, ובסוף A♭ ← G ושני קלאקים שמובילים ל-C של הפתיחה (לולאה)
import sys; sys.path.insert(0,'/tmp/sound')
from lib import *
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=5.20; n=int(D*SR); T0,TS,TL,TQ=0.32,0.80,1.28,2.40
y=np.zeros((n+3*SR,2))
lev=lambda x,r: x*r/(np.sqrt((x**2).mean())+1e-9)
r2=np.random.default_rng(64)
def clack(amp=1.0,bright=1.0):                                  # לוח ספרות מתהפך: קליק + רעש מסונן קצר
    L=int(.035*SR); t=np.arange(L)/SR
    nz=r2.standard_normal(L)*np.exp(-t/.006); nz=bp(nz,900,5500*bright)
    ck=np.sin(2*np.pi*2300*t)*np.exp(-t/.002)
    return st(amp*(nz*.8+ck*.5),.0007)
def cut(x,L,f=.02):
    x=fit(x,int(L*SR)).copy(); k=int(f*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; return x
# --- 0–0.32: שלושה קלאקים מאיצים + בס C ---
for t,a in ((0,.5),(.14,.6),(.24,.75)): place(y,clack(a),t)
m=pm.PrettyMIDI(initial_tempo=120); bs=inst(35); add(bs,36,0,.30,92); m.instruments=[bs]
place(y,lev(cut(render(m,gain=.6),T0,.02),.08),0)
# --- 0.32–1.28: תרמין בקשת + טרטור הלוח ---
L=int((TL-T0)*SR); t=np.arange(L)/SR; u=t/(TL-T0)
f0=hz(72); f=f0*2**(np.sin(np.pi*u))                            # C5 → C6 בשיא (0.80) → C5
f=f*(1+.012*np.sin(2*np.pi*6.2*t)*np.clip(u*3,0,1))             # ויברטו שנכנס
ph=2*np.pi*np.cumsum(f)/SR
th=(np.sin(ph)+.18*np.sin(2*ph)+.06*np.sin(3*ph))*np.clip(t/.04,0,1)*np.clip((TL-T0-t)/.03,0,1)
place(y,st(lev(th,.09),.004),T0)
tt=T0
while tt<TL-.02:                                                # קלאק כל 0.04, מאט מ-0.80
    place(y,clack(.35+.25*np.sin(np.pi*(tt-T0)/(TL-T0)),1.2),tt); tt+=.04 if tt<TS else .04+.05*(tt-TS)/(TL-TS)
place(y,clack(1.1,1.3),TS); place(y,st(bell(hz(84),1.0,1.0)*.10),TS)       # ה-6 הופך ל-7
# מתחת: מיתרים טרמולו C שעולים
m=pm.PrettyMIDI(initial_tempo=120); sx=inst(44)
for p in (48,55,60): add(sx,p,0,TL-T0,40)
add(sx,64,.48,TL-T0-.48,46); m.instruments=[sx]; place(y,lev(cut(render(m,gain=.6),TL-T0,.01),.05),T0)
# --- 1.28: נחיתה ב-D♭ מז׳ור ---
m=pm.PrettyMIDI(initial_tempo=120); br,sx,tp,dr=inst(61),inst(48),inst(47),inst(0,True)
for p in (49,61,65,68,73,77): add(br,p,0,.55,112)
for p in (37,49,56,61,65,68): add(sx,p,0,1.2,92)
add(tp,37,0,.6,120); add(dr,49,0,.6,118); add(dr,36,0,.25,112); add(dr,57,0,.6,90)
m.instruments=[br,sx,tp,dr]; place(y,lev(cut(render(m,gain=.6),TQ-TL,.25),.22),TL)
# קלימבה "טה-דה" על "ככה הופכים שנה"
m=pm.PrettyMIDI(initial_tempo=120); ka=inst(108)
for k,p in enumerate((68,73,77,80,77,85)): add(ka,p,.24+k*.12,.36,92 if k<5 else 100)
m.instruments=[ka]; place(y,lev(cut(render(m,gain=.6),TQ-TL,.05),.07),TL)
# --- 2.40–5.20: השאלה ---
m=pm.PrettyMIDI(initial_tempo=120); ka,fb=inst(108),inst(35)
B=.32
pat=[73,77,80,77, 73,78,82,78, 72,75,80,75, 72,75,79,74]       # D♭ · G♭ · A♭ · A♭→G (מוביל ל-C)
for k,p in enumerate(pat):
    if k*B+.1<D-TQ-.35: add(ka,p,.1+k*B*.62,.35,70 if k%4 else 80)
for t0,p,d in ((.1,37,.8),(.9,42,.7),(1.6,44,.5),(2.15,43,.5)): add(fb,p,t0,d,78)
m.instruments=[ka,fb]; place(y,lev(cut(render(m,gain=.6),D-TQ,.03),.08),TQ)
for t,a in ((D-.22,.45),(D-.10,.55)): place(y,clack(a),t)        # שני קלאקים → הקלאק הראשון של הלולאה
y=y[:n]; y=master(y,circular=True); f=f'{out}/C64-year-flip.wav'; sf.write(f,y,SR,subtype='PCM_24'); print('C64',len(y)/SR,measure(f))
for a,b in ((0,T0),(T0,TL),(TL,TQ),(TQ,D)):
    z=y[int(a*SR):int(b*SR)]; print(round(a,2),round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1),end=' | ')
print(); print(stats(y))
