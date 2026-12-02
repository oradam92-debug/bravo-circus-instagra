"""סדרה מרגשת 2.12 – "הכירו את הלהקה".
מסגרת קשת זהב-כחול לילה (מוטיב השער של התפאורה, כוכבי 8 קצוות), רגע אמיתי אחד איטי בפנים,
דחיפה איטית, וינייט, אבק באלומת אור (אנימציה דו-ממדית), ובסוף התמוססות ללוגו + "חנוכה 2026".
Usage: python3 build_emotional.py <piece> <out.mp4> <audio.wav>
piece: net | straps | ahinoam
טקסט עברי: Pillow + raqm (RTL), Secular One. כל הטקסט בתוך x 84-902, y 269-1510.
"""
import sys, subprocess, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = '/home/claude/bravo-circus-instagra'
FONT = f'{REPO}/brand/fonts/SecularOne-Regular.ttf'
W, H, FPS = 1080, 1920, 25
piece, OUT, AUDIO = sys.argv[1], sys.argv[2], sys.argv[3]

# ---------------- per-piece config ----------------
CFG = {
    'net': dict(src='/tmp/emo/net_slow.mp4', still=None, title='האקרובטית ברשת', sub=None,
                credit=None, z0=1.0, z1=1.14, c0=(540, 620), c1=(550, 800), vig_c=(0.5, 0.5), top_feather=260,
                grade=dict(sat=0.85, gamma=1.18, gain=0.92)),
    'straps': dict(src='/tmp/emo/straps_slow.mp4', still=None, title='האקרובטית ברצועות', sub=None,
                   credit=None, z0=1.04, z1=1.16, c0=(540, 1000), c1=(540, 1060), vig_c=(0.5, 0.55),
                   grade=dict(sat=0.9, gamma=1.05, gain=1.05)),
    'ahinoam': dict(src=None, still=f'{REPO}/studio/real/photos/2026-12-01_acro-flip.jpg', title='אחינועם',
                    sub='מנחת המופע', credit='צילום: Alena Circus Photo', still_dur=10.4,
                    z0=1.06, z1=1.24, c0=(540, 800), c1=(530, 775), vig_c=(0.48, 0.5), top_feather=1,
                    grade=dict(sat=1.0, gamma=1.0, gain=1.0)),
}[piece]

# ---------------- timeline ----------------
T_VID_IN = 1.6        # footage starts fading in
VID_FADE = 1.6
if CFG['src']:
    n_src = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                                'stream=nb_read_frames', '-of', 'csv=p=0', CFG['src']], capture_output=True, text=True).stdout.strip().split(',')[0])
    vid_len = n_src / FPS
else:
    vid_len = CFG['still_dur']
T_VID_END = T_VID_IN + vid_len          # last source frame (then freeze + continue push)
T_DISS = T_VID_END - 0.4                 # dissolve to logo starts
DISS = 2.2
T_LOGO = T_DISS + 1.1
TOTAL = round(T_LOGO + 4.6, 2)
NF = int(round(TOTAL * FPS))

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def ramp(t, a, d):
    return ease((t - a) / d) if d > 0 else float(t >= a)

# ---------------- frame (arch window) ----------------
SS = 2
AX0, AX1, AYS, ABOT = 62, 1018, 600, 1858     # window: sides x, arch springline y, bottom
ACX, ARX, ARY = 540, (AX1 - AX0) / 2, 520       # arch ellipse (apex y = AYS-ARY = 80)

def arch_path(off, n=400):
    """closed polygon of the window boundary offset outward by `off` px."""
    pts = []
    for i in range(n + 1):
        th = math.pi * i / n                    # 0 (right) .. pi (left)
        pts.append((ACX + (ARX + off) * math.cos(th), AYS - (ARY + off) * math.sin(th)))
    pts += [(AX0 - off, ABOT + off), (AX1 + off, ABOT + off)]
    return pts

def window_mask():
    im = Image.new('L', (W * SS, H * SS), 0)
    ImageDraw.Draw(im).polygon([(x * SS, y * SS) for x, y in arch_path(0)], fill=255)
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255

def star8(d, cx, cy, r, fill):
    pts = []
    for i in range(16):
        a = math.pi * i / 8 - math.pi / 2
        rr = r if i % 2 == 0 else r * (0.42 if i % 4 == 0 else 0.36)
        if i % 4 == 2: rr = r * 0.62  # 8 points: 4 long, 4 short
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)

