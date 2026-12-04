# "משהו פה הפוך?" – טרנד Upside-Down transition (חדר הטיקטוק 4.12, סבב 2)
# 3 רגעים אמיתיים מהמופע שמתחילים הפוכים (סיבוב 180°) ומתהפכים לכיוון האמיתי. בלי AI, בלי קלינג.
# הרצה: python3 studio/edits/upside-down/build.py  (מתוך שורש המאגר)
import os, subprocess, numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont

R = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
REAL = f'{R}/media/tiktok/real'
OUT = f'{R}/media/incoming/2026-12-04_tt-upside-down.mp4'
TMP = '/tmp/upside'; os.makedirs(TMP, exist_ok=True)
W, H, FPS = 1080, 1920, 25
FONT = f'{R}/brand/fonts/SecularOne-Regular.ttf'

def grab(src, ss, t, slow=1.0, crop=''):
    """פריימים RGB מקטע; slow>1 = הילוך איטי עם אינטרפולציית תנועה; crop = חיתוך פס שחור במקור."""
    vf = (crop + ',' if crop else '') + f'scale={W}:{H},setsar=1'
    if slow != 1.0:
        vf += f',setpts={slow}*PTS,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1'
    else:
        vf += f',fps={FPS}'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(t), '-i', src, '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return list(np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3))

def rot(img, deg):
    """סיבוב סביב המרכז עם זום שמכסה את כל המסך (בלי פינות שחורות)."""
    a = math.radians(deg % 180)
    s = abs(math.cos(a)) + (H / W) * abs(math.sin(a))      # כיסוי לרוחב
    s = max(s, abs(math.cos(a)) + (W / H) * abs(math.sin(a)))
    M = cv2.getRotationMatrix2D((W / 2, H / 2), deg, s)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def ease(x):
    return 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, x)))

def flip_shot(frames, flip_at, flip_len=8):
    """הפוך (180°) עד flip_at, סיבוב של flip_len פריימים, ואז הכיוון האמיתי."""
    out = []
    for i, f in enumerate(frames):
        if i < flip_at:
            out.append(np.ascontiguousarray(f[::-1, ::-1]))
        elif i < flip_at + flip_len:
            p = ease((i - flip_at + 1) / flip_len)
            # טשטוש תנועה: ממוצע של 4 זוויות סמוכות
            acc = np.zeros((H, W, 3), np.float32)
            for k in range(4):
                pk = ease((i - flip_at + 1 - k * 0.25) / flip_len)
                acc += rot(f, 180 - 180 * pk).astype(np.float32)
            out.append((acc / 4).astype(np.uint8))
        else:
            out.append(f)
    return out

_fonts = {}
def text(img, s, size, y, alpha=1.0):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    f = _fonts[size]
    im = Image.fromarray(img).convert('RGBA')
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bb = d.textbbox((0, 0), s, font=f, direction='rtl', language='he')
    w = bb[2] - bb[0]
    x = (W - 140) // 2 + 30 - w // 2          # מרכז האזור הבטוח (ימין ~140 פיקס׳ ממשק)
    a = int(255 * alpha)
    d.text((x - bb[0], y), s, font=f, fill=(255, 255, 255, a), direction='rtl', language='he',
           stroke_width=7, stroke_fill=(20, 10, 40, a))
    return np.array(Image.alpha_composite(im, lay).convert('RGB')), (x, y + bb[1], x + w, y + bb[3])

BOXES = []
def put(frames, i0, i1, s, size=96, y=230, fade_in=True):
    for i in range(max(0, i0), min(len(frames), i1)):
        fade = min(1.0, (i - i0 + 1) / 3) if fade_in else 1.0
        frames[i], box = text(frames[i], s, size, y, fade)
        BOXES.append(box)

