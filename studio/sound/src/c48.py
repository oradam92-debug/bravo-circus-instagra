# נדב · 12.12 15:23 · קיו מקורי חדש (לא נוגן מעולם) – בקשת ישראל "תוסיף מוסיקה חדשה" לסטורי התודה
# C48 "קידה אחרונה" – D מז׳ור 80 BPM: פסנתר-פעמון חם + פד, גלגול טימפני אל ההשתחוויה (5.8) ושם אקורד מלא + מחיאות כפיים קצובות
import sys; sys.path.insert(0,'/tmp/sound')
from lib import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=9.7; BOW=5.8; CUTS=[0,2.7,4.7]
y=np.zeros((int((D+0.3)*SR),2))
prog=[(['D2','A2','F#3'],0),(['B1','F#2','D3'],1.5),(['G2','D3','B3'],3.0),(['A2','E3','C#4'],4.5)]
for i,(ch,t) in enumerate(prog):
    L=(prog[i+1][1] if i+1<len(prog) else BOW)-t
    place(y,pad([hz(n) for n in ch],L+0.3,amp=0.08,cut=1600,a=0.25,r=0.4),t)
mel=[('F#5',0),('A5',0.75),('D6',1.5),('C#6',2.25),('B5',3.0),('A5',3.75),('G5',4.5),('A5',4.9),('B5',5.25)]
for n,t in mel: place(y,st(bell(hz(n),1.4,0.18)),t)
for t in CUTS: place(y,st(kick(0.4,52)*0.35),t)
place(y,st(timp_roll(hz('A1'),1.1,0.5)),BOW-1.1)
# ההשתחוויה: D מז׳ור מלא + פעמונים יורדים + מחיאות על כל רבע
place(y,pad([hz('D3'),hz('A3'),hz('D4'),hz('F#4'),hz('A4'),hz('E5')],D-BOW+0.3,amp=0.17,cut=4000,a=0.03,r=0.8),BOW)
place(y,st(kick(0.6,48)*0.7),BOW)
for k,n in enumerate(['A6','F#6','D6','A5','D6']): place(y,st(bell(hz(n),1.6,0.22)),BOW+k*0.375)
for k in range(int((D-BOW-0.4)/0.75)+1): place(y,st(clap()*0.35),BOW+0.75*k)
y=y[:int(D*SR)]
f=np.linspace(1,0,int(0.6*SR))[:,None]; y[-len(f):]*=f
y=hall(y,0.28)[:len(y)]
y=master(y); sf.write(f'{out}/C48-bow.wav',y,SR,subtype='PCM_24'); print('C48',len(y)/SR, measure(f'{out}/C48-bow.wav'))
