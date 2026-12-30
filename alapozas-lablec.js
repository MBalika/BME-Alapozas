/* Az Alapozás-sorozat közös lábléce – a nyitóoldal láblécével azonos tartalom minden tananyag-app alján.
   Beépítés az appban (a <footer> helyén):
     <footer class="alf" data-app="tervezes"> …az app saját rövid megjegyzése (p elemek), ha van… </footer>
     <script src="https://bme-alapozas.vercel.app/alapozas-lablec.js" defer></script>
   - a nyelvet a <html lang> adja (en… → angol, a hivatkozások az /en oldalakra mutatnak);
   - data-app: az app azonosítója (lásd a lenti listát), ez a tétel „itt vagy” jelzést kap;
   - a szélesség az app tartalmához igazítható: style="--alf-w:1180px; --alf-pad:18px" (a belső margóval együtt;
     alapérték 1200px és 28px – keskeny kijelzőn 22, ill. 16px);
   - az app saját megjegyzései a lábléc aljára, kisebb betűvel kerülnek.
   Ha egy app neve, címe vagy sorrendje változik, csak ezt a fájlt kell módosítani.

   Ugyanez a fájl kezeli a NET NÉLKÜLI használatot is (2026-12-26):
   - bejegyzi az oldal saját címén lévő /sw.js service workert (forrás: _src/pwa/sw.js; ha nincs ilyen fájl, nem történik semmi);
   - a láblécbe (és minden [data-alf-off] elembe) „Net nélkül is” sávot tesz: a tananyag (és külön a videók) előre letölthetők
     az /offline.json lista szerint (készíti: python3 _src/pwa/offline.py <repó>); a letöltött fájlokat később magától frissíti;
   - a nyitóoldal címén a [data-alf-install] gombokkal alkalmazásként telepíthető (manifest.webmanifest).
   Kívülről: window.AlapozasApp = { supported, canInstall(), install(), standalone(), ios(), list(), download(video, onProgress), state() }. */
