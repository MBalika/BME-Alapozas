// Közös kereső és fogalomtár – adatgyűjtő.
// Minden állomás-app KÉSZ (épített) index.html / en.html oldalát megnyitja fej nélküli böngészőben, és kigyűjti:
//   - a fogalomtár kártyáit (fogalom, meghatározás, témakör, "Ugrás a fejezethez" horgony),
//   - a fejezeteket és alfejezeteket (azonosítós szakaszok és címsorok),
//   - az animációs videók kártyáit,
//   - az igaz/hamis állításokat a helyes válasszal és a magyarázattal (a „Napi 10 kérdés” ebből dolgozik: _src/napi10).
// Használat:  node scrape.mjs <a repók közös szülőmappája>   (pl. node scrape.mjs /home/claude)
//   A repók mappaneve a REPOS táblában áll; kimenet: adat/<app>.<hu|en>.json
// Előfeltétel: playwright (npm i playwright, vagy globálisan telepítve) és egy Chrome/Chromium.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/npm-tools/node_modules/playwright')); }

const here = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(process.argv[2] || path.join(here, '..', '..', '..'));
const ONLY = process.argv[3] ? process.argv[3].split(',') : null;
export const REPOS = {
  talaj: 'talajfelderites', tervezes: 'sikalapoktervezese', teherbiras: 'sikalapok-teherbirasszamitasa', allekonysag: 'sikalapokallekonysagvizsgalata',
  sullyedes: 'sikalapok-sullyedesszamitasa', vedekezes: 'vedekezesakarossullyedesekellen', kedvezotlen: 'kedvezotlen-altalaj', hatasok: 'sikalapokaterohatasok',
  mely: 'melyalapozasok', munkater: 'munkaterhatarolasok'
};
const PORT = 8791;
const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--directory', ROOT], { stdio: 'ignore' });
await new Promise(r => setTimeout(r, 900));

