"""מיכל · סאונד – נרות 2–8. מוזיקת המופע בלבד (studio/real/bravo_v01.mov, מחוץ לקריין 4.7–18.2), קטע אחר בכל ערב
(timeline['music']: start = הזמן ב-v01 שמתנגן בשנייה 0, או drop = רגע ב-v01 שנוחת על החיתוך המסומן pop; harmonic = רק החלק ההרמוני).
פתיח: עמום (lowpass) ונפתח בהבזק. סגיר: האקורד המסיים של v01 מואט. אפקטים מסונתזים: הצתת גפרור + "פוף" בהדלקה, דינג,
וושש להבה אל ההבזק, וושים במעברים. אווירה אמיתית מהקלעים (עמומה) מתחת לסגמנטים שמסומנים amb.
Usage: python3 music.py TIMELINE.json OUT.wav
"""
import json, subprocess, sys, tempfile
import numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfilt

REPO = '/home/claude/bravo-circus-instagra'
SRC = f'{REPO}/studio/real/bravo_v01.mov'
TL = json.load(open(sys.argv[1])); OUT = sys.argv[2]; M = TL['music']
SR = 48000; tmp = tempfile.mkdtemp()
TOTAL = TL['total_frames'] / TL['fps']
T_OPEN, T_IGN, T_CL = TL['opener_end'], TL['ignite'], TL['closer_start']
start = M['drop'] - TL['pop'][0] if 'drop' in M else M['start']
end = start + T_CL + 1.2
assert start >= 18.2 and end <= 56.3, f'bed {start:.2f}-{end:.2f} overlaps narration/outro'
rng = np.random.default_rng(TL['night'])

def grab(s, e, src=SRC):
    p = f'{tmp}/g{s}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s), '-t', str(e - s), '-i', src, '-vn', '-ac', '2', '-ar', str(SR), p], check=True)
    return sf.read(p)[0].astype(np.float32)
def harmonic(y, m=3.0): return np.stack([librosa.effects.harmonic(y[:, i], margin=m) for i in range(2)], 1)
def lp(y, f): return sosfilt(butter(4, f, 'low', fs=SR, output='sos'), y, axis=0)

N = int(TOTAL * SR); mix = np.zeros((N, 2), np.float32)
i_open, i_cl = int(T_OPEN * SR), int(T_CL * SR)
bed = grab(start, end)
if M.get('harmonic'): bed = harmonic(bed)
bed = bed[:N]
xf = np.clip((np.arange(len(bed)) - (i_open - int(0.25 * SR))) / (0.35 * SR), 0, 1)[:, None]
g = np.where(np.arange(len(bed))[:, None] < i_open, np.linspace(0.2, 0.5, len(bed))[:, None], 1.0).astype(np.float32)
fi = int(0.4 * SR); g[:fi] *= np.linspace(0, 1, fi)[:, None]
fo0, fo1 = i_cl, min(len(bed), i_cl + int(1.2 * SR))
g[fo0:fo1] *= np.cos(np.linspace(0, np.pi / 2, fo1 - fo0))[:, None] ** 2; g[fo1:] = 0
mix[:len(bed)] += (lp(bed, 900) * (1 - xf) + bed * xf) * g * M.get('gain', 0.95)

outro = harmonic(grab(56.2, 58.9), 2.0)
p = f'{tmp}/outro.wav'; sf.write(p, outro, SR)
tempo = round(2.7 / max(0.5, TOTAL - T_CL + 0.2), 3)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af',
                f'rubberband=tempo={tempo}:transients=smooth:window=long,aecho=0.8:0.6:70|140|280:0.25|0.18|0.1', f'{tmp}/o2.wav'], check=True)
o2 = sf.read(f'{tmp}/o2.wav')[0].astype(np.float32)
L = min(len(o2), N - i_cl); eo = np.ones((L, 1), np.float32)
eo[:int(0.8 * SR)] = np.sin(np.linspace(0, np.pi / 2, int(0.8 * SR)))[:, None] ** 2
mix[i_cl:i_cl + L] += o2[:L] * eo * 0.9

