/* ===== Kereső és fogalomtár – működés =====
   Adat: window.KERESO (adat-hu.js / adat-en.js, a build.py írja):
     apps: { kulcs: { n: állomás, c: színsorszám, name, sh: rövid név, u: cím } }, order: [kulcsok],
     f: [ [fogalom (HTML), [ [app, horgony, meghatározás (HTML), témakör], … ] ], … ]
     s: [ [cím (HTML), címke, app, horgony, fejezet, szint], … ]      v: [ [cím, alcím, hossz, app, horgony], … ]
     p: [ [név, leírás, cím, állomás, színsorszám], … ]
   Állapot az URL-ben: ?q=keresőszó&t=all|f|s|v&a=app – megosztható, és visszalépéskor ugyanaz a nézet jön vissza. */
const D = window.KERESO || { apps: {}, order: [], f: [], s: [], v: [], p: [] };
const AP = D.apps;
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const plain = (h) => String(h).replace(/<[^>]+>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
const fold = (s) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
const nrm = (s) => fold(plain(s)).replace(/[′’'`]/g, '').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
const fmt = (s, o) => s.replace(/\{(\w+)\}/g, (m, k) => (k in o ? o[k] : m));
const art = (n) => (n === 1 || String(n)[0] === '5' || (n >= 1000 && n < 2000) ? 'az' : 'a');
const ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>';
const PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4v16l14-8z"/></svg>';
const cvar = (c) => 'var(--c' + c + ')';
const url = (app, a) => AP[app].u + (a ? '#' + a : '');
const coll = new Intl.Collator(EN ? 'en' : 'hu', { sensitivity: 'base', numeric: true });

const F = D.f.map((e) => ({ t: e[0], o: e[1], p: plain(e[0]), n: nrm(e[0]), x: nrm(e[1].map((y) => y[3]).join(' ')), d: nrm(e[1].map((y) => y[2]).join(' ')), apps: e[1].map((y) => y[0]) })).sort((a, b) => coll.compare(a.p, b.p));
const S = D.s.map((e) => ({ t: e[0], kk: e[1], app: e[2], a: e[3], ch: e[4], lvl: e[5], n: nrm(e[0]), x: nrm(e[1] + ' ' + e[4]), apps: [e[2]] }));
const V = D.v.map((e) => ({ t: e[0], s: e[1], dur: e[2], app: e[3], a: e[4], n: nrm(e[0]), x: nrm(e[1]), apps: [e[3]] }));
const P = D.order.map((k) => ({ t: esc(AP[k].name), d: '', u: AP[k].u, num: AP[k].n, c: AP[k].c, n: nrm(AP[k].name + ' ' + AP[k].sh), x: '', apps: [k] }))
  .concat(D.p.map((e) => ({ t: esc(e[0]), d: e[1], u: e[2], num: e[3], c: e[4], n: nrm(e[0]), x: nrm(e[1]), apps: [] })));

/* ---------- állapot ---------- */
const st = { q: '', t: 'f', app: '' };
{ const u = new URLSearchParams(location.search); st.q = (u.get('q') || '').slice(0, 80); const t = u.get('t'); if (['all', 'f', 's', 'v'].includes(t)) st.t = t; else if (st.q.trim()) st.t = 'all'; const a = u.get('a'); if (a && AP[a]) st.app = a; if (!st.q.trim() && st.t === 'all') st.t = 'f'; }
let urlTm = 0;
function syncUrl() { clearTimeout(urlTm); urlTm = setTimeout(() => { const u = new URLSearchParams(); const q = st.q.trim(); if (q) u.set('q', q); if ((q && st.t !== 'all') || (!q && st.t !== 'f')) u.set('t', st.t); if (st.app) u.set('a', st.app); const s = u.toString(); try { history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + location.hash); } catch (e) {} }, 250); }

/* ---------- keresés ---------- */
const tokens = (q) => nrm(q).split(' ').filter(Boolean);
function score(e, tk, full, deep) {
  const hay = e.n + ' | ' + e.x + (deep && e.d ? ' | ' + e.d : '');
  for (const t of tk) if (!hay.includes(t)) return 0;
  let s = 10; const sn = ' ' + e.n;
  if (e.n === full) s += 100; else if (e.n.startsWith(full)) s += 70; else if (sn.includes(' ' + full)) s += 55; else if (e.n.includes(full)) s += 45;
  else { let k = 0; for (const t of tk) k += sn.includes(' ' + t) ? 2 : e.n.includes(t) ? 1 : 0; s += k ? 20 + 5 * k : (e.x && tk.every((t) => e.x.includes(t)) ? 12 : 0); }
  return s - Math.min(9, e.n.length / 12);
}
function find(list, tk, deep) { const full = tk.join(' '), out = []; for (const e of list) { const sc = score(e, tk, full, deep); if (sc > 0) out.push([sc, e]); } out.sort((a, b) => b[0] - a[0] || coll.compare(plain(a[1].t), plain(b[1].t))); return out.map((x) => x[1]); }
function search(q) {
  let tk = tokens(q); if (!tk.length) return { f: F, s: S, v: V, p: [], tk: [], near: false };
  const run = (t) => ({ f: find(F, t, true), s: find(S, t), v: find(V, t), p: find(P, t), tk: t, near: false });
  let r = run(tk);
  // toldalékos alak (pl. „résfalak”, „horgonyokat”): ha nincs pontos találat, a szóvégekből 1–3 betűt elhagyva újra próbál
  for (let k = 1; k <= 3 && !(r.f.length + r.s.length + r.v.length + r.p.length); k++) { const t2 = tk.map((t) => (t.length - k >= 4 ? t.slice(0, -k) : t)); if (t2.join(' ') === tk.join(' ')) continue; r = run(t2); r.near = true; }
  return r;
}
const byApp = (list) => (st.app ? list.filter((e) => e.apps.includes(st.app)) : list);

/* ---------- kiemelés: a találat betűi a címben és a szövegben (ékezettől függetlenül) ---------- */
function foldKeep(s) { let o = ''; for (let i = 0; i < s.length; i++) { const f = s[i].toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); o += f.length ? f[0] : ' '; } return o; }
function hl(root, tk) {
  if (!tk.length) return;
  for (const el of $$('[data-hl]', root)) {
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), nodes = []; let n; while ((n = w.nextNode())) nodes.push(n);
    for (const node of nodes) {
      const txt = node.nodeValue, f = foldKeep(txt); let rs = [];
      for (const t of tk) { if (t.length < 2) continue; let i = 0; while ((i = f.indexOf(t, i)) >= 0) { rs.push([i, i + t.length]); i += t.length; } }
      if (!rs.length) continue; rs.sort((a, b) => a[0] - b[0]);
      const m = [rs[0]]; for (let i = 1; i < rs.length; i++) { const l = m[m.length - 1]; if (rs[i][0] <= l[1]) l[1] = Math.max(l[1], rs[i][1]); else m.push(rs[i]); }
      const fr = document.createDocumentFragment(); let p = 0;
      for (const [a, b] of m) { if (a > p) fr.appendChild(document.createTextNode(txt.slice(p, a))); const mk = document.createElement('mark'); mk.textContent = txt.slice(a, b); fr.appendChild(mk); p = b; }
      if (p < txt.length) fr.appendChild(document.createTextNode(txt.slice(p)));
      node.parentNode.replaceChild(fr, node);
    }
  }
}

