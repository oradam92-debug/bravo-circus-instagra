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
const TICKETS_URL = ''; /* קישור למכירת הכרטיסים. ריק = המכירה סגורה: הכפתור מוצג אבל לא לחיץ */
const PHONE_INTL = '972502668089';
const SCRIPT_BASE = (document.currentScript && document.currentScript.src) ? new URL('.', document.currentScript.src).href : '';
const WA_TEXT = 'היי, ראיתי אתכם בכנס ואשמח להצעה ותוכנית העמדה. אני מ־___ (רשות), ואנחנו מתכננים אירוע ל־___ (חג/תאריך).';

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

const CSS = `[aria-invalid=true]{border-color:#DE0E2C!important;box-shadow:0 0 0 3px rgba(236,19,50,.18)!important}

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
/* audiences (home) */
.aud{background:var(--ice);color:var(--navy);padding:clamp(100px,14vh,140px) 0}
.aud h2{font-size:clamp(58px,7vw,112px);margin-bottom:36px}
.audg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
.audc{position:relative;display:block;min-height:440px;border-radius:24px;overflow:hidden;text-decoration:none;color:#fff;box-shadow:0 20px 50px rgba(16,26,68,.18)}
.audc img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .6s cubic-bezier(.2,.7,.1,1)}
.audc:hover img{transform:scale(1.05)}
.audc::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,11,34,.05),rgba(7,11,34,.2) 35%,rgba(7,11,34,.94))}
.audt{position:absolute;z-index:1;inset:auto 0 0 0;padding:28px;display:flex;flex-direction:column;gap:10px}
.audt b{font-size:clamp(46px,4.4vw,72px)}
.audt>span{font-size:17px;line-height:1.5;color:#E6EAF6;max-width:30em}
.audt em{font-style:normal;font-weight:800;color:var(--yel);font-size:17px}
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
.vn .vt{display:inline-block;font-style:normal;font-size:12.5px;font-weight:700;letter-spacing:.02em;padding:4px 10px;border-radius:99px;margin:0 0 8px;line-height:1.2;width:max-content}.vn .vt.mu{background:var(--yel);color:var(--navy)}.vn .vt.tk{background:#fff;color:var(--red)}figcaption .vt{display:block}
.btn.off{opacity:.62;cursor:not-allowed;pointer-events:none;gap:8px}.btn.off i{font-style:normal;font-size:.72em;background:rgba(255,255,255,.22);padding:2px 8px;border-radius:99px}
.feat{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px;margin:26px 0 34px}.ft{background:#fff;border-radius:18px;padding:22px 20px;box-shadow:0 10px 30px rgba(16,26,68,.08)}.ft b{display:block;font-size:30px;color:var(--red);margin-bottom:6px}.ft span{font-size:16px;line-height:1.55;color:var(--mute)}
.aud .lede{font-size:19px;color:var(--mute);margin:14px 0 0;max-width:40em;line-height:1.6}.info{background:var(--navy);color:#fff;border-radius:20px;padding:22px 26px;margin:0 0 34px;display:flex;gap:28px;align-items:center;flex-wrap:wrap}.info b{font-size:34px;color:var(--yel)}.info ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:10px 26px;font-size:16.5px}.info li::before{content:'•';color:var(--red);margin-inline-end:8px}
.audc.tix .btn{margin-top:14px;align-self:flex-start}
@media (max-width:820px){.feat{grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px}.ft{padding:16px 14px}.ft b{font-size:24px}.ft span{font-size:14px}}
.fin{position:relative;overflow:hidden;background:var(--deep);color:#fff;text-align:center;padding:clamp(110px,18vh,180px) 0}.fin-bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.32}.fin::after{content:'';position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,rgba(7,11,34,.2),rgba(7,11,34,.92))}.fin .wrap{position:relative;z-index:1}.fin-logo{width:min(420px,70vw);height:auto;filter:drop-shadow(0 14px 30px rgba(0,0,0,.5))}.fin h2{font-size:clamp(56px,8vw,128px);margin:18px 0 6px}.fin p{font-size:20px;color:var(--soft);margin:0 0 28px}.fin .acts{justify-content:center}.fin-tabs{display:flex;justify-content:center;flex-wrap:wrap;gap:10px 28px;margin-top:40px;font-size:16px}.fin-tabs a{color:var(--soft);text-decoration:none;border-bottom:1px solid rgba(195,202,230,.35);padding-bottom:2px}
.ticker{background:var(--red);color:#fff;overflow:hidden;white-space:nowrap;padding:18px 0;border-block:4px solid var(--yel);position:relative;z-index:3}.tk-row{display:inline-flex;align-items:center;gap:28px;animation:tk 38s linear infinite;font:400 clamp(30px,3.4vw,48px)/1 var(--fd)}.tk-row i{font-style:normal;color:var(--yel);font-size:.6em}@keyframes tk{from{transform:translateX(0)}to{transform:translateX(50%)}}
@media (prefers-reduced-motion:reduce){.tk-row{animation:none}}
.hero.home .ht h1 span:nth-child(2){color:var(--yel);font-size:1.12em;text-shadow:0 6px 30px rgba(7,11,34,.55)}
@media (max-width:820px){.nav a.navlink[href^="#"]{display:none}}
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
  .aud h2{font-size:clamp(46px,12.6vw,70px)}.audg{grid-template-columns:minmax(0,1fr)}.audc{min-height:340px}
  .nav{gap:10px}.navlink{font-size:13px;padding:8px 2px}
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

function html(A, page, U) {
  const img = (f) => A + 'assets/web/' + f;
  const HOME = page === 'home';
  const TIX = (cls, label) => TICKETS_URL
    ? `<a class="btn ${cls}" href="${TICKETS_URL}" target="_blank" rel="noopener">${label}</a>`
    : `<span class="btn ${cls} off" role="link" aria-disabled="true" title="מכירת הכרטיסים תיפתח בקרוב">${label}<i>בקרוב</i></span>`;
  const NAV = HOME
    ? `<a class="navlink" href="#park" data-jump>הפארק</a><a class="navlink" href="#venues" data-jump>איפה היינו</a><a class="navlink" href="${U.kaytana}">קייטנות וקבוצות</a><a class="navlink" href="${U.tarbut}">למנהלי תרבות</a>${TIX('btn-red', 'לכרטיסים')}`
    : `<a class="navlink" href="${U.home}">WIPARK</a><a class="navlink" href="${U.kaytana}">הרשמה לקייטנות</a><a class="btn btn-red" href="#contact" data-jump>קבלו הצעה</a>`;
  const KICK = HOME ? 'WIPARK · כבר 14 שנים · מעל 2 מיליון מבקרים' : 'WIPARK למנהלי תרבות · כבר 14 שנים';
  const H1 = HOME ? '<span>פארק האקסטרים</span><span>הגדול בישראל.</span>' : '<span>פארק אקסטרים שלם.</span><span>מגיע לעיר שלכם.</span>';
  const PANEL = HOME
    ? `<p>כבר <span class="ltr">14</span> שנים, בכל שנה ובכל חג, פארק WIPARK במקום אחר בארץ: באצטדיונים, בהיכלים ובפארקים עירוניים. מעל 2 מיליון מבקרים עד היום.</p>
   <div class="acts">${TIX('btn-red', 'לרכישת כרטיסים')}<a class="btn btn-ghost" href="#park" data-jump>מה מחכה בפארק</a></div>`
    : `<p>עד <span class="ltr">5,000</span> מ״ר של מתקני ענק לאירועי החגים והקיץ ברשות שלכם. אתם נותנים שטח, ואנחנו מביאים, מקימים, מפעילים ומפרקים.</p>
   <div class="acts"><a class="btn btn-red" href="#contact" data-jump>קבלו הצעה ותוכנית העמדה</a><a class="btn btn-ghost" href="#venues" data-jump>איפה כבר היינו</a></div>`;
  const SCALE_H = HOME ? 'עשר שנים.<br>פארק אחד גדול.' : 'זה לא עוד מתנפח.<br>זה פארק.';
  const SCALE_P = HOME
    ? 'WIPARK פועל כבר <span class="ltr">14</span> שנים, ובכל שנה ובכל חג מקים פארק אקסטרים במקום אחר בארץ. מסלולי נינג׳ה, קירות טיפוס בגובה <span class="ltr">7</span> מטרים, מסלולי מכשולים ענקיים ומתחם נפרד לקטנטנים, הכול בשטח אחד ועם צוות שמפעיל את הכול.'
    : 'WIPARK הוא פארק האקסטרים המתנפח הגדול בישראל, ופועל כבר <span class="ltr">14</span> שנים: מסלולי נינג׳ה, קירות טיפוס בגובה <span class="ltr">7</span> מטרים, מסלולי מכשולים ענקיים ומתחם נפרד לקטנטנים. הכול בשטח אחד, עם צוות שמפעיל את הכול.';
  const M1 = HOME
    ? '<div class="m in"><div class="bl"></div><div class="v ltr">14</div><div class="k">שנים של אקסטרים, ופארק בכל שנה ובכל חג.</div></div>'
    : '<div class="m in"><div class="bl"></div><div class="v ltr" data-count="5000">5,000</div><div class="k">מ״ר בפארק הגדול שלנו. הקטן ביותר: <span class="ltr">1,000</span> מ״ר.</div></div>';
  return `
<header class="bar" id="bar">
 <a href="#top" aria-label="WIPARK, לראש העמוד"><img class="logo" src="${img('wipark-logo.webp')}" alt="WIPARK – פארק האקסטרים הגדול בישראל" width="900" height="345"></a>
 <nav class="nav">${NAV}</nav>
</header>
<main id="top">
<section class="act hero${HOME ? ' home' : ''}" id="hero" data-span="2.6" aria-labelledby="h1">
 <div class="stage">
  <div class="pl p-far"><img class="mv" id="pFar" src="${img('hero-ohayon-park.jpg')}" alt="פארק WIPARK בפארק יצחק אוחיון בפתח תקווה, צילום רחפן: מסלולי מכשולים ענקיים על הדשא, ומאחור קו הרקיע"></div>
  <div class="pl p-haze" id="pHaze"><div class="haze"></div><div class="sweep"></div></div>
  <div class="pl p-title" id="pTitle"><div class="ht"><p class="kick">${KICK}</p><h1 class="d" id="h1">${H1}</h1></div></div>
  <div class="pl p-mid"><div class="pl mv" id="pMid"><img src="${A}assets/hero/mid.webp" alt="" aria-hidden="true">
   <svg class="mdim" id="mDim" viewBox="0 0 1600 893" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
    <line id="dimL" x1="280" y1="690" x2="1320" y2="690"/>
    <line class="tick" id="dimT1" x1="1320" y1="674" x2="1320" y2="706"/><line class="tick" id="dimT2" x1="280" y1="674" x2="280" y2="706"/>
    <text id="dimTx" x="800" y="672" text-anchor="middle">פארק אוחיון, פתח תקווה · כ־5,000 מ״ר</text>
   </svg></div></div>
  <div class="pl p-near"><img class="mv" id="pNear" src="${A}assets/hero/near.webp" alt="" aria-hidden="true"></div>
  <div class="p-panel panel" id="panel">
   ${PANEL}
  </div>
 </div>
</section>

<div class="ticker" aria-label="WIPARK כבר 14 שנים בכל הארץ: תל אביב, פתח תקווה, אילת, ראשון לציון, חולון, רמת גן"><div class="tk-row" aria-hidden="true"><span>תל אביב</span><i>✦</i><span>פתח תקווה</span><i>✦</i><span>אילת</span><i>✦</i><span>ראשון לציון</span><i>✦</i><span>חולון</span><i>✦</i><span>רמת גן</span><i>✦</i><span>כבר 14 שנים</span><i>✦</i><span>מעל 2 מיליון מבקרים</span><i>✦</i><span>פארק האקסטרים הגדול בישראל</span><i>✦</i><span>תל אביב</span><i>✦</i><span>פתח תקווה</span><i>✦</i><span>אילת</span><i>✦</i><span>ראשון לציון</span><i>✦</i><span>חולון</span><i>✦</i><span>רמת גן</span><i>✦</i><span>כבר 14 שנים</span><i>✦</i><span>מעל 2 מיליון מבקרים</span><i>✦</i><span>פארק האקסטרים הגדול בישראל</span><i>✦</i></div></div>

<section class="scale sheet" aria-labelledby="hScale">
 <img class="vposter" id="loopPoster" src="${img('loop-16x9.jpg')}" alt="" aria-hidden="true">
 <video id="loop" muted loop playsinline preload="none" aria-hidden="true"></video>
 <div class="veil"></div>
 <div class="wrap">
  <div class="intro in">
   <h2 class="d" id="hScale">${SCALE_H}</h2>
   <p>${SCALE_P}</p>
  </div>
  <div class="measures">
   ${M1}
   <div class="m in"><div class="bl"></div><div class="v ltr" data-count="3000">3,000</div><div class="k">משתתפים בו־זמנית</div></div>
   <div class="m in"><div class="bl"></div><div class="v"><span class="ltr"><span data-count="20">20</span>+</span></div><div class="k">מתקני ענק שמהם מרכיבים את הפארק שלכם</div></div>
   <div class="m in"><div class="bl"></div><div class="v">2 מיליון+</div><div class="k">מבקרים בפארקים שלנו עד היום</div></div>
  </div>
 </div>
</section>

