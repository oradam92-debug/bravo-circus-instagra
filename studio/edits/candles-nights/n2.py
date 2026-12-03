"""נר שני (סבב 2) – צורה: מסך מפוצל לזוגות, "החצאים מדליקים זה את זה".
שני חלונות (למעלה/למטה, 1080×960). בכל ביט של המוזיקה חלון אחר "נדלק": להבה רצה לאורך התפר מימין לשמאל,
והחלון השני מתעמעם ומחכה. בכל חלון – זוג אמיתי מהמופע, בהילוך איטי (אינטרפולציית תנועה, בלי רוחות רפאים).
בסוף החלונות נפתחים כמו דלתות (למעלה/למטה), ומאחוריהם החנוכייה: השמש + 2 נרות. אחריה לוגו וברכה.
בלי מאחורי הקלעים, בלי דחיפה אל להבה, בלי הבזק לבן (כל אלה – זהות נר 1).
Usage: python3 n2.py OUT_SILENT.mp4 TIMELINE.json"""
import json, sys
import numpy as np, cv2
sys.path.insert(0, '/home/claude/bravo-circus-instagra/studio/edits/candles-nights')
from lib import *

OUT, TLP = sys.argv[1], sys.argv[2]
S = 43.4                       # v01: הקטע שמתנגן (43.4 → 58.9, כולל האקורד המסיים האמיתי ב-56.2)
BT = [round(b - S, 2) for b in beats(S, 58)]
ACT = [0.0, BT[1], BT[3], BT[5], BT[7], BT[9], BT[11], BT[13]]   # מי נדלק מתי: למעלה, למטה, למעלה...
T_CLOSE = BT[15]               # הדלתות נפתחות על ביט
TOTAL = round(58.9 - S, 2)
NT = int(TOTAL * FPS)
PH = 960; SEAM = 960

