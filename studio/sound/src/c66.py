# נדב · 29.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C65 ב-music-log.md)
# C66 "משחק קצב לבהונות" – ל-tt-toe-rhythm. צ'יפטיון 8-ביט (גלים ריבועיים, משולש ורעש – סינתזה ישירה ב-numpy, בלי סאונדפונט), 6.72 ש׳ (168 פריימים).
# הרעיון: הסרטון הוא משחק קצב, אז המוזיקה היא מוזיקה של משחק וידאו. כל "בום" על המסך = מכה + "בּוּפּ" ריבועי בדיוק על הפריים שבו התו פוגע בטבעת.
# רמה 1 (0–1.80): ‏125 BPM, ‏C, בומים על 0.48/0.96/1.44. ג'ינגל עליית רמה 1.80 ← רמה 2 ב-D, בומים כל 0.24.
# רמה 3 (2.92): ‏E, בומים כל 0.08 – בלתי אפשרי. 3.36 "גיים אובר": גליסנדו ריבועי יורד + חבטה (הוא יורד מהקרש).
# 3.36–4.48: "וואה-וואה" משולש יורד (C–B–B♭–A). 4.48–6.72 השאלה: לופ 8-ביט רגוע C–Am–F–G ופיק-אפ עולה חזרה לרמה 1 (לולאה).
import sys; sys.path.insert(0,'/tmp/sound')
from lib import *
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=6.72; n=int(D*SR); y=np.zeros((n+SR,2))
def f(m): return 440*2**((m-69)/12)
def sq(m,d,duty=.5,a=.004,r=.03,vib=0):
    L=int(d*SR); t=np.arange(L)/SR; fr=f(m)*(1+vib*np.sin(2*np.pi*6*t)); ph=np.cumsum(fr)/SR
    x=np.where((ph%1)<duty,1.,-1.); e=np.minimum(1,t/a)*np.minimum(1,(d-t)/r).clip(0); return x*e
def tri(m,d,a=.004,r=.04,glide=0):
    L=int(d*SR); t=np.arange(L)/SR; fr=f(m)*2**(glide*t/d/12); ph=np.cumsum(fr)/SR
    x=4*np.abs((ph%1)-.5)-1; e=np.minimum(1,t/a)*np.minimum(1,(d-t)/r).clip(0); return x*e
def noise(d,dec=.05,lo=800,hi=9000):
    L=int(d*SR); t=np.arange(L)/SR; return bp(rng.standard_normal(L),lo,hi)*np.exp(-t/dec)
def kick8(d=.16):
    L=int(d*SR); t=np.arange(L)/SR; fr=180*np.exp(-t/.03)+45; ph=np.cumsum(fr)/SR
    return np.where((ph%1)<.5,1.,-1.)*np.exp(-t/.06)
def P(x,t,g): place(y,st(x*g,0),t)
def bass_line(t0,t1,root,step):
    k=0; t=t0
    while t<t1-.01:
        P(tri(root-12+(0,12,7,12)[k%4],min(step*.9,t1-t)),t,.20); t+=step; k+=1
def hats(t0,t1,step,g=.05):
    t=t0
    while t<t1-.01: P(noise(.03,.012,5000,12000),t,g); t+=step
def boom(t,m,g=1.):                              # "בום" – הפגיעה בטבעת
    P(kick8(),t,.34*g); P(sq(m,.12,.25,r=.06),t,.12*g); P(sq(m+12,.06,.125),t,.06*g); P(noise(.08,.02,1500,8000),t,.10*g)
# רמה 1 – C, ‏125 BPM
bass_line(0,1.80,60,.24); hats(0,1.80,.24,.035)
for t in (.48,.96,1.44): boom(t,72)
for k,m in enumerate((64,67,72,67, 64,67,72,74)): P(sq(m+12,.10,.125),.12+k*.24 if k<4 else .12+k*.24,.035)   # מנגינה קטנה מעל הבס
# ג'ינגל עליית רמה
for j,m in enumerate((72,76,79,84)): P(sq(m,.05,.25),1.62+j*.045,.09)
# רמה 2 – D, צעדים כפולים
bass_line(1.80,2.92,62,.12); hats(1.80,2.92,.12,.04)
for t in (2.04,2.28,2.52,2.76): boom(t,74)
for j,m in enumerate((74,78,81,86)): P(sq(m,.04,.25),2.78+j*.035,.09)
# רמה 3 – E, בלתי אפשרי
bass_line(2.92,3.36,64,.06); hats(2.92,3.36,.04,.05)
for k,t in enumerate((2.96,3.04,3.12,3.20,3.28)): boom(t,76+k,.8)
P(sq(76,.44,.5,a=.002,r=.02,vib=.03)*np.linspace(.3,1,int(.44*SR)),2.92,.05)          # אזעקה עולה
# גיים אובר – גליסנדו ריבועי יורד + חבטה
L=int(.42*SR); t=np.arange(L)/SR; fr=f(88)*2**(-30*t/.42/12); ph=np.cumsum(fr)/SR
P(np.where((ph%1)<.5,1.,-1.)*np.minimum(1,(.42-t)/.05),3.34,.10)
P(kick8(.3),3.36,.4); P(noise(.25,.08,200,3000),3.36,.25)
# וואה-וואה
for j,m in enumerate((60,59,58)): P(tri(m,.22,r=.05),3.80+j*.22,.28)
P(tri(57,.30,r=.08,glide=-1),4.46-.12,.26)                                                 # ה"וואה" האחרון גולש למטה
# השאלה – לופ רגוע C–Am–F–G (8-ביט), ‏0.56 לאקורד
Q0=4.48
for k,(r,ch) in enumerate([(48,(60,64,67)),(45,(57,60,64)),(41,(57,60,65)),(43,(59,62,67))]):
    t0=Q0+k*.56
    P(tri(r,.5,r=.06),t0,.24)
    for j in range(4): P(sq(ch[j%3]+12,.10,.125),t0+j*.14,.045)
    P(noise(.03,.012,5000,12000),t0+.28,.03)
for j,m in enumerate((60,64,67,72)): P(sq(m,.05,.25),D-.20+j*.045,.08)                   # פיק-אפ עולה ← הבום הראשון של רמה 1
y=hall(y,.12)[:n]; y=master(y,ceil=-3.0,circular=True)
fn=f'{out}/C66-toe-rhythm.wav'; sf.write(fn,y,SR,subtype='PCM_24'); print('C66',len(y)/SR,measure(fn)); print(stats(y))
