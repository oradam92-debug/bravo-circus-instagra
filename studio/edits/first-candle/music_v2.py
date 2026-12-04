"""מיכל · סאונד – נר ראשון v2 (4.12). מוזיקת המופע בלבד (studio/real/bravo_v01.mov, מחוץ לקטע הקריין 4.7–18.2) + אפקטים מסונתזים.
- 0 → המכה: החלק ההרמוני של v01 (בלי תופים), מסונן ושקט בפתיח; המסנן נפתח עם הצלילה ללהבה.
- riser קולנועי (רעש מסונן שעולה + טון עולה) מתחילת הצלילה עד המכה, ו"בום" נמוך + v01 המלא על המכה (35.45 = ביט, 136 BPM).
- החיתוכים בבמה יושבים על הביטים של v01 (build_v2 מכוון את האורכים). סגיר: האקורד המסיים של v01 + דינג עדין.
Usage: python3 music_v2.py TIMELINE.json OUT.wav
"""
import json, subprocess, sys, tempfile
import numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfilt

REPO = '/home/claude/bravo-circus-instagra'
SRC = f'{REPO}/studio/real/bravo_v01.mov'
TL = json.load(open(sys.argv[1])); OUT = sys.argv[2]
SR = 48000; tmp = tempfile.mkdtemp()
TOTAL = TL['total_frames'] / TL['fps']
T_HIT = TL['hit']; T_DIVE = TL['dive_start']; T_IGN = TL['ignite']; T_CL = TL['closer_start']
DROP = 35.45
start = DROP - T_HIT
assert start >= 18.2, f'pad would overlap narration ({start})'

def grab(s, e):
    p = f'{tmp}/g{s}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s), '-t', str(e - s), '-i', SRC, '-vn', '-ac', '2', '-ar', str(SR), p], check=True)
    return sf.read(p)[0].astype(np.float32)
def harmonic(y, m=3.0): return np.stack([librosa.effects.harmonic(y[:, i], margin=m) for i in range(2)], 1)
def lp(y, f): return sosfilt(butter(4, f, 'low', fs=SR, output='sos'), y, axis=0)
def env_ramp(n, a, b): return np.linspace(a, b, n)[:, None]

N = int(TOTAL * SR); mix = np.zeros((N, 2), np.float32)
i_hit, i_dive, i_cl = int(T_HIT * SR), int(T_DIVE * SR), int(T_CL * SR)

# --- רצועה 1: הרמוני עד המכה ---
pad = harmonic(grab(start, DROP + 0.05))[:i_hit + int(0.05 * SR)]
padlp = lp(pad, 900)
g = np.zeros((len(pad), 1), np.float32)
g[:i_dive] = env_ramp(i_dive, 0.15, 0.45)
g[i_dive:] = env_ramp(len(pad) - i_dive, 0.5, 1.0)
fi = int(0.4 * SR); g[:fi] *= np.linspace(0, 1, fi)[:, None]
xf = np.clip((np.arange(len(pad)) - i_dive) / (T_HIT - T_DIVE) / SR, 0, 1)[:, None] ** 1.5   # המסנן נפתח לאורך הצלילה
mix[:len(pad)] += (padlp * (1 - xf) + pad * xf) * g
# --- רצועה 2: v01 מלא מהמכה ---
full = grab(DROP, DROP + (T_CL - T_HIT) + 1.2)
L = min(len(full), N - i_hit); e = np.ones((L, 1), np.float32)
e[:int(0.01 * SR)] = np.linspace(0, 1, int(0.01 * SR))[:, None]
fo0 = i_cl - i_hit; fo1 = fo0 + int(1.2 * SR)
e[fo0:fo1] = (np.cos(np.linspace(0, np.pi / 2, fo1 - fo0))[:, None] ** 2)[:max(0, min(fo1, L) - fo0)]; e[fo1:] = 0
mix[i_hit:i_hit + L] += full[:L] * e * 0.95
cf = int(0.03 * SR); mix[i_hit - cf:i_hit] *= np.linspace(1, 0.5, cf)[:, None]
# --- סגיר: אקורד מסיים ---
outro = harmonic(grab(56.2, 58.9), 2.0)
p = f'{tmp}/outro.wav'; sf.write(p, outro, SR)
tempo = round(2.7 / max(0.5, TOTAL - T_CL + 0.2), 3)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af',
                f'rubberband=tempo={tempo}:transients=smooth:window=long,aecho=0.8:0.6:70|140|280:0.25|0.18|0.1', f'{tmp}/o2.wav'], check=True)
