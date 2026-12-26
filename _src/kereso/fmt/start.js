/* a formázó őr indítása; lyukas sorkizárásnál a RAG3 tartalék (dobozban a .rag középre zárt) */
const RAG = (() => {
  const SEL = 'main p, main .gc-d, main .vr-s, .klead, footer p';
  // dobozban az egy-két soros szöveg középre zárt (.few), a hosszabb sorkizárt, az utolsó sora középen
  const few = (e) => { if (!e.matches('.gc-d, .vr-s')) return; const lh = parseFloat(getComputedStyle(e).lineHeight) || 24; const n = Math.round(e.getBoundingClientRect().height / lh); const f = n <= 2; if (e.classList.contains('few') !== f) { if (f) e.classList.add('few'); else { e.classList.remove('few'); } } };
  const run = () => $$(SEL).forEach((e) => { if (!e.offsetParent) return; e.classList.remove('few'); RAG3.check(e); few(e); });
  let tm = 0; addEventListener('resize', () => { clearTimeout(tm); tm = setTimeout(run, 250); });
  return { run };
})();
window.__kfmt = { rag: () => requestAnimationFrame(() => requestAnimationFrame(() => RAG.run())) };
GUARD.start();
setTimeout(() => RAG.run(), 400);
{ const iv = setInterval(() => { if (window.__fmtHyphReady) { clearInterval(iv); requestAnimationFrame(() => { RAG.run(); window.__ragDone = true; }); } }, 100); setTimeout(() => clearInterval(iv), 8000); }
