"""נר ראשון 3.12 – "אנחנו מדליקים את הבמה בזמן שאתם מדליקים את הנרות".
פתיח תלת מימד (אביב: hanukkiah.py --cam macro) → הבזק להבה → צילום אמיתי מאחורי הקלעים (edit.json) → סגיר דו-ממדי
(נטע/ליאור: חנוכייה של פנסי במה, השמש + נר ראשון נדלקים) → לוגו.
Usage: python3 build.py OUT_SILENT.mp4 TIMELINE.json      (render_all.sh מריץ הכול)
"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../..'))
CFG = json.load(open(os.path.join(HERE, 'edit.json')))
OUT, TL = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 25
FONT = f'{REPO}/brand/fonts/SecularOne-Regular.ttf'
TMP = '/tmp/fc/build'; os.makedirs(TMP, exist_ok=True)
rng = np.random.default_rng(3)

# ---------------- helpers ----------------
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
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, *cut, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         stdout=subprocess.PIPE)
    fr = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        fr.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    return fr

# ---------------- sources ----------------
# צבע: קבצי HLG של האייפון מפוענחים בלי טון-מאפינג (נבדק – טון-מאפינג נתן צבעים שרופים); תיקון עדין בלבד
GRADE = 'fps=25,scale=1080:1920:flags=lanczos,eq=contrast=1.07:saturation=1.06:gamma=0.97,format=rgb24'
# רק הטווחים שנבחרו (פענוח של כל הקליפים המלאים לא נכנס בזיכרון). ‎-ss אחרי ‎-i = מדויק לפריים
for s in CFG['segments']:
    s['_fr'] = read_frames(os.path.join(REPO, CFG['sources'][s['src']]), GRADE, s['in'], s['out'] + 0.2)
SRC = {}
op = CFG['opener']
OPEN = read_frames(os.path.join(op['frames_dir'], 'f_%04d.png'),
                   'scale=1080:1920:flags=lanczos,format=rgb24') if os.path.exists(os.path.join(op['frames_dir'], 'f_0001.png')) else []
OPEN = OPEN[:op['frames']]
IGNITE = (op['ignite_frame'] - 1) / FPS
if op.get('use') == 'kling':
    # נועה: שוט קלינג (פריים ההתחלה = הפריים הראשון של הפתיח של אביב). parts = [מ, עד, מהירות] בשניות של הקליפ (24fps)
    K = op['kling']; kf = read_frames(os.path.join(REPO, K['path']), 'scale=1080:1920:flags=lanczos,format=rgb24')
    OPEN = []
    for a0, a1, sp in K['parts']:
        n = int(round((a1 - a0) / sp * FPS))
        OPEN += [kf[min(int(round((a0 + k / FPS * sp) * 24)), len(kf) - 1)] for k in range(n)]
    IGNITE = int(round((K['parts'][0][1] - K['parts'][0][0]) / K['parts'][0][2] * FPS)) / FPS   # הלהבה נדלקת בחיתוך
N_OPEN = len(OPEN) if OPEN else op['frames']
CL3D = CFG['closer'].get('frames_dir')
CLOSE3D = read_frames(os.path.join(CL3D, 'f_%04d.png'), 'scale=1080:1920:flags=lanczos,format=rgb24') \
    if CL3D and os.path.exists(os.path.join(CL3D, 'f_0001.png')) else []
CLOSE3D = CLOSE3D[:CFG['closer'].get('use_frames', len(CLOSE3D))]   # הדולי בסוף מוציא את הנר הראשון מהפריים – משתמשים רק בתחילתו
print('closer 3D frames', len(CLOSE3D), flush=True)
ZS, ZCY = CFG['closer'].get('zoom', 0.84), 760
_zw, _zh = round(W * ZS), round(H * ZS)
_zx, _zy = (W - _zw) // 2, int(ZCY - ZCY * ZS)
_m = np.zeros((_zh, _zw), np.float32); _m[28:-28, 28:-28] = 1; _m = cv2.GaussianBlur(_m, (0, 0), 12)[..., None]
def zoom_out(cl):
    # מקטינים את החנוכייה כדי שכולה (כולל הנר הראשון מימין) בפריים; השוליים = אותו פריים מטושטש ומוחשך
    out = cv2.GaussianBlur(cl, (0, 0), 30) * 0.9
    sm = cv2.resize(cl, (_zw, _zh), interpolation=cv2.INTER_AREA)
    out[_zy:_zy + _zh, _zx:_zx + _zw] = out[_zy:_zy + _zh, _zx:_zx + _zw] * (1 - _m) + sm * _m
    return out
print('opener frames', len(OPEN), [len(s['_fr']) for s in CFG['segments']], flush=True)

# ---------------- timeline ----------------
segs, t = [], N_OPEN
for i, s in enumerate(CFG['segments']):
    n = int(round((s['out'] - s['in']) / s.get('speed', 1.0) * FPS))
    segs.append(s); s.update(f0=t, n=n); t += n
F_MID_END = t
C = CFG['closer']; N_CLOSE = int(round(C['dur'] * FPS)); N_FADE = int(round(C['fade_in'] * FPS))
F_CLOSE = F_MID_END - N_FADE           # הסגיר נכנס בהתמוססות על סוף הצילום
TOTAL = F_CLOSE + N_CLOSE
json.dump({'fps': FPS, 'total_frames': TOTAL, 'opener_end': N_OPEN / FPS, 'ignite': IGNITE, 'opener_src': op.get('use', 'blender'),
           'cuts': [s['f0'] / FPS for s in segs], 'mid_end': F_MID_END / FPS, 'closer_start': F_CLOSE / FPS,
           'pop': [s['f0'] / FPS for s in segs if s.get('pop')],
           'seg_src': [[s['src'], s['in'], s['out'], s.get('speed', 1.0), s['f0'] / FPS] for s in segs]},
          open(TL, 'w'), indent=1)

def mid_frame(f):
    for s in segs:
        if s['f0'] <= f < s['f0'] + s['n']:
            k = f - s['f0']; sp = s.get('speed', 1.0); fr = s['_fr']
            st = k * sp
            i0 = min(int(st), len(fr) - 1)
            img = fr[i0].astype(np.float32) / 255
            if sp > 1.2:  # האצה: מיזוג פריימים = מריחת תנועה טבעית
                acc = [img] + [fr[min(i0 + j, len(fr) - 1)].astype(np.float32) / 255 for j in range(1, int(round(sp)))]
                img = np.mean(acc, 0)
            if s.get('blur_bg'):   # רוני: אנשים יושבים בחושך בירכתי האולם – מטשטשים רק את הרקע הכהה (האמנית מוארת ונשארת חדה)
                y0, y1 = s['blur_bg']
                reg = img[y0:y1]
                lum = reg.mean(2, keepdims=True)
                m = np.clip((0.46 - lum) / 0.14, 0, 1)
                m = cv2.GaussianBlur(m[..., 0], (0, 0), 4)[..., None]
                ramp_y = np.clip(np.minimum(np.arange(y1 - y0) / 60, (y1 - y0 - np.arange(y1 - y0)) / 60), 0, 1)[:, None, None]
                bm = cv2.GaussianBlur(m[..., 0], (0, 0), 22)[..., None] + 1e-4   # טשטוש מנורמל: רק פיקסלי רקע נכנסים, בלי הילה סביב האמנית
                bl = cv2.GaussianBlur(reg * m, (0, 0), 22) / bm
                img = img.copy(); img[y0:y1] = reg * (1 - m * ramp_y) + bl * m * ramp_y
            if s.get('pop') and k < 7:       # "האורות נדלקים" על המכה
                img = np.clip(img * (1 + 0.35 * (1 - k / 7) ** 2) + 0.06 * (1 - k / 7) ** 2, 0, 1)
            return img, s, k
    s = segs[-1]; return s['_fr'][min(int(s['n'] * s.get('speed', 1.0)), len(s['_fr']) - 1)].astype(np.float32) / 255, s, s['n']

# ---------------- text layers ----------------
GOLD = ((255, 240, 190), (226, 168, 70)); CREAM = ((255, 250, 238), (236, 222, 196))
T_OPEN = text_rgba(CFG['opener_text'][0], 150, *GOLD, glow=22)
T_OPEN2 = text_rgba(CFG['opener_text'][1], 96, *CREAM, glow=0)
TXT = []
for tx in CFG['texts']:
    im = block(tx['lines'], 92, *CREAM)
    f0 = segs[tx['from_seg']]['f0']; f1 = segs[tx['to_seg']]['f0'] + segs[tx['to_seg']]['n']
    TXT.append((im, f0, f1, tx['y']))
logo = Image.open('/tmp/fc/logo_key.png'); logo = logo.resize((690, int(logo.height * 690 / logo.width)), Image.LANCZOS)
house = text_rgba('מבית בראבו', 56, *CREAM)
greet = text_rgba(C['lines'][0], fit(C['lines'][0], 104), *GOLD, glow=16)
year = text_rgba(C['lines'][1], 54, *CREAM)

# ---------------- closer: חנוכייה של פנסי במה ----------------
CX, ARM_Y, SP = 540, 940, 82
LAMPS = [(CX + (i - 4) * SP, ARM_Y - (46 if i == 4 else 0)) for i in range(9)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def closer_bg():
    g = np.zeros((H, W, 3), np.float32)
    v = np.exp(-(((xx - CX) / 620) ** 2 + ((yy - 900) / 900) ** 2))
    g += v[..., None] * np.array([0.055, 0.03, 0.10]); g += np.array([0.012, 0.008, 0.025])
    haze = cv2.GaussianBlur(rng.random((H // 8, W // 8)).astype(np.float32), (0, 0), 3)
    g *= (0.85 + 0.3 * cv2.resize(haze, (W, H)))[..., None]
    return g
BG = closer_bg()
frame_lines = np.zeros((H, W), np.uint8)
cv2.line(frame_lines, (CX, ARM_Y), (CX, 1140), 255, 8, cv2.LINE_AA)
cv2.ellipse(frame_lines, (CX, 1148), (130, 16), 0, 0, 360, 255, 6, cv2.LINE_AA)
for k in range(1, 5):
    cv2.ellipse(frame_lines, (CX, ARM_Y), (k * SP, int(k * SP * 0.55)), 0, 0, 180, 255, 5, cv2.LINE_AA)
for i, (x, y) in enumerate(LAMPS):
    cv2.rectangle(frame_lines, (x - 15, y - 7), (x + 15, y + 7), 255, -1, cv2.LINE_AA)
cv2.line(frame_lines, (CX, ARM_Y), (CX, ARM_Y - 46), 255, 6, cv2.LINE_AA)
BRASS = cv2.GaussianBlur(frame_lines.astype(np.float32) / 255, (0, 0), 0.8)

def lamp_glow(x, y, a, beam=True, seed=0):
    d2 = (xx - x) ** 2 + (yy - (y - 26)) ** 2
    core = np.exp(-d2 / (2 * 11 ** 2)) * 1.8 + np.exp(-d2 / (2 * 48 ** 2)) * 0.7 + np.exp(-d2 / (2 * 170 ** 2)) * 0.22
    out = core[..., None] * np.array([1.0, 0.78, 0.45])
    if beam:   # אלומה כלפי מעלה בתוך הערפל, מתרחבת
        up = np.clip((y - 26 - yy) / 330, 0, 1)
        wdt = 8 + up * 70
        b = np.exp(-((xx - x) ** 2) / (2 * wdt ** 2)) * (yy < y - 26) * (1 - up) ** 1.3 * 0.6
        out += b[..., None] * np.array([1.0, 0.86, 0.62])
    return out * a

def ign(t, t0):   # הדלקה: הבהוב קצר ואז יציב
    d = t - t0
    if d < 0: return 0.0
    if d < 0.16: return (d / 0.16) * (0.6 + 0.4 * np.sin(d * 90) ** 2)
    return 1 + 0.35 * np.exp(-(d - 0.16) / 0.25) + 0.03 * np.sin(t * 23) * np.sin(t * 7)

# ---------------- נטע/ליאור: ניצוצות להבה (2D) שמחברים בין השוטים ----------------
# ניצוצות זהב עדינים לאורך כל הצילום + "שובל להבה" בכל חיתוך: צרור ניצוצות שעף באלכסון עם זנב.
CUTS = [s['f0'] for s in segs[1:]] + [N_OPEN, F_CLOSE]
P = []   # [x, y, vx, vy, born, life, size, trail]
for f0 in range(TOTAL):
    if N_OPEN - 3 <= f0 and rng.random() < 0.9:          # רקע: 0–2 ניצוצות חדשים לפריים
        for _ in range(rng.poisson(0.9)):
            P.append([rng.uniform(80, 1000), rng.uniform(1300, 1950), rng.uniform(-0.6, 0.6), rng.uniform(-5, -2.5),
                      f0, rng.integers(30, 60), rng.uniform(1.6, 3.2), 0])
    if f0 in CUTS:                                       # שובל להבה בחיתוך
        sx = rng.choice([150, 930]); d = 1 if sx < 540 else -1
        for _ in range(26):
            P.append([sx + rng.normal(0, 30), rng.uniform(1500, 1800), d * rng.uniform(14, 26), rng.uniform(-30, -18),
                      f0 - 3, rng.integers(10, 18), rng.uniform(2.5, 4.5), 1])
def particles(img, f):
    lay = np.zeros((H, W), np.float32)
    for x, y, vx, vy, b, life, sz, tr in P:
        k = f - b
        if k < 0 or k >= life: continue
        a = np.sin(np.pi * k / life) * (0.7 + 0.3 * np.sin(k * 1.7 + x))
        px, py = x + vx * k + 6 * np.sin(k * 0.21 + y), y + vy * k + (0.25 * k * k if tr else 0)
        if tr:   # זנב
            cv2.line(lay, (int(px - vx * 1.6), int(py - (vy + 0.5 * k) * 1.6)), (int(px), int(py)), float(a * 0.8), int(sz), cv2.LINE_AA)
        cv2.circle(lay, (int(px), int(py)), int(sz), float(a), -1, cv2.LINE_AA)
    glow = cv2.GaussianBlur(lay, (0, 0), 6) * 1.6 + cv2.GaussianBlur(lay, (0, 0), 1.2)
    return np.clip(img + glow[..., None] * np.array([1.0, 0.72, 0.36], np.float32), 0, 1)

# ---------------- render ----------------
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-vf', 'noise=alls=3:allf=t', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium',
                        '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
FLASH = 6   # פריימים של הבזק סביב החיתוך מהלהבה לצילום
for f in range(TOTAL):
    t = f / FPS
    if f < N_OPEN:
        img = OPEN[f].astype(np.float32) / 255 if OPEN else np.zeros((H, W, 3), np.float32)
        # סוף הפתיח: הלהבה ממלאת את המסך → לבן-זהב
        k = f - (N_OPEN - FLASH)
        if k >= 0:
            a = smooth((k + 1) / FLASH)
            img = np.clip(img * (1 + 2.5 * a) + a * np.array([0.9, 0.7, 0.4]) * 0.8, 0, 1)
        # כותרת: מלאה כבר בפריים 0, יוצאת עם הדחיפה
        a = 1 - ramp(t, min((N_OPEN - 18) / FPS, IGNITE + 0.16), 0.3)   # יוצאת לפני שהלהבה הגדלה מגיעה אליה
        comp(img, T_OPEN, CX - T_OPEN.width // 2, 290, a)
        comp(img, T_OPEN2, CX - T_OPEN2.width // 2, 290 + T_OPEN.height - 40, a)
    else:
        img, s, k = mid_frame(min(f, F_MID_END - 1))
        k0 = f - N_OPEN
        if k0 < FLASH:   # יציאה מההבזק לתוך האור הסגול של מאחורי הקלעים
            a = (1 - k0 / FLASH) ** 2
            img = np.clip(img * (1 + 2.0 * a) + a * np.array([0.9, 0.7, 0.4]) * 0.6, 0, 1)
        for im, f0, f1, y in TXT:
            a = min(ramp(f, f0 + 2, 5), 1 - ramp(f, f1 - 5, 5))
            comp(img, im, CX - im.width // 2, y - im.height // 2, a)
        if f >= F_CLOSE:
            tc = (f - F_CLOSE) / FPS
            if CLOSE3D:   # אביב: חנוכייה תלת מימד, השמש + הנר הראשון דולקים; 64 פריימים נמתחים לאורך הסגיר
                jf = (f - F_CLOSE) * (len(CLOSE3D) - 1) / max(1, N_CLOSE - 1); j = int(jf); w = jf - j   # מיזוג בין פריימים = תנועה חלקה
                cl = (CLOSE3D[j].astype(np.float32) * (1 - w) + CLOSE3D[min(j + 1, len(CLOSE3D) - 1)].astype(np.float32) * w) / 255
                cl = zoom_out(cl) * (0.55 + 0.45 * smooth(ramp(tc, 0.0, 0.9)))   # האור עולה עם הכניסה
                a = smooth(ramp(f, F_CLOSE, N_FADE))
                img = img * (1 - a) + cl * a
                comp(img, logo, CX - logo.width // 2, 300, smooth(ramp(tc, 1.0, 0.5)))
                comp(img, house, CX - house.width // 2, 300 + logo.height - 6, smooth(ramp(tc, 1.2, 0.5)))
                comp(img, greet, CX - greet.width // 2, 1290, smooth(ramp(tc, 1.4, 0.5)))
                comp(img, year, CX - year.width // 2, 1408, smooth(ramp(tc, 1.6, 0.5)))
                img = particles(img, f)
                enc.stdin.write((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()); continue
            cl = np.clip(BG, 0, 1).copy()
            cl += BRASS[..., None] * np.array([0.80, 0.58, 0.26]) * (0.4 + 0.6 * ramp(tc, 0.2, 0.6))
            sh, first = ign(tc, 0.62), ign(tc, 1.10)
            for i, (x, y) in enumerate(LAMPS):
                cl += lamp_glow(x, y, 0.07, beam=False)               # פנסים כבויים – זוהר חלש
            cl += lamp_glow(*LAMPS[4], sh) + lamp_glow(*LAMPS[8], first)  # השמש, ואז הנר הראשון (הקיצוני מימין)
            a = smooth(ramp(f, F_CLOSE, N_FADE))
            img = img * (1 - a) + np.clip(cl, 0, 1) * a
            comp(img, logo, CX - logo.width // 2, 330, smooth(ramp(tc, 1.35, 0.5)))
            comp(img, house, CX - house.width // 2, 330 + logo.height - 6, smooth(ramp(tc, 1.55, 0.5)))
            comp(img, greet, CX - greet.width // 2, 1200, smooth(ramp(tc, 1.75, 0.5)))
            comp(img, year, CX - year.width // 2, 1340, smooth(ramp(tc, 1.95, 0.5)))
    if f >= N_OPEN - 3: img = particles(img, f)
    enc.stdin.write((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
print('TOTAL', TOTAL / FPS, 's', OUT)
