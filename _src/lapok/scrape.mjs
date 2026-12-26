// Egyoldalas összefoglaló lapok – jelöltgyűjtő.
// Minden állomás-app KÉSZ index.html / en.html oldalát megnyitja fej nélküli böngészőben, és kigyűjti azt, amiből a lapok válogatnak:
//   - eq:   a képletdobozok (megtisztított HTML-lel, hogy az alsó és felső indexek megmaradjanak),
//   - fact: a tényszám-csempék és kiemelt számok,
//   - fig:  a nagyobb ábrák (svg, canvas) helye: legközelebbi azonosítós szakasz, címsor, képaláírás, méret.
// A magyar és az angol oldal elemei sorrendben párban állnak (ugyanaz a DOM), ezért a lapok adatfájlja (lapok.py) sorszámmal hivatkozik rájuk.
// Használat:  node _src/lapok/scrape.mjs <a repók közös szülőmappája> [app,…]      kimenet: _src/lapok/adat/<app>.<hu|en>.json
// Az igaz–hamis állításokat és a fogalomtárat a kereső gyűjti (_src/kereso/scrape.mjs → _src/kereso/adat).
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/npm-tools/node_modules/playwright')); }

const here = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(process.argv[2] || path.join(here, '..', '..', '..'));
const ONLY = process.argv[3] ? process.argv[3].split(',') : null;
export const REPOS = {
  talaj: 'talajfelderites', tervezes: 'sikalapoktervezese', teherbiras: 'sikalapok-teherbirasszamitasa', allekonysag: 'sikalapokallekonysagvizsgalata',
  sullyedes: 'sikalapok-sullyedesszamitasa', vedekezes: 'vedekezesakarossullyedesekellen', kedvezotlen: 'kedvezotlen-altalaj', hatasok: 'sikalapokaterohatasok',
  mely: 'melyalapozasok', munkater: 'munkaterhatarolasok'
};
export const SEL = { eq: '.formula, .eq, .fx', fact: '.fact, .stat, .kpi, .num, .big, .factbar > *', fig: 'svg, canvas' };
const PORT = 8794;

