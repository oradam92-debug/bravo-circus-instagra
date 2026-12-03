"""נר שלישי (סבב 2) – צורה: "סופרים איתנו". ספירה על הביט: 1, 2, 3. בכל מספר – הספרה הענקית נפתחת כחלון
ובתוכה השוט הבא, היא גדלה עד שהשוט ממלא את המסך, והספרה נשארת למעלה בזהב. בשורת נרות קטנה (השמש באמצע)
נדלק נר בכל ספירה, מימין לשמאל. ב-3 הספרה נפתחת אל החנוכייה (Blender, ‏n3: השמש + 3 ימניים).
מוזיקה: v01 ‏38.0 ב-×1.1 (קצב של ספירה). בלי מאחורי הקלעים, בלי הבזק, בלי דחיפה אל להבה.
Usage: python3 n3.py OUT_SILENT.mp4 TIMELINE.json"""
import json, sys
import numpy as np, cv2
sys.path.insert(0, '/home/claude/bravo-circus-instagra/studio/edits/candles-nights')
from lib import *

OUT, TLP = sys.argv[1], sys.argv[2]
S0, TEMPO = 38.0, 1.1
BT = [round((b - S0) / TEMPO, 3) for b in beats(S0, 60)]
V1, V3 = 'studio/real/bravo_v01.mov', 'studio/real/bravo_v03.mov'
OPEN = (V3, 7.52, 8.26, 'אמנית בזר פרחים מרימה יד (v03, נקי מטקסט)')
SH = [(V1, 20.20, 21.64, 0.5, 'המים בפסים – ידיים למעלה'),
      (V1, 23.26, 24.90, 0.58, 'רקדנית עם דגל צבעוני'),
      (V1, 51.00, 52.70, 0.6, 'רולה-בולה בפסים')]
NN = len(SH)
# כל ספירה = 5 ביטים; הספירה הראשונה על הביט הראשון אחרי 2.3 ש׳
b0 = next(i for i, b in enumerate(BT) if b >= 2.9)
T_NUM = [BT[b0 + 5 * k] for k in range(NN)]
T_H = BT[b0 + 5 * NN]; TOTAL = round(T_H + 4.8, 2); NT = int(TOTAL * FPS)
print('nums', T_NUM, 'hanukkiah', T_H, 'total', TOTAL)
op = flow_slow(clip8(*OPEN[:3]), 0.25)
CL = [flow_slow(clip8(s, a, b), sp) for s, a, b, sp, _ in SH]   # הילוך איטי באינטרפולציה (לא AI)
MASK = [numeral_mask(str(k + 1)) for k in range(NN)]
NUM = [text_rgba(str(k + 1), 260, *GOLD, glow=26) for k in range(NN)]

def shot(k, t):
    """פריים של שוט k בזמן t (מקומי מאז T_NUM[k])."""
    fr = CL[k]; i = int(max(t, 0) * FPS)
    return f32(fr[min(i, len(fr) - 1)])
def han(t):
    x = 16 + min(17, max(0.0, t) * 25 * 0.5)
    return hanukkiah_blend(3, x)

def numeral_wipe(old, new, mask, p):
    """הספרה גדלה מ-0.3 ל-9 סביב מרכז המסך; בתוכה – new. בסוף – מעבר רך לשוט המלא."""
    s = 0.3 * (30 ** p)
    M = np.float32([[s, 0, 540 - s * 540], [0, s, 960 - s * 960]])
    m = cv2.warpAffine(mask, M, (W, H), flags=cv2.INTER_LINEAR)
    m = np.maximum(m, smooth(np.clip((p - 0.65) / 0.35, 0, 1)))[..., None]
    rim = cv2.GaussianBlur(cv2.Canny((m[..., 0] * 255).astype(np.uint8), 50, 150).astype(np.float32) / 255, (0, 0), 3)[..., None]
    return np.clip(old * (1 - m) + new * m + rim * np.array([1.0, 0.75, 0.35]) * 2.2 * (1 - p), 0, 1)

# שורת הנרות: 9 מקומות, השמש באמצע ומוגבהת. מימין לשמאל: 1–4 מימין לשמש, 5–8 משמאלה.
ROW_Y = 1250; XS = [900 - 90 * j for j in range(9)]
def candle_row(img, n_lit, t, a=1.0):
    if a <= 0: return img
    lay = img.copy()
    for j, x in enumerate(XS):
        top = ROW_Y - (40 if j == 4 else 0)
        cv2.rectangle(lay, (x - 9, top), (x + 9, ROW_Y + 70), (0.93, 0.89, 0.80), -1, cv2.LINE_AA)
    cv2.line(lay, (XS[-1] - 20, ROW_Y + 72), (XS[0] + 20, ROW_Y + 72), (0.85, 0.62, 0.30), 6, cv2.LINE_AA)
    img = img * (1 - a) + lay * a
    lit = [(XS[4], ROW_Y - 40 - 4, 0.75, a)] + [(XS[[0, 1, 2, 3, 5, 6, 7, 8][k]], ROW_Y - 4, 0.75, a * min(1, (t - T_NUM[k]) / 0.12))
                                             for k in range(n_lit)]
    return flames(img, lit, t)

