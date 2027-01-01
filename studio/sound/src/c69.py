# נדב · 1.1.2027 · קיו מקורי חדש (לא נוגן מעולם)
# C69 "אימון ינואר" – רוק של מונטאז' אימונים (פאוור רוק אייטיז), ‏E מינור, ‏125 BPM (רבע = 0.48 ש׳, תיבה = 1.92 ש׳) ל-tt-january-workout.
# גיטרה מעוותת בפאוור-אקורדים בשמיניות, בס פיק בשמיניות, תופים עם סנר גדול, וסינת׳-בראס על חילופי אקורד.
# משרוקית של מאמן (סינתזה: צליל ~2.9kHz עם טרִיל של "הכדור" בפנים) על כל תרגיל: 0.00 · 1.44 · 2.88.
# 0–1.44 קפיצות פיסוק (E5) · 1.44–2.88 "קפיצה במקום" (G5 ← A5, פיל טומים עולה מתחת לטיסה) · 2.88 מקלחת קרה (C5) –
# ב-3.20, רגע שהמים נופלים, מצילה והכול נעצר: רק טיפות (סינתזה) ו"רעד" של בס טרמולו עד 4.32.
# 4.32–7.68 השאלה: גרוב חצי-טמפו E5–C5–D5, בראס על כל אקורד, ופיל טומים ב-7.20 שמחזיר ל-E של הפתיחה (לולאה). אורך 7.68 ש׳ (4 תיבות).
import sys; sys.path.insert(0, '/tmp/sound')
from lib import *
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sound/work'
Q = 0.48; E = 0.24; D = 7.68
m = pm.PrettyMIDI(initial_tempo=125)
gtr = inst(30, name='distortion guitar'); bass = inst(34, name='picked bass'); brass = inst(62, name='synth brass')
drum = inst(0, drum=True, name='drums')
for i in (gtr, bass, brass, drum): m.instruments.append(i)
cc(gtr, 91, 35); cc(brass, 91, 55); cc(bass, 91, 10)
def power(root, t, d, v=92):
    r = pretty_midi_note(root)
    for p in (r, r + 7, r + 12): add(gtr, p, t, d, v)
# --- 0–3.20: רוק מניע בשמיניות ---
CH = [(0.00, 1.44, 'E3', 'E2'), (1.44, 2.16, 'G3', 'G2'), (2.16, 2.88, 'A3', 'A2'), (2.88, 3.20, 'C4', 'C3')]
for a, b, g, bs in CH:
    t = a
    while t < b - 1e-6:
        acc = abs((t/Q) - round(t/Q)) < 1e-6
        power(g, t, E*0.8, 96 if acc else 80); add(bass, bs, t, E*0.85, 96 if acc else 84); t += E
k = 0; t = 0.0
while t < 3.20 - 1e-6:
    add(drum, 42, t, 0.05, 70 if k % 2 == 0 else 52)
    if k % 4 == 0: add(drum, 36, t, 0.1, 110)
    if k % 4 == 2: add(drum, 38, t, 0.1, 112)
    k += 1; t += E
add(drum, 49, 0.0, 0.5, 100); add(drum, 49, 1.44, 0.5, 96); add(drum, 49, 2.88, 0.5, 100)
for j, (p, s) in enumerate([(45, 2.40), (45, 2.52), (47, 2.64), (50, 2.76)]): add(drum, p, s, 0.1, 96 + 6*j)   # פיל עולה מתחת לטיסה
for t, ns in [(1.44, ['G4', 'B4', 'D5']), (2.16, ['A4', 'C#5', 'E5']), (2.88, ['G4', 'C5', 'E5'])]:
    for p in ns: add(brass, p, t, 0.30, 100)
# 3.20 – המים נופלים: מצילה + חבטה, ואז שקט
add(drum, 49, 3.20, 1.0, 120); add(drum, 57, 3.20, 1.0, 100); add(drum, 36, 3.20, 0.2, 120)
power('C4', 3.20, 0.9, 100); add(bass, 'C2', 3.20, 0.9, 100)
# --- 4.32–7.68: השאלה – חצי טמפו ---
for a, b, g, bs, br in [(4.32, 5.28, 'E3', 'E2', ['G4', 'B4', 'E5']), (5.28, 6.24, 'C3', 'C2', ['G4', 'C5', 'E5']),
                        (6.24, 7.20, 'D3', 'D2', ['F#4', 'A4', 'D5'])]:
    power(g, a, b - a - 0.06, 90); add(bass, bs, a, Q*0.9, 96); add(bass, bs, a + 2*Q - E, E*0.8, 80)
    for p in br: add(brass, p, a, 0.34, 92)
for t in [4.32, 5.28, 6.24]:
    add(drum, 36, t, 0.1, 104); add(drum, 38, t + Q, 0.1, 104)
    for j in range(4): add(drum, 42, t + j*E, 0.05, 56)
add(drum, 49, 4.32, 0.6, 96)
power('B2', 7.20, 0.44, 88); add(bass, 'B1', 7.20, 0.44, 92)
for j, (p, s) in enumerate([(50, 7.20), (48, 7.32), (47, 7.44), (45, 7.56)]): add(drum, p, s, 0.1, 92 + 6*j)
x = render(m, gain=0.5)
N = int(D*SR); y = np.zeros((max(len(x), N) + SR, 2)); y[:len(x)] += x
# משרוקית מאמן (סינתזה) – טריל של הכדור
def whistle(dur=0.34, f=2900):
    n = int(dur*SR); tt = np.arange(n)/SR
    am = 0.55 + 0.45*np.sign(np.sin(2*np.pi*34*tt))*0.8
    ph = 2*np.pi*np.cumsum(f + 60*np.sin(2*np.pi*34*tt))/SR
    s = (np.sin(ph) + 0.2*np.sin(2*ph))*am + 0.25*bp(rng.standard_normal(n), 2400, 4200)*am
    return s*np.minimum(1, tt/0.01)*np.minimum(1, (dur - tt)/0.04)*0.16
for t in (0.0, 1.44, 2.88): place(y, st(lp(whistle(), 7000), 0.003), t)
# טיפות אחרי המקלחת: גלי סינוס קצרים עם גלישה למעלה
for t, f in [(3.52, 1400), (3.71, 1800), (3.84, 1250), (4.02, 2000), (4.17, 1600)]:
    n = int(0.09*SR); tt = np.arange(n)/SR
    d = np.sin(2*np.pi*np.cumsum(f*(1 + 1.8*tt/0.09))/SR)*np.exp(-tt/0.025)*0.12
    place(y, st(d, 0.002), t)
# "רעד" – בס טרמולו חלש 3.55–4.30
n = int(0.75*SR); tt = np.arange(n)/SR
sh = np.sin(2*np.pi*hz('E1')*tt)*(0.5 + 0.5*np.sin(2*np.pi*11*tt))*np.minimum(1, tt/0.1)*np.minimum(1, (0.75 - tt)/0.2)*0.10
place(y, st(sh), 3.55)
y = loopfold(y, D)
y = master(y, -14.0, ceil=-2.0, circular=True)
sf.write(f'{out}/C69-january-workout.wav', y, SR, subtype='PCM_24'); print('C69', len(y)/SR, stats(y))
