# C50 "summer dream build" - original cue for Friends x Circus summer 2027 joint video (13.12.2026)
# E major build (E-C#m-A-B), strings tremolo + horns + timpani, riser, big hit at H=10.5 (end card), glockenspiel sparkle tail
import sys; sys.path.insert(0,'/tmp/sound'); from lib import *
OUT='/tmp/sound/cues'; N=pm.note_name_to_number
def drum(i,n,t,v=90): add(i,n,t,0.1,v)
H=10.5; L=15.0
m=pm.PrettyMIDI(initial_tempo=96); tr=inst(44); br=inst(61); hn=inst(60); ch=inst(52); dr=inst(0,True); tp=inst(47); gl=inst(9)
prog=[(0,['E3','B3','E4','G#4']),(2.625,['C#3','G#3','C#4','E4']),(5.25,['A2','E3','A3','C#4']),(7.875,['B2','F#3','B3','D#4'])]
for i,(t,cs) in enumerate(prog):
    for n in cs: add(tr,n,t,2.625,74+12*i); add(tr,N(n)+12,t,2.625,60+14*i)
    add(hn,cs[1],t,2.625,58+16*i); add(ch,cs[2],t,2.625,52+16*i)
mel=['B4','E5','G#5','F#5','E5','C#5','E5','A5','G#5','F#5','D#5','B4']
for k,n in enumerate(mel): add(gl,n,0.3+k*0.875,0.6,58+3*k)
for k,t in enumerate(np.arange(7.875,H,0.125)): add(br,'B3' if k%2 else 'F#3',t,0.11,45+int(30*(t-7.875)/2.625))
for t in np.arange(0,H,1.3125): drum(dr,36,t,80); add(tp,'E2',t,0.5,95)
for t in np.arange(9.1875,H,0.125): drum(dr,38,t,int(35+45*(t-9.1875)/1.3125))
hit=['E2','E3','B3','E4','G#4','B4','E5']
for n in hit: add(br,n,H,3.0,120); add(tr,n,H,4.0,110); add(hn,n,H,3.0,110); add(ch,n,H,3.5,90)
for k,n in enumerate(['E6','G#6','B6','E7','B6','G#6']): add(gl,n,H+0.4+k*0.35,0.8,80-6*k)
drum(dr,49,H,127); drum(dr,57,H,120); drum(dr,36,H,127); add(tp,'E2',H,1,127)
m.instruments=[tr,br,hn,ch,dr,tp,gl]
x=render(m,gain=0.55); x=fit(x,int(L*SR))
place(x,st(timp_roll(hz('E2'),4.0,0.3)),H-4.0)
n=int(3.0*SR); tt=np.arange(n)/SR; place(x,st(hpf(pink(n),1500)*((tt/3.0)**3)*0.12,0.003),H-3.0)
place(x,st(kick(1.5,38)*2.5),H); place(x,st(timp_roll(hz('E2'),0.06,3.0)),H)
fo=int(1.2*SR); x[-fo:]*=np.linspace(1,0,fo)[:,None]
x=hall(x,0.22)[:len(x)]; t=np.arange(len(x))/SR
g=np.interp(t,[0,6,H-0.25,H-0.07,H-0.005,H],[1.6,1.0,0.32,0.08,0.08,1.0]); x=x*g[:,None]
x=master(x,circular=False); wav,m4a=save(x,'C50-summer-dream-build',OUT); print(wav,m4a,measure(m4a))
