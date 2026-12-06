import sys; sys.path.insert(0,'/tmp/sound'); from lib import *
# C02 music-box waltz, D major, 3/4, 120 BPM, 8 bars = 12.0 s, seamless loop
B=0.5; BAR=1.5; L=8*BAR
chords=[('D3',['D4','F#4','A4']),('B2',['B3','D4','F#4']),('G2',['G3','B3','D4']),('A2',['G3','C#4','E4']),
        ('D3',['F#4','A4','D5']),('B2',['B3','D4','F#4']),('E3',['G3','B3','E4']),('A2',['G3','C#4','E4'])]
mel=[[('A5',2),('F#5',1)],[('D6',2),('B5',1)],[('G5',1),('B5',1),('D6',1)],[('C#6',2),('A5',1)],
     [('F#5',1),('A5',1),('D6',1)],[('F#6',2),('D6',1)],[('E6',1),('G6',1),('B5',1)],[('A5',1.5),('B5',0.5),('C#6',1)]]
m=pm.PrettyMIDI(initial_tempo=120)
box=inst(10,name='musicbox'); cel=inst(8,name='celesta'); harp=inst(46,name='harp'); strg=inst(49,name='strings')
for k,(bass,ch) in enumerate(chords):
    t0=k*BAR
    add(harp,bass,t0,1.4,70); add(harp,pm.note_name_to_number(bass)+12,t0+0.0,1.4,40)
    for b in (1,2):
        for n in ch: add(cel,n,t0+b*B,0.45,38)
    for n in ch: add(strg,n,t0,BAR,34)
    t=t0
    for n,d in mel[k]:
        add(box,n,t,d*B,92); add(box,pm.note_name_to_number(n)-12,t,d*B,40); t+=d*B
    # little sparkle answer on beat 3 of bars 2,4,6,8
    if k%2==1: add(box,pm.note_name_to_number(ch[-1])+24,t0+2.5*B,0.25,35)
for i in (cel,strg): cc(i,7,100)
m.instruments=[box,cel,harp,strg]
x=render(m,gain=0.7)
x=loopfold(x,L)
sh=loopfold(shimmer_bed(L+2,['D5','F#5','A5','E5'],dens=2.5,amp=0.05,seed=7),L)
x=x+sh*0.6
x=hall(x,0.18); x=loopfold(x,L)
x=master(x,circular=True)
wav,m4a=save(x,'C02-music-box-waltz','/tmp/sound/cues'); spectro(x,'/tmp/sound/work/C02.png','C02 music-box waltz')
print(stats(x),measure(wav),measure(m4a))
