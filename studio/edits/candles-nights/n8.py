"""נר שמיני – פינאלה (סבב 2). צורה: "חנוכייה של חלונות".
פתיח קלינג (‏kling_night8.mp4: ‏0–2.0, ואז מ-3.0 – רוני: ב-2.0–2.6 הנר השכן נראה כבוי) – הצתה ולהבה גדולה.
הלהבה מתכווצת והופכת לחלון השמש של חנוכייה מזהב. על כל ביט: רגע אמיתי מהמופע ממלא את המסך לרגע,
ואז "עף" ונכנס ללהבה שלו – חלון בצורת להבה מעל הכוס. 8 חלונות, מימין לשמאל. כשכולם דולקים: מזרקת ניצוצות,
לוגו וברכה. בלי מאחורי הקלעים, בלי הבזק לבן, בלי חנוכייה של Blender (זו הפעם היחידה שהחנוכייה עשויה מחלונות).
Usage: python3 n8.py OUT_SILENT.mp4 TIMELINE.json"""
import json, sys
import numpy as np, cv2
sys.path.insert(0, '/home/claude/bravo-circus-instagra/studio/edits/candles-nights')
from lib import *

OUT, TLP = sys.argv[1], sys.argv[2]
V1, V3 = 'studio/real/bravo_v01.mov', 'studio/real/bravo_v03.mov'
KL = 'studio/edits/candles-nights/kling_night8.mp4'
k1 = clip8(KL, 0.0, 2.0, 'sdr'); k2 = clip8(KL, 3.0, 5.04, 'sdr'); KLF = k1 + k2; T_K = len(KLF) / FPS
T_SH = T_K + 0.9                             # השמש נוחתת
def plan(S0):
    BT = [round(b - S0, 3) for b in beats(S0, 60)]
    bi = next(i for i, b in enumerate(BT) if b >= T_SH + 0.5)
    T_W = [BT[bi + k] for k in range(8)]
    return BT, T_W, T_W[-1] + 0.3
S0 = 24.6                                   # מיכל: S0 נבחר כך שהמכה של v01 ב-35.6 נוחתת כשכל הנרות דולקים
for _ in range(3):
    BT, T_W, T_ALL = plan(S0); S0 = round(S0 + (35.6 - S0 - T_ALL), 2)
BT, T_W, T_ALL = plan(S0)
SH = [(V3, 2.20, 2.85, 'אמן בשחור עם מניפות לד אדומות'),
      (V3, 4.20, 4.85, 'ג\'אגלר באור כחול'),
      (V3, 5.20, 5.85, 'אמן על כדור'),
      (V3, 13.20, 13.85, 'אמנית בכובע קש'),
      (V1, 22.10, 22.75, 'ג\'אגלר באור ירוק'),
      (V1, 29.20, 29.85, 'ליצן הדליים'),
      (V1, 37.05, 37.70, 'הבמה כולה באור אדום'),
      (V1, 54.20, 54.85, 'המעופף הצהוב גבוה מעל הזרקורים')]
CL = [clip8(s, a, b) for s, a, b, _ in SH]
TOTAL = round(T_ALL + 4.8, 2); NT = int(TOTAL * FPS)
print('S0', S0, 'T_K', T_K, 'windows', T_W, 'all', T_ALL, 'total', TOTAL)

# גאומטריה: כוסות בגובה CUP_Y, ‏x = 540 ± 105·j; השמש באמצע, גבוהה יותר
CUP_Y = 1000; SP = 105; WWIN, HWIN = 90, 180
XS = [540 + SP * j for j in (4, 3, 2, 1, -1, -2, -3, -4)]   # הסדר: מימין לשמאל
SHX, SHY = 540, CUP_Y - 70
def flame_mask(w, h):
    m = np.zeros((h, w), np.float32); pts = []
    for a in np.linspace(0, np.pi, 40): pts.append((w / 2 + (w / 2 - 2) * np.cos(a), h * 0.62 + (h * 0.36) * np.sin(a)))   # תחתית עגולה
    for u in np.linspace(0, 1, 30):          # צד שמאל עולה לחוד
        pts.append((2 + (w / 2 - 2) * u ** 1.6, h * 0.62 * (1 - u) + 2 * u))
    for u in np.linspace(1, 0, 30):
        pts.append((w - 2 - (w / 2 - 2) * u ** 1.6, h * 0.62 * (1 - u) + 2 * u))
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), 1.2)
FM = flame_mask(WWIN, HWIN); FMS = flame_mask(int(WWIN * 1.15), int(HWIN * 1.15))
EDGE = np.clip(cv2.dilate(FM, np.ones((7, 7), np.uint8)) - cv2.erode(FM, np.ones((3, 3), np.uint8)), 0, 1)
EDGES = np.clip(cv2.dilate(FMS, np.ones((7, 7), np.uint8)) - cv2.erode(FMS, np.ones((3, 3), np.uint8)), 0, 1)