/* ---------- kártyák, sorok ---------- */
const stc = (app, on, tag, extra) => { const A = AP[app]; return '<' + tag + ' class="stc' + (on ? ' on' : '') + '" style="--c:' + cvar(A.c) + '"' + (tag === 'button' ? ' type="button" data-app="' + app + '" aria-pressed="' + (on ? 'true' : 'false') + '"' : '') + '><i>' + A.n + '</i>' + esc(A.sh) + (extra || '') + '</' + tag + '>'; };
function card(e) {
  let k = 0; if (st.app) { const i = e.apps.indexOf(st.app); if (i >= 0) k = i; }
  const o = e.o[k], multi = e.o.length > 1;
  const chips = e.o.map((y, i) => stc(y[0], i === k, multi ? 'button' : 'span')).join('');
  return '<article class="gc" style="--c:' + cvar(AP[o[0]].c) + '"><div class="gc-st"' + (multi ? ' role="group" aria-label="' + esc(TX.also) + '"' : '') + '>' + chips + '</div><h3 data-hl>' + e.t + '</h3><p class="gc-d" data-hl>' + o[2] + '</p><a class="gc-go" href="' + esc(url(o[0], o[1])) + '">' + TX.open + ARROW + '</a></article>';
}
function secRow(e) {
  const A = AP[e.app]; const crumb = esc(A.name) + (e.ch ? ' › ' + e.ch : '') + (e.kk ? ' · ' + esc(e.kk) : '');
  return '<a class="srow" style="--c:' + cvar(A.c) + '" href="' + esc(url(e.app, e.a)) + '"><i>' + A.n + '</i><span class="srow-t"><b data-hl>' + e.t + '</b><small data-hl>' + crumb + '</small></span>' + ARROW + '</a>';
}
function pageRow(e) { return '<a class="srow" style="--c:' + cvar(e.c) + '" href="' + esc(e.u) + '"><i>' + e.num.replace('–', '\u2060–\u2060') + '</i><span class="srow-t"><b data-hl>' + e.t + '</b>' + (e.d ? '<small data-hl>' + esc(e.d) + '</small>' : '') + '</span>' + ARROW + '</a>'; }
function vidCard(e) {
  const A = AP[e.app];
  return '<a class="vr" style="--c:' + cvar(A.c) + '" href="' + esc(url(e.app, e.a)) + '"><span class="pl">' + PLAY + '</span><b data-hl>' + e.t + '</b>' + (e.s ? '<p class="vr-s" data-hl>' + e.s + '</p>' : '') + stc(e.app, true, 'span', e.dur ? ' · ' + esc(e.dur) : '') + '</a>';
}
function toc(list) {
  let h = '';
  for (const k of D.order) {
    const rows = list.filter((e) => e.app === k); if (!rows.length) continue; const A = AP[k];
    h += '<div class="toc-app" style="--c:' + cvar(A.c) + '"><div class="toc-h"><i>' + A.n + '</i><h3>' + esc(A.name) + '</h3><a href="' + esc(A.u) + '">' + TX.openApp + ARROW + '</a></div><ul class="toc">';
    for (const e of rows) h += '<li class="l' + (e.lvl === 1 ? 1 : 2) + '"><a href="' + esc(url(e.app, e.a)) + '">' + e.t + '</a></li>';
    h += '</ul></div>';
  }
  return h;
}

