/* ===== Vizsgakérdések – szűrés, keresés, a válaszok megnyitása, „tudom” jelölés, tételhúzás =====
   Állapot: localStorage 'alap-kerdesek-v1' = { v:1, ok:{ '<fejezet>-<a bank kérdésszáma>': 1 } } – csak ebben a böngészőben. */
const KEY = 'alap-kerdesek-v1';
const load = () => { try { const s = JSON.parse(localStorage.getItem(KEY) || '{}'); return s && s.v === 1 && s.ok ? s : { v: 1, ok: {} }; } catch (e) { return { v: 1, ok: {} }; } };
let S = load();
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* privát mód: csak erre a megnyitásra szól */ } };
const Q = {}, CH = {};
D.ch.forEach((c) => { CH[c.no] = c; c.q.forEach((q) => { q.ch = c; Q[q.id] = q; }); });
const setText = (el, t) => { t = String(t); if (el && el.textContent !== t) el.textContent = t; };
const setAttr = (el, k, v) => { v = String(v); if (el && el.getAttribute(k) !== v) el.setAttribute(k, v); };
const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/<[^>]+>/g, ' ').replace(/[\u00ad\u2060]/g, '').replace(/[\u00a0\u202f]/g, ' ');
const ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8"/></svg>';
const st = { ch: 0, todo: false, q: '' };

/* ----- téma ----- */
$('#themeBtn').addEventListener('click', () => { const r = document.documentElement, dark = r.dataset.theme ? r.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; r.dataset.theme = dark ? 'light' : 'dark'; try { localStorage.setItem('alap-theme', r.dataset.theme); } catch (e) {} });

/* ----- a válasz felépítése (első megnyitáskor) ----- */
function answer(q) {
  const d = document.createElement('div'); d.className = 'kans';
  d.innerHTML = '<div class="klead"><small>' + TX.lead + '</small><p>' + q.a + '</p></div>' +
    (q.p.length && Array.isArray(q.p[0])
      ? '<div class="kblks">' + q.p.map((b) => '<section class="kblk"><h5 class="kbh">' + b[0] + '</h5><ul class="kpts">' + b[1].map((x) => '<li>' + x + '</li>').join('') + '</ul></section>').join('') + '</div>'
      : '<div class="kh">' + TX.points + '</div><ul class="kpts">' + q.p.map((x) => '<li>' + x + '</li>').join('') + '</ul>') +
    '<div class="kwhere"><small>' + TX.where + '</small><div class="klnks">' + q.l.map((l) => '<a class="klnk" href="' + l[2] + '" target="_blank" rel="noopener" style="--a:var(--c' + l[3] + ')"><i>' + l[4] + '</i><span><b>' + l[0] + '</b><small>' + l[1] + '</small></span>' + ARROW + '</a>').join('') + '</div></div>';
  return d;
}
function rate(id) {
  const d = document.createElement('div'); d.className = 'krate';
  d.innerHTML = '<button class="kok" type="button" data-ok="' + id + '" aria-pressed="' + (S.ok[id] ? 'true' : 'false') + '"><i aria-hidden="true"></i>' + TX.know + '</button>';
  return d;
}
function toggle(li, open, noFmt) {
  const btn = $('.kqh', li), pane = $('.kqa', li), will = open === undefined ? btn.getAttribute('aria-expanded') !== 'true' : open;
  if (will && !pane.firstChild) { pane.appendChild(answer(Q[li.dataset.id])); pane.appendChild(rate(li.dataset.id)); }
  setAttr(btn, 'aria-expanded', will); pane.hidden = !will; li.classList.toggle('open', will);
  if (will && !noFmt && window.__kfmt) window.__kfmt.rag(li);
  return will;
}

/* ----- haladás ----- */
function paint() {
  let all = 0;
  D.ch.forEach((c) => {
    let n = 0; c.q.forEach((q) => { const ok = !!S.ok[q.id]; if (ok) n++; const li = document.getElementById('k-' + q.id); if (li) { li.classList.toggle('ok', ok); const b = $('.kok', li); if (b) setAttr(b, 'aria-pressed', ok); setAttr($('.kst', li), 'title', ok ? TX.stOk : TX.stNo); } });
    all += n; const p = Math.round(100 * n / c.q.length), sec = document.getElementById('f' + c.no);
    sec.querySelector('.kchh').style.setProperty('--p', p); setText($('.kcnt b span', sec), n);
    const m = $('#mini a[data-ch="' + c.no + '"] i'); if (m) m.parentNode.style.setProperty('--p', p);
    setText($('.pch[data-ch="' + c.no + '"] small'), n + '/' + c.q.length);
  });
  setText($('#okN'), all); setText($('.pch.all small'), all + '/' + D.n);
  $('#ring').style.strokeDashoffset = (282.74 * (1 - all / D.n)).toFixed(2);
}
function mark(id, ok) { if (ok) S.ok[id] = 1; else delete S.ok[id]; save(); paint(); if (st.todo) apply(); }

