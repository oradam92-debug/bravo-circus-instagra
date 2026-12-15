/* <wipark-scroll> – the WIPARK scroll site as one web component.
   Works as a Wix Studio Custom Element (Server URL) and as a plain page.
   Assets load from ASSET_BASE: by default the folder this file was loaded from;
   override with <wipark-scroll base="https://.../">.
   Inquiries go to WhatsApp and, through FormSubmit, to LEAD_EMAIL. */
(function () {
'use strict';
if (customElements.get('wipark-scroll')) return;

const LEAD_EMAIL = 'bravo@bravo-group.co.il';
const W3F_KEY = '98db2cf3-f572-4fec-94e0-1de9d41a7d80'; /* Web3Forms public access key, mail goes to LEAD_EMAIL */
const PHONE_INTL = '972502668089';
const SCRIPT_BASE = (document.currentScript && document.currentScript.src) ? new URL('.', document.currentScript.src).href : '';
const WA_TEXT = 'היי, הגעתי מהאתר ואשמח להצעה ותוכנית העמדה. אני מ־___ (רשות), ואנחנו מתכננים אירוע ל־___ (חג/תאריך).';

/* fonts must be declared on the document, not inside the shadow root */
function injectFonts(A) {
  if (document.getElementById('wipark-fonts')) return;
  const HEB = 'U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F';
  const f = (fam, w, file, heb) => `@font-face{font-family:${fam};font-weight:${w};font-display:swap;src:url(${A}assets/fonts/${file}) format('woff2')${heb ? ';unicode-range:' + HEB : ''}}`;
  const css = [
    f('WP Heebo', 400, 'heebo-hebrew-400-normal.woff2', 1), f('WP Heebo', 400, 'heebo-latin-400-normal.woff2'),
    f('WP Heebo', 700, 'heebo-hebrew-700-normal.woff2', 1), f('WP Heebo', 700, 'heebo-latin-700-normal.woff2'),
    f('WP Heebo', 800, 'heebo-hebrew-800-normal.woff2', 1), f('WP Heebo', 800, 'heebo-latin-800-normal.woff2'),
    f('WP Karantina', 700, 'karantina-hebrew-700-normal.woff2', 1), f('WP Karantina', 700, 'karantina-latin-700-normal.woff2')
  ].join('\n');
  const s = document.createElement('style'); s.id = 'wipark-fonts'; s.textContent = css; document.head.appendChild(s);
}

const CSS = `
:host{display:block;position:relative;direction:rtl;text-align:right;--navy:#101A44;--navy-2:#0A1030;--deep:#070B22;--red:#DE0E2C;--red-2:#C40E28;--coral:#F5576B;--blue:#1C5EA2;--yel:#FFD21F;--ice:#EEF2F9;--ink:#F4F6FC;--soft:#C3CAE6;--mute:#4E5878;--split:50%;
  --fd:"WP Karantina","Karantina","WP Heebo",system-ui,sans-serif;--ft:"WP Heebo","Heebo",system-ui,sans-serif;
  background:var(--deep);color:var(--ink);font-family:var(--ft);font-size:16px;line-height:1.55;-webkit-font-smoothing:antialiased;overflow-x:clip}
*,*::before,*::after{box-sizing:border-box}
img,video,svg{display:block;max-width:100%}
a{color:inherit}
h1,h2,h3,p,ul,ol,figure{margin:0}
.ltr{direction:ltr;unicode-bidi:isolate;white-space:nowrap}
.d{font-family:var(--fd);font-weight:700;line-height:.86;letter-spacing:0;text-wrap:balance}
.wrap{max-width:1240px;margin:0 auto;padding:0 clamp(20px,4vw,40px)}
:focus-visible{outline:3px solid var(--yel);outline-offset:3px;border-radius:6px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:54px;padding:0 28px;border-radius:999px;font:800 18px/1 var(--ft);text-decoration:none;border:0;cursor:pointer;white-space:nowrap;transition:background-color .14s ease-out,transform .12s ease-out,box-shadow .2s ease-out}
.btn:active{transform:translateY(1px)}
.btn-red{background:var(--red);color:#fff;box-shadow:0 10px 30px rgba(236,19,50,.35)}.btn-red:hover{background:var(--red-2)}
.btn-ghost{background:rgba(7,11,34,.35);color:#fff;border:2px solid rgba(255,255,255,.7);backdrop-filter:blur(6px)}.btn-ghost:hover{background:rgba(7,11,34,.6)}
.btn-wa{background:#fff;color:#0B7A3D}.btn-wa:hover{background:#EAF7EF}
#waGo{white-space:normal;text-align:center;line-height:1.3;height:auto;min-height:52px;padding:10px 18px;background:#25D366;color:#073B1E;border:0}#waGo:hover{background:#1FBE5B}
.btn-navy{background:var(--navy);color:#fff}.btn-navy:hover{background:#18245c}
.dimline{display:flex;align-items:center;gap:12px;color:var(--yel);font:700 15px/1.2 var(--ft)}
.dimline i{flex:1;min-width:40px;height:2px;background:var(--yel);position:relative}
.dimline i::before,.dimline i::after{content:"";position:absolute;top:-7px;width:2px;height:16px;background:var(--yel)}
.dimline i::before{right:0}.dimline i::after{left:0}

/* acts: pinned with sticky; if a host page breaks sticky, the script switches to .jspin */
.act{position:relative}
.stage{position:sticky;top:0;height:100vh;height:100svh;overflow:hidden}
:host(.jspin) .stage{position:absolute;top:0;left:0;right:0;will-change:transform}

/* sheets: each section slides over the one before it */
.sheet{position:relative;z-index:2;border-radius:30px 30px 0 0;margin-top:-30px;box-shadow:0 -24px 60px rgba(3,6,24,.35)}

/* bar */
.bar{position:fixed;top:0;left:0;right:0;z-index:90;display:flex;align-items:center;justify-content:space-between;padding:14px clamp(16px,3vw,34px);transition:background-color .3s ease-out,padding .3s ease-out}
.bar.solid{background:rgba(7,11,34,.9);backdrop-filter:blur(10px);padding-block:10px}
.bar .logo{height:58px;width:auto;filter:drop-shadow(0 6px 14px rgba(3,6,24,.45));transition:height .3s ease-out}
.bar.solid .logo{height:46px}
.bar .btn{min-height:46px;padding:0 22px;font-size:16px}
.nav{display:flex;align-items:center;gap:18px}
.navlink{color:#fff;font:800 16px/1 var(--ft);text-decoration:none;padding:12px 6px;border-bottom:2px solid transparent;text-shadow:0 2px 10px rgba(3,6,24,.6)}
.navlink:hover,.navlink[aria-current]{border-bottom-color:var(--yel)}
/* camps page */
.kay{min-height:100vh;background:var(--deep)}
.kay-hero{position:relative;min-height:62vh;display:flex;align-items:flex-end;overflow:hidden}
.kay-hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 60%}
.kay-hero .shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,11,34,.55),rgba(7,11,34,.15) 35%,rgba(7,11,34,.92))}
.kay-hero .wrap{position:relative;width:100%;padding-bottom:70px;padding-top:120px}
.kay-hero .kick{font:800 15px/1 var(--ft);color:var(--yel);margin-bottom:14px}
.kay-hero h1{font-size:clamp(64px,8.4vw,136px);color:#fff}
.kay-hero p{font-size:clamp(18px,1.6vw,22px);line-height:1.55;color:#EEF1FA;max-width:34em;margin-top:18px}
.kay-body{padding:60px 0 clamp(90px,13vh,130px);background:var(--red)}
.kay-body .grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);gap:56px;align-items:start}
.kay-body h2{font-size:clamp(52px,5.6vw,92px)}
.kay-body .lede{font-size:19px;line-height:1.6;color:#fff;margin:18px 0 26px;max-width:26em}
.kay-body ul{list-style:none;padding:0;margin:0 0 28px}
.kay-body li{padding:12px 0;border-top:1px solid rgba(255,255,255,.35);font-weight:700;font-size:18px}
label textarea{min-height:120px;border:2px solid #D5DBEA;border-radius:12px;padding:12px 14px;font:500 17px var(--ft);color:var(--navy);background:#fff;width:100%;resize:vertical}
label textarea:focus-visible{outline:3px solid var(--blue);outline-offset:1px}

/* 1. HERO: the camera descends into the Ohayon park */
.hero .stage{background:#6FA9DE}
.pl{position:absolute;inset:0}
.pl>img,.pl>svg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 50%}
.pl>.mv{will-change:transform}
.p-far{z-index:1}.p-haze{z-index:2}.p-title{z-index:3}.p-mid{z-index:4}.p-near{z-index:6}.p-panel{z-index:8}
.p-far .mv{transform-origin:50% 30%}
.p-mid .mv,.p-mid svg{transform-origin:50% 100%}
.p-near .mv{transform-origin:50% 100%}
.haze{position:absolute;inset:0;background:radial-gradient(120% 60% at 50% 38%,rgba(255,244,220,.55),rgba(255,244,220,0) 60%),linear-gradient(180deg,rgba(7,11,34,.6) 0%,rgba(7,11,34,.05) 30%,rgba(7,11,34,0) 42%);pointer-events:none}
.sweep{position:absolute;inset:-20% -40%;background:linear-gradient(105deg,rgba(255,255,255,0) 40%,rgba(255,250,230,.28) 50%,rgba(255,255,255,0) 60%);transform:translateX(60%);pointer-events:none}
.ht{position:absolute;inset-inline:clamp(20px,5vw,76px);top:clamp(70px,11vh,112px);color:#fff}
.ht .kick{font:800 15px/1 var(--ft);color:var(--yel);margin-bottom:14px;letter-spacing:.02em}
.ht h1{font-size:clamp(40px,min(7.4vw,12.5vh),118px);text-shadow:0 6px 30px rgba(3,6,24,.4)}
.ht h1 span{display:block}
.mdim line{stroke:var(--yel);stroke-width:3;vector-effect:non-scaling-stroke}
.mdim .tick{stroke-width:3}
.mdim text{fill:var(--yel);font:800 22px var(--ft)}
.panel{position:absolute;inset:auto 0 0 0;padding:140px clamp(20px,5vw,76px) clamp(34px,6vh,64px);background:linear-gradient(180deg,rgba(7,11,34,0),rgba(7,11,34,.8) 42%,rgba(7,11,34,.94));opacity:0;visibility:hidden}
.panel p{font-size:clamp(18px,1.6vw,22px);line-height:1.55;max-width:34em;margin:0 0 26px;color:#EEF1FA}
.panel .acts{display:flex;flex-wrap:wrap;gap:12px}
@keyframes in-far{from{transform:scale(1.12);filter:blur(6px)}to{transform:none;filter:none}}
@keyframes in-mid{from{transform:translateY(7%)}to{transform:none}}
@keyframes in-near{from{transform:translateY(16%)}to{transform:none}}
@keyframes in-line{from{opacity:0;transform:translateY(40px)}to{opacity:1;transform:none}}
@keyframes sweep{from{transform:translateX(60%)}to{transform:translateX(-60%)}}
:host(.ready) .p-far{animation:in-far 1.8s cubic-bezier(.2,.7,.1,1) both}
:host(.ready) .p-mid{animation:in-mid 1.6s .1s cubic-bezier(.2,.7,.1,1) both}
:host(.ready) .p-near{animation:in-near 1.5s .15s cubic-bezier(.2,.7,.1,1) both}
:host(.ready) .ht .kick{animation:in-line .9s .5s cubic-bezier(.2,.7,.1,1) both}
:host(.ready) .ht h1 span{animation:in-line 1s cubic-bezier(.2,.7,.1,1) both}
:host(.ready) .ht h1 span:nth-child(1){animation-delay:.6s}:host(.ready) .ht h1 span:nth-child(2){animation-delay:.75s}
:host(.ready) .sweep{animation:sweep 2.6s 1s cubic-bezier(.4,0,.2,1) both}

/* 2. SCALE over the drone loop */
.scale{background:var(--navy-2);overflow:hidden;padding:clamp(110px,16vh,170px) 0 clamp(90px,13vh,140px)}
.scale video,.scale .vposter{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.scale .veil{position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,16,48,.86),rgba(10,16,48,.72) 40%,rgba(10,16,48,.95))}
.scale .wrap{position:relative}
.scale h2{font-size:clamp(66px,9vw,150px)}
.scale .intro{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:48px;align-items:end}
.scale .intro p{font-size:20px;line-height:1.65;color:var(--soft);max-width:30em}
.measures{margin-top:70px;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.m{padding:26px 24px 24px;border-radius:20px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);backdrop-filter:blur(8px)}
.m .bl{height:5px;width:46px;background:var(--red);border-radius:3px;margin-bottom:20px}
.m .v{font-family:var(--fd);font-weight:700;font-size:clamp(58px,5.6vw,92px);line-height:.9;color:#fff}
.m .k{margin-top:10px;font-size:16.5px;line-height:1.45;color:var(--soft)}

/* 3. PETAH TIKVA */
.proof .stage{background:var(--deep)}
.proof .ph{position:absolute;inset:0;will-change:clip-path}
.proof .ph img{width:100%;height:100%;object-fit:cover;will-change:transform}
.proof .side{position:absolute;z-index:3;top:0;bottom:0;inset-inline-end:0;width:min(620px,48%);display:flex;flex-direction:column;justify-content:center;padding:100px clamp(24px,4vw,60px) 48px;background:linear-gradient(270deg,rgba(7,11,34,0),rgba(7,11,34,.9) 22%,rgba(7,11,34,.97))}
.tag{align-self:flex-start;background:#fff;color:var(--navy);font:800 15px/1 var(--ft);padding:9px 14px;border-radius:6px}
.proof h2{font-size:clamp(54px,5.6vw,90px);margin:18px 0 10px}
.proof .sub{font-size:18px;color:#DCE1F0;margin:0 0 28px;line-height:1.55}
.stats{display:flex;gap:30px;flex-wrap:wrap;margin-bottom:26px}
.stats b{display:block;font-family:var(--fd);font-size:clamp(58px,5vw,80px);line-height:.9;color:var(--yel)}
.stats span{font-size:16px;color:#DCE1F0}
.press{font-weight:700;font-size:17px;color:#fff;text-underline-offset:5px}

/* 4. VENUES */
.venues{background:var(--ice);color:var(--navy);padding:clamp(100px,14vh,140px) 0 clamp(90px,13vh,130px)}
.venues h2{font-size:clamp(62px,7.4vw,118px)}
.venues .lede{font-size:19px;color:var(--mute);margin:16px 0 40px;max-width:36em;line-height:1.6}
.vgrid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));grid-auto-rows:250px;gap:14px}
.vn{position:relative;border-radius:20px;overflow:hidden;background:#cdd4e4;box-shadow:0 14px 34px rgba(16,26,68,.14)}
.vn img{width:100%;height:100%;object-fit:cover;transition:transform .6s cubic-bezier(.2,.7,.1,1)}
.vn:hover img{transform:scale(1.05)}
.vn figcaption{position:absolute;inset:auto 0 0 0;padding:64px 20px 18px;background:linear-gradient(rgba(7,11,34,0),rgba(7,11,34,.9));color:#fff;font:800 20px/1.25 var(--ft)}
.vn figcaption small{display:block;font-weight:400;font-size:15px;color:#DCE1F0;margin-top:4px}
.v1{grid-column:span 4;grid-row:span 2}.v2{grid-column:span 2;grid-row:span 2}.v3,.v4,.v5,.v6{grid-column:span 3}.v7{grid-column:span 6}
.vcta{margin-top:36px}

/* 5. RIDES */
.rides .stage{background:var(--deep)}
.rides .grid{position:absolute;inset:0;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.85fr) minmax(0,.85fr);grid-template-rows:100%;align-items:start;gap:14px;padding:100px clamp(20px,4vw,48px) 0}
.rides .txt{align-self:center;padding-bottom:20px}
.rides h2{font-size:clamp(58px,6.6vw,110px)}
.rides .txt p{font-size:19px;line-height:1.65;color:var(--soft);margin:18px 0 26px;max-width:28em}
.colr{display:flex;flex-direction:column;gap:14px;will-change:transform}
.colr img{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:18px}
.colr img.wide{aspect-ratio:4/3}
.fit{background:var(--red);border-radius:18px;padding:24px 26px;display:flex;flex-direction:column;gap:12px;max-width:30rem;box-shadow:0 18px 40px rgba(236,19,50,.25)}
.fit div{display:flex;align-items:baseline;gap:14px;border-top:1px solid rgba(255,255,255,.35);padding-top:12px}
.fit div:first-child{border-top:0;padding-top:0}
.fit b{font-family:var(--fd);font-size:50px;line-height:.9;color:#fff;min-width:3.8ch}
.fit span{font-size:17px;line-height:1.4;color:#fff}
.fit-m{display:none}

/* 6. SPLIT: the peak */
.split .stage{background:var(--deep)}
.col{position:absolute;top:0;bottom:0;overflow:hidden}
.col-plan{inset-inline-start:0;width:var(--split);background:var(--navy)}
.col-park{inset-inline-end:0;width:calc(100% - var(--split));background:var(--red)}
.divider{position:absolute;z-index:20;top:0;bottom:0;inset-inline-start:var(--split);width:0;pointer-events:none}
.divider i{position:absolute;top:0;bottom:0;inset-inline-start:-2px;width:4px;background:var(--yel)}
.plan-txt{position:absolute;inset-inline:clamp(22px,4vw,60px);bottom:clamp(26px,6vh,64px);max-width:31rem}
.park-txt{position:absolute;inset-inline:clamp(22px,4vw,60px);top:clamp(100px,14vh,140px);max-width:31rem}
.eyebrow{font:800 15px/1 var(--ft);color:var(--yel);margin:0 0 12px}
.h-mid{font-size:clamp(54px,5.6vw,100px)}
.needs{font-size:clamp(17px,1.35vw,20px);line-height:1.55;color:var(--soft);margin:14px 0 0}
.needs b{color:#fff}
.field-wrap{position:absolute;inset-inline:clamp(22px,4vw,60px);top:clamp(100px,14vh,130px);height:38%;display:flex;align-items:center;justify-content:center}
.field{width:100%;height:100%;overflow:visible}
.field .ground{fill:rgba(255,210,31,.05);stroke:var(--yel);stroke-width:.35;stroke-dasharray:1.4 .9}
.field .gridl line{stroke:rgba(255,210,31,.11);stroke-width:.12}
.field .dm{stroke:var(--yel);stroke-width:.25}
.field .dmt{fill:var(--yel);font:800 2.6px var(--ft)}
.field .ride{transition:opacity .38s cubic-bezier(.2,.7,.1,1),transform .38s cubic-bezier(.2,.7,.1,1);transform-box:fill-box;transform-origin:center}
.field .ride.off{opacity:0;transform:translateY(-6px) scale(.96)}
.field .ride rect{stroke:rgba(7,11,34,.85);stroke-width:.25}
.field .gap{stroke:#fff;stroke-width:.22;stroke-dasharray:.6 .5;opacity:.85}
.sizes{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}
.size{min-height:48px;padding:0 20px;border-radius:999px;border:2px solid rgba(255,210,31,.6);background:transparent;color:#fff;font:800 17px/1 var(--ft);cursor:pointer;transition:background-color .14s ease-out,color .14s ease-out}
.size[aria-checked="true"]{background:var(--yel);color:var(--navy);border-color:var(--yel)}
.readout{margin:14px 0 0;font-size:16px;color:var(--soft)}
.readout b{font-family:var(--fd);font-size:44px;line-height:.9;color:#fff;vertical-align:-6px;margin-inline-end:6px}
.we{list-style:none;margin:22px 0 0;padding:0}
.we li{padding:13px 0;border-top:1px solid rgba(255,255,255,.4);transition:opacity .35s ease-out,transform .35s ease-out}
.we li.off{opacity:0;transform:translateY(10px)}
.we li b{display:block;font-size:clamp(19px,1.5vw,23px)}
.we li span{display:block;font-size:16px;line-height:1.5;color:#fff;margin-top:3px}
.real{position:absolute;inset:0;z-index:15;opacity:0;pointer-events:none}
.real img{width:100%;height:100%;object-fit:cover;object-position:52% 62%;will-change:transform}
.real .shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,11,34,.45),rgba(7,11,34,0) 30%,rgba(7,11,34,0) 48%,rgba(7,11,34,.9))}
.real .rt{position:absolute;inset-inline:clamp(22px,5vw,76px);bottom:clamp(34px,8vh,84px);max-width:46rem;opacity:0}
.real .rt .d{font-size:clamp(72px,9.4vw,168px)}
.real .rt p{font-size:clamp(17px,1.5vw,21px);line-height:1.6;color:#EEF1FA;margin:16px 0 0;max-width:36em}

/* 7. PROCESS */
.process{background:var(--ice);color:var(--navy);padding:clamp(100px,14vh,140px) 0}
.process h2{font-size:clamp(62px,7.4vw,118px)}
.steps{list-style:none;margin:44px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;counter-reset:s}
.steps li{counter-increment:s;background:#fff;border-radius:20px;padding:22px 22px 26px;box-shadow:0 12px 30px rgba(16,26,68,.08)}
.steps li::before{content:counter(s);display:block;font-family:var(--fd);font-weight:700;font-size:76px;line-height:1;color:var(--red);margin:0 0 6px}
.steps b{display:block;font-size:21px;margin-bottom:6px}
.steps span{font-size:16.5px;line-height:1.55;color:var(--mute)}
.plan{margin-top:64px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:44px;align-items:center}
.plan h3{font-size:clamp(46px,4.6vw,72px)}
.plan p{font-size:18px;line-height:1.65;color:var(--mute);margin:16px 0 0}
.plan p strong{color:var(--navy)}
.plan img{width:100%;border-radius:20px;background:#fff;box-shadow:0 24px 60px rgba(16,26,68,.16)}

/* 8. VIDEO */
.video{background:var(--deep);padding:clamp(100px,14vh,140px) 0}
.video h2{font-size:clamp(58px,6.8vw,108px);margin-bottom:30px}
.vframe{position:relative;display:block;width:100%;aspect-ratio:16/9;border-radius:24px;overflow:hidden;border:0;padding:0;background:#000;cursor:pointer;box-shadow:0 30px 80px rgba(0,0,0,.45)}
.vframe img,.vframe video{width:100%;height:100%;object-fit:cover}
.vframe .play{position:absolute;inset:0;margin:auto;width:108px;height:108px;border-radius:50%;background:var(--red);display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 14px rgba(236,19,50,.25),0 10px 40px rgba(0,0,0,.4);transition:transform .15s ease-out}
.vframe:hover .play{transform:scale(1.06)}

/* 9. FORM */
.contact{background:var(--red);padding:clamp(100px,14vh,140px) 0}
.contact .grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:56px;align-items:start}
.contact h2{font-size:clamp(66px,7.6vw,124px)}
.contact .lede{font-size:20px;line-height:1.6;color:#fff;margin:20px 0 28px;max-width:26em}
.alt{display:flex;flex-direction:column;gap:14px;align-items:flex-start}
.tel{font-size:19px;text-decoration:none}.tel b{font-weight:800}
.chosen{margin:0 0 16px;background:rgba(7,11,34,.28);padding:10px 14px;border-radius:10px;font-weight:700;font-size:16px}
form{background:#fff;color:var(--navy);border-radius:24px;padding:32px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;box-shadow:0 30px 70px rgba(80,0,12,.3)}
label{display:flex;flex-direction:column;gap:7px;font-size:15.5px;font-weight:700}
label em{font-style:normal;font-weight:400;color:var(--mute)}
input{height:54px;border:2px solid #D5DBEA;border-radius:12px;padding:0 14px;font:500 17px var(--ft);color:var(--navy);background:#fff;width:100%}
input:focus-visible{outline:3px solid var(--blue);outline-offset:1px}
input[aria-invalid="true"]{border-color:var(--red)!important;box-shadow:0 0 0 2px rgba(222,14,44,.25)}
form .btn{grid-column:1/-1;min-height:62px;font-size:20px;margin-top:6px}
.full{grid-column:1/-1}
.err{grid-column:1/-1;color:var(--red-2);font-weight:700;font-size:15px}
.err:empty{display:none}
.note{grid-column:1/-1;font-size:14px;color:var(--mute)}
.ok{grid-column:1/-1;padding:18px;border-radius:12px;background:#EAF7EF;color:#0B5A2D;font-weight:800;font-size:18px}
footer{background:var(--deep);color:var(--soft);padding:40px 0 110px}
footer .wrap{display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap}
footer img{width:170px;height:auto}
footer a{color:#fff;font-weight:700;text-decoration:none}
.mbar{display:none}
[hidden]{display:none!important}
.in{opacity:0;transform:translateY(24px);transition:opacity .8s cubic-bezier(.2,.7,.1,1),transform .8s cubic-bezier(.2,.7,.1,1)}
.in.shown{opacity:1;transform:none}

@media (max-height:560px){.ht .kick{display:none}}
@media (min-aspect-ratio:19/10){
  .p-title{z-index:5}
  .ht h1{text-shadow:0 4px 18px rgba(3,6,24,.7)}
}
@media (max-width:820px){
  .bar{padding:10px 14px}.bar .logo{height:42px}.bar.solid .logo{height:38px}.bar .btn{display:none}
  .navlink{font-size:14.5px;padding:10px 4px}
  .kay-hero{min-height:56vh}.kay-hero h1{font-size:clamp(50px,14vw,76px)}.kay-hero p{font-size:16px}
  .kay-body{padding-top:44px}.kay-body .grid{grid-template-columns:minmax(0,1fr);gap:28px}.kay-body ul{display:none}
  .ht{top:78px;inset-inline:18px}
  .ht h1{font-size:clamp(46px,13.4vw,66px)}
  .ht .kick{font-size:13px}
  .mdim{display:none}
  .pl>img{object-position:42% 50%}
  .panel{padding:100px 18px calc(92px + env(safe-area-inset-bottom))}
  .panel p{font-size:16px;margin-bottom:16px}
  .panel .acts .btn{flex:1 1 100%;min-height:50px}.panel .acts .btn-red{display:none}
  .sheet{border-radius:22px 22px 0 0;margin-top:-22px}
  .scale .intro{grid-template-columns:minmax(0,1fr);gap:20px}
  .scale h2{font-size:clamp(56px,16vw,84px)}
  .venues h2,.process h2,.contact h2{font-size:clamp(52px,14.4vw,78px)}
  .measures{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:40px}
  .m{padding:18px 16px}.m .v{font-size:54px}.m .k{font-size:14.5px}
  .proof .side{inset:auto 0 0 0;width:100%;padding:90px 18px calc(88px + env(safe-area-inset-bottom));background:linear-gradient(180deg,rgba(7,11,34,0),rgba(7,11,34,.95) 26%)}
  .proof .ph img{object-position:50% 30%}
  .proof h2{font-size:46px;margin:12px 0 6px}.proof .sub{font-size:15.5px;margin-bottom:16px}
  .stats{gap:18px;margin-bottom:14px}.stats b{font-size:44px}.stats span{font-size:13px}
  .vgrid{grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-rows:auto;gap:10px}
  .vn{height:180px;border-radius:16px}
  .v1,.v7{grid-column:span 2;height:240px}
  .v2,.v3,.v4,.v5,.v6{grid-column:span 1;grid-row:auto}
  .vn figcaption{padding:44px 12px 12px;font-size:15px}.vn figcaption small{font-size:12.5px}
  .rides .grid{grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:auto minmax(0,1fr);gap:10px;padding:70px 14px 0}
  .rides .txt{grid-column:1/-1;padding:0 0 12px;position:relative;z-index:2;background:var(--deep);align-self:start;box-shadow:0 14px 18px var(--deep)}
  .rides h2{font-size:clamp(46px,12.6vw,64px)}
  .rides .txt p{font-size:15px;margin:8px 0 0}
  .rides .txt .fit{display:none}
  .colr{gap:10px}.colr img{border-radius:12px}
  .fit-m{display:block;background:var(--deep);padding:0 14px 60px}
  .fit-m .fit{max-width:none}
  .col-plan{inset-inline:0;top:0;bottom:auto;width:100%;height:var(--split)}
  .col-park{inset-inline:0;top:var(--split);bottom:0;width:100%;height:auto}
  .divider{inset-inline:0;top:var(--split);bottom:auto;height:0;width:auto}
  .divider i{inset-inline:0;top:-2px;bottom:auto;height:4px;width:auto}
  .field-wrap{inset-inline:44px;top:64px;height:auto;aspect-ratio:2.1/1}
  .plan-txt{inset-inline:18px;bottom:20px}
  .park-txt{inset-inline:18px;top:22px}
  .h-mid{font-size:clamp(38px,10.6vw,54px)}
  .eyebrow{font-size:13px;margin-bottom:6px}
  .needs{font-size:14.5px;margin-top:6px}
  .sizes{margin-top:10px}.size{min-height:44px;font-size:15px;padding:0 16px}
  .readout{margin-top:8px;font-size:14px}.readout b{font-size:34px}
  .we{margin-top:10px}.we li{padding:8px 0}.we li b{font-size:16.5px}.we li span{font-size:13.5px}
  .we li:not(:last-child) span{display:none}
  .real .rt{bottom:calc(88px + env(safe-area-inset-bottom));inset-inline:18px}
  .real .rt .d{font-size:clamp(50px,14vw,74px)}.real .rt p{font-size:15px}
  .steps{grid-template-columns:minmax(0,1fr);gap:12px}
  .plan{grid-template-columns:minmax(0,1fr);gap:24px}
  .vframe .play{width:84px;height:84px}
  .contact .grid{grid-template-columns:minmax(0,1fr);gap:32px}
  form{grid-template-columns:minmax(0,1fr);padding:22px}
  .mbar{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:95;gap:10px;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:rgba(7,11,34,.96)}
  .mbar a{flex:1;min-height:52px;font-size:17px}
}
@media (max-width:820px) and (max-height:700px){
  .ht h1{font-size:clamp(40px,12vw,54px)}
  .panel p{display:none}
  .h-mid{font-size:clamp(32px,9.4vw,42px)}
  .needs,.plan-txt .eyebrow{display:none}
  .field-wrap{inset-inline:80px;top:52px}
  .we li span{display:none}
  .proof .sub{display:none}
}
@media (prefers-reduced-motion:reduce){
  :host(.ready) .p-far,:host(.ready) .p-mid,:host(.ready) .p-near,:host(.ready) .sweep{animation:none}
  :host(.ready) .ht .kick,:host(.ready) .ht h1 span{animation-duration:.01s}
  .field .ride,.we li{transition:opacity .2s linear}
  .field .ride.off,.we li.off{transform:none}
  .in{transform:none;transition:opacity .3s linear}
  .vn img{transition:none}
}
`;

function html(A, KAY_URL) {
  const img = (f) => A + 'assets/web/' + f;
  /* responsive WebP: the JPG stays as a fallback. desk = width the photo really covers on desktop (vw) */
  const pic = (n, widths, mob, desk) => `src="${img(n + '.jpg')}" srcset="${widths.map(w => img(n + '-' + w + '.webp') + ' ' + w + 'w').join(', ')}" sizes="(max-width:820px) ${mob}px, ${desk}vw"`;
  return `
<header class="bar" id="bar">
 <a href="#top" aria-label="WIPARK, לראש העמוד"><img class="logo" src="${img('wipark-logo.webp')}" alt="WIPARK – פארק האקסטרים הגדול בישראל" width="900" height="345"></a>
 <nav class="nav"><a class="navlink" href="${KAY_URL}">הרשמה לקייטנות</a><a class="btn btn-red" href="#contact" data-jump>קבלו הצעה</a></nav>
</header>
<main id="top">
<section class="act hero" id="hero" data-span="2.6" aria-labelledby="h1">
 <div class="stage">
  <div class="pl p-far"><img class="mv" id="pFar" src="${img('hero-ohayon-park-1600.webp')}" alt="פארק WIPARK בפארק יצחק אוחיון בפתח תקווה, צילום רחפן: מסלולי מכשולים ענקיים על הדשא, ומאחור קו הרקיע"></div>
  <div class="pl p-haze" id="pHaze"><div class="haze"></div><div class="sweep"></div></div>
  <div class="pl p-title" id="pTitle"><div class="ht"><p class="kick">WIPARK · פארק האקסטרים הגדול בישראל</p><h1 class="d" id="h1"><span>פארק אקסטרים שלם.</span><span>מגיע לעיר שלכם.</span></h1></div></div>
  <div class="pl p-mid"><div class="pl mv" id="pMid"><img src="${A}assets/hero/mid.webp" alt="" aria-hidden="true">
   <svg class="mdim" id="mDim" viewBox="0 0 1600 893" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
    <line id="dimL" x1="280" y1="690" x2="1320" y2="690"/>
    <line class="tick" id="dimT1" x1="1320" y1="674" x2="1320" y2="706"/><line class="tick" id="dimT2" x1="280" y1="674" x2="280" y2="706"/>
    <text id="dimTx" x="800" y="672" text-anchor="middle">פארק אוחיון, פתח תקווה · כ־5,000 מ״ר</text>
   </svg></div></div>
  <div class="pl p-near"><img class="mv" id="pNear" src="${A}assets/hero/near.webp" alt="" aria-hidden="true"></div>
  <div class="p-panel panel" id="panel">
   <p>עד <span class="ltr">5,000</span> מ״ר של מתקני ענק לאירועי החגים והקיץ ברשות שלכם. אתם נותנים שטח, ואנחנו מביאים, מקימים, מפעילים ומפרקים.</p>
   <div class="acts"><a class="btn btn-red" href="#contact" data-jump>קבלו הצעה ותוכנית העמדה</a><a class="btn btn-ghost" href="#venues" data-jump>איפה כבר היינו</a></div>
  </div>
 </div>
</section>

<section class="scale sheet" aria-labelledby="hScale">
 <img class="vposter" id="loopPoster" src="${img('loop-16x9.jpg')}" alt="" aria-hidden="true">
 <video id="loop" muted loop playsinline preload="none" aria-hidden="true"></video>
 <div class="veil"></div>
 <div class="wrap">
  <div class="intro in">
   <h2 class="d" id="hScale">זה לא עוד מתנפח.<br>זה פארק.</h2>
   <p>WIPARK הוא פארק האקסטרים המתנפח הגדול בישראל: מסלולי נינג׳ה, קירות טיפוס בגובה <span class="ltr">7</span> מטרים, מסלולי מכשולים ענקיים ומתחם נפרד לקטנטנים. הכול בשטח אחד, עם צוות שמפעיל את הכול.</p>
  </div>
  <div class="measures">
   <div class="m in"><div class="bl"></div><div class="v ltr" data-count="5000">5,000</div><div class="k">מ״ר בפארק הגדול שלנו. הקטן ביותר: <span class="ltr">1,000</span> מ״ר.</div></div>
   <div class="m in"><div class="bl"></div><div class="v ltr" data-count="3000">3,000</div><div class="k">משתתפים בו־זמנית</div></div>
   <div class="m in"><div class="bl"></div><div class="v"><span class="ltr"><span data-count="20">20</span>+</span></div><div class="k">מתקני ענק שמהם מרכיבים את הפארק שלכם</div></div>
   <div class="m in"><div class="bl"></div><div class="v">2 מיליון+</div><div class="k">מבקרים בפארקים שלנו עד היום</div></div>
  </div>
 </div>
</section>

<section class="act proof" id="proof" data-span="1.5" aria-labelledby="hProof">
 <div class="stage">
  <div class="ph" id="proofPh"><img src="${img('petah-tikva-yellow-course-drone-1200.webp')}" alt="המסלולים הצהובים של WIPARK והקהל בפארק אוחיון בפתח תקווה, צילום רחפן" loading="lazy"></div>
  <div class="side" id="proofSide">
   <span class="tag">בשיתוף עיריית פתח תקווה</span>
   <h2 class="d" id="hProof">פתח תקווה, פארק יצחק אוחיון</h2>
   <p class="sub">חול המועד סוכות. מתחם בפארק העירוני, עם כניסה בסבבים ובהזמנה מראש.</p>
   <div class="stats">
    <div><b class="ltr">4,600</b><span>מבקרים ביום הראשון</span></div>
    <div><b class="ltr">2,000</b><span>מבקרים בו־זמנית</span></div>
    <div><b class="ltr">5,000</b><span>מ״ר שטח המתחם</span></div>
   </div>
   <a class="press" href="https://www.ptnews.co.il/61287" target="_blank" rel="noopener">לכתבה בפתח תקווה NEWS</a>
  </div>
 </div>
</section>

<section class="venues sheet" id="venues" aria-labelledby="hVen">
 <div class="wrap">
  <h2 class="d in" id="hVen">איפה כבר היינו</h2>
  <p class="lede in">בפארקים עירוניים, בהיכלים ובאצטדיונים בכל הארץ. בחוץ בקיץ, ובמקומות מקורים בחנוכה ובחורף.</p>
  <div class="vgrid">
   <figure class="vn v1 in"><img ${pic('venue-tlv-heichal-shlomo', [480, 800, 1200], 400, 64)} alt="פארק WIPARK בהיכל קבוצת שלמה בתל אביב" loading="lazy"><figcaption>תל אביב, היכל קבוצת שלמה<small>כ־<span class="ltr">2,000</span> מ״ר, מקורה וממוזג</small></figcaption></figure>
   <figure class="vn v2 in"><img ${pic('venue-rishon-beit-maccabi', [480, 800, 1280], 260, 54)} alt="פארק WIPARK בהיכל בית מכבי בראשון לציון" loading="lazy"><figcaption>ראשון לציון, היכל בית מכבי<small>כ־<span class="ltr">1,500</span> מ״ר, כולל זירת לגו וג׳ימבורי</small></figcaption></figure>
   <figure class="vn v3 in"><img ${pic('venue-ramat-gan-stadium', [480, 800, 1200], 260, 40)} alt="מסלול הנינג׳ה של WIPARK באצטדיון רמת גן" loading="lazy"><figcaption>אצטדיון רמת גן<small>מסלול הנינג׳ה לאורך מסלול הריצה</small></figcaption></figure>
   <figure class="vn v4 in"><img ${pic('venue-tlv-hangar-11', [480, 800, 1200], 260, 40)} alt="פארק WIPARK בהאנגר 11 בנמל תל אביב" loading="lazy"><figcaption>תל אביב, האנגר 11 בנמל<small>פארק מקורה בלב הנמל</small></figcaption></figure>
   <figure class="vn v5 in"><img ${pic('venue-holon-toto', [480, 800, 1200], 260, 40)} alt="פארק WIPARK בהיכל הטוטו בחולון" loading="lazy"><figcaption>חולון, היכל הטוטו<small>פארק מקורה על מגרש ההיכל</small></figcaption></figure>
   <figure class="vn v6 in"><img ${pic('venue-eilat-terminal-park', [480, 800], 260, 40)} alt="פארק WIPARK בטרמינל פארק באילת, מול הים" loading="lazy" style="object-position:50% 72%"><figcaption>אילת, טרמינל פארק<small>פארק אקסטרים מול הים</small></figcaption></figure>
   <figure class="vn v7 in"><img src="${img('hero-ohayon-park-1600.webp')}" alt="פארק WIPARK בפארק אוחיון בפתח תקווה" loading="lazy" style="object-position:50% 70%"><figcaption>פתח תקווה, פארק אוחיון<small>כ־<span class="ltr">5,000</span> מ״ר בפארק העירוני</small></figcaption></figure>
  </div>
  <div class="vcta"><a class="btn btn-red" href="#contact" data-jump>גם אצלכם? קבלו הצעה</a></div>
 </div>
</section>

<section class="act rides" id="rides" data-span="1.7" aria-labelledby="hRides">
 <div class="stage">
  <div class="grid">
   <div class="txt">
    <h2 class="d" id="hRides">המתקנים הגדולים בישראל</h2>
    <p>מסלולי נינג׳ה, קירות טיפוס בגובה <span class="ltr">7</span> מטרים, מסלולי מכשולים ענקיים ומתחם נפרד לקטנטנים. יותר מ־<span class="ltr">20</span> מתקני ענק, ומהם מרכיבים את הפארק לשטח שלכם.</p>
    <div class="fit">
     <div><b class="ltr">1,000</b><span>מ״ר: מקום ל־<span class="ltr">6–7</span> מתקני ענק</span></div>
     <div><b class="ltr">5,000</b><span>מ״ר: <span class="ltr">14–17</span> מתקנים, כולל מתחם לקטנטנים</span></div>
     <div><b class="ltr">3,000</b><span>משתתפים בו־זמנית בפארק הגדול</span></div>
    </div>
   </div>
   <div class="colr" id="colA">
    <img ${pic('meah-meter-ninja-drone', [480, 800, 1200], 260, 48)} alt="מסלול נינג׳ה ארוך בצורת U, מלמעלה" loading="lazy">
    <img class="wide" ${pic('castle-punch-drone', [480, 800, 1280], 260, 39)} alt="טירה מתנפחת ומתקן אגרוף מסתובב" loading="lazy">
    <img ${pic('lego-toddlers-drone', [480, 800, 1200], 260, 48)} alt="מתחם לגו וג׳ימבורי לקטנטנים" loading="lazy" style="object-position:50% 72%">
   </div>
   <div class="colr" id="colB">
    <img class="wide" ${pic('double-course-drone', [480, 800, 1280], 260, 39)} alt="מסלול מכשולים כפול באדום, שחור ולבן" loading="lazy">
    <img ${pic('climbing-wall', [480, 800, 1200], 260, 64)} alt="ילדה מטפסת על קיר טיפוס מתנפח בגובה 7 מטרים" loading="lazy" style="object-position:58% 50%">
    <img class="wide" ${pic('petah-tikva-yellow-course-drone', [480, 800, 1200], 260, 39)} alt="מסלולים צהובים ענקיים מלמעלה" loading="lazy">
   </div>
  </div>
 </div>
</section>
<div class="fit-m" aria-hidden="true">
 <div class="fit">
  <div><b class="ltr">1,000</b><span>מ״ר: מקום ל־<span class="ltr">6–7</span> מתקני ענק</span></div>
  <div><b class="ltr">5,000</b><span>מ״ר: <span class="ltr">14–17</span> מתקנים, כולל מתחם לקטנטנים</span></div>
  <div><b class="ltr">3,000</b><span>משתתפים בו־זמנית בפארק הגדול</span></div>
 </div>
</div>

<section class="act split" id="split" data-span="3.4" aria-labelledby="hSplitA">
 <div class="stage" id="splitStage">
  <div class="col col-plan">
   <div class="field-wrap" aria-hidden="true"><svg class="field" id="field" viewBox="0 0 54 34" preserveAspectRatio="xMidYMid meet"></svg></div>
   <div class="plan-txt">
    <p class="eyebrow">השטח שלכם</p>
    <h2 class="d h-mid" id="hSplitA">אתם נותנים שטח.</h2>
    <p class="needs">מה נדרש מכם: <b>שטח פתוח או מקורה, חשמל, גידור ואבטחה.</b> זהו.</p>
    <div class="sizes" role="radiogroup" aria-label="בחרו גודל שטח, והפארק נבנה עליו בשרטוט">
     <button class="size" type="button" role="radio" aria-checked="true" data-size="1000"><span class="ltr">1,000</span> מ״ר</button>
     <button class="size" type="button" role="radio" aria-checked="false" data-size="5000"><span class="ltr">5,000</span> מ״ר</button>
    </div>
    <p class="readout" aria-live="polite"><b class="ltr" id="roRides">6</b> <span>מתקני ענק נכנסים לשטח הזה, עם 2 מטרים לפחות ביניהם</span></p>
   </div>
  </div>
  <div class="col col-park">
   <div class="park-txt">
    <p class="eyebrow" style="color:#fff">כל השאר עלינו</p>
    <h2 class="d h-mid">אנחנו נותנים פארק.</h2>
    <ul class="we" id="weList">
     <li><b>מתקנים ותוכנית העמדה</b><span>מותאמים לשטח שלכם, עם 2 מטרים לפחות בין מתקן למתקן</span></li>
     <li><b>הקמה ופירוק</b><span>בין יום לשלושה ימים, לפי גודל הפארק</span></li>
     <li><b>צוות מפעילים</b><span>סדרן צמוד לכל מתקן</span></li>
     <li><b>ביטוח ואישורים</b><span>אישור תקינות למתקנים, פוליסת ביטוח ואישור מהנדס לכל אירוע. גם הרישוי מול ההיכלים והאולמות עלינו.</span></li>
    </ul>
   </div>
  </div>
  <div class="real" id="real" aria-hidden="true">
   <img id="realImg" src="${img('hero-ohayon-park-1600.webp')}" alt="">
   <div class="shade"></div>
   <div class="rt" id="realTxt">
    <p class="d">זה כבר לא שרטוט.<br>זה פארק.</p>
    <p>ככה נראה <span class="ltr">5,000</span> מ״ר של WIPARK בפארק אוחיון בפתח תקווה. עד <span class="ltr">3,000</span> משתתפים בו־זמנית, ובסוף האירוע אנחנו מפרקים ומשאירים את השטח נקי.</p>
   </div>
  </div>
  <div class="divider" id="divider" aria-hidden="true"><i></i></div>
 </div>
</section>

<section class="process sheet" aria-labelledby="hProc">
 <div class="wrap">
  <h2 class="d in" id="hProc">מהשיחה ועד הפתיחה</h2>
  <ol class="steps">
   <li class="in"><b>שיחת היכרות</b><span>מספרים לנו על השטח, התאריכים והקהל.</span></li>
   <li class="in"><b>הצעה ותוכנית העמדה</b><span>מקבלים תוכנית מתקנים במידות אמיתיות, מותאמת לשטח שלכם.</span></li>
   <li class="in"><b>הקמה</b><span>מקימים ובודקים בטיחות לפני הפתיחה.</span></li>
   <li class="in"><b>אירוע</b><span>מפעילים את הפארק, ובסוף מפרקים ומשאירים את השטח נקי.</span></li>
  </ol>
  <div class="plan in">
   <div>
    <h3 class="d">ככה נראית תוכנית ההעמדה שלנו</h3>
    <p>התוכנית שהכנו לפארק אוחיון בפתח תקווה, יחד עם יועץ בטיחות: מתקנים במידות אמיתיות, מרווחים, הצללות, כניסות, יציאות חירום ועמדת עזרה ראשונה. <strong>תוכנית כזו, מותאמת לשטח שלכם, מגיעה יחד עם ההצעה.</strong></p>
   </div>
   <img src="${img('safety-plan-ohayon.jpg')}" alt="תוכנית העמדה ובטיחות לאירוע בפארק אוחיון בפתח תקווה" loading="lazy">
  </div>
 </div>
</section>

<section class="video sheet" id="video" aria-labelledby="hVid">
 <div class="wrap">
  <h2 class="d in" id="hVid">דקה אחת בפארק</h2>
  <button class="vframe in" id="vframe" type="button" aria-label="ניגון הסרטון, עם קול">
   <img src="${img('video-poster.jpg')}" alt="" loading="lazy">
   <span class="play"><svg width="40" height="40" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4l13 8-13 8z" fill="#fff"/></svg></span>
  </button>
 </div>
</section>

<section class="contact sheet" id="contact" aria-labelledby="hCon">
 <div class="wrap grid">
  <div class="in">
   <h2 class="d" id="hCon">רוצים את WIPARK בחג הבא?</h2>
   <p class="lede">השאירו פרטים ונשלח לכם הצעה ותוכנית העמדה, וגם את האישורים הנדרשים לאירוע. בלי התחייבות.</p>
   <div class="alt">
    <a class="btn btn-wa wa" href="https://wa.me/${PHONE_INTL}" target="_blank" rel="noopener">דברו איתנו בוואטסאפ</a>
    <a class="tel" href="tel:+${PHONE_INTL}">או התקשרו: <b class="ltr">050-266-8089</b></a>
   </div>
  </div>
  <div class="in">
   <p class="chosen" id="chosen" hidden></p>
   <form id="form" novalidate action="#" method="post"><input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off" aria-hidden="true" style="display:none">
    <label>שם מלא<input name="name" type="text" autocomplete="name" required></label>
    <label>רשות / ארגון<input name="org" type="text" autocomplete="organization" required></label>
    <label>טלפון<input name="tel" type="tel" autocomplete="tel" inputmode="tel" required></label>
    <label><span>אימייל <em>(לא חובה)</em></span><input name="email" type="email" autocomplete="email"></label>
    <label><span>חג או תאריך משוער <em>(לא חובה)</em></span><input name="when" type="text"></label>
    <label><span>סוג השטח וגודלו המשוער <em>(לא חובה)</em></span><input name="area" id="areaField" type="text"></label>
    <p class="err" id="err" role="alert"></p>
    <button class="btn btn-navy" type="submit" id="send">שלחו לי הצעה</button>
    <p class="note" id="note"></p>
    <a class="btn btn-wa full" id="waGo" href="https://wa.me/${PHONE_INTL}" target="_blank" rel="noopener" hidden>ההודעה מוכנה. פתחו את וואטסאפ ושלחו</a>
    <p class="ok" id="ok" role="status" hidden>קיבלנו! נחזור אליכם בהקדם עם הצעה ותוכנית העמדה.</p>
   </form>
  </div>
 </div>
</section>
</main>
<footer>
 <div class="wrap"><img src="${img('wipark-logo.webp')}" alt="WIPARK" width="900" height="345" loading="lazy"><span>WIPARK · <a href="tel:+${PHONE_INTL}" class="ltr">050-266-8089</a> · <a href="/negishut/">הצהרת נגישות</a></span></div>
</footer>
<nav class="mbar" aria-label="פעולות מהירות"><a class="btn btn-red" href="#contact" data-jump>קבלו הצעה</a><a class="btn btn-wa wa" href="https://wa.me/${PHONE_INTL}" target="_blank" rel="noopener">וואטסאפ</a></nav>`;
}

function kayHtml(A, HOME_URL) {
  const img = (f) => A + 'assets/web/' + f;
  return `
<header class="bar solid" id="bar">
 <a href="${HOME_URL}" aria-label="WIPARK, לעמוד הבית"><img class="logo" src="${img('wipark-logo.webp')}" alt="WIPARK – פארק האקסטרים הגדול בישראל" width="900" height="345"></a>
 <nav class="nav"><a class="navlink" href="${HOME_URL}">לעמוד הבית</a><a class="btn btn-red" href="#kform" data-jump>להרשמה</a></nav>
</header>
<main class="kay" id="top">
 <section class="kay-hero" aria-labelledby="kH">
  <img src="${img('petah-tikva-yellow-course-drone.jpg')}" alt="המסלולים הצהובים של WIPARK מלמעלה">
  <div class="shade"></div>
  <div class="wrap">
   <p class="kick">WIPARK · קייטנות וקבוצות</p>
   <h1 class="d" id="kH">הרשמה למנהלי קייטנות</h1>
   <p>קבוצות גדולות (מעל <span class="ltr">15</span> משתתפים), קייטנות, חברות וארגונים שרוצים לתאם ביקור ב־WIPARK: השאירו פרטים, ונחזור אליכם בהקדם.</p>
  </div>
 </section>
 <section class="kay-body sheet" id="kform" aria-labelledby="kF">
  <div class="wrap grid">
   <div>
    <h2 class="d" id="kF">תאמו ביקור לקייטנה שלכם</h2>
    <p class="lede">מלאו את הפרטים ונחזור אליכם עם כל מה שצריך לביקור הקבוצה.</p>
    <ul><li>המתקנים הגדולים בישראל</li><li>צוות מפעילים וסדרן צמוד לכל מתקן</li><li>ביטוח ואישורים</li></ul>
    <div class="alt">
     <a class="btn btn-wa" id="kwa" href="https://wa.me/${PHONE_INTL}" target="_blank" rel="noopener">או דברו איתנו בוואטסאפ</a>
     <a class="tel" href="tel:+${PHONE_INTL}">או התקשרו: <b class="ltr">050-266-8089</b></a>
    </div>
   </div>
   <form id="form" novalidate action="#" method="post"><input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off" aria-hidden="true" style="display:none">
    <label>שם פרטי<input name="first" type="text" autocomplete="given-name" required></label>
    <label>שם משפחה<input name="last" type="text" autocomplete="family-name" required></label>
    <label>מספר טלפון לחזרה<input name="tel" type="tel" autocomplete="tel" inputmode="tel" required></label>
    <label><span>כתובת אימייל <em>(לא חובה)</em></span><input name="email" type="email" autocomplete="email"></label>
    <label>שם הקייטנה<input name="camp" type="text" autocomplete="organization" required></label>
    <label>כמות משתתפים מוערכת<input name="count" type="number" inputmode="numeric" min="1" required></label>
    <label class="full"><span>פרטי הפנייה <em>(לא חובה)</em></span><textarea name="details" rows="4"></textarea></label>
    <p class="err" id="err" role="alert"></p>
    <button class="btn btn-navy" type="submit" id="send">שליחה</button>
    <p class="note" id="note"></p>
    <p class="ok" id="ok" role="status" hidden>תודה על הפנייה! אחד מהנציגים שלנו יחזור אליכם בהקדם.</p>
   </form>
  </div>
 </section>
</main>
<footer>
 <div class="wrap"><img src="${img('wipark-logo.webp')}" alt="WIPARK" width="900" height="345" loading="lazy"><span>WIPARK · <a href="tel:+${PHONE_INTL}" class="ltr">050-266-8089</a> · <a href="/negishut/">הצהרת נגישות</a></span></div>
</footer>`;
}

function setupKaytana(host) {
  const R = host.root, $ = s => R.querySelector(s);
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  R.querySelectorAll('a[data-jump]').forEach(a => a.addEventListener('click', e => {
    const t = R.getElementById(a.getAttribute('href').slice(1)); if (!t) return;
    e.preventDefault(); scrollTo({ top: t.getBoundingClientRect().top + scrollY - 60, behavior: RM ? 'auto' : 'smooth' });
  }));
  $('#kwa').href = 'https://wa.me/' + PHONE_INTL + '?text=' + encodeURIComponent('היי, אני מנהל/ת קייטנה ורוצה לתאם ביקור ב־WIPARK.');
  const form = $('#form');
  $('#note').textContent = LEAD_EMAIL ? 'הפרטים נשלחים אלינו במייל.' : '';
  form.addEventListener('submit', async ev => {
    ev.preventDefault();
    const f = form, err = $('#err');
    const need = ['first', 'last', 'tel', 'camp', 'count'].filter(n => !String(f[n].value).trim());
    if (need.length) { err.textContent = 'כדי שנחזור אליכם, מלאו שם פרטי ושם משפחה, טלפון, שם הקייטנה וכמות משתתפים.'; f[need[0]].focus(); return; }
    err.textContent = '';
    const d = { first: f.first.value.trim(), last: f.last.value.trim(), tel: f.tel.value.trim(), email: f.email.value.trim(), camp: f.camp.value.trim(), count: f.count.value.trim(), details: f.details.value.trim() };
    const btn = $('#send'); btn.disabled = true;
    try {
      const r = await fetch('https://api.web3forms.com/submit', {
        method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify({ access_key: W3F_KEY, botcheck: !!(f.botcheck && f.botcheck.checked), from_name: 'אתר WIPARK', subject: 'הרשמת קייטנה מאתר WIPARK: ' + d.camp,
          'שם פרטי': d.first, 'שם משפחה': d.last, 'טלפון': d.tel, 'אימייל': d.email || '-', 'שם הקייטנה': d.camp, 'כמות משתתפים מוערכת': d.count, 'פרטי הפנייה': d.details || '-', replyto: d.email || undefined })
      });
      const j = await r.json().catch(() => ({}));
      if (!r.ok || String(j.success) !== 'true') throw new Error(j.message || r.status);
      $('#ok').hidden = false; f.reset();
    } catch (x) {
      err.textContent = 'השליחה לא הצליחה. אפשר לנסות שוב, לכתוב לנו בוואטסאפ או להתקשר: 050-266-8089.';
    }
    btn.disabled = false;
  });
}

/* ride footprints from the WIPARK catalogue: shapes only, no names, no sizes shown */
const RIDES = [[24,12,'#E0182F'],[26,4,'#F7C600'],[10.5,5.5,'#8C93A8'],[15.6,7.2,'#E0182F'],[18,4,'#F7C600'],
  [15,5,'#E0182F'],[15,3,'#F7C600'],[10,10,'#B3122A'],[15,2,'#E0182F'],[6.4,6,'#E0182F'],[6,5.9,'#F1F3F8'],
  [5,5,'#E0182F'],[5,5,'#E0182F'],[5.2,4.2,'#3BB273'],[5.2,4.2,'#3D7BEA']];
const FIELDS = { 1000: [46, 22, 2, 1], 5000: [100, 50, 6, 3] }; // width, depth, layout gap (never < 2 m), margin
function pack(W, H, G, M) {
  const out = [];
  for (const r of RIDES) {
    let done = false;
    for (const [a, b] of [[r[0], r[1]], [r[1], r[0]]]) {
      if (done) break;
      for (let y = M; y + b <= H - M + 1e-9 && !done; y += .5)
        for (let x = M; x + a <= W - M + 1e-9; x += .5)
          if (out.every(q => x >= q.x + q.w + G || x + a + G <= q.x || y >= q.y + q.h + G || y + b + G <= q.y)) { out.push({ x, y, w: a, h: b, c: r[2] }); done = true; break; }
    }
  }
  return out;
}

class WiparkScroll extends HTMLElement {
  connectedCallback() {
    if (this._on) return; this._on = true;
    const A = (this.getAttribute('base') || SCRIPT_BASE || '').replace(/\/?$/, '/');
    injectFonts(A);
    const root = this.attachShadow({ mode: 'open' });
    const page = this.getAttribute('page') || 'home';
    this.A = A; this.root = root;
    if (page === 'kaytana') {
      root.innerHTML = '<style>' + CSS + '.bar,.hbar{padding-right:66px!important}' + '</style>' + kayHtml(A, this.getAttribute('home-url') || '../');
      setupKaytana(this);
    } else {
      root.innerHTML = '<style>' + CSS + '.bar,.hbar{padding-right:66px!important}' + '</style>' + html(A, this.getAttribute('kaytana-url') || 'kaytana/');
      this.setup();
    }
    requestAnimationFrame(() => this.classList.add('ready'));
  }
  disconnectedCallback() { if (this._off) this._off(); }

  setup() {
    const R = this.root, host = this;
    const $ = s => R.querySelector(s), $$ = s => Array.from(R.querySelectorAll(s));
    const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const phone = () => innerWidth <= 820;
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const ease = t => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
    const seg = (p, a, b) => clamp((p - a) / (b - a), 0, 1);
    const acts = $$('.act');
    const vh = () => innerHeight;
    const size = () => acts.forEach(a => { a.style.height = (parseFloat(a.dataset.span) * vh()) + 'px'; });
    size();
    const prog = el => { const r = el.getBoundingClientRect(), H = el.offsetHeight - vh(); return H > 0 ? clamp(-r.top / H, 0, 1) : 0; };

    /* jump links inside the shadow root */
    $$('a[data-jump]').forEach(a => a.addEventListener('click', e => {
      const t = R.getElementById(a.getAttribute('href').slice(1)); if (!t) return;
      e.preventDefault(); const y = t.getBoundingClientRect().top + scrollY - (t.id === 'top' ? 0 : 60);
      scrollTo({ top: y, behavior: RM ? 'auto' : 'smooth' });
    }));
    $$('a.wa').forEach(a => { a.href = 'https://wa.me/' + PHONE_INTL + '?text=' + encodeURIComponent(WA_TEXT); });

    /* reveal on entry, and count-ups */
    const fmt = n => Math.round(n).toLocaleString('en-US');
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return; const t = e.target; io.unobserve(t);
      t.classList.add('shown');
      t.querySelectorAll('[data-count]').forEach(c => {
        const end = +c.dataset.count; if (RM) { c.textContent = fmt(end); return; }
        const t0 = performance.now(); const tick = now => { const k = ease((now - t0) / 1400); c.textContent = fmt(end * k); if (k < 1) requestAnimationFrame(tick); }; requestAnimationFrame(tick);
      });
    }), { threshold: .18 });
    $$('.in').forEach((el, i) => { el.style.transitionDelay = ((i % 4) * 80) + 'ms'; io.observe(el); });

    /* drone loop plays only while visible */
    const loop = $('#loop'), poster = $('#loopPoster');
    if (!RM) {
      const vio = new IntersectionObserver(es => es.forEach(e => {
        if (e.isIntersecting) { if (!loop.src) { loop.src = this.A + 'assets/web/' + (phone() ? 'loop-9x16.mp4' : 'loop-16x9.mp4'); poster.src = this.A + 'assets/web/' + (phone() ? 'loop-9x16.jpg' : 'loop-16x9.jpg'); } loop.play().then(() => { poster.style.opacity = 0; }).catch(() => {}); }
        else loop.pause();
      }), { threshold: .05 });
      vio.observe(loop.parentElement);
    } else if (phone()) poster.src = this.A + 'assets/web/loop-9x16.jpg';

    /* plan builder */
    let fsize = 1000, rides = [], lastShown = -1;
    try { const s = +sessionStorage.getItem('wipark-size'); if (FIELDS[s]) fsize = s; } catch (e) {}
    const svg = $('#field'), NS = 'http://www.w3.org/2000/svg';
    const el = (n, at, p) => { const e = document.createElementNS(NS, n); for (const k in at) e.setAttribute(k, at[k]); (p || svg).appendChild(e); return e; };
    const draw = () => {
      const [W, H, G, M] = FIELDS[fsize];
      svg.textContent = ''; svg.setAttribute('viewBox', '-4 -6 ' + (W + 8) + ' ' + (H + 12));
      const g = el('g', { class: 'gridl' });
      for (let x = 5; x < W; x += 5) el('line', { x1: x, y1: 0, x2: x, y2: H }, g);
      for (let y = 5; y < H; y += 5) el('line', { x1: 0, y1: y, x2: W, y2: y }, g);
      el('rect', { class: 'ground', x: 0, y: 0, width: W, height: H });
      el('line', { class: 'dm', x1: 0, y1: -3, x2: W, y2: -3 }); el('line', { class: 'dm', x1: 0, y1: -4.2, x2: 0, y2: -1.8 }); el('line', { class: 'dm', x1: W, y1: -4.2, x2: W, y2: -1.8 });
      const t = el('text', { class: 'dmt', x: W / 2, y: H + 4.4, 'text-anchor': 'middle', direction: 'rtl' }); t.textContent = fsize.toLocaleString('en-US') + ' מ״ר';
      rides = pack(W, H, G, M).map(r => { const gg = el('g', { class: 'ride off' }); el('rect', { x: r.x, y: r.y, width: r.w, height: r.h, rx: .6, fill: r.c }, gg); return { g: gg, r }; });
      for (let i = 0; i < rides.length; i++) for (let j = i + 1; j < rides.length; j++) {
        const a = rides[i].r, b = rides[j].r;
        const oy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y), ox = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
        if (oy > 1) { const gx = a.x + a.w <= b.x ? [a.x + a.w, b.x] : (b.x + b.w <= a.x ? [b.x + b.w, a.x] : null); if (gx && gx[1] - gx[0] <= G + .6) { const yy = Math.max(a.y, b.y) + oy / 2; el('line', { class: 'gap', x1: gx[0], y1: yy, x2: gx[1], y2: yy }); } }
        if (ox > 1) { const gy = a.y + a.h <= b.y ? [a.y + a.h, b.y] : (b.y + b.h <= a.y ? [b.y + b.h, a.y] : null); if (gy && gy[1] - gy[0] <= G + .6) { const xx = Math.max(a.x, b.x) + ox / 2; el('line', { class: 'gap', x1: xx, y1: gy[0], x2: xx, y2: gy[1] }); } }
      }
      $('#roRides').textContent = rides.length;
      $$('.size').forEach(x => x.setAttribute('aria-checked', +x.dataset.size === fsize ? 'true' : 'false'));
      lastShown = -1; render(true);
    };
    const carry = () => {
      const label = fsize === 1000 ? '1,000' : '5,000';
      $('#areaField').value = 'כ־' + label + ' מ״ר';
      const c = $('#chosen'); c.hidden = false; c.textContent = 'בחרתם בשרטוט שטח של ' + label + ' מ״ר. מילאנו את זה בשבילכם בטופס.';
    };
    $$('.size').forEach(b => {
      b.addEventListener('click', () => { fsize = +b.dataset.size; try { sessionStorage.setItem('wipark-size', String(fsize)); } catch (e) {} draw(); carry(); });
      b.addEventListener('keydown', e => { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { const o = $$('.size').find(x => x !== b); o.focus(); o.click(); e.preventDefault(); } });
    });

    /* one render loop */
    const bar = $('#bar'), mbar = R.querySelector('.mbar');
    const hero = $('#hero'), pFar = $('#pFar'), pMid = $('#pMid'), pNear = $('#pNear'), pTitle = $('#pTitle'), pHaze = $('#pHaze'), panel = $('#panel');
    const dimL = $('#dimL'), dimTx = $('#dimTx'), dimT1 = $('#dimT1'), dimT2 = $('#dimT2');
    const proof = $('#proof'), proofPh = $('#proofPh'), proofImg = $('#proofPh img'), proofSide = $('#proofSide');
    const ridesSec = $('#rides'), colA = $('#colA'), colB = $('#colB');
    const split = $('#split'), splitStage = $('#splitStage'), real = $('#real'), realImg = $('#realImg'), realTxt = $('#realTxt'), divider = $('#divider'), fieldWrap = R.querySelector('.field-wrap');
    const weItems = $$('#weList li');
    let jspin = false, fixFixed = false;
    // sticky only works if no ancestor is a scroll container (overflow hidden/auto/scroll). Wix wraps elements in such boxes.
    for (let n = host.parentElement; n && n !== document.documentElement; n = n.parentElement || (n.getRootNode && n.getRootNode().host)) {
      const cs = getComputedStyle(n); if (/(hidden|auto|scroll)/.test(cs.overflowY + ' ' + cs.overflowX)) { jspin = true; break; }
    }
    if (jspin) host.classList.add('jspin');
    const render = force => {
      const ph = phone();
      const hostTop = host.getBoundingClientRect().top;
      bar.classList.toggle('solid', -hostTop > vh() * 2.2);

      // if the host page breaks sticky (an overflow ancestor), pin the stages with transforms instead
      if (!jspin) for (const a of acts) { const r = a.getBoundingClientRect(); if (r.top < -40 && r.bottom > vh() + 40) { const st = a.querySelector('.stage').getBoundingClientRect().top; if (Math.abs(st) > 4) { jspin = true; host.classList.add('jspin'); } break; } }
      if (jspin) for (const a of acts) { const r = a.getBoundingClientRect(); const t = clamp(-r.top, 0, a.offsetHeight - vh()); a.querySelector('.stage').style.transform = 'translateY(' + t + 'px)'; }
      // same for position:fixed (a transformed ancestor turns it into absolute)
      if (fixFixed || (Math.abs(bar.getBoundingClientRect().top) > 2 && hostTop < -10) || (mbar && getComputedStyle(mbar).display !== 'none' && Math.abs(mbar.getBoundingClientRect().bottom - vh()) > 2)) {
        fixFixed = true;
        { const r = bar.getBoundingClientRect(); bar._dy = (bar._dy || 0) - r.top; bar.style.transform = 'translateY(' + bar._dy + 'px)'; }
        if (mbar && getComputedStyle(mbar).display !== 'none') { const r = mbar.getBoundingClientRect(); mbar._dy = (mbar._dy || 0) + (vh() - r.bottom); mbar.style.transform = 'translateY(' + mbar._dy + 'px)'; }
      }

      // 1. hero: descend into the park
      const a = prog(hero);
      const d = ease(seg(a, .05, .8));
      if (!RM) {
        pFar.style.transform = 'scale(' + (1 + .1 * d) + ') translateY(' + (-2 * d) + '%)';
        pMid.style.transform = 'scale(' + (1 + .45 * d * d) + ')';
        pNear.style.transform = 'scale(' + (1 + 1.1 * d * d) + ') translateY(' + (12 * d * d) + '%)';
      }
      pHaze.style.opacity = .55 + .45 * d;
      pTitle.style.opacity = 1 - seg(a, .3, .5);
      if (!RM) pTitle.style.transform = 'translateY(' + (-6 * seg(a, .2, .5)) + '%)';
      const L = ease(seg(a, .38, .62));
      dimL.setAttribute('x1', 1320 - 1040 * L);
      dimT2.style.opacity = L > .98 ? 1 : 0; dimT1.style.opacity = L > 0 ? 1 : 0;
      dimTx.style.opacity = seg(a, .55, .65);
      const po = ease(seg(a, .66, .86)); panel.style.opacity = po; panel.style.visibility = po > .01 ? 'visible' : 'hidden';

      // 3. Petah Tikva: wipe in
      const b = prog(proof), w = .3 + .7 * ease(seg(b, 0, .4));
      proofPh.style.clipPath = 'inset(0 ' + ((1 - w) * 100).toFixed(2) + '% 0 0)';
      if (!RM) proofImg.style.transform = 'scale(' + (1.12 - .1 * b) + ')';
      proofSide.style.opacity = ease(seg(b, .25, .5));

      // 5. rides
      const c = prog(ridesSec);
      if (!RM) { colA.style.transform = 'translateY(' + (-c * 38) + '%)'; colB.style.transform = 'translateY(' + (-22 + c * 10) + '%)'; }

      // 6. the peak
      const s = prog(split);
      let shown = Math.round(seg(s, .08, .42) * rides.length); if (s >= .42) shown = rides.length;
      if (shown !== lastShown) { rides.forEach((x, i) => x.g.classList.toggle('off', i >= shown)); lastShown = shown; }
      const k = Math.round(seg(s, .1, .45) * weItems.length);
      weItems.forEach((li, i) => li.classList.toggle('off', i >= k));
      const e = seg(s, .5, 1), sweep = ease(seg(e, .3, .66)), base = ph ? 48 : 50, sp = base + (100 - base) * sweep;
      splitStage.style.setProperty('--split', sp + '%');
      real.style.opacity = ease(seg(e, 0, .26));
      real.style.clipPath = sweep >= 1 ? 'none' : (ph ? 'inset(0 0 ' + (100 - sp) + '% 0)' : 'inset(0 0 0 ' + (100 - sp) + '%)');
      if (!RM) realImg.style.transform = 'scale(' + (1.2 - .2 * ease(seg(e, 0, .8))) + ')';
      realTxt.style.opacity = ease(seg(e, .55, .78));
      divider.style.opacity = 1 - sweep;
      fieldWrap.style.opacity = 1;
    };
    let ticking = false;
    const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(() => { ticking = false; render(false); }); } };
    const onResize = () => { size(); render(true); };
    addEventListener('scroll', onScroll, { passive: true });
    addEventListener('resize', onResize);
    const ro = new ResizeObserver(() => render(true)); ro.observe(host);
    addEventListener('load', () => render(true));
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => render(true));
    this._off = () => { removeEventListener('scroll', onScroll); removeEventListener('resize', onResize); ro.disconnect(); };

    /* video on request, with sound */
    $('#vframe').addEventListener('click', function () {
      const v = document.createElement('video');
      v.src = host.A + 'assets/web/' + (phone() ? 'full-video-480.mp4' : 'full-video-720.mp4'); v.poster = host.A + 'assets/web/video-poster.jpg';
      v.controls = true; v.playsInline = true; v.autoplay = true; v.setAttribute('aria-label', 'סרטון WIPARK, דקה אחת בפארק');
      v.style.cssText = 'width:100%;aspect-ratio:16/9;border-radius:24px;background:#000';
      this.replaceWith(v); v.play().catch(() => {}); v.focus();
    });

    /* form: WhatsApp inside the click, email through FormSubmit; "קיבלנו" only on a confirmed send */
    const form = $('#form');
    $('#note').textContent = LEAD_EMAIL ? 'הפרטים נשלחים אלינו במייל, ונחזור אליכם בהקדם.' : 'הפרטים יגיעו אלינו בוואטסאפ: בלחיצה נפתחת הודעה מוכנה, ואתם שולחים.';
    const telOk = v => /^(?:\+?972|0)(?:[23489]|5\d|7\d)\d{7}$/.test(v.replace(/[\s\-().]/g, ''));
    const mailOk = v => !v || /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);
    let busy = false;
    form.addEventListener('submit', async ev => {
      ev.preventDefault();
      if (busy) return;
      const f = form, err = $('#err'), go = $('#waGo');
      [...f.querySelectorAll('[aria-invalid]')].forEach(x => x.removeAttribute('aria-invalid'));
      const need = ['name', 'org', 'tel'].filter(n => !f[n].value.trim());
      const bad = (n, msg) => { f[n].setAttribute('aria-invalid', 'true'); err.textContent = msg; f[n].focus(); };
      if (need.length) { need.forEach(n => f[n].setAttribute('aria-invalid', 'true')); err.textContent = 'כדי שנחזור אליכם, מלאו שם מלא, רשות או ארגון וטלפון.'; f[need[0]].focus(); return; }
      if (!telOk(f.tel.value)) return bad('tel', 'מספר הטלפון לא נראה תקין. כתבו מספר ישראלי, למשל 050-1234567.');
      if (!mailOk(f.email.value.trim())) return bad('email', 'כתובת האימייל לא נראית תקינה. אפשר גם להשאיר את השדה ריק.');
      err.textContent = ''; $('#ok').hidden = true;
      const data = { name: f.name.value.trim(), org: f.org.value.trim(), tel: f.tel.value.trim(), email: f.email.value.trim(), when: f.when.value.trim(), area: f.area.value.trim() };
      const lines = ['היי, הגעתי מהאתר ואשמח להצעה ותוכנית העמדה.', 'שם: ' + data.name, 'רשות/ארגון: ' + data.org, 'טלפון: ' + data.tel];
      if (data.email) lines.push('אימייל: ' + data.email);
      if (data.when) lines.push('מועד: ' + data.when);
      if (data.area) lines.push('שטח: ' + data.area);
      const url = 'https://wa.me/' + PHONE_INTL + '?text=' + encodeURIComponent(lines.join('\n'));
      go.href = url;
      /* no email address set: WhatsApp is the only channel */
      if (!LEAD_EMAIL) { let win = null; try { win = window.open(url, '_blank', 'noopener'); } catch (x) {} go.hidden = false; if (!win) go.focus(); return; }
      /* one inquiry only: the email goes first; WhatsApp is offered only if the email fails */
      const btn = $('#send'), label = btn.textContent; busy = true; btn.disabled = true; btn.textContent = 'שולחים…'; go.hidden = true;
      try {
        const r = await fetch('https://api.web3forms.com/submit', {
          method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
          body: JSON.stringify({ access_key: W3F_KEY, botcheck: !!(f.botcheck && f.botcheck.checked), from_name: 'אתר WIPARK', subject: 'פנייה חדשה מאתר WIPARK: ' + data.org,
            'שם מלא': data.name, 'רשות / ארגון': data.org, 'טלפון': data.tel, 'אימייל': data.email || '-', 'מועד': data.when || '-', 'שטח': data.area || '-', replyto: data.email || undefined })
        });
        const j = await r.json().catch(() => ({}));
        if (!r.ok || String(j.success) !== 'true') throw new Error(j.message || r.status);
        $('#ok').hidden = false; f.reset(); const ch = $('#chosen'); if (ch) ch.hidden = true;
      } catch (x) { err.innerHTML = 'המייל לא נשלח. אפשר לשלוח את אותם פרטים בוואטסאפ, או להתקשר: <span style="white-space:nowrap;direction:ltr;unicode-bidi:isolate">050-266-8089</span>.'; go.hidden = false; go.focus(); }
      busy = false; btn.disabled = false; btn.textContent = label;
    });

    draw();
  }
}
customElements.define('wipark-scroll', WiparkScroll);
})();