/* ---------- fogalomtár: szakaszos kirajzolás és betűsáv ---------- */
const HU_BASE = { 'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u', 'ő': 'ö', 'ű': 'ü' };
function letter(p) { const m = /[\p{L}\p{N}]/u.exec(p); if (!m) return '#'; let c = m[0].toLowerCase(); c = EN ? fold(c) : (HU_BASE[c] || c); return /^[a-zöü]$/.test(c) ? c.toUpperCase() : '#'; }
const BATCH = 60; let gl = [], gshown = 0, gtk = [], io = null;
function growG(n) {
  const host = $('#gg'); if (!host) return; n = Math.min(gl.length, n); if (n <= gshown) return;
  const tmp = document.createElement('div'); let h = ''; for (let i = gshown; i < n; i++) h += card(gl[i]); tmp.innerHTML = h; hl(tmp, gtk);
  const fr = document.createDocumentFragment(); let i = gshown; while (tmp.firstChild) { tmp.firstChild.dataset.i = i++; fr.appendChild(tmp.firstChild); }
  host.appendChild(fr); gshown = n;
  const more = $('#gmore'); if (more) more.hidden = gshown >= gl.length;
  after();
}
function glossary(list, tk, limit) {
  gl = list; gshown = 0; gtk = tk;
  return '<div class="gg" id="gg"></div>' + (limit ? '' : '<button class="morebtn" id="gmore" type="button" hidden>' + TX.loadMore + '</button>');
}
function abcBar(list) {
  const bar = $('#abc'); const seen = []; for (const e of list) { const l = letter(e.p); if (!seen.includes(l)) seen.push(l); }
  bar.innerHTML = seen.map((l) => '<button type="button" data-l="' + l + '" aria-label="' + esc(TX.abc) + ': ' + l + '">' + l + '</button>').join(''); bar.hidden = seen.length < 4;
}

