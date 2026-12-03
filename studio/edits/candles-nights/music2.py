"""מיכל · סאונד לנרות 2–8 (סבב 2). כל ערב מגדיר תוכנית משלו ב-timeline['audio']:
  bed:  [[v01_from, v01_to, at, gain, fx], ...]   fx: '' | 'harm' | 'lp' | 'slow:0.85' | 'fast:1.06' | 'rev'
  sfx:  [[kind, at, gain], ...]   kind: strike | puff | ding:FREQ | whoosh:DUR | riser:DUR | hit | tick | scratch | rewind:DUR | boom
מוזיקת המופע בלבד (studio/real/bravo_v01.mov), אף פעם לא 4.7–18.2 (קריין). ‎-14 LUFS, TP ≤ ‎-1.5 dBTP.
Usage: python3 music2.py TIMELINE.json OUT.wav"""
import json, subprocess, sys, tempfile
import numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfilt
REPO = '/home/claude/bravo-circus-instagra'; SRC = f'{REPO}/studio/real/bravo_v01.mov'
TL = json.load(open(sys.argv[1])); OUT = sys.argv[2]; A = TL['audio']
SR = 48000; tmp = tempfile.mkdtemp(); TOTAL = TL['total_frames'] / TL['fps']
N = int(TOTAL * SR); mix = np.zeros((N, 2), np.float32); rng = np.random.default_rng(TL['night'] * 7)
def grab(s, e):
    assert e <= 4.7 or s >= 18.2, f'narration overlap {s}-{e}'
    p = f'{tmp}/g{s}_{e}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s), '-t', str(e - s), '-i', SRC, '-vn', '-ac', '2', '-ar', str(SR), p], check=True)
    return sf.read(p)[0].astype(np.float32)
