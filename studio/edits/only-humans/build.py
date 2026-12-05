"""'דברים ששום AI לא יעשה במקומנו' – טרנד 5.12 #2 (Building something AI can never replace, Later) · צילום אמיתי בלבד, בלי AI ובלי תלת מימד, קלינג 0.
הפקה יומית 5.12 (#1 "טוען חנוכה" כבר הופק ע"י חדר הטיקטוק; #4–#6 צריכים חומר שטח).
צוות: דניאל (עריכה) · מיכל (סאונד: מוזיקת המופע מ-v01) · שירה (טיפוגרפיה) · רוני (QA).
שימוש: python3 build.py <out.mp4> [workdir]
"""
import os, shutil, subprocess, sys, json
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = "/home/claude/bravo-circus-instagra"
V1 = f"{R}/media/tiktok/real/promo-full-60s.mp4"                     # v01 – הקלטת המופע
B = f"{R}/media/incoming/raw/2026-12-03_IMG_7314_wings-to-stage.mov"  # טלפון מהקלעים 3.12
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT = sys.argv[1]; T = sys.argv[2] if len(sys.argv) > 2 else "/tmp/onlyhumans"
W, H, FPS = 1080, 1920, 25
# (מקור, התחלה, סוף, מהירות, תווית)
SEGS = [(V1, 19.52, 20.00, 0.36, "לעוף"),                 # אקרובט בצהוב-כתום בסלטה באוויר (לפני 19.30 רק טשטוש בקצה)
        (B, 0.00, 1.00, 0.50, "להכין כל כדור ביד"),       # ג'אגלר מכין כדורים מאחורי הקלעים (לפני שהעגלה נכנסת)
        (V1, 30.25, 31.28, 0.60, "ללהטט בחושך"),          # ג'אגלינג UV, כדורים ירוקים (הצמד הצהוב מתחיל ב-~31.33)
        (V1, 25.00, 25.95, 0.25, "להחזיק חזק")]           # ידיים על החבל – והאמנית תלויה עליו (חושף ב-~25.6)
# הוצא: v01 0.0–0.95 (בדים) – יש בו מעבר מתמזג לשתי האמניות יד ביד (שוט של נר 2 היום)
FINAL = "את זה עושים רק בני אדם"   # מחליף את התווית בשנייה האחרונה

def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base"); os.makedirs(f"{T}/out")
cuts = [0]; n0 = 0
for n, (src, s, e, sp, _) in enumerate(SEGS):
    os.makedirs(f"{T}/s{n}")
    dur = (e - s) / sp; nf = round(dur * FPS)
    vf = f"scale={W}:{H}:flags=lanczos,setpts=PTS/{sp},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1" if sp < 1 else f"scale={W}:{H}:flags=lanczos,fps={FPS}"
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{s:.3f}", "-t", f"{e - s:.3f}", "-i", src, "-vf", vf,
        "-frames:v", str(nf), "-start_number", "0", f"{T}/s{n}/%04d.png")
    fr = sorted(os.listdir(f"{T}/s{n}"))
    for k, x in enumerate(fr): shutil.move(f"{T}/s{n}/{x}", f"{T}/base/{n0 + k:04d}.png")
    n0 += len(fr); cuts.append(n0)
N = n0; print("frames", N, "cuts", cuts)

f_head = ImageFont.truetype(FONT, 86, layout_engine=ImageFont.Layout.RAQM)
f_lab = ImageFont.truetype(FONT, 118, layout_engine=ImageFont.Layout.RAQM)
f_fin = ImageFont.truetype(FONT, 92, layout_engine=ImageFont.Layout.RAQM)
WHITE, GOLD, INK = (255, 255, 255), (246, 200, 76), (46, 16, 72)
def text_c(d, txt, y, font, col, stroke=7):
    l, t, r, b = d.textbbox((0, 0), txt, font=font, stroke_width=stroke, direction="rtl")
    x = (W - 140 - (r - l)) / 2 - l + 0   # ממורכז בתוך 0..940 (בלי אזור הכפתורים מימין) – מוזז קלות שמאלה
    x = max(x, 60 - l)
    d.text((x, y), txt, font=font, fill=col + (255,), stroke_width=stroke, stroke_fill=INK + (255,), direction="rtl")
    return [int(x + l), int(y + t), int(x + r), int(y + b)]
def overlay(lab, fin):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); bx = []
    bx.append(text_c(d, "דברים ששום AI", 270, f_head, WHITE))
    bx.append(text_c(d, "לא יעשה במקומנו:", 375, f_head, WHITE))
    if fin:
        bx.append(text_c(d, "את זה עושים", 1180, f_fin, GOLD))
        bx.append(text_c(d, "רק בני אדם", 1290, f_fin, GOLD))
    else:
        bx.append(text_c(d, lab, 1230, f_lab, GOLD, 9))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(9)); sh.alpha_composite(lay); return sh, bx
FIN_FROM = N - 25   # השנייה האחרונה
cache = {}; log = {}
for f in range(N):
    seg = max(k for k in range(len(SEGS)) if cuts[k] <= f)
    fin = f >= FIN_FROM; key = (seg, fin)
    if key not in cache: cache[key] = overlay(SEGS[seg][4], fin)
    ov, bx = cache[key]
    im = Image.open(f"{T}/base/{f:04d}.png").convert("RGBA"); im.alpha_composite(ov)
    im.convert("RGB").save(f"{T}/out/{f:04d}.png"); log[f] = {"seg": seg, "fin": fin, "boxes": bx}
json.dump({"cuts": cuts, "fin_from": FIN_FROM, "frames": log}, open(f"{T}/layout.json", "w"))

# סאונד (מיכל): מוזיקת המופע מ-v01 39.0 ברצף, fade-in קצר ו-fade-out של 0.4 ש׳, loudnorm בשני מעברים ל--14 LUFS
DT = N / FPS
run("ffmpeg", "-v", "error", "-y", "-ss", "39.0", "-t", f"{DT:.3f}", "-i", V1, "-vn", "-ac", "2", "-ar", "48000",
    "-af", f"afade=t=in:d=0.08,afade=t=out:st={DT - 0.4:.3f}:d=0.4", f"{T}/bed.wav")
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{T}/bed.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
js = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true"
run("ffmpeg", "-v", "error", "-y", "-i", f"{T}/bed.wav", "-af", ln + ",aresample=48000", f"{T}/mix.wav")
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", f"{T}/mix.wav",
    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", OUT)
print("done", OUT, N / FPS)
