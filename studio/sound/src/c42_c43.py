# נדב · 10.12 · שני קיו מקוריים חדשים (לא נוגנו מעולם)
# C42 "חידה שובבה" – פיציקטו במינור, 100 BPM, פעמון בכל אות מוסתרת (hidden-word)
# C43 "פלא שלוש פעמים" – מקהלה/פד, 90 BPM, הרמה בצפייה 2 ומכה בסוף צפייה 3 (tt-watched-3x-m2)
import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
# --- C42
D42=7.76; LET=[0.55,2.00,4.10]   # זמני האותיות בסרטון
a=compose('pizz',64,100,D42+0.6,seed=42,mode='min',hit=None,intensity=0.9)
y=np.zeros((int(D42*SR),2)); k=min(len(a),len(y)); y[:k]+=a[:k]*4.0
for t in LET:
    b=st(bell(hz("B6"),1.0,0.10)); s=int(t*SR); n=min(len(b),len(y)-s); y[s:s+n]+=b[:n]
    b2=st(bell(hz("E7"),0.8,0.05)); s2=s+int(0.09*SR); n=min(len(b2),len(y)-s2); y[s2:s2+n]+=b2[:n]
f=np.linspace(1,0,int(0.35*SR))[:,None]; y[-len(f):]*=f
y=master(y); sf.write(f'{out}/C42-riddle-pizz.wav',y,SR,subtype='PCM_24'); print('C42',len(y)/SR)
# --- C43
D43=8.16
c=compose('choir',65,90,D43+0.6,seed=43,hit=6.72,intensity=0.9)
y=np.zeros((int(D43*SR),2)); k=min(len(c),len(y)); y[:k]+=c[:k]
tr=timp_roll(hz("F2"),0.5,0.2); t0=int(6.2*SR); y[t0:t0+len(tr)]+=st(tr)[:len(y)-t0]
bm=st(kick(0.8,48))*0.45; t1=int(6.72*SR); n=min(len(bm),len(y)-t1); y[t1:t1+n]+=bm[:n]
f=np.linspace(1,0,int(0.5*SR))[:,None]; y[-len(f):]*=f
y=master(y); sf.write(f'{out}/C43-wonder-choir.wav',y,SR,subtype='PCM_24'); print('C43',len(y)/SR)
