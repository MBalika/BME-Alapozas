/* ===== Egyoldalas összefoglaló lapok – működés =====
   Képernyőn egyszerre egy lap látszik (a kiválasztott); a választás a címben (#<app>) és a böngészőben (localStorage 'alap-lap') megmarad.
   Nyomtatáskor a kiválasztott lap, vagy „Mind a tíz lap” gombbal mind a tíz megy ki – laponként pontosan egy A4-es oldal (lapok.css, @media print). */
const laps = $$('.lap'), chips = $$('.lch'), baseTitle = document.title;
const fmt = (s, o) => s.replace(/\{(\w+)\}/g, (m, k) => (k in o ? o[k] : m));
/* a formázó őr indítása; lyukas sorkizárásnál a RAG3 tartalék */
const RAG = (() => { const run = () => $$('main p, main li, main dd, main figcaption, .llead').forEach((e) => { if (e.offsetParent) RAG3.check(e); }); let tm = 0; addEventListener('resize', () => { clearTimeout(tm); tm = setTimeout(run, 250); }); return { run }; })();
GUARD.start();
setTimeout(() => RAG.run(), 400);
{ const iv = setInterval(() => { if (window.__fmtHyphReady) { clearInterval(iv); requestAnimationFrame(() => { RAG.run(); window.__ragDone = true; }); } }, 100); setTimeout(() => clearInterval(iv), 8000); }

function show(key) {
  const el = laps.find((l) => l.id === key) || laps[0];
  laps.forEach((l) => l.classList.toggle('cur', l === el));
  chips.forEach((c) => { const on = c.dataset.app === el.id; c.classList.toggle('on', on); if (on) { c.setAttribute('aria-current', 'true'); const p = c.parentElement; if (p.scrollWidth > p.clientWidth) p.scrollLeft = c.offsetLeft - (p.clientWidth - c.offsetWidth) / 2; } else c.removeAttribute('aria-current'); });
  document.title = fmt(TX.docTitle, { t: el.dataset.name }) + ' – ' + baseTitle.split(' – ').pop();
  try { localStorage.setItem('alap-lap', el.id); } catch (e) {}
  const ls = $('#langSw'); if (ls) ls.href = ls.getAttribute('href').split('#')[0] + '#' + el.id;
  requestAnimationFrame(() => RAG.run());
  return el;
}
{ let k = location.hash.slice(1); if (!laps.some((l) => l.id === k)) { try { k = localStorage.getItem('alap-lap') || ''; } catch (e) { k = ''; } } show(k); }
addEventListener('hashchange', () => { const k = location.hash.slice(1); if (laps.some((l) => l.id === k)) show(k); });
// a választó a lapot váltja
$('.lnav').addEventListener('click', (e) => { const c = e.target.closest('.lch'); if (!c) return; e.preventDefault(); show(c.dataset.app); try { history.replaceState(null, '', '#' + c.dataset.app); } catch (err) {}
  // ha a hallgató már a lap közepén jár, az új lap a tetejéről induljon (a választósáv alatt)
  const y = $('#lapok').getBoundingClientRect().top + scrollY - $('.top').offsetHeight - $('.lbar').offsetHeight; if (scrollY > y + 8) scrollTo({ top: Math.max(0, y), behavior: 'auto' }); });
$('#print1').addEventListener('click', () => { document.body.classList.remove('print-all'); window.print(); });
$('#printAll').addEventListener('click', () => { document.body.classList.add('print-all'); window.print(); });
addEventListener('afterprint', () => document.body.classList.remove('print-all'));
$('#themeBtn').addEventListener('click', () => { const r = document.documentElement; const cur = r.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'); const nx = cur === 'dark' ? 'light' : 'dark'; r.dataset.theme = nx; try { localStorage.setItem('alap-theme', nx); } catch (e) {} });
$('#langSw').addEventListener('click', () => { try { localStorage.setItem('alap-lang', EN ? 'hu' : 'en'); } catch (e) {} });
