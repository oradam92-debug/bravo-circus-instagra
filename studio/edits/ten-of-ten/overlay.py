"""שכבת טקסט ל"הרגע הזה? 10/10" – PNG שקוף לכל פריים.
python3 overlay.py <out_dir> <n_frames>
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT, N = sys.argv[1], int(sys.argv[2])
os.makedirs(OUT, exist_ok=True)
FONT = "/home/claude/bravo-circus-instagra/brand/fonts/SecularOne-Regular.ttf"
W, H = 1080, 1920
WHITE, GOLD, STROKE = (255, 255, 255), (246, 200, 76), (46, 16, 72)

HOOK = "הרגע הזה…?"
HOOK_C = (680, 262)       # מרכז – למעלה מימין, המעופף בפריים 0 משמאל למעלה
TEN = "10/10"
TEN_C = (500, 262)        # מרכז – מעל המעופף בעצירה (ראש היד ~y 395)
FREEZE = 36               # 1.44 ש׳ – 10/10 נוחת (העצירה מתחילה בפריים 16)
HOOK_OUT = (33, 36)       # fade out


def text_layer(txt, size, fill, center, scale=1.0, alpha=1.0, direction=None):
    f = ImageFont.truetype(FONT, int(size * scale), layout_engine=ImageFont.Layout.RAQM)
    kw = {"direction": direction} if direction else {}
    sw = max(3, int(9 * scale))
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), txt, font=f, stroke_width=sw, **kw)
    x = center[0] - (l + r) / 2
    y = center[1] - (t + b) / 2
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 6, y + 8), txt, font=f, fill=(0, 0, 0, 150), stroke_width=sw, stroke_fill=(0, 0, 0, 150), **kw)
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    lay.alpha_composite(sh)
    ImageDraw.Draw(lay).text((x, y), txt, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=STROKE + (255,), **kw)
    if alpha < 1:
        a = lay.getchannel("A").point(lambda v: int(v * alpha))
        lay.putalpha(a)
    return lay, (x + l, y + t, x + r, y + b)


boxes = {}
for i in range(N):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if i < HOOK_OUT[1]:
        a = 1.0 if i < HOOK_OUT[0] else 1 - (i - HOOK_OUT[0] + 1) / (HOOK_OUT[1] - HOOK_OUT[0] + 1)
        lay, bb = text_layer(HOOK, 96, WHITE, HOOK_C, alpha=a, direction="rtl")
        fr.alpha_composite(lay); boxes.setdefault("hook", bb)
    if i >= FREEZE:
        k = i - FREEZE
        sc = [1.55, 1.3, 1.12, 0.97, 1.02, 1.0][k] if k < 6 else 1.0
        fill = (255, 248, 225) if k < 2 else GOLD     # הבזק קצר בכניסה
        lay, bb = text_layer(TEN, 200, fill, TEN_C, scale=sc, direction="ltr")
        fr.alpha_composite(lay)
        if k >= 5: boxes.setdefault("ten", bb)
    fr.save(f"{OUT}/{i + 1:04d}.png")
print({k: tuple(int(v) for v in b) for k, b in boxes.items()})
