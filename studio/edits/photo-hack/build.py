"""טרנד #2 של שקד (3.12) – "ככה מצלמים את החנוכייה הערב", כולו אנימציה + תלת מימד (בקשת ישראל 21:58), ופואנטה בצילום אמיתי מהבמה.
דניאל (הרכבה) · שירה (טקסט) · נטע/ליאור (מתג, ממשק מצלמה, ניצוצות) · עמית/יונתן (מעבר להבה → אור במה).

קלטים:
  /tmp/ph/3d/A/still_raw.png   – אביב: הסלון עם אור החדר דולק (1080×1920)
  /tmp/ph/3d/D/f_0001..0017.png – אביב: אור החדר כבוי, רק הנרות (720×1280, exposure +1.5, הבהוב)
  studio/real/bravo_v03.mov 8.48–9.12 – שמלת הלד על הבמה החשוכה (S8, צילום אמיתי, בלי טקסט צרוב), מואט ×2.8 (minterpolate) + עצירה על הפריים האחרון.
  (הקובייה הלבנה S39 נפסלה: היא בסטורי של 4.12 15:45. כנפי הלד – בנר 1 ובניחוש של 5.12. כדורי האור 7324 – בנר 1.)
פלט: OUT (וידאו בלבד) + OUT.json (ציר זמן למיכל, music.py) + /tmp/ph/qa_times.json (רגעים לבדיקה של רוני).
Usage: python3 build.py OUT.mp4
"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/bravo-circus-instagra/studio/edits/candles-nights')
from lib import (xx, yy, W, H, FPS, REPO, GOLD, CREAM, block, place, comp, check_safe, smooth, ramp, glow_dots, Enc, text_rgba, ink)

OUT = sys.argv[1]
T3D = os.environ.get('T3D', '/tmp/ph/3d')
# ---------- ציר זמן (שניות) ----------
T_SW_IN, T_CLICK = 2.2, 3.0                 # שלב 1: המתג נכנס, קליק – האור כבה
T_UI_IN, T_SL0, T_SL1 = 4.4, 4.9, 6.1        # שלב 2: ממשק המצלמה, הסרגל יורד
T_GLOW = 6.6                                 # שלב 3: הזוהר
T_ZOOM, T_STAGE = 9.2, 9.8                   # מעבר להבה → במה
STAGE_LEN = 2.84
TOTAL = T_STAGE + STAGE_LEN
NF = int(round(TOTAL * FPS))

# ---------- תלת מימד ----------
def lin(p): return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
A = cv2.resize(lin(f'{T3D}/A/still_raw.png'), (W, H), interpolation=cv2.INTER_AREA)
import glob
D = [(np.clip(cv2.resize(lin(p), (W, H), interpolation=cv2.INTER_LANCZOS4), 0, 1) * 255 + 0.5).astype(np.uint8) for p in sorted(glob.glob(f'{T3D}/D/f_*.png'))]   # uint8 בזיכרון (רוני: OOM)
# רוני סבב 1: בחושך אורות הרחוב בחלון בוהקים יותר מהנרות – מעמעמים את אזור החלון (מסכה רכה), כדי שהלהבות יהיו הגיבור
WIN = np.zeros((H, W), np.float32); WIN[330:900, 0:430] = 1; WIN = cv2.GaussianBlur(WIN, (0, 0), 40)[..., None]
WIN_K = 1 - 0.55 * WIN
def dframe(k):                                # 24 פריימים הלוך-חזור = הבהוב רציף
    n = len(D); k = k % (2 * n - 2)
    return (D[k] if k < n else D[2 * n - 2 - k]).astype(np.float32) / 255 * WIN_K

rng = np.random.default_rng(4)
def noise(img, amt):
    if amt <= 0: return img
    n = cv2.resize(rng.standard_normal((H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    return img + n[..., None] * amt
def sat(img, s):
    g = img.mean(2, keepdims=True); return g + (img - g) * s

def grade_A(img):
    """'תמונת טלפון' עם אור דולק: שטוחה, קרה, בלי עומק."""
    x = sat(img, 0.72) * np.array([0.96, 0.99, 1.04], np.float32)
    return np.clip(noise(0.07 + 0.86 * x, 0.012), 0, 1)

def bloom(img, thr=0.62, s1=14, s2=60, g1=0.55, g2=0.35):
    b = np.clip((img.max(2, keepdims=True) - thr) / (1 - thr), 0, 1) * img
    return img + cv2.GaussianBlur(b, (0, 0), s1) * g1 + cv2.GaussianBlur(b, (0, 0), s2) * g2 * np.array([1.0, 0.7, 0.4], np.float32)

VIG = (1 - 0.55 * (((np.mgrid[0:H, 0:W][1] - W / 2) / (W * 0.75)) ** 2 + ((np.mgrid[0:H, 0:W][0] - H * 0.47) / (H * 0.62)) ** 2)).clip(0.25, 1)[..., None].astype(np.float32)

def grade_dark(img, e):
    """e=0: חשיפה אוטומטית של הטלפון בחדר חשוך – בהיר, עכור, רועש, הלהבות שרופות.
       e=1: אחרי הורדת החשיפה – שחור עמוק, הלהבות וההשתקפויות בפליז זוהרות."""
    gain = 2.7 ** (1 - e) * 1.0 ** e
    x = np.clip(img * gain, 0, 4)
    lift = 0.11 * (1 - e)
    x = lift + (1 - lift) * x
    x = sat(x, 0.6 * (1 - e) + 1.22 * e) * (np.array([0.97, 1.0, 0.98], np.float32) * (1 - e) + np.array([1.04, 0.98, 0.9], np.float32) * e)
    crush = 0.035 * e
    x = np.clip((x - crush) / (1 - crush), 0, None) ** (1 + 0.15 * e)
    if e > 0:
        x = x * (1 - e) + bloom(x, thr=0.5, g1=0.8, g2=0.6) * e
        x = x * ((1 - e) + VIG * e)
    x = noise(x, 0.06 * (1 - e) + 0.008 * e)
    return np.clip(x, 0, 1)

def lights_off_dip(t):
    """רגע הקליק: הטלפון עוד על החשיפה של החדר המואר – כמעט שחור, ואז החשיפה האוטומטית 'נפתחת' (0.65 ש׳)."""
    q = ramp(t, T_CLICK + 0.06, 0.65); return 0.18 + 0.82 * smooth(q)

# ---------- מיקום הלהבות על המסך (מתוך הרינדור) ----------
def flames_xy():
    g = D[0].max(2) / 255.0 * WIN_K[..., 0]; m = (g > 0.97).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    c = [(st[i, cv2.CC_STAT_AREA], cen[i]) for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 30 and cen[i][1] < H * 0.6]
    c = sorted(c, key=lambda z: -z[0])[:2]
    pts = sorted([tuple(z[1]) for z in c], key=lambda p: p[0])
    return pts                                  # [שמש (מרכז), הנר הימני]
FL = flames_xy()
print('flames on screen', [(round(x), round(y)) for x, y in FL], flush=True)
SHAMASH, RIGHT = FL[0], FL[-1]
ZC = (600.0, 760.0)                             # מרכז הדחיפה האיטית
def zs(t):                                      # זום: דחיפה איטית בשלבים 0–2, ועוד קצת בזוהר
    if t < T_GLOW: return 1.0 + 0.05 * smooth(t / T_GLOW)
    return 1.05 + 0.10 * smooth(ramp(t, T_GLOW, T_ZOOM - T_GLOW))
def scr(p, s): return (ZC[0] + s * (p[0] - ZC[0]), ZC[1] + s * (p[1] - ZC[1]))

def zoom(img, s, cx, cy):
    M = np.float32([[s, 0, cx - s * cx], [0, s, cy - s * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------- גרפיקה (נטע/ליאור) ----------
SS = 3
def switch_img(on):
    """מתג אור מסוגנן: לוחית שמנת מעוגלת, מתג נדנדה, נורית קטנה. on=1 → החלק העליון לחוץ."""
    w, h = 230 * SS, 340 * SS
    im = Image.new('RGBA', (w + 80 * SS, h + 80 * SS), (0, 0, 0, 0))
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((40 * SS, 52 * SS, 40 * SS + w, 52 * SS + h), 40 * SS, fill=150)
    im.paste((10, 6, 14, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(14 * SS)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40 * SS, 40 * SS, 40 * SS + w, 40 * SS + h), 40 * SS, fill=(246, 240, 228, 255), outline=(214, 204, 186, 255), width=3 * SS)
    x0, y0, x1, y1 = 40 * SS + 55 * SS, 40 * SS + 60 * SS, 40 * SS + w - 55 * SS, 40 * SS + h - 60 * SS
    d.rounded_rectangle((x0, y0, x1, y1), 22 * SS, fill=(226, 218, 202, 255))
    mid = (y0 + y1) // 2
    if on:   # מצב "דולק": החצי התחתון בולט (מואר), העליון בצל
        d.rounded_rectangle((x0 + 6 * SS, y0 + 6 * SS, x1 - 6 * SS, mid), 18 * SS, fill=(205, 196, 178, 255))
        d.rounded_rectangle((x0 + 6 * SS, mid, x1 - 6 * SS, y1 - 6 * SS), 18 * SS, fill=(252, 249, 242, 255))
    else:
        d.rounded_rectangle((x0 + 6 * SS, y0 + 6 * SS, x1 - 6 * SS, mid), 18 * SS, fill=(252, 249, 242, 255))
        d.rounded_rectangle((x0 + 6 * SS, mid, x1 - 6 * SS, y1 - 6 * SS), 18 * SS, fill=(205, 196, 178, 255))
    cx = (x0 + x1) // 2
    led = (255, 170, 60, 255) if on else (120, 110, 100, 255)
    d.ellipse((cx - 9 * SS, y1 + 22 * SS, cx + 9 * SS, y1 + 40 * SS), fill=led)
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
SW_ON, SW_OFF = switch_img(1), switch_img(0)
from lib import font as _font
FNT_EV = _font(44)

def sun_icon(r=16, col=(255, 214, 120, 255)):
    s = 6 * r * SS; im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s // 2
    d.ellipse((c - r * SS, c - r * SS, c + r * SS, c + r * SS), fill=col)
    for k in range(8):
        a = k * np.pi / 4; r0, r1 = 1.6 * r * SS, 2.3 * r * SS
        d.line((c + r0 * np.cos(a), c + r0 * np.sin(a), c + r1 * np.cos(a), c + r1 * np.sin(a)), fill=col, width=int(3.2 * SS))
    return im.resize((s // SS, s // SS), Image.LANCZOS)
SUN = sun_icon()

def cam_ui(slider, a):
    """ממשק מצלמה גנרי (לא של מותג): פינות עינית, ריבוע פוקוס, סרגל חשיפה אנכי עם שמש, וקריאת חשיפה."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    wcol = (255, 255, 255, 215); g = (255, 214, 120, 255)
    m, L = 96, 70
    for (x, y, sx, sy) in ((m, 250, 1, 1), (W - m, 250, -1, 1), (m, 1560, 1, -1), (W - m, 1560, -1, -1)):
        d.line((x, y, x + sx * L, y), fill=wcol, width=5); d.line((x, y, x, y + sy * L), fill=wcol, width=5)
    fx, fy, fs = scr(SHAMASH, 1.045)[0], 830, 170
    d.rounded_rectangle((fx - fs, fy - fs, fx + fs, fy + fs), 14, outline=g, width=4)
    sx, y0, y1 = fx + fs + 46, fy - 150, fy + 150
    d.line((sx, y0, sx, y1), fill=(255, 214, 120, 170), width=3)
    ky = y0 + (y1 - y0) * (0.5 + 0.42 * slider)
    lay.alpha_composite(SUN, (int(sx - SUN.width / 2), int(ky - SUN.height / 2)))
    v = -1.7 * slider; txt = '0.0' if abs(v) < 0.05 else f'-{abs(v):.1f}'   # מספר = LTR (המינוס משמאל)
    d.text((sx + 34, ky), txt, font=FNT_EV, fill=(255, 226, 160, 255), anchor='lm', direction='ltr')
    arr = np.asarray(lay).astype(np.float32) / 255; arr[..., 3] *= a
    return arr

