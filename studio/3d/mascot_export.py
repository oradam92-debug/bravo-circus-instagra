"""
ייצוא הקמע "נוצי" (ליאור) מרצף PNG עם אלפא:
  python3 studio/3d/mascot_export.py IN_DIR OUT_DIR
יוצא: notzi.mp4 (1080x1920, רקע סגול עם הילה, ללא טקסט, 3 לולאות = 9.6 ש׳, ללא סאונד),
      notzi.gif (480x480 שקוף, לולאה אינסופית), notzi_alpha.webm (VP9 עם אלפא),
      notzi_png_720.zip (רצף PNG שקוף 720x720)
"""
import os, sys, glob, subprocess, zipfile
import numpy as np
from PIL import Image, ImageFilter

IN, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
fs = sorted(glob.glob(os.path.join(IN, "*.png")))
W, H = 1080, 1920
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt((xx - 540) ** 2 + (yy - 900) ** 2) / 1100.0
bg = (np.array([66, 20, 110], np.float32) * np.clip(1 - r, 0, 1)[..., None] +
      np.array([22, 6, 48], np.float32) * np.clip(r, 0, 1)[..., None])
BG = Image.fromarray(bg.astype(np.uint8)).convert("RGBA")
tmp = os.path.join(OUT, "_story"); os.makedirs(tmp, exist_ok=True)
small = os.path.join(OUT, "_720"); os.makedirs(small, exist_ok=True)
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGBA")
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(28))
    glow = Image.new("RGBA", im.size, (200, 120, 255, 0)); glow.putalpha(a.point(lambda v: int(v * 0.55)))
    fr = BG.copy(); fr.alpha_composite(glow, (0, 420)); fr.alpha_composite(im, (0, 420))
    fr.convert("RGB").save(os.path.join(tmp, f"{i:04d}.png"))
    im.resize((720, 720), Image.LANCZOS).save(os.path.join(small, f"notzi_{i:04d}.png"))
run = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
run("-stream_loop", "2", "-framerate", "25", "-i", os.path.join(tmp, "%04d.png"), "-c:v", "libx264", "-preset", "slow",
    "-crf", "17", "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart", os.path.join(OUT, "notzi.mp4"))
run("-framerate", "25", "-i", os.path.join(IN, "%04d.png"), "-vf",
    "fps=20,scale=480:480:flags=lanczos,split[a][b];[a]palettegen=reserve_transparent=1:stats_mode=full[p];"
    "[b][p]paletteuse=dither=bayer:bayer_scale=3:alpha_threshold=110", "-loop", "0", os.path.join(OUT, "notzi.gif"))
run("-framerate", "25", "-i", os.path.join(IN, "%04d.png"), "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p",
    "-b:v", "0", "-crf", "30", "-row-mt", "1", os.path.join(OUT, "notzi_alpha.webm"))
with zipfile.ZipFile(os.path.join(OUT, "notzi_png_720.zip"), "w", zipfile.ZIP_STORED) as z:
    for p in sorted(glob.glob(os.path.join(small, "*.png"))): z.write(p, os.path.basename(p))
print("ok", len(fs))