/* ----- szűrés és keresés ----- */
function apply() {
  const words = norm(st.q).split(/\s+/).filter((w) => w.length > 1); let shown = 0;
  D.ch.forEach((c) => {
    const sec = document.getElementById('f' + c.no); let vis = 0;
    c.q.forEach((q) => {
      let ok = !st.ch || st.ch === c.no;
      if (ok && st.todo && S.ok[q.id]) ok = false;
      if (ok && words.length) { if (!q.s) q.s = norm(q.q + ' ' + q.a + ' ' + q.p.map((x) => (Array.isArray(x) ? x[0] + ' ' + x[1].join(' ') : x)).join(' ') + ' ' + q.l.map((l) => l[0]).join(' ')); ok = words.every((w) => q.s.includes(w)); }
      const li = document.getElementById('k-' + q.id); if (li.hidden === ok) li.hidden = !ok; if (ok) vis++;
    });
    if (sec.hidden === !!vis) sec.hidden = !vis; shown += vis;
  });
  const res = $('#res'), filt = words.length || st.todo;
  if (filt && shown) { setText(res, TX.res.replace('{n}', shown)); res.hidden = false; } else res.hidden = true;
  $('#empty').hidden = !!shown; $('#note').hidden = !shown;
  $$('.pch').forEach((b) => { const on = Number(b.dataset.ch || 0) === st.ch; b.classList.toggle('on', on); setAttr(b, 'aria-pressed', on); });
}
$$('.pch').forEach((b) => b.addEventListener('click', () => { st.ch = Number(b.dataset.ch || 0); apply(); const t = st.ch ? document.getElementById('f' + st.ch) : $('#kerdesek'); const y = t.getBoundingClientRect().top + scrollY - $('#bar').offsetHeight - 78; scrollTo({ top: Math.max(0, y), behavior: 'smooth' }); }));
{ let tm = 0; $('#q').addEventListener('input', (e) => { clearTimeout(tm); tm = setTimeout(() => { st.q = e.target.value; apply(); }, 140); }); }
$('#todoBtn').addEventListener('click', (e) => { st.todo = !st.todo; setAttr(e.currentTarget, 'aria-pressed', st.todo); apply(); });
$$('#mini a').forEach((a) => a.addEventListener('click', () => { st.ch = 0; apply(); }));

/* ----- kattintások a listában ----- */
// „Mindet kinyit”: a válaszok rövid szeletekben, felülről lefelé nyílnak, így az oldal közben is görgethető (telefonon sem fagy le)
const allJob = new WeakMap();
function setAll(items, open) {
  const sec = items[0] && items[0].closest('.kch'); if (!sec) return; const job = (allJob.get(sec) || 0) + 1; allJob.set(sec, job);
  if (!open) { items.forEach((li) => toggle(li, false, true)); return; }
  let i = 0;
  (function step() {
    if (allJob.get(sec) !== job) return; const t0 = performance.now();
    while (i < items.length && performance.now() - t0 < 20) { const li = items[i++]; if (!li.hidden && !li.classList.contains('open')) { toggle(li, true, true); if (window.__kfmt) window.__kfmt.later(li); } }
    if (i < items.length) setTimeout(step, 40);
  })();
}
$('#kerdesek').addEventListener('click', (e) => {
  const h = e.target.closest('.kqh'); if (h) { const li = h.parentNode, will = toggle(li); if (will && history.replaceState) history.replaceState(null, '', '#' + li.id); return; }
  const k = e.target.closest('.kok'); if (k) { mark(k.dataset.ok, k.getAttribute('aria-pressed') !== 'true'); return; }
  const a = e.target.closest('.kall'); if (a) { const sec = a.closest('.kch'), items = $$('.kq', sec).filter((li) => !li.hidden), open = !items.every((li) => li.classList.contains('open')); setAll(items, open); setText(a, open ? TX.closeAll : TX.openAll); }
});