def lp(y, f): return sosfilt(butter(4, f, 'low', fs=SR, output='sos'), y, axis=0)
def tempo(y, r):
    p, q = f'{tmp}/t_in.wav', f'{tmp}/t_out.wav'; sf.write(p, y, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', f'rubberband=tempo={r}:transients=smooth', q], check=True)
    return sf.read(q)[0].astype(np.float32)
def add(sig, t, g):
    if sig.ndim == 1: sig = np.stack([sig, sig], 1)
    i = int(t * SR)
    if i < 0: sig, i = sig[-i:], 0
    n = min(len(sig), N - i)
    if n > 0: mix[i:i + n] += sig[:n] * g
def fade(y, fi=0.03, fo=0.08):
    y = y.copy(); a, b = int(fi * SR), int(fo * SR)
    if a: y[:a] *= np.linspace(0, 1, a)[:, None]
    if b: y[-b:] *= np.linspace(1, 0, b)[:, None]
    return y
for s, e, at, g, fx in A['bed']:
    y = grab(s, e)
    for f in (fx or '').split(','):
        if f == 'harm': y = np.stack([librosa.effects.harmonic(y[:, i], margin=3.0) for i in range(2)], 1)
        elif f == 'lp': y = lp(y, 900)
        elif f.startswith('slow:') or f.startswith('fast:'): y = tempo(y, float(f.split(':')[1]))
        elif f == 'rev': y = y[::-1].copy()
    add(fade(y, 0.03, A.get('bed_fade_out', 0.08)), at, g)
def noise(n): return rng.standard_normal(n).astype(np.float32)
def env(n, att, dec): t = np.arange(n) / SR; return (1 - np.exp(-t / att)) * np.exp(-t / dec)
def sweep_lp(x, f0, f1):
    k = 12; return np.concatenate([sosfilt(butter(2, f0 + (f1 - f0) * (i / k) ** 2, 'low', fs=SR, output='sos'), x[i * len(x) // k:(i + 1) * len(x) // k]) for i in range(k)])
for kind, at, g in A.get('sfx', []):
    k, _, arg = kind.partition(':')
    if k == 'strike':   # הצתת גפרור
        n = int(0.12 * SR); x = sosfilt(butter(2, [2500, 7000], 'band', fs=SR, output='sos'), noise(n)) * np.linspace(0.3, 1, n) * np.exp(-np.linspace(0, 2, n))
        add(x.astype(np.float32), at, g)
    elif k == 'puff':
        n = int(0.5 * SR); add((lp(noise(n), 1200) * env(n, 0.005, 0.14)).astype(np.float32), at, g)
    elif k == 'ding':
        f0 = float(arg); n = int(1.6 * SR); t = np.arange(n) / SR
        add((sum(a * np.sin(2 * np.pi * f0 * h * t) for h, a in ((1, 1), (2.01, 0.35), (3.02, 0.15))) * env(n, 0.0025, 0.31)).astype(np.float32), at, g)
    elif k == 'whoosh':
        d = float(arg or 0.45); n = int(d * SR); t = np.arange(n) / SR
        x = sweep_lp(noise(n), 400, 5400) * np.where(t < d * 0.7, (t / (d * 0.7)) ** 2, np.exp(-(t - d * 0.7) / (d * 0.12)))
        add(x.astype(np.float32), at - d * 0.7, g)
    elif k == 'riser':
        d = float(arg or 1.0); n = int(d * SR); t = np.arange(n) / SR
        x = sweep_lp(noise(n), 300, 6000) * (t / d) ** 2.2 + 0.3 * np.sin(2 * np.pi * (200 + 600 * (t / d) ** 2) * t) * (t / d) ** 2
        add(x.astype(np.float32), at - d, g)
    elif k == 'hit':    # מכה עמוקה (ג'וקר בפריז)
        n = int(0.6 * SR); t = np.arange(n) / SR
        x = np.sin(2 * np.pi * (90 * np.exp(-t * 6) + 45) * t) * env(n, 0.002, 0.18) + lp(noise(n), 3000) * env(n, 0.001, 0.03) * 0.5
        add(x.astype(np.float32), at, g)
    elif k == 'tick':
        n = int(0.05 * SR); add((sosfilt(butter(2, 3000, 'high', fs=SR, output='sos'), noise(n)) * env(n, 0.0005, 0.008)).astype(np.float32), at, g)
    elif k == 'scratch':  # "סקרץ'" של תקליט
        d = 0.35; n = int(d * SR); t = np.arange(n) / SR
        f = 300 + 900 * np.abs(np.sin(2 * np.pi * 4 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
        x = (np.sign(np.sin(ph)) * 0.4 + sosfilt(butter(2, [800, 4000], 'band', fs=SR, output='sos'), noise(n)) * 0.6) * env(n, 0.005, 0.12)
        add(x.astype(np.float32), at, g)
    elif k == 'rewind':   # הרצה אחורה: מוזיקה הפוכה ומואצת
        d = float(arg or 0.6); y = grab(30.0, 30.0 + d * 3)[::-1].copy(); y = tempo(y, 3.0)[:int(d * SR)]
        add(fade(y, 0.02, 0.05), at, g)
    elif k == 'boom':
        n = int(2.0 * SR); t = np.arange(n) / SR
        x = np.sin(2 * np.pi * 50 * t) * env(n, 0.003, 0.7) + lp(noise(n), 800) * env(n, 0.002, 0.25) * 0.5
        add(x.astype(np.float32), at, g)
fe = int(A.get('fade_end', 0.6) * SR); mix[-fe:] *= np.cos(np.linspace(0, np.pi / 2, fe))[:, None] ** 2
raw = f'{tmp}/raw.wav'; sf.write(raw, mix, SR)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rfind('{'):])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000,"
      f"alimiter=limit=0.70:attack=1:release=60:level=false")   # רוני 3.12: אחרי AAC ה-true peak עלה ל-‎-0.5 – תקרה ‎-3.1dBFS לפני הקידוד
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af, '-t', str(TOTAL), OUT], check=True)
print('audio ok', OUT)
