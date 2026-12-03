"""נר שישי (סבב 2) – צורה: "טייק אחד דרך האור". תנועת מצלמה אחת שלא נעצרת: כל שוט נדחף לאט אל מקור האור הבהיר
שבו (זרקור, ערפל מואר, כדור אור), האור גדל וממלא את המסך בצבע שלו (לא לבן), ומתוכו יוצאים לשוט הבא –
כאילו זה צילום אחד. האור השישי הוא הלהבה של הנר החדש: יוצאים ממנה אחורה (pull-back) אל החנוכייה – השמש + 6.
בלי מאחורי הקלעים (רק הבמה בחזרה, בלי קהל), בלי הבזק לבן, בלי מעבר חיתוך רגיל.
Usage: python3 n6.py OUT_SILENT.mp4 TIMELINE.json"""
import json, sys
import numpy as np, cv2
sys.path.insert(0, '/home/claude/bravo-circus-instagra/studio/edits/candles-nights')
from lib import *

OUT, TLP = sys.argv[1], sys.argv[2]
R = 'studio/real/2026-12-03_backstage-IMG_'
SH = [(R + '7324.mov', 2.00, 4.40, 'אמנית בלבן על הזירה החשוכה, כדור אור בידיים'),
      (R + '7325.mov', 4.20, 6.60, 'על הבד עם כדור אור סגול'),
      (R + '7321.mov', 5.80, 8.00, 'אמנית בלבן בערפל סגול'),
      (R + '7324.mov', 13.00, 15.00, 'צינורות אור לבנים, אמנית על הזירה (נר 1: 10.3–12.5)'),
      (R + '7326.mov', 7.60, 9.40, 'הזרקורים על הרצפה נדלקים')]
CL = [clip8(s, a, b) for s, a, b, _ in SH]
D = [len(c) / FPS for c in CL]
T0 = np.cumsum([0] + D[:-1]).tolist(); T_H = T0[-1] + D[-1]
TOTAL = round(T_H + 4.6, 2); NT = int(TOTAL * FPS)

TINT = [np.array(c, np.float32) for c in ((0.95, 0.95, 1.0), (0.97, 0.88, 1.0), (0.95, 0.86, 1.0), (0.9, 0.95, 1.0), (1.0, 0.9, 0.78))]
CRUSH = [0.06, 0.22, 0.26, 0.06, 0.28]   # הערפל בחזרות – כמה להוריד שחורים בכל שוט
def grade(f, k=None):
    """הערפל בחזרות בהיר מאוד – מורידים שחורים ומגבירים ניגודיות כדי שהאור והאמנים יבלטו."""
    c = CRUSH[k] if k is not None else 0.16
    g = np.clip((f - c) / (1 - c) * 1.15, 0, 1) ** 1.35
    return g * TINT[k] if k is not None else g
def light_target(fr):
    """המקור הבהיר בפריים האחרון: מקסימום הבהירות המטושטשת + הצבע שלו."""
    f = grade(f32(fr), K_[0]); lum = cv2.GaussianBlur(f.mean(2), (0, 0), 30)
    y, x = np.unravel_index(np.argmax(lum[420:1500, 200:880]), (1080, 680)); y += 420; x += 200   # רוני: לא בקצה (שיקוף בשוליים)
    col = f[max(0, y - 40):y + 40, max(0, x - 40):x + 40].reshape(-1, 3).mean(0)
    col = col / max(col.max(), 1e-3)
    return (float(x), float(y)), np.clip(col * 0.85 + np.array([1.0, 0.8, 0.55]) * 0.15, 0, 1)
K_ = [0]; TG = []
for k, c in enumerate(CL): K_[0] = k; TG.append(light_target(c[-1]))
TG[0] = ((250.0, 740.0), TG[0][1])   # רוני: בשוט 1 – כדור האור בידיים שלה, לא השטיח
print('targets', [(tuple(int(v) for v in p), tuple(round(float(v), 2) for v in c)) for p, c in TG], 'T_H', T_H, 'total', TOTAL)

def push(img, P, u):
    """u 0..1 – דחיפה אל P: זום 1→2.1, ו-P נע לאט אל מרכז המסך."""
    z = 2.1 ** u; s = smooth(u) * 0.6
    tx = P[0] + (540 - P[0]) * s; ty = P[1] + (960 - P[1]) * s
    M = np.float32([[z, 0, tx - z * P[0]], [0, z, ty - z * P[1]]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), (tx, ty)
def bloom(img, x, y, r, col, a):
    if a <= 0: return img
    g = np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)))[..., None]
    return np.clip(img * (1 - a * np.clip(g * 1.4, 0, 1)) + np.array(col, np.float32) * a * np.clip(g * 1.6, 0, 1), 0, 1)

