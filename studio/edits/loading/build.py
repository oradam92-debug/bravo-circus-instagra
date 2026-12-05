"""'טוען חנוכה… 0% ← 100%' – טרנד 5.12 #1 (0 to 100 Percent Loading, Virlo Peaking) · צילום אמיתי בלבד, בלי AI, קלינג 0.
צוות: דניאל (עריכה) · מיכל (סאונד: מוזיקת המופע מ-v01 בלבד, עמומה בזמן הטעינה ונפתחת ב-100%) · רוני (QA).
מבנה: 0% במה חשוכה והאורות נדלקים (IMG_7314) → 30% בדים באור (IMG_7314) → 70% רולה-בולה על מגדל (v01) → 100% המעופף הצהוב נוחת (v01).
שימוש: python3 build.py <out.mp4> [workdir]
"""
import os, shutil, subprocess, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = "/home/claude/bravo-circus-instagra"
V1 = f"{R}/media/tiktok/real/promo-full-60s.mp4"                       # v01, 1080x1920, 25fps
B = f"{R}/media/incoming/raw/2026-12-03_IMG_7314_wings-to-stage.mov"    # טלפון מהקלעים, 3.12
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT = sys.argv[1]; T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/loading"
W, H, FPS = 1080, 1920, 25
GRADE_B = "eq=saturation=1.15:contrast=1.06:brightness=0.03"
# (מקור, התחלה, סוף, אחוז, גרייד)
SEGS = [(B, 2.10, 3.10, 0, GRADE_B),      # במה חשוכה, הקרש, האורות נדלקים
        (B, 3.50, 5.30, 30, GRADE_B),     # אמנית על הבדים באלומות
        (V1, 32.20, 33.30, 70, "null"),   # רולה-בולה על מגדל (לפני החיתוך לאמנית ב-33.4)
        (V1, 54.70, 55.82, 100, "null")]  # המעופף הצהוב יורד ונוחת (שוט הקהל מתחיל ב-~55.87)

def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base"); os.makedirs(f"{T}/out")

# 1) בסיס (דניאל) – כל שוט בנפרד, כדי שגבולות החיתוך יהיו מדויקים בפריימים
cuts = [0]; n0 = 0
for n, (src, s, e, p, g) in enumerate(SEGS):
    os.makedirs(f"{T}/s{n}")
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{s:.3f}", "-i", src, "-t", f"{e - s:.3f}", "-vf",
        f"scale={W}:{H}:flags=lanczos,{g},fps={FPS}", "-start_number", "0", f"{T}/s{n}/%04d.png")
    fr = sorted(os.listdir(f"{T}/s{n}"))
    for k, x in enumerate(fr): shutil.move(f"{T}/s{n}/{x}", f"{T}/base/{n0 + k:04d}.png")
    n0 += len(fr); cuts.append(n0)
N = n0
print("frames", N, "cuts", cuts)

# 2) טקסט + פס טעינה
font_big = ImageFont.truetype(FONT, 150, layout_engine=ImageFont.Layout.RAQM)
font_top = ImageFont.truetype(FONT, 78, layout_engine=ImageFont.Layout.RAQM)
WHITE, GOLD, INK = (255, 255, 255), (246, 200, 76), (46, 16, 72)
BAR_X0, BAR_X1, BAR_Y, BAR_H = 150, 930, 1395, 34
def text_c(draw, txt, y, font, col, stroke=7):
    l, t, r, b = draw.textbbox((0, 0), txt, font=font, stroke_width=stroke, direction="rtl")
    x = (W - (r - l)) / 2 - l
    draw.text((x, y), txt, font=font, fill=col + (255,), stroke_width=stroke, stroke_fill=INK + (255,), direction="rtl")
    return (int(x + l), int(y + t), int(x + r), int(y + b))
