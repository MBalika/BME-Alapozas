/* a formázó őr indítása; dobozban az egy-két soros szöveg középre zárt (.few), a hosszabb sorkizárt, az utolsó sora középen */
const RAG = (() => {
  const SEL = 'main p, .plead, .kpts li, footer p';
  const BOX = '.klead p, .pnote';
  const lines = (e) => Math.round(e.getBoundingClientRect().height / (parseFloat(getComputedStyle(e).lineHeight) || 24));
  const few = (e) => { if (!e.matches(BOX)) return; if (lines(e) > 2) return; e.classList.add('few'); if (lines(e) > 2) e.classList.remove('few'); };
  // root: csak az adott rész (pl. a most kinyitott válasz) – a teljes oldal újramérése minden nyitásnál négyzetesen lassulna
  const run = (root) => $$(SEL, root && root.nodeType ? root : document).forEach((e) => { if (!e.offsetParent) return; const box = e.matches(BOX); if (box && e.classList.contains('few')) e.classList.remove('few'); RAG3.check(e); if (box) few(e); });
  let tm = 0; addEventListener('resize', () => { clearTimeout(tm); tm = setTimeout(() => run(), 250); });
  return { run };
})();
{ const pend = new Set(); let wait = false;   // az utólagos (elválasztás utáni) mérés összevonva, képkockánként egyszer
  const later = (root) => { pend.add(root && root.nodeType ? root : document); if (wait) return; wait = true;
    requestAnimationFrame(() => requestAnimationFrame(() => { wait = false; const rs = pend.has(document) ? [document] : Array.from(pend); pend.clear(); rs.forEach((x) => { if (x === document || x.isConnected) RAG.run(x); }); })); };
  // rag: azonnal mér (egy válasz nyitásakor nincs villanás), majd az elválasztás után újra; later: csak az utólagos mérés (tömeges nyitáshoz)
  window.__kfmt = { rag: (root) => { RAG.run(root && root.nodeType ? root : document); later(root); }, later }; }
GUARD.start();
setTimeout(() => RAG.run(), 400);
{ const iv = setInterval(() => { if (window.__fmtHyphReady) { clearInterval(iv); requestAnimationFrame(() => { RAG.run(); window.__ragDone = true; }); } }, 100); setTimeout(() => clearInterval(iv), 8000); }
