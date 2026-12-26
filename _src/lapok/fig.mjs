// Egyoldalas összefoglaló lapok – a kulcsábrák képe.   node _src/lapok/fig.mjs <a repók közös szülőmappája> [app,…]
// A lapok.py „fig” sorszáma szerinti ábrát (svg / canvas) az app kész magyar és angol oldalán megkeresi, láthatóvá teszi
// (a rejtett fejezetpaneleket megnyitja), és világos témában lefényképezi: lapok/img/<app>-hu.png, <app>-en.png (kétszeres felbontás).
// Utána:  python3 _src/lapok/build.py  (a PNG-ket a build WebP-re alakítja).
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
let chromium; try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/npm-tools/node_modules/playwright')); }
const here = path.dirname(fileURLToPath(import.meta.url)), repoRoot = path.resolve(here, '..', '..');
const ROOT = path.resolve(process.argv[2] || path.join(repoRoot, '..')), ONLY = process.argv[3] ? process.argv[3].split(',') : null;
const REPOS = { talaj: 'talajfelderites', tervezes: 'sikalapoktervezese', teherbiras: 'sikalapok-teherbirasszamitasa', allekonysag: 'sikalapokallekonysagvizsgalata', sullyedes: 'sikalapok-sullyedesszamitasa', vedekezes: 'vedekezesakarossullyedesekellen', kedvezotlen: 'kedvezotlen-altalaj', hatasok: 'sikalapokaterohatasok', mely: 'melyalapozasok', munkater: 'munkaterhatarolasok' };
const FIG = JSON.parse(execFileSync('python3', ['-c', 'import json,sys; sys.path.insert(0, sys.argv[1]); from lapok import LAPOK; print(json.dumps({k: v["fig"][0] for k, v in LAPOK.items()}))', here]).toString());
const PORT = 8795, out = path.join(here, 'img'); fs.mkdirSync(out, { recursive: true });
const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1', '--directory', ROOT], { stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 900));
try {
  for (const [key, repo] of Object.entries(REPOS)) {
    if (ONLY && !ONLY.includes(key)) continue;
    for (const [lang, file] of [['hu', 'index.html'], ['en', 'en.html']]) {
      const b = await chromium.launch({ executablePath: fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined, args: ['--no-sandbox', '--disable-gpu'] });
      const ctx = await b.newContext({ viewport: { width: 1100, height: 900 }, deviceScaleFactor: 2, colorScheme: 'light', reducedMotion: 'reduce' });
      await ctx.addInitScript(() => { try { localStorage.setItem('alap-theme', 'light'); localStorage.setItem('theme', 'light'); } catch (e) {} });
      await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());
      await ctx.route('**/*', (r) => (['media'].includes(r.request().resourceType()) ? r.abort() : r.continue()));
      const p = await ctx.newPage();
      await p.goto(`http://127.0.0.1:${PORT}/${repo}/${file}`, { waitUntil: 'domcontentloaded', timeout: 60000 }); await p.waitForTimeout(2500);
      await p.evaluate(async () => { document.documentElement.style.scrollBehavior = 'auto'; const H = document.documentElement.scrollHeight; for (let y = 0; y < H; y += 1400) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } scrollTo(0, 0); });
      const info = await p.evaluate(async (i) => {
        document.documentElement.dataset.theme = 'light'; document.documentElement.classList.remove('dark'); document.body.classList.remove('dark');
        const el = document.querySelectorAll('svg, canvas')[i]; if (!el) return null;
        const vis = () => { const r = el.getBoundingClientRect(); return r.width > 40 && r.height > 40; };
        // 1. a legközelebbi azonosítós ősök horgonyával próbáljuk megnyitni a fejezetet; 2. ha így sem látszik, a rejtett ősöket megjelenítjük
        const ids = []; for (let n = el.parentElement; n; n = n.parentElement) if (n.id) ids.push(n.id);
        let how = 'látszott';
        for (const id of ids) { if (vis()) break; how = '#' + id; location.hash = '#' + id; await new Promise((r) => setTimeout(r, 500)); }
        if (!vis()) { how = 'kényszerítve'; for (let n = el.parentElement; n && n !== document.body; n = n.parentElement) { if (n.hidden) n.hidden = false; if (getComputedStyle(n).display === 'none') n.style.setProperty('display', 'block', 'important'); if (n.tagName === 'DETAILS') n.open = true; } await new Promise((r) => setTimeout(r, 400)); }
        el.setAttribute('data-lapfig', '1'); el.scrollIntoView({ block: 'center' }); await new Promise((r) => setTimeout(r, 600));
        const r = el.getBoundingClientRect(); return { how, w: Math.round(r.width), h: Math.round(r.height), tag: el.tagName.toLowerCase(), id: el.id };
      }, FIG[key]);
      if (!info || info.w < 40) { console.log(key, lang, 'NINCS MEG', JSON.stringify(info)); await b.close(); continue; }
      await p.locator('[data-lapfig="1"]').screenshot({ path: path.join(out, `${key}-${lang}.png`) });
      console.log(key, lang, JSON.stringify(info));
      await b.close();
    }
  }
} finally { srv.kill(); }
