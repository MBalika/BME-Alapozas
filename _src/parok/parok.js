/* „Ne keverd össze!” – nézetek: csempék (#), egy pár (#<id>), vegyes kör (#vegyes).
   Állapot a böngészőben: localStorage 'alap-parok-v1' = { v:1, ok:{<id>:1}, mix:<legjobb vegyes eredmény> } – belépés nélkül.
   A DOM csak változáskor íródik (a formázó őr miatt); a mozgás CSS-animáció. */
const KEY = 'alap-parok-v1';
const load = () => { let s = null; try { s = JSON.parse(localStorage.getItem(KEY)); } catch (e) {} return s && s.v === 1 && s.ok ? s : { v: 1, ok: {}, mix: 0 }; };
let S = load();
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };
const grid = $('#grid'), view = $('#view'), hero = $('#hero'), bar = $('#bar'), note = $('#note');
const N = D.order.length;
const setText = (e, t) => { if (e && e.textContent !== String(t)) e.textContent = t; };
const shuffle = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const tileOf = (id) => grid.querySelector('.tile[data-id="' + id + '"]');
const CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5 10 17.5 19 7"/></svg>';

/* ---- haladás: a hős gyűrűje és a csempék pipái ---- */
function progress() {
  const n = D.order.filter((id) => S.ok[id]).length;
  setText($('#okN'), n);
  const ring = $('#ring'), off = (282.74 * (1 - n / N)).toFixed(2); if (ring.getAttribute('stroke-dashoffset') !== off) ring.setAttribute('stroke-dashoffset', off);
  D.order.forEach((id) => { const t = tileOf(id); if (!t) return; let k = t.querySelector('.tok');
    if (S.ok[id] && !k) { k = document.createElement('span'); k.className = 'tok'; k.title = TX.done; k.innerHTML = CHECK; t.appendChild(k); } else if (!S.ok[id] && k) k.remove(); });
}

/* ---- állomásszűrő ---- */
let flt = ''; try { flt = sessionStorage.getItem('alap-parok-f') || ''; } catch (e) {}
function filter(st) {
  flt = st; try { sessionStorage.setItem('alap-parok-f', st); } catch (e) {}
  $$('.pch').forEach((b) => { const on = (b.dataset.st || '') === st; if (b.classList.contains('on') !== on) { b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); } });
  $$('.tile', grid).forEach((t) => { const hide = !!st && t.dataset.st !== st; if (t.hidden !== hide) t.hidden = hide; });
}
$$('.pch').forEach((b) => b.addEventListener('click', () => filter(b.dataset.st || '')));

/* ---- gyorspróba: állítás → A vagy B ---- */
function quiz(box, items, opt) {
  let i = 0, ok = 0, busy = false; const miss = [];
  box.innerHTML = '<h3>' + opt.title + '</h3><div class="qsub">' + opt.sub + '</div><div class="qdots">' + items.map(() => '<i></i>').join('') + '</div><div class="qstage"></div>';
  const stage = $('.qstage', box), dots = $$('.qdots i', box);
  const show = () => {
    const it = items[i]; dots[i].className = 'on';
    stage.innerHTML = '<div class="qcard in">' + (opt.mix ? '<div class="qpair">' + it.p.sa + ' ↔ ' + it.p.sb + '</div>' : '') + '<small>' + it.q + '</small><strong>' + it.t + '</strong></div>'
      + '<div class="qbtns"><button type="button" class="qb a" data-k="a"><kbd>←</kbd><span>' + it.p.sa + '</span></button><button type="button" class="qb b" data-k="b"><span>' + it.p.sb + '</span><kbd>→</kbd></button></div>';
    $$('.qb', stage).forEach((b) => b.addEventListener('click', () => answer(b.dataset.k)));
    busy = false;
  };
  const answer = (k) => {
    if (busy || i >= items.length) return; busy = true;
    const it = items[i], good = k === it.ans, bs = $$('.qb', stage);
    bs.forEach((b) => { b.disabled = true; const mine = b.dataset.k === k, right = b.dataset.k === it.ans; if (right) b.classList.add('ok', 'pop'); else if (mine) b.classList.add('no', 'shake'); else b.classList.add('dim'); if (!right && !mine) b.classList.add('dim'); });
    dots[i].className = good ? 'ok' : 'bad'; if (good) ok++; else if (!miss.includes(it.p)) miss.push(it.p);
    setTimeout(() => { i++; if (i < items.length) show(); else end(); }, good ? 650 : 1500);
  };
  const end = () => {
    const full = ok === items.length; if (opt.onEnd) opt.onEnd(ok, items.length, full);
    stage.innerHTML = '<div class="qend"><b>' + ok + '<small> / ' + items.length + '</small></b><p>' + (full ? opt.full : opt.part) + '</p>'
      + (opt.mix && miss.length ? '<div class="qmiss">' + miss.map((p) => '<a href="#' + p.id + '">' + p.sa + ' ↔ ' + p.sb + '</a>').join('') + '</div>' : '')
      + '<div class="qact">' + (full && opt.next ? '' : '<button type="button" class="again">' + TX.again + '</button>') + (opt.next ? '<a class="pri" href="#' + opt.next.id + '">' + TX.nextPair + ' →</a>' : '<a class="pri" href="#">' + TX.all + '</a>') + (full && opt.next ? '<button type="button" class="again">' + TX.again + '</button>' : '') + '</div></div>';
    const ag = $('.again', stage); if (ag) ag.addEventListener('click', () => opt.restart());
    if (window.__kfmt) window.__kfmt.rag();
  };
  quiz.key = (e) => { if (!box.isConnected || i >= items.length) return; if (e.key === 'ArrowLeft') { answer('a'); e.preventDefault(); } else if (e.key === 'ArrowRight') { answer('b'); e.preventDefault(); } };
  show();
}
document.addEventListener('keydown', (e) => { if (quiz.key && !e.altKey && !e.ctrlKey && !e.metaKey) quiz.key(e); });
const itemsOf = (p) => { const a = []; p.rows.forEach((r) => { a.push({ p, q: r[0], t: r[1], ans: 'a' }); a.push({ p, q: r[0], t: r[2], ans: 'b' }); }); return a; };

