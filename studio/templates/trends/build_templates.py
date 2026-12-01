"""שירה · תבניות לטרנדים #2 ("בבוקר / בערב") ו-#3 ("בזמן האחרון בגלריה של הטלפון בקרקס").
שימוש:  python3 build_templates.py            -> מייצר PNG-ים שקופים + מסך גלריה ריק
        python3 build_templates.py clip1.mp4 clip2.mp4 ...  -> מסך גלריה עם תמונות ממוזערות מהקליפים (פריים מ-0.3 ש׳)
"""
import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '../../../brand/fonts/SecularOne-Regular.ttf')
W, H = 1080, 1920
def f(sz): return ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)
def label(txt, sz, fill, stroke_fill):
    fo = f(sz); b = fo.getbbox(txt, direction='rtl', stroke_width=6)
    im = Image.new('RGBA', (b[2] - b[0] + 80, b[3] - b[1] + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((40 - b[0], 40 - b[1]), txt, font=fo, fill=fill, direction='rtl', stroke_width=6, stroke_fill=stroke_fill)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(10)))
    out = Image.new('RGBA', im.size); out.alpha_composite(sh); out.alpha_composite(im); return out
# #2 titles (placed at y≈360 on the clip)
label('בבוקר', 170, (255, 255, 255), (60, 60, 70)).save(os.path.join(HERE, 'morning_title.png'))
label('בערב', 170, (255, 214, 120), (80, 10, 110)).save(os.path.join(HERE, 'evening_title.png'))
# #3 gallery screen
thumbs = []
for c in sys.argv[1:]:
    tmp = '/tmp/_g.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.3', '-i', c, '-frames:v', '1', tmp], check=True)
    thumbs.append(Image.open(tmp).convert('RGB'))
g = Image.new('RGB', (W, H), (12, 12, 14)); d = ImageDraw.Draw(g)
d.text((W - 60, 150), 'בזמן האחרון בגלריה שלי', font=f(70), fill=(255, 255, 255), anchor='ra', direction='rtl')
d.text((W - 60, 250), 'הקרקס · ' + os.environ.get('TREND_CITY', 'נס ציונה'), font=f(40), fill=(150, 150, 160), anchor='ra', direction='rtl')
cell = (W - 2 * 6) // 3; top = 340
for i in range(12):
    r, c = divmod(i, 3); x = W - (c + 1) * cell - c * 6; y = top + r * (cell + 6)
    if i < len(thumbs):
        t = thumbs[i]; s = min(t.width, t.height)
        t = t.crop(((t.width - s) // 2, (t.height - s) // 2, (t.width + s) // 2, (t.height + s) // 2)).resize((cell, cell))
        g.paste(t, (x, y)); d.text((x + cell - 14, y + cell - 14), '0:0%d' % (1 + i % 3), font=f(28), fill=(255, 255, 255), anchor='rb')
    else:
        d.rectangle([x, y, x + cell, y + cell], fill=(38, 38, 44))
g.save(os.environ.get('GALLERY_OUT') or os.path.join(HERE, 'gallery_screen.png'))
print('ok', len(thumbs), 'thumbs')