function pageFn(SEL) {
  const clean = (s) => (s || '').replace(/[\u00AD\u2060\u200B]/g, '').replace(/[\u00A0\u202F]/g, ' ').replace(/\s+/g, ' ').trim();
  const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const KEEP = new Set(['SUB', 'SUP', 'I', 'EM', 'B', 'STRONG', 'BR']);
  function html(el) {
    let o = '';
    (function walk(n) { for (const c of n.childNodes) { if (c.nodeType === 3) o += esc(c.nodeValue.replace(/[\u00AD\u2060\u200B]/g, '').replace(/[\u00A0\u202F]/g, ' '));
      else if (c.nodeType === 1) { if (/^(SCRIPT|STYLE|SVG|BUTTON)$/i.test(c.tagName)) continue; const t = c.tagName; if (t === 'BR') { o += '<br>'; continue; } const k = KEEP.has(t); const blk = /^(DIV|P|LI|H\d|TR)$/.test(t); if (blk && o && !/(<br>|\s)$/.test(o)) o += ' '; if (k) o += '<' + t.toLowerCase() + '>'; walk(c); if (k) o += '</' + t.toLowerCase() + '>'; if (blk) o += ' '; } } })(el);
    return o.replace(/\s+/g, ' ').trim();
  }
  const ctx = (el) => { const s = el.closest('section[id], article[id], div[id], [id]'); let h = null, n = el; while (n && !h) { let p = n.previousElementSibling; while (p && !h) { if (/^H[1-5]$/.test(p.tagName)) h = p; else { const q = p.querySelectorAll ? p.querySelectorAll('h1,h2,h3,h4,h5') : []; if (q.length) h = q[q.length - 1]; } p = p.previousElementSibling; } n = n.parentElement; } return { id: s ? s.id : '', h: h ? clean(h.textContent).slice(0, 70) : '' }; };
  const out = { eq: [], fact: [], fig: [] };
  // csak a legkülső találat számít (a .formula-n belüli .big nem külön elem)
  const top = (list, sel) => list.filter((e) => !(e.parentElement && e.parentElement.closest(sel)));
  top(Array.from(document.querySelectorAll(SEL.eq)), SEL.eq).forEach((e, i) => { if (e.closest('.fogalomtar, [id*="fogalom"], .quiz, .tf, .kalk, [id*="kalkul"], [id*="kviz"], [id*="teszt"]')) return; const t = clean(e.textContent); if (t.length < 3 || t.length > 420) return; out.eq.push({ i, h: html(e), t, c: ctx(e) }); });
  top(Array.from(document.querySelectorAll(SEL.fact)), SEL.fact).forEach((e, i) => { const t = clean(e.textContent); if (t.length < 2 || t.length > 260 || !/\d/.test(t)) return; if (e.closest(SEL.eq)) return; out.fact.push({ i, h: html(e), t, c: ctx(e), k: e.className && e.className.baseVal === undefined ? String(e.className).split(' ')[0] : '' }); });
  Array.from(document.querySelectorAll(SEL.fig)).forEach((e, i) => { if (e.closest('button, a, header, nav, footer, .top, [aria-hidden="true"]') && e.tagName !== 'CANVAS') return; let w = 0, hh = 0; if (e.tagName === 'svg' || e.tagName === 'SVG') { const vb = e.viewBox && e.viewBox.baseVal; if (vb && vb.width) { w = vb.width; hh = vb.height; } } else { w = e.width; hh = e.height; } if (w < 240 || hh < 140) return;
    const f = e.closest('figure'); const cap = f && f.querySelector('figcaption') ? clean(f.querySelector('figcaption').textContent) : clean(e.getAttribute('aria-label') || (e.querySelector && e.querySelector('title') ? e.querySelector('title').textContent : '') || '');
    out.fig.push({ i, tag: e.tagName.toLowerCase(), id: e.id || '', w: Math.round(w), hh: Math.round(hh), cap: cap.slice(0, 110), n: e.tagName.toLowerCase() === 'svg' ? e.querySelectorAll('*').length : 0, c: ctx(e) }); });
  return out;
}

const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1', '--directory', ROOT], { stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 900));
fs.mkdirSync(path.join(here, 'adat'), { recursive: true });
try {
  for (const [key, repo] of Object.entries(REPOS)) {
    if (ONLY && !ONLY.includes(key)) continue;
    for (const [lang, file] of [['hu', 'index.html'], ['en', 'en.html']]) {
      const b = await chromium.launch({ executablePath: fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined, args: ['--no-sandbox', '--disable-gpu'] });
      const ctx = await b.newContext({ viewport: { width: 1280, height: 900 } });
      await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());
      await ctx.route('**/*', (r) => (['image', 'media', 'font'].includes(r.request().resourceType()) ? r.abort() : r.continue()));
      const p = await ctx.newPage();
      await p.goto(`http://127.0.0.1:${PORT}/${repo}/${file}`, { waitUntil: 'domcontentloaded', timeout: 60000 }); await p.waitForTimeout(2500);
      // lusta kirajzolás: végiggörgetjük az oldalt
      await p.evaluate(async () => { document.documentElement.style.scrollBehavior = 'auto'; const H = document.documentElement.scrollHeight; for (let y = 0; y < H; y += 1400) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } scrollTo(0, 0); });
      const data = await p.evaluate(pageFn, SEL);
      fs.writeFileSync(path.join(here, 'adat', `${key}.${lang}.json`), JSON.stringify(data));
      console.log(key, lang, 'képlet', data.eq.length, 'tény', data.fact.length, 'ábra', data.fig.length);
      await b.close();
    }
  }
} finally { srv.kill(); }