def frame_layer():
    """gold line art (alpha) of the frame."""
    im = Image.new('L', (W * SS, H * SS), 0)
    d = ImageDraw.Draw(im)
    for off, wdt in [(6, 5), (20, 2), (-10, 1)]:
        p = [(x * SS, y * SS) for x, y in arch_path(off)]
        d.line(p + [p[0]], fill=255, width=wdt * SS, joint='curve')
    # dotted inner bead line along arch
    for i in range(0, 61):
        th = math.pi * i / 60
        x, y = ACX + (ARX + 32) * math.cos(th), AYS - (ARY + 32) * math.sin(th)
        d.ellipse([(x - 2.2) * SS, (y - 2.2) * SS, (x + 2.2) * SS, (y + 2.2) * SS], fill=255)
    # stars at springline + bottom corners, small keystone star at apex
    for (cx, cy, r) in [(AX0 + 6, AYS, 30), (AX1 - 6, AYS, 30), (AX0 + 6, ABOT - 6, 22), (AX1 - 6, ABOT - 6, 22), (ACX, AYS - ARY - 6, 34)]:
        d.ellipse([(cx - r * 0.75) * SS, (cy - r * 0.75) * SS, (cx + r * 0.75) * SS, (cy + r * 0.75) * SS], fill=0)
        star8(d, cx * SS, cy * SS, r * SS, 255)
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255

def frame_param():
    """0..1 along the frame from bottom corners up to apex (for draw-on)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    side = (ABOT - yy) / (ABOT - AYS) * 0.55
    th = np.arctan2(np.maximum(AYS - yy, 0) / ARY, np.abs(xx - ACX) / ARX)
    arch = 0.55 + 0.45 * th / (math.pi / 2)
    return np.where(yy >= AYS, np.clip(side, 0, 0.55), arch)

def gold_rgb():
    y = np.linspace(0, 1, H)[:, None]
    base = np.array([0.96, 0.82, 0.45]) * (0.85 + 0.15 * np.cos(y * 9.0)) [..., None]
    return np.broadcast_to(base, (H, W, 3)).astype(np.float32)

GOLD_HI = np.array([1.0, 0.95, 0.78], np.float32)
GOLD = np.array([0.95, 0.76, 0.36], np.float32)

def outside_bg(rng):
    """deep night-blue/purple surround with faint stars."""
    yy = np.linspace(0, 1, H)[:, None, None]
    top = np.array([0.035, 0.035, 0.11]); bot = np.array([0.06, 0.03, 0.10])
    bg = (top * (1 - yy) + bot * yy) * np.ones((1, W, 1))
    for _ in range(160):
        x, y = rng.integers(0, W), rng.integers(0, H)
        bg[y, x] += rng.uniform(0.15, 0.45)
    bg = cv2.GaussianBlur(bg.astype(np.float32), (0, 0), 0.8)
    return bg.astype(np.float32)

# ---------------- text ----------------
def font(sz):
    return ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)

def text_rgba(txt, sz, color, glow=0, shadow=True):
    f = font(sz)
    l, t, r, b = f.getbbox(txt, direction='rtl', language='he')
    pad = 30
    w, h = r - l + 2 * pad, b - t + 2 * pad
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).text((pad - l, pad - t), txt, font=f, fill=255, direction='rtl', language='he')
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if shadow:
        sh = m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.85))
        out.paste(Image.new('RGBA', (w, h), (0, 0, 0, 255)), (0, 0), sh)
    if glow:
        g = m.filter(ImageFilter.GaussianBlur(glow)).point(lambda v: int(v * 0.55))
        out.alpha_composite(Image.merge('RGBA', [Image.new('L', (w, h), c) for c in (255, 200, 110)] + [g]))
    # vertical gold gradient fill
    grad = np.zeros((h, w, 3), np.float32)
    yy = np.linspace(0, 1, h)[:, None]
    c0, c1 = np.array(color[0], np.float32), np.array(color[1], np.float32)
    grad[:] = (c0 * (1 - yy[..., None]) + c1 * yy[..., None])
    fill = Image.fromarray(np.dstack([grad, np.asarray(m)]).astype(np.uint8), 'RGBA')
    out.alpha_composite(fill)
    return out

def place(layer_list, im, cx, y):
    layer_list.append((im, int(cx - im.width / 2), int(y)))

GOLD_TXT = ((255, 238, 180), (214, 160, 60))
SOFT_TXT = ((240, 226, 200), (210, 190, 150))
top_small = text_rgba('הכירו את הלהקה', 52, SOFT_TXT, glow=0)
def fit(txt, sz, maxw=690):  # centered: 540±345 stays inside TikTok-safe x 84–902
    while font(sz).getlength(txt, direction='rtl', language='he') > maxw: sz -= 2
    return sz
title = text_rgba(CFG['title'], fit(CFG['title'], 138), GOLD_TXT, glow=18)
sub = text_rgba(CFG['sub'], 50, SOFT_TXT) if CFG['sub'] else None
credit = text_rgba(CFG['credit'], 30, ((225, 225, 225), (200, 200, 200))) if CFG['credit'] else None
logo = Image.open('/tmp/emo/logo_key.png')
logo = logo.resize((690, int(logo.height * 690 / logo.width)), Image.LANCZOS)
house = text_rgba('מבית בראבו', 54, SOFT_TXT)
hanuka = text_rgba('חנוכה 2026', 92, GOLD_TXT, glow=16)

def comp_rgba(dst, im, x, y, a=1.0):
    """alpha-composite PIL RGBA onto float dst (H,W,3) with extra opacity a."""
    if a <= 0: return
    arr = np.asarray(im).astype(np.float32) / 255
    h, w = arr.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    s = arr[y0 - y:y1 - y, x0 - x:x1 - x]
    al = s[..., 3:4] * a
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - al) + s[..., :3] * al

# ---------------- source frames ----------------
def src_frames():
    if CFG['src']:
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', CFG['src'], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        fr = []
        while True:
            b = p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            fr.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
        return fr
    im = Image.open(CFG['still']).convert('RGB')
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0 = (im.width - W) // 2
    return [np.asarray(im.crop((x0, 0, x0 + W, H)))]

def grade(img, g):
    x = img.astype(np.float32) / 255
    x = np.power(x, g['gamma']) * g['gain']
    lum = x.mean(2, keepdims=True)
    x = lum + (x - lum) * g['sat']
    return np.clip(x, 0, 1)

TOPF = None
if CFG.get('top_feather'):
    TOPF = np.clip(np.arange(H, dtype=np.float32) / CFG['top_feather'], 0, 1)[:, None, None] ** 1.5

def pushed(img, z, c):
    if TOPF is not None:   # source top edge fades to darkness, never mirrored
        img = (img.astype(np.float32) * TOPF).astype(np.uint8)
        M = np.float32([[z, 0, W / 2 - z * c[0]], [0, z, H / 2 - z * c[1]]])
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    M = np.float32([[z, 0, W / 2 - z * c[0]], [0, z, H / 2 - z * c[1]]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

# ---------------- particles (2D animation) ----------------
rng = np.random.default_rng({'net': 3, 'straps': 7, 'ahinoam': 11}[piece])
NP = 140
P = dict(x=rng.uniform(80, 1000, NP), y=rng.uniform(150, 1800, NP), vx=rng.normal(0, 4, NP), vy=rng.uniform(-14, -4, NP),
         r=rng.uniform(1.0, 3.2, NP), ph=rng.uniform(0, 6.28, NP), fr=rng.uniform(0.4, 1.3, NP), br=rng.uniform(0.25, 0.9, NP))

def dust(t):
    lay = np.zeros((H, W), np.float32)
    xs = P['x'] + P['vx'] * t + 10 * np.sin(P['ph'] + t * 0.5)
    ys = (P['y'] + P['vy'] * t) % 1700 + 150
    for x, y, r, ph, fr, br in zip(xs, ys, P['r'], P['ph'], P['fr'], P['br']):
        a = br * (0.5 + 0.5 * math.sin(ph + t * fr * 2))
        cv2.circle(lay, (int(x), int(y)), int(max(r, 1)), a, -1, cv2.LINE_AA)
    return cv2.GaussianBlur(lay, (0, 0), 1.6)

def beam_mask():
    """soft cone of light from top center (2D)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    apex = (ACX, 60)
    half = 0.10 + (yy - apex[1]) / H * 0.30
    dx = np.abs(xx - apex[0]) / np.maximum(yy - apex[1] + 1, 1)
    m = np.clip(1 - dx / np.maximum(half, 1e-3), 0, 1) ** 1.6 * np.clip((yy - apex[1]) / 300, 0, 1)
    return cv2.GaussianBlur(m, (0, 0), 25) * (1 - yy / H * 0.6)

