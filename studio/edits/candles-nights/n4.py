"""נר רביעי (סבב 2) – צורה: "פוסטר בהילוך איטי". מסגרת פוסטר קבועה (קטיפה כהה, מסגרת זהב כפולה), ובתוך החלון
ארבעה רגעי אור מהמופע בהילוך איטי מאוד (אינטרפולציית תנועה) עם תנועת מצלמה עדינה. בתחתית הפוסטר שורת נרות כמו
"אורות רמפה": בכל שוט נדלק עוד נר, מימין לשמאל, והשמש באמצע. המעבר: החלון מחליק כמו דף (ימינה החוצה, הבא נכנס משמאל).
הסגיר: הפוסטר הסופי – הלוגו בתוך המסגרת, השמש + 4 דולקים, ברכה. בלי מאחורי הקלעים, בלי הבזק, בלי חנוכייה תלת מימד.
Usage: python3 n4.py OUT_SILENT.mp4 TIMELINE.json"""
import json, sys
import numpy as np, cv2
sys.path.insert(0, '/home/claude/bravo-circus-instagra/studio/edits/candles-nights')
from lib import *

OUT, TLP = sys.argv[1], sys.argv[2]
V1, V3 = 'studio/real/bravo_v01.mov', 'studio/real/bravo_v03.mov'
# (מקור, מ, עד, מהירות, מרכז חיתוך cy התחלה→סוף, מה רואים)
SH = [(V3, 6.48, 7.30, 0.30, (0.42, 0.50), 'ג\'אגלר בקפוצ\'ון עם כדורים זוהרים'),
      (V3, 8.42, 9.12, 0.30, (0.55, 0.45), 'שמלת לד'),
      (V3, 9.22, 9.98, 0.30, (0.40, 0.48), 'כנפי לד בחושך'),
      (V1, 39.05, 40.35, 0.45, (0.50, 0.44), 'קוביית לד מסתובבת')]
WX0, WY0, WX1, WY1 = 90, 250, 990, 1440; WW, WH = WX1 - WX0, WY1 - WY0
SLIDE = 0.45
D = []
for s, a, b, sp, *_ in SH: D.append(round((b - a) / sp, 2))
T0 = np.cumsum([0] + D[:-1]).tolist(); T_CLOSE = T0[-1] + D[-1]
TOTAL = round(T_CLOSE + 4.6, 2); NT = int(TOTAL * FPS)
print('D', D, 'close', T_CLOSE, 'total', TOTAL)
cache = {}
def frames(k):
    if k not in cache:
        for j in list(cache):
            if j < k - 1: del cache[j]
        s, a, b, sp, *_ = SH[k]; cache[k] = flow_slow(clip8(s, a, b), sp)
    return cache[k]
def window(k, tl):
    fr = frames(k); i = min(int(tl * FPS), len(fr) - 1); u = np.clip(tl / D[k], 0, 1)
    cy = SH[k][4][0] + (SH[k][4][1] - SH[k][4][0]) * smooth(u)
    return cover(f32(fr[i]), WW, WH, 0.5, cy, 1.0 + 0.08 * u)

# פוסטר: רקע קטיפה + מסגרת (נבנה פעם אחת)
rng = np.random.default_rng(4)
POST = np.clip(np.broadcast_to(np.array([0.10, 0.045, 0.15], np.float32), (H, W, 3)) * (0.6 + 0.4 * np.exp(-(((xx - 540) / 650) ** 2 + ((yy - 860) / 1000) ** 2)))[..., None]
               + cv2.GaussianBlur(rng.normal(0, 0.02, (H, W)).astype(np.float32), (0, 0), 1.2)[..., None], 0, 1)
FRAME = np.zeros((H, W), np.float32)
for ins, th in ((14, 3), (30, 2)):
    cv2.rectangle(FRAME, (WX0 - ins, WY0 - ins), (WX1 + ins, WY1 + ins), 1.0, th, cv2.LINE_AA)
for (x, y) in ((WX0 - 22, WY0 - 22), (WX1 + 22, WY0 - 22), (WX0 - 22, WY1 + 22), (WX1 + 22, WY1 + 22)):
    pts = np.array([[x, y - 14], [x + 14, y], [x, y + 14], [x - 14, y]], np.int32); cv2.fillPoly(FRAME, [pts], 1.0, cv2.LINE_AA)
FRAME_G = cv2.GaussianBlur(FRAME, (0, 0), 1.0)[..., None]; FRAME_H = cv2.GaussianBlur(FRAME, (0, 0), 8)[..., None]
GOLDC = np.array([0.95, 0.74, 0.38], np.float32)
def poster(win, glow=1.0):
    img = POST.copy(); img[WY0:WY1, WX0:WX1] = win
    img = img * (1 - FRAME_G) + FRAME_G * GOLDC + FRAME_H * GOLDC * 0.25 * glow
    return np.clip(img, 0, 1)
