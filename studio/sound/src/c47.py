# נדב · 12.12 (ישיבת בוקר) · קיו מקורי חדש (לא נוגן מעולם)
# C47 "ארבע אותיות של תודה" – קופסת נגינה + גלוקנשפיל, G מז׳ור 100 BPM, שייקר עדין;
# פעמון עולה על כל אות מוסתרת (G-B-D-G), ואקורד חם (Gmaj9) + צ׳יים כפול על השאלה – hidden-word-2
import sys; sys.path.insert(0,'/tmp/sound')
from lib import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=7.20; BT=0.6; LET=[0.48,1.76,4.16,5.12]; Q=5.48; CUTS=[0,1.36,2.56,3.56,5.00,5.96]
y=np.zeros((int((D+0.3)*SR),2))
# בס רך + פד חם (G – Em – C – D) מתחת לכל הסרטון
prog=[(['G2','D3','B3'],0),(['E2','B2','G3'],1.92),(['C2','G2','E3'],3.84),(['D2','A2','F#3'],5.0)]
for i,(ch,t) in enumerate(prog):
    L=(prog[i+1][1] if i+1<len(prog) else D)-t
    place(y,pad([hz(n) for n in ch],L+0.2,amp=0.07,cut=1400,a=0.15,r=0.3),t)
# קופסת נגינה: מנגינה קצרה בשמיניות (0.3 ש׳)
mel=['B5','D6','G5','D6','B5','A5','G5','A5','B5','G5','E5','G5','C6','E6','G5','E6','C6','B5','A5','B5','D6','A5','F#5','A5']
for k,n in enumerate(mel):
    t=k*0.3
    if t>=Q-0.05: break
    place(y,st(bell(hz(n),0.45,0.10)),t)
# שייקר + קיק רך על הקאטים
for k in range(int(D/0.3)):
    place(y,st(hat()*(0.10 if k%2 else 0.06)),k*0.3+0.15)
for t in CUTS: place(y,st(kick(0.35,58)*0.45),t)
# פעמון "הנה משהו" על כל אות – עולה
for t,n in zip(LET,['G6','B6','D7','G7']):
    place(y,st(bell(hz(n),1.3,0.42)),t)
# השאלה: Gmaj9 חם + צ׳יים כפול
place(y,pad([hz('G3'),hz('B3'),hz('D4'),hz('F#4'),hz('A4')],D-Q+0.2,amp=0.14,cut=3500,a=0.05,r=0.6),Q)
for dt,n in [(0,'D7'),(0.15,'G7')]: place(y,st(bell(hz(n),1.2,0.22)),Q+dt)
y=y[:int(D*SR)]
f=np.linspace(1,0.35,int(0.35*SR))[:,None]; y[-len(f):]*=f   # זנב קצר – הלולאה חוזרת לפעמון של ת
y=hall(y,0.2)[:len(y)]
y=master(y); sf.write(f'{out}/C47-toda.wav',y,SR,subtype='PCM_24'); print('C47',len(y)/SR, measure(f'{out}/C47-toda.wav'))