/* ---------- kirajzolás ---------- */
const TABS = ['all', 'f', 's', 'v'];
function buildBars() {
  $('#tabs').innerHTML = TABS.map((t) => '<button class="tab" type="button" role="tab" data-t="' + t + '" aria-selected="false"><span></span><i></i></button>').join('');
  $('#chips').innerHTML = '<button class="chip all" type="button" data-app="" aria-pressed="true">' + TX.every + '</button>' + D.order.map((k) => '<button class="chip" type="button" data-app="' + k + '" aria-pressed="false" style="--c:' + cvar(AP[k].c) + '"><i>' + AP[k].n + '</i>' + esc(AP[k].sh) + '</button>').join('');
  $('#chips').setAttribute('aria-label', TX.stations);
  const sg = $('#sugg'); TX.sugg.split('|').forEach((w) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = w; b.dataset.q = w; sg.appendChild(b); });
}
let afterTm = 0;
function after() { clearTimeout(afterTm); afterTm = setTimeout(() => { if (window.__kfmt) window.__kfmt.rag(); }, 60); }
function render() {
  const q = st.q.trim(), R = search(q), has = R.tk.length > 0;
  const f = byApp(R.f), s = byApp(R.s), v = byApp(R.v), p = has ? (st.app ? R.p.filter((e) => e.apps.includes(st.app)) : R.p) : [];
  if (!has && st.t === 'all') st.t = 'f';
  document.body.classList.toggle('searching', has);
  $('#sbox').classList.toggle('has', st.q.length > 0);
  // fülek
  const cnt = { all: f.length + s.length + v.length + p.length, f: f.length, s: s.length, v: v.length };
  const lab = has ? { all: TX.all, f: TX.f, s: TX.s, v: TX.v } : { all: TX.all, f: TX.fAll, s: TX.sAll, v: TX.vAll };
  $$('#tabs .tab').forEach((b) => { const t = b.dataset.t; b.hidden = t === 'all' && !has; b.setAttribute('aria-selected', t === st.t ? 'true' : 'false'); b.firstChild.textContent = lab[t]; b.lastChild.textContent = cnt[t]; });
  // tananyag-szűrő: az a tananyag, amelyben az adott nézetben nincs találat, halvány
  const base = st.t === 'f' ? R.f : st.t === 's' ? R.s : st.t === 'v' ? R.v : R.f.concat(R.s, R.v);
  const live = new Set(); base.forEach((e) => e.apps.forEach((a) => live.add(a)));
  $$('#chips .chip').forEach((b) => { const a = b.dataset.app; b.setAttribute('aria-pressed', a === st.app ? 'true' : 'false'); if (a) b.disabled = !live.has(a) && a !== st.app; });
  { const box = $('#chips'), on = $('#chips .chip[aria-pressed="true"]'); if (on && box.scrollWidth > box.clientWidth + 4) box.scrollLeft = Math.max(0, on.offsetLeft - box.offsetLeft - (box.clientWidth - on.offsetWidth) / 2); }   // telefonon a kiválasztott tananyag látsszon a vízszintesen görgethető sorban
  // számláló
  const c = $('#count');
  c.textContent = st.t === 'f' ? fmt(TX.cF, { n: f.length, N: F.length }) : st.t === 's' ? fmt(TX.cS, { n: s.length, N: S.length }) : st.t === 'v' ? fmt(TX.cV, { n: v.length, N: V.length }) : (cnt.all === 1 ? TX.cAll1 : fmt(TX.cAll, { n: cnt.all }));
  $('#hint').textContent = '';
  const res = $('#res'), abc = $('#abc'); abc.hidden = true; gl = []; gshown = 0; if (io) io.disconnect();
  const near = R.near ? '<p class="near">' + esc(TX.near) + '</p>' : '';
  const empty = '<div class="none"><b>' + esc(TX.none) + '</b><p>' + esc(TX.noneTip) + '</p></div>';
  let h = '', gcount = 0;
  if (st.t === 'f') {
    if (!f.length) h = empty; else { h = near + glossary(f, R.tk); gcount = BATCH; if (!has) abcBar(f); }
  } else if (st.t === 's') {
    h = !s.length ? empty : has ? near + '<div class="sl">' + s.map(secRow).join('') + '</div>' : toc(s);
  } else if (st.t === 'v') {
    h = !v.length ? empty : near + '<div class="vg">' + v.map(vidCard).join('') + '</div>';
  } else {
    if (!cnt.all) h = empty;
    else {
      h = near;
      if (p.length) h += '<h2 class="rh">' + esc(TX.hP) + '<i>' + p.length + '</i></h2><div class="sl">' + p.map(pageRow).join('') + '</div>';
      if (f.length) { h += '<h2 class="rh">' + esc(TX.hF) + '<i>' + f.length + '</i></h2>' + glossary(f.slice(0, 6), R.tk, true); gcount = 6; if (f.length > 6) h += '<button class="morebtn" type="button" data-go="f">' + esc(fmt(TX.more, { n: f.length, a: art(f.length) })) + '</button>'; }
      if (s.length) { h += '<h2 class="rh">' + esc(TX.hS) + '<i>' + s.length + '</i></h2><div class="sl">' + s.slice(0, 8).map(secRow).join('') + '</div>'; if (s.length > 8) h += '<button class="morebtn" type="button" data-go="s">' + esc(fmt(TX.more, { n: s.length, a: art(s.length) })) + '</button>'; }
      if (v.length) { h += '<h2 class="rh">' + esc(TX.hV) + '<i>' + v.length + '</i></h2><div class="vg">' + v.slice(0, 6).map(vidCard).join('') + '</div>'; if (v.length > 6) h += '<button class="morebtn" type="button" data-go="v">' + esc(fmt(TX.more, { n: v.length, a: art(v.length) })) + '</button>'; }
    }
  }
  res.innerHTML = h; hl(res, R.tk);
  if (gcount) {
    // frissítés vagy visszalépés után (keep-pos) a teljes lista kell, hogy az oldal ugyanoda térhessen vissza
    const all = window.__keepPos && window.__keepPos.restoring;
    growG(all ? gl.length : gcount);
    const more = $('#gmore');
    if (more) { more.hidden = gshown >= gl.length; if ('IntersectionObserver' in window) { io = new IntersectionObserver((es) => { if (es.some((x) => x.isIntersecting)) growG(gshown + BATCH); }, { rootMargin: '900px 0px' }); io.observe(more); } }
  }
  after(); syncUrl();
}

