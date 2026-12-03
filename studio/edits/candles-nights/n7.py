"""נר שביעי (סבב 2) – צורה: "פריז ושובל אור". שבעה רגעי שיא מהמופע: כל אחד רץ, קופא בשיא,
ושובל אור מקיף את האמן בטבעת (החצי האחורי עמום ודק – תחושת עומק), ואז עף למעלה ו"מרים" את השוט הבא מלמטה.
המוזיקה עמומה (low-pass) בזמן שהזמן עומד. הסגיר: על רקע כהה השובל מצייר חנוכייה בציור אור (light painting),
שבעת האורות שנאספו חוזרים ומדליקים את 7 הנרות הימניים + השמש. לוגו וברכה.
בלי מאחורי הקלעים, בלי הבזק לבן, בלי חנוכייה תלת מימד.
Usage: python3 n7.py OUT_SILENT.mp4 TIMELINE.json"""
import json, sys
import numpy as np, cv2
sys.path.insert(0, '/home/claude/bravo-circus-instagra/studio/edits/candles-nights')
from lib import *

OUT, TLP = sys.argv[1], sys.argv[2]
V1, V3 = 'studio/real/bravo_v01.mov', 'studio/real/bravo_v03.mov'
# (מקור, התחלה, קפיאה, מרכז הטבעת, רדיוסים, הטיה, מה רואים)
SH = [(V3, 15.96, 16.60, (560, 1060), (380, 110), -6, 'אמנית בחבלים באור ורוד – שפגט באוויר'),
      (V1, 49.40, 49.92, (500, 1100), (260, 90), 6, 'אמנית אוויר תלויה הפוך'),
      (V3, 10.96, 11.44, (260, 960), (250, 100), -24, 'המעופף הצהוב נזרק מהקרש'),
      (V1, 27.30, 27.80, (680, 600), (270, 110), 6, 'אמנית בשק רשת מתנדנד'),
      (V3, 3.36, 3.80, (520, 1120), (260, 90), -10, 'אמנית על הבדים מול השער'),
      (V1, 52.80, 53.60, (400, 760), (230, 95), -14, 'סלטה לאחור מול שלט קרקס החלומות'),
      (V1, 38.16, 38.60, (480, 930), (330, 110), -8, 'ג\'אגלר בלבן, כדור באוויר')]
PLAY_SP = 0.8; FREEZE = 1.2; RING = 0.75; UP = 0.30
SEG = []; t = 0.0
for src, a, fz, c, r, tilt, note in SH:
    fr = clip8(src, a, fz + 0.04)
    n_play = int(round((fz - a) / PLAY_SP * FPS))
    SEG.append(dict(src=src, a=a, fz=fz, c=c, r=r, tilt=tilt, note=note, fr=fr, t0=t, t_fz=t + n_play / FPS, n_play=n_play))
    t = t + n_play / FPS + FREEZE
for i, s in enumerate(SEG): s['t1'] = SEG[i + 1]['t0'] if i + 1 < len(SEG) else s['t_fz'] + FREEZE
T_CLOSE = SEG[-1]['t1']; TOTAL = round(T_CLOSE + 6.8, 2); NT = int(TOTAL * FPS)
print('segments', [(round(s['t0'], 2), round(s['t_fz'], 2)) for s in SEG], 'close', T_CLOSE, 'total', TOTAL)

def seg_frame(s, t):
    """פריים השוט בזמן t (הילוך ×0.8 עד הקפיאה, ואז פריים קפוא עם גרייד ודחיפה איטית)."""
    if t < s['t_fz']:
        k = min(int((t - s['t0']) * FPS * PLAY_SP), len(s['fr']) - 1); return f32(s['fr'][k]), 0.0
    q = ramp(t, s['t_fz'], 0.25); im = f32(s['fr'][-1])
    g = im.mean(2, keepdims=True); im = (im * (1 - 0.45 * q) + g * 0.45 * q) * (1 - 0.22 * q)
    z = 1 + 0.05 * smooth(ramp(t, s['t_fz'], FREEZE)); cx, cy = s['c']
    return zoom_about(im, z, cx, cy, False), q

