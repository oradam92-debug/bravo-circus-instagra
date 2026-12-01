#!/usr/bin/env python3
"""בנייה בפקודה אחת לטרנדים #2 ו-#3 מחומר השטח.

  python3 studio/templates/trends/build_trend.py t2 media/incoming/raw/2026-12-02
  python3 studio/templates/trends/build_trend.py t3 media/incoming/raw/2026-12-02 --city "נס ציונה"
  python3 studio/templates/trends/build_trend.py all media/incoming/raw/2026-12-02

t2 = "בבוקר vs בערב": מחפש T2-<n>-morning.* + T2-<n>-evening.* (n=1..3). בבוקר 1.6 ש׳, בערב 1.8 ש׳,
     הכותרות morning_title.png / evening_title.png ב-y≈360, דרופ של מוזיקת המופע בדיוק על הקאט הראשון.
t3 = "בזמן האחרון בגלריה שלי": מחפש T3-01.* … T3-12.* (מה שיש). מסך גלריה (build_templates.py) 1.2 ש׳,
     ואז 0.6 ש׳ לכל קליפ עם "קליק" מצלמה בכל מעבר.
הפלט: studio/edits/trend2-morning-evening.mp4 / studio/edits/trend3-gallery.mp4 – 1080x1920, 25fps, H.264/AAC, ‎-14 LUFS.
אופציות: --ss 0.3 (מאיפה מתחילים בכל קליפ), --out DIR. לא מעלה לשום מקום, לא נוגע בתורים – אחרי זה QA של רוני.
"""
import sys, os, glob, subprocess, json, argparse, tempfile, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
MUSIC = os.path.join(HERE, 'assets/circus_music.m4a'); SR = 48000
VF = "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=25,setsar=1"
def run(a): subprocess.run(a, check=True)
def find(d, pat):
    c = sorted(p for p in glob.glob(os.path.join(d, pat)) if not p.endswith(('.txt', '.md', '.json')))
    return c[0] if c else None
def seg(src, ss, dur, out, overlay=None):
    a = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(dur), '-i', src]
    if overlay:
        a += ['-i', overlay, '-filter_complex', f'[0:v]{VF}[v];[v][1:v]overlay=(W-w)/2:360-h/2[o]', '-map', '[o]']
    else:
        a += ['-vf', VF]
    run(a + ['-an', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', '25', out])
def still(png, dur, out, zoom_to=None):
    vf = "scale=1080:1920,fps=25"
    if zoom_to: vf = f"scale=2160:3840,zoompan=z='min(1+on/{int(dur*25)}*0.6,1.6)':x='{zoom_to[0]}*2-iw/zoom/2':y='{zoom_to[1]}*2-ih/zoom/2':d=1:s=1080x1920:fps=25"
    run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', str(dur), '-i', png, '-vf', vf, '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', '25', out])
def concat(parts, out):
    lst = out + '.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out])
def music(offset, dur):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(max(0, offset)), '-t', str(dur), '-i', MUSIC, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    a = np.frombuffer(r, np.float32).reshape(-1, 2).copy(); n = int(dur * SR)
    if len(a) < n: a = np.concatenate([a, np.zeros((n - len(a), 2), np.float32)])
    k = int(0.8 * SR); a[-k:] *= np.linspace(1, 0, k)[:, None]; return a[:n]
def click():
    n = int(0.06 * SR); t = np.arange(n) / SR; rng = np.random.default_rng(1)
    s = rng.standard_normal(n) * np.exp(-t * 160) * 0.5 + np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 200) * 0.4
    return np.stack([s, s], 1)
def finish(video, audio, out):
    wav = out + '.wav'
    with wave.open(wav, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(audio, -1, 1) * 32767).astype('<i2').tobytes())
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', 'loudnorm=I=-14:TP=-2.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rfind('{'):r.rfind('}') + 1])
    af = (f"loudnorm=I=-14:TP=-2.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
    run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', af, '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out])
    os.remove(wav); print('OK', out)
def t2(raw, ss, outdir, tmp):
    parts = []; cuts = []; t = 0.0
    for i in (1, 2, 3):
        m, e = find(raw, f'T2-{i}-morning*'), find(raw, f'T2-{i}-evening*')
        if not (m and e): print(f'T2-{i}: חסר morning/evening – מדלג'); continue
        pm, pe = f'{tmp}/t2_{i}m.mp4', f'{tmp}/t2_{i}e.mp4'
        seg(m, ss, 1.6, pm, os.path.join(HERE, 'morning_title.png')); seg(e, ss, 1.8, pe, os.path.join(HERE, 'evening_title.png'))
        parts += [pm, pe]; cuts.append(t + 1.6); t += 3.4
    if not parts: sys.exit('אין זוגות T2 בתיקייה')
    v = f'{tmp}/t2.mp4'; concat(parts, v)
    a = music(7.57 - cuts[0], t)          # הדרופ של המוזיקה (7.57 ש׳ בקובץ) נוחת על הקאט הראשון
    finish(v, a * 0.5, os.path.join(outdir, 'trend2-morning-evening.mp4'))
def t3(raw, ss, outdir, tmp, city):
    clips = [c for c in (find(raw, f'T3-{i:02d}*') for i in range(1, 13)) if c]
    if len(clips) < 6: sys.exit(f'רק {len(clips)} קליפים של T3 – צריך לפחות 6')
    g = f'{tmp}/gallery.png'   # מסך גלריה ממולא (לא דורס את התבנית בריפו)
    subprocess.run([sys.executable, os.path.join(HERE, 'build_templates.py')] + clips, check=True, cwd=tmp,
                   env=dict(os.environ, GALLERY_OUT=g, **({'TREND_CITY': city} if city else {})))
    parts = [f'{tmp}/t3_g.mp4']; still(g, 1.2, parts[0], zoom_to=(900, 520))
    for k, c in enumerate(clips):
        p = f'{tmp}/t3_{k:02d}.mp4'; seg(c, ss, 0.6, p); parts.append(p)
    v = f'{tmp}/t3.mp4'; concat(parts, v); T = 1.2 + 0.6 * len(clips)
    a = music(14.0, T) * 0.35; ck = click()
    for k in range(len(clips) + 1):
        i = int((1.2 + 0.6 * (k - 1) if k else 1.15) * SR); a[i:i + len(ck)] += ck[:max(0, len(a) - i)] * 0.6
    finish(v, a, os.path.join(outdir, 'trend3-gallery.mp4'))
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('what', choices=['t2', 't3', 'all']); ap.add_argument('raw')
    ap.add_argument('--ss', type=float, default=0.3); ap.add_argument('--out', default=os.path.join(ROOT, 'studio/edits')); ap.add_argument('--city', default='')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); tmp = tempfile.mkdtemp(prefix='trend_')
    if a.what in ('t2', 'all'): t2(a.raw, a.ss, a.out, tmp)
    if a.what in ('t3', 'all'): t3(a.raw, a.ss, a.out, tmp, a.city)
