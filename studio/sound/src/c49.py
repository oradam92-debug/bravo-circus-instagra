# נדב · 13.12 · קיו מקורי חדש (לא נוגן מעולם)
# C49 "טנגו פסלים" – טנגו A מינור 150 BPM (תיבה = 1.6 ש׳ = שוט אחד) ל-tt-copy-the-pose (טרנד Copy the Monkey).
# בכל "נחיתה" על תנוחה (0.76/2.36/3.96/5.56): וושש עולה לפני, סטאב "פה-פאם" של טנגו, והגרוב נעצר לרגע (פסלים) וחוזר.
# בשאלה (5.56): עצירה אחרונה, אקורד Am(add9) מוחזק + פעמון.
import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=8.4; LAND=[0.76,2.36,3.96,5.56]
y=np.zeros((int(D*SR)+SR,2))
g=compose('tango',57,150,LAND[-1]+0.6,phase=LAND[0],seed=49,mode='min',intensity=0.95)
n=min(len(g),len(y)); y[:n]+=g[:n]
# פסלים: הגרוב יורד ל-12% מ-0.10 עד 0.42 אחרי כל נחיתה (חוץ מהאחרונה – שם נעצר לגמרי)
env=np.ones(len(y))
for t in LAND[:-1]:
    a,b=int((t+0.10)*SR),int((t+0.42)*SR); env[a:b]=0.12
    r=int(0.03*SR); env[a-r:a]=np.linspace(1,0.12,r); env[b:b+r]=np.linspace(0.12,1,r)
a=int((LAND[-1]+0.08)*SR); env[a-int(0.03*SR):a]=np.linspace(1,0,int(0.03*SR)); env[a:]=0
y*=env[:,None]
def whoosh(dur=0.32):
    n=int(dur*SR); x=pink(n); x=bp(x,600,6000); x*=np.linspace(0,1,n)**2; return st(x*0.35)
for t in LAND:
    place(y,whoosh(),t-0.32)
    place(y,st(kick(0.35,58)*0.55),t-0.20)          # "פה"
    place(y,st(kick(0.5,50)*0.9),t); place(y,st(clap()*0.55),t)   # "פאם"
    place(y,pad([hz('A2'),hz('E3'),hz('A3'),hz('C4')],0.35,amp=0.22,cut=3000,a=0.005,r=0.15),t)
t=LAND[-1]
place(y,pad([hz('A2'),hz('E3'),hz('A3'),hz('B3'),hz('C4'),hz('E4')],D-t+0.2,amp=0.16,cut=2600,a=0.02,r=0.9),t+0.05)
for k,nn in enumerate(['E6','C6','A5']): place(y,st(bell(hz(nn),1.6,0.2)),t+0.55+k*0.4)
y=y[:int(D*SR)]
f=np.linspace(1,0,int(0.5*SR))[:,None]; y[-len(f):]*=f
y=hall(y,0.22)[:len(y)]
y=master(y); sf.write(f'{out}/C49-statue-tango.wav',y,SR,subtype='PCM_24'); print('C49',len(y)/SR, measure(f'{out}/C49-statue-tango.wav'))
