# נדב · 2.1.2027 · קיו מקורי חדש (לא נוגן מעולם)
# C70 "IN / OUT" – האוס של מסלול אופנה (runway house, ניינטיז), ‏F מינור, ‏125 BPM (רבע = 0.48 ש׳, תיבה = 1.92 ש׳) ל-tt-in-out-2027.
# קיק ארבע-על-הרצפה, קלאפ על 2 ו-4, האט פתוח על האוף-ביט, בס סינת׳ באוף-ביט, וסטאבים של פסנתר האוס בסינקופה.
# OUT (גרסה אפורה): כל המיקס עובר דרך לואו-פאס "מאחורי הדלת" + באזר נמוך ("לא") – 0.00–1.00 · 2.88–3.84 · 5.76–6.84.
# IN: הפילטר נפתח בבת אחת + צרור קליקים של מצלמות (סינתזה: פלאש של מסלול) – 1.00 · 3.84 · 6.84.
# 8.64–11.52 השאלה: הגרוב ממשיך בלי באזר, סטאבים רכים, ופיל קלאפים ב-11.04 שמחזיר לפתיחה (לולאה). אורך 11.52 ש׳ (6 תיבות).
import sys; sys.path.insert(0, '/tmp/sound')
from lib import *
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sound/work'
Q = 0.48; E = 0.24; S = 0.12; D = 11.52
OUTS = [(0.00, 1.00), (2.88, 3.84), (5.76, 6.84)]
m = pm.PrettyMIDI(initial_tempo=125)
pno = inst(1, name='house piano'); bass = inst(38, name='synth bass'); pad_ = inst(89, name='warm pad')
for i in (pno, bass, pad_): m.instruments.append(i)
cc(pno, 91, 45); cc(bass, 91, 5); cc(pad_, 91, 70)
# אקורדים לכל תיבה: Fm9 – D♭maj7 – E♭6 – Cm7 – Fm9 – D♭maj7 (שאלה: 4–5)
CH = [(['F3', 'Ab3', 'C4', 'Eb4', 'G4'], 'F1'), (['Db3', 'F3', 'Ab3', 'C4'], 'Db2'), (['Eb3', 'G3', 'Bb3', 'C4'], 'Eb2'),
      (['C3', 'Eb3', 'G3', 'Bb3'], 'C2'), (['F3', 'Ab3', 'C4', 'Eb4', 'G4'], 'F1'), (['Db3', 'F3', 'Ab3', 'C4'], 'Db2')]
STAB = [0.0, 0.36, 0.72, 1.20, 1.56]           # סינקופה של האוס (במונחי שמיניות מנוקדות)
for b, (ch, bs) in enumerate(CH):
    t0 = b*1.92; soft = b >= 4
    for s in STAB:
        for p in ch: add(pno, p, t0 + s, 0.16, (70 if soft else 86) + (8 if s == 0 else 0))
    for k in range(4):                           # בס באוף-ביט + אוקטבה
        add(bass, bs, t0 + k*Q + E, E*0.8, 100); add(bass, pretty_midi_note(bs) + 12, t0 + k*Q + E + S, S*0.7, 72)
    for p in ch[:3]: add(pad_, pretty_midi_note(p) + 12, t0, 1.9, 38)
x = render(m, gain=0.55)
N = int(D*SR); y = np.zeros((max(len(x), N) + SR, 2)); y[:len(x)] += x
# תופים (סינתזה)
K, C, H, HO = kick(0.35, 52), clap(0.28), hat(0.05), hat(0.18, open_=True)
for k in range(int(D/Q)):
    t = k*Q
    place(y, st(K*0.9), t)
    if k % 2 == 1 and t < 11.04: place(y, st(C*0.55, 0.004), t)
    place(y, st(HO*0.22, 0.002), t + E)
    place(y, st(H*0.18, 0.001), t + S); place(y, st(H*0.14, 0.001), t + 3*S)
for j, t in enumerate([11.04, 11.16, 11.28, 11.34, 11.40, 11.46]): place(y, st(C*(0.35 + 0.06*j), 0.004), t)   # פיל לפתיחה
# OUT: לואו-פאס על כל המיקס, עם רמפה קצרה
L = lp(y, 380, 4)*1.6
g = np.zeros(len(y))
for a, b in OUTS:
    i0, i1 = int(a*SR), int(b*SR); g[i0:i1] = 1
    r = int(0.015*SR); g[i1:i1 + r] = np.linspace(1, 0, r)
y = y*(1 - g[:, None]) + L*g[:, None]
# באזר "לא" בתחילת כל OUT: שני מרובעים מזויפים נמוכים
def buzzer(dur=0.32):
    n = int(dur*SR); tt = np.arange(n)/SR
    s = np.sign(np.sin(2*np.pi*110*tt)) + 0.8*np.sign(np.sin(2*np.pi*116.5*tt))
    return lp(s, 1800)*np.minimum(1, tt/0.005)*np.minimum(1, (dur - tt)/0.03)*0.055
for a, _ in OUTS: place(y, st(buzzer(), 0.0), a + 0.02)
# IN: צרור קליקים של מצלמות + "פוף" של פלאש
def shutter():
    n = int(0.05*SR); tt = np.arange(n)/SR
    c = hpf(rng.standard_normal(n), 2500)*np.exp(-tt/0.004)*0.35
    c2 = np.zeros(n); k2 = int(0.022*SR); c2[k2:] = hpf(rng.standard_normal(n - k2), 1800)*np.exp(-tt[:n - k2]/0.006)*0.25
    return c + c2
def flash(dur=0.5):
    n = int(dur*SR); tt = np.arange(n)/SR
    return bp(rng.standard_normal(n), 3000, 9000)*np.exp(-tt/0.12)*np.minimum(1, tt/0.003)*0.07
for a in (1.00, 3.84, 6.84):
    place(y, st(flash(), 0.003), a)
    for j, dt in enumerate([0.0, 0.07, 0.16, 0.21, 0.33, 0.41]):
        place(y, st(shutter()*(1 - 0.1*j), 0.002*(j % 3)), a + dt)
y = loopfold(y, D)
y = master(y, -14.0, ceil=-2.0, circular=True)
sf.write(f'{out}/C70-in-out.wav', y, SR, subtype='PCM_24'); print('C70', len(y)/SR, stats(y))