T_TITLE = text_rgba('נר שלישי', 150, *GOLD, glow=22); T_TITLE2 = text_rgba('של חנוכה', 96)
TX0 = block(['סופרים איתנו?'], 96, *GOLD, glow=14)
TX5 = block(['שלושה נרות'], 96, *GOLD, glow=14)
GREET = block(['חג אורים שמח'], 92, *GOLD, glow=16); YEAR = text_rgba('חנוכה 2026', 54)
LG = Logo(600)
enc = Enc(OUT)
for f in range(NT):
    t = f / FPS
    k = max([j for j in range(NN) if T_NUM[j] <= t], default=-1)
    if k < 0: cur = f32(op[min(int(t * FPS), len(op) - 1)])          # פתיחה: הבדים, הילוך איטי
    else: cur = shot(k, t - T_NUM[k])
    if k >= 0 and t - T_NUM[k] < 0.5:
        prev = f32(op[-1]) if k == 0 else shot(k - 1, t - T_NUM[k - 1])
        cur = numeral_wipe(prev, cur, MASK[k], smooth((t - T_NUM[k]) / 0.5))
    if t >= T_H:   # 5 נפתח אל החנוכייה
        hh = han(t - T_H); p = smooth(min(1, (t - T_H) / 0.6))
        cur = numeral_wipe(shot(NN - 1, t - T_NUM[NN - 1]), hh, MASK[NN - 1], p) if p < 1 else hh
    img = cur
    # שורת הנרות: מופיעה עם "סופרים איתנו?", נעלמת כשהחנוכייה האמיתית נכנסת
    ra = min(smooth(ramp(t, 1.5, 0.4)), 1 - smooth(ramp(t, T_H, 0.4)))
    if ra > 0:
        band = np.exp(-((yy[:, :1] - (ROW_Y + 20)) / 120) ** 2)[..., None] * 0.45 * ra; img = img * (1 - band)
        img = candle_row(img, k + 1, t, ra)
    # ספרה בזהב למעלה, "קופצת" על הביט
    if k >= 0 and t < T_H + 0.3:
        d = t - T_NUM[k]; sc = 1 + 0.25 * np.exp(-d * 9); a = min(1, d / 0.08) * (1 - ramp(t, T_H, 0.3))
        im = NUM[k].resize((int(NUM[k].width * sc), int(NUM[k].height * sc)), Image.LANCZOS)
        band = np.exp(-((yy[:, :1] - 420) / 170) ** 2)[..., None] * 0.35 * a; img = img * (1 - band)
        place(img, im, 540, 420, a, f'num{k}')
    a = 1 - ramp(t, 1.2, 0.3)
    if a > 0:   # כותרת בשליש התחתון – בפתיחה הפנים של האמנית למעלה
        band = np.exp(-((yy[:, :1] - 1215) / 150) ** 2)[..., None] * 0.55 * a; img = img * (1 - band)
        place(img, T_TITLE, 540, 1150, a, 'title'); place(img, T_TITLE2, 540, 1272, a, 'title2')
    a = min(ramp(t, 1.55, 0.25), 1 - ramp(t, T_NUM[0] - 0.1, 0.2)); place(img, TX0, 540, 1440, a, 'tx0')
    a = min(ramp(t, T_NUM[NN - 1] + 0.15, 0.2), 1 - ramp(t, T_H - 0.1, 0.2)); place(img, TX5, 540, 1440, a, 'tx5')
    if t >= T_H:
        tc = t - T_H
        LG.draw(img, 290, smooth(ramp(tc, 0.9, 0.5)), smooth(ramp(tc, 1.1, 0.5)))
        yt, yb, _, _ = ink(YEAR); Y_Y = 1495 - yb; gt, gb, _, _ = ink(GREET); G_Y = Y_Y + yt - 14 - gb
        place(img, GREET, 540, G_Y + GREET.height // 2, smooth(ramp(tc, 1.3, 0.5)), 'greet')
        place(img, YEAR, 540, Y_Y + YEAR.height // 2, smooth(ramp(tc, 1.5, 0.5)), 'year')
    enc.write(img)
enc.close(); ok = check_safe()
sfx = [['hit', x, 0.30] for x in T_NUM] + [['whoosh:0.5', x + 0.2, 0.14] for x in T_NUM] + \
      [['ding:' + str(fq), x + 0.02, 0.09] for x, fq in zip(T_NUM, [988, 1175, 1319])] + [['boom', T_H, 0.25], ['ding:1568', T_H + 0.6, 0.10]]
json.dump({'fps': FPS, 'total_frames': NT, 'night': 3, 'close': T_H, 'safe_ok': ok, 'cuts': T_NUM + [T_H],
           'audio': {'bed': [[S0, S0 + TOTAL * TEMPO + 0.3, 0.0, 0.95, f'fast:{TEMPO}']], 'sfx': sfx, 'fade_end': 0.6},
           'seq': [list(OPEN)] + [list(s) for s in SH]}, open(TLP, 'w'), indent=1, ensure_ascii=False)
