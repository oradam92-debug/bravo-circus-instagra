import json
WIDE='file:///tmp/claude-0/kupa/wide.jpg'; SQ='file:///tmp/claude-0/kupa/square.jpg'
BRAVO='file:///tmp/claude-0/pp/bravo_logo.png'; LOGO='file:///tmp/claude-0/pp/logo2.png'
KUPAT='/home/user/bravo-circus-instagra/brand/logos/kupat-tlv-white.png'
CSS='''*{margin:0;padding:0;box-sizing:border-box}img{filter:drop-shadow(0 4px 14px rgba(0,0,0,.85))}
.pr{font-family:'Frank Ruhl Libre';font-weight:700;color:#f3e3bd;letter-spacing:.2em}
.gold{background:linear-gradient(180deg,#fff6d8 0%,#ffd97a 30%,#e0a63a 55%,#fff0b8 72%,#c8892a 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.d{font-family:'Frank Ruhl Libre';font-weight:900;line-height:1;filter:drop-shadow(0 2px 0 #6a3c08) drop-shadow(0 6px 14px rgba(0,0,0,.9))}
.ln{font-family:'Frank Ruhl Libre';font-weight:900;color:#fff;text-shadow:0 3px 10px rgba(0,0,0,.95)}'''
def page(W,H,inner):
    return f'''<!DOCTYPE html><html dir="rtl"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Frank+Ruhl+Libre:wght@700;900&display=swap" rel="stylesheet"><style>{CSS} body{{width:{W}px;height:{H}px;overflow:hidden;background:#07040c}}</style></head><body><div style="position:relative;width:{W}px;height:{H}px;overflow:hidden;background:radial-gradient(ellipse at 30% 40%,#1a0c2a 0%,#07040c 70%)">{inner}</div></body></html>'''
def wide(W,H,sx,sy,date,loc,kup,crop=0.95):
    ih=H*1.06; iw=ih*5504/3072; top=-0.04*H; left=W-crop*iw
    gs=left+0.5*iw; tw=gs-sx-W*0.015; L=min(tw*0.94,(H-2*sy)*0.97/(0.86+(0.17 if date else 0)+(0.09 if loc else 0)+(0.13 if kup else 0)))
    cx=sx+tw/2
    t=f'<img src="{BRAVO}" style="width:{L*0.74}px"><div class="pr" style="font-size:{L*0.034}px">מציג</div><img src="{LOGO}" style="width:{L}px;display:block">'
    if date: t+=f'<div class="gold d" style="font-size:{L*0.15}px;margin-top:{L*0.01}px">פסח 2027</div>'
    if loc: t+=f'<div class="ln" style="font-size:{L*0.075}px;margin-top:{L*0.015}px">בכל רחבי הארץ</div>'
    if kup: t+=f'<img src="{KUPAT}" style="height:{L*0.1}px;margin-top:{L*0.03}px">'
    mask=f'-webkit-mask-image:linear-gradient(to right,transparent 0,#000 {min(iw*0.15,350)}px);' if left>0 else ''
    p=max(0,gs/W*100)
    return f'''<img src="{WIDE}" style="position:absolute;left:{left}px;top:{top}px;width:{iw}px;height:{ih}px;filter:none;{mask}">
<div style="position:absolute;inset:0;background:linear-gradient(to right,rgba(7,4,12,.8) 0%,rgba(7,4,12,.45) {max(0,p-10):.0f}%,rgba(7,4,12,0) {p+1:.0f}%)"></div>
<div style="position:absolute;left:{cx-L/2}px;width:{L}px;top:50%;transform:translateY(-50%);text-align:center">{t}</div>'''
def square(W,H,sx,sy,kup,txt=True):
    s=min(W,H); iw=W; ih=W; top=H-ih if H<W else (H-ih)/2
    inner=f'<img src="{SQ}" style="position:absolute;left:0;top:{top}px;width:{iw}px;height:{ih}px;filter:none">'
    if not txt: return inner
    L=W*0.44
    inner+=f'''<div style="position:absolute;inset:0;background:linear-gradient(to bottom,rgba(7,4,12,.75) 0%,rgba(7,4,12,.3) 26%,rgba(7,4,12,0) 34%),linear-gradient(to top,rgba(7,4,12,.85) 0%,rgba(7,4,12,0) 18%)"></div>
<div style="position:absolute;left:0;right:0;top:{sy}px;text-align:center"><img src="{BRAVO}" style="width:{L*0.66}px"><img src="{LOGO}" style="width:{L}px;display:block;margin:{L*0.01}px auto 0"></div>
<div style="position:absolute;right:{sx}px;bottom:{sy}px;text-align:center"><div class="gold d" style="font-size:{s*0.085}px">פסח 2027</div><div class="ln" style="font-size:{s*0.04}px;margin-top:{s*0.006}px">בכל רחבי הארץ</div></div>'''
    if kup: inner+=f'<img src="{KUPAT}" style="position:absolute;left:{sx}px;bottom:{sy}px;height:{s*0.075}px">'
    return inner
