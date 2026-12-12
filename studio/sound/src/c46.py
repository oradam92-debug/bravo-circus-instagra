# נדב · 12.12 · קיו מקורי חדש (לא נוגן מעולם)
# C46 "אאורה ← צבע" – פונק כהה (D מינור, 93.75 BPM): סאב-קיק + בס מעוות על כל קאט שחור-לבן (0/0.64/1.28/1.92/2.56/3.20),
# סוויפ הפוך שנפתח לאקורד D מז׳ור בהיר + פעמונים ברגע שהצבע חוזר (3.84), וצ׳יים רך על השאלה (5.04) – tt-aura-color
import sys; sys.path.insert(0,'/tmp/sound')
from lib import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=7.28; B=0.64; CUTS=[i*B for i in range(6)]; COLOR=3.84; Q=5.04
y=np.zeros((int((D+0.2)*SR),2))
# drone D מינור כהה
place(y,pad([hz('D2'),hz('A2'),hz('F3')],COLOR,amp=0.10,cut=900,a=0.3,r=0.2),0)
for k,t in enumerate(CUTS):
    place(y,st(kick(0.55,42)*1.1),t)
    n=int(0.5*SR); tt=np.arange(n)/SR; f=hz(['D1','D1','F1','D1','C1','A0'][k])
    b=np.tanh(3*np.sin(2*np.pi*f*tt))*np.exp(-tt/0.22)*0.35; place(y,st(lp(b,700)),t)
    for h in (0.32,):
        place(y,st(hat()*0.25),t+h)
    if k%2==1: place(y,st(clap()*0.35),t)
# סוויפ הפוך לפני הצבע
n=int(0.6*SR); sw=hpf(pink(n),2000)*np.linspace(0,1,n)**2*0.25; place(y,st(sw),COLOR-0.6)
# הצבע: אקורד D מז׳ור בהיר + פעמונים
L=D-COLOR
place(y,pad([hz('D4'),hz('F#4'),hz('A4'),hz('D5')],L,amp=0.16,cut=4500,a=0.05,r=1.2),COLOR)
place(y,st(kick(0.6,50)*1.2),COLOR); place(y,st(bell(hz('D6'),1.6,0.5)),COLOR)
for dt,nt in [(0.08,'F#6'),(0.16,'A6')]: place(y,st(bell(hz(nt),1.4,0.35)),COLOR+dt)
for dt,nt in [(0,'A6'),(0.16,'D7')]: place(y,st(bell(hz(nt),1.2,0.12)),Q+dt)
y=y[:int(D*SR)]
f=np.linspace(1,0,int(0.6*SR))[:,None]; y[-len(f):]*=f
y=hall(y,0.18)[:len(y)]
y=master(y); sf.write(f'{out}/C46-aura-color.wav',y,SR,subtype='PCM_24'); print('C46',len(y)/SR, measure(f'{out}/C46-aura-color.wav'))
