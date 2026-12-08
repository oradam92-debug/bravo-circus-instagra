import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
a=compose('ballad',62,72,5.2,seed=7,hit=None,intensity=0.7)
b=compose('fanfare',62,120,6.2,seed=11,hit=5.8,intensity=1.0)
n=int(11.0*SR); y=np.zeros((n,2))
a=a[:int(5.2*SR)]; fade=np.linspace(1,0,int(0.4*SR))[:,None]; a[-len(fade):]*=fade
y[:len(a)]+=a*3.5
s=int(5.0*SR); k=min(len(b),n-s); y[s:s+k]+=b[:k]
boom=st(kick(0.9,45))*0.5; y[s:s+len(boom)]+=boom[:n-s]
tr=timp_roll(hz("D2"),0.6,0.25); t0=int(4.4*SR); y[t0:t0+len(tr)]+=st(tr)[:n-t0]
y=master(y); sf.write('/tmp/sound/work/cueB.wav',y,SR,subtype='PCM_24'); print('ok',len(y)/SR)
