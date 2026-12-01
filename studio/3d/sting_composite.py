"""
קומפוזיטינג לסטינג לוכד החלומות (עמית): רקע חלל סגול עם כוכבים מנצנצים, הילה (bloom),
פיצוץ אור עם קרניים וניצוצות, טקסט עברי ב-Pillow+raqm (Secular One) וסאונד מהאפקטים
הקיימים של מיכל (studio/music/01, 03 – מסונתזים, בלי מוזיקה מוגנת), מנורמל ל-‎-14 LUFS.

שימוש:
  python3 studio/3d/sting_composite.py intro /tmp/3d/intro OUT_DIR
  python3 studio/3d/sting_composite.py outro /tmp/3d/outro OUT_DIR
יוצא: OUT_DIR/<mode>.mp4 (H.264+AAC, בלי אלפא), OUT_DIR/<mode>_alpha/ (PNG RGBA),
       OUT_DIR/<mode>_alpha.mov (ProRes 4444 עם אלפא), OUT_DIR/<mode>_alpha.webm (VP9 עם אלפא)
"""
import math, os, sys, glob, random, subprocess, json, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MODE, IN, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 25
FONT = os.path.join(REPO, "brand/fonts/SecularOne-Regular.ttf")
frames = sorted(glob.glob(os.path.join(IN, "*.png")))
N = len(frames)
BURST_F = {"intro": 44, "outro": 30}[MODE]
BURST_C = {"intro": (540, 930), "outro": (540, 800)}[MODE]
TEXT = "כרטיסים בקופת תל אביב" if MODE == "outro" else None
rng = random.Random(11)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(f, a, b): return clamp((f - a) / float(b - a))

# ---------- background: purple space gradient + stars
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt((xx - 540) ** 2 + (yy - 900) ** 2) / 1100.0
top = np.array([22, 6, 48], np.float32); mid = np.array([62, 18, 104], np.float32)
bg = (mid[None, None, :] * np.clip(1 - r, 0, 1)[..., None] + top[None, None, :] * np.clip(r, 0, 1)[..., None])
bg *= (1 - 0.35 * np.clip(r - 0.55, 0, 1))[..., None]          # vignette
stars = [(rng.uniform(-60, W + 60), rng.uniform(-60, H + 60), rng.choice([1, 1, 1, 1.5, 2, 2.5]),
          rng.uniform(0.35, 1.0), rng.uniform(0, 6.28), rng.uniform(0.15, 0.45),
          rng.choice([(255, 255, 255), (255, 225, 160), (225, 190, 255)])) for _ in range(380)]
big = [(rng.uniform(60, W - 60), rng.uniform(80, H - 80), rng.uniform(9, 16), rng.uniform(0, 6.28)) for _ in range(9)]

def star_layer(f):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    z = 1 + 0.06 * f / N
    for x, y, s, b, ph, sp, col in stars:
        x2 = 540 + (x - 540) * z; y2 = 900 + (y - 900) * z
        a = b * (0.55 + 0.45 * math.sin(ph + f * sp))
        c = tuple(int(v * a) for v in col)
        d.ellipse((x2 - s, y2 - s, x2 + s, y2 + s), fill=c)
    for x, y, s, ph in big:
        a = 0.5 + 0.5 * math.sin(ph + f * 0.25); L = s * (0.6 + 0.6 * a); c = (int(255 * a), int(230 * a), int(170 * a))
        d.line((x - L, y, x + L, y), fill=c, width=2); d.line((x, y - L, x, y + L), fill=c, width=2)
        d.ellipse((x - 2.5, y - 2.5, x + 2.5, y + 2.5), fill=(255, 255, 255))
    glow = im.filter(ImageFilter.GaussianBlur(3))
    return np.asarray(ImageChops.add(im, glow), np.float32)

