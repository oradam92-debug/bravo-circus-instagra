"""נר חמישי (סבב 2) – צורה: "אלבום שמתעורר". תמונות הסטילס של Alena נוחתות אחת על השנייה כמו בסטופ-מושן
(תנועה ב-12.5 תמונות לשנייה, רעד קטן), וכל תמונה "חיה": זום/פאן איטי בתוך המסגרת, אורות במה שמהבהבים, אבק אור.
בכל נחיתה – ניצוצות בפינה. הכרטיס האחרון הוא החנוכייה (Blender, ‏n5): הנר החמישי נדלק בתוך התמונה.
הסגיר: הכרטיס האחרון מתיישר ומתקרב, הלוגו מעליו והברכה כתובה על השוליים הלבנים של התמונה.
בלי מאחורי הקלעים, בלי צילום וידאו, בלי הבזקים, בלי דחיפה אל להבה.
Usage: python3 n5.py OUT_SILENT.mp4 TIMELINE.json"""
import json, sys
import numpy as np, cv2
sys.path.insert(0, '/home/claude/bravo-circus-instagra/studio/edits/candles-nights')
from lib import *

OUT, TLP = sys.argv[1], sys.argv[2]
S0, TEMPO = 19.0, 1.06                     # מיכל: v01 ‏19.0→ ב-×1.06 (מקפיץ, סטופ-מושן)
BT = [round((b - S0) / TEMPO, 3) for b in beats(S0, 42)]
PH_W, PH_H, BRD, BOT = 640, 900, 22, 100   # חלון התמונה + שוליים (פולארויד)
CW, CH = PH_W + 2 * BRD, PH_H + BRD + BOT
# (שם הקובץ, מרכז החיתוך cx, cy, מה רואים)
PH = [('acro-flip', 0.45, 0.55, 'אמנית בשמלה כחולה מרימה נוצה באלומה'),
      ('aerial-net-orb', 0.5, 0.35, 'אמנית ברשת אוויר עם כדור אור, מול השער'),
      ('ahinoam-feather', 0.5, 0.45, 'אקרובטים בסלטה מעל זירת המצפן'),
      ('juggler-table', 0.5, 0.42, 'ג\'אגלר מעל שולחן אור ירוק'),
      ('silks-dreamcatcher', 0.5, 0.3, 'אמנית על הבדים מעל השער'),
      ('ahinoam-blue-dreamcatcher', 0.5, 0.55, 'שתי אמניות מול השער הגדול')]
NC = len(PH) + 1
LAND = [0.0] + [BT[2 + 3 * i] for i in range(NC - 1)]     # נחיתה על כל ביט שלישי
T_H = LAND[-1]                                            # כרטיס החנוכייה
T_CLOSE = T_H + 2.4
TOTAL = round(T_CLOSE + 3.9, 2); NT = int(TOTAL * FPS)
ANG = [-4.5, 5.0, -3.0, 6.0, -5.5, 3.5, -2.0]
CX = [540, 560, 520, 566, 512, 548, 540]; CY = [1010, 1000, 1020, 996, 1016, 1004, 1000]
FROM = [(1500, 900), (-500, 1000), (540, -700), (1560, 1150), (-520, 860), (540, 2500), (1500, 1000)]   # מימין, משמאל, מלמעלה...

photos = [photo(n) for n, *_ in PH]
hi = []
for p in photos:
    lum = p.mean(2); hi.append(np.clip((lum - 0.55) / 0.45, 0, 1)[..., None])
bgsrc = cv2.GaussianBlur(cover(photos[2], W, H, 0.5, 0.5, 1.2), (0, 0), 38) * 0.28   # שולחן כהה = השער מטושטש

