/* „Mi ez?” – képfelismerő kvíz. Nézetek: kezdő (témakör + indítás) → tíz kép → eredmény.
   A kép mozaik alól tárul fel (CSS-animáció, T másodperc); minél előbb jó a válasz, annál több a pont (100 → 10).
   Állapot: localStorage 'alap-miez-v1' = { v:1, best:{'<témakör|all>:<képszám>':[pont, elérhető]}, n:körök száma } – belépés nélkül. */
const KEY = 'alap-miez-v1', T = 9, LENS = [10, 25, 50, 75, 100];
const load = () => { let s = null; try { s = JSON.parse(localStorage.getItem(KEY)); } catch (e) {} return s && s.v === 1 && s.best ? s : { v: 1, best: {}, n: 0 }; };
let S = load(); const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };
const view = $('#view'); let cat = '', ROUND = 10; try { cat = sessionStorage.getItem('alap-miez-c') || ''; ROUND = +sessionStorage.getItem('alap-miez-n') || 10; } catch (e) {}
const setText = (e, t) => { if (e && e.textContent !== String(t)) e.textContent = t; };
const shuffle = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const catOf = (k) => D.cats.find((c) => c[0] === k);
const bestAll = () => Math.max(0, ...Object.values(S.best).map((v) => (typeof v === 'number' ? v : v[0])));
const bestMax = () => { let m = 1000, b = 0; Object.values(S.best).forEach((v) => { const p = typeof v === 'number' ? [v, 1000] : v; if (p[0] > b) { b = p[0]; m = p[1]; } }); return m; };
function hero() { const b = bestAll(); setText($('#okN'), b); const ring = $('#ring'), off = (282.74 * (1 - Math.min(1, b / bestMax()))).toFixed(2); if (ring.getAttribute('stroke-dashoffset') !== off) ring.setAttribute('stroke-dashoffset', off); }
let key = null; document.addEventListener('keydown', (e) => { if (key && !e.altKey && !e.ctrlKey && !e.metaKey) key(e); });

