// Egyoldalas összefoglaló lapok – a nyomtatási betűméret mérése és az egyoldalas nyomtatás ellenőrzése.
//   node _src/lapok/fit.mjs         minden lapra megkeresi a legnagyobb --k szorzót, amellyel a lap tartalma még elfér egy A4-es oldalon,
//                                   és kiírja a _src/lapok/fit.json fájlba (utána újra:  python3 _src/lapok/build.py)
//   node _src/lapok/fit.mjs check   a kész oldalakból PDF-et nyomtat: lapot egyenként (1 oldal) és mind a tízet (10 oldal) – az oldalszámot ellenőrzi
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
let chromium; try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/npm-tools/node_modules/playwright')); }
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '..', '..'), CHECK = process.argv[2] === 'check', PORT = 8796;
const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1', '--directory', root], { stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 900));
const b = await chromium.launch({ executablePath: fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined, args: ['--no-sandbox', '--disable-gpu'] });
const pages = (buf) => (buf.toString('latin1').match(/\/Type\s*\/Page[^s]/g) || []).length;
const fit = {}; let bad = 0;
try {
  for (const [lang, file] of [['hu', 'index.html'], ['en', 'en.html']]) {
    const ctx = await b.newContext({ viewport: { width: 794, height: 1123 } });
    // a közös lábléc a telepített oldalról jönne – helyben a repó fájlját adjuk
    await ctx.route('https://bme-alapozas.vercel.app/**', (r) => { const f = path.join(root, new URL(r.request().url()).pathname); if (fs.existsSync(f) && fs.statSync(f).isFile()) r.fulfill({ path: f, headers: { 'access-control-allow-origin': '*' } }); else r.abort(); });
    await ctx.route(/^https?:\/\/(?!127\.0\.0\.1|bme-alapozas\.vercel\.app)/, (r) => r.abort());
    const p = await ctx.newPage();
    await p.goto(`http://127.0.0.1:${PORT}/lapok/${file}`, { waitUntil: 'load' }); await p.waitForTimeout(2500);
    await p.emulateMedia({ media: 'print' });
    await p.evaluate(async () => { document.body.classList.add('print-all'); await Promise.all(Array.from(document.images).map((i) => { i.loading = 'eager'; return i.decode ? i.decode().catch(() => {}) : null; })); await document.fonts.ready; });
    await p.waitForTimeout(600);
    if (!CHECK) {
      fit[lang] = await p.evaluate(() => { const out = {};
        for (const lap of document.querySelectorAll('.lap')) { const g = lap.querySelector('.lap-g');
          const ok = (k) => { lap.style.setProperty('--k', k); void g.offsetHeight; const last = Array.from(g.children).pop(), gr = g.getBoundingClientRect(); let fits = g.scrollWidth <= g.clientWidth + 1 && g.scrollHeight <= g.clientHeight + 1;
            for (const c of g.children) { const r = c.getBoundingClientRect(); if (r.right > gr.right + 1 || r.bottom > gr.bottom + 1) fits = false; } return fits; };
          let lo = 0.55, hi = 1.5; if (!ok(lo)) { out[lap.id] = lo; continue; }
          for (let i = 0; i < 14; i++) { const mid = (lo + hi) / 2; if (ok(mid)) lo = mid; else hi = mid; }
          out[lap.id] = Math.round(lo * 0.975 * 1000) / 1000; lap.style.setProperty('--k', out[lap.id]); }
        return out; });
      console.log(lang, Object.entries(fit[lang]).map(([k, v]) => k + ' ' + v).join(' · '));
    } else {
      const all = pages(await p.pdf({ preferCSSPageSize: true, printBackground: true }));
      const res = []; const ids = await p.evaluate(() => Array.from(document.querySelectorAll('.lap')).map((l) => l.id));
      for (const id of ids) { await p.evaluate((id) => { document.body.classList.remove('print-all'); document.querySelectorAll('.lap').forEach((l) => l.classList.toggle('cur', l.id === id)); }, id);
        const buf = await p.pdf({ preferCSSPageSize: true, printBackground: true }); const n = pages(buf); if (n !== 1) bad++; res.push(id + ':' + n);
        if (process.argv[3] === id || process.argv[3] === 'pdf') fs.writeFileSync(path.join(process.argv[4] || '/tmp', `lap-${id}-${lang}.pdf`), buf);
        const over = await p.evaluate((id) => { const lap = document.getElementById(id), g = lap.querySelector('.lap-g'), gr = g.getBoundingClientRect(); let o = 0; for (const c of g.children) { const r = c.getBoundingClientRect(); if (r.right > gr.right + 1 || r.bottom > gr.bottom + 1) o++; } const fx = Array.from(lap.querySelectorAll('.fx')).filter((f) => f.getBoundingClientRect().right > f.closest('.lb').getBoundingClientRect().right + 1).length; return o + '/' + fx; }, id);
        if (over !== '0/0') { bad++; res[res.length - 1] += ' KILÓG(' + over + ')'; } }
      if (all !== ids.length) bad++;
      console.log(lang, '| mind:', all, 'oldal (elvárt', ids.length + ') | laponként:', res.join(' '));
    }
    await ctx.close();
  }
  if (!CHECK) { fs.writeFileSync(path.join(here, 'fit.json'), JSON.stringify(fit, null, 1)); console.log('→ fit.json; most újra: python3 _src/lapok/build.py'); }
  else console.log(bad ? 'HIBA: ' + bad + ' eltérés' : 'rendben: minden lap pontosan egy oldal');
} finally { await b.close(); srv.kill(); }
