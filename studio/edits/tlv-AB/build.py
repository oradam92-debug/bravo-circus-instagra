"""תל אביב – ההופעות האחרונות: A "בלי אפקטים" (טיקטוק) ו-B "לפני שהאורות נדלקים" (אינסטגרם).
קו הפקה cinematic של OpenMontage: video_stitch + color_grade (OpenMontage) · שוטים/האטה/קפיאה/צבע לכל שוט ב-ffmpeg · טקסט Pillow/raqm עם כניסה מונפשת.
שימוש: python3 -I build.py A|B <out.mp4>
"""
import os, sys, shutil, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = "/home/claude/bravo-circus-instagra"; OM = "/home/claude/tools/OpenMontage"
sys.path.insert(0, OM); os.chdir(OM)
from tools.tool_registry import registry
registry.discover(); stitch, grade = registry.get("video_stitch"), registry.get("color_grade")
W, H, FPS = 1080, 1920, 30; FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
V1 = f"{R}/studio/real/bravo_v01.mov"; BS = lambda n: f"{R}/studio/real/2026-12-03_backstage-IMG_{n}.mov"
COOL = "eq=saturation=0.75:contrast=1.06:brightness=-0.03,colorbalance=bs=0.08:bm=0.04:rs=-0.04,noise=alls=6:allf=t"
WARM = "eq=saturation=1.12:contrast=1.05"
# (src, start, out_dur, speed, freeze_after, vf_extra, punch)
CUTS = {
 "A": dict(segs=[(V1, 42.95, 1.20, 1.0, 0.45, WARM, 0.08), (V1, 38.12, 0.88, 1, None, WARM, 0), (V1, 29.00, 0.90, 1, None, WARM, 0),
                 (V1, 52.00, 0.90, 1, None, WARM, 0), (V1, 31.32, 0.84, 1, None, WARM, 0), (V1, 54.40, 1.20, 0.85, None, WARM, 0),
                 (V1, 42.36, 0.58, 1, None, WARM, 0), (V1, 46.00, 1.50, 1, None, WARM, 0)],
          music=(f"{R}/studio/sound/cues/C01-maoz-tzur-festive.m4a", 9.46), grade=0.35,
          cards=[(["בלי אפקטים."], (255, 255, 255), 0.05, 1.20, 1250), (["תל אביב · שבת 12.12", "ההופעות האחרונות"], (246, 200, 76), 6.00, 8.0)], whoosh=0.30),
 "B": dict(segs=[(BS(7318), 0.20, 1.20, 1, None, COOL, 0), (BS(7317), 1.30, 1.10, 1, None, COOL, 0), (BS(7325), 1.50, 1.10, 1, None, COOL, 0),
                 (BS(7315), 0.60, 1.20, 1, None, COOL + ",fade=t=out:st=0.85:d=0.35", 0), ("black", 0, 0.40, 1, None, "", 0),
                 (BS(7323), 1.20, 1.62, 1, None, WARM, 0), (V1, 42.40, 1.00, 1, None, WARM, 0), (V1, 38.12, 0.88, 1, None, WARM, 0),
                 (V1, 54.32, 1.50, 1, None, WARM, 0), (V1, 1.00, 1.00, 1, None, WARM, 0)],
          music=("/tmp/sound/work/cueB.wav", 0.0), grade=0.25,
          cards=[(["שבת."], (255, 255, 255), 0.15, 1.20), (["פעם אחרונה."], (255, 255, 255), 2.45, 3.40), (["תל אביב · 12.12", "ההופעות האחרונות"], (246, 200, 76), 8.50, 11.0)], whoosh=None)}
