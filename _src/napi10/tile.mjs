// A nyitóoldal csempeképei (960×600):  node _src/napi10/tile.mjs
//   img/apps/napi10.jpg, napi10-en.jpg  – a Napi 10 kérdés oldal saját stílusával rajzolt kompozíció
//   img/apps/kereso.jpg, kereso-en.jpg  – a Kereső és fogalomtár oldal képe egy keresés közben
// Előtte:  python3 _src/kereso/build.py  és  python3 _src/napi10/build.py
import { createRequire } from 'node:module'; const require = createRequire(import.meta.url);
import { spawn } from 'node:child_process'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..'), PORT = 8793;
const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: root, stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 900));
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-gpu'] });
const T = {
  hu: { page: 'napi10/index.html', kick: 'BME Alapozás · napi felkészülés', h1: 'Napi <em>10</em> kérdés', how: ['Naponta tíz állítás, vegyesen', 'Amit elrontasz, másnap visszajön', 'Amit tudsz, egyre ritkábban jön'], find: 'talajhorgony befogott', yes: 'Igaz', no: 'Hamis', v: 'Helyes! Az állítás igaz.', tag: 'Új', q: 'kereso/index.html?q=r%C3%A9sfal&hu' },
  en: { page: 'napi10/en.html', kick: 'Foundation Engineering · daily practice', h1: 'Daily <em>10</em> questions', how: ['Ten mixed statements a day', 'Mistakes come back the next day', 'Known ones come back less often'], find: 'fixed length of a ground anchor', yes: 'True', no: 'False', v: 'Correct! The statement is true.', tag: 'New', q: 'kereso/en.html?q=diaphragm%20wall' },
};
for (const L of ['hu', 'en']) {
  const t = T[L], ctx = await b.newContext({ viewport: { width: 960, height: 600 }, deviceScaleFactor: 1, colorScheme: 'light' });
  await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());
  const p = await ctx.newPage();
  await p.goto(`http://127.0.0.1:${PORT}/${t.page}`, { waitUntil: 'load' }); await p.waitForTimeout(1200);
  await p.evaluate((t) => {
    const q = window.NAPI10.q.find((x) => x[2].includes(t.find)), A = window.NAPI10.apps[q[1]];
    const ck = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5 10 17.5 19 7"/></svg>', cx = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>';
    document.documentElement.dataset.theme = 'light';
    const st = document.createElement('style');
    st.textContent = 'body{overflow:hidden} .tile{position:fixed; inset:0; z-index:999; display:grid; grid-template-columns:1fr 440px; gap:34px; align-items:center; padding:0 44px; background:radial-gradient(700px 420px at 92% -10%, rgba(232,149,42,.34), transparent 62%), radial-gradient(560px 380px at 0% 115%, rgba(47,157,98,.26), transparent 60%), #0c1015; color:#eef1f4} .tile .kick{font-size:13px} .tile h1{font:800 54px/1.04 var(--fd); margin:14px 0 22px; color:#fff; letter-spacing:-.015em} .tile h1 em{font-style:normal; color:#1b1206; background:linear-gradient(135deg, #f6c56e, #e8952a); border-radius:.22em; padding:0 .16em .04em; display:inline-block; transform:rotate(-3deg)} .tile ul{list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:11px} .tile li{display:flex; align-items:center; gap:12px; font:600 18px/1.3 var(--fb); color:#d5dae0} .tile li b{font:700 13px/1 var(--fm); width:30px; height:30px; border-radius:50%; display:grid; place-items:center; background:rgba(242,179,84,.2); color:#f2b354; flex:none} .tile .ncard{color:var(--ink); animation:none; padding:26px 26px 24px; transform:rotate(1.5deg); box-shadow:0 30px 70px -20px rgba(0,0,0,.7)} .tile .q-s{font-size:21px; margin:18px 0 20px; text-align:center; text-align-last:center} .tile .qb{min-height:60px; font-size:18px} .tile .q-v{margin-top:18px; font-size:17px}';
    document.head.appendChild(st);
    const d = document.createElement('div'); d.className = 'tile';
    d.innerHTML = '<div><div class="kick">' + t.kick + '</div><h1>' + t.h1.replace('<em>10</em> ', '<em>10</em><br>') + '</h1><ul>' + t.how.map((x, i) => '<li><b>' + (i + 1) + '</b>' + x + '</li>').join('') + '</ul></div>' +
      '<div class="ncard q is-ok" style="--c:var(--c' + A.c + ')"><div class="dots"><i class="ok"></i><i class="ok"></i><i class="bad"></i><i class="ok"></i><i class="cur"></i><i></i><i></i><i></i><i></i><i></i></div>' +
      '<div class="q-top"><span class="stc" style="--c:var(--c' + A.c + ')"><i>' + A.n + '</i>' + A.sh + '</span><span class="q-tag new">' + t.tag + '</span><span class="q-no">5 / 10</span></div>' +
      '<p class="q-s">' + q[2] + '</p><div class="q-btns"><button class="qb t right" disabled><b>' + ck + '</b>' + t.yes + '</button><button class="qb f dim" disabled><b>' + cx + '</b>' + t.no + '</button></div>' +
      '<div class="q-v ok"><b>' + ck + '</b><span>' + t.v + '</span></div></div>';
    document.body.appendChild(d);
  }, t);
  await p.waitForTimeout(700);
  await p.screenshot({ path: path.join(root, 'img', 'apps', L === 'hu' ? 'napi10.jpg' : 'napi10-en.jpg'), type: 'jpeg', quality: 86 });
  await p.goto(`http://127.0.0.1:${PORT}/${t.q}`, { waitUntil: 'load' }); await p.waitForTimeout(2200);
  await p.screenshot({ path: path.join(root, 'img', 'apps', L === 'hu' ? 'kereso.jpg' : 'kereso-en.jpg'), type: 'jpeg', quality: 86 });
  await ctx.close(); console.log(L, 'kész');
}
await b.close(); srv.kill();
