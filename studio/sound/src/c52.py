# נדב · 15.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C51 ב-music-log.md)
# C52 "חמש שפות" – ל-tt-what-languages. אותו מפתח (G) ואותו טמפו (150 BPM), אבל בכל קאט המוזיקה "מחליפה שפה":
# A 0–1.4 מארש (הסלטה) · B 1.4 מרימבה (כדורים) · C 2.2 פאנק (זברות) · D 3.2 כליזמר שמתנדנד ונופל (רולה-בולה)
# E 4.6 שקט + טיק-טק ושריקה (פנטומימה) · F 6.0 כולם יחד – גיטרה + פעמונים על השאלה
import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=7.80; n=int(D*SR); y=np.zeros((n+SR,2))
def seg(style,t0,t1,g,seed,mode='maj',key=67,rise=False):
    x=compose(style,key,150,t1-t0+0.6,phase=0.0,seed=seed,mode=mode); m=int((t1-t0+0.03)*SR); x=x[:m].copy()
    r=np.sqrt((x**2).mean())+1e-9; x*=0.12/r*g
    e=np.ones(m); f=int(0.03*SR); e[-f:]=np.linspace(1,0,f); x*=e[:,None]; return x
place(y,seg('march',0,1.4,1.0,52),0)
place(y,seg('marimba',1.4,2.2,0.95,53),1.4)
place(y,seg('funk',2.2,3.2,1.0,54,key=55),2.2)
d=seg('klezmer',3.2,4.6,1.0,55,mode='min')
# מאבד שיווי משקל: מ-4.28 (הקפיצה מהקרש) הגובה "נופל" כמו תקליט
c=int(1.08*SR); tail=d[c:]; m=len(tail); pos=np.cumsum(np.linspace(1,0.35,m)); pos=pos[pos<m-1]
d[c:]=0; w=np.stack([np.interp(pos,np.arange(m),tail[:,k]) for k in (0,1)],1); d[c:c+len(w)]+=w
place(y,d,3.2)
for k in range(4): place(y,st(tek(0.35) if k%2==0 else tek(0.22)),4.68+k*0.4)      # טיק-טק
nn=int(0.5*SR); tt=np.arange(nn)/SR; f=np.geomspace(900,1700,nn)*(1+0.012*np.sin(2*np.pi*7*tt))
place(y,st(np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*tt/0.5)*0.16),5.38)            # שריקה עולה אל השאלה
place(y,seg('guitar',6.0,7.8,0.6,56),6.0)
place(y,st(kick(0.5,52)*0.6),6.0)
for k,nt in enumerate(['G5','B5','D6','G6']): place(y,st(bell(hz(nt),1.2,0.13)),6.0+k*0.2)
for c_ in (1.4,2.2,3.2): place(y,st(clap()*0.28,0.004),c_)
y=y[:n]; fo=np.linspace(1,0,int(0.25*SR))[:,None]; y[-len(fo):]*=fo
y=hall(y,0.12)[:n]; y=master(y)
sf.write(f'{out}/C52-five-languages.wav',y,SR,subtype='PCM_24'); print('C52',len(y)/SR,measure(f'{out}/C52-five-languages.wav'))
