# "רגע… משהו על העדשה" – טרנד שקד 4.12 #1 (Wipe the Lens) · הפקה יומית 4.12
# פריים 0 מטושטש (בוקה של אורות הבמה) ← ניגוב ← חד. פעמיים: הג'אגלר בלבן, ואז הליצן והדלי.
# צילום אמיתי בלבד (v01), בלי AI, בלי קלינג. הטשטוש והניגוב – עריכה.
# הרצה: python3 studio/edits/wipe-lens/build.py  (מתוך שורש המאגר)
import os, subprocess, math, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

R = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
SRC = f'{R}/media/tiktok/real/promo-full-60s.mp4'          # = v01
OUT = f'{R}/media/incoming/2026-12-04_wipe-the-lens.mp4'
TMP = '/tmp/wipelens'; os.makedirs(TMP, exist_ok=True)
W, H, FPS = 1080, 1920, 25
FONT = f'{R}/brand/fonts/SecularOne-Regular.ttf'


def grab(ss, t, slow):
    vf = (f'scale={W}:{H},setsar=1,setpts={slow}*PTS,'
          f'minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(t), '-i', SRC, '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return [f.copy() for f in np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)]


def blurred(img):
    """'עדשה מלוכלכת': טשטוש חזק (בוקה), קצת הילה וחלב."""
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b = cv2.GaussianBlur(small, (0, 0), 14)
    b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
    glow = cv2.GaussianBlur(b, (0, 0), 40)
    out = 0.75 * b + 0.45 * glow + 12
    return np.clip(out, 0, 255).astype(np.uint8)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


XS = np.arange(W, dtype=np.float32)[None, :]
YS = np.arange(H, dtype=np.float32)[:, None]


def wipe(sharp, blur, p):
    """ניגוב מימין לשמאל, קצה אלכסוני רך עם פס 'מריחה'. p=0 הכל מטושטש, p=1 הכל חד."""
    edge = (1 - p) * (W + 500) - 250 + (YS - H / 2) * 0.18   # x של הקצה בכל שורה
    m = np.clip((XS - edge) / 110.0, 0, 1)                    # ימינה מהקצה = חד
    m3 = m[..., None]
    out = sharp.astype(np.float32) * m3 + blur.astype(np.float32) * (1 - m3)
    # פס מריחה בהיר ליד הקצה (כמו שרוול שעובר על העדשה)
    band = np.exp(-((XS - edge + 40) / 60.0) ** 2)[..., None] * (1.0 if 0 < p < 1 else 0)
    smear = cv2.blur(sharp, (61, 1)).astype(np.float32) * 1.08 + 10
    out = out * (1 - 0.65 * band) + smear * 0.65 * band
    return np.clip(out, 0, 255).astype(np.uint8)


_fonts = {}
BOXES = []


def text(img, s, size, y):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    f = _fonts[size]
    im = Image.fromarray(img).convert('RGBA')
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bb = d.textbbox((0, 0), s, font=f, direction='rtl', language='he', stroke_width=7)
    w = bb[2] - bb[0]
    x = (W - 140) // 2 + 30 - w // 2          # מרכז האזור הבטוח (ממשק ~140 פיקס׳ מימין)
    d.text((x - bb[0], y), s, font=f, fill=(255, 255, 255, 255), direction='rtl', language='he',
           stroke_width=7, stroke_fill=(20, 10, 40, 255))
    BOXES.append((x, y + bb[1], x + w, y + bb[3]))
    return np.array(Image.alpha_composite(im, lay).convert('RGB'))


def put(frames, i0, i1, s, size=92, y=300):
    for i in range(max(0, i0), min(len(frames), i1)):
        frames[i] = text(frames[i], s, size, y)


def segment(src_frames, blur_n, wipe_n):
    out = []
    for i, f in enumerate(src_frames):
        if i < blur_n:
            out.append(blurred(f))
        elif i < blur_n + wipe_n:
            p = ease((i - blur_n + 1) / wipe_n)
            out.append(wipe(f, blurred(f), p))
        else:
            out.append(f)
    return out


