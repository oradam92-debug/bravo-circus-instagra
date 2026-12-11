# נדב · 11.12 · קיו מקורי חדש (לא נוגן מעולם)
# C45 "ארבע תוויות" – סטיל-דראם קליל (F מז׳ור, 125 BPM, seed 45) + פעמון על כל קאט (1.44/2.88/4.44/5.56) וצ׳יים כפול על השאלה (6.68) – which-are-you
import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=7.16; CUTS=[1.44,2.88,4.44,5.56]; Q=6.68
y=np.zeros((int(D*SR),2))
a=compose('steel',65,125,D+0.5,seed=45,intensity=0.9)
n=min(len(a),len(y)); y[:n]+=a[:n]
for t,nt in zip(CUTS,["C6","D6","E6","F6"]):
    b=st(bell(hz(nt),1.0,0.12)); s=int(t*SR); n=min(len(b),len(y)-s); y[s:s+n]+=b[:n]
for dt,nt in [(0,"A6"),(0.12,"C7")]:
    b=st(bell(hz(nt),0.9,0.08)); s=int((Q+dt)*SR); n=min(len(b),len(y)-s); y[s:s+n]+=b[:n]
f=np.linspace(1,0,int(0.5*SR))[:,None]; y[-len(f):]*=f
y=master(y); sf.write(f'{out}/C45-four-labels.wav',y,SR,subtype='PCM_24'); print('C45',len(y)/SR)
