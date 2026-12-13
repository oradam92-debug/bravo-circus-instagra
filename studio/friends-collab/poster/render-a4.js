const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+__dirname+'/poster-a4.html');await p.waitForTimeout(1000);
await p.pdf({path:__dirname+'/out/friends-circus-poster-A4-bleed3mm.pdf',preferCSSPageSize:true,printBackground:true});
await b.close()})()