def card_img(k, t_local):
    """כרטיס k (RGBA float) בזמן t_local מאז נחיתתו."""
    card = np.zeros((CH, CW, 4), np.float32); card[..., :3] = (0.96, 0.94, 0.89); card[..., 3] = 1
    if k < len(PH):
        _, cx, cy, _ = PH[k]; pr = np.clip(t_local / 3.0, 0, 1)
        z = 1.04 + 0.10 * pr; cxx = cx + (0.03 if k % 2 else -0.03) * pr
        win = cover(photos[k], PH_W, PH_H, cxx, cy, z)
        hm = cover(hi[k], PH_W, PH_H, cxx, cy, z)[..., None] if hi[k].ndim == 3 else None
        fl = 0.16 * (0.5 + 0.5 * np.sin(t_local * 9.0 + k)) * (0.6 + 0.4 * np.sin(t_local * 23.0))   # אורות במה מהבהבים
        win = np.clip(win * (1 + fl * hm), 0, 1)
        rng = np.random.default_rng(k * 100 + int(t_local * 12.5))      # אבק אור, מתעדכן בקצב סטופ-מושן
        lay = np.zeros((PH_H, PH_W), np.float32)
        for _ in range(14):
            x = rng.uniform(0, PH_W); y = (rng.uniform(0, PH_H) - t_local * 60) % PH_H
            cv2.circle(lay, (int(x), int(y)), int(rng.uniform(1, 3)), float(rng.uniform(0.3, 0.9)), -1, cv2.LINE_AA)
        win = np.clip(win + cv2.GaussianBlur(lay, (0, 0), 2.2)[..., None] * np.array([1, .85, .6]) * 1.4, 0, 1)
    else:
        x = 1 + min(32, t_local * 25 / 2.0)                               # Blender n5: פריים 1→33 (ההצתה בפריים 8), חצי מהירות
        if t_local * 12.5 + 1 > 33: x = 16 + (33 - 16) * (0.5 + 0.5 * np.sin((t_local - 2.56) * 1.3 - np.pi / 2))
        h3 = hanukkiah_blend(5, min(x, 33))
        win = cover(h3, PH_W, PH_H, 0.5, 0.40, 1.28)
    card[BRD:BRD + PH_H, BRD:BRD + PH_W, :3] = win
    return card

def pose(k, t):
    """מיקום הכרטיס k בזמן t (סטופ-מושן: הזמן מקוונטט ל-12.5fps)."""
    tq = np.floor(t * 12.5) / 12.5; d = tq - LAND[k] + 0.36
    if d < 0: return None
    p = min(d / 0.36, 1.0); e = 1 - (1 - p) ** 3 + (0.06 * np.sin(p * np.pi) if p < 1 else 0)   # עם קפיצה קטנה
    fx, fy = FROM[k]; cx = fx + (CX[k] - fx) * e; cy = fy + (CY[k] - fy) * e
    ang = ANG[k] + (18 if k % 2 else -18) * (1 - e)
    rng = np.random.default_rng(int(tq * 12.5) * 7 + k)                # רעד סטופ-מושן
    jit = 1.6 if p >= 1 else 0
    return cx + rng.normal(0, jit), cy + rng.normal(0, jit), ang + rng.normal(0, 0.25 * jit / 1.6), p

