const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1145,height:1610},deviceScaleFactor:1});
await p.goto('file://'+__dirname+'/poster.html');await p.waitForTimeout(1000);
await p.screenshot({path:__dirname+'/preview.png'});
await p.pdf({path:__dirname+'/out/friends-circus-poster-A3-bleed3mm.pdf',width:'303mm',height:'426mm',printBackground:true,preferCSSPageSize:true});
await b.close()})()
