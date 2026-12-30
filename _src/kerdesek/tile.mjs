// A nyitóoldal csempeképe a vizsgakérdésekhez (960×600):  node _src/kerdesek/tile.mjs   → img/apps/kerdesek.jpg
// A kész /kerdesek oldalon megnyit egy kérdést (résfal), és a kérdéskártyát fényképezi le. Előtte: python3 _src/kerdesek/build.py
import { createRequire } from 'node:module'; const require = createRequire(import.meta.url);
import { spawn, execFileSync } from 'node:child_process'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..'), PORT = 8798;
const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: root, stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 900));
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-gpu'] });
const ctx = await b.newContext({ viewport: { width: 680, height: 1000 }, deviceScaleFactor: 2, colorScheme: 'light' });
await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());
const p = await ctx.newPage();
await p.goto(`http://127.0.0.1:${PORT}/kerdesek/index.html`, { waitUntil: 'load' }); await p.waitForTimeout(2200);
await p.evaluate(() => { document.querySelector('.top').style.display = 'none'; document.querySelector('#bar').style.display = 'none';
  ['6-16', '6-17'].forEach((id) => { const li = document.getElementById('k-' + id); li.classList.add('ok'); });
  document.documentElement.style.scrollBehavior = 'auto'; document.querySelector('#k-6-18 .kqh').click(); });
await p.waitForTimeout(1400);
const r = await p.evaluate(() => { const l = document.getElementById('k-6-17'); scrollTo(0, l.getBoundingClientRect().top + scrollY - 14); const q = l.getBoundingClientRect(); return { x: q.x, w: q.width, y: q.y }; });
await p.waitForTimeout(500);
const tmp = path.join(root, 'img', 'apps', '_kerdesek.png'), w = Math.round(r.w + 28);
await p.screenshot({ path: tmp, clip: { x: Math.max(0, r.x - 14), y: Math.max(0, r.y - 14), width: w, height: Math.round(w * 0.625) } });
execFileSync('python3', ['-c', 'import sys; from PIL import Image; Image.open(sys.argv[1]).convert("RGB").resize((960, 600), Image.LANCZOS).save(sys.argv[2], "JPEG", quality=86)', tmp, path.join(root, 'img', 'apps', 'kerdesek.jpg')]);
fs.unlinkSync(tmp); await ctx.close(); await b.close(); srv.kill(); console.log('kész');