def ell(s, th, z=1.0):
    cx, cy = s['c']; rx, ry = s['r']; a = np.deg2rad(s['tilt'])
    x, y = rx * np.cos(th) * z, ry * np.sin(th) * z
    return cx + x * np.cos(a) - y * np.sin(a), cy + x * np.sin(a) + y * np.cos(a)

def glow_poly(img, pts, ws, alphas, col=(1.0, 0.78, 0.42), sig=(2.0, 10.0), gain=(1.3, 0.9)):
    lay = np.zeros((H, W), np.float32)
    for (p0, p1, w, a) in zip(pts[:-1], pts[1:], ws, alphas):
        cv2.line(lay, (int(p0[0] * 4), int(p0[1] * 4)), (int(p1[0] * 4), int(p1[1] * 4)), float(a), max(1, int(w)), cv2.LINE_AA, shift=2)
    g = cv2.GaussianBlur(lay, (0, 0), sig[0]) * gain[0] + cv2.GaussianBlur(lay, (0, 0), sig[1]) * gain[1]
    return np.clip(img + g[..., None] * np.array(col, np.float32), 0, 1)

def orb_state(s, t):
    """מצב הכדור בשוט s: טבעת (θ) ← עלייה. מחזיר רשימת נקודות זנב + מיקום הראש, או None."""
    d = t - s['t_fz'] - 0.12
    if d < 0: return None
    if d < RING:
        p = smooth(d / RING); th_head = -np.pi / 2 + p * 2.4 * np.pi
        ths = np.linspace(max(-np.pi / 2, th_head - 1.9 * np.pi), th_head, 90)
        return [ell(s, th) for th in ths], ths, ell(s, th_head)
    u = (d - RING) / UP
    if u > 1.6: return None
    th_head = -np.pi / 2 + 2.4 * np.pi; hx, hy = ell(s, th_head)
    ex, ey = hx + 120, -150; p = smooth(min(u, 1))
    head = (hx + (ex - hx) * p, hy + (ey - hy) * p)
    ths = np.linspace(th_head - 1.6 * np.pi * (1 - p), th_head, 50)
    tail = [ell(s, th) for th in ths] + [(hx + (ex - hx) * q, hy + (ey - hy) * q) for q in np.linspace(0, p, 20)]
    return tail, None, head

# ציור האור של החנוכייה (הסגיר)
Y0, BASE = 905, 1250
R = [78, 156, 234, 312]
def menorah_path():
    P = []
    for r in R[::-1]:     # קשתות (חצי עיגול תחתון), מבחוץ פנימה
        P.append([(540 + r * np.cos(a), Y0 + r * np.sin(a)) for a in np.linspace(0, np.pi, 60)])
    P.append([(540, Y0 - 70), (540, BASE - 40)])                       # גבעול + שמש
    P.append([(540 + 150 * np.cos(a), BASE - 10 + 28 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 60)])   # בסיס
    P.append([(540 + 60 * np.cos(a), BASE - 40 + 12 * np.sin(a)) for a in np.linspace(np.pi, 2 * np.pi, 20)])
    cups = []
    for r in R[::-1]:
        for sx in (-1, 1):
            x = 540 + sx * r; P.append([(x - 22, Y0 - 2), (x + 22, Y0 - 2)]); cups.append((x, Y0 - 6))
    P.append([(540 - 22, Y0 - 72), (540 + 22, Y0 - 72)])
    return P, sorted(cups, key=lambda c: -c[0])
