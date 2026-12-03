"""רוני · בדיקת גבולות סגמנטים: פריים ראשון, אמצע ואחרון של כל סגמנט (לפני ההרכבה) – פס אחד."""
import json, subprocess, sys
REPO = '/home/claude/bravo-circus-instagra'
c = json.load(open(f'{REPO}/studio/edits/candles-nights/nights/n{sys.argv[1]}.json'))
ins = []
for s in c['segments']:
    if s['src'].endswith('.jpg'): continue
    for t in (s['in'] + 0.02, (s['in'] + s['out']) / 2, s['out'] - 0.02):
        ins.append(f"[{len(ins)}]")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', f"{REPO}/{s['src']}", '-frames:v', '1', '-vf', 'scale=144:256', f'/tmp/candles/sc_{len(ins)-1}.png'])
args = sum([['-i', f'/tmp/candles/sc_{i}.png'] for i in range(len(ins))], [])
subprocess.run(['ffmpeg', '-v', 'error', '-y', *args, '-filter_complex', ''.join(ins) + f'hstack={len(ins)}', sys.argv[2]])
