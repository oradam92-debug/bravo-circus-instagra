"""רוני · QA לנרות סבב 2 על הקובץ הסופי בדיוק: מפרט (ffprobe), עוצמה (ebur128), MD5, ופריימים לבדיקה בעין:
פריים 0, כל חצי שנייה, ‎-1/0/+1/+3 סביב כל חיתוך, אחרון. + פריימים מלאים בגודל מלא לזמנים שביקשו (ספירה / RTL בהגדלה).
Usage: python3 qa2.py VIDEO TIMELINE.json OUTDIR [t1 t2 ...]"""
import json, subprocess, sys, os, hashlib
V, TLP, O = sys.argv[1:4]; os.makedirs(O, exist_ok=True); extra = [float(x) for x in sys.argv[4:]]
tl = json.load(open(TLP)); fps = 25
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt,sample_rate,channels:format=duration',
                                '-of', 'json', V], capture_output=True, text=True).stdout)
T = int([s for s in pr['streams'] if s['codec_name'] == 'h264'][0]['nb_frames'])
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', V, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = [l for l in r.splitlines() if l.strip().startswith('I:')][-1].split()[1]; P = [l for l in r.splitlines() if l.strip().startswith('Peak:')][-1].split()[1]
md5 = hashlib.md5(open(V, 'rb').read()).hexdigest()
fr = {0, T - 1} | set(range(0, T, 12))
for c in tl.get('cuts', []):
    f = round(c * fps); fr |= {f - 1, f, f + 1, f + 3}
fr = sorted(x for x in fr if 0 <= x < T)
for part in range(0, len(fr), 40):
    sub = fr[part:part + 40]; sel = '+'.join(f'eq(n\\,{x})' for x in sub)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-vf', f"select='{sel}',scale=216:384,drawtext=text='%{{n}}':x=4:y=4:fontsize=20:fontcolor=yellow:box=1:boxcolor=black,tile=10x4",
                    '-frames:v', '1', '-fps_mode', 'passthrough', f'{O}/frames_{part // 40}.jpg'], check=True)
for t in extra:
    f = round(t * fps)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-vf', f"select='eq(n\\,{f})'", '-frames:v', '1', '-fps_mode', 'passthrough', f'{O}/full_{f}.png'], check=True)
print(json.dumps({'file': V, 'md5': md5, 'frames': T, 'duration': pr['format']['duration'], 'streams': pr['streams'], 'I': I, 'TP': P,
                  'checked_frames': len(fr)}, ensure_ascii=False))
