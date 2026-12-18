const {chromium}=require('playwright');const cfg=require('/tmp/claude-0/pp/jobs.json');
(async()=>{const b=await chromium.launch();for(const j of cfg){const p=await b.newPage({viewport:{width:j.W,height:j.H},deviceScaleFactor:j.s});
await p.goto('file:///tmp/claude-0/pp/_'+j.n+'.html');await p.waitForTimeout(2000);await p.screenshot({path:'/tmp/claude-0/pp/out_'+j.n+'.png'});console.log(j.n)}await b.close()})();
