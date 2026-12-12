"""טיקטוק "אאורה של קרקס" (סבב 2 · 12.12 · טרנד Aura Flex: שוטים כמעט שחור-לבן, קאט חד על כל ביט).
הטוויסט שלנו: 6 אמנים בשחור-לבן, ואז הצבע חוזר בבת אחת (איש האש באור אדום) ← שאלה "שחור-לבן או צבע?".
צילום אמיתי בלבד (v01 = media/tiktok/real/promo-full-60s.mp4). קלינג 0, אין קהל, אין AI. בלי טקסט צרוב של הפרומו.
שוטים (16 פריימים = 0.64 ש׳ = ביט של 93.75 BPM):
1 הצמד הצהוב – 31.40 · 2 ליצן הפסים – 20.40 · 3 הפיה – 35.20 · 4 הלהטוטן בלבן – 38.20 · 5 רולה-בולה – 51.40 · 6 המקפץ – 36.00
צבע: איש האש באור אדום 2.20–3.40 (30 פריימים) · סיום: הפריים האחרון מעומעם + "שחור-לבן / או צבע?" (56 פריימים).
מוזיקה: C46 של נדב (studio/sound/src/c46.py) – בס על כל קאט, אקורד בהיר כשהצבע חוזר.
שימוש: python3 -I build.py <out.mp4> <music.wav> [workdir]
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps
R = "/home/claude/bravo-circus-instagra"
V1 = f"{R}/media/tiktok/real/promo-full-60s.mp4"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT, MUS = sys.argv[1], sys.argv[2]; T = sys.argv[3] if len(sys.argv) > 3 else "/tmp/aura-build"
W, H, FPS = 1080, 1920, 25
BW = "hue=s=0,eq=contrast=1.32:brightness=-0.02:gamma=0.97"
SHOTS = [(31.40, 16, BW), (20.40, 16, BW), (35.20, 16, BW), (38.20, 16, BW), (51.40, 16, BW), (36.00, 16, BW),
         (2.20, 30, "eq=contrast=1.06:saturation=1.25:brightness=0.02")]
END_FRAMES = 56
def run(*a): subprocess.run(a, check=True)
shutil.rmtree(T, ignore_errors=True); os.makedirs(f"{T}/base")
frames = []; k = 0; cuts = []
for si, (ss, nf, grade) in enumerate(SHOTS):
    d = f"{T}/s{si}"; os.makedirs(d)
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-i", V1, "-an", "-vf",
        f"fps={FPS},scale={W}:{H}:flags=lanczos,{grade}", "-frames:v", str(nf), "-start_number", "0", f"{d}/%04d.png")
    fr = sorted(os.listdir(d)); assert len(fr) == nf, (si, len(fr))
    cuts.append(k / FPS)
    for j, x in enumerate(fr):
        p = f"{T}/base/{k:04d}.png"; shutil.move(f"{d}/{x}", p); frames.append((p, si, j)); k += 1
last = frames[-1][0]
frames += [(last, 7, j) for j in range(END_FRAMES)]
N = len(frames); dur = N / FPS; print("frames", N, "dur", dur, "cuts", [round(c, 2) for c in cuts])
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (20, 12, 30)
F_T = ImageFont.truetype(FONT, 96, layout_engine=ImageFont.Layout.RAQM)
F_Q = ImageFont.truetype(FONT, 132, layout_engine=ImageFont.Layout.RAQM)
def text(d, txt, f, y, color, sw=9):
    l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=sw, direction="rtl")
    x = (W - 120 - (r - l)) / 2 - l  # ממורכז בתוך האזור הבטוח (120px מימין)
    d.text((x, y), txt, font=f, fill=color + (255,), stroke_width=sw, stroke_fill=INK + (255,), direction="rtl")
    return (int(x + l), int(y + t), int(x + r), int(y + b))
def layer(kind):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); bx = []
    if kind == "bw": bx.append(text(d, "אאורה של קרקס", F_T, 1370, WHITE))
    elif kind == "end":
        bx.append(text(d, "שחור-לבן", F_Q, 760, WHITE))
        bx.append(text(d, "או צבע?", F_Q, 930, GOLD))
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh, bx
L_BW, L_END = layer("bw"), layer("end"); print("boxes", L_BW[1], L_END[1])
# וינייט עדין לשחור-לבן
vig = Image.new("L", (W, H), 0); dv = ImageDraw.Draw(vig); dv.ellipse((-260, -200, W + 260, H + 200), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(220))
os.makedirs(f"{T}/out")
for fi, (p, si, j) in enumerate(frames):
    im = Image.open(p).convert("RGB")
    if si < 7 and j < 3:  # "פאנץ׳" קטן על כל קאט (זום 1.06 → 1.0 בשלושה פריימים)
        z = [1.06, 1.035, 1.015][j]; w2, h2 = int(W * z), int(H * z)
        im = im.resize((w2, h2), Image.LANCZOS).crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
    if si < 6: im = Image.composite(im, ImageEnhance.Brightness(im).enhance(0.55), vig)
    if si == 6 and j < 2: im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), [0.55, 0.25][j])  # הבזק קצר כשהצבע חוזר
    if si == 7: im = ImageEnhance.Brightness(im).enhance(max(0.5, 1 - 0.2 * (j + 1)))
    im = im.convert("RGBA")
    if si < 6: im.alpha_composite(L_BW[0])
    if si == 7 and j >= 2: im.alpha_composite(L_END[0])
    im.convert("RGB").save(f"{T}/out/{fi:04d}.png")
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{T}/out/%04d.png", "-i", MUS,
    "-filter_complex", f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT)
print("ok", OUT)
