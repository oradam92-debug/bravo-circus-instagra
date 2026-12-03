"""נרות 2–8 (סבב 2, אחרי ישראל 21:17: "דומה מאוד לנר ראשון") – כלים משותפים. כל ערב = צורה אחרת בסקריפט משלו (nN.py).
קבועים בכל הערבים בלבד: "נר N של חנוכה" בפריים 0, ספירת נרות נכונה, לוגו בסוף."""
import json, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = '/home/claude/bravo-circus-instagra'
W, H, FPS = 1080, 1920, 25
FONT = f'{REPO}/brand/fonts/SecularOne-Regular.ttf'
GOLD = ((255, 240, 190), (226, 168, 70)); CREAM = ((255, 250, 238), (236, 222, 196))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
ORD = {2: 'שני', 3: 'שלישי', 4: 'רביעי', 5: 'חמישי', 6: 'שישי', 7: 'שביעי', 8: 'שמיני'}

def font(sz): return ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)
def text_rgba(txt, sz, c0=CREAM[0], c1=CREAM[1], glow=0):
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
    y_ = np.linspace(0, 1, h)[:, None, None]
    grad = np.broadcast_to(np.array(c0, np.float32) * (1 - y_) + np.array(c1, np.float32) * y_, (h, w, 3))
    out.alpha_composite(Image.fromarray(np.dstack([grad, np.asarray(m)]).astype(np.uint8), 'RGBA'))
    return out
def fit(txt, sz, maxw=700):
    while font(sz).getlength(txt, direction='rtl', language='he') > maxw: sz -= 2
    return sz