MP, CUPS = menorah_path()
seglen = [sum(np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p[:-1], p[1:])) for p in MP]; TL_ = sum(seglen)
def draw_menorah(img, prog, a=1.0):
    """prog 0..1 – כמה מהציור כבר צויר. מחזיר גם את מיקום ראש המכחול."""
    L = prog * TL_; head = None; acc = 0
    for p, sl in zip(MP, seglen):
        if L <= acc: break
        take = min(1.0, (L - acc) / sl); n = max(2, int(len(p) * take))
        pts = p[:n]
        if take < 1:
            pts = p[:n - 1] + [p[n - 1]]
        img = glow_poly(img, pts, [3] * len(pts), [0.75 * a] * len(pts), sig=(1.6, 8.0), gain=(1.2, 0.7))
        head = pts[-1]; acc += sl
    return img, head

T_TITLE = text_rgba('נר שביעי', 150, *GOLD, glow=22); T_TITLE2 = text_rgba('של חנוכה', 96)
TX1 = block(['רגע אחד באוויר –', 'נשמר באור'], 88)
TX2 = block(['שבעה רגעים –', 'שבעה נרות'], 88)
GREET = block(['חג אורים שמח'], 92, *GOLD, glow=16); YEAR = text_rgba('חנוכה 2026', 54)
LG = Logo(600)

