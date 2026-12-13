const {chromium}=require('playwright');(async()=>{const [f,W,H,dir]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:+W,height:+H}});
await p.goto('file://'+__dirname+'/'+f);await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>document.getAnimations().forEach(a=>a.pause()));
require('fs').mkdirSync(__dirname+'/'+dir,{recursive:true});for(let i=0;i<113;i++){await p.evaluate(t=>document.getAnimations().forEach(a=>a.currentTime=t),i*40);await p.screenshot({path:`${__dirname}/${dir}/f${String(i).padStart(4,'0')}.png`});}await b.close()})()
