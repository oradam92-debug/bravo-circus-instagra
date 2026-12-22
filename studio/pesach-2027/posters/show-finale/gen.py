import json,sys
BG='file:///tmp/claude-0/cg/plate_cg.jpg'
BRAVO='file:///tmp/claude-0/pp/bravo_logo.png'; LOGO='file:///tmp/claude-0/pp/logo2.png'
KUPAT='/home/user/bravo-circus-instagra/brand/logos/kupat-tlv-white.png'
# id, name, W, H, mode, kupat, safe, bgy
F=[('04','content-mobile',1500,1500,'full',0,60,0),
   ('05','slider',720,960,'full',0,40,22),
   ('07','kupat-card',368,574,'none',0,0,30),
   ('08','newsletter',600,827,'full',0,55,20),
   ('09','instagram-story',1080,1920,'full',1,75,0),
   ('10','facebook-post',1200,1200,'full',1,40,0),
   ('11','poalim-wonder',375,352,'banner',1,14,0),
   ('12','amex-1',386,283,'banner',1,12,0),
   ('13','amex-2',318,240,'banner',1,10,0),
   ('14','hanosea-1',520,488,'banner',1,18,0),
   ('15','hanosea-2',426,416,'banner',1,16,0),
   ('16','isracard',804,616,'banner',1,24,0),
   ('17','max',640,476,'banner',1,20,0),
   ('18','cal',573,492,'banner',1,18,0),
   ('19','histadrut-morim',500,500,'none',0,0,22),
   ('21','dolce-vita',600,504,'banner',1,18,0),
   ('23','visa',573,492,'banner',1,18,0)]
jobs=[]
for i,n,W,H,mode,kup,safe,bgy in F:
    s=min(W,H)
    if mode=='none': body=''
    elif mode=='full':
        body=f'''<div class="top" style="top:{safe}px"><img src="{BRAVO}" style="width:{s*(0.52 if H/W>1.2 else 0.34)}px"><div class="pr" style="font-size:{s*0.024}px">מציג</div>
<img src="{LOGO}" style="width:{s*(0.62 if H/W>1.2 else 0.44)}px;display:block;margin:0 auto"><div class="gold d" style="font-size:{s*(0.095 if H/W>1.2 else 0.07)}px">פסח 2027</div></div>
<div class="bot" style="bottom:{safe}px"><div class="ln" style="font-size:{s*0.055}px">בכל רחבי הארץ</div>{f'<img src="{KUPAT}" style="height:{s*0.065}px;margin-top:{s*0.012}px">' if kup else ''}</div>'''
    else:
        body=f'''<div class="top" style="top:{safe}px"><img src="{BRAVO}" style="width:{s*0.3}px"><img src="{LOGO}" style="width:{W*0.4}px;display:block;margin:{s*0.008}px auto 0"><div class="gold d" style="font-size:{s*0.075}px;margin-top:{s*0.005}px">פסח 2027</div></div>
<img src="{KUPAT}" style="position:absolute;left:{safe}px;bottom:{safe}px;height:{s*0.08}px;filter:drop-shadow(0 3px 8px rgba(0,0,0,.9))">'''
    shade='' if mode=='none' else 'linear-gradient(to bottom,rgba(6,3,12,.85) 0%,rgba(6,3,12,.25) 38%,rgba(6,3,12,0) 50%),linear-gradient(to top,rgba(6,3,12,.92) 0%,rgba(6,3,12,0) 30%)'
    h=f'''<!DOCTYPE html><html dir="rtl"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Frank+Ruhl+Libre:wght@700;900&display=swap" rel="stylesheet">
<style>*{{margin:0;padding:0;box-sizing:border-box}}body{{width:{W}px;height:{H}px;overflow:hidden;background:#07040c}}
.p{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:url({BG}) center {bgy}%/cover}}
.sh{{position:absolute;inset:0;background:{shade or 'none'}}}
.top,.bot{{position:absolute;left:0;right:0;text-align:center}} .top img,.bot img{{filter:drop-shadow(0 4px 12px rgba(0,0,0,.8))}}
.pr{{font-family:'Frank Ruhl Libre';font-weight:700;color:#f3e3bd;letter-spacing:.2em}}
.gold{{background:linear-gradient(180deg,#fff6d8 0%,#ffd97a 30%,#e0a63a 55%,#fff0b8 72%,#c8892a 100%);-webkit-background-clip:text;background-clip:text;color:transparent}}
.d{{font-family:'Frank Ruhl Libre';font-weight:900;line-height:1;filter:drop-shadow(0 2px 0 #6a3c08) drop-shadow(0 6px 14px rgba(0,0,0,.9))}}
.ln{{font-family:'Frank Ruhl Libre';font-weight:900;color:#fff;text-shadow:0 3px 10px rgba(0,0,0,.95)}}
</style></head><body><div class="p"><div class="sh"></div>{body}</div></body></html>'''
    fn=f'{i}_{n}'; open(f'/tmp/claude-0/kupa/{fn}.html','w').write(h)
    jobs.append(dict(n=fn,W=W,H=H))
json.dump(jobs,open('/tmp/claude-0/kupa/jobs.json','w'))
