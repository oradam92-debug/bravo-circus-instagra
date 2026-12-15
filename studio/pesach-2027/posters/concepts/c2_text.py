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
<div class="a" style="left:0;right:0;top:0;height:600px;background:linear-gradient(rgba(10,8,34,.55),rgba(10,8,34,0))"></div>
<img class="a" src="file://{S}/up/emblem.png" style="left:427px;top:69px;width:225px">
<img class="a" src="{LG}bravo-logo-3d-gold.png" style="left:247px;top:171px;width:585px">
{{HEADER}}<div class="a" style="left:0;right:0;top:1560px;height:360px;background:linear-gradient(rgba(14,8,30,0),rgba(14,8,30,.6) 40%,rgba(14,8,30,.8))"></div>
<div class="a" style="left:24px;top:1660px;width:370px;text-align:center">
 <img src="{LG}title-pesach-2027.png" style="height:50px;filter:drop-shadow(0 6px 10px rgba(10,6,30,.85))">
 <div class="sh" style="font-weight:900;font-size:34px;margin-top:6px">בכל רחבי הארץ</div></div>
<div class="a" style="right:24px;top:1660px;width:370px;text-align:center">
 <img src="{LG}title-mofa-international.png" style="height:50px;filter:drop-shadow(0 6px 10px rgba(10,6,30,.85))">
 <div class="sh" style="font-weight:900;font-size:34px;margin-top:6px">לכל המשפחה</div></div>
<div class="a c" style="top:1792px"><img src="file://{S}/up/kupat_orig.png" style="width:264px;height:95px;object-fit:contain;border-radius:12px;box-shadow:0 0 0 2px #e3b54a,0 8px 18px rgba(0,0,0,.5)"></div>
</div></body></html>'''
html = html.replace('{HEADER}', open('/home/user/bravo-circus-instagra/studio/pesach-2027/posters/concepts/header_original.html').read())
open(f'{S}/new/c2r2.html', 'w').write(html)
open(f'{S}/new/render_c2r2.js', 'w').write("""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const pg=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});await pg.goto('file://%s/new/c2r2.html');
await pg.waitForTimeout(2500);await pg.screenshot({path:'%s/new/c2r2.png'});await b.close();})();""" % (S, S))