# ---------- burst (rays + radial glow) on a quarter-res grid
q = 4
gy, gx = np.mgrid[0:H // q, 0:W // q].astype(np.float32)
dx = gx * q - BURST_C[0]; dy = gy * q - BURST_C[1]
rad = np.sqrt(dx * dx + dy * dy); ang = np.arctan2(dy, dx)
sparks = [(rng.uniform(0, 6.28), rng.uniform(380, 1100), rng.uniform(2, 5)) for _ in range(70)]
GOLD = np.array([255, 205, 120], np.float32)

def burst_layer(f):
    k = math.exp(-((f - BURST_F) / 2.6) ** 2) if f <= BURST_F else math.exp(-((f - BURST_F) / 5.0) ** 2)
    if k < 0.01 and f < BURST_F: return None
    R = 120 + 900 * seg(f, BURST_F - 6, BURST_F + 12)
    glow = np.exp(-(rad / (R * 0.55)) ** 2) * k
    rays = (np.maximum(0, np.cos(14 * ang + f * 0.08)) ** 10) * np.exp(-rad / (R * 0.9)) * k * 0.8
    v = np.clip(glow * 1.2 + rays, 0, 2)
    im = Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    m = np.asarray(im, np.float32)[..., None] / 255.0
    lay = m * np.array([255, 235, 190], np.float32)
    # sparks
    t = f - BURST_F
    if 0 <= t < 26:
        sp = Image.new("RGB", (W, H)); d = ImageDraw.Draw(sp)
        e = 1 - (1 - t / 26.0) ** 3; fade = 1 - t / 26.0
        for a, dist, s in sparks:
            x = BURST_C[0] + math.cos(a) * dist * e; y = BURST_C[1] + math.sin(a) * dist * e
            c = (int(255 * fade), int(215 * fade), int(140 * fade)); ss = s * (0.6 + 0.4 * fade)
            d.ellipse((x - ss, y - ss, x + ss, y + ss), fill=c)
        sp = ImageChops.add(sp, sp.filter(ImageFilter.GaussianBlur(5)))
        lay = lay + np.asarray(sp, np.float32)
    flash = 0.45 * k
    return lay, flash

# ---------- Hebrew line (outro)
def text_layer():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if not TEXT: return lay
    font = ImageFont.truetype(FONT, 74, layout_engine=ImageFont.Layout.RAQM)
    bb = font.getbbox(TEXT, direction="rtl", language="he")
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    cy = 1555; bw, bh = tw + 110, 126
    d = ImageDraw.Draw(lay)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(
        (540 - bw / 2, cy - bh / 2 + 8, 540 + bw / 2, cy + bh / 2 + 8), 30, fill=(0, 0, 0, 150))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d.rounded_rectangle((540 - bw / 2, cy - bh / 2, 540 + bw / 2, cy + bh / 2), 30, fill=(178, 20, 44, 255),
                        outline=(255, 205, 110, 255), width=5)
    d.text((540 - tw / 2 - bb[0], cy - th / 2 - bb[1]), TEXT, font=font, fill=(255, 236, 190, 255),
           direction="rtl", language="he", stroke_width=2, stroke_fill=(90, 8, 24, 255))
    return lay
TXT = text_layer()
TXT_IN = (46, 56)

# ---------- per frame
ad = os.path.join(OUT, f"{MODE}_alpha"); os.makedirs(ad, exist_ok=True)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                        "-pix_fmt", "yuv420p", "-profile:v", "high", os.path.join(OUT, f"{MODE}_v.mp4")],
                       stdin=subprocess.PIPE)