# --- שוטים (טווחים במקור) ---
A = grab(f'{REAL}/promo-full-60s.mp4', 49.36, 1.16, slow=1.7)   # v01: אמנית תלויה הפוך על החבל
B = grab(f'{REAL}/loop-silks.mp4', 3.80, 1.00, slow=1.5, crop='crop=980:1742:50:0')  # המקור עם פס שחור של 165 שורות למטה        # בדים: שפגט הפוך באור סגול
C = grab(f'{REAL}/stunts-13s.mp4', 6.00, 1.40)                   # קרש: המעופף הצהוב בסלטה עד הנחיתה
print('frames', len(A), len(B), len(C))

A = flip_shot(A, 26)          # ~1.04 ש׳ הפוך, ואז מתהפך
B = flip_shot(B, 9, 7)
C = flip_shot(C, 6, 6)

put(A, 0, 26, 'משהו פה הפוך?', fade_in=False)  # ההוק מלא כבר בפריים 0
put(A, 34, len(A), 'לא. ככה זה באמת.', 84)
put(B, 0, 9, 'וגם פה?', 96)
put(C, 0, 6, 'ופה?', 96)
tail = [C[-1].copy() for _ in range(int(1.6 * FPS))]  # עצירה על הנחיתה
put(tail, 0, len(tail), 'אצלנו, למעלה ולמטה', 84, 230)
put(tail, 0, len(tail), 'זה עניין של נקודת מבט', 84, 340)

allf = A + B + C + tail
cuts = [0, len(A), len(A) + len(B), len(A) + len(B) + len(C), len(allf)]
flips = [26, len(A) + 9, len(A) + len(B) + 6]
open(f'{TMP}/meta.txt', 'w').write(f'cuts={cuts}\nflips={flips}\nboxes_x={min(b[0] for b in BOXES)}-{max(b[2] for b in BOXES)} y={min(b[1] for b in BOXES)}-{max(b[3] for b in BOXES)}\n')
print(open(f'{TMP}/meta.txt').read())

p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                      '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f'{TMP}/video.mp4'],
                     stdin=subprocess.PIPE)
for f in allf:
    p.stdin.write(np.ascontiguousarray(f).tobytes())
p.stdin.close(); p.wait()
dur = len(allf) / FPS

# --- סאונד: מוזיקת המופע בלבד (v01 מ-39.0) + וושים מסונתזים בכל היפוך, נרמול ל--14 LUFS ---
sr = 48000
n = int(dur * sr)
wh = np.zeros(n, np.float32)
rng = np.random.default_rng(4)
for fl in flips:
    t0 = int(fl / FPS * sr); L = int(0.32 * sr)
    noise = rng.standard_normal(L).astype(np.float32)
    env = np.sin(np.linspace(0, math.pi, L)) ** 2
    # מסנן נמוך פשוט שנפתח – "וושש"
    k = np.linspace(40, 4, L).astype(int)
    sm = np.convolve(noise, np.ones(8) / 8, 'same')
    seg = (sm * env * 0.35)[: max(0, min(L, n - t0))]
    wh[t0:t0 + len(seg)] += seg
np.stack([wh, wh], 1).astype('<f4').tofile(f'{TMP}/whoosh.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '39.0', '-t', f'{dur:.3f}', '-i', f'{REAL}/promo-full-60s.mp4',
                '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', f'{TMP}/whoosh.f32',
                '-filter_complex', f'[0:a]aresample={sr},afade=t=in:d=0.05,afade=t=out:st={dur-0.6:.3f}:d=0.6[m];[m][1:a]amix=inputs=2:normalize=0[a]',
                '-map', '[a]', f'{TMP}/mix.wav'], check=True)
import json, re
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{TMP}/mix.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/mix.wav', '-af',
                f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",
                '-ar', str(sr), f'{TMP}/mix_n.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/video.mp4', '-i', f'{TMP}/mix_n.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', str(sr), '-shortest', '-movflags', '+faststart', OUT], check=True)
print('done', OUT, f'{dur:.2f}s')
