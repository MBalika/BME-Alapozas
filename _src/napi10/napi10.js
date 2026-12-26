/* ===== Napi 10 kérdés – működés =====
   Adat: window.NAPI10 (adat-hu.js / adat-en.js, a build.py írja):
     apps: { kulcs: { n: állomás, c: színsorszám, name, sh: rövid név, u: cím } }, order: [kulcsok],
     q: [ [azonosító, app, állítás (HTML), helyes válasz (1 = igaz, 0 = hamis), magyarázat (HTML)], … ]
   Állapot: csak ebben a böngészőben, localStorage 'alap-n10-v1':
     it: { azonosító: [doboz 1–6, esedékesség (napsorszám), hányszor látta, hányszor rontotta] }
     day: { d: nap, ids: a kör állításai, res: [1/0 …], k: hányadik kör aznap }, streak: { n, last, best }, apps: [kiválasztott állomások] | null, tot: { ok, bad },
     hist: { nap: aznap befejezett körök száma } (az utolsó 60 nap)
   Ismétlés (Leitner-dobozok): rossz válasz → 1. doboz, másnap visszajön; jó válasz → eggyel feljebb,
   a dobozok közei 1, 3, 7, 16, 35, 90 nap. Az elsőre tudott állítás 7 nap múlva kerül elő újra.
   Egy kör: a korábban elrontott esedékesek (legfeljebb 8), a már tudott esedékesekkel együtt legfeljebb 5 ismétlés, a többi új állítás –
   az újak a tananyagok között felváltva, a legkevesebbet látott tananyaggal kezdve. */
const D = window.NAPI10 || { apps: {}, order: [], q: [] };
const AP = D.apps;
const Q = D.q.map((e) => ({ id: e[0], app: e[1], s: e[2], a: e[3], e: e[4] }));
const QI = new Map(Q.map((q) => [q.id, q]));
const KEY = 'alap-n10-v1', N = 10, IV = [0, 1, 3, 7, 16, 35, 90];
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const fmt = (s, o) => s.replace(/\{(\w+)\}/g, (m, k) => (k in o ? o[k] : m));
const cvar = (c) => 'var(--c' + c + ')';
const az = (n) => (n === 1 || /^5/.test(String(n)) ? 'az' : 'a');   // magyar névelő a szám előtt (1–99)
const ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>';
const CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5 10 17.5 19 7"/></svg>';
const REDO = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 8a5 5 0 1 1-1.6-3.7"/><path d="M13.4 2.4v3h-3"/></svg>';
const CROSS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>';
const today = () => { const d = new Date(); return Math.floor((d.getTime() - d.getTimezoneOffset() * 60000) / 86400000); };

