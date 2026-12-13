const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1080}});
await p.goto('file://'+__dirname+'/endcard-sq.html');await p.evaluate(()=>document.fonts.ready);
await p.evaluate(()=>document.getAnimations().forEach(a=>a.pause()));
const N=+process.argv[2]||135;require('fs').mkdirSync(__dirname+'/frames-sq',{recursive:true});
for(let i=0;i<N;i++){await p.evaluate(t=>document.getAnimations().forEach(a=>a.currentTime=t),i*1000/30);
await p.screenshot({path:__dirname+`/frames-sq/f${String(i).padStart(4,'0')}.png`});}
await b.close()})()
