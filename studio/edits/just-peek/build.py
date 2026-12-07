"""'POV: אמרתם לילדים "רק נציץ חמש דקות"' – POV micro-skit (Async 2026, סקאוט 7.12 #3) · צילום אמיתי בלבד מ-v01, קלינג 0.
צוות: דניאל (עריכה) · מיכל (סאונד: מוזיקת המופע מ-v01 בלבד) · רוני (QA).
שימוש: python3 build.py <out.mp4> [workdir]
"""
import os, shutil, subprocess, sys, json
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = "/home/claude/bravo-circus-instagra"
V1 = f"{R}/media/tiktok/real/promo-full-60s.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT = sys.argv[1]; T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/just-peek"
W, H, FPS = 1080, 1920, 25
# (התחלה, סוף, תווית)  – כל הזמנים ב-v01
SEGS = [(53.00, 54.24, "pov"),            # סלטה אחורית באוויר (לבן) – פריים 0 באמצע הקפיצה
        (51.28, 52.68, "pov"),            # ליצן על רולה-בולה
        (30.24, 31.28, "דקה 12…"),         # ג'אגלינג UV כחול
        (49.40, 50.48, "דקה 40…"),         # אקרובטית הפוכה על החבל
        (47.56, 49.20, "״עוד אחד ונלך…״"),  # הליצן והדלי
        (23.48, 25.00, "end")]            # רקדנית עם מניפות קשת – מחייכת
A0 = 43.4  # מוזיקה (מיכל): v01 ברצף מ-43.4

def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base"); os.makedirs(f"{T}/out")
cuts = [0]; n0 = 0
for n, (s, e, _) in enumerate(SEGS):
    nf = round((e - s) * FPS); os.makedirs(f"{T}/s{n}")
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{s:.3f}", "-i", V1, "-frames:v", str(nf), "-vf",
        f"scale={W}:{H}:flags=lanczos,fps={FPS}", "-start_number", "0", f"{T}/s{n}/%04d.png")
    fr = sorted(os.listdir(f"{T}/s{n}")); assert len(fr) == nf, (n, len(fr), nf)
    for k, x in enumerate(fr): shutil.move(f"{T}/s{n}/{x}", f"{T}/base/{n0 + k:04d}.png")
    n0 += nf; cuts.append(n0)
N = n0; print("frames", N, "cuts", cuts)

WHITE, GOLD, INK = (255, 255, 255), (246, 200, 76), (46, 16, 72)
f_pov = ImageFont.truetype(FONT, 64, layout_engine=ImageFont.Layout.RAQM)
f_main = ImageFont.truetype(FONT, 92, layout_engine=ImageFont.Layout.RAQM)
f_cnt = ImageFont.truetype(FONT, 110, layout_engine=ImageFont.Layout.RAQM)
def text_c(d, txt, y, font, col, stroke=7, rtl=True):
    kw = {"direction": "rtl"} if rtl else {}
    l, t, r, b = d.textbbox((0, 0), txt, font=font, stroke_width=stroke, **kw)
    x = (W - (r - l)) / 2 - l
    d.text((x, y), txt, font=font, fill=col + (255,), stroke_width=stroke, stroke_fill=INK + (255,), **kw)
    return (int(x + l), int(y + t), int(x + r), int(y + b))
def layer(kind):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); bx = []
    if kind == "pov":
        bx.append(text_c(d, "POV", 300, f_pov, GOLD, 6, rtl=False))
        bx.append(text_c(d, "אמרתם לילדים", 385, f_main, WHITE))
        bx.append(text_c(d, "״רק נציץ חמש דקות״", 495, f_main, WHITE))
    elif kind == "end":
        bx.append(text_c(d, "…ונשארנו", 330, f_cnt, GOLD, 8))
        bx.append(text_c(d, "עד הסוף", 460, f_cnt, GOLD, 8))
    else:
        bx.append(text_c(d, kind, 360, f_cnt, WHITE, 8))
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(9)); sh.alpha_composite(lay); return sh, bx
cache = {}; log = {}
for f in range(N):
    seg = max(k for k in range(len(SEGS)) if cuts[k] <= f); kind = SEGS[seg][2]
    if kind not in cache: cache[kind] = layer(kind)
    ov, bx = cache[kind]
    im = Image.open(f"{T}/base/{f:04d}.png").convert("RGBA"); im.alpha_composite(ov)
    im.convert("RGB").save(f"{T}/out/{f:04d}.png"); log[f] = {"seg": seg, "boxes": bx}
json.dump({"cuts": cuts, "frames": log}, open(f"{T}/layout.json", "w"))

DT = N / FPS
run("ffmpeg", "-v", "error", "-y", "-ss", f"{A0:.3f}", "-t", f"{DT:.3f}", "-i", V1, "-vn", "-ac", "2", "-ar", "48000",
    "-af", f"afade=t=in:d=0.05,afade=t=out:st={DT - 0.5:.3f}:d=0.5", f"{T}/bed.wav")
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{T}/bed.wav", "-af", "loudnorm=I=-13.5:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
run("ffmpeg", "-v", "error", "-y", "-i", f"{T}/bed.wav", "-af",
    f"loudnorm=I=-13.5:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",
    "-ar", "48000", f"{T}/final.wav")
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", f"{T}/final.wav",
    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k",
    "-shortest", "-movflags", "+faststart", OUT)
print("done", OUT)
