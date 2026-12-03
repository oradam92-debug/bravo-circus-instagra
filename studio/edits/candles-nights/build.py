"""נרות חנוכה 2–8 (3.12) – "כל נר סרטון חדש" (ישראל 19:05). בונה ערב אחד מקובץ nights/nN.json.
מבנה: פתיח תלת מימד (render_3d.sh: הנר החדש נדלק + דחיפה אל הלהבה) → הבזק → 4–6 רגעים אמיתיים (מעבר אחר בכל ערב)
→ סגיר: אותו רינדור, הפריים הרחב עם כל הנרות של הערב + לוגו + ברכה + "חנוכה 2026".
Usage: python3 build.py N OUT_SILENT.mp4 TIMELINE.json
"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../..'))
N = int(sys.argv[1]); OUT, TL = sys.argv[2], sys.argv[3]
CFG = json.load(open(os.path.join(HERE, f'nights/n{N}.json')))
W, H, FPS = 1080, 1920, 25
FONT = f'{REPO}/brand/fonts/SecularOne-Regular.ttf'
D3 = f'/tmp/candles/3d/n{N}'
IGN, PUSH, NFR = 8, 34, 54           # כמו ב-render_3d.sh
rng = np.random.default_rng(100 + N)
STYLE = CFG['transition']            # wipe | iris | bloom | rise | punch | beat | flame

# ---------------- טקסט (שירה: Secular One, RTL) ----------------
def font(sz): return ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)
def text_rgba(txt, sz, c0, c1, glow=0):
    f = font(sz); l, t, r, b = f.getbbox(txt, direction='rtl', language='he'); pad = 34
    w, h = r - l + 2 * pad, b - t + 2 * pad
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).text((pad - l, pad - t), txt, font=f, fill=255, direction='rtl', language='he')
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh = m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.9))
    out.paste(Image.new('RGBA', (w, h), (8, 4, 16, 255)), (0, 0), sh)
    if glow:
        g = m.filter(ImageFilter.GaussianBlur(glow)).point(lambda v: int(v * 0.5))
        out.alpha_composite(Image.merge('RGBA', [Image.new('L', (w, h), c) for c in (255, 190, 90)] + [g]))
    yy = np.linspace(0, 1, h)[:, None, None]
    grad = np.broadcast_to(np.array(c0, np.float32) * (1 - yy) + np.array(c1, np.float32) * yy, (h, w, 3))
    out.alpha_composite(Image.fromarray(np.dstack([grad, np.asarray(m)]).astype(np.uint8), 'RGBA'))
    return out
def fit(txt, sz, maxw=700):          # ממורכז: 540±350 = x 190–890, בתוך 84–902
    while font(sz).getlength(txt, direction='rtl', language='he') > maxw: sz -= 2
    return sz
def block(lines, sz, c0, c1, glow=0, gap=-18):
    sz = min(fit(l, sz) for l in lines)
    ims = [text_rgba(l, sz, c0, c1, glow) for l in lines]
    w = max(i.width for i in ims); h = sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); y = 0
    for i in ims: out.alpha_composite(i, ((w - i.width) // 2, y)); y += i.height + gap
    return out
def comp(dst, im, x, y, a=1.0):
    if a <= 0: return
    arr = np.asarray(im).astype(np.float32) / 255; h, w = arr.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    s = arr[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4] * a
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - al) + s[..., :3] * al
def ramp(t, t0, d): return float(np.clip((t - t0) / d, 0, 1)) if d > 0 else float(t >= t0)
def smooth(x): return x * x * (3 - 2 * x)

# ---------------- מקורות ----------------
# HLG של האייפון: פענוח בלי טון-מאפינג (לקח נר ראשון), תיקון עדין בלבד. v01 הוא SDR רגיל.
GRADES = {'hlg': 'fps=25,scale=1080:1920:flags=lanczos,eq=contrast=1.07:saturation=1.06:gamma=0.97,format=rgb24',
          'sdr': 'fps=25,scale=1080:1920:flags=lanczos,eq=contrast=1.03:saturation=1.04,format=rgb24'}
def read_frames(path, vf, ss=None, to=None):
    cut = (['-ss', f'{ss:.3f}', '-to', f'{to:.3f}'] if ss is not None else [])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, *cut, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         stdout=subprocess.PIPE)
    fr = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        fr.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    return fr
EXTRA = 0.4   # פריימים אחרי out – למעברים שמחזיקים את השוט היוצא
for s in CFG['segments']:
    n_out = int(round((s['out'] - s['in']) / s.get('speed', 1.0) * FPS))
    if s['src'].endswith('.jpg'):     # תמונת Alena: קן ברנס איטי
        im = Image.open(os.path.join(REPO, s['src'])).convert('RGB')
        sc = max(W / im.width, H / im.height) * 1.12
        im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS); a = np.asarray(im)
        z0, z1 = s.get('kb', [1.0, 1.08]); cx, cy = s.get('focus', [0.5, 0.5])
        fr = []
        for k in range(n_out + 12):
            z = z0 + (z1 - z0) * min(1, k / max(1, n_out)); cw, ch = int(W / z), int(H / z)
            x0 = int(np.clip(cx * im.width - cw / 2, 0, im.width - cw)); y0 = int(np.clip(cy * im.height - ch / 2, 0, im.height - ch))
            fr.append(cv2.resize(a[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_AREA))
        s['_fr'] = fr
    else:
        s['_fr'] = read_frames(os.path.join(REPO, s['src']), GRADES[s.get('grade', 'hlg')], s['in'], s['out'] + EXTRA)

# פתיח + סגיר מאותו רינדור
R = read_frames(os.path.join(D3, 'f_%04d.png'), 'scale=1080:1920:flags=lanczos,format=rgb24')
assert len(R) == NFR, f'3D n{N}: {len(R)} frames'
# איפה הלהבה החדשה על המסך (hanukkiah.py כותב flame.json – הטלה של מיקום הפתיל לכל פריים)
_fp = json.load(open(os.path.join(D3, 'flame.json')))[str(IGN + 4)]
NEW_X, NEW_Y = int(_fp[0] * W), int(_fp[1] * H)
print('new flame at', NEW_X, NEW_Y, flush=True)
OP = CFG.get('opener', {})
# הפתיח: 0..IGN (נרות הלילות הקודמים + שמש), הדלקה, החזקה קצרה, דחיפה אל הלהבה. האטה קלה של ההחזקה למיזוג.
open_idx = list(np.linspace(0, IGN + 10, OP.get('hold_frames', 30))) + list(range(PUSH, NFR))
def r3(x):
    j = int(x); w = x - j
    return (R[j].astype(np.float32) * (1 - w) + R[min(j + 1, NFR - 1)].astype(np.float32) * w) / 255
N_OPEN = len(open_idx)
T_IGN = (open_idx.index(next(v for v in open_idx if v >= IGN - 1))) / FPS
KL = None
if OP.get('kling'):
    # נועה: קלינג רק לקלוז-אפ על הלהבה החדשה, אחרי ההדלקה של Blender (החנוכייה הרחבה + הספירה נשארות מ-Blender).
    # parts = [מ, עד, מהירות] בשניות של הקליפ (24fps). רוני: 0–2.0 בקליפ נפסל (מקל/גפרור מגיע לנר הלא נכון, כתם בקצה); 2.0–2.9 – השכן נראה כבוי.
    K = OP['kling']; kf = read_frames(os.path.join(REPO, K['path']), 'scale=1080:1920:flags=lanczos,format=rgb24')
    HOLD = OP.get('hold_frames', 30)
    KL = [None] * HOLD
    for a0, a1, sp in K['parts']:
        for k in range(int(round((a1 - a0) / sp * FPS))):
            KL.append(kf[min(int(round((a0 + k / FPS * sp) * 24)), len(kf) - 1)])
    N_OPEN = len(KL)

# ---------------- ציר זמן ----------------
segs, t = CFG['segments'], N_OPEN
for s in segs:
    s['n'] = int(round((s['out'] - s['in']) / s.get('speed', 1.0) * FPS)); s['f0'] = t; t += s['n']
F_MID_END = t
C = CFG['closer']; N_CLOSE = int(round(C['dur'] * FPS)); N_FADE = int(round(C.get('fade_in', 0.56) * FPS))
F_CLOSE = F_MID_END - N_FADE
TOTAL = F_CLOSE + N_CLOSE
json.dump({'fps': FPS, 'total_frames': TOTAL, 'opener_end': N_OPEN / FPS, 'ignite': T_IGN, 'night': N, 'opener_src': 'kling' if KL is not None else 'blender',
           'cuts': [s['f0'] / FPS for s in segs], 'mid_end': F_MID_END / FPS, 'closer_start': F_CLOSE / FPS,
           'pop': [s['f0'] / FPS for s in segs if s.get('pop')],
           'seg_src': [[s['src'], s['in'], s['out'], s.get('speed', 1.0), s['f0'] / FPS, s.get('amb', 0)] for s in segs],
           'music': CFG['music']}, open(TL, 'w'), indent=1)

def seg_img(s, k):
    sp = s.get('speed', 1.0); fr = s['_fr']; i0 = min(int(k * sp), len(fr) - 1)
    img = fr[i0].astype(np.float32) / 255
    if sp > 1.2:
        img = np.mean([img] + [fr[min(i0 + j, len(fr) - 1)].astype(np.float32) / 255 for j in range(1, int(round(sp)))], 0)
    if s.get('blur_bg'):   # רוני: אנשים בחושך בירכתי האולם – טשטוש מנורמל של הרקע הכהה בלבד
        y0, y1 = s['blur_bg']; reg = img[y0:y1]
        m = np.clip((s.get('blur_thr', 0.46) - reg.mean(2, keepdims=True)) / 0.14, 0, 1)
        m = cv2.GaussianBlur(m[..., 0], (0, 0), 4)[..., None]
        ry = np.clip(np.minimum(np.arange(y1 - y0) / 60, (y1 - y0 - np.arange(y1 - y0)) / 60), 0, 1)[:, None, None]
        bm = cv2.GaussianBlur(m[..., 0], (0, 0), 22)[..., None] + 1e-4
        bl = cv2.GaussianBlur(reg * m, (0, 0), 22) / bm
        img = img.copy(); img[y0:y1] = reg * (1 - m * ry) + bl * m * ry
    if s.get('blur_box'):  # טשטוש קופסה קבועה (x0,y0,x1,y1) – פנים מהקהל/צוות ברקע
        for x0, y0, x1, y1 in s['blur_box']:
            img = img.copy(); img[y0:y1, x0:x1] = cv2.GaussianBlur(img[y0:y1, x0:x1], (0, 0), 28)
    if s.get('crop'):      # זום פנימה (x0,y0,x1,y1 בפיקסלים של 1080×1920)
        x0, y0, x1, y1 = s['crop']; img = cv2.resize(img[y0:y1, x0:x1], (W, H), interpolation=cv2.INTER_CUBIC)
    if s.get('pop') and k < 7:
        img = np.clip(img * (1 + 0.35 * (1 - k / 7) ** 2) + 0.06 * (1 - k / 7) ** 2, 0, 1)
    return img

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
TT = CFG.get('trans_frames', 6)
def transition(prev, s_prev, s, k):
    """המעבר של הערב – בתוך TT הפריימים הראשונים של השוט הנכנס; השוט היוצא ממשיך (EXTRA)."""
    nxt = seg_img(s, k)
    if prev is None or k >= TT: return nxt
    # השוט היוצא: קליפי טלפון ממשיכים; בהקלטות המופע (v01/v03) יש חיתוך מיד אחרי – מקפיאים על הפריים האחרון
    out = seg_img(s_prev, s_prev['n'] + k if s_prev.get('grade', 'hlg') == 'hlg' and not s_prev.get('hold') else s_prev['n'] - 1)
    p = smooth((k + 1) / (TT + 1))
    gold = np.array([1.0, 0.78, 0.45], np.float32)
    if STYLE == 'wipe':        # נר שני: פס אור אלכסוני שעובר – "שניים": שני פסים, אחד מכל צד
        e = (xx / W * 0.6 + (1 - yy / H) * 0.4)
        edge = p * 1.3 - 0.15
        m = np.clip((edge - e) / 0.05, 0, 1)[..., None]
        band = np.exp(-((e - edge) / 0.035) ** 2)[..., None]
        return np.clip(out * (1 - m) + nxt * m + band * gold * 1.4, 0, 1)
    if STYLE == 'iris':        # נר שלישי: עיגול שנפתח מנקודת אור – כמו פנס שנדלק
        cx, cy = s.get('iris', [540, 900]); r = p * 1500
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        m = np.clip((r - d) / 40, 0, 1)[..., None]; ring = np.exp(-((d - r) / 26) ** 2)[..., None]
        return np.clip(out * (1 - m) + nxt * m + ring * gold * 1.2, 0, 1)
    if STYLE == 'bloom':       # נר רביעי: האור מציף ונבלע – בלום מהנקודות הבהירות
        a = np.sin(np.pi * p)
        mix = out * (1 - p) + nxt * p
        br = np.clip(mix.max(2, keepdims=True) - 0.55, 0, 1)
        glow = cv2.GaussianBlur(br * mix, (0, 0), 40) * 4
        return np.clip(mix * (1 + a * 0.6) + glow * a, 0, 1)
    if STYLE == 'rise':        # נר חמישי: השוט החדש עולה מלמטה – גובה
        sh = int(H * p)
        return np.concatenate([out[sh:] * (1 - 0.4 * p), nxt[:sh]], 0) if sh > 0 else out
    if STYLE == 'punch':       # נר שישי: זום-פאנץ' קופצני + פיצוץ ניצוצות
        z = 1 + 0.18 * (1 - p) ** 2
        zw, zh = int(W / z), int(H / z); x0, y0 = (W - zw) // 2, (H - zh) // 2
        img = cv2.resize(nxt[y0:y0 + zh, x0:x0 + zw], (W, H))
        return np.clip(img + (1 - p) ** 3 * 0.5, 0, 1)
    if STYLE == 'beat':        # נר שביעי: חיתוך על הביט + פריים לבן-זהב אחד
        return np.clip(nxt + (gold * 0.9 if k == 0 else 0) + (gold * 0.35 if k == 1 else 0), 0, 1)
    if STYLE == 'flame':       # נר שמיני: "לשון להבה" עולה מלמטה ושורפת אל השוט הבא
        noise = cv2.resize(rng.random((24, 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        e = (1 - yy / H) * 0.8 + noise * 0.2
        edge = p * 1.25 - 0.1
        m = np.clip((edge - e) / 0.03, 0, 1)[..., None]
        band = np.exp(-((e - edge) / 0.04) ** 2)[..., None]
        return np.clip(out * (1 - m) + nxt * m + band * np.array([1.0, 0.55, 0.15]) * 1.6, 0, 1)
    return nxt

def mid_frame(f):
    for i, s in enumerate(segs):
        if s['f0'] <= f < s['f0'] + s['n']:
            k = f - s['f0']
            if i == 0: return seg_img(s, k)
            return transition(True, segs[i - 1], s, k)
    s = segs[-1]; return seg_img(s, min(s['n'] - 1 + (f - s['f0'] - s['n'] + 1), len(s['_fr']) - 1))

# ---------------- שכבות טקסט ----------------
GOLD = ((255, 240, 190), (226, 168, 70)); CREAM = ((255, 250, 238), (236, 222, 196))
T_OPEN = text_rgba(CFG['opener_text'][0], fit(CFG['opener_text'][0], 150), *GOLD, glow=22)
T_OPEN2 = text_rgba(CFG['opener_text'][1], 96, *CREAM)
TXT = []
for tx in CFG['texts']:
    im = block(tx['lines'], tx.get('size', 92), *CREAM)
    f0 = segs[tx['from_seg']]['f0']; f1 = segs[tx['to_seg']]['f0'] + segs[tx['to_seg']]['n']
    a_ = np.asarray(im)[..., 3]; rows = np.where(a_.max(1) > 200)[0]
    y = min(tx['y'], 1495 - rows[-1] + im.height // 2)          # תחתית הדיו לא יורדת מתחת ל-1495 (אזור בטוח עד 1510)
    print('text', tx['lines'], 'ink y', y - im.height // 2 + rows[0], '..', y - im.height // 2 + rows[-1], flush=True)
    TXT.append((im, f0, f1, y))
CREDIT = text_rgba('צילום: Alena Circus Photo', 34, *CREAM) if any(s['src'].endswith('.jpg') for s in segs) else None
logo = Image.open('/tmp/fc/logo_key.png'); logo = logo.resize((660, int(logo.height * 660 / logo.width)), Image.LANCZOS)
house = text_rgba('מבית בראבו', 54, *CREAM)
greet = block(C['lines'][:-1], C.get('greet_size', 92), *GOLD, glow=16)
year = text_rgba(C['lines'][-1], 54, *CREAM)
# רוני (נר 3): "חנוכה 2026" ירד מתחת ל-y 1510 – מעגנים מלמטה: התחתית של הגליפים (בלי ה-pad של 34) ב-1495
def ink(im):   # גבולות הדיו האמיתיים (alpha של הטקסט, בלי הצל הרך)
    a = np.asarray(im)[..., 3]; rows = np.where(a.max(1) > 200)[0]; return rows[0], rows[-1]
_yt, _yb = ink(year); YEAR_Y = 1495 - _yb
_gt, _gb = ink(greet); CL_Y = YEAR_Y + _yt - 14 - _gb
print('closer text ink y:', CL_Y + _gt, '..', YEAR_Y + _yb, flush=True)

# ---------------- ניצוצות (נטע/ליאור) – סגנון אחר בכל ערב ----------------
PS = CFG.get('particles', 'trails')
CUTS = [s['f0'] for s in segs[1:]] + [N_OPEN, F_CLOSE]
P = []   # [x, y, vx, vy, born, life, size, trail, grav]
for f0 in range(TOTAL):
    if f0 >= N_OPEN - 3:
        lam = {'rise': 1.6, 'twin': 0.8, 'confetti': 0.7}.get(PS, 0.9)
        for _ in range(rng.poisson(lam)):
            vy = rng.uniform(-9, -5) if PS == 'rise' else rng.uniform(-5, -2.5)
            P.append([rng.uniform(80, 1000), rng.uniform(1300, 1950), rng.uniform(-0.6, 0.6), vy, f0, rng.integers(30, 60), rng.uniform(1.6, 3.2), 0, 0])
    if f0 in CUTS:
        if PS == 'twin':     # שני זרמים שמצטלבים – אחד מכל צד
            for sx in (150, 930):
                d = 1 if sx < 540 else -1
                for _ in range(16):
                    P.append([sx + rng.normal(0, 25), rng.uniform(1500, 1750), d * rng.uniform(16, 26), rng.uniform(-28, -18), f0 - 3, rng.integers(10, 18), rng.uniform(2.5, 4.2), 1, 0.25])
        elif PS == 'rise':   # עמוד ניצוצות שעולה ישר למעלה
            cx = rng.uniform(300, 780)
            for _ in range(28):
                P.append([cx + rng.normal(0, 60), rng.uniform(1650, 1900), rng.normal(0, 2), rng.uniform(-60, -38), f0 - 4, rng.integers(10, 18), rng.uniform(2.2, 4), 1, 0.0])
        elif PS == 'confetti':   # פיצוץ ניצוצות עגול מהמרכז
            cx, cy = rng.uniform(380, 700), rng.uniform(800, 1100)
            for _ in range(36):
                a = rng.uniform(0, 2 * np.pi); v = rng.uniform(14, 30)
                P.append([cx, cy, v * np.cos(a), v * np.sin(a), f0 - 1, rng.integers(8, 16), rng.uniform(2.2, 4), 1, 0.6])
        else:
            sx = rng.choice([150, 930]); d = 1 if sx < 540 else -1
            for _ in range(26):
                P.append([sx + rng.normal(0, 30), rng.uniform(1500, 1800), d * rng.uniform(14, 26), rng.uniform(-30, -18), f0 - 3, rng.integers(10, 18), rng.uniform(2.5, 4.5), 1, 0.25])
def particles(img, f):
    lay = np.zeros((H, W), np.float32)
    for x, y, vx, vy, b, life, sz, tr, g in P:
        k = f - b
        if k < 0 or k >= life: continue
        a = np.sin(np.pi * k / life) * (0.7 + 0.3 * np.sin(k * 1.7 + x))
        px, py = x + vx * k + 6 * np.sin(k * 0.21 + y), y + vy * k + g * k * k
        if tr: cv2.line(lay, (int(px - vx * 1.6), int(py - (vy + 2 * g * k) * 1.6)), (int(px), int(py)), float(a * 0.8), int(sz), cv2.LINE_AA)
        cv2.circle(lay, (int(px), int(py)), int(sz), float(a), -1, cv2.LINE_AA)
    glow = cv2.GaussianBlur(lay, (0, 0), 6) * 1.6 + cv2.GaussianBlur(lay, (0, 0), 1.2)
    return np.clip(img + glow[..., None] * np.array([1.0, 0.72, 0.36], np.float32), 0, 1)

# ניצוץ ה"גפרור": מגיע מלמטה-ימין אל הפתיל של הנר החדש ומדליק אותו ב-T_IGN
def match_spark(img, t):
    t0 = T_IGN - 0.5
    if not (t0 <= t <= T_IGN + 0.12): return img
    lay = np.zeros((H, W), np.float32)
    sx, sy = W * 0.78, H * 0.88; tx, ty = float(NEW_X), float(NEW_Y)
    for j in range(14):
        q = np.clip((t - t0) / 0.5 - j * 0.018, 0, 1); q = 1 - (1 - q) ** 2
        cx = sx + (tx - sx) * q + 40 * np.sin(q * np.pi) ; cy = sy + (ty - sy) * q - 120 * np.sin(q * np.pi)
        cv2.circle(lay, (int(cx), int(cy)), max(1, 7 - j // 2), float(1 - j / 14), -1, cv2.LINE_AA)
    glow = cv2.GaussianBlur(lay, (0, 0), 10) * 2.2 + cv2.GaussianBlur(lay, (0, 0), 1.5)
    return np.clip(img + glow[..., None] * np.array([1.0, 0.75, 0.4], np.float32), 0, 1)

# ---------------- רינדור ----------------
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-vf', 'noise=alls=3:allf=t', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium',
                        '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
FLASH = 6
CL_RANGE = C.get('frames', [IGN + 8, PUSH - 1])     # הפריים הרחב, כל הנרות דולקים
# רוני (נר 2): הברכה ישבה על בסיס החנוכייה – מקטינים את הסגיר סביב קו הלהבות (y≈620), כמו zoom_out של נר 1
ZS, ZCY = C.get('zoom', 0.88), C.get('zoom_cy', 620)
_zw, _zh = round(W * ZS), round(H * ZS); _zx, _zy = (W - _zw) // 2, int(ZCY - ZCY * ZS)
_zm = np.zeros((_zh, _zw), np.float32); _zm[28:-28, 28:-28] = 1; _zm = cv2.GaussianBlur(_zm, (0, 0), 12)[..., None]
def zoom_out(cl):
    out = cv2.GaussianBlur(cl, (0, 0), 30) * 0.9
    sm = cv2.resize(cl, (_zw, _zh), interpolation=cv2.INTER_AREA)
    out[_zy:_zy + _zh, _zx:_zx + _zw] = out[_zy:_zy + _zh, _zx:_zx + _zw] * (1 - _zm) + sm * _zm
    return out
for f in range(TOTAL):
    t = f / FPS
    if f < N_OPEN:
        if KL is not None and KL[f] is not None:
            img = KL[f].astype(np.float32) / 255
            kk = f - KL.index(next(x for x in KL if x is not None))
            if kk < 5:   # כניסה לקלוז-אפ: הבזק קצר מהלהבה של Blender
                img = np.clip(img + (1 - kk / 5) ** 2 * 0.8, 0, 1)
        else:
            img = r3(open_idx[f]); img = match_spark(img, t)
        k = f - (N_OPEN - FLASH)
        if k >= 0:
            a = smooth((k + 1) / FLASH); img = np.clip(img * (1 + 2.5 * a) + a * np.array([0.9, 0.7, 0.4]) * 0.8, 0, 1)
        a = 1 - ramp(t, ((HOLD - 8) if KL is not None else (N_OPEN - 24)) / FPS, 0.3)
        ty = OP.get('title_y', 290)
        # רוני (נר 2): בוקה מאחורי הכותרת נראה כמו נקודה בין המילים – מחשיכים רצועה רכה מאחורי הכותרת
        band = np.exp(-((yy[:, :1] - (ty + 130)) / 150) ** 2)[..., None] * 0.6 * a
        img = img * (1 - band)
        comp(img, T_OPEN, 540 - T_OPEN.width // 2, ty, a)
        comp(img, T_OPEN2, 540 - T_OPEN2.width // 2, ty + T_OPEN.height - 40, a)
    else:
        img = mid_frame(min(f, F_MID_END - 1))
        k0 = f - N_OPEN
        if k0 < FLASH:
            a = (1 - k0 / FLASH) ** 2; img = np.clip(img * (1 + 2.0 * a) + a * np.array([0.9, 0.7, 0.4]) * 0.6, 0, 1)
        for im, f0, f1, y in TXT:
            a = min(ramp(f, f0 + 2, 5), 1 - ramp(f, f1 - 5, 5))
            comp(img, im, 540 - im.width // 2, y - im.height // 2, a)
        if CREDIT is not None:
            for s in segs:
                if s['src'].endswith('.jpg') and s['f0'] <= f < s['f0'] + s['n']:
                    comp(img, CREDIT, 540 - CREDIT.width // 2, 1440, min(ramp(f, s['f0'] + 2, 4), 1 - ramp(f, s['f0'] + s['n'] - 4, 4)) * 0.9)
        if f >= F_CLOSE:
            tc = (f - F_CLOSE) / FPS
            jf = CL_RANGE[0] + (f - F_CLOSE) * (CL_RANGE[1] - CL_RANGE[0]) / max(1, N_CLOSE - 1)
            cl = zoom_out(r3(jf)) * (0.55 + 0.45 * smooth(ramp(tc, 0.0, 0.9)))
            a = smooth(ramp(f, F_CLOSE, N_FADE))
            img = img * (1 - a) + cl * a
            comp(img, logo, 540 - logo.width // 2, 290, smooth(ramp(tc, 0.9, 0.5)))
            comp(img, house, 540 - house.width // 2, 290 + logo.height - 6, smooth(ramp(tc, 1.1, 0.5)))
            comp(img, greet, 540 - greet.width // 2, CL_Y, smooth(ramp(tc, 1.3, 0.5)))
            comp(img, year, 540 - year.width // 2, YEAR_Y, smooth(ramp(tc, 1.5, 0.5)))
    if f >= N_OPEN - 3: img = particles(img, f)
    enc.stdin.write((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
print('TOTAL', TOTAL / FPS, 's', OUT, 'open', N_OPEN / FPS)