def add(sig, t, gain):
    i = int(t * SR)
    if i < 0: sig, i = sig[-i:], 0
    n = min(len(sig), N - i)
    if n > 0: mix[i:i + n] += np.stack([sig[:n], sig[:n]], 1) * gain
# גפרור: שפשוף + פוף רך בהדלקת הנר החדש
n = int(0.12 * SR); scr = rng.standard_normal(n).astype(np.float32)
scr = sosfilt(butter(2, [2500, 7000], 'band', fs=SR, output='sos'), scr) * np.linspace(0.3, 1, n) * np.exp(-np.linspace(0, 2, n))
n2 = int(0.5 * SR); tt = np.arange(n2) / SR
puff = lp(rng.standard_normal(n2).astype(np.float32), 1200) * np.exp(-tt * 7) * (1 - np.exp(-tt * 200))
add(scr.astype(np.float32), T_IGN - 0.14, 0.35); add(puff.astype(np.float32), T_IGN - 0.02, 0.6)
def ding(f0):
    n = int(1.6 * SR); tt = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f0 * h * tt) for h, a in ((1, 1), (2.01, 0.35), (3.02, 0.15)))
    return (s * np.exp(-tt * 3.2) * (1 - np.exp(-tt * 400))).astype(np.float32)
# דינג בהדלקה – צליל עולה מערב לערב (סולם: נר 2 = רה … נר 8 = דו גבוה)
add(ding([1175, 1319, 1397, 1568, 1760, 1976, 2093][TL['night'] - 2]), T_IGN + 0.05, 0.10)
n3 = int(1.0 * SR); tt = np.arange(n3) / SR
wh = rng.standard_normal(n3).astype(np.float32)
wh = np.concatenate([sosfilt(butter(2, 300 + 3500 * (k / 10) ** 2, 'low', fs=SR, output='sos'), wh[k * n3 // 10:(k + 1) * n3 // 10]) for k in range(10)])
wh *= (tt / 1.0) ** 2.2 * np.where(tt > 0.92, np.exp(-(tt - 0.92) * 30), 1)
add(wh.astype(np.float32), T_OPEN - 0.92, 0.45)
def whoosh(dur, peak=0.7):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = rng.standard_normal(n).astype(np.float32)
    x = np.concatenate([sosfilt(butter(2, 400 + 5000 * (np.sin(np.pi * min(k / 12 / peak, 1) / 2)), 'low', fs=SR, output='sos'),
                                x[k * n // 12:(k + 1) * n // 12]) for k in range(12)])
    e = np.where(tt < dur * peak, (tt / (dur * peak)) ** 2, np.exp(-(tt - dur * peak) / (dur * 0.12)))
    return (x * e).astype(np.float32)
for c in TL['cuts'][1:]: add(whoosh(M.get('whoosh_dur', 0.4)), c - 0.28, M.get('whoosh_gain', 0.2))
add(whoosh(0.9), T_CL - 0.5, 0.22)
for src, a0, a1, sp, t0, amb in TL['seg_src']:
    if not amb or src.endswith('.jpg'): continue
    p = f'{tmp}/amb{t0}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a0), '-t', str(a1 - a0), '-i', f'{REPO}/{src}', '-map', '0:a:0', '-vn', '-ac', '2', '-ar', str(SR),
                    '-af', f'atempo={sp},highpass=f=120,lowpass=f=2500,afade=t=in:d=0.12,afade=t=out:st={max(0, (a1 - a0) / sp - 0.15)}:d=0.15', p], check=True)
    am = sf.read(p)[0].astype(np.float32); i = int(t0 * SR); n = min(len(am), N - i)
    mix[i:i + n] += am[:n] * 0.16
fe = int(0.9 * SR); mix[-fe:] *= np.cos(np.linspace(0, np.pi / 2, fe))[:, None] ** 2
raw = f'{tmp}/raw.wav'; sf.write(raw, mix, SR)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
j = json.loads(r[r.rfind('{'):])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af, '-t', str(TOTAL), OUT], check=True)
print('music', OUT, 'bed', round(start, 2), '-', round(end, 2))