def over(dst, arr):
    al = arr[..., 3:4]; dst[:] = dst * (1 - al) + arr[..., :3] * al

def sparkle(img, x, y, r, a, t):
    """✨ מצויר (הגופן לא מציג אמוג'י): כוכב ארבע-קרני זהוב עם הילה."""
    if a <= 0: return img
    lay = np.zeros((H, W), np.float32); rr = r * (0.9 + 0.1 * np.sin(t * 9))
    for ang in (0, np.pi / 2):
        pts = []
        for k in range(4):
            aa = ang + k * np.pi / 2
            pts += [(x + rr * np.cos(aa), y + rr * np.sin(aa)), (x + 0.18 * rr * np.cos(aa + np.pi / 4), y + 0.18 * rr * np.sin(aa + np.pi / 4))]
        cv2.fillPoly(lay, [np.int32(pts)], 1.0, cv2.LINE_AA)
    for dx, dy, s in ((-0.9, -0.8, 0.45), (0.8, 0.9, 0.3)):
        cx, cy, r2 = x + dx * r, y + dy * r, r * s
        pts = []
        for k in range(4):
            aa = k * np.pi / 2
            pts += [(cx + r2 * np.cos(aa), cy + r2 * np.sin(aa)), (cx + 0.2 * r2 * np.cos(aa + np.pi / 4), cy + 0.2 * r2 * np.sin(aa + np.pi / 4))]
        cv2.fillPoly(lay, [np.int32(pts)], 1.0, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay, (0, 0), 10) * 0.9
    out = img + (lay[..., None] * np.array([1.0, 0.9, 0.6]) + g[..., None] * np.array([1.0, 0.7, 0.3])) * a
    return np.clip(out, 0, 1)