T_TITLE = text_rgba('נר חמישי', 150, *GOLD, glow=22); T_TITLE2 = text_rgba('של חנוכה', 96)
TX1 = block(['תמונות מהמופע', 'מתעוררות לחיים'], 88)
TX2 = block(['ובסוף האלבום –', 'חמישה נרות דולקים'], 88)
GREET = block(['חג אורים שמח'], 74, (92, 40, 120), (58, 22, 84)); YEAR = text_rgba('חנוכה 2026', 50, *GOLD)
LG = Logo(600)
pile = bgsrc.copy(); pile_n = 0
enc = Enc(OUT); cuts = []
for f in range(NT):
    t = f / FPS
    # הערמה: כרטיסים שכבר נחתו ונגמרו – נאפים לרקע (מעומעמים קצת)
    while pile_n < NC - 1 and LAND[pile_n + 1] + 1.2 <= t:
        c = card_img(pile_n, LAND[pile_n + 1] + 1.2 - LAND[pile_n]); cx, cy, an, _ = pose(pile_n, LAND[pile_n + 1] + 1.2)
        cv = warp_rgba(c, an, 0.92, cx, cy); cv[..., :3] *= 0.72; over(pile, cv); pile_n += 1
    img = pile.copy()
    for k in range(pile_n, NC):
        ps = pose(k, t)
        if ps is None: continue
        cx, cy, an, p = ps; sc = 0.92
        if k == NC - 1 and t >= T_CLOSE:   # סגיר: הכרטיס מתיישר ומתקרב
            q = smooth(ramp(t, T_CLOSE, 1.2)); an = an * (1 - q); sc = 0.92 + 0.06 * q; cy = cy + (1020 - cy) * q; cx = cx + (540 - cx) * q
        c = card_img(k, max(0.0, t - LAND[k]))
        if k == NC - 1 and t >= T_CLOSE:
            g = GREET; ga = smooth(ramp(t, T_CLOSE + 0.8, 0.6))
            arr = np.asarray(g).astype(np.float32) / 255; r0, r1, c0, c1 = ink(g)
            arr = arr[r0 - 6:r1 + 7]; hh, ww = arr.shape[:2]
            gx, gy = CW // 2 - ww // 2, CH - BOT // 2 - hh // 2 - 8
            # הברכה "כתובה" על השוליים: רק הדיו (אלפא מלאה), בלי הצל הכהה של text_rgba
            ink_ = (arr[..., 3:4] > 0.6) * arr[..., 3:4] * ga
            c[gy:gy + hh, gx:gx + ww, :3] = c[gy:gy + hh, gx:gx + ww, :3] * (1 - ink_) + arr[..., :3] * ink_
            if ga > 0.5:   # רוני: גבולות הדיו על המסך (בסוף הסיבוב 0)
                X0 = cx - CW * sc / 2; Y0 = cy - CH * sc / 2
                SAFE.append(('greet', int(X0 + (gx + c0) * sc), int(Y0 + (gy + 6) * sc), int(X0 + (gx + c1) * sc), int(Y0 + (gy + 6 + r1 - r0) * sc)))
        over(img, warp_rgba(c, an, sc, cx, cy))
        if 0 <= t - LAND[k] < 0.9 and k > 0:          # ניצוצות בנחיתה – בפינה העליונה של הכרטיס
            img = sparks(img, cx + (290 if k % 2 == 0 else -290), cy - 440, t - LAND[k], k)
    # הצתת הנר החמישי בתוך כרטיס החנוכייה (פריים 8 ברינדור ← t_local = 7/12.5)
    ti = T_H + 7 / 12.5
    if T_H <= t:
        fxn, fyn = flame_xy(5, 8)
        # הטלה מהרינדור → כרטיס → מסך (בלי סיבוב, קירוב טוב לזווית ‎-2°)
        cxk, cyk, ank, _ = pose(NC - 1, t)
        z = 1.28; s_ = max(PH_W / W, PH_H / H) * z; vx0 = 0.5 * W * s_ - PH_W / 2; vy0 = np.clip(0.40 * H * s_ - PH_H / 2, 0, H * s_ - PH_H)
        px = (fxn * s_ - vx0 + BRD - CW / 2) * 0.92 + cxk; py = (fyn * s_ - vy0 + BRD - CH / 2) * 0.92 + cyk
        if t < T_CLOSE: img = sparks(img, px, py, t - ti, 99, n=34, spd=300)
    # טקסטים
    a = 1 - ramp(t, 1.25, 0.3)
    if a > 0:
        place(img, T_TITLE, 540, 345, a, 'title'); place(img, T_TITLE2, 540, 468, a, 'title2')
    a = min(ramp(t, LAND[1] + 0.1, 0.25), 1 - ramp(t, LAND[4] - 0.3, 0.25)); place(img, TX1, 540, 400, a, 'tx1')
    a = min(ramp(t, LAND[4] + 0.2, 0.25), 1 - ramp(t, T_CLOSE - 0.3, 0.25)); place(img, TX2, 540, 400, a, 'tx2')
    if t >= T_CLOSE:
        tc = t - T_CLOSE
        LG.draw(img, 282, smooth(ramp(tc, 0.5, 0.5)), smooth(ramp(tc, 0.7, 0.5)))
    enc.write(img)
enc.close(); ok = check_safe()
sfx = [['tick', l, 0.5] for l in LAND[1:]] + [['puff', l + 0.02, 0.25] for l in LAND[1:]] + \
      [['strike', T_H + 7 / 12.5 - 0.05, 0.3], ['ding:1319', T_H + 7 / 12.5 + 0.05, 0.12], ['whoosh:0.7', T_CLOSE + 0.2, 0.18]]
json.dump({'fps': FPS, 'total_frames': NT, 'night': 5, 'land': LAND, 'close': T_CLOSE, 'safe_ok': ok,
           'cuts': LAND[1:] + [T_CLOSE],
           'audio': {'bed': [[S0, S0 + TOTAL * TEMPO + 0.3, 0.0, 0.95, f'fast:{TEMPO}']], 'sfx': sfx, 'fade_end': 0.6},
           'photos': [p[0] + ' – ' + p[3] for p in PH]}, open(TLP, 'w'), indent=1, ensure_ascii=False)
print('TOTAL', TOTAL, 'land', LAND, 'close', T_CLOSE)
