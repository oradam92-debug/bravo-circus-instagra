"""v2 – הפקה יומית 6.12 (אורן): סיום אחינועם מוארך ל-70 פריימים (8.08 ש׳, כלל 8–20 ש׳). 'לא יודעים מה להביא לילדים בחנוכה?' – טרנד 6.12 #1 של שקד (Christmas list, Later 4.12) · צילום אמיתי בלבד, קלינג 0.
חדר הטיקטוק 6.12: יואב+נעמה (רעיון) · דניאל (עריכה) · מיכל (סאונד) · רוני (QA).
שימוש: python3 build.py <out.mp4> [workdir]
"""
import os, shutil, subprocess, sys, json
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = "/home/claude/bravo-circus-instagra"
V1 = f"{R}/media/tiktok/real/promo-full-60s.mp4"   # v01 – הקלטת המופע
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT = sys.argv[1]; T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/gifthints_v2"
W, H, FPS = 1080, 1920, 25
BEAT = 60 / 136
# (התחלה, סוף, פריימים ביעד, תווית) – כל חיתוך על הגריד של המוזיקה (3 ביטים = 33 פריימים)
SEGS = [(26.02, 26.70, 33, None),                          # שלישיית הזברות על קביים צועדת למצלמה (הוק – כבר בתנועה)
        (22.00, 22.96, 33, ("רמז: משהו", "שעף באוויר…")),       # ג'אגלר באור ירוק, כדורים לבנים
        (28.70, 29.90, 33, ("…שמצחיק", "את כל המשפחה…")),      # ליצן מרים כוס צהובה – ומתחתיה ראש של ליצן שני (הטייק רציף עד 29.96)
        (2.20, 3.12, 33, ("…וזוהר", "בחושך")),                  # אמן עם מניפות לד אדומות
        (33.44, 34.95, 70, "FIN")]                          # אחינועם מחייכת לקהל – v2: 70 פריימים (8.08 ש׳), נעצר לפני "ידיים למעלה" (35.0–35.9, בשימוש בסטורי 12.12)
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base"); os.makedirs(f"{T}/out")
cuts = [0]; n0 = 0
for n, (s, e, nf, _) in enumerate(SEGS):
    os.makedirs(f"{T}/s{n}")
    sp = (e - s) / (nf / FPS)
    vf = f"scale={W}:{H}:flags=lanczos,setpts=PTS/{sp:.4f},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1"
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{s:.3f}", "-t", f"{e - s + 0.2:.3f}", "-i", V1, "-vf", vf,
        "-frames:v", str(nf), "-start_number", "0", f"{T}/s{n}/%04d.png")
    fr = sorted(os.listdir(f"{T}/s{n}")); assert len(fr) == nf, (n, len(fr))
    for k, x in enumerate(fr): shutil.move(f"{T}/s{n}/{x}", f"{T}/base/{n0 + k:04d}.png")
    n0 += nf; cuts.append(n0)
N = n0; print("frames", N, "cuts", cuts)

L = ImageFont.Layout.RAQM
f_q = ImageFont.truetype(FONT, 96, layout_engine=L); f_qs = ImageFont.truetype(FONT, 66, layout_engine=L)
f_h = ImageFont.truetype(FONT, 96, layout_engine=L); f_f = ImageFont.truetype(FONT, 92, layout_engine=L)
WHITE, GOLD, INK = (255, 255, 255), (246, 200, 76), (46, 16, 72)
def text_c(d, txt, y, font, col, stroke=7):
    l, t, r, b = d.textbbox((0, 0), txt, font=font, stroke_width=stroke, direction="rtl")
    x = max((W - 140 - (r - l)) / 2 - l, 60 - l)      # ממורכז בתוך 0..940 (בלי אזור הכפתורים מימין)
    d.text((x, y), txt, font=font, fill=col + (255,), stroke_width=stroke, stroke_fill=INK + (255,), direction="rtl")
    return [int(x + l), int(y + t), int(x + r), int(y + b)]
def overlay(seg):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); bx = []
    lab = SEGS[seg][3]
    if seg == 0:
        bx.append(text_c(d, "לא יודעים מה להביא", 280, f_q, WHITE))
        bx.append(text_c(d, "לילדים בחנוכה?", 400, f_q, WHITE))
    elif lab != "FIN":   # בסיום – בלי השאלה למעלה (לא על הפנים של אחינועם)
        bx.append(text_c(d, "לא יודעים מה להביא", 270, f_qs, WHITE, 6))
        bx.append(text_c(d, "לילדים בחנוכה?", 350, f_qs, WHITE, 6))
    if lab == "FIN":
        bx.append(text_c(d, "חוויה במקום", 1240, f_f, GOLD))
        bx.append(text_c(d, "עוד צעצוע?", 1350, f_f, GOLD))
    elif lab:
        bx.append(text_c(d, lab[0], 1180, f_h, GOLD, 9))
        bx.append(text_c(d, lab[1], 1300, f_h, GOLD, 9))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(9)); sh.alpha_composite(lay); return sh, bx
cache = {}; log = {}
for f in range(N):
    seg = max(k for k in range(len(SEGS)) if cuts[k] <= f)
    if seg not in cache: cache[seg] = overlay(seg)
    ov, bx = cache[seg]
    im = Image.open(f"{T}/base/{f:04d}.png").convert("RGBA"); im.alpha_composite(ov)
    im.convert("RGB").save(f"{T}/out/{f:04d}.png"); log[f] = {"seg": seg, "boxes": bx}
json.dump({"cuts": cuts, "frames": log}, open(f"{T}/layout.json", "w"))

# סאונד (מיכל): מוזיקת המופע מ-v01 ברצף, כך שהביט 35.45 נופל על החיתוך הראשון (1.32); "דינג" מסונתז על כל רמז
DT = N / FPS; A0 = 35.45 - cuts[1] / FPS
run("ffmpeg", "-v", "error", "-y", "-ss", f"{A0:.3f}", "-t", f"{DT:.3f}", "-i", V1, "-vn", "-ac", "2", "-ar", "48000",
    "-af", f"afade=t=in:d=0.06,afade=t=out:st={DT - 0.45:.3f}:d=0.45", f"{T}/bed.wav")
dings = [cuts[k] / FPS for k in (1, 2, 3)]
expr = "+".join(f"between(t,{t:.3f},{t + 0.6:.3f})*0.35*exp(-7*(t-{t:.3f}))*(sin(2*PI*1568*(t-{t:.3f}))+0.4*sin(2*PI*3136*(t-{t:.3f})))" for t in dings)
run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{expr}':s=48000:d={DT:.3f}", "-ac", "2", f"{T}/ding.wav")
run("ffmpeg", "-v", "error", "-y", "-i", f"{T}/bed.wav", "-i", f"{T}/ding.wav", "-filter_complex",
    "[0][1]amix=inputs=2:normalize=0[a]", "-map", "[a]", f"{T}/pre.wav")
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{T}/pre.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
js = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true"
run("ffmpeg", "-v", "error", "-y", "-i", f"{T}/pre.wav", "-af", ln + ",aresample=48000", f"{T}/mix.wav")
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", f"{T}/mix.wav",
    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", OUT)
print("done", OUT, DT)
