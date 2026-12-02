/* קרקס בראבו, site6: page-local code. The engine (scrollcraft.js) is untouched;
   everything bespoke here reads act progress from the engine's api. */
(() => {
 'use strict';
 const D = document, H = D.documentElement;
 const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
 const WA = '972546303388';
 const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 const num = s => `<span class="num">${s}</span>`;
 const clamp01 = x => x < 0 ? 0 : x > 1 ? 1 : x;
 const smooth = x => { x = clamp01(x); return x * x * (3 - 2 * x); };

 /* ---------- productions (same data as v5.2), newest first ---------- */
 const S = {hanukkah:'חנוכה', pesach:'פסח', sukkot:'סוכות', summer:'קיץ'};
 const P = [
  ['2026_hanukkah_circus-of-dreams','2026','hanukkah','','קרקס החלומות','המופע של השנה.','#2A1546'],
  ['2025_hanukkah_lost-forest-adventures','2025','hanukkah','','הרפתקאות היער האבוד','לילי מגלה יער שבו כל ארבע העונות קורות בבת אחת, ופוגשת שומר יער מסתורי ודינוזאור ידידותי.','#16260F'],
  ['2024_hanukkah_around-the-world-suitcase','2024','hanukkah','','מסביב לעולם (עיצוב חדש)','אותו מסע כמו ב־2023, בעיצוב חדש.','#12203A'],
  ['2024_pesach_crazy-night-museum','2024','pesach','','לילה מטורף במוזיאון','הוצג בין 2021 ל־2024.','#33200F'],
  ['2023_hanukkah_around-the-world','2023','hanukkah','','מסביב לעולם','מסע בין ארצות, שהוצג עד 2025.','#10263A'],
  ['2023_pesach_jungle-games','2023','pesach','','משחקי הג׳ונגל','עלה בפסח ובסוכות 2023.','#2E2410'],
  ['2022_hanukkah_mysterious-forest','2022','hanukkah','','תעלומת היער המסתורי','','#24300F'],
  ['2021_hanukkah_circus-time','2021','hanukkah','','זמן קרקס ולילה מטורף במוזיאון','בחנוכה 2021 עלו שני מופעים: "זמן קרקס" ו"לילה מטורף במוזיאון".','#341214'],
  ['2021_sukkot_bravo-is-back','2021','sukkot','','קרקס בראבו חוזר','','#341610'],
  ['2019_hanukkah_heroes-circus','2019','hanukkah','','קרקס הגיבורים','','#341214'],
  ['2018_sukkot_circus-on-the-edge','2018','sukkot','פסח וסוכות','קרקס על הקצה','בבימוי ברנרד חזן.','#102E34'],
  ['2017_hanukkah_whole-world-circus-banner','2017','hanukkah','','כל העולם קרקס','','#26300F'],
  ['2017_hanukkah_circus-squared','2017','hanukkah','','קרקס בריבוע','','#341610'],
  ['2016_summer_dinosaur-circus','2016','summer','','קרקס הדינוזאורים','מסע מסביב לעולם, בחברת דינוזאורים.','#10263A'],
  ['2016_pesach_mongolian-ethiopian','2016','pesach','','המונגולים והפנינים השחורות','על הפוסטר: The Mongolian Khans & The Black Pearls.','#341610'],
  ['2015_sukkot_euphoria','2015','sukkot','','אופוריה','עלה בסוכות ובחנוכה 2015.','#341214'],
  ['2015_pesach_bravo-circus-banner','2015','pesach','','קרקס בראבו – תוכנית בינלאומית','סבב שעבר מגבעת ברנר ועד באר שבע.','#34101E'],
  ['2014_hanukkah_bravo-circus','2014','hanukkah','','קרקס בראבו','העונה הראשונה, וכבר אז עם סיפור: המסע של אמילי, ילדת הפלא.','#341214']
 ];
 const seas = p => p[3] || S[p[2]] || '';
 const when = p => `${seas(p)} ${p[1]}`.trim();
 const nums = t => esc(t).replace(/\d[\d,–]*\d|\d/g, m => num(m)).replace(/(^|>)([^<]+)/g, (m, g, t) => g + t.replace(/[A-Za-z][A-Za-z &;]*[A-Za-z]/g, x => `<bdi dir="ltr">${x}</bdi>`));
 const card = (p, i, opts = {}) => `<button type="button" class="pcard${opts.feat ? ' feat' : ''}" role="listitem" style="--prod:${p[6]}" data-i="${i}" aria-label="${esc(p[4])}, ${when(p)}, מבית בראבו. הגדלת הפוסטר">
  <span class="pcard__art"><img src="assets/p/thumb/${p[0]}.webp" alt="" width="600" height="849" loading="lazy" decoding="async"></span>
  <span class="pcard__meta"><span class="house">מבית בראבו</span><span class="pcard__nm"><bdi>${esc(p[4])}</bdi></span><span class="pcard__se">${seas(p)} ${num(p[1])}</span>${opts.line && p[5] ? `<span class="pline">${nums(p[5])}</span>` : ''}${opts.feat ? `<span class="extra">שחלום עולה על כל דמיון<small>ההפקה הנוכחית · בהנחיית אחינועם פורת</small></span>` : ''}</span>
 </button>`;
 const PICK = [0,1,3,5,6,7,12,13];
 const railEnd = D.querySelector('.rail__end');
 railEnd.insertAdjacentHTML('beforebegin', PICK.map(i => card(P[i], i)).join(''));
 D.getElementById('wgrid').innerHTML = P.map((p, i) => card(p, i, {feat: i === 0, line: true})).join('');

 /* ---------- lightbox (posters) ---------- */
 const lb = D.getElementById('lb'), lbImg = D.getElementById('lb-img'), lbCap = D.getElementById('lb-cap'), lbCount = D.getElementById('lb-count');
 let cur = 0, opener = null;
 const show = i => {
  cur = (i + P.length) % P.length; const p = P[cur];
  lbImg.style.opacity = 0;
  const im = new Image(); im.src = `assets/p/${p[0]}.webp`;
  const put = () => { lbImg.src = im.src; lbImg.alt = `פוסטר ${p[4]}, ${when(p)}`; lbImg.style.opacity = 1; };
  im.complete ? put() : (im.onload = put, im.onerror = put);
  lbCap.innerHTML = `<bdi>${esc(p[4])}</bdi> · ${seas(p)} ${num(p[1])}<small>${p[5] ? nums(p[5]) : 'מבית בראבו'}</small>`;
  lbCount.innerHTML = `${num(cur + 1)} מתוך ${num(P.length)}`;
 };
 D.addEventListener('click', e => {
  const b = e.target.closest('.pcard'); if (!b) return;
  opener = b; show(+b.dataset.i);
  lb.showModal ? lb.showModal() : lb.setAttribute('open', '');
 });
 D.getElementById('lb-x').onclick = () => lb.close();
 D.getElementById('lb-prev').onclick = () => show(cur - 1);
 D.getElementById('lb-next').onclick = () => show(cur + 1);
 lb.addEventListener('close', () => { opener && opener.focus({preventScroll: true}); });
 lb.addEventListener('click', e => { if (e.target === lb || e.target.id === 'lb-stage') lb.close(); });
 lb.addEventListener('keydown', e => {
  if (e.key === 'ArrowRight') { e.preventDefault(); show(cur - 1); }
  if (e.key === 'ArrowLeft') { e.preventDefault(); show(cur + 1); }
 });
 let tx = null;
 lb.addEventListener('touchstart', e => { tx = e.touches[0].clientX; }, {passive: true});
 lb.addEventListener('touchend', e => { if (tx === null) return; const dx = e.changedTouches[0].clientX - tx; if (Math.abs(dx) > 50) show(dx > 0 ? cur + 1 : cur - 1); tx = null; });

 /* ---------- form → WhatsApp (same message as v5.2) ---------- */
 const f = D.getElementById('book');
 f.addEventListener('submit', e => {
  e.preventDefault();
  const v = n => ((f.elements[n] && f.elements[n].value) || '').trim();
  const need = ['name','org','phone'].filter(n => n === 'phone' ? v('phone').replace(/\D/g, '').length < 9 : !v(n));
  ['name','org','phone'].forEach(n => { const inp = f.elements[n], bad = need.includes(n); inp.setAttribute('aria-invalid', bad ? 'true' : 'false'); D.getElementById(inp.id + '-e').hidden = !bad; });
  if (need.length) { f.elements[need[0]].focus(); return; }
  const season = (f.querySelector('input[name=season]:checked') || {}).value || '';
  const lines = [
   'הגעתי מכנס רכזי התרבות.',
   'שלום ישראל, אני רוצה לתאם הופעה של קרקס בראבו.',
   'שם: ' + v('name'), 'רשות / יישוב / מתנ״ס: ' + v('org'), 'טלפון: ' + v('phone'),
   v('hall') ? 'שם האולם: ' + v('hall') : '', v('date') ? 'תאריך משוער: ' + v('date') : '',
   v('email') ? 'מייל: ' + v('email') : '', 'עונה: ' + season
  ].filter(Boolean).join('\n');
  const url = `https://wa.me/${WA}?text=` + encodeURIComponent(lines);
  f.dataset.waUrl = url;
  const w = window.open(url, '_blank', 'noopener'); if (!w && !window.__noNav) location.href = url;
  f.querySelector('.fdone').hidden = false;
 });

 /* ---------- engine ---------- */
 const sc = window.ScrollCraft.mount(D.body);
 const actOf = el => sc.acts.find(a => a.el === el);
 const heroAct = actOf(D.getElementById('top'));
 const gateAct = actOf(D.getElementById('gate'));

 /* ---------- programme menu ---------- */
 const prog = D.getElementById('prog');
 D.getElementById('menu-open').addEventListener('click', () => prog.showModal());
 D.getElementById('menu-close').addEventListener('click', () => prog.close());
 prog.addEventListener('click', e => {
  const a = e.target.closest('a'); if (!a) return;
  const h = a.getAttribute('href'); if (!h || h[0] !== '#') { prog.close(); return; }
  e.preventDefault(); prog.close();
  requestAnimationFrame(() => { if (location.hash === h) route(); else location.hash = h; });
 });

 /* ---------- bar ---------- */
 const bar = D.getElementById('bar');
 let page = null;
 const barTick = () => bar.classList.toggle('solid', !(page && page.id === 'home' && scrollY < 40));
 addEventListener('scroll', barTick, {passive: true});

 /* ---------- routing: #world is its own page, everything else is home ---------- */
 const pages = [...D.querySelectorAll('[data-page]')];
 const route = () => {
  if (lb.open) lb.close();
  let id = decodeURIComponent(location.hash.slice(1)) || 'home';
  if (id === 'posters') id = 'world';
  let el = D.getElementById(id);
  if (!el || !el.closest('[data-page]')) el = D.getElementById('home');
  const pg = el.closest('[data-page]'), changed = pg !== page;
  pages.forEach(p => p.hidden = p !== pg);
  page = pg; D.title = pg.dataset.title;
  if (changed) sc.layout();
  if (el === pg) { scrollTo(0, 0); if (changed && pg.id === 'world') { const h = pg.querySelector('h1'); h && h.focus({preventScroll: true}); } }
  else requestAnimationFrame(() => { el.scrollIntoView({block: 'start'}); sc.read(); });
  barTick();
 };
 D.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (a && a.getAttribute('href') === location.hash) { e.preventDefault(); route(); } });
 addEventListener('hashchange', route);
 route();

 /* ---------- keyboard on pinned acts: park the act where the focused cue is open ---------- */
 D.addEventListener('focusin', e => {
  const cue = e.target.closest && e.target.closest('[data-open]'); if (!cue) return;
  const a = sc.acts.find(x => x.el.contains(cue)); if (!a || !a.pinned) return;
  if (parseFloat(getComputedStyle(cue).opacity) > 0.85) return;
  const travel = Math.max(a.height - innerHeight, 1);
  // after the engine's own focusin centring, which parks a pinned act at the wrong progress
  setTimeout(() => scrollTo({top: a.top + travel * parseFloat(cue.dataset.open), behavior: 'instant'}), 0);
 });

 /* ============ HERO: four planes at four rates ============ */
 const portal = D.getElementById('portal'), photo = D.getElementById('hero-photo'), dc = D.getElementById('dc'), dcImg = dc.querySelector('img');
 const DCN = 31, dcFrames = [];
 const loadDc = () => { if (dcFrames.length) return; for (let i = 0; i < DCN; i++) { const im = new Image(); im.decoding = 'async'; im.src = `assets/dc/dc${String(i).padStart(2, '0')}.webp`; dcFrames.push(im); } };
 if (RM) dcImg.src = `assets/dc/dc${DCN - 1}.webp`; else { if (document.readyState === 'complete') loadDc(); else addEventListener('load', loadDc); }
 let heroLast = -1;
 const heroTick = () => {
  if (RM || !heroAct) return;
  const p = heroAct.p; if (Math.abs(p - heroLast) < 0.0005) return; heroLast = p;
  const e = smooth(p);
  // near plane (brass arch + window) lifts and grows, the photo inside pushes in more slowly
  portal.style.transform = `translate3d(0,${(-7 * e).toFixed(2)}svh,0) scale(${(1 + 0.1 * e).toFixed(4)})`;
  photo.style.transform = `scale(${(1.02 + 0.16 * e).toFixed(4)})`;
  // the dreamcatcher is closest: it falls toward the viewer and spins to face-on
  dc.style.transform = `translate3d(${(-6 * e).toFixed(2)}vw,${(22 * e).toFixed(2)}svh,0) scale(${(0.9 + 0.55 * e).toFixed(4)}) rotate(${(-8 + 8 * e).toFixed(2)}deg)`;
  const fi = Math.min(DCN - 1, Math.round(clamp01(p / 0.85) * (DCN - 1)));
  const fr = dcFrames[fi]; if (fr && fr.complete && fr.naturalWidth && dcImg.src !== fr.src) dcImg.src = fr.src;
 };

 /* ============ GATE: the signature move ============ */
 const gStage = D.getElementById('gate-stage'), gBox = D.getElementById('gate-box'), leafL = D.getElementById('leaf-l'), leafR = D.getElementById('leaf-r');
 const gShow = D.getElementById('gate-show'), vid = D.getElementById('gate-video'), gScrim = D.getElementById('gate-scrim'), gCtl = D.getElementById('gate-ctl');
 const SEAM = 0.575, AR = 1400 / 2489;
 const gateLayout = () => {
  const vw = innerWidth, vh = gStage.clientHeight || innerHeight;
  let gw, gh;
  if (vw / vh < 0.8) { gw = Math.max(vw * 1.04, vh * AR); gh = gw / AR; }    // phone: cover
  else { gw = Math.max(vh * AR, Math.min(vw * 0.46, vh * 0.86)); gh = gw / AR; } // wide: a tall portrait stage, cropped top and bottom
  gStage.style.setProperty('--gw', gw.toFixed(1) + 'px');
  gStage.style.setProperty('--gh', gh.toFixed(1) + 'px');
  gStage.style.setProperty('--gx', (vw / 2 - SEAM * gw).toFixed(1) + 'px');
  gBox.style.top = ((vh - gh) / 2).toFixed(1) + 'px';
 };
 gateLayout(); addEventListener('resize', gateLayout);
 let userPaused = false, gLast = -1;
 const setPlaying = on => {
  if (RM) return;
  if (on && !userPaused) {
   if (!vid.src) { vid.src = vid.dataset.src; }
   if (vid.paused) { const r = vid.play(); r && r.then(() => gShow.classList.add('playing')).catch(() => {}); }
  } else if (!vid.paused) vid.pause();
 };
 vid.addEventListener('playing', () => gShow.classList.add('playing'));
 gCtl.addEventListener('click', () => {
  if (vid.paused) { userPaused = false; setPlaying(true); gCtl.textContent = '❚❚'; gCtl.setAttribute('aria-label', 'עצירת הסרטון'); }
  else { userPaused = true; vid.pause(); gCtl.textContent = '▶'; gCtl.setAttribute('aria-label', 'הפעלת הסרטון'); }
 });
 const gateTick = () => {
  if (!gateAct) return;
  const p = gateAct.p, live = gateAct.live;
  if (Math.abs(p - gLast) < 0.0005 && live === gateTick.live) return; gLast = p; gateTick.live = live;
  // 0 to 0.16: authored silence, the closed gate drifts closer. 0.16 to 0.62: it opens.
  const open = smooth((p - 0.16) / 0.46);
  if (RM) {
   leafL.style.opacity = leafR.style.opacity = (1 - open).toFixed(3);
  } else {
   const ang = 104 * open;
   leafL.style.transform = `rotateY(${(ang).toFixed(2)}deg)`;
   leafR.style.transform = `rotateY(${(-ang).toFixed(2)}deg)`;
   gBox.style.transform = `scale(${(1 + 0.05 * smooth(p / 0.16) + 0.03 * open).toFixed(4)})`;
  }
  const shade = (0.62 * open).toFixed(3), edge = Math.min(1, open * 3).toFixed(3);
  [leafL, leafR].forEach(l => { l.style.setProperty('--shade', shade); l.style.setProperty('--edge', edge); });
  gScrim.style.opacity = smooth((p - 0.5) / 0.15).toFixed(3);
  const showOn = live && open > 0.02;
  setPlaying(showOn);
  gCtl.classList.toggle('on', open > 0.6 && live && !RM);
  gStage.setAttribute('data-sc-verify-state', `${Math.round(open * 100)}`);
  if (open >= 1 && p > 0.66) gStage.setAttribute('data-sc-verify-hold', 'true'); else gStage.removeAttribute('data-sc-verify-hold');
 };
 // the hero publishes its painted state for the harness too
 const heroStage = D.querySelector('#top [data-sc-stage]');
 const loop = () => {
  heroTick(); gateTick();
  if (heroAct) heroStage.setAttribute('data-sc-verify-state', String(Math.round(heroAct.p * 60)));
  requestAnimationFrame(loop);
 };
 requestAnimationFrame(loop);
 D.addEventListener('visibilitychange', () => { if (D.hidden && !vid.paused) vid.pause(); });
})();
