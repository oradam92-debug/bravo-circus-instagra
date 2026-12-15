"""Text layer for concept 2 round 2 (no slogan). usage: python3 c2_text.py SCRATCH"""
import sys
S = sys.argv[1]; C = 'file:///home/user/bravo-circus-instagra/studio/pesach-2027/posters/concepts/'
LG = 'file:///home/user/bravo-circus-instagra/studio/pesach-2027/posters/main/logo3d/'
html = f'''<!doctype html><html lang="he"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+Hebrew:wght@700;900&family=Noto+Serif:wght@800;900&display=swap">
<style>body{{margin:0}}.p{{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:'Noto Serif Hebrew',serif;color:#fff}}
.a{{position:absolute}}.c{{left:0;right:0;text-align:center}}
.sh{{text-shadow:0 0 18px rgba(12,8,36,.95),0 3px 10px rgba(12,8,36,.9),0 1px 2px rgba(0,0,0,.7)}}
.gold{{background:linear-gradient(#fff3c8 0%,#f0cd78 28%,#c4923a 50%,#7a501a 54%,#d6a850 72%,#fce6a0 90%);-webkit-background-clip:text;background-clip:text;color:transparent;
 filter:drop-shadow(0 2px 0 #5a3610) drop-shadow(0 6px 10px rgba(10,6,30,.8))}}</style></head><body><div class="p" dir="rtl">
<img class="a" src="file://{S}/new/c2r2_art.png" style="left:0;top:0;width:1080px;height:1920px">
<div class="a" style="left:0;right:0;top:0;height:470px;background:linear-gradient(rgba(10,8,34,.7),rgba(10,8,34,0))"></div>
<img class="a" src="{C}logo-gold-nomatzig.png" style="left:290px;top:42px;width:500px;filter:drop-shadow(0 6px 14px rgba(0,0,0,.65))">
<div class="a c sh" style="top:142px;font-weight:700;font-size:40px;color:#f1cb6a;letter-spacing:.08em">מציג</div>
<img class="a" src="{LG}title-kirkas-hachalomot.png" style="left:180px;top:206px;width:720px;filter:drop-shadow(0 6px 14px rgba(0,0,0,.7))">
<div class="a" style="left:0;right:0;top:1530px;height:390px;background:linear-gradient(rgba(14,8,30,0),rgba(14,8,30,.55) 45%,rgba(14,8,30,.75))"></div>
<div class="a" style="left:24px;top:1500px;width:400px;text-align:center">
 <img src="{LG}title-pesach-2027.png" style="width:330px;filter:drop-shadow(0 6px 10px rgba(10,6,30,.85))">
 <div class="sh" style="font-weight:900;font-size:36px;margin-top:8px">בכל רחבי הארץ</div></div>
<div class="a" style="right:24px;top:1512px;width:400px;text-align:center">
 <img src="{LG}title-mofa-international.png" style="width:390px;filter:drop-shadow(0 6px 10px rgba(10,6,30,.85))">
 <div class="sh" style="font-weight:900;font-size:36px;margin-top:8px">לכל המשפחה</div></div>
<div class="a c" style="top:1810px"><img src="file://{S}/up/kupat_orig.png" style="width:200px;height:72px;object-fit:contain;border-radius:10px;box-shadow:0 0 0 2px #e3b54a,0 8px 18px rgba(0,0,0,.5)"></div>
</div></body></html>'''
open(f'{S}/new/c2r2.html', 'w').write(html)
open(f'{S}/new/render_c2r2.js', 'w').write("""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const pg=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});await pg.goto('file://%s/new/c2r2.html');
await pg.waitForTimeout(2500);await pg.screenshot({path:'%s/new/c2r2.png'});await b.close();})();""" % (S, S))
