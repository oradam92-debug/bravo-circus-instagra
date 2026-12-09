"""קרוסלה "מה מחכה לכם בשבת?" – גרסת תל אביב (משימת ישראל 8.12 #1) · ישיבת בוקר 9.12
6 שקפים 1080×1350, צילומי Alena Circus Photo בלבד (אמיתי, בלי AI), פונט אחד: Secular One. מסר אחד בשקף, עד 6 מילים.
שימוש: python3 -I build.py <outdir>
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = "/home/claude/bravo-circus-instagra"; PH = f"{R}/studio/real/photos"; FONT = f"{R}/brand/fonts/SecularOne-Regular.ttf"
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H, M = 1080, 1350, 72
GOLD, WHITE, INK = (246, 200, 76), (255, 255, 255), (36, 12, 58)
# (קובץ, מיקום אנכי של החיתוך 0..1, מיקום הטקסט, כותרת, שורת משנה)
SL = [("2026-12-01_aerial-net-orb.jpg", 0.00, "bot", "מה מחכה לכם בשבת?", "תל אביב · 12.12"),
      ("2026-12-01_silks-dreamcatcher.jpg", 0.05, "bot", "אקרובטיות בגובה של חלום", ""),
      ("2026-12-01_ahinoam-feather.jpg", 0.35, "top", "קפיצות שעוצרות את הנשימה", ""),
      ("2026-12-01_ledcube.jpg", 0.60, "top", "קסם שנדלק בחושך", ""),
      ("2026-12-01_ahinoam-blue-orbs.jpg", 0.30, "bot", "ילדה, פיה ונוצות קסם", "הסיפור שכל המשפחה נכנסת אליו"),
      ("2026-12-01_ahinoam-blue-dreamcatcher.jpg", 0.30, "bot", "ההופעות האחרונות", "שבת 12.12 · 10:00 | 12:30 · אולם סמולרש")]
def font(sz): return ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)
def fit(d, txt, sz, maxw, sw):
    while True:
        f = font(sz); b = d.textbbox((0, 0), txt, font=f, stroke_width=sw, direction="rtl")
        if b[2] - b[0] <= maxw or sz < 30: return f, b
        sz -= 2
def wrap(d, txt, sz, maxw, sw):
    w = txt.split()
    if len(w) < 3: return [txt], fit(d, txt, sz, maxw, sw)[0]
    h = len(w) // 2 if txt.endswith("?") else (len(w) + 1) // 2
    ls = [" ".join(w[:h]), " ".join(w[h:])]
    return ls, min((fit(d, l, sz, maxw, sw)[0] for l in ls), key=lambda f: f.size)
for i, (fn, fy, pos, title, sub) in enumerate(SL, 1):
    im = Image.open(f"{PH}/{fn}").convert("RGB"); sc = W / im.width
    im = im.resize((W, round(im.height * sc)), Image.LANCZOS); y0 = round((im.height - H) * fy); im = im.crop((0, y0, W, y0 + H))
    # שכבה כהה מדורגת מאחורי הטקסט
    g = Image.new("L", (1, H))
    for y in range(H):
        t = (y - H * 0.52) / (H * 0.48) if pos == "bot" else (H * 0.45 - y) / (H * 0.45)
        g.putpixel((0, y), int(215 * max(0, min(1, t)) ** 1.2))
    dark = Image.new("RGB", (W, H), INK); im = Image.composite(dark, im, g.resize((W, H)))
    d = ImageDraw.Draw(im); maxw = W - 2 * M - 48
    lines, tf = wrap(d, title, 112, maxw, 7)
    sf = font(44)
    block = []
    for ln in lines: block.append((ln, tf, GOLD, 7))
    if sub: block.append((sub, sf, WHITE, 3))
    hs = [d.textbbox((0, 0), t, font=f, stroke_width=s, direction="rtl") for t, f, c, s in block]
    tot = sum(b[3] - b[1] for b in hs) + 22 * (len(block) - 1)
    y = (H - 150 - tot) if pos == "bot" else 150
    for (t, f, c, s), b in zip(block, hs):
        x = W - M - 48 - (b[2] - b[0]) - b[0]   # יישור לימין, 120 מהקצה הימני
        d.text((x, y - b[1]), t, font=f, fill=c, stroke_width=s, stroke_fill=INK, direction="rtl"); y += b[3] - b[1] + 22
    # מספור + קרדיט
    d.text((M, H - M - 30), f"{i}/6", font=font(30), fill=WHITE + (0,), stroke_width=2, stroke_fill=INK)
    cr = "צילום: Alena Circus Photo"; cb = d.textbbox((0, 0), cr, font=font(26), direction="rtl")
    d.text((W - M - (cb[2] - cb[0]) - cb[0], H - M - 26), cr, font=font(26), fill=(230, 230, 230), stroke_width=2, stroke_fill=INK, direction="rtl")
    im.save(f"{OUT}/2026-12-10_tlv-carousel-{i}.jpg", quality=93)
print("ok")
