"""קרוסלת "15 ימים של חלום – תודה" · ישיבת בוקר 12.12 · מיכל + רוני
6 תמונות סטילס אמיתיות של Alena Circus Photo + שקף שאלה. 1080x1350, Secular One בלבד, אין AI, אין קהל.
שימוש: python3 -I build.py <outdir>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = "/home/claude/bravo-circus-instagra"; P = f"{R}/studio/real/photos"
FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (46, 16, 72)
# (קובץ, עוגן אנכי 0=למעלה 1=למטה) – שמות הקבצים לא תואמים לתוכן; התוכן בהערה
SL = [("2026-12-01_ahinoam-feather.jpg", 0.45),          # סלטה של הזברות מעל הזירה
      ("2026-12-01_aerial-net-orb.jpg", 0.25),           # מעופפת בחבל עם כדור אור
      ("2026-12-01_juggler-table.jpg", 0.45),            # להטוטן
      ("2026-12-01_ahinoam-blue-orbs.jpg", 0.55),        # הילדה והפיה
      ("2026-12-01_silks-dreamcatcher.jpg", 0.2),        # בדים – לא שקף 1
      ("2026-12-01_acro-flip.jpg", 0.5)]                 # הפיה עם הנוצה
LAST = ("2026-12-01_ahinoam-blue-dreamcatcher.jpg", 0.5)
f = lambda s: ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
def crop(name, anc):
    im = Image.open(f"{P}/{name}").convert("RGB"); w, h = im.size
    s = W / w; im = im.resize((W, round(h * s)), Image.LANCZOS)
    y = round((im.height - H) * anc); return im.crop((0, y, W, y + H))
def ctext(d, txt, font, y, color, sw=7):
    l, t, r, b = d.textbbox((0, 0), txt, font=font, stroke_width=sw, direction="rtl")
    x = (W - (r - l)) / 2 - l
    d.text((x, y), txt, font=font, fill=color, stroke_width=sw, stroke_fill=INK, direction="rtl")
def grad(im, top):   # שכבה כהה הדרגתית בתחתית (עד ~60%)
    g = Image.new("L", (1, H)); 
    for yy in range(H): g.putpixel((0, yy), int(150 * max(0, (yy - top) / (H - top))))
    dark = Image.new("RGB", (W, H), (20, 8, 34)); return Image.composite(dark, im, g.resize((W, H)))
def badge(im, n):
    d = ImageDraw.Draw(im); cx, cy, r = W - 64 - 56, 64 + 56, 56     # פינה ימנית-עליונה, שוליים 64
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GOLD, outline=INK, width=6)
    fn = f(70); l, t, rr, b = d.textbbox((0, 0), str(n), font=fn)
    d.text((cx - (rr - l) / 2 - l, cy - (b - t) / 2 - t), str(n), font=fn, fill=INK)
for i, (name, anc) in enumerate(SL, 1):
    im = crop(name, anc)
    if i == 1:
        im = grad(im, 700); d = ImageDraw.Draw(im)
        ctext(d, "15 ימים של חלום", f(110), 1010, GOLD)
        ctext(d, "תודה שהייתם איתנו", f(66), 1160, WHITE, 6)
    badge(im, i); im.save(f"{OUT}/{i:02d}.jpg", quality=93)
im = crop(*LAST)
dark = Image.new("RGB", (W, H), (20, 8, 34)); im = Image.blend(im, dark, 0.55); d = ImageDraw.Draw(im)
ctext(d, "איזה רגע הכי זכרתם?", f(96), 470, GOLD)
ctext(d, "כתבו מספר מ-1 עד 6", f(80), 630, WHITE, 6)
ctext(d, "צילום: Alena Circus Photo", f(40), 1210, WHITE, 4)
im.save(f"{OUT}/07.jpg", quality=93)
print("ok")
