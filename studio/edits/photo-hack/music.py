"""מיכל · סאונד – "ככה מצלמים את החנוכייה" (3.12). מוזיקת המופע בלבד (studio/real/bravo_v01.mov), בלי צליל טרנד ובלי שירים מבחוץ.
- 0 → הבמה: החלק ההרמוני (HPSS, בלי תופים) של v01 מ-18.4 (אחרי הקריין, שנגמר ב-18.2). הפעמונים הבהירים של v01 (23.5–26.3)
  נוחתים על הזוהר (שלב 3). עם אור החדר דולק – עמום ושקט; בקליק כמעט נעלם (החדר נחשך); נפתח עם ירידת החשיפה.
- הבמה: v01 המלא מ-39.0 (המוזיקה של רגע הקובייה), דועך בסוף.
- אפקטים מסונתזים: קליק של מתג (שני טרנזיינטים), "טיקים" רכים של הסרגל, דינג רך בזוהר, וושש עולה אל הלהבה ← הבמה.
Usage: python3 music.py TIMELINE.json OUT.wav
"""
import json, subprocess, sys, tempfile
import numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfilt

REPO = '/home/claude/bravo-circus-instagra'
SRC = f'{REPO}/studio/real/bravo_v01.mov'
TL = json.load(open(sys.argv[1])); OUT = sys.argv[2]
SR = 48000; tmp = tempfile.mkdtemp(); rng = np.random.default_rng(3)
TOTAL = TL['total']; N = int(TOTAL * SR)
BED0 = 18.4
assert BED0 >= 18.2

def grab(s, e):
    p = f'{tmp}/g{s}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s), '-t', str(e - s), '-i', SRC, '-vn', '-ac', '2', '-ar', str(SR), p], check=True)
    return sf.read(p)[0].astype(np.float32)
def harmonic(y, m=3.0): return np.stack([librosa.effects.harmonic(y[:, i], margin=m) for i in range(2)], 1)
def lp(y, f): return sosfilt(butter(4, f, 'low', fs=SR, output='sos'), y, axis=0)
def env(points):
    """מעטפת עוצמה מנקודות (זמן, ערך) – אינטרפולציה לינארית."""
    ts, vs = zip(*points); return np.interp(np.arange(N) / SR, ts, vs).astype(np.float32)[:, None]

mix = np.zeros((N, 2), np.float32)
i_st = int(TL['stage'] * SR)
bed = harmonic(grab(BED0, BED0 + TL['stage'] + 0.4))[:i_st + int(0.4 * SR)]
bed = np.pad(bed, ((0, max(0, N - len(bed))), (0, 0)))[:N]
c, s0, s1, g = TL['click'], TL['sl0'], TL['sl1'], TL['glow']
# כמה "פתוח" המסנן: עמום עם אור החדר, נסגר בקליק, נפתח עם הסרגל, מלא בזוהר
openness = env([(0, 0.15), (c, 0.2), (c + 0.05, 0.0), (s0, 0.1), (s1, 0.7), (g, 1.0), (TOTAL, 1.0)])
gain = env([(0, 0.0), (0.35, 0.5), (c, 0.55), (c + 0.04, 0.2), (c + 0.8, 0.4), (s0, 0.45), (g, 1.0), (TL['zoom'], 1.0), (TL['stage'] + 0.15, 0.0), (TOTAL, 0.0)])
mix += (lp(bed, 700) * (1 - openness) + bed * openness) * gain
# הבמה: v01 המלא מ-39.0
full = grab(39.0, 39.0 + TOTAL - TL['stage'] + 0.2)
L = min(len(full), N - i_st); e = np.ones((L, 1), np.float32)
e[:int(0.12 * SR)] = np.linspace(0, 1, int(0.12 * SR))[:, None]
fo = int(0.9 * SR); e[L - fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))[:, None] ** 2
mix[i_st:i_st + L] += full[:L] * e * 0.95

def add(sig, t, gn, pan=0.0):
    i = int(t * SR); n = min(len(sig), N - i)
    if n > 0: mix[i:i + n] += np.stack([sig[:n] * (1 - pan), sig[:n] * (1 + pan)], 1) * gn
def click():
    n = int(0.05 * SR); tt = np.arange(n) / SR; x = rng.standard_normal(n).astype(np.float32)
    x = sosfilt(butter(2, [1500, 6000], 'band', fs=SR, output='sos'), x) * np.exp(-tt * 260)
    body = np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 90) * 0.6
    return (x + body).astype(np.float32)
add(click(), c - 0.035, 0.9); add(click(), c + 0.01, 0.55)          # "קליק-קלאק" של המתג
def tick():
    n = int(0.02 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 400)).astype(np.float32)
for k, tt_ in enumerate(np.linspace(s0, s1, 13)): add(tick(), tt_, 0.10 - 0.004 * k, pan=0.3)
def ding(f0, dur=2.2):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f0 * h * tt) for h, a in ((1, 1), (2.01, 0.35), (3.02, 0.15), (4.1, 0.06)))
    return (s * np.exp(-tt * 2.4) * (1 - np.exp(-tt * 300))).astype(np.float32)
add(ding(1568), g + 0.02, 0.07, -0.2); add(ding(2349), g + 0.16, 0.045, 0.2)
# וושש עולה אל הלהבה ונפתח לבמה
n = int(1.1 * SR); tt = np.arange(n) / SR; x = rng.standard_normal(n).astype(np.float32)
x = np.concatenate([sosfilt(butter(2, 300 + 6000 * (k / 14) ** 2, 'low', fs=SR, output='sos'), x[k * n // 14:(k + 1) * n // 14]) for k in range(14)])
x *= (tt / tt[-1]) ** 2.4 * np.where(tt > 0.62, np.exp(-(tt - 0.62) * 9), 1)
add(x.astype(np.float32), TL['stage'] - 0.62, 0.42)

raw = f'{tmp}/raw.wav'; sf.write(raw, mix, SR)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
j = json.loads(r[r.rfind('{'):])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af, '-t', str(TOTAL), f'{tmp}/n1.wav'], check=True)
# loudnorm לינארי נעצר ב-‎-14.8 (LRA גבוה: פתיחה שקטה, במה חזקה) – תיקון: הגבר עד ‎-14 + לימיטר עם oversampling (true peak ≤ ‎-1)
def meas(p):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    r = r[r.rfind('Summary'):]
    return float(r.split('I:')[1].split('LUFS')[0]), float(r.split('Peak:')[1].split('dBFS')[0])
I, TP = meas(f'{tmp}/n1.wav'); g = -14.0 - I
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/n1.wav', '-af',
                    f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=1:release=60:level=false,aresample=48000', OUT], check=True)
    I2, TP2 = meas(OUT); print('loud', I2, TP2)
    if abs(I2 + 14) < 0.15: break
    g += -14.0 - I2
print('music', OUT)