/* ---- egy pár ---- */
function pairHTML(p, idx) {
  const prev = D.p[D.order[(idx + N - 1) % N]], next = D.p[D.order[(idx + 1) % N]];
  const fig = (k, nm, cap) => '<figure class="side ' + k + ' fig' + k.toUpperCase() + ' live"><div class="fw"></div><figcaption><b>' + nm + '</b><span>' + cap + '</span></figcaption></figure>';
  const def = (k, nm, d, l) => '<div class="def ' + k + '"><h3>' + nm + '</h3><p>' + d + '</p><a href="' + l + '">' + TX.more + ' →</a></div>';
  return '<article class="duel" style="--c:var(--c' + p.c + ')">'
    + '<div class="dtop"><a class="dbk" href="#"><b aria-hidden="true">←</b><span>' + TX.all + '</span></a><span class="dpos">' + (idx + 1) + ' / ' + N + '</span><a class="dar" href="#' + prev.id + '" aria-label="' + TX.prev + '">‹</a><a class="dar" href="#' + next.id + '" aria-label="' + TX.next + '">›</a></div>'
    + '<div class="dcard"><div class="dhead"><a class="dchip" href="' + p.url + '"><i>' + p.st + '</i>' + p.app + '</a><h2><span class="na">' + p.na + '</span><i aria-hidden="true">↔</i><span class="nb">' + p.nb + '</span></h2><p class="dkey">' + p.key + '</p></div>'
    + '<div class="arena">' + fig('a', p.sa, p.ca) + '<div class="vs" aria-hidden="true">VS</div>' + fig('b', p.sb, p.cb) + '</div>'
    + '<div class="defs">' + def('a', p.na, p.da, p.la) + def('b', p.nb, p.db, p.lb) + '</div>'
    + '<div class="dsec"><h3>' + TX.rows + '</h3>' + p.rows.map((r) => '<div class="crow' + (r[3] ? ' f' : '') + '"><div class="cq">' + r[0] + '</div><div class="ca"><small>' + p.sa + '</small><span' + (r[3] ? ' class="fx"' : '') + '>' + r[1] + '</span></div><div class="cb"><small>' + p.sb + '</small><span' + (r[3] ? ' class="fx"' : '') + '>' + r[2] + '</span></div></div>').join('') + '</div>'
    + '<div class="tip"><b><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.5 1 2.5h6c0-1 .2-1.700 1-2.500A6 6 0 0 0 12 3z"/></svg>' + TX.tip + '</b><p>' + p.tip + '</p></div>'
    + '<div class="quiz" id="quiz"></div></div>'
    + '<div class="dnx"><a href="#' + prev.id + '" style="--c:var(--c' + prev.c + ')"><small>‹ ' + TX.prev + '</small><b>' + prev.sa + ' ↔ ' + prev.sb + '</b></a><a href="#' + next.id + '" style="--c:var(--c' + next.c + ')"><small>' + TX.next + ' ›</small><b>' + next.sa + ' ↔ ' + next.sb + '</b></a></div>'
    + '</article>';
}
function startPairQuiz(p, idx) {
  const next = D.p[D.order[(idx + 1) % N]];
  quiz($('#quiz'), shuffle(itemsOf(p)), { title: TX.qTitle, sub: TX.qSub, full: TX.qFull, part: TX.qPart, next, restart: () => startPairQuiz(p, idx),
    onEnd: (ok, n, full) => { if (full && !S.ok[p.id]) { S.ok[p.id] = 1; save(); progress(); } } });
}
function showPair(id) {
  const p = D.p[id], idx = D.order.indexOf(id), t = tileOf(id);
  view.innerHTML = pairHTML(p, idx);
  const fw = $$('.fw', view); fw[0].appendChild($('.ta svg', t).cloneNode(true)); fw[1].appendChild($('.tb svg', t).cloneNode(true));
  startPairQuiz(p, idx);
  document.title = TX.docTitle.replace('{a}', p.pa).replace('{b}', p.pb);
}
function showMix() {
  const all = []; D.order.forEach((id) => itemsOf(D.p[id]).forEach((x) => all.push(x)));
  const pick = [], used = {}; shuffle(all).forEach((x) => { if (pick.length < 10 && !used[x.p.id + x.q]) { used[x.p.id + x.q] = 1; pick.push(x); } });
  view.innerHTML = '<article class="duel"><div class="dtop"><a class="dbk" href="#"><b aria-hidden="true">←</b><span>' + TX.all + '</span></a><span class="dpos">' + TX.mixPos + '</span></div><div class="dcard" style="padding:0; border-top:0"><div class="quiz" id="quiz" style="margin:0; border-radius:0"></div></div></article>';
  quiz($('#quiz'), pick, { mix: 1, title: TX.mixTitle, sub: TX.mixSub, full: TX.mixFull, part: TX.mixPart, restart: showMix, onEnd: (ok) => { if (ok > (S.mix || 0)) { S.mix = ok; save(); } } });
  document.title = TX.mixTitle + ' – ' + TX.site;
}

