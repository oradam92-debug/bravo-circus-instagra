"""Text layer for the three new concepts (1080x1920 CSS px, rendered at 2x). usage: python3 make_text.py SCRATCH"""
import sys
S = sys.argv[1]; LG = 'file:///home/user/bravo-circus-instagra/studio/pesach-2027/posters/main/logo3d/'
KUP = f'file://{S}/up/kupat_orig.png'
HEAD = '''<!doctype html><html lang="he"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+Hebrew:wght@700;900&family=Noto+Serif:wght@800&display=swap">
<style>body{margin:0}.p{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:'Noto Serif Hebrew',serif;color:#fff}
.a{position:absolute}.c{left:0;right:0;text-align:center}.g{color:#f1cb6a}.sh{text-shadow:0 3px 12px rgba(10,6,30,.85),0 1px 2px rgba(0,0,0,.6)}
.num{font-family:'Noto Serif',serif;font-weight:800;font-size:.9em}</style></head><body><div class="p" dir="rtl">'''
def top(y_logo, y_title, slogan, y_slogan, lw=480, tw=760):
    return f'''<img class="a" src="file:///home/user/bravo-circus-instagra/studio/pesach-2027/posters/concepts/logo-gold-tight.png" style="left:{540-lw/2}px;top:{y_logo}px;width:{lw}px;filter:drop-shadow(0 6px 14px rgba(0,0,0,.6))">
<img class="a" src="{LG}title-kirkas-hachalomot.png" style="left:{540-tw/2}px;top:{y_title}px;width:{tw}px;filter:drop-shadow(0 6px 14px rgba(0,0,0,.65))">
<div class="a c sh" style="top:{y_slogan}px;font-weight:700;font-size:46px">{slogan}</div>'''
def info(x, y, w, align='center'):
    return f'''<div class="a sh" style="left:{x}px;top:{y}px;width:{w}px;text-align:{align}">
<div class="g" style="font-weight:900;font-size:66px;line-height:1.05">פסח <span class="num">2027</span></div>
<div style="font-weight:700;font-size:34px;margin:2px 0 16px">בכל רחבי הארץ</div>
<img src="{LG}title-mofa-international.png" style="width:{min(w,470)}px;filter:drop-shadow(0 3px 8px rgba(0,0,0,.7))">
<div class="g" style="font-weight:700;font-size:32px;margin:2px 0 18px">לכל המשפחה</div>
<img src="{KUP}" style="width:190px;height:68px;object-fit:contain;border-radius:10px;box-shadow:0 0 0 2px #e3b54a,0 8px 18px rgba(0,0,0,.45)"></div>'''
def art(n): return f'<img class="a" src="file://{S}/new/{n}_art.png" style="left:0;top:0;width:1080px;height:1920px">'
def grad(y0, y1, a0, a1, col='12,10,40'):
    return f'<div class="a" style="left:0;right:0;top:{y0}px;height:{y1-y0}px;background:linear-gradient(rgba({col},{a0}),rgba({col},{a1}))"></div>'
pages = {
 'c1': art('c1') + grad(0, 560, .55, 0) + top(50, 330, 'תרימו את הראש. החופש מתחיל למעלה.', 500)
       + grad(1500, 1920, 0, .55, '40,16,30') + info(470, 1470, 560),
 'c2': art('c2') + grad(0, 520, .7, 0) + top(36, 262, '', 0, lw=420, tw=700)
       + grad(1560, 1920, 0, .6) + info(40, 1500, 330) .replace('font-size:66px', 'font-size:54px')
       + f'<div class="a sh" style="right:40px;top:1700px;width:330px;text-align:center;font-weight:700;font-size:44px;line-height:1.3">מה מחכה<br><span class="g">מאחורי השער?</span></div>',
 'c4': art('c4') + top(50, 320, 'כל הקרקס – בכף היד שלה', 490)
       + grad(1480, 1920, 0, .85) + info(0, 1500, 1080),
}
for k, v in pages.items():
    open(f'{S}/new/{k}.html', 'w').write(HEAD + v + '</div></body></html>')
open(f'{S}/new/render.js', 'w').write('''const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for (const n of ['c1','c2','c4']){const pg=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});
await pg.goto('file://%s/new/'+n+'.html');await pg.waitForTimeout(2500);await pg.screenshot({path:'%s/new/'+n+'.png'});}
await b.close();})();''' % (S, S))
