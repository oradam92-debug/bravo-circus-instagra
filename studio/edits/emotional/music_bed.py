"""סדרה מרגשת 2.12 – פס מוזיקה איטי מתוך מוזיקת המופע (v01), בלי קריין, בלי טינגים ובלי היטים.
pad = החלק ההרמוני (HPSS) של קטע מ-v01, מואט ב-rubberband ועם הד אולם עדין;
outro = האקורד המסיים של v01 (56.2-58.9, אחרי ההשתחוות - אין קריין), מואט מעט.
Usage: python3 music_bed.py OUT.wav TOTAL PAD_START PAD_END PAD_TEMPO OUTRO_AT
  OUTRO_AT = שנייה בסרטון שבה נכנס האקורד המסיים (כשהלוגו מופיע).
הקריין של v01 מדבר רק ב-4.7-18.2, לכן קטעי ה-pad נלקחים מחוץ לטווח הזה."""
import sys, subprocess, numpy as np, soundfile as sf, librosa, tempfile, os
REPO = '/home/claude/bravo-circus-instagra'
SRC = f'{REPO}/studio/real/bravo_v01.mov'
out, total, a, b, tempo, outro_at = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
assert b <= 4.7 or a >= 18.2, 'pad overlaps narration'
SR = 48000
tmp = tempfile.mkdtemp()

def grab(s, e, name):
    p = f'{tmp}/{name}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s), '-t', str(e - s), '-i', SRC, '-vn', '-ac', '2', '-ar', str(SR), p], check=True)
    return p

def harmonic(p, margin=3.0):
    y, _ = sf.read(p)
    ch = [librosa.effects.harmonic(y[:, i].astype(np.float32), margin=margin) for i in range(2)]
    q = p.replace('.wav', '_h.wav'); sf.write(q, np.stack(ch, 1), SR); return q

def stretch(p, t, extra=''):
    q = p.replace('.wav', f'_s.wav')
    af = f'rubberband=tempo={t}:transients=smooth:window=long:phase=laminar:smoothing=on' + extra
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', af, q], check=True)
    y, _ = sf.read(q); return y

pad = stretch(harmonic(grab(a, b, 'pad')), tempo, ',lowpass=f=7000,aecho=0.8:0.6:70|140|280:0.25|0.18|0.1')
outro = stretch(harmonic(grab(56.2, 58.9, 'outro'), 2.0), round(2.7 / (total - outro_at + 0.2), 3), ',aecho=0.8:0.6:70|140|280:0.25|0.18|0.1')
N = int(total * SR)
mix = np.zeros((N, 2))
# pad from 0, fade in 1.8 s, fade out over 2.2 s around outro_at
L = min(len(pad), N)
env = np.ones(L)
fi = int(1.8 * SR); env[:fi] = np.sin(np.linspace(0, np.pi / 2, fi)) ** 2
fo0, fo1 = int((outro_at - 0.6) * SR), int((outro_at + 1.6) * SR)
if fo0 < L:
    env[fo0:min(fo1, L)] = np.cos(np.linspace(0, np.pi / 2, fo1 - fo0))[:min(fo1, L) - fo0] ** 2
    env[fo1:] = 0
mix[:L] += pad[:L] * env[:, None]
# outro chord
s0 = int(outro_at * SR)
M = min(len(outro), N - s0)
e2 = np.ones(M); fi2 = int(1.2 * SR); e2[:fi2] = np.sin(np.linspace(0, np.pi / 2, fi2)) ** 2
fo2 = int(2.2 * SR); e2[-fo2:] *= np.cos(np.linspace(0, np.pi / 2, fo2)) ** 2
mix[s0:s0 + M] += outro[:M] * e2[:, None] * 0.9
# global fade out last 1.6 s
fe = int(1.6 * SR); mix[-fe:] *= np.cos(np.linspace(0, np.pi / 2, fe))[:, None] ** 2
raw = f'{tmp}/raw.wav'; sf.write(raw, mix, SR)
# two-pass loudnorm to -14 LUFS / -1.5 dBTP
import json
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rfind('{'):])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
      f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af + ',aresample=48000', '-t', str(total), out], check=True)
print('pad len', len(pad) / SR, 'outro len', len(outro) / SR)
