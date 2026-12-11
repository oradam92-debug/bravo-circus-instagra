/* WIPARK – small side menu on the right edge, shared by every page.
   Self-contained: its own shadow root, no dependency on the page. */
(function () {
  if (window.__wiparkMenu) return; window.__wiparkMenu = true;
  var me = document.currentScript;
  var base = me && me.src ? me.src.replace(/site-menu\.js(\?.*)?$/, '') : '/';
  var here = location.pathname;
  var rootPath = new URL(base, location.href).pathname;
  var EN = here.indexOf(rootPath + 'en/') === 0;
  var T = EN
    ? { home: 'Home', tarbut: 'For municipalities (Hebrew)', kay: 'Camps & groups (Hebrew)', neg: 'Accessibility statement (Hebrew)', wa: 'Talk to us on WhatsApp', menu: 'Menu', open: 'Open site menu', close: 'Close menu', nav: 'Site menu', lang: 'עברית', langHref: base }
    : { home: 'עמוד הבית', tarbut: 'למנהלי תרבות ורשויות', kay: 'קייטנות וקבוצות', neg: 'הצהרת נגישות', wa: 'דברו איתנו בוואטסאפ', menu: 'תפריט', open: 'פתיחת תפריט האתר', close: 'סגירת התפריט', nav: 'תפריט האתר', lang: 'English', langHref: base + 'en/' };
  var links = [
    { href: EN ? base + 'en/' : base, label: T.home, key: EN ? 'en/' : '' },
    { href: base + 'tarbut/', label: T.tarbut, key: 'tarbut/' },
    { href: base + 'kaytana/', label: T.kay, key: 'kaytana/' },
    { href: base + 'negishut/', label: T.neg, key: 'negishut/' }
  ];
  var cur = function (k) {
    return k ? here.indexOf(rootPath + k) === 0 : (here === rootPath || here === rootPath + 'index.html');
  };
  var wa = 'https://wa.me/972502668089?text=' + encodeURIComponent(EN ? 'Hi WIPARK, I would like more details' : 'היי WIPARK, אשמח לפרטים');
  var host = document.createElement('div');
  host.setAttribute('dir', 'rtl'); host.setAttribute('lang', EN ? 'en' : 'he');
  var r = host.attachShadow({ mode: 'open' });
  r.innerHTML =
    '<style>' +
    ':host{all:initial}' +
    '.tab{position:fixed;right:max(10px,env(safe-area-inset-right));top:calc(10px + env(safe-area-inset-top));z-index:2147483000;display:flex;align-items:center;justify-content:center;width:46px;height:46px;padding:0;box-sizing:border-box;border:0;border-radius:12px;background:rgba(7,11,34,.55);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);color:#fff;cursor:pointer}' +
    '.tab:hover{background:rgba(7,11,34,.8)}' +
        '.tab svg{width:24px;height:24px;flex:none}' +
    '.tab:focus-visible,.p a:focus-visible,.x:focus-visible{outline:3px solid #fff;outline-offset:2px}' +
    '.sc{position:fixed;inset:0;z-index:2147483001;background:rgba(7,11,34,.45);opacity:0;visibility:hidden;transition:opacity .25s,visibility .25s}' +
    '.p:lang(en) a{direction:ltr}.p{position:fixed;top:0;right:0;bottom:0;z-index:2147483002;width:min(300px,84vw);box-sizing:border-box;padding:22px 20px calc(22px + env(safe-area-inset-bottom));background:#101A44;color:#fff;font-family:Heebo,system-ui,sans-serif;display:flex;flex-direction:column;gap:8px;transform:translateX(105%);transition:transform .3s cubic-bezier(.2,.8,.2,1);box-shadow:-12px 0 40px rgba(0,0,0,.35)}' +
    '.p[hidden]{display:none}.open .sc{opacity:1;visibility:visible}.open .p{transform:none}' +
    '.hd{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px}' +
    '.hd b{font-size:15px;font-weight:800;letter-spacing:.04em;color:#C3CAE6}' +
    '.x{width:44px;height:44px;border:0;border-radius:12px;background:rgba(255,255,255,.08);color:#fff;font-size:22px;line-height:1;cursor:pointer}' +
    '.p a{display:flex;align-items:center;min-height:48px;padding:0 14px;border-radius:12px;color:#fff;text-decoration:none;font-size:17px;font-weight:700}' +
    '.p a:hover{background:rgba(255,255,255,.08)}' +
    '.p a[aria-current]{background:rgba(236,19,50,.18);box-shadow:inset -3px 0 0 #DE0E2C}' +
    '.p a.lang{gap:10px;margin-top:8px;border:1.5px solid rgba(255,255,255,.22)}.p a.lang svg{width:20px;height:20px}' +
    '.p a.wa{margin-top:auto;justify-content:center;background:#25D366;color:#073B1E}' +
    '@media (prefers-reduced-motion:reduce){.p,.sc{transition:none}}' +
    '@media print{.tab,.sc,.p{display:none}}' +
    '</style>' +
    '<button class="tab" type="button" aria-expanded="false" aria-controls="wpm" aria-label="' + T.open + '">' +
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>' +
    '<div class="sc" aria-hidden="true"></div>' +
    '<nav class="p" id="wpm" aria-label="' + T.nav + '" hidden>' +
    '<div class="hd"><b>WIPARK</b><button class="x" type="button" aria-label="' + T.close + '">×</button></div>' +
    links.map(function (l) { return '<a href="' + l.href + '"' + (cur(l.key) ? ' aria-current="page"' : '') + '>' + l.label + '</a>'; }).join('') +
    '<a class="lang" href="' + T.langHref + '" lang="' + (EN ? 'he' : 'en') + '"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/></svg>' + T.lang + '</a>' +
    '<a class="wa" href="' + wa + '" target="_blank" rel="noopener">' + T.wa + '</a>' +
    '</nav>';
  var wrap = document.createElement('div');
  while (r.childNodes.length > 1) wrap.appendChild(r.childNodes[1]);
  r.appendChild(wrap);
  var tab = r.querySelector('.tab'), p = r.querySelector('.p'), sc = r.querySelector('.sc'), x = r.querySelector('.x');
  var open = function (v) {
    if (v) p.hidden = false;
    requestAnimationFrame(function () { wrap.classList.toggle('open', v); });
    tab.setAttribute('aria-expanded', String(v));
    if (v) setTimeout(function () { x.focus(); }, 50); else { tab.focus(); setTimeout(function () { if (!wrap.classList.contains('open')) p.hidden = true; }, 320); }
  };
  tab.addEventListener('click', function () { open(true); });
  x.addEventListener('click', function () { open(false); });
  sc.addEventListener('click', function () { open(false); });
  r.addEventListener('keydown', function (e) {
    if (!wrap.classList.contains('open')) return;
    if (e.key === 'Escape') { open(false); return; }
    if (e.key !== 'Tab') return;
    /* keep focus inside the open menu */
    var f = [x].concat([].slice.call(p.querySelectorAll('a'))), a = r.activeElement, i = f.indexOf(a);
    if (e.shiftKey && i <= 0) { e.preventDefault(); f[f.length - 1].focus(); }
    else if (!e.shiftKey && i === f.length - 1) { e.preventDefault(); f[0].focus(); }
  });
  var add = function () { document.body.insertBefore(host, document.body.firstChild); };
  if (document.body) add(); else document.addEventListener('DOMContentLoaded', add);
})();
