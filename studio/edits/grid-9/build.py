"""Grid of 9 moments (4:5 + 9:16). Real footage only.
Usage: python3 build.py <out_4x5.mp4> <out_9x16.mp4>
Tiles: 5 video loops (hold → forward → back → hold, staggered) + 4 Alena stills; all tiles breathe (cos zoom, seamless).
HLG iPhone clips are decoded as-is (no tone-mapping) and graded with the others into one palette."""
import sys, os, subprocess, json, math, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/claude/bravo-circus-instagra'; S = f'{R}/studio/real'; T = '/tmp/g9/w'
FPS, NF = 25, 300                    # 12.0 s
G, TW, TH = 6, 352, 442              # 4*6+3*352=1080, 4*6+3*442=1350
BG = (11, 8, 20)
# name, src, t0, nframes(None=still), crop x0,y0,w (h = w*TH/TW), start frame of motion window
TILES = [
 ('straps', 'bravo_v03.mov', 16.04, 48, (0, 20, 720), 200),
 ('flip',   'photos/2026-12-01_ahinoam-feather.jpg', None, None, (0, 330, 1452), None),
 ('beam',   '2026-12-03_backstage-IMG_7319.mov', 1.40, 56, (110, 380, 900), 100),
 ('juggler','photos/2026-12-01_juggler-table.jpg', None, None, (0, 230, 897), None),
 ('wings',  '2026-12-03_backstage-IMG_7323.mov', 0.90, 60, (0, 440, 1080), 0),
 ('orb',    'photos/2026-12-01_aerial-net-orb.jpg', None, None, (0, 40, 1445), None),
 ('mime',   'bravo_v01.mov', 51.30, 37, (0, 200, 1080), 150),
 ('feather','photos/2026-12-01_acro-flip.jpg', None, None, (0, 180, 1302), None),
 ('ball',   '2026-12-03_backstage-IMG_7324.mov', 10.00, 60, (40, 420, 860), 250),
]
EW, EH = TW * 2, TH * 2
def run(*a): subprocess.run(a, check=True)
def grade(a, lo, hi):
    """a float 0..1. per-tile exposure match → shared look: deep purple-blue shadows, gold highlights, natural mids."""
    # per-tile normalise (one lo/hi per tile, no per-frame flicker): 2nd/99.5th percentile -> 0.03/0.97
    a = np.clip((a - lo) / max(hi - lo, 1e-3) * .94 + .03, 0, 1)
    a = a ** 1.08                                                  # slightly richer
    lum = a @ np.array([.2126, .7152, .0722])
    sh = np.clip(1 - lum / .45, 0, 1)[..., None] ** 1.5
    hl = np.clip((lum - .55) / .45, 0, 1)[..., None] ** 1.2
    a = a + sh * np.array([.05, -.045, .11]) + hl * np.array([.07, .03, -.08])
    m = (a @ np.array([.2126, .7152, .0722]))[..., None]
    a = m + (a - m) * 1.06
    return np.clip(a, 0, 1)
def prep():
    shutil.rmtree(T, ignore_errors=True); os.makedirs(T)
    for name, src, t0, n, (x, y, w), _ in TILES:
        h = round(w * TH / TW); vf = f'crop={w}:{h}:{x}:{y},scale={EW}:{EH}:flags=lanczos'
        os.makedirs(f'{T}/{name}')
        if n is None:
            run('ffmpeg', '-v', 'error', '-y', '-i', f'{S}/{src}', '-vf', vf, f'{T}/{name}/0000.png')
        else:
            run('ffmpeg', '-v', 'error', '-y', '-ss', str(t0), '-i', f'{S}/{src}', '-vf', vf,
                '-frames:v', str(n), '-start_number', '0', f'{T}/{name}/%04d.png')
            assert len(os.listdir(f'{T}/{name}')) == n, name
def seq(n, start):
    """frame index per output frame: hold 0, forward 0..n-1, back n-2..0 (window 2n-1 frames), wrap mod NF."""
    s = [0] * NF; win = list(range(n)) + list(range(n - 2, -1, -1))
    for k, v in enumerate(win): s[(start + k) % NF] = v
    return s
def ease_idx(n, start):
    # smoother turnaround: retime window with cosine ease (slow at ends) – still integers, hold matches frame 0
    L = 2 * (n - 1) + 1; s = [0] * NF
    for k in range(int(L * 1.25)):
        p = k / (L * 1.25 - 1)                       # 0..1
        v = (1 - math.cos(2 * math.pi * p)) / 2 * (n - 1)
        s[(start + k) % NF] = int(round(v))
    return s