/* ---------- események ---------- */
buildBars();
const inp = $('#q'); inp.value = st.q;
// keskeny kijelzőn rövid felirat a keresőmezőben, hogy ne vágódjon le
{ const long = inp.placeholder, mq = matchMedia('(max-width: 640px)'); const set = () => { inp.placeholder = mq.matches ? TX.phShort : long; }; set(); if (mq.addEventListener) mq.addEventListener('change', set); else if (mq.addListener) mq.addListener(set); }
let inTm = 0;
function setQ(v, now) { const was = st.q.trim() !== ''; st.q = v; const is = v.trim() !== ''; if (is && !was) st.t = 'all'; if (!is && st.t === 'all') st.t = 'f'; clearTimeout(inTm); if (now) render(); else inTm = setTimeout(render, 90); }
function toResults() { const y = $('#sbox').getBoundingClientRect().top + scrollY - $('.top').offsetHeight - 10; if (Math.abs(scrollY - y) > 4) scrollTo({ top: Math.max(0, y), behavior: 'auto' }); }
inp.addEventListener('input', () => { const first = st.q.trim() === '' && inp.value.trim() !== ''; setQ(inp.value, first); if (first) toResults(); });
$('#sbox').addEventListener('submit', (e) => { e.preventDefault(); setQ(inp.value, true); inp.blur(); toResults(); });
$('#qx').addEventListener('click', () => { inp.value = ''; setQ('', true); inp.focus(); });
$('#sugg').addEventListener('click', (e) => { const b = e.target.closest('button[data-q]'); if (!b) return; inp.value = b.dataset.q; setQ(b.dataset.q, true); toResults(); });
$('#tabs').addEventListener('click', (e) => { const b = e.target.closest('.tab'); if (!b) return; st.t = b.dataset.t; render(); });
$('#chips').addEventListener('click', (e) => { const b = e.target.closest('.chip'); if (!b || b.disabled) return; st.app = b.dataset.app === st.app ? '' : b.dataset.app; render(); });
$('#abc').addEventListener('click', (e) => { const b = e.target.closest('button[data-l]'); if (!b) return; const i = gl.findIndex((x) => letter(x.p) === b.dataset.l); if (i < 0) return; growG(i + 15); const el = $('#gg').children[i]; if (el) el.scrollIntoView({ block: 'start', behavior: 'auto' }); });
$('#res').addEventListener('click', (e) => {
  const go = e.target.closest('button[data-go]'); if (go) { st.t = go.dataset.go; render(); const y = $('#fbar').getBoundingClientRect().top + scrollY - $('.top').offsetHeight; scrollTo({ top: Math.max(0, y), behavior: 'auto' }); return; }
  if (e.target.closest('#gmore')) { growG(gshown + BATCH); return; }
  const b = e.target.closest('button.stc'); if (!b) return;
  // több tananyagban szereplő fogalom: a választott tananyag meghatározása és hivatkozása jelenik meg
  const cardEl = b.closest('.gc'), ent = gl[+cardEl.dataset.i]; if (!ent) return; const k = ent.apps.indexOf(b.dataset.app); if (k < 0) return; const o = ent.o[k];
  $$('button.stc', cardEl).forEach((x) => { const on = x === b; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on ? 'true' : 'false'); });
  cardEl.style.setProperty('--c', cvar(AP[o[0]].c)); const d = $('.gc-d', cardEl); d.classList.remove('rag', 'twr', 'fj', 'fj-c', 'fj-l'); d.innerHTML = o[2]; hl(cardEl, gtk.length ? gtk : []); $('.gc-go', cardEl).setAttribute('href', url(o[0], o[1])); after();
});
addEventListener('keydown', (e) => { if (e.key === '/' && document.activeElement !== inp && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); inp.focus(); inp.select(); } else if (e.key === 'Escape' && document.activeElement === inp && inp.value) { inp.value = ''; setQ('', true); } });
$('#themeBtn').addEventListener('click', () => { const r = document.documentElement; const cur = r.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'); const nx = cur === 'dark' ? 'light' : 'dark'; r.dataset.theme = nx; try { localStorage.setItem('alap-theme', nx); } catch (e) {} });
{ const sw = $('#langSw'); sw.addEventListener('click', () => { try { localStorage.setItem('alap-lang', EN ? 'hu' : 'en'); } catch (e) {} const u = new URLSearchParams(); if (st.t !== 'f' && !st.q.trim()) u.set('t', st.t); if (st.app) u.set('a', st.app); const qs = u.toString(); sw.setAttribute('href', sw.getAttribute('href').split('?')[0] + (qs ? '?' + qs : '')); }); }
// a ragadós szűrősáv magassága (a horgonyra ugrás és a betűsáv ehhez igazodik)
{ const fb = $('#fbar'), set = () => document.documentElement.style.setProperty('--fbh', fb.offsetHeight + 'px'); set(); if ('ResizeObserver' in window) new ResizeObserver(set).observe(fb); else addEventListener('resize', set); }
render();