<section class="act proof" id="proof" data-span="1.5" aria-labelledby="hProof">
 <div class="stage">
  <div class="ph" id="proofPh"><img src="${img('petah-tikva-yellow-course-drone.jpg')}" alt="המסלולים הצהובים של WIPARK והקהל בפארק אוחיון בפתח תקווה, צילום רחפן" loading="lazy"></div>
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
  <p class="lede in">שני מודלים, אותו פארק: בשיתוף עם העירייה בפארק העירוני, או כאירוע בהיכל עם מכירת כרטיסים פתוחה לקהל.</p>
  <div class="vgrid">
   <figure class="vn v1 in"><img src="${img('venue-tlv-heichal-shlomo.jpg')}" alt="פארק WIPARK בהיכל קבוצת שלמה בתל אביב" loading="lazy"><figcaption>תל אביב, היכל קבוצת שלמה<small>מקורה וממוזג</small></figcaption></figure>
   <figure class="vn v2 in"><img src="${img('venue-rishon-beit-maccabi-crop.jpg')}" alt="פארק WIPARK בהיכל בית מכבי בראשון לציון" loading="lazy"><figcaption>ראשון לציון, היכל בית מכבי<small>כ־<span class="ltr">1,500</span> מ״ר, כולל זירת לגו וג׳ימבורי</small></figcaption></figure>
   <figure class="vn v3 in"><img src="${img('venue-ramat-gan-stadium.jpg')}" alt="מסלול הנינג׳ה של WIPARK באצטדיון רמת גן" loading="lazy"><figcaption>אצטדיון רמת גן<small>מסלול הנינג׳ה לאורך מסלול הריצה</small></figcaption></figure>
   <figure class="vn v4 in"><img src="${img('venue-tlv-hangar-11.jpg')}" alt="פארק WIPARK בהאנגר 11 בנמל תל אביב" loading="lazy"><figcaption>תל אביב, האנגר 11<small>פארק מקורה בלב הנמל</small></figcaption></figure>
   <figure class="vn v5 in"><img src="${img('venue-holon-toto.jpg')}" alt="פארק WIPARK בהיכל הטוטו בחולון" loading="lazy"><figcaption>חולון, היכל הטוטו<small>פארק מקורה על מגרש ההיכל</small></figcaption></figure>
   <figure class="vn v6 in"><img src="${img('venue-eilat-terminal-park.jpg')}" alt="פארק WIPARK בטרמינל פארק באילת, מול הים" loading="lazy" style="object-position:50% 72%"><figcaption><i class="vt mu">בשיתוף עיריית אילת</i>אילת, טרמינל פארק<small>פארק אקסטרים מול הים</small></figcaption></figure>
   <figure class="vn v7 in"><img src="${img('hero-ohayon-park.jpg')}" alt="פארק WIPARK בפארק אוחיון בפתח תקווה" loading="lazy" style="object-position:50% 70%"><figcaption><i class="vt mu">בשיתוף עיריית פתח תקווה</i>פתח תקווה, פארק אוחיון<small>כ־<span class="ltr">5,000</span> מ״ר בפארק העירוני</small></figcaption></figure>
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
     <div><b class="ltr">20+</b><span>מתקני ענק מתנפחים ומסלולי אקסטרים</span></div>
     <div><b class="ltr">14</b><span>שנים של אקסטרים</span></div>
     <div><b>2 מיליון+</b><span>מבקרים בפארקים שלנו עד היום</span></div>
    </div>
   </div>
   <div class="colr" id="colA">
    <img src="${img('meah-meter-ninja-drone.jpg')}" alt="מסלול נינג׳ה ארוך בצורת U, מלמעלה" loading="lazy">
    <img class="wide" src="${img('castle-punch-drone.jpg')}" alt="טירה מתנפחת ומתקן אגרוף מסתובב" loading="lazy">
    <img src="${img('lego-toddlers-drone.jpg')}" alt="מתחם לגו וג׳ימבורי לקטנטנים" loading="lazy" style="object-position:50% 72%">
   </div>
   <div class="colr" id="colB">
    <img class="wide" src="${img('double-course-drone.jpg')}" alt="מסלול מכשולים כפול באדום, שחור ולבן" loading="lazy">
    <img src="${img('climbing-wall.jpg')}" alt="ילדה מטפסת על קיר טיפוס מתנפח בגובה 7 מטרים" loading="lazy" style="object-position:58% 50%">
    <img class="wide" src="${img('petah-tikva-yellow-course-drone.jpg')}" alt="מסלולים צהובים ענקיים מלמעלה" loading="lazy">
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

${HOME ? `<section class="aud sheet" id="park" aria-labelledby="hAud">
 <div class="wrap">
  <h2 class="d in" id="hAud">מה מחכה לכם בפארק</h2>
  <p class="lede in">מתנפחי ענק ומסלולי אקסטרים בסגנון Wipeout, לכל המשפחה. ספורט, אתגר, אוכל טוב ובילוי, במתחם מקורה וממוזג או בפארק פתוח, לפי העונה.</p>
  <div class="feat">
   <div class="ft in"><b class="d">מסלולי אקסטרים</b><span>מסלולי מכשולים כמו בטלוויזיה: קורות, מנהרות זחילה, משטחי קפיצה, מגלשות ענק וקירות טיפוס.</span></div>
   <div class="ft in"><b class="d">ג׳ימבורי לקטנטנים</b><span>מתחם מושקע ונפרד לפעוטות, מגיל שנתיים.</span></div>
   <div class="ft in"><b class="d">מתחם לגו</b><span>אוהל לגו צבעוני ליצירה ולבנייה, הפסקה רגועה בין מתקן למתקן.</span></div>
   <div class="ft in"><b class="d">מתחם אוכל</b><span>אוכל טוב במקום, כדי שאפשר יהיה להישאר לכל הסבב.</span></div>
  </div>
  <div class="info in">
   <b class="d">לפני שמגיעים</b>
   <ul>
    <li>הכניסה בסבבים של שעתיים</li>
    <li>מומלץ לגילאי <span class="ltr">3–12</span>, ומתאים לכל המשפחה</li>
    <li>כל ילד מגיל שנתיים צריך כרטיס</li>
    <li>אין כניסה עם עגלות. יש מקום לחנות אותן בכניסה</li>
   </ul>
  </div>
  <div class="audg">
   <a class="audc in" href="${U.kaytana}">
    <img src="${img('lego-toddlers-drone.jpg')}" alt="" loading="lazy" style="object-position:50% 70%">
    <span class="audt"><b class="d">קייטנות וקבוצות</b><span>קבוצה של מעל <span class="ltr">15</span> משתתפים? תאמו ביקור מראש.</span><em>להרשמה לקייטנות</em></span>
   </a>
   <div class="audc tix in">
    <img src="${img('double-course-drone.jpg')}" alt="" loading="lazy">
    <span class="audt"><b class="d">כרטיסים</b><span>מכירת הכרטיסים לפארק הבא תיפתח בקרוב, ממש כאן.</span>${TIX('btn-red', 'לרכישת כרטיסים')}</span>
   </div>
  </div>
 </div>
</section>` : `<section class="act split" id="split" data-span="3.4" aria-labelledby="hSplitA">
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
    <p class="readout" aria-live="polite"><b class="ltr" id="roRides">6</b><span>מתקני ענק נכנסים לשטח הזה, עם 2 מטרים לפחות ביניהם</span></p>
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
   <img id="realImg" src="${img('hero-ohayon-park.jpg')}" alt="">
   <div class="shade"></div>
   <div class="rt" id="realTxt">
    <p class="d">זה כבר לא שרטוט.<br>זה פארק.</p>
    <p>ככה נראה <span class="ltr">5,000</span> מ״ר של WIPARK בפארק אוחיון בפתח תקווה. עד <span class="ltr">3,000</span> משתתפים בו־זמנית, ובסוף האירוע אנחנו מפרקים ומשאירים את השטח נקי.</p>
   </div>
  </div>
  <div class="divider" id="divider" aria-hidden="true"><i></i></div>
 </div>
</section>`}

<section class="fin sheet" id="contact" aria-labelledby="hFin">
 <img class="fin-bg" src="${img('meah-meter-ninja-drone.jpg')}" alt="" aria-hidden="true" loading="lazy">
 <div class="wrap in">
  <img class="fin-logo" src="${img('wipark-logo.webp')}" alt="WIPARK" width="900" height="345" loading="lazy">
  <h2 class="d" id="hFin">הפארק הבא בדרך.</h2>
  <p>מכירת הכרטיסים תיפתח בקרוב.</p>
  <div class="acts">${TIX('btn-red', 'לרכישת כרטיסים')}<a class="btn btn-wa wa" href="https://wa.me/${PHONE_INTL}" target="_blank" rel="noopener">דברו איתנו בוואטסאפ</a></div>
  <nav class="fin-tabs"><a href="${U.kaytana}">קייטנות וקבוצות</a><a href="${U.tarbut}">למנהלי תרבות ורשויות</a><a href="tel:+${PHONE_INTL}" class="ltr">050-266-8089</a><a href="/negishut/">הצהרת נגישות</a></nav>
 </div>
</section>
</main>
<footer>
 <div class="wrap"><img src="${img('wipark-logo.webp')}" alt="WIPARK" width="900" height="345" loading="lazy"><span>WIPARK · <a href="tel:+${PHONE_INTL}" class="ltr">050-266-8089</a> · <a href="/negishut/">הצהרת נגישות</a></span></div>