# ---------- טקסט (שירה/אורי) ----------
TX_HOOK = block(['החנוכייה שלכם', 'יוצאת ככה בתמונות?'], 92, maxw=700)
TX_1 = block(['1. מכבים את האור'], 96, *GOLD, glow=14, maxw=760)
TX_2 = block(['2. מורידים חשיפה'], 96, *GOLD, glow=14, maxw=760)
TX_3 = block(['וזה כל הסוד'], 104, *GOLD, glow=16, maxw=760)
TX_4 = block(['ככה זה נראה', 'אצלנו בכל מופע'], 92, maxw=760)   # הדס: לא 'כל ערב' – אין מופע ב-4.12 ורוב המופעים בצהריים (tour.yaml)
TY = 420                                         # מרכז הטקסט העליון (מעל הלהבות, בתוך y 269–1510)
def tin(t, t0, t1, d=0.18): return min(ramp(t, t0, d), 1 - ramp(t, t1 - d, d))

# ---------- הבמה (צילום אמיתי) ----------
STAGE_MP4 = '/tmp/ph/stage_dress.mp4'
if not os.path.exists(STAGE_MP4):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '8.48', '-t', '0.64', '-i', f'{REPO}/studio/real/bravo_v03.mov', '-an',
                    '-vf', 'scale=1080:1920:flags=lanczos,setpts=2.8*PTS,minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:vsbmc=1,eq=contrast=1.05:saturation=1.05',
                    '-c:v', 'libx264', '-crf', '14', STAGE_MP4], check=True)
