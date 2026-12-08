"""רילס/טיקטוק "תל אביב · שבת 12.12 – ההופעות האחרונות" · בנוי באולפן OpenMontage (video_trimmer + video_stitch + color_grade) + כרטיסי טקסט Pillow/raqm.
צילום אמיתי מהמופע (bravo_v01, רק שוטים בלי טקסט צרוב ובלי קהל). מוזיקה: C01 "מעוז צור" (נדב) 6.40–15.55 – לא עלה אף פעם; ה"טה-דה" (15.46) נוחת על כרטיס הסיום.
שימוש: python3 -I build.py <out.mp4>
"""
import os, sys, shutil, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"; OM = "/home/claude/tools/OpenMontage"
sys.path.insert(0, OM); os.chdir(OM)
from tools.tool_registry import registry
registry.discover(); trim, stitch, grade = registry.get("video_trimmer"), registry.get("video_stitch"), registry.get("color_grade")
SRC = f"{R}/studio/real/bravo_v01.mov"; MUS = f"{R}/studio/sound/cues/C01-maoz-tzur-festive.m4a"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"; OUT = sys.argv[1]; T = "/tmp/tlv"; W, H, FPS = 1080, 1920, 30
SHOTS = [(54.40, 1.36, 1), (42.55, 1.36, 1), (38.14, 0.85, 0), (27.40, 0.91, 0), (29.00, 0.91, 0), (52.00, 0.91, 0), (31.33, 0.82, 0), (48.40, 2.03, 2)]
CARDS = {1: ["תל אביב", "שבת 12.12"], 2: ["ההופעות", "האחרונות"]}
shutil.rmtree(T, ignore_errors=True); os.makedirs(T)
clips = []
for i, (st, d, c) in enumerate(SHOTS):
    raw = f"{T}/r{i}.mp4"
    r = trim.execute({"operation": "cut", "input_path": SRC, "output_path": raw, "start_seconds": st, "end_seconds": st + d, "codec": "libx264"}); assert r.success, r
    clips.append((raw, d, c))
seq = f"{T}/seq.mp4"
r = stitch.execute({"operation": "stitch", "clips": [c[0] for c in clips], "output_path": seq, "transition": "cut", "auto_normalize": True}); assert r.success, r
graded = f"{T}/graded.mp4"
r = grade.execute({"input_path": seq, "output_path": graded, "profile": "cinematic_warm", "intensity": 0.45, "crf": 17}); assert r.success, r
# כרטיסי טקסט (אזור בטוח: 250 למעלה, 420 למטה, 120 מימין)
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (46, 16, 72)
def card(lines, color):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); f = ImageFont.truetype(FONT, 118, layout_engine=ImageFont.Layout.RAQM)
    for li, t in enumerate(lines):
        l, tp, rr, b = d.textbbox((0, 0), t, font=f, stroke_width=10, direction="rtl")
        x = (W - 120 - (rr - l)) / 2 - l; y = 300 + li * 140
        d.text((x, y), t, font=f, fill=color + (255,), stroke_width=10, stroke_fill=INK + (255,), direction="rtl")
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * .5))); sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); return sh
card(CARDS[1], WHITE).save(f"{T}/c1.png"); card(CARDS[2], GOLD).save(f"{T}/c2.png")
t1 = SHOTS[0][1] + SHOTS[1][1]; t2 = sum(s[1] for s in SHOTS[:-1]); dur = sum(s[1] for s in SHOTS)
fc = (f"[0:v]scale={W}:{H},fps={FPS}[v];[v][1:v]overlay=0:0:enable='lt(t,{t1:.3f})'[a];[a][2:v]overlay=0:0:enable='gte(t,{t2:.3f})'[v2];"
      f"[3:a]atrim=6.40:{6.40+dur:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={dur-0.25:.3f}:d=0.25,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[au]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", graded, "-i", f"{T}/c1.png", "-i", f"{T}/c2.png", "-i", MUS, "-filter_complex", fc,
                "-map", "[v2]", "-map", "[au]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-t", f"{dur:.3f}", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT, dur)
