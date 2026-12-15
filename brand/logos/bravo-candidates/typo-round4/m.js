const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:3000,height:800}});
await p.goto('file://'+process.cwd()+'/mask.html');
const fonts=[['frl',900,'0.01em'],['bona',700,'0.02em'],['nsh',900,'0.01em'],['bel',400,'0.04em']];
for(const [f,w,ls] of fonts){for(const [word,k] of [['קרקס','g'],['בראבו','r']]){
await p.evaluate(([f,w,ls,word])=>{const t=document.getElementById('t');t.style.fontFamily=f;t.style.fontWeight=w;t.style.letterSpacing=ls;t.textContent=word},[f,w,ls,word]);
await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
await (await p.$('#t')).screenshot({path:`m_${f}_${k}.png`,omitBackground:true});}}
await b.close()})()