def crop_wide_only(W,H):
    ch=3072*0.66; cw=ch*W/H; x0=5504-cw; y0=3072*0.32; sc=W/cw
    return f'<img src="{WIDE}" style="position:absolute;left:{-x0*sc}px;top:{-y0*sc}px;width:{5504*sc}px;height:{3072*sc}px;filter:none">'
F=[('01','show-image-full',2484,945,lambda W,H:wide(W,H,105,105,1,1,0,0.97)),
   ('02','show-image-no-text',2484,945,lambda W,H:wide(W,H,105,105,0,0,0,0.97)),
   ('03','content-desktop',2048,1152,lambda W,H:wide(W,H,60,60,1,1,0)),
   ('04','content-mobile',1500,1500,lambda W,H:square(W,H,50,50,0)),
   ('06','content-desktop-mobile',2600,1463,lambda W,H:wide(W,H,90,50,1,1,0)),
   ('10','facebook-post',1200,1200,lambda W,H:square(W,H,40,40,1)),
   ('11','poalim-wonder',375,352,lambda W,H:square(W,H,12,10,1)),
   ('12','amex-1',386,283,lambda W,H:wide(W,H,10,10,1,0,1)),
   ('13','amex-2',318,240,lambda W,H:wide(W,H,8,8,1,0,1)),
   ('14','hanosea-1',520,488,lambda W,H:square(W,H,16,14,1)),
   ('15','hanosea-2',426,416,lambda W,H:square(W,H,14,12,1)),
   ('16','isracard',804,616,lambda W,H:wide(W,H,24,24,1,1,1)),
   ('17','max',640,476,lambda W,H:wide(W,H,20,20,1,1,1)),
   ('18','cal',573,492,lambda W,H:square(W,H,16,14,1)),
   ('19','histadrut-morim',500,500,lambda W,H:square(W,H,0,0,0,False)),
   ('20','haver',730,410,lambda W,H:crop_wide_only(W,H)),
   ('21','dolce-vita',600,504,lambda W,H:square(W,H,16,14,1)),
   ('22','leumi-bonus',800,400,lambda W,H:wide(W,H,24,24,1,1,1)),
   ('23','visa',573,492,lambda W,H:square(W,H,16,14,1))]
jobs=[]
for i,n,W,H,fn in F:
    nm=f'{i}_{n}'; open(f'/tmp/claude-0/kupa/{nm}.html','w').write(page(W,H,fn(W,H))); jobs.append(dict(n=nm,W=W,H=H))
json.dump(jobs,open('/tmp/claude-0/kupa/jobs.json','w'))

def tallsq(W,H,sy):
    top=H-W; avail=top+0.27*W-sy; L=min(W*0.78,avail/0.92)
    return f'''<img src="{SQ}" style="position:absolute;left:0;top:{top}px;width:{W}px;height:{W}px;filter:none;-webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 {W*0.12}px)">
<div style="position:absolute;inset:0;background:linear-gradient(to bottom,rgba(7,4,12,.6) 0%,rgba(7,4,12,.2) {(top+0.25*W)/H*100:.0f}%,rgba(7,4,12,0) {(top+0.3*W)/H*100:.0f}%)"></div>
<div style="position:absolute;left:0;right:0;top:{sy}px;text-align:center"><img src="{BRAVO}" style="width:{L*0.7}px"><div class="pr" style="font-size:{L*0.03}px">מציג</div><img src="{LOGO}" style="width:{L}px;display:block;margin:0 auto"><div class="gold d" style="font-size:{L*0.14}px">פסח 2027</div><div class="ln" style="font-size:{L*0.07}px;margin-top:{L*0.01}px">בכל רחבי הארץ</div></div>'''
jobs=[]
for i,n,W,H,sy in [('05','slider',720,960,30),('08','newsletter',600,827,55)]:
    nm=f'{i}_{n}'; open(f'/tmp/claude-0/kupa/{nm}.html','w').write(page(W,H,tallsq(W,H,sy))); jobs.append(dict(n=nm,W=W,H=H))
json.dump(jobs,open('/tmp/claude-0/kupa/jobs.json','w'))