function pageFn() {
  const clean = s => (s || '').replace(/[\u00AD\u2060\u200B]/g, '').replace(/[\u00A0\u202F]/g, ' ').replace(/\s+/g, ' ').trim();
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const KEEP = new Set(['SUB', 'SUP', 'I', 'EM', 'B', 'STRONG']);
  // megtisztított HTML: csak sub/sup/i/em/b/strong marad, a formázó őr jelei (lágy kötőjel, szóközkötő) kikerülnek
  function html(el, skip) {
    let o = '';
    (function walk(n) {
      for (const c of n.childNodes) {
        if (c.nodeType === 3) o += esc(c.nodeValue.replace(/[\u00AD\u2060\u200B]/g, '').replace(/[\u00A0\u202F]/g, ' '));
        else if (c.nodeType === 1) {
          if (skip && c.matches(skip)) continue;
          if (c.tagName === 'BR') { o += ' '; continue; }
          const k = KEEP.has(c.tagName) ? c.tagName.toLowerCase() : '';
          if (k) o += '<' + k + '>'; walk(c); if (k) o += '</' + k + '>';
          if (/^(P|DIV|LI)$/.test(c.tagName)) o += ' ';
        }
      }
    })(el);
    return o.replace(/\s+/g, ' ').trim();
  }
  // címsor: a fő cím és a mellette álló kis címke (kicker) szétválasztása.
  // A cím a címsor saját (közvetlen) szövege a soron belüli formázással együtt; a külön elemben álló rész a címke.
  // Ha a címsornak nincs saját szövege (minden rész külön elemben áll), a leghosszabb, nem sorszám jellegű rész a cím.
  function head(h) {
    const INL = new Set(['SUB', 'SUP', 'I', 'EM', 'B', 'STRONG', 'NOBR', 'WBR', 'A']);
    const tidy = s => s.replace(/[\u00AD\u2060\u200B]/g, '').replace(/[\u00A0\u202F]/g, ' ').replace(/\s+/g, ' ').trim();
    const plain = s => s.replace(/<[^>]+>/g, '');
    const isInl = c => INL.has(c.tagName) || (c.tagName === 'SPAN' && (!c.className || /(^| )(nw|nb|keep|tj|fj)( |$)/.test(c.className)));
    const flat = (n) => { let o = ''; for (const c of n.childNodes) { if (c.nodeType === 3) o += esc(c.nodeValue); else if (c.nodeType === 1) { if (c.tagName === 'BR') { o += ' '; continue; } if (c.matches('button, svg, img, .sr, [aria-hidden="true"]')) continue; const k = (c.tagName === 'SUB' || c.tagName === 'SUP') ? c.tagName.toLowerCase() : ''; if (k) o += '<' + k + '>'; o += flat(c); if (k) o += '</' + k + '>'; } } return o; };
    let main = ''; const others = [];
    for (const c of h.childNodes) {
      if (c.nodeType === 3) main += esc(c.nodeValue);
      else if (c.nodeType === 1) {
        if (c.tagName === 'BR') { main += ' '; continue; }
        if (c.matches('button, svg, img, .sr, [aria-hidden="true"]')) continue;
        if (isInl(c)) { const k = (c.tagName === 'SUB' || c.tagName === 'SUP') ? c.tagName.toLowerCase() : ''; main += (k ? '<' + k + '>' : '') + flat(c) + (k ? '</' + k + '>' : ''); }
        else { const t = tidy(flat(c)); if (t) others.push(t); }
      }
    }
    main = tidy(main);
    const KICK = /^(C?\d{1,2}\b\s*(·.*)?|\d\/[A-E](–[A-E])?|[★≡•]+)$/;
    if (plain(main).length >= 2) return { t: main, k: others.map(plain).join(' · ') };
    if (!others.length) return null;
    let cand = others.filter(o => !KICK.test(plain(o))); if (!cand.length) cand = others;
    let ti = cand[0]; cand.forEach(p => { if (plain(p).length > plain(ti).length) ti = p; });
    return { t: ti, k: others.filter(o => o !== ti).map(plain).join(' · ') };
  }
  const out = { lang: document.documentElement.lang, title: clean(document.title), gloss: [], secs: [], vids: [] };

  // ---- fogalomtár
  document.querySelectorAll('.gl-i, .tz-gi').forEach(c => {
    const dt = c.querySelector('dt'), dd = c.querySelector('dd'), a = c.querySelector('a[href^="#"]'), tp = c.querySelector('.gl-tp, .tz-tp');
    if (!dt || !dd) return;
    out.gloss.push({ t: html(dt), d: html(dd, 'a'), tp: tp ? clean(tp.textContent) : '', a: a ? a.getAttribute('href').slice(1) : '' });
  });

  // ---- fejezetek, alfejezetek
  const SKIPID = /^(sorozat|tovabb|b-utmutato|eredmenyek|top|main)$|[a-z0-9](Title|H)$/;
  const tabLabel = (pane) => {
    const key = pane.id.replace(/^page-/, '');
    const b = document.querySelector('[data-chapter="' + pane.id + '"], [data-ch="' + key + '"]');
    if (!b) return null;
    const h = head(b); if (!h) return null;
    // a fülön a sorszám külön elemben áll: a leghosszabb rész a név
    return h.t.replace(/^(C?\d+)\s*/, '');
  };
  const secIds = new Set(); const rows = [];
  document.querySelectorAll('[id]').forEach(el => {
    if (el.closest('svg, script, style, template, footer, header, nav, .gl-i, .tz-gi, dialog')) return;
    if (SKIPID.test(el.id)) return;
    const t = el.tagName; let h = null;
    const cls = typeof el.className === 'string' ? el.className : '';
    if (/^H[1-5]$/.test(t)) h = el;
    else if (/(^| )(sub-h|th|sh)( |$)/.test(cls)) h = el;
    else if (t === 'SECTION' || t === 'ARTICLE' || /(^| )(sub|subsection|chap|ch|sec)( |$)/.test(cls)) {
      h = el.querySelector(':scope > h1, :scope > h2, :scope > h3, :scope > h4') || el.querySelector('h2, h3, h4');
      // csak akkor, ha a talált címsor ehhez a szakaszhoz tartozik (nem egy beágyazott, saját azonosítós szakaszé)
      if (h) { const own = h.closest('[id]'); if (own !== el && own && el.contains(own) && !/^H[1-5]$/.test(own.tagName)) h = null; }
    }
    if (!h) return;
    if (h !== el && h.id && !SKIPID.test(h.id) && /^H[1-5]$/.test(h.tagName)) { /* a címsor saját azonosítóval külön sor lesz – a szakasz marad */ }
    const hp = head(h); if (!hp || hp.t.replace(/<[^>]+>/g, '').length < 2) return;
    rows.push({ el, id: el.id, t: hp.t, k: hp.k });
    secIds.add(el.id);
  });
  // a füles appok fülei (fejezetek)
  const panes = Array.from(document.querySelectorAll('.chapter[id], .chapter-page[id]'));
  panes.forEach(p => { const lb = tabLabel(p); if (lb) out.secs.push({ id: p.id, t: lb, k: '', lvl: 1, ch: '', pane: 1 }); });
  const chapterOf = (el) => {
    const pane = el.closest('.chapter[id], .chapter-page[id]');
    if (pane) return { t: tabLabel(pane) || '', id: pane.id };
    let n = el.parentElement ? el.parentElement.closest('section[id]') : null;
    while (n && !secIds.has(n.id)) n = n.parentElement ? n.parentElement.closest('section[id]') : null;
    if (n) { const r = rows.find(x => x.el === n); return { t: r ? r.t : '', id: n.id }; }
    return null;
  };
  const seenT = new Set();
  rows.forEach(r => {
    const c = chapterOf(r.el);
    // ugyanarra a helyre mutató kettős sor (szakasz + benne az azonosítós címsor ugyanazzal a címmel) egyszer szerepeljen
    const key = (c ? c.id : '') + '|' + r.t;
    if (seenT.has(key)) return; seenT.add(key);
    out.secs.push({ id: r.id, t: r.t, k: r.k, lvl: c ? 2 : 1, ch: c ? c.t : '', chid: c ? c.id : '' });
  });

  // ---- animációs videók
  const seenV = new Set();
  document.querySelectorAll('.vcard').forEach(v => {
    const te = v.querySelector('.vc-title, h4, b'); if (!te) return;
    const t = html(te); if (!t || seenV.has(t)) return; seenV.add(t);
    const se = v.querySelector('.vc-meta span:last-child, .vmeta > span, .vi > span, p');
    const de = v.querySelector('.vdur, .dur, .vthumb .t, .vthumb .d, .vc-meta span:first-child');
    let a = '', n = v.parentElement;
    while (n && n !== document.body) { if (n.id && (secIds.has(n.id) || n.matches('.chapter, .chapter-page'))) { a = n.id; break; } n = n.parentElement; }
    if (!a && v.dataset.ch) { const nv = document.querySelector('a[data-nav][data-ch="' + v.dataset.ch + '"]'); if (nv) a = (nv.getAttribute('href') || '').replace(/^#/, ''); }
    out.vids.push({ t, s: se ? html(se) : '', dur: de ? clean(de.textContent).replace(/^▶\s*/, '') : '', a });
  });
  return out;
}

async function tfFn() {
  const KEEP = new Set(['SUB', 'SUP', 'I', 'EM', 'B', 'STRONG']);
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  function html(el, skip) {
    let o = '';
    (function walk(n) { for (const c of n.childNodes) { if (c.nodeType === 3) o += esc(c.nodeValue.replace(/[\u00AD\u2060\u200B]/g, '').replace(/[\u00A0\u202F]/g, ' ')); else if (c.nodeType === 1) { if (skip && c.matches(skip)) continue; if (c.tagName === 'BR') { o += ' '; continue; } const k = KEEP.has(c.tagName) ? c.tagName.toLowerCase() : ''; if (k) o += '<' + k + '>'; walk(c); if (k) o += '</' + k + '>'; } } })(el);
    return o.replace(/\s+/g, ' ').trim();
  }
  let items = [];
  for (const c of ['.tf2-item', '.tf-item', '.tf']) { const q = Array.from(document.querySelectorAll(c)); if (q.length >= 20) { items = q; break; } }
  const out = [];
  for (const it of items) {
    const st = it.querySelector('.s, .st, .tf-s'), btns = Array.from(it.querySelectorAll('button'));
    if (!st || btns.length !== 2) continue;
    const s = html(st, '.n, .no');
    if (!btns[0].disabled) { btns[0].click(); await new Promise(r => setTimeout(r, 30)); }
    // helyes válasz: a „right” osztályú gomb; ha nincs ilyen jelölés, az elem „ok” osztálya (az „Igaz”-ra kattintottunk)
    let ri = btns.findIndex(b => b.classList.contains('right'));
    if (ri < 0) ri = it.classList.contains('ok') ? 0 : 1;
    const ex = it.querySelector('.e, .fb, .tf-x');
    let e = ex ? html(ex) : '';
    // ellenőrzés: a magyarázat elején álló ítélet (ha van) egyezzen a kiolvasott válasszal
    const head = e.replace(/<[^>]+>/g, '').slice(0, 60).toLowerCase(), says = /\b(hamis|false)\b/.test(head) ? 1 : /\b(igaz|true)\b/.test(head) ? 0 : -1;
    const chk = says < 0 ? '' : (says === ri ? 'ok' : 'ELTÉR');
    // a magyarázat elejéről lekerül az ítélet („Igaz.”, „✓ Helyes.”, „Nem egészen. Hamis.”, „Az állítás igaz.”)
    e = e.replace(/^(\s*<b>[^<]*<\/b>\s*)+/, '').replace(/^[^<.]{0,30}<b>\s*(igaz|hamis|true|false)\s*<\/b>\s*\.\s*/i, '').trim();
    out.push({ s, a: ri === 0 ? 1 : 0, e, chk });
  }
  return out;
}

const browser = await chromium.launch({ executablePath: fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined, args: ['--no-sandbox', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
await ctx.route(/^https?:\/\/(?!localhost)/, r => r.abort());
// képek, hangok, videók nem kellenek a kigyűjtéshez – így a nagy, 3D-s oldalak is elférnek a memóriában
await ctx.route('**/*', r => (['image', 'media', 'font'].includes(r.request().resourceType()) ? r.abort() : r.fallback()));
for (const [app, repo] of Object.entries(REPOS)) {
  if (ONLY && !ONLY.includes(app)) continue;
  for (const [lang, file] of [['hu', 'index.html'], ['en', 'en.html']]) {
    const p = await ctx.newPage();
    await p.addInitScript(() => { try { localStorage.setItem('alap-lang', 'hu'); } catch (e) {} });
    await p.goto(`http://localhost:${PORT}/${repo}/${file}`, { waitUntil: 'load', timeout: 90000 }).catch(e => console.error('goto', app, lang, e.message.slice(0, 80)));
    await p.waitForTimeout(2500);
    // a lustán (görgetésre) felépülő részek – pl. a fogalomtár – kirajzolása: végiggörgetés
    await p.evaluate(async () => {
      const root = document.documentElement; root.style.scrollBehavior = 'auto';
      for (let y = 0; y < root.scrollHeight; y += 900) { scrollTo(0, y); await new Promise(r => setTimeout(r, 70)); }
      scrollTo(0, root.scrollHeight); await new Promise(r => setTimeout(r, 400));
    });
    for (const id of ['fogalomtar', 'tt-fogalomtar', 'teszt-03']) {
      const has = await p.evaluate((id) => { const e = document.getElementById(id); if (!e) return false; location.hash = '#' + id; return true; }, id);
      if (has) { await p.waitForTimeout(1500); break; }
    }
    const data = await p.evaluate(pageFn);
    for (const id of ['igazhamis', 'tt-igazhamis', 'teszt-02']) {
      const has = await p.evaluate((id) => { const e = document.getElementById(id); if (!e) return false; location.hash = '#' + id; return true; }, id);
      if (has) { await p.waitForTimeout(1200); break; }
    }
    data.tf = await p.evaluate(tfFn);
    fs.writeFileSync(path.join(here, 'adat', `${app}.${lang}.json`), JSON.stringify(data, null, 1));
    console.log(app, lang, 'fogalom', data.gloss.length, 'szakasz', data.secs.length, 'video', data.vids.length, 'igaz/hamis', data.tf.length, '(igaz: ' + data.tf.filter(x => x.a === 1).length + ', ítélettel egyeztetve: ' + data.tf.filter(x => x.chk === 'ok').length + ', eltér: ' + data.tf.filter(x => x.chk === 'ELTÉR').length + ') | lang=' + data.lang);
    await p.close();
  }
}
await browser.close(); srv.kill();
