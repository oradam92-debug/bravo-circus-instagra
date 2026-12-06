"""Roni QA for grid-9. Usage: python3 qa.py <file> <grid_y> -> prints report; writes per-second sheet next to /tmp."""
import sys, subprocess, numpy as np, json, re
from PIL import Image
f, GY = sys.argv[1], int(sys.argv[2])
W, H = map(int, subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().split(','))
raw = subprocess.run(['ffmpeg','-v','error','-i',f,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.int16)
n = len(fr); print('frames', n)
G, TW, TH = 6, 352, 442
xs = [G + c*(TW+G) for c in range(3)]; ys = [GY + G + r*(TH+G) for r in range(3)]
# gaps: inner 4 px of every gap strip must be background (max dev from (11,8,20))
bg = np.array([11,8,20]); worst = 0
for x in [0] + [xs[c]+TW for c in range(3)]:
    worst = max(worst, np.abs(fr[:, GY:GY+1350, x+1:x+G-1] - bg).max())
for y in [GY] + [ys[r]+TH for r in range(3)]:
    worst = max(worst, np.abs(fr[:, y+1:y+G-1, :] - bg).max())
print('gap max deviation from bg (0-255):', worst)
# tile edge: first/last row/col of each tile must not be bg (tile fills its box exactly)
edge_bad = 0
for r in range(3):
    for c in range(3):
        t = fr[:, ys[r]:ys[r]+TH, xs[c]:xs[c]+TW]
        m = t.reshape(n, -1, 3).mean(1).mean(1)
        print(f'tile r{r}c{c}: mean lum min {m.min():.1f} max {m.max():.1f}', end='')
        d = np.abs(np.diff(t[:, ::4, ::4].astype(np.float32), axis=0)).mean((1,2,3))
        loop = np.abs(t[0, ::4, ::4] - t[-1, ::4, ::4]).mean()
        print(f' | step diff median {np.median(d):.2f} max {d.max():.2f} @ {d.argmax()+1} | loop 299->0 {loop:.2f}')
bd = subprocess.run(['ffmpeg','-i',f,'-vf','blackdetect=d=0.04:pix_th=0.10','-an','-f','null','-'],capture_output=True,text=True).stderr
print('blackdetect:', re.findall(r'black_start.*', bd) or 'none')
ld = subprocess.run(['ffmpeg','-i',f,'-af','ebur128=peak=true','-vn','-f','null','-'],capture_output=True,text=True).stderr
print('loudness:', re.findall(r'I:\s+(-?[\d.]+) LUFS', ld)[-1], 'LUFS; TP', re.findall(r'Peak:\s+(-?[\d.]+) dBFS', ld)[-1], 'dBTP')
# per-second sheet + loop seam pair
sel = list(range(0, n, 25)) + [n-1]
th = [Image.fromarray(fr[i].astype(np.uint8)).resize((W//4, H//4)) for i in sel]
sheet = Image.new('RGB', (W//4*7, H//4*2))
for k, im in enumerate(th): sheet.paste(im, ((k%7)*(W//4), (k//7)*(H//4)))
out = '/tmp/g9/qa_' + f.split('/')[-1].replace('.mp4', '.jpg'); sheet.save(out); print('sheet', out, 'frames', sel)
