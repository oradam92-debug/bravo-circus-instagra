"""Text clean-up (owner: 'something in the text doesn't look good').
usage: python3 text_fix_v27.py art_in.jpg art_out.jpg preview_in.html preview_out.html
art: remove the baked tiny 'מציג' (re-set in HTML, bigger) and the horizontal seam above the ribbon.
html: bigger ribbon + 'קרקס החלומות', readable 'מציג', bolder white secondary lines, warm glow behind the bottom block.
"""
import sys, re, numpy as np, cv2
from PIL import Image
A = np.array(Image.open(sys.argv[1]).convert('RGB'))
H, W = A.shape[:2]
m = np.zeros((H, W), np.uint8); m[418:466, 685:792] = 255
A = cv2.inpaint(A, m, 12, cv2.INPAINT_TELEA)
F = A.astype(np.float32); band = np.zeros((H, 1, 1), np.float32)
band[488:556] = np.hanning(68)[:, None, None]
F = F*(1-band) + cv2.blur(F, (1, 61))*band
Image.fromarray(np.clip(F, 0, 255).astype(np.uint8)).save(sys.argv[2], quality=95)
h = open(sys.argv[3]).read().replace(sys.argv[1].split('/')[-1], sys.argv[2].split('/')[-1])
# ribbon 20% bigger, centred
h = h.replace('viewBox="0 0 680 220" width="600" height="194" style="position: absolute; left: 240px; top: 358px"',
              'viewBox="0 0 680 220" width="720" height="233" style="position: absolute; left: 180px; top: 352px"')
h = h.replace('left: 190px; top: 350px; width: 700px; height: 206px', 'left: 140px; top: 346px; width: 800px; height: 246px')
h = h.replace('<div style="position: absolute; left: 240px; width: 600px; top: 388px;', '<div style="position: absolute; left: 180px; width: 720px; top: 396px;')
h = h.replace('style="width: 349px; height: 66px;', 'style="width: 440px; height: 83px;')
h = h.replace('font-weight: 700; font-size: 34px; line-height: 1.15; color: #f1cb6a; text-shadow: 0 2px 6px rgba(0,0,0,0.6)">שחלום',
              'font-weight: 700; font-size: 38px; line-height: 1.15; color: #f6dc8c; text-shadow: 0 2px 6px rgba(0,0,0,0.6)">שחלום')
# readable 'מציג'
add = ('<p style="position: absolute; left: 0; right: 0; top: 296px; margin: 0; text-align: center; font-family: \'Noto Serif Hebrew\', serif; '
       'font-weight: 900; font-size: 46px; line-height: 1; letter-spacing: .04em; color: #f1cb6a; text-shadow: 0 3px 10px rgba(10,6,30,.9)">מציג</p>\n')
# warm glow behind the bottom block
glow = ('<div style="position: absolute; left: 90px; top: 1400px; width: 900px; height: 520px; '
        'background: radial-gradient(closest-side, rgba(255,190,110,.22), rgba(255,190,110,0)); pointer-events: none"></div>\n')
h = h.replace('<svg aria-hidden="true" viewBox="0 0 680 220"', glow + add + '<svg aria-hidden="true" viewBox="0 0 680 220"', 1)
# bolder, clearer secondary lines
h = h.replace('font-weight: 700; font-size: 34px; line-height: 1.15; color: #4a2408">בכל רחבי הארץ',
              'font-weight: 900; font-size: 36px; line-height: 1.15; color: #4a2408">בכל רחבי הארץ')
h = h.replace('font-weight: 700; font-size: 34px; line-height: 1.2; color: #f1cb6a; text-shadow: 0 2px 8px rgba(20,8,40,0.7)">לכל המשפחה',
              'font-weight: 900; font-size: 38px; line-height: 1.2; color: #ffffff; text-shadow: 0 2px 10px rgba(20,8,40,0.9)">לכל המשפחה')
open(sys.argv[4], 'w').write(h); print('ok')
