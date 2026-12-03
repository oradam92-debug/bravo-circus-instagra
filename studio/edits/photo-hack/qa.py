"""רוני · QA על הקובץ הסופי בדיוק: פריים 0, כל שנייה, ±1 פריים סביב כל חיתוך/טקסט, הפריים האחרון → /tmp/ph/qa/*.jpg + גיליונות.
Usage: python3 qa.py FINAL.mp4"""
import json, subprocess, sys, os
F = sys.argv[1]; O = '/tmp/ph/qa'; os.makedirs(O, exist_ok=True)
n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', F], capture_output=True, text=True).stdout.strip())
cuts = json.load(open('/tmp/ph/qa_times.json'))
fr = {0, n - 1} | {int(s * 25) for s in range(0, n // 25 + 1)} | {max(0, min(n - 1, int(round(c * 25)) + d)) for c in cuts for d in (-1, 0, 1, 3)}
fr = sorted(f for f in fr if f < n)
sel = '+'.join(f'eq(n\\,{f})' for f in fr)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', F, '-vf', f"select='{sel}',scale=270:480,drawtext=text='%{{eif\\:t*25\\:d}}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black", '-vsync', '0', f'{O}/s_%03d.jpg'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-pattern_type', 'glob', '-i', f'{O}/s_*.jpg', '-vf', 'tile=8x3', f'{O}/sheet_%02d.jpg'], check=True)
print('frames', n, 'checked', len(fr), fr)
