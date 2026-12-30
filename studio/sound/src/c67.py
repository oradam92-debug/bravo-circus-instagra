# נדב · 30.12 · קיו מקורי חדש (לא נוגן מעולם)
# C67 "סצנה מסרט" – פסקול קולנועי ב-6/8 (E♭ מז׳ור, שמינית = 0.20 ש׳, תיבה = 1.20 ש׳) ל-tt-movie-scene.
# קרן יער סולו (שירה) + אבוב שעונה, מעל ארפג׳ פסנתר 6/8 ומיתרים; תוף טימפני מתעצם אל "כותרת הסרט" ב-6.00
# (טוטי: 3 קרני יער באוקטבות, מיתרים, טימפני, מצילה מתנפחת), ואז אבוב ופסנתר רכים על השאלה, ו-B♭ שמחזיר ל-E♭ של הפתיחה.
# קאטים בסרטון: 2.40 · 4.80 · 7.20 (כולם על תחילת תיבה). אורך 9.60 ש׳ (8 תיבות), לולאה חלקה.
import sys; sys.path.insert(0, '/tmp/sound')
from lib import *
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sound/work'
E8 = 0.20; BAR = 1.20; D = 9.60
m = pm.PrettyMIDI(initial_tempo=100)
pno = inst(0, name='piano'); strg = inst(48, name='strings'); strg2 = inst(49, name='strings2')
horn = inst(60, name='horn'); horns = inst(60, name='horns'); oboe = inst(68, name='oboe')
timp = inst(47, name='timpani'); cello = inst(42, name='cello'); harpi = inst(46, name='harp')
for i in (pno, strg, strg2, horn, horns, oboe, timp, cello, harpi): m.instruments.append(i)
cc(horn, 91, 70); cc(oboe, 91, 70); cc(strg, 91, 80); cc(pno, 91, 60)
# אקורדים לכל תיבה (שורש בבס, צלילי אקורד לארפג׳)
CH = [('Eb2', ['Eb3', 'Bb3', 'G4', 'Bb4']), ('Ab1', ['Ab2', 'Eb3', 'C4', 'Eb4']),
      ('C2', ['C3', 'G3', 'Eb4', 'G4']), ('Ab1', ['Ab2', 'Eb3', 'C4', 'Bb3']),
      ('F2', ['F2', 'C3', 'Ab3', 'Eb4']), ('Eb2', ['Eb3', 'Bb3', 'G4', 'Bb4']),
      ('Ab1', ['Ab2', 'Eb3', 'C4', 'G4']), ('Bb1', ['Bb2', 'F3', 'D4', 'Ab4'])]
for k, (b, ns) in enumerate(CH):
    t0 = k*BAR
    soft = k in (0, 1, 6, 7)
    # פסנתר 6/8: שורש, ואז ארפג׳ עולה-יורד בשמיניות
    pat = [b, ns[0], ns[1], ns[2], ns[3], ns[2]]
    for j, p in enumerate(pat):
        add(pno, p, t0 + j*E8, E8*(2.6 if j == 0 else 1.3), (58 if soft else 66) - (6 if j else 0))
    # מיתרים – אקורד מתמשך, נכנסים בפיאניסימו ומתעצמים לקראת הכותרת
    sv = {0: 38, 1: 44, 2: 52, 3: 60, 4: 72, 5: 98, 6: 50, 7: 44}[k]
    for p in ns[1:]: add(strg, p, t0, BAR, sv)
    add(cello, b if pretty_midi_note(b) >= 36 else pretty_midi_note(b) + 12, t0, BAR, sv + 6)
# סוויפ של נבל לפני הכותרת ובכניסת השאלה
for j, p in enumerate(['Eb4', 'G4', 'Bb4', 'C5', 'Eb5', 'F5', 'G5', 'Bb5']): add(harpi, p, 5.60 + j*0.05, 0.8, 70)
for j, p in enumerate(['Ab5', 'Eb5', 'C5', 'Ab4', 'Eb4']): add(harpi, p, 7.20 + j*0.06, 0.9, 52)
# קרן יער – המלודיה (תיבות 0–1), אבוב עונה (2–3), קרן עולה (4), טוטי (5)
MEL_H = [('Bb3', 0.40, 0.4), ('Eb4', 0.80, 0.6), ('F4', 1.40, 0.2), ('G4', 1.60, 0.4), ('Bb4', 2.00, 0.4), ('Ab4', 2.20, 0.2)]
for p, s, d in MEL_H: add(horn, p, s, d*0.98, 84)
MEL_O = [('G5', 2.40, 0.6), ('F5', 3.00, 0.2), ('Eb5', 3.20, 0.2), ('D5', 3.40, 0.2), ('Eb5', 3.60, 0.4), ('C5', 4.00, 0.2), ('Bb4', 4.20, 0.6)]
for p, s, d in MEL_O: add(oboe, p, s, d*0.97, 78)
MEL_H2 = [('C4', 4.80, 0.4), ('Eb4', 5.20, 0.2), ('F4', 5.40, 0.2), ('Ab4', 5.60, 0.2), ('Bb4', 5.80, 0.2)]
for p, s, d in MEL_H2: add(horn, p, s, d*0.98, 92)
for p in ['Eb3', 'Bb3', 'Eb4', 'G4', 'Bb4']: add(horns, p, 6.00, 1.15, 108)        # כותרת: אקורד קרניים
for p, s, d in [('Eb5', 6.00, 0.6), ('D5', 6.60, 0.2), ('Eb5', 6.80, 0.4)]: add(strg2, p, s, d, 100)
# השאלה: אבוב רך + הד של הקרן
for p, s, d in [('C5', 7.40, 0.4), ('Bb4', 7.80, 0.2), ('Ab4', 8.00, 0.4), ('G4', 8.60, 0.4), ('F4', 9.00, 0.4)]: add(oboe, p, s, d*0.97, 60)
for p, s, d in [('D4', 8.80, 0.4), ('F4', 9.20, 0.4)]: add(horn, p, s, d, 58)
# טימפני: מכה בכל קאט, רול מ-4.80 עד הכותרת
for t, v in [(0.0, 60), (2.40, 64), (7.20, 50)]: add(timp, 'Eb2', t, 0.8, v)
tt = 4.80
while tt < 5.98:
    add(timp, 'Bb1', tt, 0.08, int(40 + 70*(tt - 4.80)/1.2)); tt += 0.05
add(timp, 'Eb2', 6.00, 1.0, 120)
x = render(m, gain=0.55)
N = int(D*SR); y = np.zeros((max(len(x), N) + SR, 2)); y[:len(x)] += x
# מצילה מתנפחת (רעש מסונן, סינתזה) אל הכותרת + חבטה רכה
n = int(1.2*SR); tt_ = np.arange(n)/SR
sw = hpf(rng.standard_normal(n), 3500)*(tt_/1.2)**2.5*0.10
place(y, st(sw), 4.80)
k = kick(0.9, 42)*0.45; place(y, st(k), 6.00)
n2 = int(1.8*SR); t2 = np.arange(n2)/SR
cr = hpf(rng.standard_normal(n2), 3000)*np.exp(-t2/0.5)*0.10; place(y, st(cr), 6.00)   # זנב המצילה אחרי החבטה
y = loopfold(y, D)
y = master(y, -14.0, ceil=-2.0, circular=True)
sf.write(f'{out}/C67-movie-scene.wav', y, SR, subtype='PCM_24'); print('C67', len(y)/SR, stats(y))