BG = np.broadcast_to(np.array([0.07, 0.03, 0.11], np.float32), (H, W, 3)) * (0.55 + 0.45 * np.exp(-(((xx - 540) / 600) ** 2 + ((yy - 900) / 800) ** 2)))[..., None]
MEN = np.zeros((H, W), np.float32)
for j in range(1, 5):                        # זרועות: חצאי אליפסה
    cv2.ellipse(MEN, (540, CUP_Y), (SP * j, int(SP * j * 0.55)), 0, 0, 180, 1.0, 14, cv2.LINE_AA)
cv2.line(MEN, (540, SHY), (540, CUP_Y + 270), 1.0, 18, cv2.LINE_AA)
cv2.ellipse(MEN, (540, CUP_Y + 285), (170, 30), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
for x in XS + [SHX]:
    y = SHY if x == SHX and False else (CUP_Y if x != SHX else SHY)
    cv2.rectangle(MEN, (x - 26, y - 6), (x + 26, y + 6), 1.0, -1, cv2.LINE_AA)
MEN = cv2.GaussianBlur(MEN, (0, 0), 1.0)
shade = np.clip(0.55 + 0.6 * np.exp(-((yy - 1000) / 380) ** 2), 0, 1.2)
MEN_RGB = (np.array([0.93, 0.70, 0.33], np.float32) * shade[..., None]); MEN_G = cv2.GaussianBlur(MEN, (0, 0), 10)[..., None]
def base_scene(glow=1.0):
    img = BG * (1 - MEN[..., None]) + MEN_RGB * MEN[..., None] + MEN_G * np.array([1.0, 0.6, 0.25]) * 0.18 * glow
    return np.clip(img, 0, 1)

def put_window(img, content, cx, bottom_y, big=False, a=1.0):
    m = FMS if big else FM; e = EDGES if big else EDGE; h, w = m.shape
    x0, y0 = int(cx - w / 2), int(bottom_y - h)
    c = cover(content, w, h, 0.5, 0.42, 1.0)
    reg = img[y0:y0 + h, x0:x0 + w]
    reg[:] = reg * (1 - m[..., None] * a) + c * m[..., None] * a
    reg[:] = np.clip(reg + e[..., None] * np.array([1.0, 0.78, 0.4]) * 0.9 * a, 0, 1)
    return img
def clip_at(k, tl):
    fr = CL[k]; n = len(fr); i = int(tl * FPS) % (2 * n - 2) if n > 1 else 0
    return f32(fr[i if i < n else 2 * n - 2 - i])        # לולאת פינג-פונג
def kl_at(tl):
    n = len(KLF); i = min(int(tl * FPS), n - 1)
    if tl * FPS >= n: i = n - 12 + int(tl * FPS) % 12   # בתוך חלון השמש – 12 הפריימים האחרונים בלולאה
    return f32(KLF[min(i, n - 1)])

T_TITLE = text_rgba('נר שמיני', 150, *GOLD, glow=22); T_TITLE2 = text_rgba('של חנוכה', 96)
TX1 = block(['שמונה נרות –', 'שמונה רגעים של אור'], 86)
GREET = block(['חג אורים שמח'], 92, *GOLD, glow=16); YEAR = text_rgba('חנוכה 2026', 54)
LG = Logo(620)
enc = Enc(OUT)
for f in range(NT):
    t = f / FPS
    if t < T_K:
        img = kl_at(t)
    else:
        img = base_scene(0.6 + 0.4 * smooth(ramp(t, T_ALL, 0.6)))
        # השמש: פריים הקלינג מתכווץ אל חלון השמש
        p = smooth(min(1, (t - T_K) / 0.9))
        if p < 1:
            full = kl_at(t)
            s = 1 - p * (1 - FMS.shape[1] / W); cx = 540 + (SHX - 540) * p; cy = 960 + (SHY - FMS.shape[0] / 2 - 960) * p
            M = np.float32([[s, 0, cx - s * 540], [0, s, cy - s * 960]])
            sm = cv2.warpAffine(full, M, (W, H), flags=cv2.INTER_AREA)
            mk = cv2.warpAffine(np.ones((H, W), np.float32), M, (W, H)); mk = np.clip(mk, 0, 1)[..., None]
            img = img * (1 - mk) + sm * mk
        else:
            img = put_window(img, kl_at(t), SHX, SHY, big=True)
        # 8 החלונות
        for k in range(8):
            tw = T_W[k]
            if t < tw - 0.42: continue
            if t < tw:          # הרגע ממלא את המסך, ואז עף אל המקום שלו
                q = (t - (tw - 0.42)) / 0.42; fr = clip_at(k, t - (tw - 0.42))
                if q < 0.55: img = fr * smooth(min(1, q / 0.12)) + img * (1 - smooth(min(1, q / 0.12)))
                else:
                    p2 = smooth((q - 0.55) / 0.45); s = 1 - p2 * (1 - WWIN / W)
                    cx = 540 + (XS[k] - 540) * p2; cy = 960 + (CUP_Y - 6 - HWIN / 2 - 960) * p2
                    M = np.float32([[s, 0, cx - s * 540], [0, s, cy - s * 960]])
                    sm = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_AREA); mk = cv2.warpAffine(np.ones((H, W), np.float32), M, (W, H))[..., None]
                    img = img * (1 - mk) + sm * mk
            else:
                img = put_window(img, clip_at(k, t - tw + 0.42), XS[k], CUP_Y - 6)
                img = sparks(img, XS[k], CUP_Y - HWIN, t - tw, 80 + k, n=16, spd=230)
        if t >= T_ALL:          # פינאלה: מזרקת ניצוצות מכל להבה + דחיפה עדינה
            tc = t - T_ALL
            for k, x in enumerate(XS + [SHX]):
                if tc < 2.4: img = sparks(img, x, (CUP_Y if x != SHX else SHY) - HWIN, (tc * 1.0) % 0.9, 200 + k + int(tc / 0.9) * 10, n=10, spd=320)
            img = zoom_about(img, 1 + 0.05 * smooth(min(1, tc / 4)), 540, 1000, False)
    a = 1 - ramp(t, 1.3, 0.3)
    if a > 0:
        band = np.exp(-((yy[:, :1] - 410) / 150) ** 2)[..., None] * 0.5 * a; img = img * (1 - band)
        place(img, T_TITLE, 540, 345, a, 'title'); place(img, T_TITLE2, 540, 468, a, 'title2')
    a = min(ramp(t, T_SH + 0.1, 0.3), 1 - ramp(t, T_ALL - 0.1, 0.3))
    if a > 0: place(img, TX1, 540, 420, a, 'tx1')
    if t >= T_ALL:
        tc = t - T_ALL
        LG.draw(img, 290, smooth(ramp(tc, 0.5, 0.5)), smooth(ramp(tc, 0.7, 0.5)))
        yt, yb, _, _ = ink(YEAR); Y_Y = 1495 - yb; gt, gb, _, _ = ink(GREET); G_Y = Y_Y + yt - 14 - gb
        place(img, GREET, 540, G_Y + GREET.height // 2, smooth(ramp(tc, 1.0, 0.5)), 'greet')
        place(img, YEAR, 540, Y_Y + YEAR.height // 2, smooth(ramp(tc, 1.2, 0.5)), 'year')
    enc.write(img)
enc.close(); ok = check_safe()
bed = [[S0, S0 + TOTAL + 0.3, 0.0, 0.95, '']]
sfx = [['strike', 1.0, 0.25], ['whoosh:0.8', T_K + 0.3, 0.16], ['ding:988', T_SH, 0.10]] + \
      [['whoosh:0.35', x - 0.2, 0.12] for x in T_W] + [['puff', x, 0.2] for x in T_W] + \
      [['ding:' + str(fq), x, 0.08] for x, fq in zip(T_W, [1047, 1175, 1319, 1397, 1568, 1760, 1976, 2093])] + [['boom', T_ALL, 0.22]]
json.dump({'fps': FPS, 'total_frames': NT, 'night': 8, 'close': T_ALL, 'safe_ok': ok, 'cuts': [T_K, T_SH] + T_W + [T_ALL],
           'kling': {'file': KL, 'used': [[0.0, 2.0], [3.0, 5.04]], 'out_sec': [0, round(T_K, 2)]},
           'audio': {'bed': bed, 'sfx': sfx, 'fade_end': 0.8}, 'seq': [list(s) for s in SH]}, open(TLP, 'w'), indent=1, ensure_ascii=False)