# אורות רמפה: 9 נרות בתחתית המסגרת, השמש באמצע ומוגבהת
CB = WY1 + 70; XS = [540 + 92 * j for j in (4, 3, 2, 1, 0, -1, -2, -3, -4)]   # מימין לשמאל; j=0 = השמש
ORDER = [0, 1, 2, 3, 5, 6, 7, 8]
def footlights(img, n_lit, t, tl_list):
    lay = img.copy()
    for j, x in enumerate(XS):
        top = CB - 56 - (26 if j == 4 else 0)
        cv2.rectangle(lay, (x - 8, top), (x + 8, CB), (0.93, 0.89, 0.80), -1, cv2.LINE_AA)
    cv2.line(lay, (XS[-1] - 24, CB + 2), (XS[0] + 24, CB + 2), tuple(float(c) for c in GOLDC), 5, cv2.LINE_AA)
    fl = [(XS[4], CB - 56 - 26 - 2, 0.62, 1.0)] + [(XS[ORDER[k]], CB - 56 - 2, 0.62, min(1, (t - tl_list[k]) / 0.15)) for k in range(n_lit)]
    return flames(lay, fl, t)

T_TITLE = text_rgba('נר רביעי', 150, *GOLD, glow=22); T_TITLE2 = text_rgba('של חנוכה', 96)
TX1 = block(['כשהזמן מאט –', 'רואים כל ניצוץ'], 86)
TX2 = block(['ארבעה נרות –', 'ארבעה אורות'], 86)
GREET = block(['חג אורים שמח'], 92, *GOLD, glow=16); YEAR = text_rgba('חנוכה 2026', 54)
LG = Logo(700)   # אזור בטוח: מרכז 540, ‏x ≤ 902 ← רוחב ≤ 724
T_LIT = [T0[k] + 0.35 for k in range(4)]
enc = Enc(OUT)
for f in range(NT):
    t = f / FPS
    if t < T_CLOSE:
        k = max(j for j in range(4) if T0[j] <= t); win = window(k, t - T0[k])
        # מעבר דף: בסוף השוט החלון מחליק ימינה, והבא נכנס משמאל
        if k + 1 < 4 and t > T0[k + 1] - SLIDE:
            p = smooth((t - (T0[k + 1] - SLIDE)) / SLIDE); dx = int(p * WW)
            nw = window(k + 1, 0.0); out = np.empty_like(win)
            out[:, dx:] = win[:, :WW - dx] if dx < WW else out[:, dx:]; out[:, :dx] = nw[:, WW - dx:]
            bl = int(1 + 40 * np.sin(p * np.pi)); win = cv2.blur(out, (bl, 1))
    else:
        tc = t - T_CLOSE; q = smooth(min(1, tc / 0.8))
        last = window(3, D[3]); bgw = cv2.GaussianBlur(last, (0, 0), 18) * 0.32 + POST[WY0:WY1, WX0:WX1] * 0.5
        win = last * (1 - q) + bgw * q
    img = poster(win)
    n_lit = sum(1 for x in T_LIT if t >= x)
    img = footlights(img, n_lit, t, T_LIT)
    a = 1 - ramp(t, 1.4, 0.3)
    if a > 0:
        band = np.exp(-((yy[:, :1] - 1220) / 150) ** 2)[..., None] * 0.55 * a; img = img * (1 - band)   # כותרת בתחתית הפוסטר (פני האמן למעלה)
        place(img, T_TITLE, 540, 1160, a, 'title'); place(img, T_TITLE2, 540, 1282, a, 'title2')
    for TX, ta, tb in ((TX1, T0[1] + 0.3, T0[3] - 0.2), (TX2, T0[3] + 0.3, T_CLOSE + 0.2)):
        a = min(ramp(t, ta, 0.25), 1 - ramp(t, tb, 0.25))
        if a > 0:
            band = np.exp(-((yy[:, :1] - 1300) / 120) ** 2)[..., None] * 0.5 * a; img = img * (1 - band); place(img, TX, 540, 1300, a, 'tx')
    if t >= T_CLOSE:
        tc = t - T_CLOSE
        LG.draw(img, 470, smooth(ramp(tc, 0.6, 0.6)), smooth(ramp(tc, 0.8, 0.5)))
        place(img, GREET, 540, 1040, smooth(ramp(tc, 1.2, 0.5)), 'greet'); place(img, YEAR, 540, 1150, smooth(ramp(tc, 1.4, 0.5)), 'year')
    enc.write(img)
enc.close(); ok = check_safe()
bed = [[0.0, 4.6, 0.0, 0.95, 'slow:0.8'], [47.5, 47.5 + (TOTAL - 5.6) * 0.8 + 0.5, 5.6, 0.95, 'slow:0.8']]
sfx = [['whoosh:0.5', T0[k] - 0.05, 0.16] for k in range(1, 4)] + [['ding:' + str(fq), x, 0.10] for x, fq in zip(T_LIT, [1047, 1175, 1319, 1397])] + \
      [['puff', x, 0.18] for x in T_LIT] + [['whoosh:0.9', T_CLOSE + 0.2, 0.15]]
json.dump({'fps': FPS, 'total_frames': NT, 'night': 4, 'close': T_CLOSE, 'safe_ok': ok, 'cuts': T0[1:] + [T_CLOSE] + T_LIT,
           'audio': {'bed': bed, 'sfx': sfx, 'bed_fade_out': 0.3, 'fade_end': 0.8},
           'seq': [[s[0], s[1], s[2], s[3], s[5]] for s in SH]}, open(TLP, 'w'), indent=1, ensure_ascii=False)
