# נדב · 11.12 · קיו מקורי חדש (לא נוגן מעולם)
# C44 "ערסל ← בלגן" – צ׳לסטה שקטה (שיר ערש, 3/4) על הערסל, ובקאט (1.92) מכה + פאנק מהיר על הבלגן של הצהובים (tt-advice-vs-me-m2)
import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=7.08; CUT=1.92
y=np.zeros((int(D*SR),2))
a=compose('celesta',67,84,CUT+0.4,seed=44,intensity=0.7)
k=min(len(a),int(CUT*SR)); y[:k]+=a[:k]
f=np.linspace(1,0,int(0.06*SR))[:,None]; y[k-len(f):k]*=f
b=compose('funk',67,132,D-CUT+0.6,seed=44,intensity=1.0)
s=int(CUT*SR); n=min(len(b),len(y)-s); y[s:s+n]+=b[:n]
bm=st(kick(0.8,48))*0.6; n=min(len(bm),len(y)-s); y[s:s+n]+=bm[:n]
f=np.linspace(1,0,int(0.6*SR))[:,None]; y[-len(f):]*=f
y=master(y); sf.write(f'{out}/C44-hammock-chaos.wav',y,SR,subtype='PCM_24'); print('C44',len(y)/SR)