for i, fp in enumerate(frames):
    f = int(os.path.basename(fp)[:4])
    fg = np.asarray(Image.open(fp).convert("RGBA"), np.float32) / 255.0
    a = fg[..., 3:4]; prem = fg[..., :3] * a * 255.0
    # bloom from the bright parts of the 3D layer
    small = Image.fromarray(np.clip(prem, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    sm = np.asarray(small, np.float32); sm = np.clip(sm - 170, 0, None) * 1.6
    b1 = Image.fromarray(np.clip(sm, 0, 255).astype(np.uint8))
    bloom = (np.asarray(b1.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR), np.float32) * 0.9 +
             np.asarray(b1.filter(ImageFilter.GaussianBlur(18)).resize((W, H), Image.BILINEAR), np.float32) * 0.7)
    add = bloom
    bl = burst_layer(f); flash = 0.0
    if bl is not None:
        add = add + bl[0]; flash = bl[1]
    # final (opaque)
    col = bg + star_layer(f) * 0.9
    col = col * (1 - a) + prem
    col = col + add
    col = col + flash * GOLD[None, None, :] * 0.6
    img = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert("RGBA")
    if TEXT:
        t = seg(f, *TXT_IN)
        if t > 0:
            e = 1 - (1 - t) ** 3
            tl = TXT.copy(); tl.putalpha(Image.eval(TXT.getchannel("A"), lambda v: int(v * e)))
            img.alpha_composite(tl, (0, int(40 * (1 - e))))
    enc.stdin.write(img.convert("RGB").tobytes())
    # alpha version (no background / stars): 3D + bloom + burst (+ text)
    addc = np.clip(add + flash * GOLD[None, None, :] * 0.25, 0, 255)
    la = np.max(addc, axis=2, keepdims=True) / 255.0
    A = np.clip(a + la * (1 - a), 0, 1)
    rgb = np.clip(prem + addc, 0, 255) / np.maximum(A, 1e-4)
    ai = Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), A * 255], 2).astype(np.uint8), "RGBA")
    if TEXT and seg(f, *TXT_IN) > 0:
        e = 1 - (1 - seg(f, *TXT_IN)) ** 3
        tl = TXT.copy(); tl.putalpha(Image.eval(TXT.getchannel("A"), lambda v: int(v * e)))
        ai.alpha_composite(tl, (0, int(40 * (1 - e))))
    ai.save(os.path.join(ad, f"{i:04d}.png"), compress_level=3)
    print(MODE, i, flush=True) if i % 10 == 0 else None
enc.stdin.close(); enc.wait()
dur = N / FPS

# ---------- sound: cuts from Michal's synthesized SFX stems (no music)
M = os.path.join(REPO, "studio/music")
sfx01 = os.path.join(M, "01/01_sfx.wav"); sfx03 = os.path.join(M, "03/03_sfx.wav")
bs = BURST_F / FPS
if MODE == "intro":
    parts = [(sfx01, 0.20, 1.8, 0.00, 0), (sfx03, 0.10, 2.0, 0.55, -2), (sfx01, 4.40, 3.1, bs - 0.10, 0)]
else:
    parts = [(sfx03, 0.10, 2.0, 0.00, 0), (sfx01, 0.20, 1.8, 0.35, -4), (sfx01, 4.40, 3.1, bs - 0.10, 0)]
inputs, fl = [], []
for j, (src, ss, du, at, g) in enumerate(parts):
    inputs += ["-ss", str(ss), "-t", str(du), "-i", src]
    fl.append(f"[{j}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(at*1000)}:all=1[a{j}]")
fl.append("".join(f"[a{j}]" for j in range(len(parts))) +
          f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{dur},afade=t=out:st={dur-0.35}:d=0.35[mix]")
raw = os.path.join(OUT, f"{MODE}_raw.wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fl), "-map", "[mix]", raw], check=True)

def lufs(path):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]); tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1])
    return I, tp
gain = 0.0
for _ in range(3):
    I, _tp = lufs(raw if gain == 0 else os.path.join(OUT, f"{MODE}.wav"))
    gain += -14.0 - I
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                    f"volume={gain}dB,aresample=192000,alimiter=limit=0.79:attack=1:release=50:level=disabled,aresample=48000",
                    os.path.join(OUT, f"{MODE}.wav")], check=True)
print("audio", lufs(os.path.join(OUT, f"{MODE}.wav")))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(OUT, f"{MODE}_v.mp4"), "-i",
                os.path.join(OUT, f"{MODE}.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-shortest", "-movflags", "+faststart", os.path.join(OUT, f"{MODE}.mp4")], check=True)
# alpha deliverables
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(ad, "%04d.png"),
                "-i", os.path.join(OUT, f"{MODE}.wav"), "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le",
                "-c:a", "pcm_s16le", os.path.join(OUT, f"{MODE}_alpha.mov")], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(ad, "%04d.png"),
                "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "30", "-row-mt", "1",
                "-an", os.path.join(OUT, f"{MODE}_alpha.webm")], check=True)
print("done", MODE, dur)