# --- שוט 1: הג'אגלר בלבן, v01 38.10–38.95. החלק המטושטש + הניגוב ב-×5 (תחת הטשטוש לא רואים
#     ארטיפקטים של אינטרפולציה), החלק החד ב-×2 בלבד – כדי שהידיים והכדורים לא "יימרחו". ---
BA, WA = 45, 10          # 1.80 ש׳ מטושטש, ניגוב 0.40 ש׳
A_blur = grab(38.10, 0.50, 5.0)[:BA + WA]        # 48 פריימים = 0.384 ש׳ מקור
A_sharp = grab(38.10 + (BA + WA) / FPS / 5.0, 0.60, 2.0)[:int((38.94 - 38.10 - (BA + WA) / FPS / 5.0) * 2.0 * FPS)]   # עד 38.94 (ב-38.97 קאט לקובייה)
A_src = A_blur + A_sharp
# --- שוט 2: הליצן והדלי, v01 47.58–49.10, הילוך איטי ×3.4 ---
B_src = grab(47.58, 1.65, 3.4)[:int(1.52 * 3.4 * FPS)]   # עד 49.10 (אחרי זה יד עם דלי שני חוצה את הפנים)
print('frames', len(A_blur), len(A_sharp), len(B_src))

BB, WB = 25, 10          # 1.00 ש׳ מטושטש, ניגוב 0.40 ש׳
A = segment(A_src, BA, WA)
B = segment(B_src, BB, WB)

put(A, 0, BA + 3, 'רגע… משהו על העדשה')           # ההוק מלא כבר בפריים 0
put(A, BA + WA + 2, len(A), 'עכשיו רואים')
put(B, 0, BB + 3, 'שוב כתם?')

allf = A + B
dur = len(allf) / FPS
wipes = [BA, len(A) + BB]
reveal_full = [BA + WA, len(A) + BB + WB]
cuts = [0, len(A), len(allf)]
open(f'{TMP}/meta.txt', 'w').write(
    f'frames={len(allf)} dur={dur:.2f}\ncuts={cuts}\nwipes={wipes}\nreveal={reveal_full}\n'
    f'text x={min(b[0] for b in BOXES)}-{max(b[2] for b in BOXES)} y={min(b[1] for b in BOXES)}-{max(b[3] for b in BOXES)}\n')
print(open(f'{TMP}/meta.txt').read())

p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                      '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                      '-pix_fmt', 'yuv420p', f'{TMP}/video.mp4'], stdin=subprocess.PIPE)
for f in allf:
    p.stdin.write(np.ascontiguousarray(f).tobytes())
p.stdin.close(); p.wait()

# --- סאונד: מוזיקת המופע בלבד (v01 מ-24.0). עמום (low-pass) כשהעדשה מטושטשת, נפתח בניגוב.
#     "סוויש" מסונתז בכל ניגוב. נרמול ל--14 LUFS. ---
sr = 48000
n = int((dur + 0.2) * sr)
def dec(af):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '24.0', '-t', f'{dur + 0.2:.3f}', '-i', SRC, '-af', af,
                          '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, '<f4').reshape(-1, 2)
    return np.pad(a, ((0, max(0, n - len(a))), (0, 0)))[:n]
full = dec('anull')
muff = dec('lowpass=f=450,lowpass=f=450,volume=1.6')
g = np.ones(n, np.float32)                         # 1 = פתוח, 0 = עמום
t = np.arange(n) / sr
for (b0, b1) in [(0, BA + WA), (len(A), len(A) + BB + WB)]:
    s0, s1 = b0 / FPS, b1 / FPS
    ramp = np.clip((t - (s1 - 0.35)) / 0.35, 0, 1)
    inside = (t >= s0) & (t < s1)
    g[inside] = ramp[inside]
mix = full * g[:, None] + muff * (1 - g[:, None])
rng = np.random.default_rng(7)
for wi in wipes:
    t0 = int(wi / FPS * sr); L = int(0.42 * sr)
    noise = rng.standard_normal(L).astype(np.float32)
    env = np.sin(np.linspace(0, math.pi, L)) ** 3
    sm = np.convolve(noise, np.ones(6) / 6, 'same')
    seg = (sm * env * 0.4)[: max(0, min(L, n - t0))]
    mix[t0:t0 + len(seg)] += seg[:, None] * np.array([0.8, 1.0])   # עובר מימין לשמאל
ne = int(dur * sr); mix[ne - int(0.4 * sr):ne] *= np.linspace(1, 0, int(0.4 * sr))[:, None]; mix[ne:] = 0
mix.astype('<f4').tofile(f'{TMP}/mix.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', f'{TMP}/mix.f32',
                f'{TMP}/mix.wav'], check=True)
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{TMP}/mix.wav', '-af',
                    'loudnorm=I=-14:TP=-2:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/mix.wav', '-af',
                f"loudnorm=I=-14:TP=-2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
                f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,"
                f"alimiter=limit=0.7:level=false", '-ar', str(sr), f'{TMP}/mix_n.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/video.mp4', '-i', f'{TMP}/mix_n.wav',
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', str(sr),
                '-t', f'{dur:.3f}', '-movflags', '+faststart', OUT], check=True)
print('done', OUT, f'{dur:.2f}s')