which, OUT = sys.argv[1], sys.argv[2]; C = CUTS[which]; T = f"/tmp/tlv{which}"
shutil.rmtree(T, ignore_errors=True); os.makedirs(T)
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
clips = []
for i, (src, st, d, sp, frz, vf, punch) in enumerate(C["segs"]):
    o = f"{T}/s{i}.mp4"
    if src == "black":
        ff("-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}:d={d}", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{d}", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", o)
        clips.append(o); continue
    srcd = (frz if frz else d * sp)
    chain = [f"setpts=(PTS-STARTPTS)/{sp}", f"scale={W}:{H}:force_original_aspect_ratio=increase", f"crop={W}:{H}", f"fps={FPS}"]
    if frz: chain.append(f"tpad=stop_mode=clone:stop_duration={d - frz + 0.1}")
    if punch: chain += [f"scale=w='trunc({W}*(1+{punch}*min(t/{d},1))/2)*2':h='trunc({H}*(1+{punch}*min(t/{d},1))/2)*2':eval=frame", f"crop={W}:{H}:(iw-{W})/2:0"]
    if vf: chain.append(vf)
    ff("-ss", f"{st}", "-t", f"{srcd + 0.05}", "-i", src, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-vf", ",".join(chain), "-map", "0:v", "-map", "1:a",
       "-t", f"{d}", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", o)
    clips.append(o)
seq = f"{T}/seq.mp4"; r = stitch.execute({"operation": "stitch", "clips": clips, "output_path": seq, "transition": "cut", "auto_normalize": True}); assert r.success, r.error
gr = f"{T}/gr.mp4"; r = grade.execute({"input_path": seq, "output_path": gr, "profile": "cinematic_warm", "intensity": C["grade"], "crf": 16}); assert r.success, r.error
dur = round(sum(s[2] for s in C["segs"]), 3)
INK = (46, 16, 72)
def card(lines, color, path, y0=300):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); f = ImageFont.truetype(FONT, 112, layout_engine=ImageFont.Layout.RAQM)
    for li, t in enumerate(lines):
        l, tp, rr, b = d.textbbox((0, 0), t, font=f, stroke_width=10, direction="rtl")
        d.text(((W - 120 - (rr - l)) / 2 - l + 0, y0 + li * 140), t, font=f, fill=color + (255,), stroke_width=10, stroke_fill=INK + (255,), direction="rtl")
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * .5))); sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(lay); sh.save(path)
ins, fc, last = ["-i", gr], [], "[0:v]"
for k, cd in enumerate(C["cards"]):
    lines, col, a, b = cd[:4]; y0 = cd[4] if len(cd) > 4 else 300
    p = f"{T}/c{k}.png"; card(lines, col, p, y0); ins += ["-loop", "1", "-t", f"{b - a:.3f}", "-i", p]
    fc.append(f"[{k+1}:v]format=rgba,fade=t=in:st=0:d=0.18:alpha=1,setpts=PTS-STARTPTS+{a}/TB[t{k}]")
    fc.append(f"{last}[t{k}]overlay=x=0:y='18*max(0,1-(t-{a})/0.18)':enable='between(t,{a},{b})':eof_action=pass[v{k}]"); last = f"[v{k}]"
mi = len(C["cards"]) + 1; mus, off = C["music"]
ins += ["-i", mus]
au = f"[{mi}:a]atrim={off}:{off + dur},asetpts=PTS-STARTPTS"
if C["whoosh"] is not None:
    ins += ["-f", "lavfi", "-t", "0.5", "-i", "anoisesrc=c=pink:a=0.5:r=48000"]
    fc.append(f"[{mi+1}:a]highpass=f=900,lowpass=f=5000,afade=t=in:d=0.2,afade=t=out:st=0.2:d=0.3,volume=0.5,adelay={int(C['whoosh']*1000)}|{int(C['whoosh']*1000)},aformat=channel_layouts=stereo[wh]")
    fc.append(f"{au}[m];[m][wh]amix=inputs=2:normalize=0[mx]"); au = "[mx]"
fc.append((au if au=="[mx]" else au+",")+f"afade=t=out:st={dur - 0.3}:d=0.3,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[au]")
ff(*ins, "-filter_complex", ";".join(fc), "-map", last, "-map", "[au]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
   "-c:a", "aac", "-b:a", "192k", "-t", f"{dur}", "-r", "30", "-movflags", "+faststart", OUT + ".tmp.mp4")
import re
m = subprocess.run(["ffmpeg", "-i", OUT + ".tmp.mp4", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1]); g = -14.0 - I
ff("-i", OUT + ".tmp.mp4", "-c:v", "copy", "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:level=disabled", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT); os.remove(OUT + ".tmp.mp4")
shutil.rmtree(T, ignore_errors=True); print("ok", which, OUT, dur)