def main(o45, o916):
    prep()
    cache = {}
    tiles = []
    for i, (name, src, t0, n, crop, st) in enumerate(TILES):
        files = sorted(os.listdir(f'{T}/{name}'))
        raw = [np.asarray(Image.open(f'{T}/{name}/{f}').convert('RGB'), np.float32) / 255 for f in files]
        L = np.stack([r[::4, ::4] @ np.array([.2126, .7152, .0722]) for r in raw])
        lo, hi = np.percentile(L, 2), np.percentile(L, 99.5)
        frames = [grade(r, lo, hi) for r in raw]
        frames = [Image.fromarray((f * 255 + .5).astype(np.uint8)) for f in frames]
        idx = [0] * NF if n is None else ease_idx(n, st)
        tiles.append((frames, idx, i))
    log = {'tiles': [], 'grid': []}
    os.makedirs(f'{T}/o45'); os.makedirs(f'{T}/o916')
    # vertical chrome
    import importlib.util
    run('python3', f'{R}/studio/edits/emotional/key_logo.py', f'{T}/logo.png')
    logo = Image.open(f'{T}/logo.png'); lw = 470; logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    font = ImageFont.truetype(f'{R}/brand/fonts/SecularOne-Regular.ttf', 46)
    VY = 300
    chrome = Image.new('RGB', (1080, 1920), BG); chrome.paste(logo, ((1080 - lw) // 2, 92), logo)
    d = ImageDraw.Draw(chrome); line = '9 רגעים מתוך החלום'
    l, t, r, b = d.textbbox((0, 0), line, font=font, direction='rtl')
    ty = 92 + logo.height + 10
    d.text(((1080 - (r - l)) // 2 - l, ty), line, font=font, fill=(232, 190, 110), direction='rtl')
    log['vertical'] = {'logo_box': [(1080 - lw) // 2, 92, (1080 + lw) // 2, 92 + logo.height], 'line_box': [(1080 - (r - l)) // 2, ty + t, (1080 + (r - l)) // 2, ty + b], 'grid_y': VY}
    for f in range(NF):
        canvas = Image.new('RGB', (1080, 1350), BG)
        for frames, idx, i in tiles:
            im = frames[idx[f]]
            z = max(1.0, 1.035 - .035 * math.cos(2 * math.pi * (f / NF) + i * .7))    # 1.0..1.07, seamless
            cw, ch = EW / z, EH / z
            box = ((EW - cw) / 2, (EH - ch) / 2, (EW + cw) / 2, (EH + ch) / 2)
            t = im.resize((TW, TH), Image.LANCZOS, box=box)
            c, rr = i % 3, i // 3
            canvas.paste(t, (G + c * (TW + G), G + rr * (TH + G)))
        canvas.save(f'{T}/o45/{f:04d}.png')
        v = chrome.copy(); v.paste(canvas, (0, VY)); v.save(f'{T}/o916/{f:04d}.png')
    log['tiles'] = [{'name': t[0], 'src': t[1], 't0': t[2], 'n': t[3], 'crop': t[4], 'motion_start': t[5]} for t in TILES]
    # audio: show music v01 18.40–30.40, 0.35 s fade in / 0.6 s fade out, 2-pass loudnorm
    a0 = 18.40; dur = NF / FPS
    run('ffmpeg', '-v', 'error', '-y', '-ss', str(a0), '-t', str(dur), '-i', f'{S}/bravo_v01.mov', '-vn', '-ac', '2', '-ar', '48000',
        '-af', f'afade=t=in:d=0.35,afade=t=out:st={dur-0.6}:d=0.6', f'{T}/pre.wav')
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{T}/pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    js = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true"
    run('ffmpeg', '-v', 'error', '-y', '-i', f'{T}/pre.wav', '-af', ln + ',aresample=48000', f'{T}/mix.wav')
    for d_, out in (('o45', o45), ('o916', o916)):
        run('ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{T}/{d_}/%04d.png', '-i', f'{T}/mix.wav',
            '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-c:a', 'aac', '-b:a', '192k', '-t', str(dur), '-movflags', '+faststart', out)
    json.dump(log, open(f'{T}/log.json', 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
