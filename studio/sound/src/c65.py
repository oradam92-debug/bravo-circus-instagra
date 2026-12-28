# נדב · 28.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C64 ב-music-log.md)
# C65 "תואמים" – ל-tt-matching. רוקנרול/דו-וופ של שנות ה-50, ‏G מז׳ור, 125 BPM שאפל, 6.56 ש׳ (164 פריימים).
# הרעיון: "תואם" = יוניסון. בכל שוט של זוג תואם נכנס ריף סקסופון שמנוגן ע"י שני סקסופונים זהים באוניסון (צהובים, פסים),
# בגרביים – stop-time: הלהקה עוצרת ורק "צעד" על כל פעמה; בשלישייה – שלושה סקסופונים באוניסון + גליסנדו פסנתר.
# הטוויסט (4.48, "אף אחד לא תואם"): היוניסון נשבר – כל כלי מנגן צליל אחר, ונוחתים על אקורד דו-וופ "אוווו" (מקהלה, Cmaj7→G6):
# שונים, ועדיין ביחד. בשאלה (5.28) – בלדת דו-וופ רכה I–vi–IV–V עם "אהה" ובס, ופיק-אפ של הבס חזרה לפתיחה (לולאה).
import sys; sys.path.insert(0,'/tmp/sound')
from lib import *
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
B=0.48; D=6.56; n=int(D*SR); SW=B*2/3                  # שאפל: האוף-ביט בשליש האחרון של הפעמה
S=[0.0,0.88,1.60,2.56,3.52,4.48,5.28]                  # זברות · צהובים · פסים · גרביים · שלישייה · טוויסט · שאלה
y=np.zeros((n+3*SR,2))
lev=lambda x,r: x*r/(np.sqrt((x**2).mean())+1e-9)
def cut(x,L,f=.02):
    x=fit(x,int(L*SR)).copy(); k=int(f*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; return x
ROOT={0:43,1:43,2:48,3:48,4:43,5:43,6:50,7:48,8:43,9:43,10:43,11:43,12:43,13:43,14:43}   # G G C C G G D C G ...
def chord_of(b): r=ROOT[min(int(b),14)]; return r
def band(t0,t1,sax=0,stop=False,piano=True):
    m=pm.PrettyMIDI(initial_tempo=125); dr,bs,pn=inst(0,True),inst(32),inst(0)
    b0=int(np.floor(t0/B+1e-6)); b1=int(np.ceil(t1/B-1e-6))
    for b in range(b0,b1):
        t=b*B; r=chord_of(b)
        if stop:                                          # stop-time: רק מכה על כל פעמה (בס+קיק+סטאב)
            add(dr,36,t,.1,104); add(bs,r,t,.16,110)
            for p in (r+12,r+16,r+19): add(pn,p,t,.12,96)
            continue
        add(dr,36 if b%2==0 else 38,t,.1,100 if b%2==0 else 92)        # קיק/סנר
        add(dr,42,t,.06,70); add(dr,42,t+SW,.05,58)                      # היי-האט שאפל
        if b%2: add(dr,39,t,.08,80)                                       # מחיאות כף על 2 ו-4
        walk=(0,4,7,9) if b%2==0 else (10,9,7,4)                          # בוגי-ווקינג בס
        add(bs,r+walk[0],t,.22,104); add(bs,r+walk[1],t+SW,.14,90)
        if piano:
            for p in (r+12,r+16,r+19): add(pn,p,t+SW,.1,70)               # שלישונים של פסנתר על האוף
            for p in (r+12,r+16,r+19): add(pn,p,t+B/3,.08,56)
    m.instruments+= [dr,bs,pn]
    if sax:                                                               # ריף סקסופון – אותו ריף, sax כלים באוניסון
        riff=[(0,7,.30),(SW,9,.14),(B,10,.20),(B+SW,9,.14),(2*B,7,.36)]
        for v in range(sax):
            sx=inst(66); dt=.006*v
            for b in range(b0,b1,3):
                r=chord_of(b)+12
                for o,iv,dd in riff:
                    if b*B+o<t1-.02: add(sx,r+iv,b*B+o+dt,dd,98-4*v)
            m.instruments.append(sx)
    st0=inst(0,True); add(st0,36,t0,.1,108); add(st0,49 if sax else 57,t0,.4,84 if sax else 70)   # מכה על כל קאט (נופל על האוף – "פוש" של רוקנרול)
    m.instruments.append(st0)
    for ins in m.instruments: ins.notes=[q for q in ins.notes if t0-1e-3<=q.start<t1-.01]
    x=render(m,gain=.55); return x[int(t0*SR):]
lvl=[.10,.115,.125,.11,.14]
cfg=[dict(),dict(sax=2),dict(sax=2),dict(stop=True),dict(sax=3)]
for i in range(5):
    a,b=S[i],S[i+1]; place(y,lev(cut(band(a,b,**cfg[i]),b-a-.004,.01),lvl[i]),a)
# שפריץ מים בדלי (המים נשפכים ~2.16 בסרטון)
L=int(.7*SR); u=np.arange(L)/SR
spl=bp(rng.standard_normal(L),600,7000)*np.exp(-u/.18)*np.minimum(1,u/.01)
place(y,st(spl*.22,.004),2.08)
# גליסנדו פסנתר אל השלישייה
m=pm.PrettyMIDI(initial_tempo=125); pn=inst(0)
for j,p in enumerate(range(67,91,2)): add(pn,p,j*.022,.08,70+2*j)
m.instruments=[pn]; place(y,lev(cut(render(m,gain=.55),.6),.07),S[4]-.27)
# הטוויסט – היוניסון נשבר: כל כלי צליל אחר (סקס, פסנתר, ויברפון, בס) ונוחתים על אקורד דו-וופ "אוווו" (מקהלה) – Cmaj7 ← G6
m=pm.PrettyMIDI(initial_tempo=125); sx,pn,vb,bs,ch,dr=inst(66),inst(0),inst(11),inst(32),inst(53),inst(0,True)
for j,(ins,p) in enumerate([(sx,71),(pn,76),(vb,79),(bs,36)]): add(ins,p,j*.06,.5-j*.06,92)
for p in (60,64,67,71): add(ch,p,.16,.64,86)
add(bs,36,.16,.6,96); add(dr,49,.16,.5,70)
m.instruments=[sx,pn,vb,bs,ch,dr]; place(y,lev(cut(render(m,gain=.6),S[6]-S[5],.05),.11),S[5])
# השאלה – בלדת דו-וופ רכה G–Em–C–D, ‏"אהה" + בס + ויברפון, ופיק-אפ של הבס חזרה ל-G של הפתיחה
m=pm.PrettyMIDI(initial_tempo=125); ch,bs,vb,dr=inst(52),inst(32),inst(11),inst(0,True)
Q=D-S[6]
for k,(r,tri) in enumerate([(43,(55,59,62)),(40,(55,59,64)),(48,(55,60,64)),(50,(57,62,66))]):
    t=k*.32
    for p in tri: add(ch,p+12,t,.32,70)
    add(bs,r,t,.28,92); add(vb,tri[-1]+12,t+.16,.15,64)
    add(dr,42,t,.05,40); add(dr,42,t+.21,.05,34)
for j,p in enumerate((38,40,42)): add(bs,p,Q-.30+j*.10,.09,90)   # D-E-F# ← G (הפתיחה)
m.instruments=[ch,bs,vb,dr]; place(y,lev(cut(render(m,gain=.55),Q,.012),.10),S[6])
y=y[:n]; y=master(y,circular=True); f=f'{out}/C65-matching.wav'; sf.write(f,y,SR,subtype='PCM_24'); print('C65',len(y)/SR,measure(f))
for i in range(6): z=y[int(S[i]*SR):int((S[i+1] if i<6 else D)*SR)]; print(i,round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1),end=' | ')
z=y[int(S[6]*SR):]; print('Q',round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1)); print(stats(y))