def block(lines, sz, c0=CREAM[0], c1=CREAM[1], glow=0, gap=-18, maxw=700):
    sz = min(fit(l, sz, maxw) for l in lines)
    ims = [text_rgba(l, sz, c0, c1, glow) for l in lines]
    w = max(i.width for i in ims); h = sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); y = 0
    for i in ims: out.alpha_composite(i, ((w - i.width) // 2, y)); y += i.height + gap
    return out
def ink(im):
    a = np.asarray(im)[..., 3]; r = np.where(a.max(1) > 200)[0]; c = np.where(a.max(0) > 200)[0]
    return r[0], r[-1], c[0], c[-1]
def comp(dst, im, x, y, a=1.0):
    if a <= 0: return
    arr = np.asarray(im).astype(np.float32) / 255; h, w = arr.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    s = arr[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4] * a
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - al) + s[..., :3] * al
def ramp(t, t0, d): return float(np.clip((t - t0) / d, 0, 1)) if d > 0 else float(t >= t0)
def smooth(x): return x * x * (3 - 2 * x)

SAFE = []   # רוני: כל טקסט שמונח נרשם, ונבדק בסוף מול x 84–902, y 269–1510
def place(dst, im, cx, cy, a=1.0, tag=''):
    """ממקם טקסט לפי מרכז, ורושם את גבולות הדיו לבדיקת אזור בטוח."""
    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    if a > 0.5:
        t0, t1, l0, l1 = ink(im); SAFE.append((tag, x + l0, y + t0, x + l1, y + t1))
    comp(dst, im, x, y, a)
def check_safe():
    bad = [s for s in set(SAFE) if s[1] < 84 or s[3] > 902 or s[2] < 269 or s[4] > 1510]
    xs = sorted(set(SAFE), key=lambda s: s[0])
    for s in xs[:0]: print(s)
    print('SAFE AREA', 'OK' if not bad else f'FAIL {bad}', flush=True)
    return not bad

GRADES = {'hlg': 'fps=25,scale=1080:1920:flags=lanczos,eq=contrast=1.07:saturation=1.06:gamma=0.97,format=rgb24',
          'sdr': 'fps=25,scale=1080:1920:flags=lanczos,eq=contrast=1.03:saturation=1.04,format=rgb24'}
def read_frames(path, vf, ss=None, to=None, w=W, h=H):
    cut = (['-ss', f'{ss:.3f}', '-to', f'{to:.3f}'] if ss is not None else [])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, *cut, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    fr = []
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        fr.append(np.frombuffer(b, np.uint8).reshape(h, w, 3))
    return fr
def clip(src, a, b, grade=None):
    """קטע מצילום אמיתי כרשימת פריימים float32 0..1 (25fps)."""
    g = grade or ('sdr' if 'bravo_v0' in src else 'hlg')
    return [f.astype(np.float32) / 255 for f in read_frames(os.path.join(REPO, src), GRADES[g], a, b)]
def photo(name):
    im = Image.open(f'{REPO}/studio/real/photos/2026-12-01_{name}.jpg').convert('RGB')
    return np.asarray(im).astype(np.float32) / 255
def cover(img, w, h, cx=0.5, cy=0.5, z=1.0):
    """חיתוך "cover" של תמונה למלבן w×h, עם זום z ומרכז (cx, cy) יחסי."""
    ih, iw = img.shape[:2]; s = max(w / iw, h / ih) * z
    cw, ch = w / s, h / s
    x0 = float(np.clip(cx * iw - cw / 2, 0, iw - cw)); y0 = float(np.clip(cy * ih - ch / 2, 0, ih - ch))
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def blur_faces_box(img, boxes):
    for x0, y0, x1, y1 in boxes: img[y0:y1, x0:x1] = cv2.GaussianBlur(img[y0:y1, x0:x1], (0, 0), 28)
    return img

def hanukkiah(n, i):
    """פריים i מרינדור Blender של ערב n (הפריים הרחב: 16..33 = כל הנרות של הערב דולקים)."""
    p = f'/tmp/candles/3d/n{n}/f_{int(i):04d}.png'
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255
def hanukkiah_blend(n, x):
    j = int(x); w = x - j
    return hanukkiah(n, j) * (1 - w) + hanukkiah(n, j + 1) * w if w > 1e-3 else hanukkiah(n, j)
def flame_xy(n, fr=20):
    d = json.load(open(f'/tmp/candles/3d/n{n}/flame.json'))[str(fr)]; return d[0] * W, d[1] * H
def zoom_about(img, s, cx, cy, fill_blur=True):
    """הקטנה/הגדלה סביב נקודה; שוליים = אותו פריים מטושטש."""
    M = np.float32([[s, 0, cx - s * cx], [0, s, cy - s * cy]])
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT)
    if s < 1 and fill_blur:
        m = cv2.warpAffine(np.ones((H, W), np.float32), M, (W, H)); m = cv2.erode(m, np.ones((61, 61), np.uint8)); m = cv2.GaussianBlur(m, (0, 0), 28)[..., None]
        out = out * m + cv2.GaussianBlur(img, (0, 0), 40) * (1 - m)   # רוני: בלי מסגרת מלבנית נראית
    return out

