"""רוני · QA לערב: פריים 0, כל שנייה, ±1 סביב כל חיתוך, כניסה/יציאה של טקסט, אחרון; + הגדלה של החנוכייה לספירה ושל הטקסטים.
Usage: python3 qa.py N VIDEO OUTDIR"""
import json, subprocess, sys, os
N, V, O = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(O, exist_ok=True)
tl = json.load(open(f'/tmp/candles/n{N}/timeline.json')); fps = 25; T = tl['total_frames']
fr = {0, T - 1} | set(range(0, T, 25))
for c in tl['cuts'] + [tl['closer_start'], tl['mid_end']]:
    f = round(c * fps); fr |= {f - 1, f, f + 1, f + 3}
fr = sorted(x for x in fr if 0 <= x < T)
sel = '+'.join(f'eq(n\\,{x})' for x in fr)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-vf', f"select='{sel}',scale=216:384,drawtext=text='%{{n}}':x=4:y=4:fontsize=18:fontcolor=yellow,tile=10x{(len(fr) + 9) // 10}",
                '-frames:v', '1', '-vsync', '0', f'{O}/frames.jpg'], check=True)
# ספירת נרות: הגדלה של אזור החנוכייה בסגיר (אמצע ואחרון)
for name, f in (('count_mid', round((tl['closer_start'] + 2.0) * fps)), ('count_last', T - 1)):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-vf', f"select='eq(n\\,{f})',crop=1080:560:0:560", '-frames:v', '1', '-vsync', '0', f'{O}/{name}.png'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-vf', f"select='eq(n\\,{f})'", '-frames:v', '1', '-vsync', '0', f'{O}/{name}_full.png'], check=True)
print(len(fr), 'frames', fr)