/* ----- tételhúzás ----- */
const draw = { seen: new Set(), n: 0, ok: 0, cur: null, last: null };
function pool() { const ids = []; D.ch.forEach((c) => { if (st.ch && c.no !== st.ch) return; c.q.forEach((q) => ids.push(q.id)); }); return ids; }
function pick() { let p = pool().filter((id) => !draw.seen.has(id)); if (!p.length) { draw.seen.clear(); p = pool(); } const todo = p.filter((id) => !S.ok[id]), from = todo.length ? todo : p; return from[Math.floor(Math.random() * from.length)]; }
function drawShow(id) {
  const q = Q[id], box = $('#drawBox'); draw.cur = id; draw.seen.add(id);
  box.style.setProperty('--c', 'var(--c' + q.ch.c + ')');
  box.innerHTML = '<button class="kdx" type="button" data-x aria-label="' + TX.close + '"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button>' +
    '<div class="kdtag"><i>' + q.ch.no + '</i><span>' + q.ch.ts + '</span></div><div class="kdk">' + TX.drawn.replace('{n}', q.no) + '</div><h2 class="kdq" id="drawQ">' + q.q + '</h2>' +
    '<div class="kdans" id="drawA" hidden></div><div class="kdact" id="drawAct"><button class="kdb" type="button" data-show>' + TX.show + '</button><button class="kdb no" type="button" data-next>' + TX.other + '</button></div>' +
    '<p class="kdsum" id="drawSum"' + (draw.n ? '' : ' hidden') + '>' + (draw.n ? TX.sum.replace('{n}', draw.n).replace('{k}', draw.ok) : '') + '</p>';
  box.classList.remove('deal'); void box.offsetWidth; box.classList.add('deal'); box.scrollTop = 0;
  const f = $('[data-show]', box); if (f) f.focus({ preventScroll: true });
}
function drawOpen() { draw.last = document.activeElement; $('#draw').hidden = false; document.documentElement.classList.add('nosc'); drawShow(pick()); }
function drawClose() { $('#draw').hidden = true; document.documentElement.classList.remove('nosc'); $('#drawBox').innerHTML = ''; if (draw.last && draw.last.focus) draw.last.focus({ preventScroll: true }); }
$('#drawBtn').addEventListener('click', drawOpen);
$('#draw').addEventListener('click', (e) => {
  if (e.target === e.currentTarget || e.target.closest('[data-x]')) return drawClose();
  if (e.target.closest('[data-next]')) return drawShow(pick());
  if (e.target.closest('[data-show]')) {
    const a = $('#drawA'); a.appendChild(answer(Q[draw.cur])); a.hidden = false;
    $('#drawAct').innerHTML = '<button class="kdb no" type="button" data-res="0">' + TX.notYet + '</button><button class="kdb yes" type="button" data-res="1">' + TX.knew + '</button>';
    if (window.__kfmt) window.__kfmt.rag($('#draw')); return;
  }
  const r = e.target.closest('[data-res]'); if (r) { const ok = r.dataset.res === '1'; draw.n++; if (ok) draw.ok++; mark(draw.cur, ok); drawShow(pick()); }
});
addEventListener('keydown', (e) => { if (e.key === 'Escape' && !$('#draw').hidden) drawClose(); });

/* ----- közvetlen hivatkozás: #k-<fejezet>-<szám> megnyitja a kérdést, #huzas a tételhúzást ----- */
function route(first) {
  const h = decodeURIComponent(location.hash.slice(1));
  if (h === 'huzas') { if ($('#draw').hidden) drawOpen(); return; }
  const li = /^k-\d+-\d+$/.test(h) ? document.getElementById(h) : null; if (!li) return;
  if (li.hidden) { st.ch = 0; st.todo = false; st.q = ''; $('#q').value = ''; setAttr($('#todoBtn'), 'aria-pressed', false); apply(); }
  toggle(li, true);
  const go = (how) => { const y = li.getBoundingClientRect().top + scrollY - $('#bar').offsetHeight - 76; scrollTo({ top: Math.max(0, y), behavior: how }); };
  if (!first) { setTimeout(() => go('smooth'), 30); return; }
  // betöltéskor a betűk és az elválasztás még mozgatják a sorokat: néhányszor újraigazít, amíg a felhasználó hozzá nem nyúl
  let live = true; const stop = () => { live = false; }; ['wheel', 'touchstart', 'pointerdown', 'keydown'].forEach((ev) => addEventListener(ev, stop, { once: true, passive: true }));
  [350, 1100, 2200, 3600].forEach((t) => setTimeout(() => { if (live) go('instant'); }, t));
}
addEventListener('hashchange', () => route(false));
addEventListener('storage', (e) => { if (e.key === KEY) { S = load(); paint(); } });
if (matchMedia('(max-width: 560px)').matches) $('#q').placeholder = TX.searchShort;
paint(); apply(); route(true);