class Logo:
    def __init__(self, width=660):
        if not os.path.exists('/tmp/fc/logo_key.png'):
            subprocess.run(['python3', f'{REPO}/studio/edits/emotional/key_logo.py', '/tmp/fc/logo_key.png'], check=True)
        lg = Image.open('/tmp/fc/logo_key.png'); self.logo = lg.resize((width, int(lg.height * width / lg.width)), Image.LANCZOS)
        self.house = text_rgba('מבית בראבו', 54)
    def draw(self, img, y, a1, a2):
        comp(img, self.logo, 540 - self.logo.width // 2, y, a1)
        place(img, self.house, 540, y + self.logo.height + 24, a2, 'house')

def glow_dots(img, pts, col=(1.0, 0.72, 0.36), sigma=6, gain=1.6):
    lay = np.zeros((H, W), np.float32)
    for x, y, r, a in pts:
        cv2.circle(lay, (int(x), int(y)), max(1, int(r)), float(a), -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay, (0, 0), sigma) * gain + cv2.GaussianBlur(lay, (0, 0), 1.2)
    return np.clip(img + g[..., None] * np.array(col, np.float32), 0, 1)
def flame2d(img, x, y, s=1.0, a=1.0, t=0.0):
    """להבת נר דו-ממדית קטנה (נטע) – טיפה עם הבהוב, ליבה לבנה, שוליים כתומים."""
    if a <= 0: return img
    h, w = int(70 * s), int(26 * s); fl = 1 + 0.08 * np.sin(t * 23) * np.sin(t * 7 + x)
    lay = np.zeros((H, W), np.float32)
    cv2.ellipse(lay, (int(x), int(y - h * 0.45 * fl)), (max(1, w // 2), max(1, int(h * 0.5 * fl))), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    core = cv2.GaussianBlur(lay, (0, 0), 3 * s)
    halo = cv2.GaussianBlur(lay, (0, 0), 22 * s)
    out = img + (core[..., None] * np.array([1.0, 0.85, 0.55]) * 1.3 + halo[..., None] * np.array([1.0, 0.55, 0.2]) * 1.1) * a
    return np.clip(out, 0, 1)

class Enc:
    def __init__(self, out):
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                                   '-i', '-', '-vf', 'noise=alls=3:allf=t', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium',
                                   '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE); self.n = 0
    def write(self, img):
        self.p.stdin.write((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()); self.n += 1
    def close(self): self.p.stdin.close(); self.p.wait()

def beats(a, b):
    """ביטים של v01 (librosa, ‏92 bpm) בטווח [a, b)."""
    B = json.load(open('/tmp/candles/v01_beats.json')) if os.path.exists('/tmp/candles/v01_beats.json') else None
    if B is None:
        import librosa
        y, sr = librosa.load('/tmp/candles/v01.wav', sr=22050)
        B = librosa.beat.beat_track(y=y, sr=sr, units='time')[1].tolist(); json.dump(B, open('/tmp/candles/v01_beats.json', 'w'))
    return [x for x in B if a <= x < b]

def clip8(src, a, b, grade=None, vf_extra=''):
    """כמו clip, אבל uint8 (חוסך זיכרון: 2 ש׳ = ‏300MB במקום 1.2GB). המרה ל-float לכל פריים בזמן השימוש."""
    g = grade or ('sdr' if 'bravo_v0' in src else 'hlg')
    return read_frames(os.path.join(REPO, src), GRADES[g] + vf_extra, a, b)
def f32(x): return x.astype(np.float32) / 255
def shadow_comp(dst, rgba, x, y, off=(14, 22), blur=18, dark=0.55):
    """מניח תמונת RGBA (float 0..1, HxWx4) עם צל רך."""
    a = rgba[..., 3]
    sh = np.zeros((H, W), np.float32); h, w = a.shape
    x0, y0 = x + off[0], y + off[1]
    xs0, ys0, xs1, ys1 = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    if xs1 > xs0 and ys1 > ys0: sh[ys0:ys1, xs0:xs1] = a[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
    sh = cv2.GaussianBlur(sh, (0, 0), blur) * dark
    dst *= (1 - sh[..., None])
    xs0, ys0, xs1, ys1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if xs1 > xs0 and ys1 > ys0:
        s = rgba[ys0 - y:ys1 - y, xs0 - x:xs1 - x]; al = s[..., 3:4]
        dst[ys0:ys1, xs0:xs1] = dst[ys0:ys1, xs0:xs1] * (1 - al) + s[..., :3] * al
def warp_rgba(rgba, ang, sc, cx, cy):
    """סיבוב+קנה מידה של RGBA סביב מרכזו, ממוקם כך שמרכזו ב-(cx,cy) על קנבס W×H. מחזיר קנבס RGBA."""
    h, w = rgba.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, sc); M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    return cv2.warpAffine(rgba, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
def over(dst, canvas_rgba, shadow=True, off=(16, 26), blur=20, dark=0.6):
    a = canvas_rgba[..., 3]
    if shadow:
        sh = cv2.GaussianBlur(np.roll(np.roll(a, off[1], 0), off[0], 1), (0, 0), blur) * dark
        dst *= (1 - sh[..., None])
    dst[:] = dst * (1 - a[..., None]) + canvas_rgba[..., :3] * a[..., None]
    return dst
def sparks(img, x, y, age, seed, n=26, spd=420, col=(1.0, 0.75, 0.35)):
    """פרץ ניצוצות שמתפוצץ מנקודה (age בשניות)."""
    if age < 0 or age > 0.9: return img
    rng = np.random.default_rng(seed); pts = []
    for _ in range(n):
        an = rng.uniform(0, 2 * np.pi); v = rng.uniform(0.3, 1) * spd
        px = x + np.cos(an) * v * age; py = y + np.sin(an) * v * age + 260 * age * age
        pts.append((px, py, rng.uniform(1.5, 3.2), (1 - age / 0.9) * rng.uniform(0.5, 1)))
    return glow_dots(img, pts, col)
def flames(img, lst, t=0.0):
    """כמה להבות במעבר טשטוש אחד: lst = [(x, y, s, a), ...]."""
    if not lst: return img
    core = np.zeros((H, W), np.float32)
    for x, y, s, a in lst:
        if a <= 0: continue
        h, w = int(70 * s), int(26 * s); fl = 1 + 0.08 * np.sin(t * 23 + x) * np.sin(t * 7 + x)
        cv2.ellipse(core, (int(x), int(y - h * 0.45 * fl)), (max(1, w // 2), max(1, int(h * 0.5 * fl))), 0, 0, 360, float(a), -1, cv2.LINE_AA)
    s0 = max(s for *_, s, _ in lst)
    c = cv2.GaussianBlur(core, (0, 0), 3 * s0); hl = cv2.GaussianBlur(core, (0, 0), 22 * s0)
    return np.clip(img + c[..., None] * np.array([1.0, 0.85, 0.55]) * 1.3 + hl[..., None] * np.array([1.0, 0.55, 0.2]) * 1.1, 0, 1)
def numeral_mask(ch, size=1100):
    f = font(size); l, t, r, b = f.getbbox(ch); m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).text((W / 2 - (l + r) / 2, H / 2 - (t + b) / 2), ch, font=f, fill=255)
    return np.asarray(m).astype(np.float32) / 255

def flow_slow(frames, speed):
    """(הועבר מ-n2.py, חסכוני בזיכרון) הילוך איטי עם אינטרפולציית תנועה (DIS): כל פריים ביניים נבנה מהזזת שני השכנים.
    frames: רשימת uint8 (או float). מחזיר באותו סוג."""
    u8 = frames[0].dtype == np.uint8
    F = (lambda i: frames[i].astype(np.float32) / 255) if u8 else (lambda i: frames[i])
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    hh, ww = frames[0].shape[:2]; gx, gy = np.meshgrid(np.arange(ww, dtype=np.float32), np.arange(hh, dtype=np.float32))
    sm = lambda f: cv2.cvtColor(cv2.resize(f if f.dtype == np.uint8 else (f * 255).astype(np.uint8), (ww // 4, hh // 4)), cv2.COLOR_RGB2GRAY)
    out = []; n = len(frames); t = 0.0; cache = {}
    while t <= n - 1:
        i = int(t); a = t - i
        if a < 0.06 or i + 1 >= n: o = frames[i]
        elif a > 0.94: o = frames[i + 1]
        else:
            if i not in cache:
                g0, g1 = sm(frames[i]), sm(frames[i + 1])
                fw = cv2.resize(dis.calc(g0, g1, None), (ww, hh)) * 4; bw = cv2.resize(dis.calc(g1, g0, None), (ww, hh)) * 4
                cache = {i: (fw, bw)}
            fw, bw = cache[i]; f0, f1 = F(i), F(i + 1)
            w0 = cv2.remap(f0, gx - fw[..., 0] * a, gy - fw[..., 1] * a, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            w1 = cv2.remap(f1, gx - bw[..., 0] * (1 - a), gy - bw[..., 1] * (1 - a), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            o = w0 * (1 - a) + w1 * a
            if u8: o = (np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8)
        out.append(o); t += speed
    return out