def overlay(pct, fill, top, col):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    bx = [text_c(d, top, 1130, font_top, WHITE)]
    bx.append(text_c(d, f"{pct}%", 1215, font_big, col, 9))
    d.rounded_rectangle((BAR_X0 - 6, BAR_Y - 6, BAR_X1 + 6, BAR_Y + BAR_H + 6), 22, fill=INK + (230,))
    d.rounded_rectangle((BAR_X0, BAR_Y, BAR_X1, BAR_Y + BAR_H), 17, fill=(255, 255, 255, 70))
    fx = BAR_X1 - (BAR_X1 - BAR_X0) * fill     # עברית: הפס מתמלא מימין לשמאל
    if fill > 0.01: d.rounded_rectangle((fx, BAR_Y, BAR_X1, BAR_Y + BAR_H), 17, fill=col + (255,))
    sh = Image.new("RGBA", (W, H)); sh.paste((0, 0, 0, 0), (0, 0, W, H))
    a = lay.getchannel("A").point(lambda v: int(v * 0.55)); sh.putalpha(a)
    sh = sh.filter(ImageFilter.GaussianBlur(9)); sh.alpha_composite(lay)
    bx.append((BAR_X0 - 6, BAR_Y - 6, BAR_X1 + 6, BAR_Y + BAR_H + 6)); return sh, bx
ramp = 5  # 0.2 ש׳ ספירה בכל קפיצה
log = {}
for f in range(N):
    seg = max(k for k in range(len(SEGS)) if cuts[k] <= f)
    p1 = SEGS[seg][3]; p0 = SEGS[seg - 1][3] if seg else 0
    k = min(1.0, (f - cuts[seg] + 1) / ramp) if seg else 1.0
    pct = round(p0 + (p1 - p0) * k)
    # הפס זוחל בתוך כל שלב (טעינה "חיה") ולא נעצר
    nxt = SEGS[seg + 1][3] if seg + 1 < len(SEGS) else 100
    inner = (f - cuts[seg]) / max(1, cuts[seg + 1] - cuts[seg])
    fill = pct / 100   # הפס = המספר על המסך בדיוק
    done = pct >= 100
    ov, bx = overlay(pct, max(0.0, fill), "חנוכה מוכנה!" if done else "טוען חנוכה…", GOLD if done else WHITE)
    im = Image.open(f"{T}/base/{f:04d}.png").convert("RGBA"); im.alpha_composite(ov)
    im.convert("RGB").save(f"{T}/out/{f:04d}.png")
    log[f] = {"pct": pct, "boxes": bx}
json.dump({"cuts": cuts, "frames": log}, open(f"{T}/layout.json", "w"))

# 3) סאונד (מיכל): מוזיקת המופע מ-v01 ברצף אל האקורד ב-55.38. לפני 100% – עמומה (lowpass) ועולה; ב-100% – פתוחה. + "טיק" על כל קפיצה.
D0 = cuts[3] / FPS; DT = N / FPS; a0 = SEGS[3][1] - D0
run("ffmpeg", "-v", "error", "-y", "-ss", f"{a0:.3f}", "-t", f"{DT:.3f}", "-i", V1, "-vn", "-ac", "2", "-ar", "48000", f"{T}/bed.wav")
run("ffmpeg", "-v", "error", "-y", "-i", f"{T}/bed.wav", "-filter_complex",
    f"[0]asplit[x][y];[x]atrim=0:{D0:.3f},lowpass=f=700,volume=0.75,afade=t=in:d=0.25[m];"
    f"[y]atrim={D0:.3f},asetpts=PTS-STARTPTS,afade=t=out:st={DT - D0 - 0.25:.3f}:d=0.25[o];[m][o]concat=n=2:v=0:a=1",
    f"{T}/music.wav")
sr = 48000; tick = np.zeros(int(DT * sr), np.float32)
tt = np.arange(int(0.05 * sr)) / sr
click = (np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt * 90) * 0.35).astype(np.float32)
for c in cuts[1:4]:
    i = int(c / FPS * sr); tick[i:i + len(click)] += click[:len(tick) - i]
import wave
with wave.open(f"{T}/tick.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(tick, -1, 1) * 32767).astype(np.int16).tobytes())
run("ffmpeg", "-v", "error", "-y", "-i", f"{T}/music.wav", "-i", f"{T}/tick.wav", "-filter_complex",
    "[1]aformat=channel_layouts=stereo[t];[0][t]amix=inputs=2:normalize=0[a]", "-map", "[a]", f"{T}/mix.wav")
# נרמול ל--14 LUFS (שני מעברים)
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{T}/mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
run("ffmpeg", "-v", "error", "-y", "-i", f"{T}/mix.wav", "-af",
    f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",
    "-ar", "48000", f"{T}/final.wav")

# 4) קידוד
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", f"{T}/final.wav",
    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k",
    "-shortest", "-movflags", "+faststart", OUT)
print("done", OUT)