(function () {
  'use strict';
  if (window.__alapozasLablec) return;
  window.__alapozasLablec = true;
  var B = 'https://bme-alapozas.vercel.app';
  // [azonosító, állomás, magyar név, angol név, magyar cím, angol cím]
  var A = [
    ['nyito', '1', 'Alapozás – nyitóoldal', 'Foundation Engineering – home page', B + '/', B + '/en'],
    ['talaj', '2', 'Talajfelderítés', 'Ground investigation', 'https://talajfelderites.vercel.app/', 'https://talajfelderites.vercel.app/en'],
    ['tervezes', '3', 'Síkalapok tervezése', 'Design of shallow foundations', 'https://sikalapoktervezese.vercel.app/', 'https://sikalapoktervezese.vercel.app/en'],
    ['teherbiras', '3b', 'Síkalapok teherbírásszámítása', 'Bearing resistance of shallow foundations', 'https://sikalapok-teherbirasszamitasa.vercel.app/', 'https://sikalapok-teherbirasszamitasa.vercel.app/en'],
    ['allekonysag', '4', 'Síkalapok állékonyságvizsgálata', 'Stability of shallow foundations', 'https://sikalapokallekonysagvizsgalata.vercel.app/', 'https://sikalapokallekonysagvizsgalata.vercel.app/en'],
    ['sullyedes', '5', 'Síkalapok süllyedésszámítása', 'Settlement of shallow foundations', 'https://sikalapok-sullyedesszamitasa.vercel.app/', 'https://sikalapok-sullyedesszamitasa.vercel.app/en'],
    ['vedekezes', '5b', 'Védekezés a káros süllyedések ellen', 'Protection against harmful settlement', 'https://vedekezesakarossullyedesekellen.vercel.app/', 'https://vedekezesakarossullyedesekellen.vercel.app/en'],
    ['kedvezotlen', '6', 'Alapozás kedvezőtlen altalajon', 'Foundations on unfavourable ground', 'https://kedvezotlen-altalaj.vercel.app/', 'https://kedvezotlen-altalaj.vercel.app/en'],
    ['hatasok', '7', 'Síkalapokat érő hatások', 'External effects on shallow foundations', 'https://sikalapokaterohatasok.vercel.app/', 'https://sikalapokaterohatasok.vercel.app/en'],
    ['mely', '8', 'Mélyalapozások', 'Deep foundations', 'https://melyalapozasok.vercel.app/', 'https://melyalapozasok.vercel.app/en'],
    ['munkater', '9', 'Munkatérhatárolások', 'Excavation support', 'https://munkaterhatarolasok.vercel.app/', 'https://munkaterhatarolasok.vercel.app/en'],
    ['telek', '1–9', 'Egy telek, egy félév', 'One site, one semester', B + '/telek', B + '/telek/en'],
    ['helyszinelok', '3–9', 'Geotechnikai helyszínelők', 'Geotechnical CSI', B + '/helyszinelok', B + '/helyszinelok/en'],
    ['tippelj', '1–9', 'Tippelj, aztán számolj', 'Guess, then calculate', B + '/tippelj', B + '/tippelj/en'],
    ['arlabor', '1–9', 'Alapozás AR labor', 'Foundation Engineering AR lab', B + '/ar-labor', B + '/ar-labor/en'],
    ['napi10', '1–9', 'Napi 10 kérdés', 'Daily 10 questions', B + '/napi10', B + '/napi10/en'],
    ['parok', '1–9', 'Ne keverd össze!', 'Don’t mix them up!', B + '/parok', B + '/parok/en'],
    ['miez', '1–9', 'Mi ez? – képkvíz', 'What is this? – picture quiz', B + '/miez', B + '/miez/en'],
    ['kerdesek', '1–9', 'Vizsgakérdések', 'Exam questions', B + '/kerdesek', B + '/kerdesek'],
    ['kereso', '1–9', 'Kereső és fogalomtár', 'Search and glossary', B + '/kereso', B + '/kereso/en']
  ];
  var CSS = [
    'footer.alf{display:block;box-sizing:border-box;width:auto;max-width:none;margin:0;border:0;border-radius:0;box-shadow:none;background:#080b0f;color:#a6adb5;padding:56px 0 40px;font-family:inherit;font-size:14.5px;line-height:1.6;font-weight:400;text-align:left;letter-spacing:normal;clear:both}',
    'footer.alf *{box-sizing:border-box}',
    'footer.alf .alf-in{max-width:var(--alf-w,1200px);margin:0 auto;padding:0 var(--alf-pad,28px)}',
    'footer.alf .alf-g{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1.9fr);gap:40px}',
    'footer.alf p{margin:0;padding:0;text-align:left;hyphens:none;-webkit-hyphens:none;color:inherit;font-size:inherit;line-height:inherit;max-width:none}',
    'footer.alf b{color:#eeeae1;font-weight:700}',
    'footer.alf a{color:#eeeae1;text-decoration:none;background:none;border:0}',
    'footer.alf a:hover{text-decoration:underline}',
    'footer.alf .alf-t{margin:0 0 6px}',
    'footer.alf .alf-by{margin:16px 0 0}',
    'footer.alf .alf-m{margin:6px 0 0;font-family:ui-monospace,"JetBrains Mono",SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;letter-spacing:.02em}',
    'footer.alf .alf-nav>b{display:block}',
    'footer.alf ol{margin:10px 0 0;padding:0;list-style:none;columns:2;column-gap:30px}',
    'footer.alf li{margin:0;padding:5px 0;break-inside:avoid;display:flex;gap:10px;align-items:baseline;text-align:left;hyphens:none;-webkit-hyphens:none;list-style:none}',
    'footer.alf li::before,footer.alf li::marker{content:none}',
    'footer.alf li i{flex:none;min-width:26px;font-family:ui-monospace,"JetBrains Mono",SFMono-Regular,Menlo,Consolas,monospace;font-size:11.5px;line-height:1;font-style:normal;font-weight:700;color:#a6adb5;white-space:nowrap}',
    'footer.alf li.on span{color:#f2b354;font-weight:700}',
    'footer.alf li.on i{color:#f2b354}',
    'footer.alf li em{flex:none;font-style:normal;font-family:ui-monospace,"JetBrains Mono",SFMono-Regular,Menlo,Consolas,monospace;font-size:10.5px;line-height:1;letter-spacing:.06em;text-transform:uppercase;color:#080b0f;background:#f2b354;border-radius:5px;padding:3px 6px 2px;white-space:nowrap}',
    'footer.alf .alf-notes{margin:34px 0 0;padding:18px 0 0;border-top:1px solid rgba(255,255,255,.1);font-size:13px;line-height:1.6;color:#8d949c}',
    'footer.alf .alf-notes p{margin:0 0 6px;text-align:justify;text-justify:inter-word;hyphens:manual;-webkit-hyphens:manual}',
    'footer.alf .alf-notes p:last-child{margin-bottom:0}',
    'footer.alf .alf-notes a{color:#d6d2c8;text-decoration:underline;text-underline-offset:2px}',
    'footer.alf .alf-off{margin:34px 0 0;padding:18px 20px;border:1px solid rgba(255,255,255,.12);border-radius:14px;background:rgba(255,255,255,.035)}',
    '.alf-off{box-sizing:border-box;display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:14px 28px;align-items:center;font-size:14.5px;line-height:1.55;color:#a6adb5;text-align:left}',
    '.alf-off[hidden],[data-alf-install][hidden],[data-alf-ios][hidden]{display:none!important}',
    '.alf-off *{box-sizing:border-box}',
    '.alf-off .alf-off-t b{display:block;color:#eeeae1;font-weight:800;font-size:15.5px;margin:0 0 4px}',
    '.alf-off .alf-off-t p,footer.alf .alf-off .alf-off-t p{display:block;margin:0;padding:0;color:inherit;font-size:inherit;line-height:inherit;text-align:justify;text-justify:inter-word;hyphens:manual;-webkit-hyphens:manual}',
    '.alf-off .alf-off-b{display:flex;flex-wrap:wrap;gap:10px;justify-content:flex-end}',
    '.alf-off .alf-btn{appearance:none;-webkit-appearance:none;border:1px solid #f2b354;background:#f2b354;color:#1b1206;border-radius:999px;padding:11px 16px;font-family:inherit;font-weight:700;font-size:14px;line-height:1.15;cursor:pointer;white-space:nowrap;text-align:center}',
    '.alf-off .alf-btn.alt{background:transparent;color:#f2b354}',
    '.alf-off .alf-btn:hover{filter:brightness(1.1)}',
    '.alf-off .alf-btn[disabled]{opacity:.55;cursor:default;filter:none}',
    '.alf-off .alf-btn[hidden]{display:none}',
    '.alf-off .alf-off-s{grid-column:1 / -1;margin:0;font-size:13.5px;line-height:1.5;color:#d6d2c8;text-align:left;min-height:0}',
    '.alf-off .alf-off-s:empty{display:none}',
    '.alf-off .alf-bar{grid-column:1 / -1;height:6px;border-radius:99px;background:rgba(255,255,255,.12);overflow:hidden}',
    '.alf-off .alf-bar[hidden]{display:none}',
    '.alf-off .alf-bar i{display:block;height:100%;width:0;background:#f2b354;border-radius:99px;transition:width .25s}',
    '@media (max-width:880px){.alf-off{grid-template-columns:minmax(0,1fr)}.alf-off .alf-off-b{justify-content:flex-start}}',
    '@media (max-width:640px){footer.alf .alf-off{padding:16px 14px}.alf-off .alf-off-b{flex-direction:column}.alf-off .alf-btn{width:100%;white-space:normal}}',
    '@media (max-width:880px){footer.alf .alf-in{padding:0 22px}footer.alf .alf-g{grid-template-columns:minmax(0,1fr);gap:30px}}',
    '@media (max-width:640px){footer.alf{padding:44px 0 34px}footer.alf .alf-in{padding:0 16px}footer.alf ol{columns:1}}'
  ].join('\n');

  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }

  function build(f) {
    if (f.getAttribute('data-alf-done')) return;
    f.setAttribute('data-alf-done', '1');
    var EN = /^en/i.test(document.documentElement.lang || '');
    var cur = f.getAttribute('data-app') || '';
    var T = EN
      ? { name: 'Foundation Engineering', uni: 'Budapest University of Technology and Economics<br>Faculty of Civil Engineering<br>Department of Engineering Geology and Geotechnics', by: 'Created by Dr&nbsp;Balázs Móczár', ser: 'Interactive learning series', list: 'Modules by station', here: 'you are here', nav: 'Foundation Engineering modules' }
      : { name: 'Alapozás', uni: 'Budapesti Műszaki és Gazdaságtudományi Egyetem<br>Építőmérnöki Kar<br>Geotechnika és Mérnökgeológia Tanszék', by: 'Készítette: Dr.&nbsp;Móczár Balázs', ser: 'Interaktív tananyag-sorozat', list: 'Az állomások tananyagai', here: 'itt vagy', nav: 'Az Alapozás tananyagai' };
    var li = A.map(function (a) {
      var nm = esc(EN ? a[3] : a[2]), url = EN ? a[5] : a[4], num = a[1].replace('–', '⁠–⁠');
      if (a[0] === cur) return '<li class="on" aria-current="page"><i>' + num + '</i><span>' + nm + '</span><em>' + T.here + '</em></li>';
      return '<li><i>' + num + '</i><a href="' + url + '">' + nm + '</a></li>';
    }).join('');
    var home = EN ? A[0][5] : A[0][4];
    // az app saját megjegyzései (a lábléc eredeti tartalma) a lábléc aljára kerülnek
    var notes = document.createElement('div');
    notes.className = 'alf-notes';
    while (f.firstChild) notes.appendChild(f.firstChild);
    var hasNotes = !!(notes.textContent || '').trim();
    var inner = document.createElement('div');
    inner.className = 'alf-in';
    inner.innerHTML =
      '<div class="alf-g">' +
        '<div class="alf-id">' +
          '<p class="alf-t"><a href="' + home + '"><b>' + T.name + '</b></a> (BMEEOGTMAT45)</p>' +
          '<p class="alf-l">' + T.uni + '</p>' +
          '<p class="alf-l alf-by">' + T.by + '</p>' +
          '<p class="alf-m">' + T.ser + '</p>' +
        '</div>' +
        '<nav class="alf-nav" aria-label="' + T.nav + '"><b>' + T.list + '</b><ol>' + li + '</ol></nav>' +
      '</div>';
    var off = document.createElement('div');
    off.className = 'alf-off';
    off.setAttribute('data-alf-off', '');
    off.hidden = true;
    inner.appendChild(off);
    if (hasNotes) inner.appendChild(notes);
    f.appendChild(inner);
  }

  /* ================= net nélküli használat, telepítés ================= */
  var CACHE = 'alapozas-v1', SKEY = 'alap-off', DAY = 86400000;
  var EN0 = /^en/i.test(document.documentElement.lang || '');
  var OT = EN0
    ? { t: 'Works offline too', i: 'Whatever you have opened once also opens without a connection on this device. You can also save the whole module in advance:', c: 'Save the module', v: 'With videos', mb: 'MB', run: 'Saving… {p}%', ok: 'Saved for offline use: {n} files{d}.', part: '{f} files could not be saved – try again on a stable connection.', err: 'Saving failed – check the connection and the free space on the device.', upd: 'Update', inst: 'Install as an app', ios: 'On iPhone or iPad: Share button → “Add to Home Screen”.', on: ' on {d}' }
    : { t: 'Net nélkül is', i: 'Amit egyszer megnyitottál, az ezen az eszközön kapcsolat nélkül is megnyílik. Az egész tananyag előre is elmenthető:', c: 'A tananyag mentése', v: 'Videókkal együtt', mb: 'MB', run: 'Mentés… {p} %', ok: 'Elmentve net nélküli használatra: {n} fájl{d}.', part: '{f} fájlt nem sikerült elmenteni – stabil kapcsolattal próbáld újra.', err: 'A mentés nem sikerült – nézd meg a kapcsolatot és az eszköz szabad tárhelyét.', upd: 'Frissítés', inst: 'Telepítés alkalmazásként', ios: 'iPhone-on vagy iPaden: Megosztás gomb → „Főképernyőhöz adás”.', on: ' ({d})' };
  var App = (window.AlapozasApp = window.AlapozasApp || {});
  App.supported = ('serviceWorker' in navigator) && ('caches' in window) && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1');
  var deferred = null, mounts = [];
  function getState() { try { return JSON.parse(localStorage.getItem(SKEY) || 'null') || {}; } catch (e) { return {}; } }
  function setState(o) { try { var s = getState(); for (var k in o) s[k] = o[k]; localStorage.setItem(SKEY, JSON.stringify(s)); } catch (e) {} }
  App.state = getState;
  App.standalone = function () { return (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true; };
  App.ios = function () { return /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1); };
  App.canInstall = function () { return !!deferred; };
  App.install = function () { if (!deferred) return Promise.resolve('unavailable'); var d = deferred; d.prompt(); return d.userChoice.then(function (c) { deferred = null; paintInstall(); return c.outcome; }); };
  var listP = null;
  App.list = function () { if (!listP) listP = fetch('/offline.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }); return listP; };
  function pick(L, video) { return L.files.filter(function (f) { return f[2] === 'c' || (video && (f[2] === 'v' || f[2] === (EN0 ? 've' : 'vh'))); }); }
  function sum(a) { var t = 0; for (var i = 0; i < a.length; i++) t += a[i][1]; return t; }
  function mb(b) { var m = b / 1048576; var s = m >= 10 ? String(Math.round(m)) : (Math.round(m * 10) / 10).toFixed(1); return (EN0 ? s : s.replace('.', ',')) + ' ' + OT.mb; }
  function pool(items, n, fn) { var i = 0; function next() { if (i >= items.length) return Promise.resolve(); var it = items[i++]; return Promise.resolve().then(function () { return fn(it); }).catch(function () {}).then(next); } var w = []; for (var k = 0; k < n; k++) w.push(next()); return Promise.all(w); }
  // a tananyag (és kérésre a videók) elmentése a tárolóba; ami már megvan, azt nem tölti le újra
  App.download = function (video, onp) {
    if (!App.supported) return Promise.reject(new Error('unsupported'));
    try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist(); } catch (e) {}
    return App.list().then(function (L) {
      if (!L || !L.files) throw new Error('nolist');
      var files = pick(L, video), total = sum(files) || 1, done = 0, n = 0, failed = 0;
      return caches.open(CACHE).then(function (cache) {
        return pool(files, 4, function (f) {
          var key = location.origin + f[0];
          return cache.match(key).then(function (hit) {
            if (hit) return;
            return fetch(key, { cache: 'no-cache' }).then(function (r) { if (r.ok && !r.redirected) return cache.put(key, r); failed++; });
          }).catch(function () { failed++; }).then(function () { done += f[1]; n++; if (onp) onp(done / total, n, files.length); });
        });
      }).then(function () { var st = { t: Date.now(), chk: Date.now(), n: files.length - failed }; if (video) st.video = 1; setState(st); return { n: files.length - failed, failed: failed, bytes: total }; });
    });
  };
  // a korábban elmentett fájlok csendes frissítése: csak az töltődik le újra, aminek megváltozott az ETag-je
  function refresh() {
    var st = getState(); if (!st.t || !navigator.onLine || Date.now() - (st.chk || 0) < DAY / 2) return;
    setState({ chk: Date.now() });
    App.list().then(function (L) {
      if (!L || !L.files) return;
      var files = pick(L, !!st.video);
      return caches.open(CACHE).then(function (cache) {
        return pool(files, 3, function (f) {
          var key = location.origin + f[0];
          return cache.match(key).then(function (hit) {
            if (!hit) return fetch(key, { cache: 'no-cache' }).then(function (r) { if (r.ok && !r.redirected) return cache.put(key, r); });
            var e0 = hit.headers.get('etag'); if (!e0) return;
            return fetch(key, { method: 'HEAD', cache: 'no-store' }).then(function (h) { var e1 = h.headers.get('etag'); if (!h.ok || !e1 || e1 === e0) return; return fetch(key, { cache: 'no-store' }).then(function (r) { if (r.ok && !r.redirected) return cache.put(key, r); }); });
          });
        });
      });
    }).catch(function () {});
  }
  // első látogatáskor a service worker még nem látta a betöltést: az oldalt és a már betöltött saját fájlokat utólag tesszük el
  function warm() {
    var path = location.pathname.replace(/\/index\.html$/, '/').replace(/\.html$/, '');
    if (path.length > 1 && path.charAt(path.length - 1) === '/') path = path.slice(0, -1);
    var keys = [location.origin + path], seen = {}; seen[keys[0]] = 1;
    try { (performance.getEntriesByType('resource') || []).forEach(function (e) { var u; try { u = new URL(e.name); } catch (x) { return; } if (u.origin !== location.origin || /^\/_vercel\//.test(u.pathname) || u.pathname === '/offline.json' || u.pathname === '/sw.js') return; var k = u.origin + u.pathname; if (!seen[k]) { seen[k] = 1; keys.push(k); } }); } catch (e) {}
    caches.open(CACHE).then(function (cache) { return pool(keys, 3, function (key) { return cache.match(key).then(function (hit) { if (hit) return; return fetch(key).then(function (r) { if (r.ok && !r.redirected && r.status === 200) return cache.put(key, r); }); }); }); }).catch(function () {});
  }
  function fmtT(s, o) { return s.replace(/\{(\w+)\}/g, function (m, k) { return k in o ? o[k] : m; }); }
  function dateS(t) { try { return new Date(t).toLocaleDateString(EN0 ? 'en-GB' : 'hu-HU', { year: 'numeric', month: 'short', day: 'numeric' }); } catch (e) { return ''; } }
  function paintInstall() {
    var bs = document.querySelectorAll('[data-alf-install]');
    for (var i = 0; i < bs.length; i++) bs[i].hidden = !deferred || App.standalone();
    var hs = document.querySelectorAll('[data-alf-ios]');
    for (var j = 0; j < hs.length; j++) hs[j].hidden = !(App.ios() && !App.standalone());
  }
  function mount(el) {
    if (el.getAttribute('data-alf-off') === 'on') return; el.setAttribute('data-alf-off', 'on');
    if (!App.supported) { el.hidden = true; return; }
    App.list().then(function (L) {
      if (!L || !L.files || !L.files.length) { el.hidden = true; return; }
      var core = sum(pick(L, false)), all = sum(pick(L, true)), hasV = all > core;
      var info = el.getAttribute('data-info') || OT.i;   // az elem saját magyarázó szövege (pl. a nyitóoldalon)
      el.innerHTML = '<div class="alf-off-t"><b>' + OT.t + '</b><p>' + esc(info) + '</p></div>' +
        '<div class="alf-off-b"><button type="button" class="alf-btn" data-g="c">' + OT.c + ' · ' + mb(core) + '</button>' + (hasV ? '<button type="button" class="alf-btn alt" data-g="v">' + OT.v + ' · ' + mb(all) + '</button>' : '') + '</div>' +
        '<div class="alf-bar" hidden><i></i></div><p class="alf-off-s" role="status" aria-live="polite"></p>';
      var stEl = el.querySelector('.alf-off-s'), bar = el.querySelector('.alf-bar'), fill = bar.firstChild, btns = el.querySelectorAll('.alf-btn');
      var st = getState(); if (st.t) stEl.textContent = fmtT(OT.ok, { n: st.n || '', d: fmtT(OT.on, { d: dateS(st.t) }) });
      el.hidden = false;
      el.addEventListener('click', function (e) {
        var b = e.target.closest ? e.target.closest('.alf-btn') : null; if (!b || b.disabled) return;
        var video = b.getAttribute('data-g') === 'v', i;
        for (i = 0; i < btns.length; i++) btns[i].disabled = true;
        bar.hidden = false; fill.style.width = '0%'; stEl.textContent = fmtT(OT.run, { p: 0 });
        App.download(video, function (p) { var pc = Math.min(100, Math.round(p * 100)); fill.style.width = pc + '%'; stEl.textContent = fmtT(OT.run, { p: pc }); })
          .then(function (r) { stEl.textContent = fmtT(OT.ok, { n: r.n, d: '' }) + (r.failed ? ' ' + fmtT(OT.part, { f: r.failed }) : ''); })
          .catch(function () { stEl.textContent = OT.err; })
          .then(function () { bar.hidden = true; for (i = 0; i < btns.length; i++) btns[i].disabled = false; });
      });
    });
  }
  function pwa() {
    if (window.__alapozasPwa) return; window.__alapozasPwa = true;
    // telepítés: csak a nyitóoldal címén (ott van a manifest); máshol a gombok rejtve maradnak
    if (location.origin === B && !document.querySelector('link[rel="manifest"]')) { var l = document.createElement('link'); l.rel = 'manifest'; l.href = '/manifest.webmanifest'; document.head.appendChild(l); }
    addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); deferred = e; paintInstall(); });
    addEventListener('appinstalled', function () { deferred = null; paintInstall(); });
    document.addEventListener('click', function (e) { var b = e.target.closest ? e.target.closest('[data-alf-install]') : null; if (b) App.install(); });
    var ih = document.querySelectorAll('[data-alf-ios]'); for (var q = 0; q < ih.length; q++) if (!ih[q].textContent) ih[q].textContent = OT.ios;
    paintInstall();
    if (!App.supported) return;
    var first = !navigator.serviceWorker.controller;
    var reg = function () {
      try { navigator.serviceWorker.register('/sw.js').then(function () { return navigator.serviceWorker.ready; }).then(function () { if (first) setTimeout(warm, 1500); }).catch(function () {}); } catch (e) {}
      setTimeout(refresh, 6000);
    };
    if (document.readyState === 'complete') reg(); else addEventListener('load', reg);
    var ms = document.querySelectorAll('[data-alf-off]'); for (var i = 0; i < ms.length; i++) mount(ms[i]);
  }

  function run() {
    if (!document.getElementById('alf-css')) {
      var st = document.createElement('style');
      st.id = 'alf-css';
      st.textContent = CSS;
      document.head.appendChild(st);
    }
    var fs = document.querySelectorAll('footer.alf');
    for (var i = 0; i < fs.length; i++) build(fs[i]);
    pwa();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