def flow_slow(frames, speed):
    """הילוך איטי עם אינטרפולציית תנועה (DIS) – כל פריים ביניים נבנה מהזזת שני השכנים, לא ממיזוג."""
    if speed >= 0.99: return frames
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    hh, ww = frames[0].shape[:2]; gx, gy = np.meshgrid(np.arange(ww, dtype=np.float32), np.arange(hh, dtype=np.float32))
    sm = lambda f: cv2.cvtColor((cv2.resize(f, (ww // 4, hh // 4)) * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    out = []; n = len(frames); t = 0.0
    g = [sm(f) for f in frames]; cache = {}
    while t <= n - 1:
        i = int(t); a = t - i
        if a < 0.06 or i + 1 >= n: out.append(frames[i])
        elif a > 0.94: out.append(frames[i + 1])
        else:
            if i not in cache:
                fw = cv2.resize(dis.calc(g[i], g[i + 1], None), (ww, hh)) * 4; bw = cv2.resize(dis.calc(g[i + 1], g[i], None), (ww, hh)) * 4
                cache = {i: (fw, bw)}
            fw, bw = cache[i]
            w0 = cv2.remap(frames[i], gx - fw[..., 0] * a, gy - fw[..., 1] * a, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            w1 = cv2.remap(frames[i + 1], gx - bw[..., 0] * (1 - a), gy - bw[..., 1] * (1 - a), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            out.append(w0 * (1 - a) + w1 * a)
        t += speed
    return out

def panel(img, rect):
    """אזור rect=(x0,y0,x1,y1) מהפריים → חלון 1080×960: מוקטן כולו לתוך החלון, הצדדים = אותו אזור מטושטש."""
    x0, y0, x1, y1 = rect; reg = img[y0:y1, x0:x1]; h, w = reg.shape[:2]
    s = min(W / w, PH / h); rw, rh = int(w * s), int(h * s)
    bg = cv2.GaussianBlur(cover(reg, W, PH), (0, 0), 25) * 0.55
    fg = cv2.resize(reg, (rw, rh), interpolation=cv2.INTER_AREA)
    ox, oy = (W - rw) // 2, (PH - rh) // 2
    m = np.ones((rh, rw), np.float32); m[:, :24] = np.linspace(0, 1, 24); m[:, -24:] = np.linspace(1, 0, 24)
    bg[oy:oy + rh, ox:ox + rw] = bg[oy:oy + rh, ox:ox + rw] * (1 - m[..., None]) + fg * m[..., None]
    return bg

# (מקור, מ, עד, מהירות, אזור, מה רואים) – לפי סדר ההדלקה: למעלה, למטה, למעלה, למטה...
V = 'studio/real/bravo_v01.mov'
SEQ = [(V, 1.00, 1.95, 0.55, (0, 380, 1080, 1920), 'שתי אמניות בשמלות, יד ביד'),
       (V, 31.40, 32.12, 0.45, (0, 560, 1080, 1920), 'הצמד הצהוב – אחד דוחף את השני'),
       (V, 42.40, 43.96, 0.85, (0, 80, 1080, 1800), 'קרש: אחד נוחת, השני עף'),
       (V, 45.52, 47.48, 0.85, (0, 420, 1080, 1920), 'הצמד הצהוב – אקרובטיקה זוגית'),
       ('studio/real/2026-12-03_backstage-IMG_7314.mov', 3.0, 4.4, 0.8, (0, 120, 1080, 1340), 'על הבמה: אמנית על הבד למעלה, ג\'אגלר למטה'),
       ('photo:ahinoam-blue-orbs', 0, 0, 1.0, None, 'תמונה (Alena): שתי אמניות עם כדורי אור'),
       (V, 26.02, 27.06, 0.6, (0, 420, 1080, 1920), 'להקת הקביים – שניים בקדמה'),
       (V, 36.00, 36.92, 0.6, (0, 260, 1080, 1520), 'שני הולכי קביים בזברה')]
CL = []
for src, a, b, sp, rect, note in SEQ:
    if src.startswith('photo:'):
        ph = photo(src[6:]); n = int(2.2 * FPS)
        CL.append([(cover(ph, W, PH, 0.5, 0.42, 1.0 + 0.08 * k / n) * 255).astype(np.uint8) for k in range(n)]); continue
    fr = [panel(f, rect) for f in clip(src, a, b)]          # קודם חלון (1080×960), ואז הילוך איטי – פחות זיכרון
    fr = [(f * 255 + 0.5).astype(np.uint8) for f in flow_slow(fr, sp)]
    CL.append(fr); print('clip', note, len(fr), flush=True)

# טקסטים
T_TITLE = text_rgba('נר שני', 150, *GOLD, glow=22); T_TITLE2 = text_rgba('של חנוכה', 96)
TX1 = block(['בנר השני –', 'הכול בזוגות'], 92)
TX2 = block(['אחד נוחת –', 'השני עף'], 92)
GREET = block(['שבוע טוב', 'וחג אורים שמח'], 92, *GOLD, glow=16); YEAR = text_rgba('חנוכה 2026', 54)
LG = Logo()
fx, fy = flame_xy(2, 20)

def seam_flame(img, p, t):
    """להבה שרצה לאורך התפר מימין לשמאל (RTL), משאירה קו זהב דולק."""
    x = W + 60 - p * (W + 120)
    lay = np.zeros((H, W), np.float32)
    cv2.line(lay, (W, SEAM), (int(max(0, x)), SEAM), 0.55, 4, cv2.LINE_AA)
    img = np.clip(img + cv2.GaussianBlur(lay, (0, 0), 3)[..., None] * np.array([1.0, 0.75, 0.4]) * 1.4, 0, 1)
    if 0 <= p < 1: img = flame2d(img, x, SEAM + 8, 1.1, 1.0, t)
    return img

enc = Enc(OUT); act_idx = lambda t: max(i for i, a in enumerate(ACT) if a <= t)
start = [None] * 8
for f in range(NT):
    t = f / FPS
    img = np.zeros((H, W, 3), np.float32)
    if t < T_CLOSE + 0.9:
        ai = act_idx(t)
        # מה מוצג בכל חלון: הקליפ האחרון שנדלק בו (למעלה = זוגי, למטה = אי-זוגי)
        for half in (0, 1):
            ids = [i for i in range(ai + 1) if i % 2 == half]
            if not ids:   # לפני ההדלקה הראשונה של החלון התחתון: הפריים הראשון שלו, מעומעם
                k_img = CL[half][0].astype(np.float32) / 255; lit = 0.0
            else:
                i = ids[-1]; k = int((t - ACT[i]) * FPS); k_img = CL[i][min(k, len(CL[i]) - 1)].astype(np.float32) / 255
                lit = 1.0 if i == ai else 0.0
                # מעבר רך בין דולק למעומעם
                if i == ai: lit = 1.0 if i == 0 else smooth(ramp(t, ACT[i], 0.25))   # פריים 0 מואר מלא
                else: lit = 1 - smooth(ramp(t, ACT[ai], 0.35))
            k_img = k_img * (0.42 + 0.58 * lit)
            if i == ai and ids and ai > 0 and t - ACT[ai] < 0.3:   # "נדלק": התלקחות קצרה חמה
                k_img = np.clip(k_img + (1 - (t - ACT[ai]) / 0.3) ** 2 * np.array([0.25, 0.16, 0.06]), 0, 1)
            img[half * PH:(half + 1) * PH] = k_img
        # להבה על התפר בכל הדלקה
        p = (t - ACT[ai]) / 0.55
        img = seam_flame(img, min(p, 1.0) if p < 1 else 1.0, t)
        # דלתות: החלונות זזים החוצה וחושפים את החנוכייה
        if t >= T_CLOSE:
            o = smooth(ramp(t, T_CLOSE, 0.9)); d = int(o * PH)
            cl = zoom_about(hanukkiah_blend(2, 16 + 17 * ramp(t, T_CLOSE, TOTAL - T_CLOSE)), 0.88, 540, 620)
            top = img[:PH].copy(); bot = img[PH:].copy()
            img = cl * (0.6 + 0.4 * o)
            if d < PH:
                img[:PH - d] = top[d:]; img[PH + d:] = bot[:PH - d]
                # קצוות הדלתות זוהרים
                for yb in (PH - d, PH + d):
                    lay = np.zeros((H, W), np.float32); cv2.line(lay, (0, yb), (W, yb), 0.6, 4); img = np.clip(img + cv2.GaussianBlur(lay, (0, 0), 6)[..., None] * np.array([1, .7, .35]), 0, 1)
    else:
        cl = zoom_about(hanukkiah_blend(2, 16 + 17 * ramp(t, T_CLOSE, TOTAL - T_CLOSE)), 0.88, 540, 620)
        img = cl
    # כותרת בפריים 0 (פס כהה רך מאחוריה)
    a = 1 - ramp(t, 1.0, 0.3)
    if a > 0:
        band = np.exp(-((yy[:, :1] - 560) / 160) ** 2)[..., None] * 0.55 * a; img = img * (1 - band)
        place(img, T_TITLE, 540, 500, a, 'title'); place(img, T_TITLE2, 540, 620, a, 'title2')
    a = min(ramp(t, 1.2, 0.2), 1 - ramp(t, ACT[2] - 0.15, 0.2))
    place(img, TX1, 540, 1400, a, 'tx1')
    a = min(ramp(t, ACT[2] + 0.2, 0.2), 1 - ramp(t, ACT[3] + 0.6, 0.2))
    place(img, TX2, 540, 800, a, 'tx2')
    if T_CLOSE <= t:
        tc = t - T_CLOSE
        LG.draw(img, 290, smooth(ramp(tc, 1.0, 0.5)), smooth(ramp(tc, 1.2, 0.5)))
        yt, yb, _, _ = ink(YEAR); Y_Y = 1495 - yb; gt, gb, _, _ = ink(GREET); G_Y = Y_Y + yt - 14 - gb
        place(img, GREET, 540, G_Y + GREET.height // 2, smooth(ramp(tc, 1.6, 0.5)), 'greet')
        place(img, YEAR, 540, Y_Y + YEAR.height // 2, smooth(ramp(tc, 1.8, 0.5)), 'year')
    # ניצוצות עדינים בשני הצדדים של התפר
    if t < T_CLOSE + 0.9:
        rng = np.random.default_rng(f)
        pts = [(rng.uniform(0, W), SEAM + rng.normal(0, 30), rng.uniform(1, 2.5), rng.uniform(0.2, 0.7)) for _ in range(6)]
        img = glow_dots(img, pts)
    enc.write(img)
enc.close(); ok = check_safe()
sfx = [['whoosh:0.5', a, 0.16] for a in ACT[1:]] + [['strike', ACT[0] + 0.05, 0.25], ['whoosh:0.9', T_CLOSE + 0.3, 0.22], ['ding:1175', T_CLOSE + 1.0, 0.10]]
json.dump({'fps': FPS, 'total_frames': NT, 'night': 2, 'act': ACT, 'close': T_CLOSE, 'safe_ok': ok,
           'audio': {'bed': [[S, 58.9, 0.0, 0.95, '']], 'sfx': sfx, 'fade_end': 0.5},
           'seq': [[s[0], s[1], s[2], s[3], s[5]] for s in SEQ]}, open(TLP, 'w'), indent=1)
print('TOTAL', TOTAL, 'close', T_CLOSE, 'act', ACT)