/* ---------- állapot ---------- */
function fresh() { return { v: 1, it: {}, day: null, streak: { n: 0, last: 0, best: 0 }, apps: null, tot: { ok: 0, bad: 0 }, hist: {} }; }
function load() { try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s && s.v === 1 && s.it && s.streak && s.tot) { if (!s.hist) s.hist = {}; return s; } } catch (e) {} return fresh(); }
let S = load();
function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }
const selApps = () => { const a = (S.apps || []).filter((k) => AP[k]); return a.length ? a : D.order.slice(); };
const pool = () => { const a = selApps(); return Q.filter((q) => a.includes(q.app)); };
// véletlen, de a naphoz kötött sorrend (újratöltve ugyanaz a kör marad)
function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function shuffle(arr, r) { const a = arr.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

function pickRound(k) {
  const t = today(), P = pool(), r = rng(t * 7919 + k * 104729 + 17);
  const due = P.filter((q) => S.it[q.id] && S.it[q.id][1] <= t).sort((a, b) => S.it[a.id][0] - S.it[b.id][0] || S.it[a.id][1] - S.it[b.id][1]);
  // új állítások: állomásonként felváltva, a legkevesebbet látott állomással kezdve; állomáson belül véletlen sorrendben
  const by = {}; shuffle(P.filter((q) => !S.it[q.id]), r).forEach((q) => { (by[q.app] = by[q.app] || []).push(q); });
  const seen = {}; P.forEach((q) => { if (S.it[q.id]) seen[q.app] = (seen[q.app] || 0) + 1; });
  const order = shuffle(Object.keys(by), r).sort((a, b) => (seen[a] || 0) - (seen[b] || 0));
  const nw = []; for (let i = 0; ; i++) { let any = false; for (const a of order) if (by[a][i]) { nw.push(by[a][i]); any = true; } if (!any) break; }
  // visszatérők: előbb a korábban elrontottak (1–2. doboz, legfeljebb 8), aztán a már tudottak – de ezekkel együtt legfeljebb 5,
  // hogy amíg van új állítás, minden körbe jusson belőle (a korábban elrontott mindig elsőbbséget kap)
  const weak = due.filter((q) => S.it[q.id][0] <= 2), known = due.filter((q) => S.it[q.id][0] > 2);
  const pw = weak.slice(0, 8), pk = known.slice(0, Math.max(0, 5 - pw.length));
  let out = pw.concat(pk, nw.slice(0, N - pw.length - pk.length));
  if (out.length < N) out = out.concat(due.filter((q) => !out.includes(q)).slice(0, N - out.length));   // ha elfogyott az új: további esedékesek
  if (out.length < N) { const rest = P.filter((q) => !out.includes(q)).sort((a, b) => (S.it[a.id] ? S.it[a.id][1] : 0) - (S.it[b.id] ? S.it[b.id][1] : 0)); out = out.concat(rest.slice(0, N - out.length)); }
  return shuffle(out, r).map((q) => q.id);
}
function round() {   // a mai, folyamatban lévő vagy befejezett kör (ha van)
  const t = today(); if (!S.day || S.day.d !== t) return null;
  S.day.ids = S.day.ids.filter((id) => QI.has(id)); return S.day;
}
function startRound() {
  const t = today(), prev = round(); const k = prev ? (prev.k || 0) + 1 : 0;
  S.day = { d: t, ids: pickRound(k), res: [], k }; save();
}
function answer(q, val) {
  const t = today(), ok = val === q.a; let st = S.it[q.id];
  if (!st) st = S.it[q.id] = ok ? [3, t + IV[3], 1, 0] : [1, t + IV[1], 1, 1];
  else { st[2]++; if (ok) st[0] = Math.min(6, st[0] + 1); else { st[0] = 1; st[3]++; } st[1] = t + IV[st[0]]; }
  S.tot[ok ? 'ok' : 'bad']++; S.day.res.push(ok ? 1 : 0);
  if (S.day.res.length >= S.day.ids.length) { const s = S.streak; if (s.last !== t) { s.n = s.last === t - 1 ? s.n + 1 : 1; s.last = t; s.best = Math.max(s.best || 0, s.n); }
    S.hist[t] = (S.hist[t] || 0) + 1; for (const d in S.hist) if (+d < t - 60) delete S.hist[d]; }
  save(); return ok;
}
const streakNow = () => (S.streak.last >= today() - 1 ? S.streak.n : 0);
const dueCount = () => { const t = today(); return pool().filter((q) => S.it[q.id] && S.it[q.id][1] <= t).length; };

/* ---------- kirajzolás ---------- */
const stage = $('#stage'), wrapEl = stage.parentElement;
const setWrap = (c) => { wrapEl.classList.toggle('is-q', c === 'q'); wrapEl.classList.toggle('is-sum', c === 'sum'); };
const chip = (app, extra) => { const A = AP[app]; return '<span class="stc" style="--c:' + cvar(A.c) + '"><i>' + A.n + '</i>' + esc(A.sh) + (extra || '') + '</span>'; };
const openLink = (app) => '<a class="q-go" href="' + esc(AP[app].u) + '" target="_blank" rel="noopener">' + TX.open + ARROW + '</a>';
let setHTMLmemo = new WeakMap();
function setHTML(el, h) { if (setHTMLmemo.get(el) === h) return; setHTMLmemo.set(el, h); el.innerHTML = h; }
function after() { if (window.__kfmt) window.__kfmt.rag(); }

function stats() {
  const seenIds = Object.keys(S.it).filter((id) => QI.has(id)), tot = S.tot.ok + S.tot.bad;
  setHTML($('#stStreak'), String(streakNow()));
  setHTML($('#stSeen'), seenIds.length + '<small> / ' + Q.length + '</small>');
  setHTML($('#stAcc'), tot ? Math.round(100 * S.tot.ok / tot) + '<small> %</small>' : '–');
  setHTML($('#stDue'), String(dueCount()));
}
function progress() {
  const a = selApps(); let h = '';
  for (const k of D.order) {
    const A = AP[k], qs = Q.filter((q) => q.app === k), seen = qs.filter((q) => S.it[q.id]), sure = seen.filter((q) => S.it[q.id][0] >= 3), weak = seen.filter((q) => S.it[q.id][0] <= 1);
    const on = a.includes(k);
    h += '<button type="button" class="pr' + (on ? ' on' : '') + '" data-app="' + k + '" aria-pressed="' + (on ? 'true' : 'false') + '" style="--c:' + cvar(A.c) + '"><i>' + A.n + '</i><span class="pr-n">' + esc(A.sh) + '</span><span class="pr-b" aria-hidden="true"><u style="width:' + (100 * seen.length / qs.length).toFixed(1) + '%"></u><s style="width:' + (100 * sure.length / qs.length).toFixed(1) + '%"></s></span><span class="pr-c"><span>' + sure.length + ' / ' + qs.length + '<small> ' + esc(TX.prC) + '</small></span>' + (weak.length ? '<em title="' + esc(TX.prW) + '">' + REDO + weak.length + '<small> ' + esc(TX.prW) + '</small></em>' : '') + '</span><b class="pr-x" aria-hidden="true">' + CHECK + '</b></button>';
  }
  setHTML($('#prog'), h);
  $('#progAll').hidden = a.length === D.order.length;
}
function dots(R, cur) { let h = ''; for (let i = 0; i < R.ids.length; i++) h += '<i class="' + (i < R.res.length ? (R.res[i] ? 'ok' : 'bad') : i === cur ? 'cur' : '') + '"></i>'; return '<div class="dots" role="img" aria-label="' + esc(fmt(TX.dots, { i: Math.min(R.ids.length, cur + 1), n: R.ids.length })) + '">' + h + '</div>'; }

function mix(R) { let h = ''; R.ids.forEach((id, i) => { const A = AP[QI.get(id).app]; h += '<i class="' + (i < R.res.length ? (R.res[i] ? 'ok' : 'bad') : '') + '" style="--c:' + cvar(A.c) + '" title="' + esc(A.sh) + '">' + A.n + '</i>'; }); return '<div class="mix" role="img" aria-label="' + esc(TX.mixA) + '">' + h + '</div>'; }
const WD = (() => { try { const f = new Intl.DateTimeFormat(EN ? 'en-GB' : 'hu', { weekday: 'short', timeZone: 'UTC' }); return (d) => f.format(new Date(d * 86400000)).replace('.', ''); } catch (e) { return () => ''; } })();
function week() { const t = today(); let h = ''; for (let d = t - 6; d <= t; d++) h += '<span class="' + (S.hist[d] ? 'on' : '') + (d === t ? ' td' : '') + '"><i>' + (S.hist[d] ? CHECK : '') + '</i><small>' + esc(WD(d)) + '</small></span>'; return '<div class="wk"><div class="wk-h">' + esc(TX.weekH) + '</div><div class="wk-d">' + h + '</div></div>'; }
function viewStart() {
  let R = round(); if (!R || !R.ids.length) { startRound(); R = round(); }
  const mid = R.res.length > 0 && R.res.length < R.ids.length;
  const nd = mid ? 0 : R.ids.filter((id) => S.it[id]).length, nn = R.ids.length - nd;
  let h = '<div class="ncard start"><div class="kick2">' + esc(TX.todayK) + '</div><h2>' + esc(mid ? TX.contH : TX.startH) + '</h2>';
  h += '<p class="n-p">' + esc(mid ? fmt(TX.contP, { i: R.res.length, n: R.ids.length }) : fmt(nd ? (nn ? TX.startP : TX.startPR) : TX.startP0, { due: nd, nw: nn, n: R.ids.length, tot: pool().length })) + '</p>';
  h += mix(R);
  h += '<button type="button" class="nbtn pri big" data-act="' + (mid ? 'cont' : 'start') + '">' + esc(mid ? fmt(TX.contB, { i: R.res.length + 1, a: az(R.res.length + 1) }) : TX.startB) + ARROW + '</button>';
  h += '<p class="n-hint">' + esc(TX.pickHint) + '</p>' + week();
  h += '<div class="how">' + [TX.how1, TX.how2, TX.how3].map((t, i) => '<div><b>' + (i + 1) + '</b><span>' + esc(t) + '</span></div>').join('') + '</div></div>';
  setWrap(''); stage.innerHTML = h; after();
}
let answered = null;
function viewQuestion() {
  const R = round(); if (!R) return viewStart(); const i = R.res.length; if (i >= R.ids.length) return viewSummary();
  const q = QI.get(R.ids[i]), st = S.it[q.id]; answered = null;
  let h = '<div class="ncard q" style="--c:' + cvar(AP[q.app].c) + '">' + dots(R, i) + '<div class="q-top">' + chip(q.app) + '<span class="q-tag ' + (st ? 'rev' : 'new') + '">' + esc(st ? TX.tagRev : TX.tagNew) + '</span><span class="q-no">' + (i + 1) + ' / ' + R.ids.length + '</span></div>';
  const len = q.s.replace(/<[^>]+>/g, '').length;
  h += '<p class="q-s' + (len > 125 ? ' lg' : len > 85 ? ' md' : '') + '" id="qS">' + q.s + '</p>';
  h += '<div class="q-btns"><button type="button" class="qb t" data-v="1"><b>' + CHECK + '</b>' + esc(TX.yes) + '<kbd>' + TX.keyT + '</kbd></button><button type="button" class="qb f" data-v="0"><b>' + CROSS + '</b>' + esc(TX.no) + '<kbd>' + TX.keyF + '</kbd></button></div>';
  h += '<div class="q-fb" id="qFb" aria-live="polite" hidden></div><div class="q-keys" aria-hidden="true">' + esc(TX.keys) + '</div></div>';
  setWrap('q'); stage.innerHTML = h; after();
}
function showFeedback(q, val, ok) {
  const R = round(), last = R.res.length >= R.ids.length, card = $('.ncard.q');
  card.classList.add(ok ? 'is-ok' : 'is-bad');
  $$('.qb', card).forEach((b) => { const v = +b.dataset.v; b.disabled = true; b.classList.add(v === q.a ? 'right' : 'dim'); if (v === val && !ok) b.classList.add('wrong'); });
  const dd = $('.dots', card); if (dd) dd.outerHTML = dots(R, -1);
  const fb = $('#qFb');
  fb.innerHTML = '<div class="q-v ' + (ok ? 'ok' : 'bad') + '"><b>' + (ok ? CHECK : CROSS) + '</b><span>' + esc(ok ? TX.vOk : TX.vBad) + ' ' + esc(q.a ? TX.isTrue : TX.isFalse) + '</span></div><p class="q-e">' + q.e + '</p>' +
    (ok ? '' : '<p class="q-back">' + esc(TX.back) + '</p>') +
    '<div class="q-act">' + openLink(q.app) + '<button type="button" class="nbtn pri" data-act="next" id="qNext">' + esc(last ? TX.toSum : TX.next) + ARROW + '</button></div>';
  fb.hidden = false; after();
  const nx = $('#qNext'); if (nx) { try { nx.focus({ preventScroll: true }); } catch (e) {} }
  // telefonon a magyarázat és a „Következő” gomb kerüljön a képbe
  requestAnimationFrame(() => { const r = fb.getBoundingClientRect(); if (r.bottom > innerHeight - 8) scrollBy({ top: Math.min(r.bottom - innerHeight + 16, r.top - 90), behavior: 'smooth' }); });
}
function viewSummary() {
  const R = round(); if (!R) return viewStart();
  const ok = R.res.reduce((a, b) => a + b, 0), n = R.ids.length, t = today();
  const miss = R.ids.filter((id, i) => !R.res[i]).map((id) => QI.get(id));
  const tomorrow = pool().filter((q) => S.it[q.id] && S.it[q.id][1] === t + 1).length;
  const head = ok === n ? TX.s10 : ok >= n * 0.8 ? TX.s8 : ok >= n * 0.5 ? TX.s5 : TX.s0;
  const C = 2 * Math.PI * 52;
  let h = '<div class="ncard sum"><div class="kick2">' + esc(TX.sumK) + '</div>';
  h += '<div class="ring" role="img" aria-label="' + ok + ' / ' + n + '"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="52" class="rb"/><circle cx="60" cy="60" r="52" class="rf" stroke-dasharray="' + C.toFixed(1) + '" stroke-dashoffset="' + (C * (1 - ok / n)).toFixed(1) + '"/></svg><span><b>' + ok + '</b><small>/ ' + n + '</small></span></div>';
  h += '<h2>' + esc(head) + '</h2>';
  h += '<div class="sum-f"><span><b>' + streakNow() + '</b>' + esc(TX.fStreak) + '</span><span><b>' + tomorrow + '</b>' + esc(TX.fTom) + '</span><span><b>' + Object.keys(S.it).filter((id) => QI.has(id)).length + '</b>' + esc(fmt(TX.fSeen, { N: Q.length })) + '</span></div>';
  h += '<div class="sum-b"><button type="button" class="nbtn pri" data-act="again">' + esc(TX.again) + ARROW + '</button><a class="nbtn line" href="' + esc(TX.searchU) + '">' + esc(TX.search) + '</a></div>';
  if (miss.length) {
    h += '<h3 class="ms-h">' + esc(fmt(TX.missH, { n: miss.length })) + '</h3><div class="ms">';
    for (const q of miss) h += '<article class="msc" style="--c:' + cvar(AP[q.app].c) + '">' + chip(q.app) + '<p class="ms-s">' + q.s + '</p><p class="ms-v"><b>' + esc(q.a ? TX.isTrue : TX.isFalse) + '</b></p><p class="ms-e">' + q.e + '</p>' + openLink(q.app) + '</article>';
    h += '</div>';
  } else h += '<p class="n-hint">' + esc(TX.noMiss) + '</p>';
  h += '</div>';
  setWrap('sum'); stage.innerHTML = h; after();
}
function view() { const R = round(); stats(); progress(); if (!R || !R.res.length) return viewStart(); if (R.res.length >= R.ids.length) return viewSummary(); return viewStart(); }
function toStage() { const y = $('#stageTop').getBoundingClientRect().top + scrollY - $('.top').offsetHeight - 12; if (scrollY > y + 4 || innerWidth < 900) scrollTo({ top: Math.max(0, y), behavior: 'auto' }); }

/* ---------- események ---------- */
function act(a) {
  if (a === 'start' || a === 'again') { const R = round(); if (!R || !R.ids.length || R.res.length >= R.ids.length) startRound(); stats(); viewQuestion(); toStage(); }
  else if (a === 'cont') { viewQuestion(); toStage(); }
  else if (a === 'next') { const R = round(); stats(); progress(); if (R && R.res.length >= R.ids.length) viewSummary(); else viewQuestion(); toStage(); }
}
function give(val) { const R = round(); if (!R) { view(); return; } if (answered !== null) return; const q = QI.get(R.ids[R.res.length]); if (!q) return; answered = val; const ok = answer(q, val); showFeedback(q, val, ok); stats(); progress(); }
stage.addEventListener('click', (e) => { const b = e.target.closest('[data-act]'); if (b) { act(b.dataset.act); return; } const v = e.target.closest('.qb'); if (v && !v.disabled) give(+v.dataset.v); });
addEventListener('keydown', (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|TEXTAREA|SELECT)$/.test((e.target.tagName || ''))) return; const k = e.key.toLowerCase();
  if ($('.ncard.q') && answered === null) { if (k === TX.keyT.toLowerCase() || k === 'arrowleft') { e.preventDefault(); give(1); } else if (k === TX.keyF.toLowerCase() || k === 'arrowright') { e.preventDefault(); give(0); } }
  else if ($('#qNext') && (k === 'enter' || k === ' ' || k === 'arrowright') && document.activeElement !== $('#qNext')) { e.preventDefault(); act('next'); }
});
// állomásválasztó: legalább egy állomás marad; a mai, még el nem kezdett kör az új választással indul
$('#prog').addEventListener('click', (e) => {
  const b = e.target.closest('.pr'); if (!b) return; let a = selApps(); const k = b.dataset.app;
  if (a.includes(k)) { if (a.length === 1) return; a = a.filter((x) => x !== k); } else a = D.order.filter((x) => a.includes(x) || x === k);
  S.apps = a.length === D.order.length ? null : a; const R = round(); if (R && !R.res.length) S.day = null; save(); stats(); progress(); if (!$('.ncard.q') && !$('.ncard.sum')) viewStart();
});
$('#progAll').addEventListener('click', () => { S.apps = null; const R = round(); if (R && !R.res.length) S.day = null; save(); stats(); progress(); if (!$('.ncard.q') && !$('.ncard.sum')) viewStart(); });
{ const rb = $('#resetBtn'); let armed = 0; rb.addEventListener('click', () => { if (Date.now() - armed < 4000) { S = fresh(); save(); armed = 0; rb.textContent = TX.reset; view(); } else { armed = Date.now(); rb.textContent = TX.resetSure; setTimeout(() => { if (armed && Date.now() - armed >= 3900) { armed = 0; rb.textContent = TX.reset; } }, 4000); } }); }
$('#themeBtn').addEventListener('click', () => { const r = document.documentElement; const cur = r.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'); const nx = cur === 'dark' ? 'light' : 'dark'; r.dataset.theme = nx; try { localStorage.setItem('alap-theme', nx); } catch (e) {} });
$('#langSw').addEventListener('click', () => { try { localStorage.setItem('alap-lang', EN ? 'hu' : 'en'); } catch (e) {} });
// a nyitóoldal haladástérképéről érkezve (…/napi10?t=tervezes,teherbiras) csak a megadott tananyagokból kérdez:
// a választó erre áll, és ha a mai kör még nem indult el (vagy már kész), új kör áll össze ezekből; a félbehagyott kör megmarad
{ let t = null; try { t = new URLSearchParams(location.search).get('t'); } catch (e) {}
  if (t) { const want = t.split(','), a = D.order.filter((k) => want.includes(k));
    if (a.length) { S.apps = a.length === D.order.length ? null : a; const R = round(); if (!R || !R.res.length || R.res.length >= R.ids.length) { if (R && !R.res.length) S.day = null; startRound(); } save(); }
    try { history.replaceState(null, '', location.pathname + location.search.replace(/([?&])t=[^&]*(&|$)/, (m, a, b) => (b ? a : '')) + location.hash); } catch (e) {} } }
// másik lapon vagy másnap visszatérve az állapot frissül
let seenDay = today();
document.addEventListener('visibilitychange', () => { if (document.visibilityState !== 'visible' || $('.ncard.q')) return; const n = load(), t = today(); if (JSON.stringify(n) === JSON.stringify(S) && t === seenDay) return; S = n; seenDay = t; view(); });
view();
