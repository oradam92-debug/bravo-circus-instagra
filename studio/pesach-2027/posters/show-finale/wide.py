import json
WIDE='file:///tmp/claude-0/kupa/wide.jpg'
BRAVO='file:///tmp/claude-0/pp/bravo_logo.png'; LOGO='file:///tmp/claude-0/pp/logo2.png'
KUPAT='/home/user/bravo-circus-instagra/brand/logos/kupat-tlv-white.png'
F=[('01','show-image-full',2484,945,1,0,105,105),
   ('02','show-image-no-text',2484,945,0,0,0,0),
   ('03','content-desktop',2048,1152,1,0,60,60),
   ('06','content-desktop-mobile',2600,1463,1,0,90,50),
   ('20','haver',730,410,0,0,0,0),
   ('22','leumi-bonus',800,400,1,1,24,24)]
jobs=[]
for i,n,W,H,txt,kup,sx,sy in F:
    ih=H*1.08; iw=ih*5504/3072; top=-0.05*H
    if not txt:
        # image only: cover canvas, keep group in frame
        iw=max(W,H*5504/3072*1.02); ih=iw*3072/5504; top=(H-ih)*0.55; left=W-iw
    else: left=W-iw
    fade='' if left>=0 or not txt else ''
    mask=f"-webkit-mask-image:linear-gradient(to right,transparent 0,#000 {min(iw*0.18,400)}px);" if (txt and left>0) else ''
    body=''
    if txt:
        gs=W-0.5*iw  # group start x on canvas
        tw=max(gs-sx-W*0.02,W*0.3)
        L=min(tw*0.92,(H-2*sy)*0.98/(1.0+ (0.12 if kup else 0)))
        cx=sx+tw/2
        k=f'<img src="{KUPAT}" style="height:{L*0.1}px;margin-top:{L*0.03}px">' if kup else ''
        body=f'''<div style="position:absolute;left:{cx-L/2}px;width:{L}px;top:50%;transform:translateY(-50%);text-align:center">
<img src="{BRAVO}" style="width:{L*0.74}px"><div class="pr" style="font-size:{L*0.034}px">מציג</div>
<img src="{LOGO}" style="width:{L}px;display:block"><div class="gold d" style="font-size:{L*0.15}px;margin-top:{L*0.01}px">פסח 2027</div>
<div class="ln" style="font-size:{L*0.075}px;margin-top:{L*0.015}px">בכל רחבי הארץ</div>{k}</div>'''
    shade=f'<div style="position:absolute;inset:0;background:linear-gradient(to right,rgba(7,4,12,.75) 0%,rgba(7,4,12,.35) {max(0,(W-0.5*iw)/W*100-8):.0f}%,rgba(7,4,12,0) {min(100,(W-0.5*iw)/W*100+2):.0f}%)"></div>' if txt else ''
    h=f'''<!DOCTYPE html><html dir="rtl"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Frank+Ruhl+Libre:wght@700;900&display=swap" rel="stylesheet">
<style>*{{margin:0;padding:0;box-sizing:border-box}}body{{width:{W}px;height:{H}px;overflow:hidden;background:#07040c}}
.p{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:radial-gradient(ellipse at 30% 40%,#1a0c2a 0%,#07040c 70%)}}
img{{filter:drop-shadow(0 4px 14px rgba(0,0,0,.85))}}
.pr{{font-family:'Frank Ruhl Libre';font-weight:700;color:#f3e3bd;letter-spacing:.2em}}
.gold{{background:linear-gradient(180deg,#fff6d8 0%,#ffd97a 30%,#e0a63a 55%,#fff0b8 72%,#c8892a 100%);-webkit-background-clip:text;background-clip:text;color:transparent}}
.d{{font-family:'Frank Ruhl Libre';font-weight:900;line-height:1;filter:drop-shadow(0 2px 0 #6a3c08) drop-shadow(0 6px 14px rgba(0,0,0,.9))}}
.ln{{font-family:'Frank Ruhl Libre';font-weight:900;color:#fff;text-shadow:0 3px 10px rgba(0,0,0,.95)}}
</style></head><body><div class="p"><img src="{WIDE}" style="position:absolute;left:{left}px;top:{top}px;width:{iw}px;height:{ih}px;filter:none;{mask}">{shade}{body}</div></body></html>'''
    fn=f'{i}_{n}'; open(f'/tmp/claude-0/kupa/{fn}.html','w').write(h); jobs.append(dict(n=fn,W=W,H=H))
json.dump(jobs,open('/tmp/claude-0/kupa/jobs.json','w'))
