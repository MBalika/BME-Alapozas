/* a formázó őr indítása; dobozban az egy-két soros szöveg középre zárt (.few), a hosszabb sorkizárt, az utolsó sora középen */
const RAG = (() => {
  const SEL = 'main p, .nlead, footer p';
  const BOX = '.ncard p, .npanel > p, .nnote';
  const lines = (e) => Math.round(e.getBoundingClientRect().height / (parseFloat(getComputedStyle(e).lineHeight) || 24));
  // a rövid (.few) szöveg elválasztás nélkül, kiegyenlített sorokkal áll középen; ha így három sor lenne, marad sorkizárt
  const few = (e) => { if (!e.matches(BOX)) return; if (lines(e) > 2) return; e.classList.add('few'); if (lines(e) > 2) e.classList.remove('few'); };
  const run = () => $$(SEL).forEach((e) => { if (!e.offsetParent) return; e.classList.remove('few'); RAG3.check(e); few(e); });
  let tm = 0; addEventListener('resize', () => { clearTimeout(tm); tm = setTimeout(run, 250); });
  return { run };
})();
window.__kfmt = { rag: () => { RAG.run(); requestAnimationFrame(() => requestAnimationFrame(() => RAG.run())); } };
GUARD.start();
setTimeout(() => RAG.run(), 400);
{ const iv = setInterval(() => { if (window.__fmtHyphReady) { clearInterval(iv); requestAnimationFrame(() => { RAG.run(); window.__ragDone = true; }); } }, 100); setTimeout(() => clearInterval(iv), 8000); }
