"""מיכל · סאונד – נר ראשון 3.12. מוזיקת המופע בלבד (studio/real/bravo_v01.mov, מחוץ לקטע הקריין 4.7–18.2) + אפקטים מסונתזים.
- 0 → המכה: החלק ההרמוני (HPSS, בלי תופים) של v01 שרץ ברצף כך ש-35.6 (המכה אחרי השבירה של 32.6–35.4) נוחת
  בדיוק על החיתוך המסומן pop. בפתיח הוא מסונן (lowpass) ושקט, ונפתח בהבזק.
- מהמכה: v01 המלא (עם תופים), דועך לתוך הסגיר.
- סגיר: האקורד המסיים של v01 (56.2–58.9, הרמוני, מואט) + "דינג" עדין כשהשמש והנר הראשון נדלקים.
- אפקטים מסונתזים: הצתת גפרור (רעש מסונן + פיצוץ קטן) בהדלקה, "וווש" להבה עולה לקראת ההבזק.
- סאונד הקליפים: המוזיקה שמתנגנת באולם בחזרה – לא נכנסת (שתי מוזיקות מתנגשות, ואין לנו זכויות ידועות עליה).
Usage: python3 music.py TIMELINE.json OUT.wav
"""
import json, subprocess, sys, tempfile
import numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfilt

REPO = '/home/claude/bravo-circus-instagra'
SRC = f'{REPO}/studio/real/bravo_v01.mov'
TL = json.load(open(sys.argv[1])); OUT = sys.argv[2]
SR = 48000; tmp = tempfile.mkdtemp()
TOTAL = TL['total_frames'] / TL['fps']
T_POP = TL['pop'][0]; T_OPEN = TL['opener_end']; T_IGN = TL['ignite']; T_CL = TL['closer_start']
DROP = 35.6
start = DROP - T_POP
assert start >= 18.2, f'pad would overlap narration ({start})'

def grab(s, e):
    p = f'{tmp}/g{s}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s), '-t', str(e - s), '-i', SRC, '-vn', '-ac', '2', '-ar', str(SR), p], check=True)
    return sf.read(p)[0].astype(np.float32)

def harmonic(y, m=3.0): return np.stack([librosa.effects.harmonic(y[:, i], margin=m) for i in range(2)], 1)
def lp(y, f): return sosfilt(butter(4, f, 'low', fs=SR, output='sos'), y, axis=0)
def env_ramp(n, a, b): return np.linspace(a, b, n)[:, None]

N = int(TOTAL * SR); mix = np.zeros((N, 2), np.float32)
i_pop, i_open, i_cl = int(T_POP * SR), int(T_OPEN * SR), int(T_CL * SR)

# --- רצועה 1: הרמוני מ-start עד המכה ---
pad = harmonic(grab(start, DROP + 0.05))[:i_pop + int(0.05 * SR)]
padlp = lp(pad, 900)
g = np.zeros((len(pad), 1), np.float32)
g[:i_open] = env_ramp(i_open, 0.15, 0.45)              # פתיח: שקט ועמום
g[i_open:] = env_ramp(len(pad) - i_open, 0.75, 1.0)     # אחרי ההבזק – נפתח ועולה לקראת המכה
fi = int(0.4 * SR); g[:fi] *= np.linspace(0, 1, fi)[:, None]
xf = np.clip((np.arange(len(pad)) - (i_open - int(0.25 * SR))) / (0.35 * SR), 0, 1)[:, None]  # המסנן נפתח בהבזק
mix[:len(pad)] += (padlp * (1 - xf) + pad * xf) * g
# --- רצועה 2: v01 מלא מהמכה ---
full = grab(DROP, DROP + (T_CL - T_POP) + 1.2)
L = min(len(full), N - i_pop); e = np.ones((L, 1), np.float32)
e[:int(0.02 * SR)] = np.linspace(0, 1, int(0.02 * SR))[:, None]
fo0 = i_cl - i_pop; fo1 = fo0 + int(1.2 * SR)
e[fo0:fo1] = (np.cos(np.linspace(0, np.pi / 2, fo1 - fo0))[:, None] ** 2)[:max(0, min(fo1, L) - fo0)]; e[fo1:] = 0
mix[i_pop:i_pop + L] += full[:L] * e * 0.95
# crossfade קצר ברגע המכה כדי שלא יהיה קליק
cf = int(0.03 * SR); mix[i_pop - cf:i_pop] *= np.linspace(1, 0.6, cf)[:, None]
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
def add(sig, t, gain):
    i = int(t * SR)
    if i < 0: sig, i = sig[-i:], 0
    n = min(len(sig), N - i)
    if n > 0: mix[i:i + n] += np.stack([sig[:n], sig[:n]], 1) * gain