def read_all(p):
    pr = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return [np.frombuffer(pr[i:i + W * H * 3], np.uint8).reshape(H, W, 3).copy() for i in range(0, len(pr) - W * H * 3 + 1, W * H * 3)]
STAGE = read_all(STAGE_MP4)
print('stage frames', len(STAGE), flush=True)
from PIL import Image as _I
LOGO = _I.open('/tmp/fc/logo_key.png'); LOGO = LOGO.resize((480, int(LOGO.height * 480 / LOGO.width)), _I.LANCZOS)

# ---------- הרכבה ----------
QF = [int(x) for x in os.environ.get('QF', '').split(',') if x]   # בדיקה מהירה: רק הפריימים האלה, כ-PNG
enc = None if QF else Enc(OUT)
for fi in (QF or range(NF)):
    t = fi / FPS
    if t < T_STAGE:
        s = zs(t)
        if t < T_CLICK + 0.06:
            img = grade_A(A)
        elif t < T_SL0:
            img = grade_dark(dframe(fi), 0.0) * lights_off_dip(t)
        else:
            e = smooth(ramp(t, T_SL0, T_SL1 - T_SL0))
            img = grade_dark(dframe(fi), e)
        img = zoom(img, s, *ZC)
        # מעבר: דחיפה מהירה אל הלהבה הימנית (הנר הראשון) עד שהיא ממלאת את המסך באור
        if t >= T_ZOOM:
            q = smooth(ramp(t, T_ZOOM, T_STAGE - T_ZOOM))
            rx, ry = scr(RIGHT, s); ry -= 18
            img = zoom(img, 1 + 4 * q ** 1.8, rx, ry)
            # האור של הלהבה גדל עד שהוא ממלא את המסך (עיגול אור חם שמתרחב מהלהבה)
            R = 60 + 2000 * q ** 1.3
            gl = np.exp(-(((xx - rx) ** 2 + (yy - ry) ** 2) / (R * R)))[..., None]
            img = np.clip(img + gl * np.array([1.0, 0.82, 0.55], np.float32) * (0.6 + 1.4 * q), 0, 1)
        # שלב 1: מתג
        if T_SW_IN <= t < T_UI_IN:
            a = tin(t, T_SW_IN, T_UI_IN - 0.05, 0.22); pop = 0.85 + 0.15 * smooth(ramp(t, T_SW_IN, 0.25))
            sw = SW_ON if t < T_CLICK else SW_OFF
            if t >= T_CLICK - 0.08 and t < T_CLICK + 0.08: pop *= 0.96            # לחיצה
            im2 = sw.resize((int(sw.width * pop), int(sw.height * pop)), _I.LANCZOS)
            comp(img, im2, 540 - im2.width // 2, 1290 - im2.height // 2, a)
        # שלב 2: ממשק מצלמה
        if T_UI_IN <= t < T_GLOW:
            a = tin(t, T_UI_IN, T_GLOW, 0.2)
            over(img, cam_ui(smooth(ramp(t, T_SL0, T_SL1 - T_SL0)), a))
        # שלב 3: ניצוצות זהב עדינים סביב הלהבות
        if T_GLOW <= t < T_ZOOM + 0.3:
            a = tin(t, T_GLOW, T_ZOOM + 0.3, 0.4) * 0.8
            r2 = np.random.default_rng(fi // 2); pts = []
            for k in range(16):
                ang = r2.uniform(0, 2 * np.pi); rad = r2.uniform(40, 220)
                bx, by = (SHAMASH if k % 2 else RIGHT)
                pts.append((ZC[0] + s * (bx - ZC[0]) + rad * np.cos(ang), ZC[1] + s * (by - ZC[1]) + rad * np.sin(ang) - 40, r2.uniform(1, 3), a * r2.uniform(0.3, 1)))
            img = glow_dots(img, pts, sigma=5, gain=1.3)
            # הילה חמה סביב שתי הלהבות (השמש + הנר הראשון), עם הבהוב
            fl = 1 + 0.08 * np.sin(t * 17) * np.sin(t * 5.3)
            img = glow_dots(img, [(*scr(SHAMASH, s), 10, a * fl), (*scr(RIGHT, s), 10, a * fl)], col=(1.0, 0.6, 0.25), sigma=55, gain=3.0)
        # טקסטים
        if t < T_CLICK + 0.1:
            img *= 1 - 0.32 * np.exp(-((yy - TY) / 150) ** 2)[..., None]
        place(img, TX_HOOK, 540, TY, 1 - ramp(t, T_SW_IN - 0.15, 0.15), 'hook')
        place(img, TX_1, 540, TY, tin(t, T_SW_IN, T_UI_IN, 0.18), 'step1')
        place(img, TX_2, 540, TY, tin(t, T_UI_IN, T_GLOW, 0.18), 'step2')
        a3 = tin(t, T_GLOW + 0.15, T_ZOOM, 0.25)
        place(img, TX_3, 560, TY, a3, 'step3')
        if a3 > 0:
            l0 = 560 - TX_3.width / 2 + ink(TX_3)[2]
            img = sparkle(img, l0 - 48, TY - 10, 34, a3, t)
    else:
        u = t - T_STAGE; k = min(len(STAGE) - 1, int(u * FPS))
        img = zoom(STAGE[k].astype(np.float32) / 255, 1.0 + 0.05 * smooth(min(1, u / STAGE_LEN)), 540, 900)   # אחרי סוף השוט – עצירה על הפריים האחרון עם דחיפה איטית
        f = 1 - smooth(ramp(u, 0, 0.35))                 # האור של הלהבה הופך לאור הבמה
        img = np.clip(img + f ** 1.5 * np.array([1.0, 0.86, 0.62], np.float32) * 1.1, 0, 1)
        place(img, TX_4, 540, 375, ramp(u, 0.25, 0.25), 'punch')
        a = smooth(ramp(u, 1.3, 0.4))
        img *= 1 - 0.45 * a * (np.clip((yy - 1250) / 150, 0, 1) * np.clip((1720 - yy) / 140, 0, 1))[..., None]   # הצללה רכה מאחורי הלוגו
        comp(img, LOGO, 540 - LOGO.width // 2, 1380, a)
        if a > 0.5:
            from lib import SAFE
            al = np.asarray(LOGO)[..., 3]; r = np.where(al.max(1) > 128)[0]; c = np.where(al.max(0) > 128)[0]
            SAFE.append(('logo', 540 - LOGO.width // 2 + c[0], 1380 + r[0], 540 - LOGO.width // 2 + c[-1], 1380 + r[-1]))
    if QF: cv2.imwrite(f'/tmp/ph/qf_{fi:03d}.png', cv2.cvtColor((np.clip(img, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR)); continue
    enc.write(img)
if QF: sys.exit(0)
enc.close()
ok = check_safe()
tl = dict(fps=FPS, total=TOTAL, total_frames=NF, click=T_CLICK, sw_in=T_SW_IN, ui_in=T_UI_IN, sl0=T_SL0, sl1=T_SL1, glow=T_GLOW,
          zoom=T_ZOOM, stage=T_STAGE, stage_src=['v03', 8.48, 9.12], flames=FL)
json.dump(tl, open(OUT + '.json', 'w'), indent=1)
cuts = [0, T_SW_IN, T_CLICK, T_UI_IN, T_SL0, T_SL1, T_GLOW, T_ZOOM, T_STAGE, T_STAGE + 1.3, TOTAL - 1 / FPS]
json.dump(sorted(set(round(c, 2) for c in cuts)), open('/tmp/ph/qa_times.json', 'w'))
print('built', OUT, NF, 'frames', round(TOTAL, 2), 's', 'safe', ok)