</footer>
<nav class="mbar" aria-label="פעולות מהירות">${HOME ? TIX('btn-red', 'כרטיסים') : '<a class="btn btn-red" href="#contact" data-jump>קבלו הצעה</a>'}<a class="btn btn-wa wa" href="https://wa.me/${PHONE_INTL}" target="_blank" rel="noopener">וואטסאפ</a></nav>`;
}


/* ===== HOME PAGE ===== */
/* Logo entrance (Ido, logo.js): inflate with squash & stretch, then a shine masked to the logo's own pixels.
   The logo file is never changed: only transforms and an overlay masked by the same file. */
const LOGO_CSS = `
.wp-logo{position:relative;display:inline-block;line-height:0;isolation:isolate;vertical-align:middle}
.wp-logo>img{display:block;width:100%;height:auto;transform-origin:50% 82%;backface-visibility:hidden}
.wp-logo[data-wp-state="pending"]>img{opacity:0}
.wp-logo__shine{position:absolute;inset:0;pointer-events:none;opacity:0;background:linear-gradient(105deg,rgba(255,255,255,0) 36%,rgba(255,255,255,.35) 45%,rgba(255,255,255,.95) 50%,rgba(255,255,255,.35) 55%,rgba(255,255,255,0) 64%) no-repeat;background-size:300% 100%;background-position:100% 0;-webkit-mask:var(--wp-logo-src) center/100% 100% no-repeat;mask:var(--wp-logo-src) center/100% 100% no-repeat}
.wp-logo__spark{position:absolute;left:88%;top:6%;width:9%;aspect-ratio:1;pointer-events:none;opacity:0;transform:translate(-50%,-50%) scale(0)}
.wp-logo__spark::before{content:"";position:absolute;inset:0;background:#fff;clip-path:polygon(50% 0,58% 42%,100% 50%,58% 58%,50% 100%,42% 58%,0 50%,42% 42%);filter:drop-shadow(0 0 6px #fff)}
@media (prefers-reduced-motion:reduce){.wp-logo__shine,.wp-logo__spark{display:none}}`;
function animateLogo(img, opts) {
  opts = opts || {}; const delay = opts.delay || 0;
  if (!img) return Promise.resolve();
  const wrap = img.parentElement;
  if (typeof img.animate !== 'function') { wrap.removeAttribute('data-wp-state'); return Promise.resolve(); }
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    wrap.removeAttribute('data-wp-state');
    return img.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, delay, fill: 'backwards' }).finished.catch(() => {});
  }
  wrap.setAttribute('data-wp-state', 'pending');
  wrap.style.setProperty('--wp-logo-src', 'url("' + (img.currentSrc || img.src).replace(/"/g, '%22') + '")');
  const layer = cls => { let e = wrap.querySelector(':scope>.' + cls); if (!e) { e = document.createElement('span'); e.className = cls; e.setAttribute('aria-hidden', 'true'); wrap.appendChild(e); } return e; };
  const shine = layer('wp-logo__shine'), spark = layer('wp-logo__spark');
  const ready = (img.complete && img.naturalWidth) ? Promise.resolve() : (img.decode ? img.decode().catch(() => {}) : new Promise(r => { img.addEventListener('load', r, { once: true }); img.addEventListener('error', r, { once: true }); }));
  return ready.then(() => {
    wrap.removeAttribute('data-wp-state');
    const pop = 'cubic-bezier(.2,.9,.3,1)';
    const a1 = img.animate([
      { offset: 0, opacity: 0, transform: 'translateY(18%) scale(.32,.12)', easing: pop },
      { offset: .16, opacity: 1, transform: 'translateY(6%) scale(.7,.55)', easing: pop },
      { offset: .38, transform: 'translateY(-4%) scale(1.13,.9)', easing: 'ease-in-out' },
      { offset: .54, transform: 'translateY(1%) scale(.94,1.08)', easing: 'ease-in-out' },
      { offset: .70, transform: 'translateY(-1%) scale(1.04,.97)', easing: 'ease-in-out' },
      { offset: .85, transform: 'translateY(0) scale(.99,1.01)', easing: 'ease-out' },
      { offset: 1, opacity: 1, transform: 'none' }], { duration: 1000, delay, fill: 'backwards' });
    const a2 = shine.animate([{ opacity: 0, backgroundPosition: '100% 0' }, { opacity: 1, offset: .15 }, { opacity: 1, offset: .8 }, { opacity: 0, backgroundPosition: '0% 0' }],
      { duration: 600, delay: delay + 850, easing: 'cubic-bezier(.45,0,.25,1)', fill: 'both' });
    const a3 = spark.animate([{ opacity: 0, transform: 'translate(-50%,-50%) scale(0) rotate(0deg)' }, { opacity: 1, transform: 'translate(-50%,-50%) scale(1) rotate(45deg)', offset: .4 }, { opacity: 0, transform: 'translate(-50%,-50%) scale(0) rotate(90deg)' }],
      { duration: 250, delay: delay + 1250, easing: 'ease-out', fill: 'both' });
    return Promise.all([a1.finished, a2.finished, a3.finished]).catch(() => {}).then(() => { a2.cancel(); a3.cancel(); });
  });
}

/* "The dive" (Yuval, yuval.js): a drone camera falls from the sky through the real logo, between real WIPARK
   rides cut from drone photos, and lands over the ninja course, whose open frame holds the h1.
   Home changes: no yellow (no yellow ride, no grid – a navy space with blue and red light), the logo is
   wrapped for the inflate entrance, anchor() tells the page where the logo sits on the first frame. */
const WOW_CSS = `
:host{all:initial;display:block;position:absolute;inset:0;overflow:hidden;contain:strict;background:#070B22}
canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.o{position:absolute;left:0;top:0;transform-origin:50% 50%;will-change:transform,opacity;pointer-events:none;backface-visibility:hidden}
.o img{display:block;width:100%;height:auto;user-select:none;-webkit-user-drag:none}
.lg img{filter:drop-shadow(0 18px 26px rgba(3,6,24,.45))}
.glow{position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse 60% 55% at 50% 50%,rgba(28,94,162,0),rgba(7,11,34,.55) 100%)}` + LOGO_CSS;
const W_ASPECT = { logo: 345 / 900, double: 665 / 1234, ninja: 784 / 1056, candy: 517 / 521 };
/* the drone banks while it dives, so the ninja course lands square to the screen and its open frame holds the h1 */
const W_YAW_END = -38;
const W_PADW = { double: 1234, ninja: 1056, candy: 521 };
const W_LAYOUT = {
  wide: { ref: [1440, 900], endW: .74, items: [
    { k: 'ninja', x: -350, y: 205, w: 400, h: 150 },
    { k: 'double', x: 370, y: -205, w: 420, h: 300 },
    { k: 'candy', x: 430, y: 235, w: 205, h: 470 },
    { k: 'logo', x: 0, y: -40, w: 700, h: 640 }] },
  tall: { ref: [390, 844], endW: 1.18, items: [
    { k: 'double', x: 20, y: -250, w: 250, h: 300 },
    { k: 'candy', x: 110, y: 255, w: 140, h: 470 },
    { k: 'ninja', x: -55, y: 345, w: 270, h: 150 },
    { k: 'logo', x: 0, y: -75, w: 340, h: 640 }] }
};
const SALE_VIDEO = 'assets/home/sale-16x9.mp4', SALE_POSTER = 'assets/home/sale-16x9.jpg';
const HOME_WA = 'היי WIPARK, אשמח לשמוע על הפארק הבא';
const HOME_NTF = 'היי WIPARK, אשמח לעדכון כשמכירת הכרטיסים לפארק הבא נפתחת';
const HOME_GOV = 'היי WIPARK, אני מרשות מקומית ורוצה לשמוע על פארק אצלנו.';
const HOME_KAY = 'היי, אני מנהל/ת קייטנה ורוצה לתאם ביקור ב־WIPARK.';
const HCSS = LOGO_CSS + `
.hm{background:var(--deep);color:#fff}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.hm :focus-visible{outline:3px solid #fff;outline-offset:3px}
.hm .btn.off{opacity:1;cursor:default;pointer-events:none;background:rgba(236,19,50,.16);color:#fff;border:2px solid rgba(255,255,255,.55);box-shadow:none}
.hm .btn.off i{background:#fff;color:var(--navy);font-weight:800}
.hm .btn-wa svg,.hm .btn-ntf svg{width:22px;height:22px;flex:none}
/* bar: small logo (after the big one is gone) + tickets */
.hbar{position:fixed;top:0;inset-inline:0;z-index:90;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:14px clamp(16px,3vw,40px);background:linear-gradient(rgba(7,11,34,.6),rgba(7,11,34,0));transition:background-color .3s}
.hbar.solid{background:rgba(7,11,34,.9);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px)}
.hbar a[data-top]{display:flex;align-items:center;min-height:44px}
.hbar .lg{display:block;height:42px;width:auto;opacity:0;visibility:hidden;transition:opacity .3s,visibility .3s}.hbar.solid .lg{opacity:1;visibility:visible}
.hbar .btn{min-height:44px;padding:0 20px;font-size:16px}
.hb-aud{display:flex;align-items:center;gap:6px 26px;white-space:nowrap}
.hb-aud a:not(.btn){display:inline-flex;align-items:center;min-height:44px;color:#fff;font:800 16px/1 var(--ft);text-decoration:none;border-bottom:2px solid transparent;text-shadow:0 1px 8px rgba(3,6,24,.8)}
.hb-aud a:not(.btn):hover{border-bottom-color:var(--red)}
/* 1. the dive */
.h-act{position:relative}
.h-stage{position:sticky;top:0;height:100vh;height:100svh;overflow:hidden}
.hh-bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;will-change:transform}
.hh-shade{position:absolute;inset:0;z-index:2;background:radial-gradient(ellipse 60% 45% at 50% 45%,rgba(7,11,34,.62),rgba(7,11,34,.2) 75%),linear-gradient(rgba(7,11,34,.55),rgba(7,11,34,.15) 35%,rgba(7,11,34,.35) 70%,#070B22)}
.hh-c{position:absolute;z-index:5;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:clamp(14px,2.4vh,26px);padding:70px 20px 40px;will-change:transform,opacity}
.hh-logo{width:min(820px,82vw,calc(62vh * 2.6))}
.hh-logo img{filter:drop-shadow(0 18px 40px rgba(3,6,24,.6))}
.hh-c .h-cap{position:static;top:auto;visibility:visible}/* the H1 stays in the accessibility tree after the opening fades; the chooser and logo are hidden with it */.hh-c .h-cap::before{display:none}
.h-cap{position:absolute;z-index:5;left:0;right:0;top:62%;display:flex;flex-direction:column;align-items:center;gap:12px;padding:0 20px;text-align:center;will-change:opacity,transform}
.h-cap::before{content:"";position:absolute;z-index:-1;inset:-30px 8% -36px;background:radial-gradient(closest-side,rgba(7,11,34,.72),rgba(7,11,34,0));pointer-events:none}
.h-kick{font:800 clamp(17px,1.5vw,22px)/1.2 var(--ft);color:#fff;text-shadow:0 2px 14px rgba(3,6,24,.9)}
.h-kick .ltr{display:inline}
.h-val{margin:0;font:800 clamp(22px,min(3.4vw,4.6vh),44px)/1.18 var(--ft);color:#fff;text-align:center;text-wrap:balance;text-shadow:0 2px 18px rgba(3,6,24,.95),0 1px 3px rgba(3,6,24,.8)}
.h-val span{display:block}
.h-sub span{display:inline-block}
.h-sub{margin:0;font:600 clamp(15px,1.25vw,19px)/1.4 var(--ft);color:#fff;text-align:center;text-wrap:balance;text-shadow:0 2px 12px rgba(3,6,24,.95)}
.h-who{width:min(1000px,100%);display:flex;flex-direction:column;align-items:center;gap:8px}
.h-who-l{margin:0;font:800 clamp(16px,1.3vw,19px)/1.2 var(--ft);color:#fff;text-shadow:0 2px 12px rgba(3,6,24,.95)}
.h-auds{width:100%;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.h-aud{position:relative;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;gap:3px;min-height:64px;padding:9px 44px 9px 16px;padding-inline:18px 44px;border-radius:16px;background:rgba(7,11,34,.78);border:1.5px solid rgba(255,255,255,.6);color:#fff;text-decoration:none;text-align:start;box-shadow:0 10px 30px rgba(3,6,24,.35);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);transition:background-color .15s,border-color .15s}
.h-aud::after{content:"";position:absolute;inset-inline-end:18px;top:50%;width:10px;height:10px;border-top:2.5px solid currentColor;border-left:2.5px solid currentColor;transform:translateY(-50%) rotate(-45deg)}
:host([dir=ltr]) .h-aud::after{transform:translateY(-50%) rotate(135deg)}
.h-aud:hover{background:rgba(16,26,68,.92);border-color:#fff}
.h-aud b{font:800 clamp(17px,1.35vw,20px)/1.2 var(--ft)}
.h-aud-s{font:600 clamp(14px,1.05vw,16px)/1.25 var(--ft);color:#E6EAF7}
.h-aud .hp{display:inline-block;vertical-align:1px;font:700 11px/1 var(--ft);font-style:normal;color:var(--navy);background:#fff;border-radius:99px;padding:3px 7px;margin-inline-start:4px;white-space:nowrap}
:host([dir=ltr]) .h-val{font-size:clamp(20px,min(3vw,4.2vh),40px)}
.h-title{position:absolute;z-index:6;left:0;right:0;top:50%;transform:translateY(-50%);text-align:center;padding:0 20px;opacity:0;pointer-events:none}
.h-title::before{content:"";position:absolute;z-index:-1;inset:-14% 12%;background:radial-gradient(closest-side,rgba(7,11,34,.7),rgba(7,11,34,0));pointer-events:none}
.h-title .d{margin:0;font-size:clamp(52px,min(8vw,13vh),136px);line-height:.86;color:#fff;text-shadow:0 8px 40px rgba(7,11,34,.85),0 2px 6px rgba(7,11,34,.6)}
.h-title .d span{display:block}.h-title .d em{display:block;font-style:normal;color:var(--red);text-shadow:0 8px 40px rgba(7,11,34,.9),0 0 2px rgba(7,11,34,.9)}
/* 2. one running band */
.hband{position:relative;overflow:hidden;background:var(--deep);padding:clamp(56px,9vh,96px) 0}
.hb-strip{position:relative;width:110%;margin-inline:-5%;transform:rotate(-2.2deg);background:var(--red);box-shadow:0 18px 50px rgba(236,19,50,.25);overflow:hidden}
.hb-track{display:flex;width:max-content;animation:hbRun 46s linear infinite;will-change:transform}
.hb-run{display:flex;align-items:center;flex:none}
.hb-run>span{font:700 clamp(44px,6.4vw,96px)/1.18 var(--fd);color:#fff;white-space:nowrap;padding:6px 0 0}
.hb-run i{flex:none;width:clamp(34px,3.4vw,52px);height:clamp(14px,1.3vw,20px);border-radius:99px;background:#fff;margin:0 clamp(22px,2.6vw,40px)}
@keyframes hbRun{from{transform:translateX(0)}to{transform:translateX(50%)}}
/* 3. one sentence, one picture */
.hwhat{background:#F4F6FC;color:var(--navy);padding:clamp(90px,14vh,150px) 0;overflow:hidden}
.hw-grid{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:clamp(32px,5vw,80px);align-items:center}
.hw-grid h2{font-size:clamp(56px,6.6vw,112px);line-height:.9}
.hw-grid h2 span{display:block}.hw-grid h2 em{display:block;font-style:normal;color:var(--red);margin-top:.18em}
.hw-win{position:relative;aspect-ratio:16/10;border-radius:999px;overflow:hidden;background:var(--navy);box-shadow:0 30px 70px rgba(16,26,68,.25),inset 0 0 0 6px rgba(255,255,255,.6);transform-origin:50% 60%}
.hw-win img{position:absolute;left:0;top:-8%;width:100%;height:116%;object-fit:cover;will-change:transform}
.hw-win::after{content:"";position:absolute;inset:0;border-radius:inherit;box-shadow:inset 0 0 0 6px rgba(255,255,255,.55),inset 0 -40px 60px rgba(7,11,34,.18);pointer-events:none}
/* 4. the sales video, no title */
.hvid{position:relative;height:100vh;height:100svh;min-height:420px;overflow:hidden;background:var(--deep)}
.hvid video{position:absolute;inset:0;width:100%;height:100%}
.hv-loop{object-fit:cover}
.hv-sale{object-fit:contain;background:#000;z-index:3}
.hv-shade{position:absolute;inset:0;z-index:1;background:radial-gradient(ellipse at 50% 50%,rgba(7,11,34,.35),rgba(7,11,34,.78));pointer-events:none}
.hv-play{position:absolute;z-index:2;inset:0;margin:auto;width:max-content;height:max-content;display:flex;flex-direction:column;align-items:center;gap:18px;background:none;border:0;padding:12px;cursor:pointer;color:#fff;font:800 clamp(18px,1.6vw,22px)/1 var(--ft)}
.hv-circle{display:grid;place-items:center;width:clamp(104px,10vw,148px);aspect-ratio:1;border-radius:50%;background:var(--red);box-shadow:0 0 0 10px rgba(236,19,50,.22),0 22px 60px rgba(0,0,0,.45);transition:transform .2s ease-out,box-shadow .2s ease-out}
.hv-circle svg{width:38%;height:38%;margin-inline-start:-8%}
.hv-play:hover .hv-circle{transform:scale(1.06);box-shadow:0 0 0 16px rgba(236,19,50,.25),0 22px 60px rgba(0,0,0,.45)}
.hv-lbl{display:inline-flex;align-items:center;gap:10px;text-shadow:0 2px 14px rgba(3,6,24,.9)}.hv-lbl svg{width:22px;height:22px}
.hvid.on .hv-play,.hvid.on .hv-shade{display:none}
.hvid.on .hv-sale{top:72px;height:calc(100% - 72px)}
/* 5. the next park */
.hfin{position:relative;overflow:hidden;background:radial-gradient(ellipse 70% 60% at 50% 35%,#16235A,var(--navy) 55%,var(--deep));text-align:center;padding:clamp(110px,18vh,190px) 0 clamp(100px,15vh,160px)}
.hf-logo{width:min(440px,72vw)}
.hfin h2{font-size:clamp(64px,9vw,150px);line-height:.86;margin:28px 0 40px}
.hfin h2 span{display:block}.hfin h2 em{display:block;font-style:normal;color:var(--red)}
.hf-acts{display:flex;flex-wrap:wrap;gap:14px;justify-content:center}
/* footer */
.hfoot{background:var(--deep);color:var(--soft);padding:56px 0 48px;border-top:1px solid rgba(195,202,230,.14)}
.hfoot .wrap{display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:20px 40px}
.hfoot img{width:150px;height:auto}
.hft-links{display:flex;flex-wrap:wrap;gap:10px 28px;font:700 16px var(--ft)}
.hft-links a{display:inline-block;color:#fff;text-decoration:none;border-bottom:1px solid rgba(255,255,255,.3);padding:14px 0 5px}.hft-links a:hover{border-bottom-color:#fff}
.hft-soc{display:flex;gap:12px}
.hft-soc a{display:grid;place-items:center;width:46px;height:46px;border-radius:50%;border:1.5px solid rgba(255,255,255,.35);color:#fff;transition:background .2s}.hft-soc a:hover{background:rgba(255,255,255,.12)}
.hft-soc svg{width:22px;height:22px}
.hft-by{grid-column:1/-1;font-size:15px;color:var(--soft)}
/* 3b. what awaits you: three real photos */
.hrides{background:#F4F6FC;color:var(--navy);padding:0 0 clamp(90px,14vh,150px)}
.hrides h2,.hven h2{font-size:clamp(56px,6.6vw,112px);line-height:.9;margin:0 0 clamp(28px,4vh,48px)}
.hrides h2 span,.hven h2 span{display:block}.hrides h2 em,.hven h2 em{display:block;font-style:normal;color:var(--red)}
.hr-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(16px,2vw,28px)}
.hr-card{margin:0;background:#fff;border-radius:28px;overflow:hidden;box-shadow:0 24px 60px rgba(16,26,68,.14)}
.hr-card img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover}
.hr-card.tod img{object-position:50% 55%}
.hr-card figcaption{padding:20px 22px 26px;display:flex;flex-direction:column;gap:8px}
.hr-card b{font:700 clamp(30px,2.6vw,40px)/1 var(--fd);color:var(--navy)}
.hr-card span{font:400 17px/1.45 var(--ft);color:var(--mute)}
.hr-card span .ltr{display:inline;font:inherit;color:inherit}.hr-card b .ltr{display:inline;font-family:var(--ft);font-weight:800;font-size:.82em;color:inherit}
/* 3c. where we've been */
.hven{background:var(--deep);color:#fff;padding:clamp(90px,14vh,150px) 0}
.hv-sub{font:400 clamp(17px,1.4vw,20px)/1.5 var(--ft);color:var(--soft);margin:-18px 0 clamp(28px,4vh,44px)}
.hv-grid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.hv-grid li{position:relative;border-radius:22px;overflow:hidden;aspect-ratio:4/3;background:var(--navy)}
.hv-grid li.wide{grid-column:span 2;aspect-ratio:auto}
.hv-grid img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.hv-grid li::after{content:"";position:absolute;inset:0;background:linear-gradient(rgba(7,11,34,0) 45%,rgba(7,11,34,.85))}
.hv-grid b{position:absolute;z-index:1;inset-inline:16px;bottom:14px;font:800 clamp(15px,1.2vw,18px)/1.25 var(--ft);color:#fff}
@media (max-width:820px){.hr-grid{grid-template-columns:1fr;gap:14px}.hr-card{display:grid;grid-template-columns:42% 1fr;align-items:center;border-radius:22px}.hr-card img{aspect-ratio:1/1;height:100%}.hr-card figcaption{padding:14px 16px;gap:6px}.hr-card b{font-size:26px}.hr-card span{font-size:15px;line-height:1.4}.hv-grid{grid-template-columns:1fr 1fr}.hv-grid li.wide{grid-column:span 2;aspect-ratio:16/9}}
/* phone: fixed bottom bar with both buttons */
.hmb{display:none}
@media (max-width:820px){
  .hvid.on .hv-sale{top:56px;height:calc(100% - 56px)}
  .hbar{padding:10px 14px}.hbar .lg{height:36px}.hbar .btn.off,.hbar .btn-red,.hbar .hb-aud{display:none}
  .hmb{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:95;gap:10px;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:rgba(7,11,34,.95);border-top:1px solid rgba(255,255,255,.1);transform:translateY(110%);transition:transform .3s ease-out}
  .hmb.show{transform:none}
  .hmb .btn{flex:1;min-height:50px;padding:0 12px;font-size:16px}
  .hh-c{padding:64px 16px 18px;gap:clamp(8px,1.6vh,16px)}
  .hh-logo{width:min(82vw,calc(17vh * 2.6))}
  .h-cap{gap:6px}
  .h-val{font-size:clamp(21px,6vw,26px);line-height:1.2}
  .h-sub{font-size:15px}
  .h-auds{grid-template-columns:1fr;grid-auto-rows:1fr;gap:8px;max-width:440px}
  :host([dir=ltr]) .h-val{font-size:clamp(19px,5.3vw,23px)}
  .h-aud{min-height:58px;padding-block:7px}
  .hw-grid{grid-template-columns:1fr;gap:34px}
  .hw-win{order:-1;aspect-ratio:16/10;border-radius:999px;margin-inline:-4px}
  .hw-win img{top:-4%;height:108%}
  .hf-acts{flex-direction:column;align-items:stretch;max-width:420px;margin:0 auto}
  .hfoot{padding-bottom:calc(110px + env(safe-area-inset-bottom))}
  .hfoot .wrap{grid-template-columns:1fr;justify-items:start}
}
@media (max-height:500px) and (pointer:coarse){
  .hbar{padding:8px 14px}.hbar .lg{height:34px}.hbar .btn.off,.hbar .btn-red,.hbar .hb-aud{display:none}
  .hmb{display:flex;justify-content:center;position:fixed;left:0;right:0;bottom:0;z-index:95;gap:10px;padding:6px max(12px,env(safe-area-inset-right)) calc(6px + env(safe-area-inset-bottom)) max(12px,env(safe-area-inset-left));background:rgba(7,11,34,.95);border-top:1px solid rgba(255,255,255,.1);transform:translateY(110%);transition:transform .3s ease-out}
  .hmb.show{transform:none}.hmb-g{flex:0 1 720px}.hmb .btn{min-height:44px;font-size:15px}
  .hvid.on .hv-sale{top:50px;height:calc(100% - 50px)}
  .hfoot{padding-bottom:calc(80px + env(safe-area-inset-bottom))}
}
/* three audiences, the safety line, the venues call */
.hm [hidden]{display:none!important}
.hmb-g{display:flex;flex:1;gap:8px;align-items:center}
.hmb .hmb-cta{flex:1 1 auto;white-space:normal;text-align:center;line-height:1.15;padding:4px 12px}
.hmb .hmb-cta svg{display:none}
.hmb .hmb-cta{font-size:15px}
.hmb .hmb-wa{flex:0 0 auto;padding:0 12px;gap:5px;font-size:15px}
.hmb .hmb-wa svg{width:20px;height:20px}
.hmb .hmb-a{background:rgba(255,255,255,.08);color:#fff;border:1.5px solid rgba(255,255,255,.55);padding:0 8px}
.hmb .hmb-a:hover{background:rgba(255,255,255,.16)}
.hmb-sw{flex:none;min-height:44px;min-width:44px;padding:0 4px;background:none;border:0;color:#fff;font:700 14px/1 var(--ft);text-decoration:underline;text-underline-offset:4px;cursor:pointer}
.haud{background:var(--deep);color:#fff;padding:clamp(70px,11vh,120px) 0}
.haud h2{font-size:clamp(56px,6.6vw,112px);line-height:.9;margin:0 0 clamp(28px,4vh,48px)}
.ha-grid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(16px,2vw,28px)}
.ha-card{display:flex;flex-direction:column;background:#fff;color:var(--navy);border-radius:28px;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.3)}
.ha-card img{display:block;width:100%;height:auto;aspect-ratio:16/10;object-fit:cover}
.ha-b{flex:1;display:flex;flex-direction:column;gap:12px;padding:22px 22px 26px}
.ha-b h3{margin:0;font:700 clamp(30px,2.6vw,40px)/1 var(--fd);color:var(--navy)}
.ha-b ul{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:8px}
.ha-b li{position:relative;padding-inline-start:18px;font:400 17px/1.45 var(--ft);color:var(--mute)}
.ha-b li::before{content:"";position:absolute;inset-inline-start:0;top:.6em;width:8px;height:8px;border-radius:50%;background:var(--red)}
.ha-b .ltr{display:inline}
.ha-btn{margin-top:auto;align-self:stretch;white-space:normal;text-align:center;line-height:1.15;padding:8px 20px}
.ha-btn svg,.hf-btn svg{width:22px;height:22px;flex:none}
.hr-cta{display:flex;justify-content:center;margin-top:clamp(28px,4vh,44px)}
.hr-cta .btn svg{width:22px;height:22px}
.hsafe{background:var(--navy);color:#fff;padding:clamp(56px,9vh,96px) 0}
.hsafe h2{font-size:clamp(48px,5.4vw,88px);line-height:.9;margin:0 0 clamp(22px,3vh,36px)}
.hsf-list{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px 24px}
.hsf-list li{display:flex;align-items:center;gap:12px;font:700 clamp(17px,1.4vw,21px)/1.35 var(--ft)}
.hsf-list svg{flex:none;width:34px;height:34px;padding:6px;border-radius:50%;background:var(--red);color:#fff}
.hsf-list .ltr{display:inline}
.hv-cta{margin:clamp(24px,3.5vh,36px) 0 0;font:800 clamp(18px,1.5vw,22px)/1.4 var(--ft)}
.hv-cta a{display:inline-block;padding:10px 0 6px;color:#fff;text-decoration:none;border-bottom:2px solid var(--red)}
.hv-cta a:hover{border-bottom-color:#fff}
.hv-cta a::after{content:" ←";color:var(--red)}
:host([dir=ltr]) .hv-cta a::after{content:" →"}
.hf-acts .hf-btn{flex:1 1 0;max-width:340px;white-space:normal;text-align:center;line-height:1.15;padding:8px 22px}
@media (max-width:820px){
  .ha-grid,.hsf-list{grid-template-columns:1fr}
  .ha-b{padding:18px 20px 22px}.ha-b h3{font-size:30px}.ha-b li{font-size:16px}
  .hf-acts .hf-btn{max-width:none;flex:none}
}
/* numbers */
.hstats{background:var(--red);color:#fff;padding:clamp(56px,9vh,96px) 0;overflow:hidden}
.hs-grid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px}
.hs-item{display:flex;flex-direction:column;gap:8px;border-inline-start:3px solid rgba(255,255,255,.45);padding-inline-start:18px}
.hs-item b{font:700 clamp(58px,6vw,104px)/.9 var(--fd);letter-spacing:.01em}
.hs-item span{font:700 clamp(15px,1.25vw,19px)/1.35 var(--ft);color:#fff}
/* motion: things arrive as you scroll */
.rv{opacity:0;transform:translateY(46px);transition:opacity .7s ease-out,transform .9s cubic-bezier(.2,.8,.3,1)}
.rv.in{opacity:1;transform:none}
.hv-grid li.rv img{transform:scale(1.18);transition:transform 1.8s cubic-bezier(.2,.8,.3,1)}.hv-grid li.rv.in img{transform:none}
@media (max-width:820px){
  .hwhat{padding:64px 0 52px}
  .hr-grid{display:block}
  .hr-card{display:block;position:static;margin:0 0 22px;border-radius:26px;transform-origin:50% 0;box-shadow:0 -8px 40px rgba(16,26,68,.2);will-change:transform}
  .hr-card img{aspect-ratio:4/3;height:auto}
  .hr-card figcaption{padding:18px 20px 24px;gap:8px}.hr-card b{font-size:30px}.hr-card span{font-size:16px}
  .hrides{padding-bottom:70px}
}
@media (max-width:820px) and (min-height:600px){
  .hr-card{position:sticky;top:calc(72px + var(--i,0) * 18px)}
  .hs-grid{grid-template-columns:1fr 1fr;gap:34px 18px}
  .hs-item b{font-size:64px}
  .hven{padding:80px 0}
}
@media (max-height:500px) and (min-aspect-ratio:1/1){
  .hh-c{padding:52px max(20px,env(safe-area-inset-right)) 14px max(20px,env(safe-area-inset-left));gap:6px}
  .hh-logo{width:min(280px,calc(17vh * 2.6))}
  .h-cap{gap:4px}.h-cap::before{inset:-10px 15% -14px}
  .h-kick{font-size:15px}.h-val{font-size:20px}.h-val span{display:inline}.h-sub{font-size:14px}
  .h-who{gap:4px}.h-who-l{font-size:15px}.h-auds{grid-template-columns:repeat(3,minmax(0,1fr));grid-auto-rows:auto;gap:8px;max-width:none}
  .h-aud{padding-inline:12px 30px}.h-aud::after{inset-inline-end:12px;width:8px;height:8px}
  .h-aud{min-height:52px;padding-block:6px}.h-aud b{font-size:16px}.h-aud-s{font-size:13px}
}
@media (prefers-reduced-motion:reduce){
  .h-title{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);opacity:1}
  .hb-track{animation:none}.hb-strip{transform:none;width:auto;margin:0}
  .hr-card{position:static}
  .hbar,.hbar .lg,.hmb,.hv-circle{transition:none}
}
`;
const ICON = {
  bell: '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/></svg>',
  wa: '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.1 5.1 0 0 0 1.1 2.7 11.7 11.7 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></svg>',
  ig: '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1.1" fill="currentColor" stroke="none"/></svg>',
  fb: '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M13.6 22v-8.1h2.7l.4-3.2h-3.1V8.7c0-.9.3-1.5 1.6-1.5h1.7V4.3a22 22 0 0 0-2.5-.1c-2.5 0-4.2 1.5-4.2 4.3v2.3H7.4v3.2h2.8V22z"/></svg>',
  tt: '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M16.7 2h-3.3v13.2a2.8 2.8 0 1 1-2.8-2.8c.3 0 .6 0 .8.1V9.1a6.2 6.2 0 1 0 5.3 6.1V8.6a7.9 7.9 0 0 0 4.6 1.5V6.8a4.6 4.6 0 0 1-4.6-4.8z"/></svg>',
  play: '<svg viewBox="0 0 24 24" aria-hidden="true" fill="#fff"><path d="M6 3.5v17a1 1 0 0 0 1.5.9l13.2-8.5a1 1 0 0 0 0-1.7L7.5 2.6A1 1 0 0 0 6 3.5z"/></svg>',
  snd: '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9.5v5h4l5 4v-13l-5 4H4z" fill="currentColor"/><path d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/></svg>'
};

/* English home: same page, translated strings, left-to-right */
const HOME_EN = [
  /* three audiences (longest first: toEnglish replaces in order) */
  [encodeURIComponent('היי WIPARK, אני מרשות מקומית ורוצה לשמוע על פארק אצלנו.'), encodeURIComponent("Hi WIPARK, I'm with a municipality and would like to hear about a park in our city.")],
  [encodeURIComponent('היי, אני מנהל/ת קייטנה ורוצה לתאם ביקור ב־WIPARK.'), encodeURIComponent('Hi, I run a summer camp and would like to arrange a visit to WIPARK.')],
  ['<span>פארק אקסטרים מתנפח שלם,</span> <span>למשפחות, לרשויות ולקייטנות.</span>', '<span>A whole inflatable extreme park,</span> <span>for families, municipalities and summer camps.</span>'],
  ['<span>מתקני ענק לגדולים, מתחם לקטנטנים.</span> <span>בכל שנה במקום אחר.</span>', '<span>Giant rides for big kids, a zone for little ones.</span> <span>Somewhere new every year.</span>'],
  ['aria-label="בחרו מי אתם"', 'aria-label="Choose who you are"'],
  ['>אני…</p>', '>I&#39;m a…</p>'],
  ['<b>משפחה</b><span class="h-aud-s">כרטיסים בקרוב · עדכון בוואטסאפ</span>', '<b>Family</b><span class="h-aud-s">Tickets soon · Get a WhatsApp update</span>'],
  ['<b>משפחה</b><span class="h-aud-s">כרטיסים</span>', '<b>Family</b><span class="h-aud-s">Tickets</span>'],
  ['<b>רשות או <span aria-hidden="true">מנהל/ת</span><span class="sr">מנהל או מנהלת</span> תרבות</b><span class="h-aud-s">פארק שלם בשטח שלכם</span>', '<b>Municipality or culture manager</b><span class="h-aud-s">A whole park on your site <i class="hp">Hebrew page</i></span>'],
  ['<b>קייטנה או קבוצה</b><span class="h-aud-s">שריינו מקומות מראש</span>', '<b>Summer camp or group</b><span class="h-aud-s">Book your spots early <i class="hp">Hebrew page</i></span>'],
  ['aria-label="למי זה מתאים"', 'aria-label="Who it&#39;s for"'],
  ['data-k="nav">למשפחות<', 'data-k="nav">Families<'], ['data-k="nav">לרשויות<', 'data-k="nav">Municipalities<'], ['data-k="nav">לקייטנות<', 'data-k="nav">Camps<'],
  ['WIPARK בשבילכם.', 'WIPARK, for you.'],
  ['<h3>למשפחות</h3>', '<h3>For families</h3>'],
  ['<li>מתקני ענק, מסלולי מכשולים, מגלשות ונינג׳ה.</li>', '<li>Giant rides, obstacle courses, slides and ninja.</li>'],
  ['<li>מתחם לקטנטנים עם זירת לגו וג׳ימבורי.</li>', '<li>A toddler zone with a Lego arena and soft play.</li>'],
  ['<li>הפארק הבא בדרך. מכירת הכרטיסים נפתחת בקרוב.</li>', '<li>The next park is on its way. Ticket sales open soon.</li>'],
  ['<h3>לרשויות ולמנהלי תרבות</h3>', '<h3>For municipalities</h3>'],
  ['<li>עד <span class="ltr">5,000</span> מ״ר של מתקני ענק, עד <span class="ltr">3,000</span> משתתפים בו־זמנית.</li>', '<li>Up to <span class="ltr">5,000</span> m² of giant rides, up to <span class="ltr">3,000</span> people at once.</li>'],
  ['<li>אתם נותנים שטח. אנחנו מביאים, מקימים, מפעילים ומפרקים.</li>', '<li>You bring the space. We bring, build, run and take it down.</li>'],
  ['<li>סדרן צמוד לכל מתקן, ביטוח ואישורים.</li>', '<li>A dedicated attendant at every ride, insurance and permits.</li>'],
  ['<h3>לקייטנות ולקבוצות</h3>', '<h3>For camps and groups</h3>'],
  ['<li>לקבוצות של מעל <span class="ltr">15</span> משתתפים.</li>', '<li>For groups of more than <span class="ltr">15</span>.</li>'],
  ['<li>צוות מפעילים וסדרן צמוד לכל מתקן.</li>', '<li>Operators on site and an attendant at every ride.</li>'],
  ['<li>שריינו מקומות מראש, ונחזור אליכם עם כל הפרטים.</li>', '<li>Book your spots early, and we&#39;ll get back to you with all the details.</li>'],
  ['data-k="card">קבלו הצעה לרשות<', 'data-k="card">Get a proposal (Hebrew page)<'],
  ['data-k="card">שריינו מקום לקבוצה<', 'data-k="card">Book a group visit (Hebrew page)<'],
  ['data-k="fin">קבלו הצעה לרשות<', 'data-k="fin">Get a proposal for your city<'],
  ['data-k="fin">שריינו מקום לקבוצה<', 'data-k="fin">Book a group visit<'],
  ['data-k="bar">קבלו הצעה לרשות<', 'data-k="bar">Get a proposal<'],
  ['data-k="bar">שריינו מקום לקבוצה<', 'data-k="bar">Book a group visit<'],
  ['data-k="bar">משפחות<', 'data-k="bar">Families<'], ['data-k="bar">רשויות<', 'data-k="bar">Cities<'], ['data-k="bar">קייטנות<', 'data-k="bar">Camps<'],
  ['aria-label="החלפה: בחירת מסלול אחר">החלפה<', 'aria-label="Switch: choose another audience">Switch<'],
  ['רוצים פארק כזה אצלכם? קבלו הצעה', 'Want a park like this in your city? Get a proposal'],
  ['בטיחות לפני הכול.', 'Safety first.'],
  ['<span><span class="ltr">2</span> מטרים לפחות בין מתקן למתקן</span>', '<span>At least <span class="ltr">2</span> metres between rides</span>'],
  ['<span>סדרן צמוד לכל מתקן</span>', '<span>A dedicated attendant at every ride</span>'],
  ['<span>ביטוח ואישורים לכל אירוע</span>', '<span>Insurance and permits for every event</span>'],
  ['alt="פארק WIPARK בפארק אוחיון בפתח תקווה, צילום רחפן"', 'alt="A WIPARK park at Ohayon Park, Petah Tikva, from a drone"'],
  ['alt="המסלולים הצהובים של WIPARK מלמעלה"', 'alt="The yellow WIPARK courses from above"'],
  ['</svg>וואטסאפ</a>', '</svg>WhatsApp</a>'],
  ['alt="מסלול נינג׳ה מתנפח ענק של WIPARK, אדום ושחור, מלמעלה"','alt="A giant red-and-black inflatable WIPARK ninja course from above"'],
  ['alt="קיר טיפוס מתנפח של WIPARK"','alt="A WIPARK inflatable climbing wall"'],
  ['alt="מתחם הקטנטנים של WIPARK עם זירת לגו וג׳ימבורי, מלמעלה"','alt="The WIPARK toddler zone with a Lego arena and soft play, from above"'],
  ['alt="מסלול מכשולים כפול ענק של WIPARK, אדום ולבן, מלמעלה"','alt="A giant red-and-white WIPARK double obstacle course from above"'],
  ['עדכנו אותי כשהמכירה נפתחת', 'Tell me when tickets go on sale'],
  ['<h2 class="sr" id="hS">WIPARK במספרים</h2>','<h2 class="sr" id="hS">WIPARK in numbers</h2>'],
  ['<span>מבקרים ביום הראשון בפארק אוחיון</span>','<span>visitors on day one at Ohayon Park</span>'],
  ['<span>מ״ר בפארק הגדול שלנו</span>','<span>m² in our biggest park</span>'],
  ['<span>מתקני ענק</span></li>','<span>giant rides</span></li>'],
  ['<span>מטרים: גובה קיר הטיפוס</span>','<span>meters: the climbing wall</span>'],
  ['<span>מה מחכה</span><em>לכם בפארק.</em>', '<span>What\'s waiting</span><em>for you.</em>'],
  ['<b>מתקני ענק</b><span>יותר מ־<span class="ltr">20</span> מתקני ענק: מסלולי מכשולים, מגלשות ונינג׳ה.</span>', '<b>Giant rides</b><span>More than <span class="ltr">20</span> giant rides: obstacle courses, slides and ninja.</span>'],
  ['<b>קיר טיפוס בגובה <span class="ltr">7</span> מטרים</b><span>לגדולים שרוצים לראות את כל הפארק מלמעלה.</span>', '<b>A <span class="ltr">7</span>-metre climbing wall</b><span>For big kids who want to see the whole park from the top.</span>'],
  ['<b>מתחם לקטנטנים</b><span>מתחם משלהם, עם זירת לגו וג׳ימבורי.</span>', '<b>A toddler zone</b><span>Their own area, with a Lego arena and a soft play zone.</span>'],
  ['<span>איפה</span><em>כבר היינו.</em>', '<span>Where</span><em>we\'ve been.</em>'],
  ['בפארקים עירוניים, בהיכלים ובאצטדיונים בכל הארץ.', 'City parks, arenas and stadiums all over Israel.'],
  ['<b>פארק אוחיון, פתח תקווה</b>', '<b>Ohayon Park, Petah Tikva</b>'], ['<b>אצטדיון רמת גן</b>', '<b>Ramat Gan Stadium</b>'],
  ['<b>היכל קבוצת שלמה, תל אביב</b>', '<b>Shlomo Group Arena, Tel Aviv</b>'], ['<b>היכל בית מכבי, ראשון לציון</b>', '<b>Beit Maccabi Arena, Rishon LeZion</b>'],
  ['<b>האנגר 11, נמל תל אביב</b>', '<b>Hangar 11, Tel Aviv Port</b>'], ['<b>היכל הטוטו, חולון</b>', '<b>Toto Arena, Holon</b>'], ['<b>טרמינל פארק, אילת</b>', '<b>Terminal Park, Eilat</b>'],
  ['כבר 14 שנים · מעל 2 מיליון מבקרים · בכל שנה במקום אחר', '14 years · Over 2 million visitors · Somewhere new every year'],
  ['מסלול מכשולים כפול ענק של WIPARK, אדום ולבן, מלמעלה', 'WIPARK giant red and white double obstacle course, from above'],
  ['WIPARK – פארק האקסטרים הגדול בישראל', 'WIPARK – Israel&#39;s biggest extreme park'],
  ['פארק האקסטרים המתנפח הגדול בישראל', 'Israel&#39;s biggest inflatable extreme park'],
  ['מכירת הכרטיסים נפתחת בקרוב', 'Ticket sales open soon'],
  ['מכירת הכרטיסים תיפתח בקרוב', 'Ticket sales open soon'],
  ['בכל שנה – במקום אחר בארץ.', 'Every year – somewhere new in Israel.'],
  ['בכל שנה במקום אחר', 'Somewhere new every year'],
  ['<span>פארק האקסטרים</span><em>הגדול בישראל.</em>', '<span>Israel&#39;s biggest</span><em>extreme park.</em>'],
  ['<span>מתקני ענק לגדולים,</span><span>מתחם לקטנטנים.</span>', '<span>Giant rides for big kids,</span><span>a zone for little ones.</span>'],
  ['<span>הפארק הבא</span><em>בדרך.</em>', '<span>The next park</span><em>is on its way.</em>'],
  [' שנים</p>', ' years</p>'],
  ['מעל 2 מיליון מבקרים', 'Over 2 million visitors'],
  ['דברו איתנו בוואטסאפ', 'Talk to us on WhatsApp'],
  ['קייטנות וקבוצות', 'Camps &amp; groups'],
  ['הצהרת נגישות', 'Accessibility statement'],
  ['למנהלי תרבות', 'For municipalities'],
  ['לראש העמוד', 'back to top'],
  ['סרטון WIPARK', 'WIPARK video'],
  ['צפו בסרטון', 'Watch the video'],
  ['עוד באתר', 'More'],
  ['פעולות מהירות', 'Quick actions'],
  ['באינסטגרם', 'on Instagram'], ['בפייסבוק', 'on Facebook'], ['בטיקטוק', 'on TikTok'],
  ['כרטיסים', 'Tickets'], ['בקרוב', 'Soon'], ['מאז ', 'Since '],
  [encodeURIComponent('היי WIPARK, אשמח לעדכון כשמכירת הכרטיסים לפארק הבא נפתחת'), encodeURIComponent('Hi WIPARK, please let me know when tickets for the next park go on sale')],
  [encodeURIComponent('היי WIPARK, אשמח לשמוע על הפארק הבא'), encodeURIComponent('Hi WIPARK, I would love to hear about the next park')],
  ['כבר <span class="ltr">14</span> שנים', '<span class="ltr">14</span> years'],
  ['כבר 14 שנים', '14 years'],
  ['<span class="ltr">14</span> שנים', '<span class="ltr">14</span> years'],
  ['שנים של אקסטרים', 'years of extreme'],
];
function toEnglish(h) { HOME_EN.forEach(([a, b]) => { h = h.split(a).join(b); }); return h; }

function homeHtml(A, U, TIX) {
  const logo = A + 'assets/web/wipark-logo.webp', H = A + 'assets/home/', W = A + 'assets/web/';
  const waUrl = t => 'https://wa.me/' + PHONE_INTL + '?text=' + encodeURIComponent(t);
  const wa = waUrl(HOME_WA), ntf = waUrl(HOME_NTF);
  /* three audiences: where each one goes */
  const GOV = A + 'tarbut/', KAY = A + 'kaytana/', GOV_CTA = GOV + '#contact', KAY_CTA = KAY + '#kform';
  const NTF = (cls, k) => TICKETS_URL ? `<a class="btn ${cls}" href="${TICKETS_URL}" target="_blank" rel="noopener" data-aud="fam"${k ? ' data-k="' + k + '"' : ''}>כרטיסים</a>` : `<a class="btn ${cls} btn-ntf" href="${ntf}" target="_blank" rel="noopener" data-aud="fam"${k ? ' data-k="' + k + '"' : ''}>${ICON.bell}עדכנו אותי כשהמכירה נפתחת</a>`;
  const famHero = TICKETS_URL
    ? `<a class="h-aud" href="${TICKETS_URL}" target="_blank" rel="noopener" data-aud="fam"><b>משפחה</b><span class="h-aud-s">כרטיסים</span></a>`
    : `<a class="h-aud" href="#hFam" data-to="hFam" data-aud="fam"><b>משפחה</b><span class="h-aud-s">כרטיסים בקרוב · עדכון בוואטסאפ</span></a>`;
  const band = '<div class="hb-run"><span>כבר <span class="ltr">14</span> שנים</span><i></i><span>מעל 2 מיליון מבקרים</span><i></i><span>בכל שנה במקום אחר</span><i></i></div>';
  const srcset = (f, ws) => ws.map(w => `${W}${f}-${w}.webp ${w}w`).join(', ');
  const check = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
  return `<div class="hm" id="top">
<header class="hbar" id="hbar">
 <a href="#top" data-top aria-label="WIPARK, לראש העמוד"><img class="lg" src="${logo}" alt="WIPARK" width="900" height="345"></a>
 <nav class="hb-aud" aria-label="למי זה מתאים"><a href="#hFam" data-to="hFam" data-aud="fam" data-k="nav">למשפחות</a><a href="${GOV}" hreflang="he" data-aud="gov" data-k="nav">לרשויות</a><a href="${KAY}" hreflang="he" data-aud="kay" data-k="nav">לקייטנות</a>${TICKETS_URL ? TIX('btn-red', 'כרטיסים') : ''}</nav>
</header>
<main>
<section class="h-act" id="hHero" aria-labelledby="hH1">
 <div class="h-stage" id="hStage">
  <video class="hh-bg" id="hhBg" muted loop playsinline autoplay preload="auto" aria-hidden="true"></video>
  <div class="hh-shade" id="hhShade"></div>
  <div class="hh-c" id="hhC">
  <span class="wp-logo hh-logo"><img id="hhLogo" src="${logo}" alt="WIPARK" width="900" height="345" fetchpriority="high"></span>
  <div class="h-cap" id="hCap">
   <span class="sr">WIPARK – פארק האקסטרים המתנפח הגדול בישראל</span>
   <p class="h-kick">כבר <span class="ltr">14</span> שנים · מעל 2 מיליון מבקרים</p>
   <h1 class="h-val" id="hH1"><span>פארק אקסטרים מתנפח שלם,</span> <span>למשפחות, לרשויות ולקייטנות.</span></h1>
   <p class="h-sub"><span>מתקני ענק לגדולים, מתחם לקטנטנים.</span> <span>בכל שנה במקום אחר.</span></p>
  </div>
  <nav class="h-who" aria-label="בחרו מי אתם">
   <p class="h-who-l" aria-hidden="true">אני…</p>
   <div class="h-auds">
    ${famHero}
    <a class="h-aud" href="${GOV}" hreflang="he" data-aud="gov"><b>רשות או <span aria-hidden="true">מנהל/ת</span><span class="sr">מנהל או מנהלת</span> תרבות</b><span class="h-aud-s">פארק שלם בשטח שלכם</span></a>
    <a class="h-aud" href="${KAY}" hreflang="he" data-aud="kay"><b>קייטנה או קבוצה</b><span class="h-aud-s">שריינו מקומות מראש</span></a>
   </div>
  </nav>
  </div>
  <div class="h-title" id="hT"><p class="d"><span>פארק האקסטרים</span><em>הגדול בישראל.</em></p></div>
 </div>
</section>
<section class="hband" aria-label="כבר 14 שנים · מעל 2 מיליון מבקרים · בכל שנה במקום אחר">
 <div class="hb-strip"><div class="hb-track" aria-hidden="true">${band}${band}${band}${band}</div></div>
</section>
<section class="haud" id="hAud" aria-labelledby="hA">
 <div class="wrap">
  <h2 class="d" id="hA">WIPARK בשבילכם.</h2>
  <ul class="ha-grid">
   <li class="ha-card"><img src="${W}lego-toddlers-drone.jpg" srcset="${srcset('lego-toddlers-drone', [480, 800, 1200])}" sizes="(max-width:820px) 92vw, 31vw" alt="מתחם הקטנטנים של WIPARK עם זירת לגו וג׳ימבורי, מלמעלה" width="1200" height="900" loading="lazy" decoding="async">
    <div class="ha-b"><h3>למשפחות</h3><ul><li>מתקני ענק, מסלולי מכשולים, מגלשות ונינג׳ה.</li><li>מתחם לקטנטנים עם זירת לגו וג׳ימבורי.</li><li>הפארק הבא בדרך. מכירת הכרטיסים נפתחת בקרוב.</li></ul>${NTF('btn-red ha-btn', 'card')}</div></li>
   <li class="ha-card"><img src="${W}hero-ohayon-park.jpg" srcset="${srcset('hero-ohayon-park', [480, 800, 1200])}" sizes="(max-width:820px) 92vw, 31vw" alt="פארק WIPARK בפארק אוחיון בפתח תקווה, צילום רחפן" width="1600" height="893" loading="lazy" decoding="async">
    <div class="ha-b"><h3>לרשויות ולמנהלי תרבות</h3><ul><li>עד <span class="ltr">5,000</span> מ״ר של מתקני ענק, עד <span class="ltr">3,000</span> משתתפים בו־זמנית.</li><li>אתם נותנים שטח. אנחנו מביאים, מקימים, מפעילים ומפרקים.</li><li>סדרן צמוד לכל מתקן, ביטוח ואישורים.</li></ul><a class="btn btn-red ha-btn" href="${GOV_CTA}" hreflang="he" data-aud="gov" data-k="card">קבלו הצעה לרשות</a></div></li>
   <li class="ha-card"><img src="${W}petah-tikva-yellow-course-drone.jpg" alt="המסלולים הצהובים של WIPARK מלמעלה" width="1200" height="900" loading="lazy" decoding="async">
    <div class="ha-b"><h3>לקייטנות ולקבוצות</h3><ul><li>לקבוצות של מעל <span class="ltr">15</span> משתתפים.</li><li>צוות מפעילים וסדרן צמוד לכל מתקן.</li><li>שריינו מקומות מראש, ונחזור אליכם עם כל הפרטים.</li></ul><a class="btn btn-red ha-btn" href="${KAY_CTA}" hreflang="he" data-aud="kay" data-k="card">שריינו מקום לקבוצה</a></div></li>
  </ul>
 </div>
</section>
<section class="hwhat" id="hFam" aria-labelledby="hW">
 <div class="wrap hw-grid">
  <h2 class="d" id="hW"><span>מתקני ענק לגדולים,</span><span>מתחם לקטנטנים.</span><em>בכל שנה – במקום אחר בארץ.</em></h2>
  <figure class="hw-win" id="hwWin"><img src="${H}double-course.jpg" srcset="${H}double-course-480.webp 480w, ${H}double-course-800.webp 800w, ${H}double-course-1200.webp 1200w" sizes="(max-width:820px) 100vw, 55vw" alt="מסלול מכשולים כפול ענק של WIPARK, אדום ולבן, מלמעלה" width="1280" height="720" loading="lazy" decoding="async"></figure>
 </div>
</section>
<section class="hrides" aria-labelledby="hR">
 <div class="wrap">
  <h2 class="d" id="hR"><span>מה מחכה</span><em>לכם בפארק.</em></h2>
  <div class="hr-grid">
   <figure class="hr-card" style="--i:0"><img src="${A}assets/web/meah-meter-ninja-drone.jpg" srcset="${A}assets/web/meah-meter-ninja-drone-480.webp 480w, ${A}assets/web/meah-meter-ninja-drone-800.webp 800w, ${A}assets/web/meah-meter-ninja-drone-1200.webp 1200w" sizes="(max-width:820px) 92vw, 31vw" alt="מסלול נינג׳ה מתנפח ענק של WIPARK, אדום ושחור, מלמעלה" width="1200" height="900" loading="lazy" decoding="async"><figcaption><b>מתקני ענק</b><span>יותר מ־<span class="ltr">20</span> מתקני ענק: מסלולי מכשולים, מגלשות ונינג׳ה.</span></figcaption></figure>
   <figure class="hr-card" style="--i:1"><img src="${A}assets/web/climbing-wall.jpg" srcset="${A}assets/web/climbing-wall-480.webp 480w, ${A}assets/web/climbing-wall-800.webp 800w, ${A}assets/web/climbing-wall-1200.webp 1200w" sizes="(max-width:820px) 92vw, 31vw" alt="קיר טיפוס מתנפח של WIPARK" width="1280" height="720" loading="lazy" decoding="async"><figcaption><b>קיר טיפוס בגובה <span class="ltr">7</span> מטרים</b><span>לגדולים שרוצים לראות את כל הפארק מלמעלה.</span></figcaption></figure>
   <figure class="hr-card tod" style="--i:2"><img src="${A}assets/web/lego-toddlers-drone.jpg" srcset="${A}assets/web/lego-toddlers-drone-480.webp 480w, ${A}assets/web/lego-toddlers-drone-800.webp 800w, ${A}assets/web/lego-toddlers-drone-1200.webp 1200w" sizes="(max-width:820px) 92vw, 31vw" alt="מתחם הקטנטנים של WIPARK עם זירת לגו וג׳ימבורי, מלמעלה" width="1200" height="900" loading="lazy" decoding="async"><figcaption><b>מתחם לקטנטנים</b><span>מתחם משלהם, עם זירת לגו וג׳ימבורי.</span></figcaption></figure>
  </div>
  <div class="hr-cta">${NTF('btn-red', '')}</div>
 </div>
</section>
<section class="hstats" aria-labelledby="hS">
 <div class="wrap">
  <h2 class="sr" id="hS">WIPARK במספרים</h2>
  <ul class="hs-grid">
   <li class="hs-item"><b class="ltr" data-n="4600">4,600</b><span>מבקרים ביום הראשון בפארק אוחיון</span></li>
   <li class="hs-item"><b class="ltr" data-n="5000">5,000</b><span>מ״ר בפארק הגדול שלנו</span></li>
   <li class="hs-item"><b class="ltr" data-n="20" data-s="+">20+</b><span>מתקני ענק</span></li>
   <li class="hs-item"><b class="ltr" data-n="7">7</b><span>מטרים: גובה קיר הטיפוס</span></li>
  </ul>
 </div>
</section>
<section class="hsafe" id="hSafe" aria-labelledby="hSf">
 <div class="wrap">
  <h2 class="d" id="hSf">בטיחות לפני הכול.</h2>
  <ul class="hsf-list">
   <li>${check}<span><span class="ltr">2</span> מטרים לפחות בין מתקן למתקן</span></li>
   <li>${check}<span>סדרן צמוד לכל מתקן</span></li>
   <li>${check}<span>ביטוח ואישורים לכל אירוע</span></li>
  </ul>
 </div>
</section>
<section class="hven" aria-labelledby="hV">
 <div class="wrap">
  <h2 class="d" id="hV"><span>איפה</span><em>כבר היינו.</em></h2>
  <p class="hv-sub">בפארקים עירוניים, בהיכלים ובאצטדיונים בכל הארץ.</p>
  <ul class="hv-grid">
   <li><img src="${A}assets/web/hero-ohayon-park.jpg" srcset="${A}assets/web/hero-ohayon-park-480.webp 480w, ${A}assets/web/hero-ohayon-park-800.webp 800w, ${A}assets/web/hero-ohayon-park-1200.webp 1200w" sizes="(max-width:820px) 46vw, 24vw" alt="" loading="lazy" decoding="async"><b>פארק אוחיון, פתח תקווה</b></li>
   <li><img src="${A}assets/web/venue-ramat-gan-stadium.jpg" srcset="${A}assets/web/venue-ramat-gan-stadium-480.webp 480w, ${A}assets/web/venue-ramat-gan-stadium-800.webp 800w, ${A}assets/web/venue-ramat-gan-stadium-1200.webp 1200w" sizes="(max-width:820px) 46vw, 24vw" alt="" loading="lazy" decoding="async"><b>אצטדיון רמת גן</b></li>
   <li><img src="${A}assets/web/venue-tlv-heichal-shlomo.jpg" srcset="${A}assets/web/venue-tlv-heichal-shlomo-480.webp 480w, ${A}assets/web/venue-tlv-heichal-shlomo-800.webp 800w, ${A}assets/web/venue-tlv-heichal-shlomo-1200.webp 1200w" sizes="(max-width:820px) 46vw, 24vw" alt="" loading="lazy" decoding="async"><b>היכל קבוצת שלמה, תל אביב</b></li>
   <li><img src="${A}assets/web/venue-rishon-beit-maccabi-crop.jpg" srcset="${A}assets/web/venue-rishon-beit-maccabi-crop-480.webp 480w, ${A}assets/web/venue-rishon-beit-maccabi-crop-800.webp 800w, ${A}assets/web/venue-rishon-beit-maccabi-crop-1200.webp 1200w" sizes="(max-width:820px) 46vw, 24vw" alt="" loading="lazy" decoding="async"><b>היכל בית מכבי, ראשון לציון</b></li>
   <li><img src="${A}assets/web/venue-tlv-hangar-11.jpg" srcset="${A}assets/web/venue-tlv-hangar-11-480.webp 480w, ${A}assets/web/venue-tlv-hangar-11-800.webp 800w, ${A}assets/web/venue-tlv-hangar-11-1200.webp 1200w" sizes="(max-width:820px) 46vw, 24vw" alt="" loading="lazy" decoding="async"><b>האנגר 11, נמל תל אביב</b></li>
   <li><img src="${A}assets/web/venue-holon-toto.jpg" srcset="${A}assets/web/venue-holon-toto-480.webp 480w, ${A}assets/web/venue-holon-toto-800.webp 800w, ${A}assets/web/venue-holon-toto-1200.webp 1200w" sizes="(max-width:820px) 46vw, 24vw" alt="" loading="lazy" decoding="async"><b>היכל הטוטו, חולון</b></li>
   <li class="wide"><img src="${A}assets/web/venue-eilat-terminal-park.jpg" srcset="${A}assets/web/venue-eilat-terminal-park-480.webp 480w, ${A}assets/web/venue-eilat-terminal-park-800.webp 800w" sizes="(max-width:820px) 92vw, 48vw" alt="" loading="lazy" decoding="async"><b>טרמינל פארק, אילת</b></li>
  </ul>
  <p class="hv-cta"><a href="${GOV_CTA}" hreflang="he" data-aud="gov">רוצים פארק כזה אצלכם? קבלו הצעה</a></p>
 </div>
</section>
<section class="hvid" id="hVideo" aria-label="סרטון WIPARK">
 <video class="hv-loop" id="hvLoop" muted loop playsinline preload="none" aria-hidden="true"></video>
 <video class="hv-sale" id="hvSale" playsinline preload="none" controls hidden></video>
 <div class="hv-shade"></div>
 <button class="hv-play" id="hvPlay" type="button"><span class="hv-circle">${ICON.play}</span><span class="hv-lbl">צפו בסרטון${ICON.snd}</span></button>
</section>
<section class="hfin" id="hFin" aria-labelledby="hF">
 <div class="wrap">
  <span class="wp-logo hf-logo"><img id="hfLogo" src="${logo}" alt="WIPARK – פארק האקסטרים הגדול בישראל" width="900" height="345" loading="lazy"></span>
  <h2 class="d" id="hF"><span>הפארק הבא</span><em>בדרך.</em></h2>
  <div class="hf-acts" id="hfActs">${NTF('btn-red hf-btn', '')}<a class="btn btn-red hf-btn" href="${GOV_CTA}" hreflang="he" data-aud="gov" data-k="fin">קבלו הצעה לרשות</a><a class="btn btn-red hf-btn" href="${KAY_CTA}" hreflang="he" data-aud="kay" data-k="fin">שריינו מקום לקבוצה</a></div>
 </div>
</section>
</main>
<footer class="hfoot">
 <div class="wrap">
  <img src="${logo}" alt="WIPARK" width="900" height="345" loading="lazy">
  <nav class="hft-links" aria-label="עוד באתר"><a href="${U.kaytana}">קייטנות וקבוצות</a><a href="${U.tarbut}">למנהלי תרבות</a><a href="tel:+${PHONE_INTL}" class="ltr">050-266-8089</a><a href="${wa}" target="_blank" rel="noopener">דברו איתנו בוואטסאפ</a><a href="/negishut/">הצהרת נגישות</a></nav>
  <div class="hft-soc">
   <a href="https://www.instagram.com/wipark_isr/" target="_blank" rel="noopener" aria-label="WIPARK באינסטגרם">${ICON.ig}</a>
   <a href="https://www.facebook.com/wipark.israel/" target="_blank" rel="noopener" aria-label="WIPARK בפייסבוק">${ICON.fb}</a>
   <a href="https://www.tiktok.com/@wipark_isr" target="_blank" rel="noopener" aria-label="WIPARK בטיקטוק">${ICON.tt}</a>
  </div>
  <p class="hft-by">WIPARK · <span class="ltr">14</span> שנים</p>
 </div>
</footer>
<nav class="hmb" id="hmb" aria-label="פעולות מהירות">
 <div class="hmb-g" data-g="">
  <a class="btn hmb-a" href="#hFam" data-to="hFam" data-aud="fam" data-k="bar">משפחות</a><a class="btn hmb-a" href="${GOV}" hreflang="he" data-aud="gov" data-k="bar">רשויות</a><a class="btn hmb-a" href="${KAY}" hreflang="he" data-aud="kay" data-k="bar">קייטנות</a>
 </div>
 <div class="hmb-g" data-g="fam" hidden>${NTF('btn-red hmb-cta', 'bar')}<a class="btn btn-wa hmb-wa" href="${wa}" target="_blank" rel="noopener">${ICON.wa}וואטסאפ</a><button class="hmb-sw" type="button" aria-label="החלפה: בחירת מסלול אחר">החלפה</button></div>
 <div class="hmb-g" data-g="gov" hidden><a class="btn btn-red hmb-cta" href="${GOV_CTA}" hreflang="he" data-k="bar">קבלו הצעה לרשות</a><a class="btn btn-wa hmb-wa" href="${waUrl(HOME_GOV)}" target="_blank" rel="noopener">${ICON.wa}וואטסאפ</a><button class="hmb-sw" type="button" aria-label="החלפה: בחירת מסלול אחר">החלפה</button></div>
 <div class="hmb-g" data-g="kay" hidden><a class="btn btn-red hmb-cta" href="${KAY_CTA}" hreflang="he" data-k="bar">שריינו מקום לקבוצה</a><a class="btn btn-wa hmb-wa" href="${waUrl(HOME_KAY)}" target="_blank" rel="noopener">${ICON.wa}וואטסאפ</a><button class="hmb-sw" type="button" aria-label="החלפה: בחירת מסלול אחר">החלפה</button></div>
</nav>
</div>`;
}
function setupHome(host) {
  const R = host.root, $ = s => R.querySelector(s), A = host.A, HB = A + 'assets/home/';
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), ease = t => 1 - Math.pow(1 - clamp(t, 0, 1), 3), seg = (p, a, b) => clamp((p - a) / (b - a), 0, 1);
  const hero = $('#hHero'), cap = $('#hCap'), ttl = $('#hT'), bar = $('#hbar'), mb = $('#hmb'), win = $('#hwWin'), wimg = win.querySelector('img');
  const vs = $('#hVideo'), loop = $('#hvLoop'), sale = $('#hvSale'), play = $('#hvPlay'), fin = $('#hFin'), finLogo = $('#hfLogo');
  const touch = matchMedia('(pointer:coarse)').matches;
  const offs = [];
  const on = (t, ev, f, o) => { t.addEventListener(ev, f, o); offs.push(() => t.removeEventListener(ev, f, o)); };

  /* 1. the opening: the park on video, the real logo over it */
  const hhC = $('#hhC'), hhShade = $('#hhShade');
  let hmode = '';
  const pickHero = () => {
    const m = innerWidth / innerHeight < .9 ? '9x16' : '16x9'; if (m === hmode) return; hmode = m;
    const bg = $('#hhBg'), base = m === '9x16' ? HB + 'safe-9x16' : HB + 'hero-' + m; bg.poster = base + '.jpg';
    if (!RM) { bg.src = base + '.mp4'; bg.play().catch(() => {}); }

  };
  const place = () => {};
  pickHero(); animateLogo($('#hhLogo'), { delay: 150 });
  let lastW = 0, lastH = 0;
  const size = () => {
    /* touch: ignore height-only changes from the address bar */
    if (touch && innerWidth === lastW && Math.abs(innerHeight - lastH) < 150) return;
    lastW = innerWidth; lastH = innerHeight;
    hero.style.height = (RM ? 1 : 1.7) * innerHeight + 'px';
  };
  const prog = el => { const r = el.getBoundingClientRect(), H = el.offsetHeight - innerHeight; return H > 0 ? clamp(-r.top / H, 0, 1) : 0; };

  /* links */
  R.querySelectorAll('a[data-top]').forEach(a => on(a, 'click', e => { e.preventDefault(); scrollTo({ top: 0, behavior: RM ? 'auto' : 'smooth' }); }));
  R.querySelectorAll('a[data-to]').forEach(a => on(a, 'click', e => { const t = R.getElementById(a.dataset.to); if (!t) return; e.preventDefault(); scrollTo({ top: t.getBoundingClientRect().top + scrollY, behavior: RM ? 'auto' : 'smooth' }); }));

  /* three audiences: the choice is kept for this visit, and the phone bar follows it */
  const AUD = ['fam', 'gov', 'kay'];
  let aud = '';
  try { const v = sessionStorage.getItem('wipark-aud'); if (AUD.includes(v)) aud = v; } catch (e) {}
  const setAud = (k, focus) => {
    aud = AUD.includes(k) ? k : '';
    try { if (aud) sessionStorage.setItem('wipark-aud', aud); else sessionStorage.removeItem('wipark-aud'); } catch (e) {}
    let shown = null;
    mb.querySelectorAll('.hmb-g').forEach(g => { const on = g.dataset.g === aud; g.hidden = !on; if (on) shown = g; });
    if (focus && shown) { const f = shown.querySelector('a,button'); if (f) f.focus({ preventScroll: true }); }
  };
  setAud(aud);
  R.querySelectorAll('[data-aud]').forEach(a => on(a, 'click', () => setAud(a.dataset.aud, a.closest('.hmb'))));
  R.querySelectorAll('.hmb-sw').forEach(b => on(b, 'click', () => setAud('', true)));
  /* coming back with Back: show the bar for the choice made before leaving */
  on(window, 'pageshow', e => { if (!e.persisted) return; let v = ''; try { v = sessionStorage.getItem('wipark-aud') || ''; } catch (x) {} setAud(v); });

  /* 4. the video: the loop loads only near the screen; a click plays the sales cut with sound in the same place */
  const vert = () => innerWidth / innerHeight < .9;
  let vmode = '', near = false, saleOn = false, inView = false;
  const pickLoop = () => {
    const m = vert() ? '9x16' : '16x9'; if (m === vmode) return; vmode = m;
    loop.poster = HB + 'safe-16x9.jpg';
    if (!RM) { loop.src = HB + 'safe-16x9.mp4'; if (inView && !saleOn) loop.play().catch(() => {}); }
  };
  const ioNear = new IntersectionObserver(es => { if (es[es.length - 1].isIntersecting && !near) { near = true; pickLoop(); } }, { rootMargin: '120% 0px' });
  ioNear.observe(vs);
  const ioView = new IntersectionObserver(es => {
    inView = es[es.length - 1].isIntersecting;
    if (!inView) { loop.pause(); if (saleOn && !document.fullscreenElement) sale.pause(); }
    else if (!saleOn && !RM && near) loop.play().catch(() => {});
  }, { threshold: .05 });
  ioView.observe(vs);
  const stopSale = () => { saleOn = false; vs.classList.remove('on'); sale.pause(); sale.hidden = true; if (inView && !RM) loop.play().catch(() => {}); };
  on(play, 'click', () => {
    saleOn = true; loop.pause();
    if (!sale.getAttribute('src')) { sale.poster = A + SALE_POSTER; sale.src = A + SALE_VIDEO; }
    sale.hidden = false; vs.classList.add('on'); sale.muted = false; sale.volume = 1;
    const pr = sale.play(); if (pr) pr.catch(() => {});
    if (vert() && touch) { try { if (sale.requestFullscreen) sale.requestFullscreen().catch(() => {}); else if (sale.webkitEnterFullscreen) sale.webkitEnterFullscreen(); } catch (x) {} }
    sale.focus({ preventScroll: true });
  });
  on(sale, 'ended', () => { if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); stopSale(); });

  /* 5. the logo inflates once when the last screen comes in */
  if (!RM && 'IntersectionObserver' in window) {
    finLogo.parentElement.setAttribute('data-wp-state', 'pending');
    const ioFin = new IntersectionObserver(es => { if (es[es.length - 1].isIntersecting) { ioFin.disconnect(); animateLogo(finLogo, { delay: 80 }); } }, { threshold: .35 });
    ioFin.observe(finLogo.parentElement); offs.push(() => ioFin.disconnect());
  }

  /* phone bottom bar: after the opening frame, hidden while the last screen's own buttons are on screen */
  let finOn = false;
  const ioActs = new IntersectionObserver(es => { finOn = es[es.length - 1].isIntersecting; render(); }, { threshold: 0 });
  ioActs.observe($('#hfActs'));

  /* things arrive as you scroll; the numbers count up */
  const mob = matchMedia('(max-width:820px)');
  const cards = [...R.querySelectorAll('.hr-card')];
  if (!RM && 'IntersectionObserver' in window) {
    const rvs = [...R.querySelectorAll('.hrides h2,.hven h2,.hv-sub,.hv-grid li,.hs-item,.hfin h2,.hf-acts')];
    if (!mob.matches) rvs.push(...cards);
    R.querySelectorAll('.hv-grid li').forEach((li, i) => { li.style.transitionDelay = (i % 2) * 90 + 'ms'; });
    R.querySelectorAll('.hs-item').forEach((li, i) => { li.style.transitionDelay = (i % (mob.matches ? 2 : 4)) * 110 + 'ms'; });
    cards.forEach((c, i) => { if (!mob.matches) c.style.transitionDelay = i * 110 + 'ms'; });
    rvs.forEach(el => el.classList.add('rv'));
    const count = b => {
      const n = +b.dataset.n, suf = b.dataset.s || '', t0 = performance.now(), d = n > 100 ? 1400 : 900;
      const f = t => { const k = ease((t - t0) / d), v = Math.round(n * k); b.textContent = v.toLocaleString('en-US') + (k >= 1 ? suf : ''); if (k < 1) requestAnimationFrame(f); };
      b.textContent = '0'; requestAnimationFrame(f);
    };
    const ioRv = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return; ioRv.unobserve(e.target); e.target.classList.add('in');
      const b = e.target.querySelector && e.target.querySelector('b[data-n]'); if (b) count(b);
    }), { threshold: .18, rootMargin: '0px 0px -6% 0px' });
    rvs.forEach(el => ioRv.observe(el)); offs.push(() => ioRv.disconnect());
  }
  /* the venue photos load early, so fast scrolling never shows empty cards */
  const eager = () => R.querySelectorAll('.hv-grid img,.hr-card img').forEach(i => { i.loading = 'eager'; });
  if (document.readyState === 'complete') setTimeout(eager, 600); else on(window, 'load', () => setTimeout(eager, 600));
  /* phone: the ride cards stack as you scroll; the one underneath steps back */
  const stack = () => {
    if (RM || !mob.matches) { cards.forEach(c => { c.style.transform = ''; c.style.filter = ''; }); return; }
    for (let i = 0; i < cards.length - 1; i++) {
      const a = cards[i].getBoundingClientRect(), b = cards[i + 1].getBoundingClientRect();
      const k = clamp(1 - (b.top - a.top) / a.height, 0, 1);
      cards[i].style.transform = k ? 'scale(' + (1 - .07 * k).toFixed(3) + ')' : '';
      cards[i].style.filter = k ? 'brightness(' + (1 - .3 * k).toFixed(3) + ')' : '';
    }
  };

  let winIn = false;
  const render = () => {
    stack();
    const a = RM ? 0 : prog(hero);
    if (!RM) {
      const e = ease(seg(a, 0, .5));
      hhC.style.transform = 'translateY(' + (-14 * e).toFixed(2) + 'vh) scale(' + (1 - .3 * e).toFixed(3) + ')';
      const c = seg(a, .3, .5); hhC.style.opacity = 1 - c; hhC.style.visibility = c >= 1 ? 'hidden' : '';
      hhShade.style.opacity = .9 + .1 * seg(a, .3, .7);
      const tI = ease(seg(a, .45, .75));
      ttl.style.opacity = tI; ttl.style.transform = 'translateY(calc(-50% + ' + (34 * (1 - tI)).toFixed(1) + 'px))';
    }
    const past = -hero.getBoundingClientRect().top;
    bar.classList.toggle('solid', RM ? past > innerHeight * .5 : a > .4 || past > hero.offsetHeight - innerHeight);
    mb.classList.toggle('show', past > innerHeight * .08 && !finOn);
    /* 3. the window: a small inflate on entry, then the picture drifts slowly inside it */
    const r = win.getBoundingClientRect();
    if (!RM && r.bottom > 0 && r.top < innerHeight) {
      const q = clamp((innerHeight - r.top) / (innerHeight + r.height), 0, 1);
      wimg.style.transform = 'translateY(' + ((.5 - q) * 12).toFixed(2) + '%) scale(1.04)';
      if (!winIn && r.top < innerHeight * .85) {
        winIn = true;
        if (win.animate) win.animate([{ transform: 'scale(.92,.9)' }, { transform: 'scale(1.03,1.02)', offset: .55 }, { transform: 'scale(.995,1.005)', offset: .8 }, { transform: 'none' }], { duration: 900, easing: 'cubic-bezier(.2,.8,.3,1)' });
      }
    }
  };
  let raf = 0; const onS = () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; render(); }); };
  let rt = 0; const onR = () => { size(); render(); clearTimeout(rt); rt = setTimeout(() => { pickHero(); if (near) pickLoop(); }, 200); };
  size(); render();
  on(window, 'scroll', onS, { passive: true }); on(window, 'resize', onR);
  host._off = () => { offs.forEach(f => f()); ioNear.disconnect(); ioView.disconnect(); ioActs.disconnect(); };
}

function kayHtml(A, HOME_URL) {
  const img = (f) => A + 'assets/web/' + f;
  return `
<header class="bar solid" id="bar">
 <a href="${HOME_URL}" aria-label="WIPARK, לעמוד הבית"><img class="logo" src="${img('wipark-logo.webp')}" alt="WIPARK – פארק האקסטרים הגדול בישראל" width="900" height="345"></a>
 <nav class="nav"><a class="navlink" href="${HOME_URL}">WIPARK</a><a class="navlink" href="${HOME_URL}tarbut/">למנהלי תרבות</a><a class="btn btn-red" href="#kform" data-jump>להרשמה</a></nav>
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
    const req = ['first', 'last', 'tel', 'camp', 'count'];
    req.forEach(n => f[n].removeAttribute('aria-invalid'));
    const need = req.filter(n => !String(f[n].value).trim());
    if (need.length) {
      need.forEach(n => f[n].setAttribute('aria-invalid', 'true'));
      err.textContent = 'חסרים פרטים בשדות שמסומנים באדום: שם פרטי, שם משפחה, טלפון, שם הקייטנה וכמות משתתפים.';
      f[need[0]].focus(); return;
    }
    const telOk = /^(?:\+?972|0)(?:[23489]|5\d|7\d)\d{7}$/.test(f.tel.value.replace(/[\s\-().]/g, ''));
    const mailOk = !f.email.value.trim() || /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.email.value.trim());
    const cnt = parseInt(f.count.value, 10);
    const bad = (n, m) => { f[n].setAttribute('aria-invalid', 'true'); err.textContent = m; f[n].focus(); };
    if (!telOk) return bad('tel', 'מספר הטלפון לא נראה תקין. כתבו מספר ישראלי, למשל 050-1234567.');
    if (!mailOk) return bad('email', 'כתובת האימייל לא נראית תקינה. אפשר גם להשאיר את השדה ריק.');
    if (!(cnt >= 1)) return bad('count', 'כתבו כמה משתתפים בערך יגיעו (מספר גדול מאפס).');
    err.textContent = ''; $('#ok').hidden = true;
    const d = { first: f.first.value.trim(), last: f.last.value.trim(), tel: f.tel.value.trim(), email: f.email.value.trim(), camp: f.camp.value.trim(), count: f.count.value.trim(), details: f.details.value.trim() };
    const btn = $('#send'); if (btn.disabled) return; btn.disabled = true;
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
      const msg = ['הרשמת קייטנה – WIPARK', 'שם: ' + d.first + ' ' + d.last, 'טלפון: ' + d.tel, d.email ? 'אימייל: ' + d.email : '', 'קייטנה: ' + d.camp, 'משתתפים: ' + d.count, d.details ? 'פרטים: ' + d.details : ''].filter(Boolean).join('\n');
      err.textContent = 'השליחה במייל לא הצליחה כרגע. אפשר לשלוח את אותם פרטים בוואטסאפ בלחיצה אחת: ';
      const a = document.createElement('a'); a.href = 'https://wa.me/' + PHONE_INTL + '?text=' + encodeURIComponent(msg); a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'שליחה בוואטסאפ'; a.style.cssText = 'font-weight:800;color:inherit;text-decoration:underline';
      err.appendChild(a);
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
      const top = page === 'home';
      const EN = top && (this.getAttribute('lang') || '').toLowerCase() === 'en';
      const U = EN ? { home: '#top', tarbut: '../tarbut/', kaytana: '../kaytana/' } : { home: top ? '#top' : '../', tarbut: top ? 'tarbut/' : '#top', kaytana: top ? 'kaytana/' : '../kaytana/' };
      if (top) {
        const TIX = (cls, label) => TICKETS_URL
          ? `<a class="btn ${cls}" href="${TICKETS_URL}" target="_blank" rel="noopener">${label}</a>`
          : `<span class="btn ${cls} off" role="link" aria-disabled="true" title="מכירת הכרטיסים תיפתח בקרוב">${label}<i>בקרוב</i></span>`;
        let H = homeHtml(A, U, TIX);
        if (EN) { H = toEnglish(H).replace('<div class="hm" id="top">', '<div class="hm" id="top" dir="ltr" lang="en">'); this.setAttribute('dir', 'ltr'); }
        root.innerHTML = '<style>' + CSS + '.bar,.hbar{padding-right:66px!important}' + HCSS + (EN ? ':host{direction:ltr;text-align:left}' : '') + '</style>' + H;
        setupHome(this);
      } else {
        root.innerHTML = '<style>' + CSS + '.bar,.hbar{padding-right:66px!important}' + '</style>' + html(A, page, U);
        this.setup();
      }
    }
    requestAnimationFrame(() => this.classList.add('ready'));
    /* links like tarbut/#contact: the target lives inside the shadow root, so the browser can't find it by itself */
    const jump = () => {
      let id = ''; try { id = decodeURIComponent((location.hash || '').slice(1)); } catch (e) { return; }
      const t = id && root.getElementById(id); if (!t) return;
      scrollTo({ top: Math.max(0, t.getBoundingClientRect().top + scrollY), behavior: 'auto' });
    };
    if (location.hash.length > 1) { requestAnimationFrame(jump); if (document.readyState === 'complete') setTimeout(jump, 120); else addEventListener('load', () => setTimeout(jump, 120), { once: true }); }
    addEventListener('hashchange', jump);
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
      if (!svg) { render(true); return; }
      const [W, H, G, M] = FIELDS[fsize];
      svg.textContent = ''; svg.setAttribute('viewBox', '-4 -6 ' + (W + 8) + ' ' + (H + 12));
      const g = el('g', { class: 'gridl' });
      for (let x = 5; x < W; x += 5) el('line', { x1: x, y1: 0, x2: x, y2: H }, g);
      for (let y = 5; y < H; y += 5) el('line', { x1: 0, y1: y, x2: W, y2: y }, g);
      el('rect', { class: 'ground', x: 0, y: 0, width: W, height: H });
      el('line', { class: 'dm', x1: 0, y1: -3, x2: W, y2: -3 }); el('line', { class: 'dm', x1: 0, y1: -4.2, x2: 0, y2: -1.8 }); el('line', { class: 'dm', x1: W, y1: -4.2, x2: W, y2: -1.8 });
      const t = el('text', { class: 'dmt', x: W / 2, y: H + 4.4, 'text-anchor': 'middle', direction: 'ltr' }); t.textContent = fsize.toLocaleString('en-US') + ' m²';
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
      if (split) {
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
      }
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
    $('#vframe') && $('#vframe').addEventListener('click', function () {
      const v = document.createElement('video');
      v.src = host.A + 'assets/web/full-video-720.mp4'; v.poster = host.A + 'assets/web/video-poster.jpg';
      v.controls = true; v.playsInline = true; v.autoplay = true; v.setAttribute('aria-label', 'סרטון WIPARK, דקה אחת בפארק');
      v.style.cssText = 'width:100%;aspect-ratio:16/9;border-radius:24px;background:#000';
      this.replaceWith(v); v.play().catch(() => {}); v.focus();
    });

    /* form: WhatsApp inside the click, email through FormSubmit; "קיבלנו" only on a confirmed send */
    const form = $('#form');
    if (form) {
    $('#note').textContent = LEAD_EMAIL ? 'הפרטים נשלחים אלינו במייל, ובמקביל נפתחת הודעת וואטסאפ מוכנה.' : 'הפרטים יגיעו אלינו בוואטסאפ: בלחיצה נפתחת הודעה מוכנה, ואתם שולחים.';
    form.addEventListener('submit', async ev => {
      ev.preventDefault();
      const f = form, err = $('#err');
      const need = ['name', 'org', 'tel'].filter(n => !f[n].value.trim());
      if (need.length) { err.textContent = 'כדי שנחזור אליכם, מלאו שם מלא, רשות או ארגון וטלפון.'; f[need[0]].focus(); return; }
      err.textContent = '';
      const data = { name: f.name.value.trim(), org: f.org.value.trim(), tel: f.tel.value.trim(), email: f.email.value.trim(), when: f.when.value.trim(), area: f.area.value.trim() };
      const lines = [host.getAttribute('page') === 'tarbut' ? 'היי, ראיתי אתכם בכנס ואשמח להצעה ותוכנית העמדה.' : 'היי, הגעתי מאתר WIPARK ואשמח לפרטים על אירוע.', 'שם: ' + data.name, 'רשות/ארגון: ' + data.org, 'טלפון: ' + data.tel];
      if (data.email) lines.push('אימייל: ' + data.email);
      if (data.when) lines.push('מועד: ' + data.when);
      if (data.area) lines.push('שטח: ' + data.area);
      const url = 'https://wa.me/' + PHONE_INTL + '?text=' + encodeURIComponent(lines.join('\n'));
      let win = null; try { win = window.open(url, '_blank', 'noopener'); } catch (x) {}
      const go = $('#waGo'); go.href = url; go.hidden = false;
      if (!LEAD_EMAIL) { if (!win) go.focus(); return; }
      const btn = $('#send'); btn.disabled = true;
      try {
        const r = await fetch('https://api.web3forms.com/submit', {
          method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
          body: JSON.stringify({ access_key: W3F_KEY, botcheck: !!(f.botcheck && f.botcheck.checked), from_name: 'אתר WIPARK', subject: 'פנייה חדשה מאתר WIPARK: ' + data.org,
            'שם מלא': data.name, 'רשות / ארגון': data.org, 'טלפון': data.tel, 'אימייל': data.email || '-', 'מועד': data.when || '-', 'שטח': data.area || '-', replyto: data.email || undefined })
        });
        const j = await r.json().catch(() => ({}));
        if (!r.ok || String(j.success) !== 'true') throw new Error(j.message || r.status);
        $('#ok').hidden = false; f.reset();
      } catch (x) { err.textContent = 'המייל לא נשלח. הפרטים מוכנים בוואטסאפ, או התקשרו: 050-266-8089.'; }
      btn.disabled = false;
    });
    }

    draw();
  }
}
customElements.define('wipark-scroll', WiparkScroll);
})();
