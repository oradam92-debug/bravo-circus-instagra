"""'בזמן שכולם מדליקים נרות בבית…' – טרנד 2.12 #3 · צילום טלפון של ישראל מהקלעים (3.12, IMG_7314), בלי AI.
שימוש: python3 build.py <out.mp4> [workdir]
"""
import os, sys, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = "/home/claude/bravo-circus-instagra"
SRC = f"{R}/media/incoming/raw/2026-12-03_IMG_7314_wings-to-stage.mov"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT = sys.argv[1]; T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/candles-backstage"
W, H = 1080, 1920
# קטעים (שניות במקור) ומהירות: מאחורי הקלעים רגיל, המעבר דרך הקרש 0.8x, הבמה 0.85x
SEGS = [(0.0, 1.4, 1.0), (1.4, 3.0, 0.8), (3.0, 7.10, 0.85)]
REVEAL = sum((e - s) / sp for s, e, sp in SEGS[:2])      # רגע הכניסה לבמה (שניות בפלט)
def run(*a): subprocess.run(a, check=True)
os.makedirs(T, exist_ok=True)

parts = []
for n, (s, e, sp) in enumerate(SEGS):
    parts.append(f"[0:v]trim=start={s}:end={e},setpts=(PTS-STARTPTS)/{sp},scale={W}:{H}:flags=lanczos,fps=25,format=yuv420p[v{n}];")
    parts.append(f"[0:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS,atempo={sp}[a{n}];")
fc = "".join(parts) + "[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]"
run("ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-c:a", "pcm_s16le", f"{T}/base.mov")
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{T}/base.mov"]))
N = round(dur * 25)

font = ImageFont.truetype(FONT, 80, layout_engine=ImageFont.Layout.RAQM)
def block(lines, cy, alpha=1.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); boxes = []
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    y = cy - 50 * len(lines)
    for line, col in lines:
        d = ImageDraw.Draw(lay)
        l, t, r, b = d.textbbox((0, 0), line, font=font, stroke_width=7, direction="rtl")
        x = (W - (r - l)) / 2 - l
        ImageDraw.Draw(sh).text((x + 5, y + 7), line, font=font, fill=(0, 0, 0, 140), stroke_width=7, stroke_fill=(0, 0, 0, 140), direction="rtl")
        d.text((x, y), line, font=font, fill=col + (255,), stroke_width=7, stroke_fill=(46, 16, 72, 255), direction="rtl")
        boxes.append((int(x + l), int(y + t), int(x + r), int(y + b))); y += 100
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7))); out.alpha_composite(lay)
    if alpha < 1: out.putalpha(out.getchannel("A").point(lambda v: int(v * alpha)))
    return out, boxes
WHITE, GOLD = (255, 255, 255), (246, 200, 76)
HOOK = [("בזמן שכולם", WHITE), ("מדליקים נרות בבית…", WHITE)]
PUNCH = [("…אנחנו מדליקים", GOLD), ("את הבמה", GOLD)]
HOOK_CY, PUNCH_CY = 1330, 1330
rf = round(REVEAL * 25)
od = f"{T}/ov"; shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
blank = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cache = {}
for i in range(N):
    if i < rf - 4:   key = ("h", 1.0)
    elif i < rf:     key = ("h", (rf - i) / 5)
    elif i < rf + 4: key = ("p", (i - rf + 1) / 5)
    else:            key = ("p", 1.0)
    if key not in cache:
        cache[key] = block(HOOK if key[0] == "h" else PUNCH, HOOK_CY if key[0] == "h" else PUNCH_CY, key[1])
        if key[1] == 1.0: print(key[0], cache[key][1])
    cache[key][0].save(f"{od}/{i:04d}.png")
run("ffmpeg", "-v", "error", "-y", "-i", f"{T}/base.mov", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-ac", "2", f"{T}/mix.wav")
run("ffmpeg", "-v", "error", "-y", "-i", f"{T}/base.mov", "-framerate", "25", "-i", f"{od}/%04d.png", "-i", f"{T}/mix.wav",
    "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a",
    "-c:v", "libx264", "-profile:v", "high", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "25",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart", OUT)
print("dur", dur, "N", N, "reveal", REVEAL, rf)
