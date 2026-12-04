"""נר ראשון v2 · 4.12 – קצר וקולנועי (~11 ש׳; מסקנות חדר הטרנדים: פריים 0 = הפעולה, המשפט עד 2.5 ש׳).
פתיח קלינג (הדלקה) → צלילה רציפה לתוך הלהבה (שוט מעבר של נועה, או גיבוי דיגיטלי) → הלהבה נהיית אלומה →
חשיפת הבמה דרך האלומה (luma wipe) על המכה במוזיקה + "אנחנו מדליקים את הבמה" → רגעי במה אמיתיים על הביט → סגיר תלת מימד.
בלי הבזק לבן. Usage: python3 build_v2.py OUT_SILENT.mp4 TIMELINE.json [--fast]
"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../..'))
CFG = json.load(open(os.path.join(HERE, 'edit_v2.json')))
OUT, TL = sys.argv[1], sys.argv[2]
FAST = '--fast' in sys.argv
W, H, FPS = 1080, 1920, 25
FONT = f'{REPO}/brand/fonts/SecularOne-Regular.ttf'
rng = np.random.default_rng(3)
CX = 540

def font(sz): return ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)

def text_rgba(txt, sz, c0, c1, glow=0, shadow=0.9):
    f = font(sz); l, t, r, b = f.getbbox(txt, direction='rtl', language='he'); pad = 40
    w, h = r - l + 2 * pad, b - t + 2 * pad
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).text((pad - l, pad - t), txt, font=f, fill=255, direction='rtl', language='he')
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh = m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(min(255, v * shadow * 1.3)))
    out.paste(Image.new('RGBA', (w, h), (8, 4, 16, 255)), (0, 0), sh)
    if glow:
        g = m.filter(ImageFilter.GaussianBlur(glow)).point(lambda v: int(v * 0.5))
        out.alpha_composite(Image.merge('RGBA', [Image.new('L', (w, h), c) for c in (255, 190, 90)] + [g]))
    yy = np.linspace(0, 1, h)[:, None, None]
    grad = np.array(c0, np.float32) * (1 - yy) + np.array(c1, np.float32) * yy
    grad = np.broadcast_to(grad, (h, w, 3))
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

def read_frames(path, vf, ss=None, to=None):
    cut = (['-ss', f'{ss:.3f}', '-to', f'{to:.3f}'] if ss is not None else [])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, *cut, '-vf', vf, '-an', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         stdout=subprocess.PIPE)
    fr = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        fr.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    p.wait()
    return fr

def scale_about(img, s, cx, cy):
    M = np.float32([[s, 0, cx - s * cx], [0, s, cy - s * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def lum(img): return img[..., 0] * 0.3 + img[..., 1] * 0.59 + img[..., 2] * 0.11

# ---------------- sources ----------------
GRADE = 'fps=25,scale=1080:1920:flags=lanczos,eq=contrast=1.07:saturation=1.06:gamma=0.97,format=rgb24'
T = CFG['timing']
N_OPEN, N_DIVE, N_WIPE = T['open_frames'], T['dive_frames'], T['wipe_frames']
HIT = N_OPEN + N_DIVE                      # פריים המכה = הבמה האמיתית מלאה
PRE = N_WIPE / FPS                         # הסגמנט הראשון נקרא מוקדם יותר כדי לכסות את ה-wipe
for i, s in enumerate(CFG['segments']):
    a0 = s['in'] - (PRE * s.get('speed0', 1.0) if i == 0 else 0)
    s['_a0'] = a0
    s['_fr'] = read_frames(os.path.join(REPO, CFG['sources'][s['src']]), GRADE, a0, s['out'] + 0.3)

# פתיח: שוט ההדלקה של קלינג (24fps). parts = [מ, עד, מהירות]. החלק האחרון נגמר בדיוק בפריים שממנו מתחיל שוט המעבר
K = CFG['opener']; kf = read_frames(os.path.join(REPO, K['path']), 'scale=1080:1920:flags=lanczos,format=rgb24')
OPEN = []
for a0, a1, sp in K['parts']:
    n = int(round((a1 - a0) / sp * FPS))
    OPEN += [kf[min(int(round((a0 + k / FPS * sp) * 24)), len(kf) - 1)] for k in range(n)]
# רוני 4.12: בקלינג יש חיתוך מובנה (רחב→תקריב) ב-1.833 – מרככים ב"דחיפה" קצרה: הרחב נמשך פנימה אל הפתיל ומתמוסס לתקריב
_n1 = int(round((K['parts'][0][1] - K['parts'][0][0]) / K['parts'][0][2] * FPS))
if len(K['parts']) > 1 and _n1 >= 3:
    _wide = OPEN[_n1 - 1].astype(np.float32) / 255
    for j, (s_, a_) in enumerate([(1.12, 0.0), (1.3, 0.0), (1.55, 0.35), (1.85, 0.7)]):
        i = _n1 - 2 + j
        w = scale_about(OPEN[_n1 - 2 + min(j, 1)].astype(np.float32) / 255 if j < 2 else _wide, s_, 600, 700)
        c = OPEN[i].astype(np.float32) / 255 if j >= 2 else None
        img = w if c is None else w * (1 - a_) + c * a_
        OPEN[i] = (np.clip(img, 0, 1) * 255).astype(np.uint8)
OPEN = OPEN[:N_OPEN]
while len(OPEN) < N_OPEN: OPEN.append(OPEN[-1])
IGNITE = int(round((K['parts'][0][1] - K['parts'][0][0]) / K['parts'][0][2] * FPS)) / FPS
END_SRC = K['parts'][-1][1]

def bloom(img, amt):
    if amt <= 0: return img
    hi = np.clip(img - 0.55, 0, 1)
    g = cv2.GaussianBlur(hi, (0, 0), 28) * 1.6 + cv2.GaussianBlur(hi, (0, 0), 8) * 0.6
    return np.clip(img + g * amt, 0, 1)

# ---------------- הצלילה ----------------
TR = CFG['transition']; TRP = os.path.join(REPO, TR['path']) if not TR['path'].startswith('/') else TR['path']
USE_KLING = os.path.exists(TRP)
def hermite(u, m0, m1):   # g(0)=0, g(1)=1, g'(0)=m0, g'(1)=m1
    return (2*u**3 - 3*u**2 + 1) * 0 + (u**3 - 2*u**2 + u) * m0 + (-2*u**3 + 3*u**2) * 1 + (u**3 - u**2) * m1
if USE_KLING:
    tf = read_frames(TRP, 'scale=1080:1920:flags=lanczos,format=rgb24')
    # שני מסלולים: A = הדחיפה אל הלהבה, B = הבמה הריקה. ב-1.9–2.8 של המקור הלהבה כבה והפתיל נשאר חשוף –
    # מדלגים עליו בהתמוססות עם הילה זהובה (הלהבה "הופכת" לאור הבמה)
    TA, TB = TR['track_a'], TR['track_b']   # [src_from, src_to, start_frame, n_frames, speed_start, speed_end]
    def track(tr, k):
        a0, a1, f0, n, v0, v1 = tr; D = a1 - a0; dur = n / FPS
        acc = []
        for sub in np.linspace(-0.5, 0.5, 5):   # טשטוש תנועה: ממוצע בין המיקומים
            u = np.clip((k - f0 + 0.5 + sub) / n, 0, 1)
            st = (a0 + D * hermite(u, v0 * dur / D, v1 * dur / D)) * 24
            i0 = int(np.floor(st)); w = st - i0
            acc.append(tf[min(i0, len(tf) - 1)].astype(np.float32) * (1 - w) + tf[min(i0 + 1, len(tf) - 1)].astype(np.float32) * w)
        return np.mean(acc, 0) / 255
    XA0, XA1 = TR['mix_frames']
    def dive_frame(k):
        if k < XA0: return track(TA, k)
        if k >= XA1: return track(TB, k)
        u = (k - XA0 + 1) / (XA1 - XA0 + 1); a = smooth(u)
        img = track(TA, k) * (1 - a) + track(TB, k) * a
        return bloom(img, 1.1 * np.sin(np.pi * u))
else:
    # גיבוי: ממשיכים את הדחיפה של שוט ההדלקה מ-4.0, ואז זום דיגיטלי חלק אל ליבת הלהבה עד שדה זהב (לא לבן)
    FX, FY = TR.get('flame_xy', [590, 420])
    def dive_frame(k):
        u = (k + 0.5) / N_DIVE
        st = min(END_SRC + k / FPS * K['parts'][-1][2], (len(kf) - 1) / 24) * 24
        img = kf[min(int(st), len(kf) - 1)].astype(np.float32) / 255
        s = 1 + 5.0 * smooth(u) ** 1.6
        acc = [scale_about(img, s * (1 - 0.04 * j * u), FX, FY) for j in range(4)]   # zoom blur
        img = np.mean(acc, 0)
        g = smooth(np.clip((u - 0.35) / 0.65, 0, 1))
        img = img * (1 - 0.5 * g) + g * np.array([0.95, 0.62, 0.22]) * 0.55
        return img

# ---------------- timeline ----------------
segs, t = [], HIT
for i, s in enumerate(CFG['segments']):
    s.update(f0=t, n=s['frames']); segs.append(s); t += s['frames']
F_MID_END = t
C = CFG['closer']; N_CLOSE = int(round(C['dur'] * FPS)); N_FADE = int(round(C['fade_in'] * FPS))
F_CLOSE = F_MID_END - N_FADE
TOTAL = F_CLOSE + N_CLOSE
json.dump({'fps': FPS, 'total_frames': TOTAL, 'dive_start': N_OPEN / FPS, 'ignite': IGNITE, 'hit': HIT / FPS,
           'wipe_start': (HIT - N_WIPE) / FPS, 'kling_transition': USE_KLING,
           'cuts': [s['f0'] / FPS for s in segs], 'mid_end': F_MID_END / FPS, 'closer_start': F_CLOSE / FPS,
           'seg_src': [[s['src'], s['in'], s['out'], s['f0'] / FPS] for s in segs]}, open(TL, 'w'), indent=1)
print('kling transition:', USE_KLING, '| HIT', HIT / FPS, '| TOTAL', TOTAL / FPS, flush=True)

def seg_pos(s, k):   # האטה/האצה עדינה: המהירות משתנה ליניארית מ-speed0 ל-speed1 לאורך הסגמנט; מחזיר מיקום בפריימים של המקור
    s0, s1 = s.get('speed0', 1.0), s.get('speed1', s.get('speed0', 1.0)); n = s['n']
    x = k / n
    return (s['in'] - s['_a0']) * FPS + n * (s0 * x + (s1 - s0) * x * x / 2), s0 + (s1 - s0) * x

def seg_img(s, k):
    fr = s['_fr']; st, sp = seg_pos(s, k)
    st = max(st, 0); i0 = min(int(st), len(fr) - 1)
    img = fr[i0].astype(np.float32) / 255
    if sp > 1.3:   # האצה: מיזוג פריימים = מריחת תנועה טבעית
        acc = [img] + [fr[min(i0 + j, len(fr) - 1)].astype(np.float32) / 255 for j in range(1, int(round(sp)))]
        img = np.mean(acc, 0)
    elif 0 < st - i0 and sp < 0.98:   # האטה: מיזוג בין פריימים שכנים
        w = st - i0; img = img * (1 - w) + fr[min(i0 + 1, len(fr) - 1)].astype(np.float32) / 255 * w
    if s.get('blur_bg'):   # רוני: אנשים בחושך בירכתי האולם – מטשטשים רק את הרקע הכהה
        y0, y1 = s['blur_bg']; reg = img[y0:y1]
        lm = reg.mean(2, keepdims=True)
        m = np.clip((0.46 - lm) / 0.14, 0, 1); m = cv2.GaussianBlur(m[..., 0], (0, 0), 4)[..., None]
        ramp_y = np.clip(np.minimum(np.arange(y1 - y0) / 60, (y1 - y0 - np.arange(y1 - y0)) / 60), 0, 1)[:, None, None]
        bm = cv2.GaussianBlur(m[..., 0], (0, 0), 22)[..., None] + 1e-4
        bl = cv2.GaussianBlur(reg * m, (0, 0), 22) / bm
        img = img.copy(); img[y0:y1] = reg * (1 - m * ramp_y) + bl * m * ramp_y
    return img

def mid_frame(f):
    for s in segs:
        if s['f0'] <= f < s['f0'] + s['n']: return seg_img(s, f - s['f0']), s, f - s['f0']
    s = segs[-1]; return seg_img(s, s['n'] - 1), s, s['n']

# ---------------- text layers ----------------
GOLD = ((255, 240, 190), (226, 168, 70)); CREAM = ((255, 250, 238), (236, 222, 196))
T_OPEN = block(CFG['opener_text'], 74, *GOLD, glow=10)   # קטן, בשליש העליון (ישראל 4.12)
TX1 = block(CFG['text_dive'], 92, *CREAM)
TX2 = block(CFG['text_hit'], 104, *GOLD, glow=14)
logo = Image.open('/tmp/fc/logo_key.png'); logo = logo.resize((470, int(logo.height * 470 / logo.width)), Image.LANCZOS)   # לוגו קטן
greet = text_rgba(C['lines'][0], fit(C['lines'][0], 104), *GOLD, glow=16)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
SCRIM = np.exp(-(((xx - CX) / 520) ** 2 + ((yy - 1300) / 190) ** 2))[..., None]   # הצללה רכה מאחורי טקסט תחתון

def put_text(img, im, y, a, scale=1.0, scrim=0.0):
    if a <= 0: return img
    if scrim: img = img * (1 - SCRIM * scrim * a)
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    comp(img, im, CX - im.width // 2, y - im.height // 2, a)
    return img

# ---------------- closer ----------------
CLOSE3D = read_frames(os.path.join(C['frames_dir'], 'f_%04d.png'), 'scale=1080:1920:flags=lanczos,format=rgb24')[:C['use_frames']]
assert CLOSE3D, 'missing 3D closer frames'
ZS, ZCY = C.get('zoom', 0.84), 760
_zw, _zh = round(W * ZS), round(H * ZS); _zx, _zy = (W - _zw) // 2, int(ZCY - ZCY * ZS)
_m = np.zeros((_zh, _zw), np.float32); _m[28:-28, 28:-28] = 1; _m = cv2.GaussianBlur(_m, (0, 0), 12)[..., None]
def zoom_out(cl):
    out = cv2.GaussianBlur(cl, (0, 0), 30) * 0.9
    sm = cv2.resize(cl, (_zw, _zh), interpolation=cv2.INTER_AREA)
    out[_zy:_zy + _zh, _zx:_zx + _zw] = out[_zy:_zy + _zh, _zx:_zx + _zw] * (1 - _m) + sm * _m
    return out

# ---------------- ניצוצות ----------------
CUTS = [s['f0'] for s in segs[1:]] + [F_CLOSE]
P = []
for f0 in range(TOTAL):
    if f0 >= HIT - 2 and rng.random() < 0.9:
        for _ in range(rng.poisson(0.9)):
            P.append([rng.uniform(80, 1000), rng.uniform(1300, 1950), rng.uniform(-0.6, 0.6), rng.uniform(-5, -2.5),
                      f0, rng.integers(30, 60), rng.uniform(1.6, 3.2), 0])
    if f0 in CUTS:
        sx = rng.choice([150, 930]); d = 1 if sx < 540 else -1
        for _ in range(22):
            P.append([sx + rng.normal(0, 30), rng.uniform(1500, 1800), d * rng.uniform(14, 26), rng.uniform(-30, -18),
                      f0 - 3, rng.integers(10, 18), rng.uniform(2.5, 4.5), 1])
def particles(img, f):
    lay = np.zeros((H, W), np.float32)
    for x, y, vx, vy, b, life, sz, tr in P:
        k = f - b
        if k < 0 or k >= life: continue
        a = np.sin(np.pi * k / life) * (0.7 + 0.3 * np.sin(k * 1.7 + x))
        px, py = x + vx * k + 6 * np.sin(k * 0.21 + y), y + vy * k + (0.25 * k * k if tr else 0)
        if tr: cv2.line(lay, (int(px - vx * 1.6), int(py - (vy + 0.5 * k) * 1.6)), (int(px), int(py)), float(a * 0.8), int(sz), cv2.LINE_AA)
        cv2.circle(lay, (int(px), int(py)), int(sz), float(a), -1, cv2.LINE_AA)
    glow = cv2.GaussianBlur(lay, (0, 0), 6) * 1.6 + cv2.GaussianBlur(lay, (0, 0), 1.2)
    return np.clip(img + glow[..., None] * np.array([1.0, 0.72, 0.36], np.float32), 0, 1)

# ---------------- render ----------------
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-vf', 'noise=alls=3:allf=t', '-c:v', 'libx264', '-crf', '24' if FAST else '16',
                        '-preset', 'ultrafast' if FAST else 'medium', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
F_T1_IN, F_T1_OUT = int(T['text_dive_in'] * FPS), HIT - N_WIPE // 2
F_T2_OUT = segs[CFG['text_hit_to_seg']]['f0'] + segs[CFG['text_hit_to_seg']]['n']
XD = T.get('match_dissolve', 6)
for f in range(TOTAL):
    t = f / FPS
    if f < N_OPEN:
        img = OPEN[f].astype(np.float32) / 255
        if USE_KLING and f >= N_OPEN - XD:   # מיזוג קצר אל הפריים הראשון של שוט המעבר (אותו פריים בדיוק – רק לביטחון)
            a = smooth((f - (N_OPEN - XD) + 1) / (XD + 1)); img = img * (1 - a) + dive_frame(0) * a
    elif f < HIT:
        img = dive_frame(f - N_OPEN)
    else:
        img, s, k = mid_frame(f)
    # wipe: הבמה האמיתית נחשפת דרך האלומה הבהירה ביותר (luma key), עם דחיפה קלה – כאילו המצלמה ממשיכה לנוע
    if HIT - N_WIPE <= f < HIT:
        u = (f - (HIT - N_WIPE) + 1) / (N_WIPE + 1)
        a_img = dive_frame(f - N_OPEN)
        b_img = seg_img(segs[0], f - HIT)   # k<0 → מוקדם במקור (נקרא מראש)
        b_img = scale_about(b_img, 1.10 - 0.10 * smooth(u), CX, TR.get('floor_y', 1040))
        a_img = scale_about(a_img, 1.0 + 0.08 * smooth(u), CX, TR.get('floor_y', 1040))
        lb = cv2.GaussianBlur(lum(b_img), (0, 0), 18)
        lb = (lb - lb.min()) / (lb.max() - lb.min() + 1e-6)
        thr = 1.05 - 1.25 * smooth(u)
        m = np.clip((lb - thr) / 0.22, 0, 1)[..., None]
        m = np.maximum(m, smooth(np.clip((u - 0.7) / 0.3, 0, 1)))
        img = a_img * (1 - m) + b_img * m
        img = bloom(img, 0.9 * np.sin(np.pi * u))     # הילה חמה בגבול – לא הבזק
    # "אנחנו מדליקים את הבמה" – פופ קטן על המכה
    if f >= HIT:
        k = f - HIT
        if k < 6:
            img = np.clip(img * (1 + 0.28 * (1 - k / 6) ** 2) + 0.04 * (1 - k / 6) ** 2, 0, 1)   # האורות נדלקים על המכה
    # טקסטים
    if f < N_OPEN + 4:
        a = 1 - ramp(t, T['title_out'], 0.3)
        comp(img, T_OPEN, CX - T_OPEN.width // 2, 300, a)
    if F_T1_IN <= f < F_T1_OUT + 4:
        a = min(ramp(f, F_T1_IN, 5), 1 - ramp(f, F_T1_OUT, 4))
        img = put_text(img, TX1, T['text_y'], a, scrim=0.45)
    if HIT <= f < F_T2_OUT:
        k = f - HIT
        a = min(ramp(k, 0, 3), 1 - ramp(f, F_T2_OUT - 5, 5))
        img = put_text(img, TX2, T['text_y'], a, scale=1.12 - 0.12 * smooth(min(k / 6, 1)), scrim=0.35)
    # סגיר: התמוססות עם הילה רכה אל החנוכייה בתלת מימד
    if f >= F_CLOSE:
        tc = (f - F_CLOSE) / FPS
        jf = (f - F_CLOSE) * (len(CLOSE3D) - 1) / max(1, N_CLOSE - 1); j = int(jf); w = jf - j
        cl = (CLOSE3D[j].astype(np.float32) * (1 - w) + CLOSE3D[min(j + 1, len(CLOSE3D) - 1)].astype(np.float32) * w) / 255
        cl = zoom_out(cl) * (0.55 + 0.45 * smooth(ramp(tc, 0.0, 0.9)))
        a = smooth(ramp(f, F_CLOSE, N_FADE))
        img = img * (1 - a) + cl * a
        img = bloom(img, 0.7 * np.sin(np.pi * min(a, 1)))
        comp(img, logo, CX - logo.width // 2, 320, smooth(ramp(tc, 0.45, 0.4)))
        comp(img, greet, CX - greet.width // 2, 1290, smooth(ramp(tc, 0.65, 0.4)))
    if f >= HIT - 2: img = particles(img, f)
    enc.stdin.write((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
print('TOTAL', TOTAL / FPS, 's', OUT)
