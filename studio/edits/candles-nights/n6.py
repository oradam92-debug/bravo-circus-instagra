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
SH = [(R + '7326.mov', 1.00, 3.40, 'אמנית על הבד גבוה בערפל, אור מהצד'),
      (R + '7321.mov', 5.80, 8.20, 'אמנית בלבן בערפל סגול'),
      (R + '7325.mov', 4.20, 6.60, 'על הבד עם כדור אור סגול'),
      (R + '7324.mov', 12.00, 14.20, 'צינורות אור לבנים, אמנית על הזירה'),
      (R + '7326.mov', 7.60, 9.60, 'הזרקורים על הרצפה נדלקים')]
CL = [clip8(s, a, b) for s, a, b, _ in SH]
D = [len(c) / FPS for c in CL]
T0 = np.cumsum([0] + D[:-1]).tolist(); T_H = T0[-1] + D[-1]
TOTAL = round(T_H + 4.6, 2); NT = int(TOTAL * FPS)

TINT = [np.array(c, np.float32) for c in ((1.0, 0.93, 0.85), (0.95, 0.88, 1.0), (0.97, 0.88, 1.0), (0.9, 0.95, 1.0), (1.0, 0.92, 0.82))]
def grade(f, k=None):
    """הערפל בחזרות בהיר מאוד – מורידים שחורים ומגבירים ניגודיות כדי שהאור והאמנים יבלטו."""
    g = np.clip((f - 0.16) * 1.45, 0, 1) ** 1.3
    return g * TINT[k] if k is not None else g
def light_target(fr):
    """המקור הבהיר בפריים האחרון: מקסימום הבהירות המטושטשת + הצבע שלו."""
    f = grade(f32(fr)); lum = cv2.GaussianBlur(f.mean(2), (0, 0), 30)
    y, x = np.unravel_index(np.argmax(lum[420:1500, 200:880]), (1080, 680)); y += 420; x += 200   # רוני: לא בקצה (שיקוף בשוליים)
    col = f[max(0, y - 40):y + 40, max(0, x - 40):x + 40].reshape(-1, 3).mean(0)
    col = col / max(col.max(), 1e-3)
    return (float(x), float(y)), np.clip(col * 0.85 + np.array([1.0, 0.8, 0.55]) * 0.15, 0, 1)
TG = [light_target(c[-1]) for c in CL]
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
        (P, col) = TG[k]
        img, (sx, sy) = push(fr, P, u)
        # האור של השוט גדל וממלא את המסך ב-0.45 ש׳ האחרונות
        a_end = smooth(ramp(t, T0[k] + D[k] - 0.32, 0.32))
        img = bloom(img, sx, sy, 110 + 1100 * a_end ** 3, col, 0.12 + 0.88 * a_end ** 2)
        # יציאה מהאור של השוט הקודם (0.4 ש׳ ראשונות)
        if k > 0:
            a_in = 1 - smooth(ramp(t, T0[k], 0.28)); pc = TG[k - 1][1]
            img = bloom(img, 540, 960, 200 + 1100 * a_in ** 3, pc, a_in ** 2)
    else:
        # היציאה מהלהבה של הנר השישי: pull-back מזום 5 אל 1 סביב הלהבה
        tc = t - T_H; u = smooth(min(1, tc / 2.0))
        z = 5.0 ** (1 - u); x = 16 + min(17, tc * 25 * 0.5)
        hh = hanukkiah_blend(6, x)
        tx = 540 + (fxh - 540) * u; ty = 960 + (fyh - 960) * u
        M = np.float32([[z, 0, tx - z * fxh], [0, z, ty - z * fyh]])
        img = cv2.warpAffine(hh, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        a_in = 1 - smooth(ramp(tc, 0, 0.35)); img = bloom(img, 540, 960, 200 + 1100 * a_in ** 3, TG[-1][1], a_in ** 2)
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
        LG.draw(img, 290, smooth(ramp(tc, 1.9, 0.5)), smooth(ramp(tc, 2.1, 0.5)))
        yt, yb, _, _ = ink(YEAR); Y_Y = 1495 - yb; gt, gb, _, _ = ink(GREET); G_Y = Y_Y + yt - 14 - gb
        place(img, GREET, 540, G_Y + GREET.height // 2, smooth(ramp(tc, 2.3, 0.5)), 'greet')
        place(img, YEAR, 540, Y_Y + YEAR.height // 2, smooth(ramp(tc, 2.5, 0.5)), 'year')
    enc.write(img)
enc.close(); ok = check_safe()
S0, TEMPO = 18.4, 0.85
sfx = [['whoosh:1.2', T0[k] + D[k], 0.2] for k in range(len(SH))] + [['riser:1.6', T_H, 0.10], ['ding:1480', T_H + 1.2, 0.12]]
json.dump({'fps': FPS, 'total_frames': NT, 'night': 6, 'close': T_H, 'safe_ok': ok, 'cuts': T0[1:] + [T_H],
           'audio': {'bed': [[S0, S0 + TOTAL * TEMPO + 0.4, 0.0, 0.95, f'harm,slow:{TEMPO}']], 'sfx': sfx, 'fade_end': 0.9},
           'seq': [list(s) for s in SH], 'targets': [[list(p), list(map(float, c))] for p, c in TG]}, open(TLP, 'w'), indent=1, ensure_ascii=False)