# הצתת גפרור: שפשוף (רעש bandpass 0.12 ש׳) ואז "פוף" רך
n = int(0.12 * SR); scr = rng.standard_normal(n).astype(np.float32)
scr = sosfilt(butter(2, [2500, 7000], 'band', fs=SR, output='sos'), scr) * np.linspace(0.3, 1, n) * np.exp(-np.linspace(0, 2, n))
n2 = int(0.5 * SR); tt = np.arange(n2) / SR
puff = lp(rng.standard_normal(n2).astype(np.float32), 1200) * np.exp(-tt * 7) * (1 - np.exp(-tt * 200))
add(scr.astype(np.float32), T_IGN - 0.14, 0.35); add(puff.astype(np.float32), T_IGN - 0.02, 0.6)
# וווש להבה עולה לתוך ההבזק
n3 = int(1.0 * SR); tt = np.arange(n3) / SR
wh = rng.standard_normal(n3).astype(np.float32)
wh = np.concatenate([sosfilt(butter(2, 300 + 3500 * (k / 10) ** 2, 'low', fs=SR, output='sos'), wh[k * n3 // 10:(k + 1) * n3 // 10]) for k in range(10)])
wh *= (tt / 1.0) ** 2.2 * np.where(tt > 0.92, np.exp(-(tt - 0.92) * 30), 1)
add(wh.astype(np.float32), T_OPEN - 0.92, 0.45)
# דינג עדין להדלקות בסגיר (השמש 0.62, הנר הראשון 1.10 – כמו ב-build.py)
def ding(f0):
    n = int(1.6 * SR); tt = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f0 * h * tt) for h, a in ((1, 1), (2.01, 0.35), (3.02, 0.15)))
    return (s * np.exp(-tt * 3.2) * (1 - np.exp(-tt * 400))).astype(np.float32)
add(ding(1568), T_CL + 0.62, 0.10); add(ding(2093), T_CL + 1.10, 0.10)

# וושים קצרים במעברי האור (כניסה לכנפיים, הריצה לבמה, הסגיר) + riser לפני המכה
def whoosh(dur, peak=0.7):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = rng.standard_normal(n).astype(np.float32)
    x = np.concatenate([sosfilt(butter(2, 400 + 5000 * (np.sin(np.pi * min(k / 12 / peak, 1) / 2)), 'low', fs=SR, output='sos'),
                                x[k * n // 12:(k + 1) * n // 12]) for k in range(12)])
    e = np.where(tt < dur * peak, (tt / (dur * peak)) ** 2, np.exp(-(tt - dur * peak) / (dur * 0.12)))
    return (x * e).astype(np.float32)
cuts = TL['cuts']
for c in cuts[2:4]: add(whoosh(0.45), c - 0.32, 0.28)
add(whoosh(1.1, 0.95), T_POP - 1.05, 0.32)
add(whoosh(0.9), T_CL - 0.5, 0.22)
# אווירה אמיתית מאחורי הקלעים מתחת לשני השוטים הראשונים (עמום, נמוך)
for src, a0, a1, sp, t0 in TL['seg_src'][:2]:
    p = f'{tmp}/amb{t0}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a0), '-t', str((a1 - a0)), '-i',
                    f'{REPO}/studio/real/2026-12-03_backstage-IMG_{src}.mov', '-map', '0:a:0', '-vn', '-ac', '2', '-ar', str(SR),
                    '-af', f'atempo={sp},highpass=f=120,lowpass=f=2500,afade=t=in:d=0.12,afade=t=out:st={(a1 - a0) / sp - 0.15}:d=0.15', p], check=True)
    amb = sf.read(p)[0].astype(np.float32); i = int(t0 * SR); n = min(len(amb), N - i)
    mix[i:i + n] += amb[:n] * 0.16

# fade out אחרון
fe = int(0.9 * SR); mix[-fe:] *= np.cos(np.linspace(0, np.pi / 2, fe))[:, None] ** 2
raw = f'{tmp}/raw.wav'; sf.write(raw, mix, SR)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
j = json.loads(r[r.rfind('{'):])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af, '-t', str(TOTAL), OUT], check=True)
print('music', OUT, 'start', round(start, 2), 'pop', T_POP)