# ---------------- precompute ----------------
WIN = window_mask()[..., None]
FRM = frame_layer()
FPAR = frame_param()
BG = outside_bg(np.random.default_rng(5))
BEAM = beam_mask()[..., None]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vc = CFG['vig_c']
VIG = np.clip(1 - (((xx / W - vc[0]) / 0.62) ** 2 + ((yy / H - vc[1]) / 0.60) ** 2), 0, 1) ** 0.9
VIG = (0.18 + 0.82 * VIG)[..., None]
TOPDARK = (np.clip(1 - (yy - 200) / 520, 0, 1) ** 1.5 * 0.75)[..., None]   # darken behind title
SWEEP_X = (xx + yy * 0.45)

if OUT == '--plan':
    print(f'{TOTAL} {T_LOGO}'); sys.exit()
frames = src_frames()
print(piece, 'src frames', len(frames), 'TOTAL', TOTAL, 'vid_end', T_VID_END, 'logo', T_LOGO, flush=True)

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', AUDIO, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-profile:v', 'high',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', str(TOTAL), OUT],
                       stdin=subprocess.PIPE)

for i in range(NF):
    t = i / FPS
    # --- footage inside window ---
    k = (t - T_VID_IN) / max(vid_len, 1e-6)
    u = ease(min(max((t - T_VID_IN) / (T_DISS + DISS - T_VID_IN), 0), 1))  # push progress across whole life
    z = CFG['z0'] + (CFG['z1'] - CFG['z0']) * u
    c = tuple(CFG['c0'][j] + (CFG['c1'][j] - CFG['c0'][j]) * u for j in range(2))
    si = min(max(int(round((t - T_VID_IN) * FPS)), 0), len(frames) - 1)
    img = grade(pushed(frames[si], z, c), CFG['grade'])
    img = img * VIG
    img = img * (1 - TOPDARK)
    vid_a = ramp(t, T_VID_IN, VID_FADE) * (1 - ramp(t, T_DISS, DISS))
    # beam + dust (2D animation) live in the window
    beam_a = 0.10 * ramp(t, 0.2, 1.6) * (1 - 0.6 * ramp(t, T_DISS, DISS))
    dst = dust(t)[..., None] * (0.35 + 0.65 * BEAM[..., 0:1] * 2) * ramp(t, 0.3, 1.5)
    inner = img * vid_a + BEAM * beam_a * np.array([1.0, 0.92, 0.75]) + dst * np.array([1.0, 0.9, 0.7]) * 0.55
    # logo backdrop: deep night blue with soft glow behind the logo
    logo_a = ramp(t, T_LOGO - 0.5, 1.6)
    glow = np.exp(-(((xx - 540) / 520) ** 2 + ((yy - 1000) / 420) ** 2))[..., None]
    inner = inner + glow * np.array([0.10, 0.06, 0.16]) * ramp(t, T_DISS, DISS)
    out = BG * (1 - WIN) + np.clip(inner, 0, 1) * WIN
    # --- frame gold: draw-on + sweeps ---
    p = ease(t / 1.7)
    drawn = (FPAR <= p * 1.0001).astype(np.float32) * FRM
    head = np.exp(-((FPAR - p) / 0.012) ** 2) * FRM * (1 - ramp(t, 1.7, 0.4))
    sweep = 0.0
    for t0 in (1.4, T_LOGO + 0.6):
        sp = (t - t0) / 1.6
        if 0 <= sp <= 1:
            cx = -400 + sp * (W + 1300)
            sweep = sweep + np.exp(-((SWEEP_X - cx) / 90) ** 2)
    twinkle = 0.08 * math.sin(t * 1.3)
    gcol = GOLD * (0.85 + twinkle) + (GOLD_HI - GOLD) * np.clip(sweep, 0, 1)[..., None] if isinstance(sweep, np.ndarray) else GOLD * (0.85 + twinkle)
    fa = np.clip(drawn + head * 1.5, 0, 1)[..., None]
    out = out * (1 - fa) + gcol * fa + (head[..., None] * np.array([1.0, 0.9, 0.6]) * 0.8)
    out = np.clip(out, 0, 1)
    # --- text ---
    u8 = out  # float
    txt_out = 1 - ramp(t, T_DISS, DISS * 0.7)
    comp_rgba(u8, top_small, int(540 - top_small.width / 2), 280, ramp(t, 2.2, 0.9) * txt_out)
    ty = 340
    comp_rgba(u8, title, int(540 - title.width / 2), ty, ramp(t, 2.7, 1.2) * txt_out)
    if sub:
        comp_rgba(u8, sub, int(540 - sub.width / 2), ty + title.height - 40, ramp(t, 3.3, 1.0) * txt_out)
    if credit:
        comp_rgba(u8, credit, int(540 - credit.width / 2), 1440, ramp(t, 2.4, 1.0) * txt_out * 0.85)
    # --- logo end card ---
    if logo_a > 0:
        sc = 0.95 + 0.05 * ease((t - T_LOGO + 0.5) / 3.0)
        lg = logo.resize((int(logo.width * sc), int(logo.height * sc)), Image.LANCZOS)
        comp_rgba(u8, lg, int(540 - lg.width / 2), int(860 - lg.height / 2), logo_a)
        comp_rgba(u8, house, int(540 - house.width / 2), 1010, ramp(t, T_LOGO + 0.3, 1.0))
        comp_rgba(u8, hanuka, int(540 - hanuka.width / 2), 1120, ramp(t, T_LOGO + 0.9, 1.2))
    # gentle final dip (last 0.4 s, logo stays readable)
    u8 = u8 * (1 - 0.3 * ramp(t, TOTAL - 0.4, 0.4))
    # fade from black at start
    u8 = u8 * ramp(t, 0.0, 0.25)
    enc.stdin.write((np.clip(u8, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    if i % 50 == 0: print(i, '/', NF, flush=True)
enc.stdin.close(); enc.wait()
print('done', OUT, TOTAL)
