// A nyitóoldal csempeképe az képfelismerő kvízhez (960×600):  node _src/miez/tile.mjs   → img/apps/miez.jpg, miez-en.jpg
// A kész /miez oldalon elindít egy kört, és a félig feltárult első képet fényképezi le. Előtte: python3 _src/miez/build.py
import { createRequire } from 'node:module'; const require = createRequire(import.meta.url);
import { spawn, execFileSync } from 'node:child_process'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..'), PORT = 8799;
const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: root, stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 900));
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-gpu'] });
for (const [lang, file] of [['hu', 'index.html'], ['en', 'en.html']]) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1, colorScheme: 'light' });
  await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());
  const p = await ctx.newPage();
  await p.goto(`http://127.0.0.1:${PORT}/miez/${file}`, { waitUntil: 'load' }); await p.waitForTimeout(2200);
  await p.evaluate(() => { sessionStorage.setItem('alap-miez-c', 'mun'); }); await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(1800); await p.click('#go'); await p.waitForSelector('.mpic.run'); await p.waitForTimeout(5200);
  const r = await p.evaluate(() => { document.querySelector('.top').style.display = 'none'; const l = document.querySelector('.mcard'); l.scrollIntoView({ block: 'start' }); scrollBy(0, -12); const q = l.getBoundingClientRect(); return { x: q.x, y: q.y, w: q.width }; });
  await p.waitForTimeout(400);
  const tmp = path.join(root, 'img', 'apps', `_miez-${lang}.png`), w = Math.round(r.w + 24);
  await p.screenshot({ path: tmp, clip: { x: Math.max(0, r.x - 12), y: Math.max(0, r.y - 12), width: w, height: Math.round(w * 0.625) } });
  execFileSync('python3', ['-c', 'import sys; from PIL import Image; Image.open(sys.argv[1]).convert("RGB").resize((960, 600), Image.LANCZOS).save(sys.argv[2], "JPEG", quality=86)', tmp, path.join(root, 'img', 'apps', lang === 'hu' ? 'miez.jpg' : 'miez-en.jpg')]);
  fs.unlinkSync(tmp); await ctx.close(); console.log(lang, 'kész');
}
await b.close(); srv.kill();