/* ---- útválasztás a # szerint ---- */
let gridY = 0, mode = 'grid';
function route(first) {
  const id = decodeURIComponent(location.hash.replace(/^#/, ''));
  const isPair = !!D.p[id], isMix = id === 'vegyes';
  if (isPair || isMix) {
    if (mode === 'grid' && !first) gridY = scrollY;
    mode = 'view'; grid.hidden = true; note.hidden = true; hero.hidden = true; bar.hidden = true; view.hidden = false;
    if (isPair) showPair(id); else showMix();
    if (!(first && window.__keepPos && window.__keepPos.restoring)) scrollTo({ top: 0, behavior: 'instant' });
    if (window.__kfmt) window.__kfmt.rag();
  } else {
    const was = mode; mode = 'grid'; quiz.key = null;
    if (!view.hidden) { view.hidden = true; view.innerHTML = ''; }
    grid.hidden = false; note.hidden = false; hero.hidden = false; bar.hidden = false;
    if (document.title !== TX.title) document.title = TX.title;
    if (was === 'view') scrollTo({ top: gridY, behavior: 'instant' });
  }
}
addEventListener('hashchange', () => route(false));
$('#themeBtn').addEventListener('click', () => { const r = document.documentElement; const cur = r.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'); const nx = cur === 'dark' ? 'light' : 'dark'; r.dataset.theme = nx; try { localStorage.setItem('alap-theme', nx); } catch (e) {} });
{ const ls = $('#langSw'); const base = ls.getAttribute('href'); const upd = () => { const h = base + location.hash; if (ls.getAttribute('href') !== h) ls.setAttribute('href', h); }; upd(); addEventListener('hashchange', upd);
  ls.addEventListener('click', () => { try { localStorage.setItem('alap-lang', EN ? 'hu' : 'en'); } catch (e) {} }); }
document.addEventListener('visibilitychange', () => { if (document.visibilityState !== 'visible') return; const n = load(); if (JSON.stringify(n) !== JSON.stringify(S)) { S = n; progress(); } });
filter(flt); progress(); route(true);