enc = Enc(OUT)
T_PAINT0, T_PAINT1 = T_CLOSE + 0.35, T_CLOSE + 2.35
T_LIGHT = [T_PAINT1 + 0.15 + 0.2 * i for i in range(8)]   # השמש, ואז 7 הנרות מימין לשמאל
for f in range(NT):
    t = f / FPS
    i = max(j for j, s in enumerate(SEG) if s['t0'] <= t) if t < T_CLOSE else len(SEG) - 1
    s = SEG[i]; img, q = seg_frame(s, t)
    # מעבר: הכדור עולה ומרים את השוט הבא מלמטה (מה שמתחת לראש הכדור = השוט הבא)
    st = orb_state(s, t)
    if i + 1 < len(SEG) and st is not None and t >= s['t_fz'] + 0.12 + RING:
        nx = SEG[i + 1]; hy = st[2][1]
        if t >= nx['t0'] - 1e-6: pass
        else:
            nimg = f32(nx['fr'][0]); cut = int(np.clip(hy, 0, H))
            m = np.clip((yy[:, :1] - hy) / 60.0, 0, 1)[..., None]
            img = img * (1 - m) + nimg * m
    if t >= T_CLOSE:   # סגיר: השוט האחרון מחשיך
        img = img * (1 - 0.82 * smooth(ramp(t, T_CLOSE - 0.2, 0.6)))
    # שובל האור
    for j in (i - 1, i):
        if j < 0: continue
        st = orb_state(SEG[j], t)
        if st is None: continue
        tail, ths, head = st; n = len(tail)
        ws, als = [], []
        for k in range(n - 1):
            fade = (k + 1) / n
            front = 1.0 if ths is None else (0.5 + 0.5 * np.sin(ths[k]))        # החצי הקדמי (למטה) – עבה ובהיר
            ws.append(3 + 10 * fade * (0.35 + 0.65 * front)); als.append(min(1, fade * 1.3) * (0.3 + 0.7 * front))
        img = glow_poly(img, tail, ws, als, sig=(2.5, 14.0), gain=(1.5, 1.3))
        img = glow_dots(img, [(head[0], head[1], 9, 1.0)], (1.0, 0.85, 0.55), sigma=10, gain=2.2)
    # ציור החנוכייה
    if t >= T_PAINT0:
        img, head = draw_menorah(img, smooth(ramp(t, T_PAINT0, T_PAINT1 - T_PAINT0)))
        if head is not None and t < T_PAINT1:
            img = glow_dots(img, [(head[0], head[1], 9, 1.0)], (1.0, 0.85, 0.55), sigma=10, gain=2.2)
        fl = [(540, Y0 - 76)] + CUPS[:7]; FL = []
        for k, (x, y) in enumerate(fl):
            tl = T_LIGHT[k]
            if t < tl - 0.3: continue
            if t < tl:   # כדור יורד מלמעלה אל הכוס
                p = smooth((t - (tl - 0.3)) / 0.3); oy = -60 + (y - 20 + 60) * p
                img = glow_dots(img, [(x, oy, 8, 1.0)], (1.0, 0.85, 0.55), sigma=10, gain=2.0)
            else:
                FL.append((x, y, 0.9, min(1, (t - tl) / 0.15)))
                img = sparks(img, x, y - 30, t - tl, 40 + k, n=14, spd=200)
        img = flames(img, FL, t)
    # טקסטים
    a = 1 - ramp(t, 1.15, 0.3)
    if a > 0:
        band = np.exp(-((yy[:, :1] - 410) / 150) ** 2)[..., None] * 0.5 * a; img = img * (1 - band)
        place(img, T_TITLE, 540, 345, a, 'title'); place(img, T_TITLE2, 540, 468, a, 'title2')
    a = min(ramp(t, SEG[1]['t_fz'] + 0.1, 0.25), 1 - ramp(t, SEG[3]['t0'] - 0.1, 0.2)); place(img, TX1, 540, 1420, a, 'tx1')
    a = min(ramp(t, SEG[-1]['t_fz'] + 0.1, 0.25), 1 - ramp(t, T_CLOSE + 0.1, 0.2)); place(img, TX2, 540, 1420, a, 'tx2')
    if t >= T_LIGHT[-1]:
        tc = t - T_LIGHT[-1]
        LG.draw(img, 300, smooth(ramp(tc, 0.3, 0.5)), smooth(ramp(tc, 0.5, 0.5)))
        yt, yb, _, _ = ink(YEAR); Y_Y = 1495 - yb; gt, gb, _, _ = ink(GREET); G_Y = Y_Y + yt - 14 - gb
        place(img, GREET, 540, G_Y + GREET.height // 2, smooth(ramp(tc, 0.7, 0.5)), 'greet')
        place(img, YEAR, 540, Y_Y + YEAR.height // 2, smooth(ramp(tc, 0.9, 0.5)), 'year')
    enc.write(img)
enc.close(); ok = check_safe()
# מוזיקה: v01 מ-33.0; בזמן קפיאה – low-pass (הזמן עומד), בריצה – פתוח
S0 = 33.0; bed = []; cur = 0.0
for s in SEG:
    bed.append([S0 + cur, S0 + s['t_fz'] + 0.05, cur, 0.95, '']); bed.append([S0 + s['t_fz'], S0 + s['t1'] + 0.05, s['t_fz'], 0.95, 'lp']); cur = s['t1']
bed.append([S0 + cur, S0 + TOTAL, cur, 0.95, ''])
sfx = [['hit', s['t_fz'], 0.35] for s in SEG] + [['whoosh:0.9', s['t_fz'] + 0.12 + RING * 0.6, 0.16] for s in SEG] + \
      [['whoosh:0.4', s['t_fz'] + 0.12 + RING + 0.2, 0.14] for s in SEG] + [['riser:1.8', T_PAINT1, 0.12]] + \
      [['ding:' + str(f_), T_LIGHT[k], 0.10] for k, f_ in enumerate([1047, 1175, 1319, 1397, 1568, 1760, 1976, 2093])]
json.dump({'fps': FPS, 'total_frames': NT, 'night': 7, 'close': T_CLOSE, 'safe_ok': ok,
           'cuts': [s['t0'] for s in SEG[1:]] + [s['t_fz'] for s in SEG] + [T_CLOSE, T_PAINT1] + T_LIGHT,
           'audio': {'bed': bed, 'sfx': sfx, 'fade_end': 0.6},
           'seq': [[s['src'], s['a'], s['fz'], s['note']] for s in SEG]}, open(TLP, 'w'), indent=1, ensure_ascii=False)
