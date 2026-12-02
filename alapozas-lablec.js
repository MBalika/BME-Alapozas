/* Az Alapozás-sorozat közös lábléce – a nyitóoldal láblécével azonos tartalom minden tananyag-app alján.
   Beépítés az appban (a <footer> helyén):
     <footer class="alf" data-app="tervezes"> …az app saját rövid megjegyzése (p elemek), ha van… </footer>
     <script src="https://bme-alapozas.vercel.app/alapozas-lablec.js" defer></script>
   - a nyelvet a <html lang> adja (en… → angol, a hivatkozások az /en oldalakra mutatnak);
   - data-app: az app azonosítója (lásd a lenti listát), ez a tétel „itt vagy” jelzést kap;
   - a szélesség az app tartalmához igazítható: style="--alf-w:1180px; --alf-pad:18px" (a belső margóval együtt;
     alapérték 1200px és 28px – keskeny kijelzőn 22, ill. 16px);
   - az app saját megjegyzései a lábléc aljára, kisebb betűvel kerülnek.
   Ha egy app neve, címe vagy sorrendje változik, csak ezt a fájlt kell módosítani. */
(function () {
  'use strict';
  if (window.__alapozasLablec) return;
  window.__alapozasLablec = true;
  var B = 'https://bme-alapozas.vercel.app';
  // [azonosító, állomás, magyar név, angol név, magyar cím, angol cím]
  var A = [
    ['nyito', '1', 'Alapozás – nyitóoldal', 'Foundation Engineering – home page', B + '/', B + '/en'],
    ['talaj', '2', 'Talajfelderítés', 'Ground investigation', 'https://talajfelderites.vercel.app/', 'https://talajfelderites.vercel.app/en'],
    ['tervezes', '3', 'Síkalapok tervezése', 'Design of shallow foundations', 'https://sikalapoktervezese.vercel.app/', 'https://sikalapoktervezese.vercel.app/en'],
    ['teherbiras', '3b', 'Síkalapok teherbírásszámítása', 'Bearing resistance of shallow foundations', 'https://sikalapok-teherbirasszamitasa.vercel.app/', 'https://sikalapok-teherbirasszamitasa.vercel.app/en'],
    ['allekonysag', '4', 'Síkalapok állékonyságvizsgálata', 'Stability of shallow foundations', 'https://sikalapokallekonysagvizsgalata.vercel.app/', 'https://sikalapokallekonysagvizsgalata.vercel.app/en'],
    ['sullyedes', '5', 'Síkalapok süllyedésszámítása', 'Settlement of shallow foundations', 'https://sikalapok-sullyedesszamitasa.vercel.app/', 'https://sikalapok-sullyedesszamitasa.vercel.app/en'],
    ['vedekezes', '5b', 'Védekezés a káros süllyedések ellen', 'Protection against harmful settlement', 'https://vedekezesakarossullyedesekellen.vercel.app/', 'https://vedekezesakarossullyedesekellen.vercel.app/en'],
    ['kedvezotlen', '6', 'Alapozás kedvezőtlen altalajon', 'Foundations on unfavourable ground', 'https://kedvezotlen-altalaj.vercel.app/', 'https://kedvezotlen-altalaj.vercel.app/en'],
    ['hatasok', '7', 'Síkalapokat érő hatások', 'External effects on shallow foundations', 'https://sikalapokaterohatasok.vercel.app/', 'https://sikalapokaterohatasok.vercel.app/en'],
    ['mely', '8', 'Mélyalapozások', 'Deep foundations', 'https://melyalapozasok.vercel.app/', 'https://melyalapozasok.vercel.app/en'],
    ['munkater', '9', 'Munkatérhatárolások', 'Excavation support', 'https://munkaterhatarolasok.vercel.app/', 'https://munkaterhatarolasok.vercel.app/en'],
    ['telek', '1–9', 'Egy telek, egy félév', 'One site, one semester', B + '/telek', B + '/telek/en'],
    ['helyszinelok', '3–9', 'Geotechnikai helyszínelők', 'Geotechnical CSI', B + '/helyszinelok', B + '/helyszinelok/en'],
    ['tippelj', '1–9', 'Tippelj, aztán számolj', 'Guess, then calculate', B + '/tippelj', B + '/tippelj/en'],
    ['arlabor', '1–9', 'Alapozás AR labor', 'Foundation Engineering AR lab', B + '/ar-labor', B + '/ar-labor/en']
  ];
  var CSS = [
    'footer.alf{display:block;box-sizing:border-box;width:auto;max-width:none;margin:0;border:0;border-radius:0;box-shadow:none;background:#080b0f;color:#a6adb5;padding:56px 0 40px;font-family:inherit;font-size:14.5px;line-height:1.6;font-weight:400;text-align:left;letter-spacing:normal;clear:both}',
    'footer.alf *{box-sizing:border-box}',
    'footer.alf .alf-in{max-width:var(--alf-w,1200px);margin:0 auto;padding:0 var(--alf-pad,28px)}',
    'footer.alf .alf-g{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1.9fr);gap:40px}',
    'footer.alf p{margin:0;padding:0;text-align:left;hyphens:none;-webkit-hyphens:none;color:inherit;font-size:inherit;line-height:inherit;max-width:none}',
    'footer.alf b{color:#eeeae1;font-weight:700}',
    'footer.alf a{color:#eeeae1;text-decoration:none;background:none;border:0}',
    'footer.alf a:hover{text-decoration:underline}',
    'footer.alf .alf-t{margin:0 0 6px}',
    'footer.alf .alf-by{margin:16px 0 0}',
    'footer.alf .alf-m{margin:6px 0 0;font-family:ui-monospace,"JetBrains Mono",SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;letter-spacing:.02em}',
    'footer.alf .alf-nav>b{display:block}',
    'footer.alf ol{margin:10px 0 0;padding:0;list-style:none;columns:2;column-gap:30px}',
    'footer.alf li{margin:0;padding:5px 0;break-inside:avoid;display:flex;gap:10px;align-items:baseline;text-align:left;hyphens:none;-webkit-hyphens:none;list-style:none}',
    'footer.alf li::before,footer.alf li::marker{content:none}',
    'footer.alf li i{flex:none;min-width:26px;font-family:ui-monospace,"JetBrains Mono",SFMono-Regular,Menlo,Consolas,monospace;font-size:11.5px;line-height:1;font-style:normal;font-weight:700;color:#a6adb5;white-space:nowrap}',
    'footer.alf li.on span{color:#f2b354;font-weight:700}',
    'footer.alf li.on i{color:#f2b354}',
    'footer.alf li em{flex:none;font-style:normal;font-family:ui-monospace,"JetBrains Mono",SFMono-Regular,Menlo,Consolas,monospace;font-size:10.5px;line-height:1;letter-spacing:.06em;text-transform:uppercase;color:#080b0f;background:#f2b354;border-radius:5px;padding:3px 6px 2px;white-space:nowrap}',
    'footer.alf .alf-notes{margin:34px 0 0;padding:18px 0 0;border-top:1px solid rgba(255,255,255,.1);font-size:13px;line-height:1.6;color:#8d949c}',
    'footer.alf .alf-notes p{margin:0 0 6px;text-align:justify;text-justify:inter-word;hyphens:manual;-webkit-hyphens:manual}',
    'footer.alf .alf-notes p:last-child{margin-bottom:0}',
    'footer.alf .alf-notes a{color:#d6d2c8;text-decoration:underline;text-underline-offset:2px}',
    '@media (max-width:880px){footer.alf .alf-in{padding:0 22px}footer.alf .alf-g{grid-template-columns:minmax(0,1fr);gap:30px}}',
    '@media (max-width:640px){footer.alf{padding:44px 0 34px}footer.alf .alf-in{padding:0 16px}footer.alf ol{columns:1}}'
  ].join('\n');

  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }

  function build(f) {
    if (f.getAttribute('data-alf-done')) return;
    f.setAttribute('data-alf-done', '1');
    var EN = /^en/i.test(document.documentElement.lang || '');
    var cur = f.getAttribute('data-app') || '';
    var T = EN
      ? { name: 'Foundation Engineering', uni: 'Budapest University of Technology and Economics<br>Faculty of Civil Engineering<br>Department of Engineering Geology and Geotechnics', by: 'Created by Dr&nbsp;Balázs Móczár', ser: 'Interactive learning series', list: 'Modules by station', here: 'you are here', nav: 'Foundation Engineering modules' }
      : { name: 'Alapozás', uni: 'Budapesti Műszaki és Gazdaságtudományi Egyetem<br>Építőmérnöki Kar<br>Geotechnika és Mérnökgeológia Tanszék', by: 'Készítette: Dr.&nbsp;Móczár Balázs', ser: 'Interaktív tananyag-sorozat', list: 'Az állomások tananyagai', here: 'itt vagy', nav: 'Az Alapozás tananyagai' };
    var li = A.map(function (a) {
      var nm = esc(EN ? a[3] : a[2]), url = EN ? a[5] : a[4], num = a[1].replace('–', '⁠–⁠');
      if (a[0] === cur) return '<li class="on" aria-current="page"><i>' + num + '</i><span>' + nm + '</span><em>' + T.here + '</em></li>';
      return '<li><i>' + num + '</i><a href="' + url + '">' + nm + '</a></li>';
    }).join('');
    var home = EN ? A[0][5] : A[0][4];
    // az app saját megjegyzései (a lábléc eredeti tartalma) a lábléc aljára kerülnek
    var notes = document.createElement('div');
    notes.className = 'alf-notes';
    while (f.firstChild) notes.appendChild(f.firstChild);
    var hasNotes = !!(notes.textContent || '').trim();
    var inner = document.createElement('div');
    inner.className = 'alf-in';
    inner.innerHTML =
      '<div class="alf-g">' +
        '<div class="alf-id">' +
          '<p class="alf-t"><a href="' + home + '"><b>' + T.name + '</b></a> (BMEEOGTMAT45)</p>' +
          '<p class="alf-l">' + T.uni + '</p>' +
          '<p class="alf-l alf-by">' + T.by + '</p>' +
          '<p class="alf-m">' + T.ser + '</p>' +
        '</div>' +
        '<nav class="alf-nav" aria-label="' + T.nav + '"><b>' + T.list + '</b><ol>' + li + '</ol></nav>' +
      '</div>';
    if (hasNotes) inner.appendChild(notes);
    f.appendChild(inner);
  }

  function run() {
    if (!document.getElementById('alf-css')) {
      var st = document.createElement('style');
      st.id = 'alf-css';
      st.textContent = CSS;
      document.head.appendChild(st);
    }
    var fs = document.querySelectorAll('footer.alf');
    for (var i = 0; i < fs.length; i++) build(fs[i]);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
