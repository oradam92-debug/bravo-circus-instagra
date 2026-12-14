# נדב · 14.12 · קיו מקורי חדש (לא נוגן מעולם – נבדק מול C01–C50 ב-music-log.md)
# C51 "מחקר מומצא" – פיציקטו "מעבדה" D מינור 120 BPM ל-tt-made-up-study (טרנד "A Study I Just Made Up").
# A 0–1.16 פיציקטו חשדני (המעופף) · B 1.16 ריסר קצר ← אקורד "וואו" פתוח D מז׳ור + ניצוצות (הסלטה – 9 מתוך 10)
# C 2.52 עצירה פתאומית (והעשירי?) · 2.90 "שפלאש" על הדלי · D 3.60 "בלופ" יורד קומי ← שאלה: Dsus2 מוחזק + שני פיציקטו עולים "?"
import sys; sys.path.insert(0,'/tmp/sound')
from gen import *
import soundfile as sf
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/sound/work'
D=6.40; B,C,SPL,DD=1.16,2.52,2.90,3.60
y=np.zeros((int(D*SR)+SR,2))
g=compose('pizz',62,120,C+0.5,phase=0.0,seed=51,mode='min',intensity=0.9)
n=min(len(g),len(y)); y[:n]+=g[:n]
env=np.ones(len(y)); a=int((C-0.02)*SR); r=int(0.03*SR)
env[a-r:a]=np.linspace(1,0,r); env[a:]=0; y*=env[:,None]          # עצירה ב"והעשירי?"
# B: ריסר + "וואו"
n=int(0.34*SR); x=bp(pink(n),500,7000)*np.linspace(0,1,n)**2*0.32; place(y,st(x),B-0.34)
place(y,pad([hz('D3'),hz('A3'),hz('D4'),hz('F#4'),hz('A4')],C-B+0.05,amp=0.20,cut=3800,a=0.06,r=0.12),B)
place(y,st(kick(0.5,52)*0.7),B)
for k,nn in enumerate(['A5','D6','F#6','A6']): place(y,st(bell(hz(nn),1.0,0.16)),B+0.08+k*0.12)
# C: שפלאש של מים (רעש מסונן עם דעיכה)
n=int(0.7*SR); x=hpf(pink(n),900)*np.exp(-np.linspace(0,6,n))*0.5; place(y,st(x,0.004),SPL)
# D: בלופ יורד (סינוס 900→180 הרץ)
n=int(0.45*SR); tt=np.arange(n)/SR; f=np.geomspace(900,180,n); ph=2*np.pi*np.cumsum(f)/SR
place(y,st(np.sin(ph)*np.exp(-tt*3)*0.35),DD)
# שאלה: Dsus2 מוחזק + פיציקטו עולים
place(y,pad([hz('D3'),hz('A3'),hz('D4'),hz('E4'),hz('A4')],D-DD,amp=0.14,cut=2400,a=0.25,r=0.9),DD+0.5)
for k,nn in enumerate(['A4','E5']): place(y,st(ks(hz(nn),0.6,0.6,0.5,seed=k)),DD+1.1+k*0.32)
place(y,st(bell(hz('E6'),1.4,0.12)),DD+1.9)
y=y[:int(D*SR)]
fo=np.linspace(1,0,int(0.4*SR))[:,None]; y[-len(fo):]*=fo
y=hall(y,0.2)[:len(y)]
y=master(y); sf.write(f'{out}/C51-made-up-study.wav',y,SR,subtype='PCM_24'); print('C51',len(y)/SR, measure(f'{out}/C51-made-up-study.wav'))
