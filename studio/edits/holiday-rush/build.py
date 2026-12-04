# "הצוות שלנו בשבוע של 8 נרות" – טרנד Holiday-Rush Meme (שקד 4.12, טרנד #2 "חנוכה בקרקס, בכנות")
# שוט אחד אמיתי מהחזרות (IMG_2911, במה ריקה): אקרובט על מקפצות עושה סלטה אחרי סלטה, מואץ ×1.25, נגמר בנחיתה.
# פריים 0 = כבר באוויר + משפט המם. בלי פתיח, לוגו, השתחוות או כרטיס סיום. בלי AI.
# הרצה: python3 studio/edits/holiday-rush/build.py  (מתוך שורש המאגר)
import os, subprocess, json, math, numpy as np
from PIL import Image, ImageDraw, ImageFont

R = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
SRC = f'{R}/studio/real/2026-12-04_rehearsal-backflips-IMG_2911.mov'
MUS = f'{R}/studio/real/bravo_v01.mov'
OUT = f'{R}/media/incoming/2026-12-04_holiday-rush-meme.mp4'
TMP = '/tmp/holiday-rush'; os.makedirs(TMP, exist_ok=True)
W, H, FPS, SR = 1080, 1920, 25, 48000
FONT = f'{R}/brand/fonts/SecularOne-Regular.ttf'
IN, OUT_T, SPEED = 0.0, 9.06, 1.25          # במקור: 0–9.06 – נגמר בכפיפת הנחיתה, לפני הקפיצה הבאה
LAND_SRC = 8.65                              # הרגליים נוגעות ברצפה במקור – ה"בונג"
LINES = ['הצוות שלנו', 'בשבוע של 8 נרות']

# HLG של האייפון: פענוח בלי טון-מאפינג, תיקון עדין בלבד (כמו נר ראשון)
GRADE = f'setpts=PTS/{SPEED},fps={FPS},scale={W}:{H}:flags=lanczos,eq=contrast=1.07:saturation=1.06:gamma=0.97,format=rgb24'
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(IN), '-to', str(OUT_T), '-i', SRC, '-vf', GRADE,
                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
N = len(frames); dur = N / FPS
land = int(round((LAND_SRC - IN) / SPEED * FPS))
print('frames', N, 'dur', dur, 'land frame', land)

# טקסט: Secular One, RTL (raqm), לבן עם קו מתאר סגול כהה, ממורכז בתוך האזור הבטוח x 84–902
font = ImageFont.truetype(FONT, 92, layout_engine=ImageFont.Layout.RAQM)
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
y = 290; boxes = []
for s in LINES:
    bb = d.textbbox((0, 0), s, font=font, direction='rtl', language='he', stroke_width=8)
    w = bb[2] - bb[0]
    x = (84 + 902) // 2 - w // 2
    d.text((x - bb[0], y - bb[1]), s, font=font, fill=(255, 255, 255, 255), direction='rtl', language='he',
           stroke_width=8, stroke_fill=(24, 8, 48, 255))
    boxes.append((x, y, x + w, y + bb[3] - bb[1])); y += (bb[3] - bb[1]) + 18
lay.save(f'{TMP}/text.png')
ov = np.array(lay).astype(np.float32); a = ov[..., 3:4] / 255.0
json.dump({'boxes': boxes, 'frames': N, 'land': land}, open(f'{TMP}/meta.json', 'w'))
print('text boxes', boxes)

p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                      '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
                      '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', f'{TMP}/video.mp4'],
                     stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    f = f.astype(np.float32)
    if i >= land:                                    # "פאנץ'-אין" קטן על הנחיתה (1.00→1.06)
        z = 1 + 0.06 * min(1, (i - land + 1) / 3)
        im = Image.fromarray(f.astype(np.uint8)).resize((int(W * z), int(H * z)), Image.LANCZOS)
        ox, oy = (im.width - W) // 2, int((im.height - H) * 0.62)
        f = np.array(im.crop((ox, oy, ox + W, oy + H))).astype(np.float32)
    f = f * (1 - a) + ov[..., :3] * a
    p.stdin.write(f.clip(0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()

# סאונד: מוזיקת המופע בלבד (v01 מ-43.4, מואצת ×1.12 – קרקסי ומהיר) + "בונג" קומי מסונתז בנחיתה
n = int(dur * SR); t0 = int(land / FPS * SR); L = int(0.40 * SR)
t = np.arange(L) / SR
f0 = 210 * np.exp(-t * 1.1)                          # טון יורד – "בוינג/בונג"
ph = 2 * np.pi * np.cumsum(f0) / SR
bong = (np.sin(ph) + 0.45 * np.sin(2.01 * ph) + 0.2 * np.sin(3.02 * ph)) * np.exp(-t * 7.5) * np.minimum(1, t * 400)
bong = (bong / np.abs(bong).max() * 0.8).astype(np.float32)
sfx = np.zeros(n, np.float32); seg = bong[:max(0, n - t0)]; sfx[t0:t0 + len(seg)] = seg
np.stack([sfx, sfx], 1).astype('<f4').tofile(f'{TMP}/bong.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '43.4', '-t', f'{dur * 1.12 + 0.2:.3f}', '-i', MUS,
                '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{TMP}/bong.f32',
                '-filter_complex', f'[0:a]aresample={SR},atempo=1.12,atrim=0:{dur:.3f},asetpts=N/SR/TB,'
                                   f'volume=enable=\'gte(t,{land / FPS:.3f})\':volume=0.55,'
                                   f'afade=t=out:st={dur - 0.25:.3f}:d=0.25[m];[m][1:a]amix=inputs=2:normalize=0,atrim=0:{dur:.3f}[a]',
                '-map', '[a]', f'{TMP}/mix.wav'], check=True)
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{TMP}/mix.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json',
                    '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/mix.wav', '-af',
                f"loudnorm=I=-13.5:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.84:level=false",
                '-ar', str(SR), f'{TMP}/mix_n.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/video.mp4', '-i', f'{TMP}/mix_n.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', str(SR), '-ac', '2', '-shortest', '-movflags', '+faststart', OUT], check=True)
print('done', OUT, f'{dur:.2f}s')