fxh, fyh = flame_xy(6, 20)
T_TITLE = text_rgba('נר שישי', 150, *GOLD, glow=22); T_TITLE2 = text_rgba('של חנוכה', 96)
TX1 = block(['נכנסים לאור –', 'ויוצאים ממנו'], 88)
TX2 = block(['ומכל אור –', 'נר נוסף'], 88)
GREET = block(['חג אורים שמח'], 92, *GOLD, glow=16); YEAR = text_rgba('חנוכה 2026', 54)
LG = Logo(600)
enc = Enc(OUT)
for f in range(NT):
    t = f / FPS
    if t < T_H:
        k = max(j for j in range(len(SH)) if T0[j] <= t); u = (t - T0[k]) / D[k]
        fr = grade(f32(CL[k][min(int((t - T0[k]) * FPS), len(CL[k]) - 1)]), k)
        if k == 1:   # רוני: ב-7325 יש צלליות של אנשים בחושך בתחתית (צוות/קהל – לא ברור) ← טשטוש + החשכה של 1450–1920, כמו בנר 1
            m = np.clip((yy[:, :1] - 1450) / 120, 0, 1)[..., None]
            fr = fr * (1 - m) + cv2.GaussianBlur(fr, (0, 0), 30) * 0.55 * m
        (P, col) = TG[k]
        img, (sx, sy) = push(fr, P, u)
        # האור של השוט גדל וממלא את המסך ב-0.45 ש׳ האחרונות
        a_end = smooth(ramp(t, T0[k] + D[k] - 0.26, 0.26))
        img = bloom(img, sx, sy, 90 + 800 * a_end ** 3, col, 0.10 + 0.80 * a_end ** 2)   # תמר: לא מסך לבן מלא (זה ההבזק של נר 1)
        # יציאה מהאור של השוט הקודם (0.4 ש׳ ראשונות)
        if k > 0:
            a_in = 1 - smooth(ramp(t, T0[k], 0.22)); pc = TG[k - 1][1]
            img = bloom(img, 540, 960, 150 + 800 * a_in ** 3, pc, 0.85 * a_in ** 2)
    else:
        # היציאה מהלהבה של הנר השישי: pull-back מזום 5 אל 1 סביב הלהבה
        tc = t - T_H; u = smooth(min(1, tc / 2.0))
        z = 5.0 ** (1 - u); x = 16 + min(17, tc * 25 * 0.5)
        hh = hanukkiah_blend(6, x)
        tx = 540 + (fxh - 540) * u; ty = 960 + (fyh - 960) * u
        M = np.float32([[z, 0, tx - z * fxh], [0, z, ty - z * fyh]])
        img = cv2.warpAffine(hh, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        a_in = 1 - smooth(ramp(tc, 0, 0.3)); img = bloom(img, 540, 960, 150 + 800 * a_in ** 3, TG[-1][1], 0.85 * a_in ** 2)
    a = 1 - ramp(t, 1.2, 0.3)
    if a > 0:
        band = np.exp(-((yy[:, :1] - 410) / 150) ** 2)[..., None] * 0.5 * a; img = img * (1 - band)
        place(img, T_TITLE, 540, 345, a, 'title'); place(img, T_TITLE2, 540, 468, a, 'title2')
    a = min(ramp(t, T0[1] + 0.35, 0.25), 1 - ramp(t, T0[2] + 1.6, 0.25))
    if a > 0:
        band = np.exp(-((yy[:, :1] - 1410) / 130) ** 2)[..., None] * 0.45 * a; img = img * (1 - band); place(img, TX1, 540, 1410, a, 'tx1')
    a = min(ramp(t, T0[3] + 0.35, 0.25), 1 - ramp(t, T_H - 0.3, 0.25))
    if a > 0:
        band = np.exp(-((yy[:, :1] - 1410) / 130) ** 2)[..., None] * 0.45 * a; img = img * (1 - band); place(img, TX2, 540, 1410, a, 'tx2')
    if t >= T_H:
        tc = t - T_H
        # תמר: סגיר הפוך מנר 2/3 – הברכה למעלה (מהאור יוצאים אל המילים), הלוגו למטה על ההשתקפות
        place(img, GREET, 540, 330, smooth(ramp(tc, 1.9, 0.5)), 'greet'); place(img, YEAR, 540, 440, smooth(ramp(tc, 2.1, 0.5)), 'year')
        band = np.exp(-((yy[:, :1] - 1330) / 170) ** 2)[..., None] * 0.45 * smooth(ramp(tc, 2.2, 0.5)); img = img * (1 - band)
        LG.draw(img, 1240, smooth(ramp(tc, 2.3, 0.5)), smooth(ramp(tc, 2.5, 0.5)))
    enc.write(img)
enc.close(); ok = check_safe()
S0, TEMPO = 18.4, 0.85
sfx = [['whoosh:1.2', T0[k] + D[k], 0.2] for k in range(len(SH))] + [['riser:1.6', T_H, 0.10], ['ding:1480', T_H + 1.2, 0.12]]
json.dump({'fps': FPS, 'total_frames': NT, 'night': 6, 'close': T_H, 'safe_ok': ok, 'cuts': T0[1:] + [T_H],
           'audio': {'bed': [[S0, S0 + TOTAL * TEMPO + 0.4, 0.0, 0.95, f'harm,slow:{TEMPO}']], 'sfx': sfx, 'fade_end': 0.9},
           'seq': [list(s) for s in SH], 'targets': [[list(p), list(map(float, c))] for p, c in TG]}, open(TLP, 'w'), indent=1, ensure_ascii=False)
