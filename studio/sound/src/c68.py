# נדב · 31.12 · קיו מקורי חדש (לא נוגן מעולם)
# C68 "החלטות" – פולקה של תזמורת כלי נשיפה ("אום-פה") ב-2/4, ‏G מז׳ור, ‏150 BPM (רבע = 0.40 ש׳, תיבה = 0.80 ש׳) ל-tt-resolutions.
# טובה על ה"אום", אקורדיון על ה"פה", חצוצרה עם עמעם (מלודיה), קלרינט שעונה, וודבלוק; גלוקנשפיל "דינג" על כל החלטה שנכנסת
# (0.30 · 1.60 · 3.20 · 4.80). ב-6.40 (השאלה "איזו החלטה לא תחזיק?") הלהקה נעצרת: משרוקית מחליקה יורדת + טרומבון "וואה-וואה-וואה-וואאה"
# (ההחלטות מתמוטטות), ובתיבה האחרונה טובה וקלרינט מרימים בחזרה אל הפתיחה (לולאה). אורך 8.00 ש׳ (10 תיבות).
import sys; sys.path.insert(0, '/tmp/sound')
from lib import *
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sound/work'
Q = 0.40; E = 0.20; BAR = 0.80; D = 8.00
m = pm.PrettyMIDI(initial_tempo=150)
tuba = inst(58, name='tuba'); acc = inst(21, name='accordion'); tpt = inst(59, name='muted trumpet')
clar = inst(71, name='clarinet'); glk = inst(9, name='glock'); tbn = inst(57, name='trombone')
drum = inst(0, drum=True, name='drums')
for i in (tuba, acc, tpt, clar, glk, tbn, drum): m.instruments.append(i)
cc(tpt, 91, 40); cc(clar, 91, 45); cc(acc, 91, 30); cc(tbn, 91, 50)
# אקורדים לתיבות 0–7 (בתיבות 8–9 – התמוטטות ואז הרמה)
CH = [('G1', 'D2', ['B3', 'D4', 'G4']), ('D2', 'A1', ['A3', 'C4', 'F#4']),
      ('G1', 'D2', ['B3', 'D4', 'G4']), ('C2', 'G1', ['C4', 'E4', 'G4']),
      ('G1', 'D2', ['B3', 'D4', 'G4']), ('E2', 'B1', ['B3', 'E4', 'G4']),
      ('A1', 'E2', ['A3', 'C4', 'E4']), ('D2', 'A1', ['A3', 'C4', 'F#4'])]
for k, (r1, r2, ns) in enumerate(CH):
    t0 = k*BAR
    add(tuba, r1, t0, Q*0.7, 96); add(tuba, r2, t0 + Q, Q*0.7, 88)          # אום (רבע 1 ו-2)
    for j in (1, 3):                                                       # פה – בשמיניות הלא מוטעמות
        for p in ns: add(acc, p, t0 + j*E, E*0.6, 70)
    add(drum, 76, t0, 0.1, 70); add(drum, 77, t0 + Q, 0.1, 58)             # וודבלוק גבוה/נמוך
    add(drum, 42, t0 + E, 0.05, 40); add(drum, 42, t0 + 3*E, 0.05, 40)
# מלודיה – חצוצרה מעומעמת (תיבות 0–3), קלרינט עונה (4–5), חצוצרה+קלרינט באוקטבות (6–7)
MEL = [('D5', 0.0, E), ('B4', 0.2, E), ('G4', 0.4, E), ('B4', 0.6, E), ('A4', 0.8, Q), ('F#4', 1.2, E), ('A4', 1.4, E),
       ('G4', 1.6, E), ('B4', 1.8, E), ('D5', 2.0, E), ('G5', 2.2, E), ('E5', 2.4, Q), ('C5', 2.8, E), ('E5', 3.0, E)]
for p, s, d in MEL: add(tpt, p, s, d*0.85, 88)
CLA = [('B5', 3.2, E), ('A5', 3.4, E), ('G5', 3.6, E), ('D5', 3.8, E), ('E5', 4.0, E), ('G5', 4.2, E), ('B5', 4.4, Q)]
for p, s, d in CLA: add(clar, p, s, d*0.9, 84)
TOG = [('C6', 4.8, E), ('B5', 5.0, E), ('A5', 5.2, E), ('G5', 5.4, E), ('F#5', 5.6, Q), ('E5', 6.0, E), ('F#5', 6.2, E)]
for p, s, d in TOG:
    add(clar, p, s, d*0.9, 88); add(tpt, pretty_midi_note(p) - 12, s, d*0.85, 90)
# "דינג" של גלוקנשפיל על כל החלטה
for t, p in [(0.30, 'G6'), (1.60, 'B6'), (3.20, 'D7'), (4.80, 'G7')]:
    add(glk, p, t, 0.6, 110); add(glk, pretty_midi_note(p) - 12, t, 0.6, 80)
# 6.40 – הכול נעצר. טרומבון "וואה-וואה-וואה-וואאה" (כרומטי יורד) – ההחלטות מתמוטטות
for p, s, d in [('D4', 6.40, 0.26), ('C#4', 6.68, 0.26), ('C4', 6.96, 0.26), ('B3', 7.24, 0.40)]: add(tbn, p, s, d, 92)
add(tuba, 'G1', 7.24, 0.38, 70)
# תיבה אחרונה – הרמה חזרה: טובה עולה + קלרינט אנקרוזיס אל ה-D5 של הפתיחה
for p, s in [('D2', 7.60), ('F#2', 7.80)]: add(tuba, p, s, E*0.8, 84)
for p, s in [('A5', 7.60), ('C6', 7.80)]: add(clar, p, s, E*0.85, 74)
add(drum, 76, 7.60, 0.1, 60); add(drum, 76, 7.80, 0.1, 66)
x = render(m, gain=0.55)
N = int(D*SR); y = np.zeros((max(len(x), N) + SR, 2)); y[:len(x)] += x
# משרוקית מחליקה (סינתזה) יורדת 6.36–7.20, עם ויברטו
n = int(0.84*SR); tt = np.arange(n)/SR
f = 1900*np.exp(-tt*1.35) + 30*np.sin(2*np.pi*9*tt)
ph = 2*np.pi*np.cumsum(f)/SR
sw = (np.sin(ph) + 0.15*np.sin(2*ph))*np.minimum(1, tt/0.03)*np.minimum(1, (0.84 - tt)/0.12)*0.11
place(y, st(bp(sw, 300, 6000), 0.004), 6.36)
y = loopfold(y, D)
y = master(y, -14.0, ceil=-2.0, circular=True)
sf.write(f'{out}/C68-resolutions.wav', y, SR, subtype='PCM_24'); print('C68', len(y)/SR, stats(y))