o2 = sf.read(f'{tmp}/o2.wav')[0].astype(np.float32)
M = min(len(o2), N - i_cl); eo = np.ones((M, 1), np.float32)
eo[:int(0.8 * SR)] = np.sin(np.linspace(0, np.pi / 2, int(0.8 * SR)))[:, None] ** 2
mix[i_cl:i_cl + M] += o2[:M] * eo * 0.9

# --- אפקטים מסונתזים ---
rng = np.random.default_rng(1)
def add(sig, t, gain, stereo=None):
    i = int(t * SR)
    if stereo is not None: sig = stereo
    if i < 0: sig, i = sig[-i:], 0
    n = min(len(sig), N - i)
    if n > 0: mix[i:i + n] += (sig[:n] if sig.ndim == 2 else np.stack([sig[:n], sig[:n]], 1)) * gain
# הצתת גפרור
n = int(0.12 * SR); scr = rng.standard_normal(n).astype(np.float32)
scr = sosfilt(butter(2, [2500, 7000], 'band', fs=SR, output='sos'), scr) * np.linspace(0.3, 1, n) * np.exp(-np.linspace(0, 2, n))
n2 = int(0.5 * SR); tt = np.arange(n2) / SR
puff = lp(rng.standard_normal(n2).astype(np.float32), 1200) * np.exp(-tt * 7) * (1 - np.exp(-tt * 200))
add(scr.astype(np.float32), T_IGN - 0.14, 0.35); add(puff.astype(np.float32), T_IGN - 0.02, 0.6)
# riser קולנועי אל תוך הלהבה: רעש מסונן שנפתח + טון עולה (שתי אוקטבות), נקטע רגע לפני המכה
dur = T_HIT - T_DIVE + 0.35; n3 = int(dur * SR); tt = np.arange(n3) / SR; x = tt / dur
wh = rng.standard_normal((n3, 2)).astype(np.float32)
seg = 16
wh = np.concatenate([sosfilt(butter(2, 250 + 6000 * (k / seg) ** 2.2, 'low', fs=SR, output='sos'), wh[k * n3 // seg:(k + 1) * n3 // seg], axis=0) for k in range(seg)])
env = x ** 2.4 * np.where(tt > dur - 0.06, np.exp(-(tt - (dur - 0.06)) * 60), 1)
fq = 110 * 2 ** (2 * x ** 1.5); ph = 2 * np.pi * np.cumsum(fq) / SR
tone = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3.01 * ph)) * env * 0.35
add(None, T_DIVE - 0.35, 0.5, stereo=(wh * env[:, None] + tone[:, None]).astype(np.float32))
# בום נמוך על המכה (sub + "תאט" רך)
n4 = int(1.2 * SR); tt = np.arange(n4) / SR
boom = (np.sin(2 * np.pi * (48 + 40 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 3.5) * (1 - np.exp(-tt * 600))).astype(np.float32)
thud = lp(rng.standard_normal(n4).astype(np.float32), 400) * np.exp(-tt * 25)
add((boom + 0.5 * thud).astype(np.float32), T_HIT, 0.55)
# וושים קצרים: לפני הריצה (האצה) ולקראת הסגיר
def whoosh(dur, peak=0.7):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = rng.standard_normal(n).astype(np.float32)
    x = np.concatenate([sosfilt(butter(2, 400 + 5000 * (np.sin(np.pi * min(k / 12 / peak, 1) / 2)), 'low', fs=SR, output='sos'),
                                x[k * n // 12:(k + 1) * n // 12]) for k in range(12)])
    e = np.where(tt < dur * peak, (tt / (dur * peak)) ** 2, np.exp(-(tt - dur * peak) / (dur * 0.12)))
    return (x * e).astype(np.float32)
cuts = TL['cuts']
add(whoosh(0.45), cuts[1] - 0.32, 0.22); add(whoosh(0.45), cuts[3] - 0.32, 0.22)
add(whoosh(0.9), T_CL - 0.5, 0.22)
def ding(f0):
    n = int(1.6 * SR); tt = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f0 * h * tt) for h, a in ((1, 1), (2.01, 0.35), (3.02, 0.15)))
    return (s * np.exp(-tt * 3.2) * (1 - np.exp(-tt * 400))).astype(np.float32)
add(ding(1568), T_CL + 0.45, 0.09); add(ding(2093), T_CL + 0.65, 0.09)   # עם הלוגו והברכה

fe = int(0.9 * SR); mix[-fe:] *= np.cos(np.linspace(0, np.pi / 2, fe))[:, None] ** 2
raw = f'{tmp}/raw.wav'; sf.write(raw, mix, SR)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
j = json.loads(r[r.rfind('{'):])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af, '-t', str(TOTAL), OUT], check=True)
print('music', OUT, 'start', round(start, 2), 'hit', T_HIT)
