# נדב · 16.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C52 ב-music-log.md)
# C53 "מוזיקת מעלית" – ל-tt-except-me. בוסה נובה של מעלית (גיטרה, ויברפון, בס, מקל על הדופן), 125 BPM.
# בכל "חוץ ממני" המוזיקה נעצרת כמו תקליט + "דינג" של מעלית, ובקאט הבא היא חוזרת קומה אחת למעלה: F ← G ← A ← B♭.
import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=6.88; n=int(D*SR); y=np.zeros((n+2*SR,2)); B=60/125
def bossa(key,dur,mel,g=1.0):
    m=pm.PrettyMIDI(initial_tempo=125); gt=inst(24); vb=inst(11); bs=inst(32); dr=inst(0,True)
    # Imaj9 | ii9 (שתי פעמות לכל אקורד)
    chs=[[0,4,11,14],[2,5,12,16]]; k=0
    while k*2*B<dur+0.5:
        t=k*2*B; c=[key-12+x for x in chs[k%2]]
        for o in (0,0.75,1.5):
            for q,p in enumerate(c): add(gt,p,t+o*B+q*0.004,B*0.45,72)
        add(bs,c[0]-12,t,B*1.2,95); add(bs,c[0]-5,t+1.5*B,B*0.45,85)
        for j in range(4): add(dr,42,t+j*B/2,0.05,38 if j%2 else 52)
        for o in (0,0.75,1.5): add(dr,37,t+o*B,0.05,66)
        k+=1
    for s,p,d in mel: add(vb,key+p,s*B,d*B,92)
    m.instruments=[gt,vb,bs,dr]; x=render(m,gain=0.7); x=fit(x,int(dur*SR)).copy()
    r=np.sqrt((x**2).mean())+1e-9; return x*(0.12/r*g)
def stop(x,t):                       # עצירת תקליט: הגובה צונח ב-0.16 ש׳ ואז שקט
    c=int(t*SR); tail=x[c:c+int(0.3*SR)]; L=int(0.16*SR); pos=np.cumsum(np.linspace(1,0.15,L)); pos=pos[pos<len(tail)-1]
    w=np.stack([np.interp(pos,np.arange(len(tail)),tail[:,k]) for k in (0,1)],1)*np.linspace(1,0,len(pos))[:,None]
    o=np.zeros_like(x); o[:c]=x[:c]; e=min(len(o),c+len(w)); o[c:e]+=w[:e-c]; return o
def ding(t,g=0.19):
    place(y,st(bell(hz('E6'),1.3,g)),t); place(y,st(bell(hz('C6'),1.3,g*0.55)),t+0.13)
ph=[(0,7,.5),(.75,9,.5),(1.5,11,.5),(2.0,7,.9)]
ph2=[(0,4,.5),(.75,7,.5),(1.5,9,.9)]
place(y,stop(bossa(65,1.76,ph),1.04),0.00); ding(1.06)
place(y,stop(bossa(67,1.52,ph2),0.96),1.76); ding(2.74)
place(y,stop(bossa(69,1.60,ph2),0.68),3.28); ding(3.98)
# אחרי הדינג השלישי – הראש מציץ: "פופ" קטן
m_=int(0.09*SR); tt=np.arange(m_)/SR; place(y,st(np.sin(2*np.pi*np.cumsum(np.geomspace(260,900,m_))/SR)*np.sin(np.pi*tt/0.09)*0.35),3.86)
place(y,bossa(70,2.00,[(0,7,.5),(.75,9,.5),(1.5,11,.5),(2,14,.5),(2.75,11,.5),(3.5,12,1.2)],1.0),4.88)
y=y[:n]; fo=np.linspace(1,0,int(0.3*SR))[:,None]; y[-len(fo):]*=fo
y=hall(y,0.10)[:n]; y=master(y)
f=f'{out}/C53-elevator-bossa.wav'; sf.write(f,y,SR,subtype='PCM_24'); print('C53',len(y)/SR,measure(f),stats(y))