function start() {
  key = (e) => { if (e.key === 'Enter') { play(); e.preventDefault(); } };
  const n = (k) => D.items.filter((x) => !k || x.c === k).length;
  view.innerHTML = '<div class="mcard"><h2>' + TX.sTitle + '</h2><p>' + TX.sLead + '</p><div class="mcats"><button type="button" class="mcat all" data-c=""><i>' + n('') + '</i>' + TX.all + '</button>'
    + D.cats.map((c) => '<button type="button" class="mcat" data-c="' + c[0] + '" style="--c:var(--c' + c[1] + ')"><i>' + n(c[0]) + '</i>' + c[2] + '</button>').join('') + '</div>'
    + '<div class="mlen"><span>' + TX.len + '</span>' + LENS.map((n) => '<button type="button" class="mln" data-n="' + n + '">' + n + '</button>').join('') + '</div>'
    + '<div class="mhow"><div><b>1</b><span>' + TX.h1 + '</span></div><div><b>2</b><span>' + TX.h2 + '</span></div><div><b>3</b><span>' + TX.h3 + '</span></div></div>'
    + '<button type="button" class="mstart" id="go">' + TX.go + '</button></div>';
  const mark = () => { $$('.mcat', view).forEach((b) => { const on = b.dataset.c === cat; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    const mx = n(cat); $$('.mln', view).forEach((b) => { const v = +b.dataset.n, on = v === ROUND; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); b.disabled = v > 10 && v > mx; }); };
  $$('.mln', view).forEach((b) => b.addEventListener('click', () => { ROUND = +b.dataset.n; try { sessionStorage.setItem('alap-miez-n', ROUND); } catch (e) {} mark(); }));
  $$('.mcat', view).forEach((b) => b.addEventListener('click', () => { cat = b.dataset.c; if (ROUND > 10 && ROUND > n(cat)) ROUND = 10; try { sessionStorage.setItem('alap-miez-c', cat); } catch (e) {} mark(); }));
  if (cat && !catOf(cat)) cat = ''; mark(); $('#go').addEventListener('click', play); hero();
  if (window.__kfmt) window.__kfmt.rag();
}

function play() {
  const pool = D.items.filter((x) => !cat || x.c === cat), items = shuffle(pool.slice()).slice(0, ROUND);
  let i = 0, score = 0, t0 = 0, iv = 0, open = false; const res = [];
  const q = () => {
    const it = items[i], c = catOf(it.c);
    const names = []; shuffle(D.items.filter((x) => x.c === it.c && x.n !== it.n)).forEach((x) => { if (names.length < 3 && !names.includes(x.n)) names.push(x.n); });
    const opts = shuffle(names.concat([it.n])), ord = shuffle(Array.from({ length: 40 }, (_, k) => k));
    view.innerHTML = '<div class="mcard" style="--c:var(--c' + c[1] + ')"><div class="mtop"><span>' + (i + 1) + ' / ' + items.length + '</span><span class="mcatn">' + c[2] + '</span><span class="msc"><b id="sc">' + score + '</b> ' + TX.pts + '</span></div>'
      + '<div class="mdots">' + items.map((_, k) => '<i class="' + (k < i ? (res[k] ? 'ok' : 'bad') : k === i ? 'on' : '') + '"></i>').join('') + '</div>'
      + '<div class="mpic" id="pic" style="--T:' + T + 's"><img src="' + D.base + it.f + '" alt="" decoding="async"><div class="mmos">' + ord.map((o) => '<i style="--o:' + o + '"></i>').join('') + '</div><div class="mpts"><b id="pts">100</b><small>' + TX.pts + '</small></div></div>'
      + '<div class="mbar" id="bar" style="--T:' + T + 's"><i></i></div><h2 class="mq">' + TX.q + '</h2>'
      + '<div class="mopts">' + opts.map((o, k) => '<button type="button" class="mo" data-n="' + k + '"><kbd>' + (k + 1) + '</kbd><span>' + o + '</span></button>').join('') + '</div><div id="fb"></div></div>';
    const pic = $('#pic'), img = $('img', pic), bs = $$('.mo', view); open = false;
    const go = () => { if (open || !pic.isConnected) return; open = true; t0 = performance.now(); pic.classList.add('run'); $('#bar').classList.add('run');
      iv = setInterval(() => { const p = pts(); setText($('#pts'), p); if (p <= 10) clearInterval(iv); }, 200); };
    const pts = () => Math.max(10, Math.round(100 - 90 * Math.min(1, (performance.now() - t0) / (T * 1000))));
    if (img.complete) go(); else { img.addEventListener('load', go); img.addEventListener('error', go); }
    const ans = (k) => {
      if (!open || bs[0].disabled) return; clearInterval(iv); const good = opts[k] === it.n, p = good ? pts() : 0;
      bs.forEach((b, j) => { b.disabled = true; if (opts[j] === it.n) b.classList.add('ok'); else if (j === k) b.classList.add('no'); else b.classList.add('dim'); });
      pic.classList.remove('run'); pic.classList.add('done'); if (!good) pic.classList.add('bad'); $('#bar').classList.add('stop'); img.alt = it.n;
      setText($('#pts'), good ? '+' + p : '0'); score += p; res[i] = good; setText($('#sc'), score); $$('.mdots i', view)[i].className = good ? 'ok' : 'bad';
      $('#fb').innerHTML = '<div class="mfb"><b>' + it.n + '</b><p>' + it.d + '</p><div class="mact"><a href="' + it.l + '" target="_blank" rel="noopener">' + TX.more + ' →</a><button type="button" class="pri" id="nx">' + (i + 1 < items.length ? TX.next : TX.result) + ' →</button></div></div>';
      $('#nx').addEventListener('click', nextQ); $('#nx').focus({ preventScroll: true }); if (window.__kfmt) window.__kfmt.rag();
      if (items[i + 1]) { const pre = new Image(); pre.src = D.base + items[i + 1].f; }
    };
    bs.forEach((b) => b.addEventListener('click', () => ans(+b.dataset.n)));
    key = (e) => { if (/^[1-4]$/.test(e.key) && !bs[0].disabled) { ans(+e.key - 1); e.preventDefault(); } };
  };
  const nextQ = () => { i++; if (i < items.length) { q(); view.scrollIntoView({ block: 'start', behavior: 'instant' }); } else end(); };
  const end = () => {
    clearInterval(iv); const ck = (cat || 'all') + ':' + items.length, ok = res.filter(Boolean).length, old = S.best[ck] ? S.best[ck][0] : 0, rec = score > old; if (rec) S.best[ck] = [score, items.length * 100]; S.n++; save(); hero();
    const rr = score / (items.length * 100), rank = TX.ranks[rr >= .8 ? 3 : rr >= .55 ? 2 : rr >= .3 ? 1 : 0], miss = items.filter((_, k) => !res[k]);
    view.innerHTML = '<div class="mcard mend"><div class="mtop" style="justify-content:center"><span>' + (cat ? catOf(cat)[2] : TX.all) + '</span></div><b class="big">' + score + '<small> / ' + items.length * 100 + '</small></b><span class="mrank">' + rank + '</span>'
      + '<p>' + TX.endLine.replace('{k}', ok).replace('{n}', items.length) + (rec ? ' ' + TX.record : '') + '</p>'
      + (miss.length ? '<h2 class="mq">' + TX.missed + '</h2><div class="mmiss">' + miss.map((x) => '<a href="' + x.l + '" target="_blank" rel="noopener"><img src="' + D.base + x.f + '" alt="" loading="lazy"><span>' + x.n + '</span></a>').join('') + '</div>' : '')
      + '<div class="mact"><button type="button" class="pri" id="ag">' + TX.again + '</button><button type="button" id="bk">' + TX.other + '</button></div></div>';
    $('#ag').addEventListener('click', play); $('#bk').addEventListener('click', start); key = (e) => { if (e.key === 'Enter') { play(); e.preventDefault(); } };
    view.scrollIntoView({ block: 'start', behavior: 'instant' }); if (window.__kfmt) window.__kfmt.rag();
  };
  q(); view.scrollIntoView({ block: 'start', behavior: 'instant' });
}
$('#heroGo').addEventListener('click', (e) => { e.preventDefault(); cat = ''; ROUND = 10; play(); });
$('#themeBtn').addEventListener('click', () => { const r = document.documentElement; const cur = r.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'); const nx = cur === 'dark' ? 'light' : 'dark'; r.dataset.theme = nx; try { localStorage.setItem('alap-theme', nx); } catch (e) {} });
$('#langSw').addEventListener('click', () => { try { localStorage.setItem('alap-lang', EN ? 'hu' : 'en'); } catch (e) {} });
start();
