#!/usr/bin/env python3
"""„Ne keverd össze!” – fogalompárok oldala – építő.

  python3 _src/parok/build.py      → parok/index.html, parok/en.html

Bemenet:
  parok.py                           a párok válogatása: a különbség egy mondatban, három összehasonlító sor, emlékeztető, ábrafeliratok
  abrak.py                           a párok ábrái (saját rajzú, mozgó SVG-jelenetek)
  ../kereso/adat/<app>.<nyelv>.json  az appok fogalomtára – a meghatározások szó szerint innen jönnek (a kereső scrape.mjs-e gyűjti)
  page.tpl.html, parok.css, parok.js, start.js, a kereső formázó részletei (../kereso/fmt), a nyitóoldal ../style.css (betűk, színek)
Ha egy app fogalomtára változott:  node _src/kereso/scrape.mjs <szülőmappa> <app>  →  (a parok.py sorszámainak átnézése)  →  python3 _src/parok/build.py
Minden szöveg két nyelven áll (T: sablon, TX: böngészőben futó kód); a „~” nem törő szóköz, az x_y / x_{yz} alsó index.
"""
import importlib.util, json, os, re

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, '..', '..'))
out_dir = os.path.join(root, 'parok')
os.makedirs(out_dir, exist_ok=True)
B = 'https://bme-alapozas.vercel.app'
ksrc = os.path.join(here, '..', 'kereso')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


KB = _load('kereso_build', os.path.join(ksrc, 'build.py'))
APPS, ANCHOR_FIX = KB.APPS, KB.ANCHOR_FIX
PAROK = _load('parok_adat', os.path.join(here, 'parok.py')).PAROK
ABR = _load('parok_abrak', os.path.join(here, 'abrak.py'))

T = {
    'title': ('Ne keverd össze! – fogalompárok – Alapozás', 'Don’t mix them up! – concept pairs – Foundation Engineering'),
    'desc': ('Az Alapozás tárgy könnyen összekeverhető fogalmai párban, egymás mellett: mozgó ábra, a különbség egy mondatban, összehasonlítás és gyorspróba – zárthelyi és vizsga előtt.',
             'The easily confused concepts of Foundation Engineering in pairs, side by side: animated figures, the difference in one sentence, a comparison and a quick test – before the tests and the exam.'),
    'name': ('Ne keverd össze!', 'Don’t mix them up!'),
    'course': ('Alapozás', 'Foundation Engineering'),
    'home': ('Nyitóoldal', 'Home page'),
    'home_aria': ('Alapozás – nyitóoldal', 'Foundation Engineering – home page'),
    'skip': ('Ugrás a párokhoz', 'Skip to the pairs'),
    'kick': ('BME Alapozás · zárthelyi és vizsga előtt', 'Foundation Engineering · before the tests and the exam'),
    'h1': ('Ne <em>keverd össze!</em>', 'Don’t <em>mix them up!</em>'),
    'lead': ('Álló vagy lebegő cölöp? Magnitúdó vagy intenzitás? A tárgy könnyen összekeverhető fogalmai párban, egymás mellett: mozgó ábra, a különbség egy mondatban és egy gyorspróba. A meghatározások a tananyagok fogalomtárából valók.',
             'End-bearing or friction pile? Magnitude or intensity? The easily confused concepts of the course in pairs, side by side: animated figures, the difference in one sentence and a quick test. The definitions come from the glossaries of the modules.'),
    'st_l': ('pár megvan', 'pairs done'),
    'mix': ('Vegyes kör: 10 állítás', 'Mixed round: 10 statements'),
    'pick': ('Melyik állomás?', 'Which station?'),
    'all': ('Mind', 'All'),
    'theme': ('Világos vagy sötét téma', 'Light or dark theme'),
    'lang_aria': ('English version', 'Magyar változat'),
    'note': ('Egy pár akkor „van meg”, ha a gyorspróbáját hibátlanul megoldottad. A haladásodat csak ez a böngésző tárolja, belépés nélkül.',
             'A pair is “done” once you have completed its quick test without a mistake. Your progress is stored only in this browser, with no sign-in.'),
    'station': ('állomás', 'station'),
}
TX = {
    'title': T['title'],
    'site': ('Alapozás', 'Foundation Engineering'),
    'docTitle': ('{a} vagy {b}? – Ne keverd össze!', '{a} or {b}? – Don’t mix them up!'),
    'all': ('Minden pár', 'All pairs'),
    'prev': ('Előző pár', 'Previous pair'),
    'next': ('Következő pár', 'Next pair'),
    'nextPair': ('Következő pár', 'Next pair'),
    'more': ('Megnézem a tananyagban', 'See it in the module'),
    'rows': ('A különbség sorról sorra', 'The difference, line by line'),
    'tip': ('Így jegyezd meg', 'How to remember it'),
    'done': ('Megvan', 'Done'),
    'again': ('Újra', 'Again'),
    'qTitle': ('Melyik melyik?', 'Which is which?'),
    'qSub': ('Hat állítás · koppints arra, amelyikre igaz', 'Six statements · tap the one it is true for'),
    'qFull': ('Hibátlan – ezt a párt már nem kevered össze.', 'Flawless – you will not mix up this pair any more.'),
    'qPart': ('Majdnem. Nézd át még egyszer a sorokat, aztán próbáld újra.', 'Almost. Go through the lines once more, then try again.'),
    'mixTitle': ('Vegyes kör', 'Mixed round'),
    'mixSub': ('Tíz állítás, véletlenszerűen az összes párból', 'Ten statements, picked at random from all the pairs'),
    'mixPos': ('10 állítás', '10 statements'),
    'mixFull': ('Tízből tíz – semmit sem keversz össze.', 'Ten out of ten – you do not mix up anything.'),
    'mixPart': ('Ezeket a párokat érdemes még egyszer megnézni:', 'These pairs are worth another look:'),
}


def read(*p):
    return open(os.path.join(*p), encoding='utf-8').read()


def nb(s):
    return s.replace('~', '\u00a0')


def plain(h):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).replace('\u00ad', '').strip()


def fmt(s):
    """x_y, x_{yz} → alsó index; ~ → nem törő szóköz"""
    return nb(re.sub(r'_(\{[^}]+\}|\w)', lambda m: '<sub>' + m.group(1).strip('{}') + '</sub>', s)).replace('|', '\u00ad')


def clean(h):
    return re.sub(r'\s+', ' ', re.sub(r'<(?!/?(?:sub|sup|i|em|b)\b)[^>]+>', '', h)).strip()


def short_of(name):
    return re.sub(r'\s*(\([^)]*\)|[–—-]\s.*)$', '', name).strip()


def collect(li):
    lang = ('hu', 'en')[li]
    gl = {a[0]: json.loads(read(ksrc, 'adat', '%s.%s.json' % (a[0], lang)))['gloss'] for a in APPS}
    app = {a[0]: a for a in APPS}
    out, ids = [], set()
    for p in PAROK:
        assert p['id'] not in ids, p['id']; ids.add(p['id'])
        a = app[p['app']]; rec = {'id': p['id'], 'st': a[1], 'c': a[2], 'app': a[5 + li], 'url': a[7 + li]}
        for k in 'ab':
            sp = p[k]; g = gl[p['app']][sp[li]]
            if li == 1: assert plain(g['t']).lower().startswith(sp[2].lower()), '%s/%s: az angol fogalom „%s”, a várt „%s”' % (p['id'], k, plain(g['t']), sp[2])
            name = fmt(sp[3][li]) if len(sp) > 3 else clean(g['t'])
            rec['n' + k] = name; rec['p' + k] = plain(name)
            rec['s' + k] = fmt(p['short']['ab'.index(k)][li]) if p.get('short') else short_of(name)
            rec['d' + k] = clean(g['d'])
            anc = ANCHOR_FIX.get(p['app'], {}).get(g['a'], g['a'])
            rec['l' + k] = a[7 + li] + ('#' + anc if anc else '')
            rec['c' + k] = fmt(p['cap']['ab'.index(k)][li])
            rec['f' + k] = p['fig']['ab'.index(k)]
        rec['key'] = fmt(p['key'][li]); rec['tip'] = fmt(p['tip'][li])
        rows = []
        for r in p['rows']:
            q, x, y = (fmt(v) for v in r[li * 3:li * 3 + 3])
            f = 1 if (len(r) > 6 or (('=' in x or '=' in y) and max(len(plain(x)), len(plain(y))) > 16)) else 0
            assert plain(x) != plain(y), p['id']
            rows.append([q, x, y, f])
        assert len(rows) == 3, p['id']
        rec['rows'] = rows; out.append(rec)
    return out


def tiles(recs, li):
    o = []
    for r in recs:
        o.append('<a class="tile" href="#%s" data-id="%s" data-st="%s" style="--c:var(--c%d)"><div class="tpic"><span class="ta figA">%s</span><span class="tb figB">%s</span><i class="tvs" aria-hidden="true">VS</i></div>'
                 '<div class="tnm"><b class="na"><span>%s</span></b><b class="nb"><span>%s</span></b></div><div class="tmeta"><i></i>%s · %s</div></a>'
                 % (r['id'], r['id'], r['c'], r['c'], ABR.svg(r['fa'], li, plain(r['na']) + ' – ' + plain(r['ca'])), ABR.svg(r['fb'], li, plain(r['nb']) + ' – ' + plain(r['cb'])), r['sa'], r['sb'], r['st'], r['app']))
    return '\n'.join(o)


def nav(recs, li):
    seen, o = [], ['<button type="button" class="pch all on" data-st="" aria-pressed="true">%s</button>' % T['all'][li]]
    names = {2: ('Talajfelderítés', 'Ground investigation'), 3: ('Síkalapok tervezése', 'Design'), 4: ('Állékonyság', 'Stability'), 5: ('Süllyedés', 'Settlement'),
             6: ('Kedvezőtlen altalaj', 'Unfavourable ground'), 7: ('Hatások', 'External effects'), 8: ('Mélyalapozás', 'Deep foundations'), 9: ('Munkatér', 'Excavation support')}
    for r in recs:
        if r['c'] in seen: continue
        seen.append(r['c'])
        o.append('<button type="button" class="pch" data-st="%d" aria-pressed="false" style="--c:var(--c%d)"><i>%d</i>%s</button>' % (r['c'], r['c'], r['c'], names[r['c']][li]))
    return '\n'.join(o)


def page(li, recs):
    lang = ('hu', 'en-GB')[li]
    tpl = read(here, 'page.tpl.html')
    css_site = read(here, '..', 'style.css')
    fonts = '\n'.join(l for l in css_site.splitlines() if l.startswith('@font-face')).replace('url(fonts/', 'url(/fonts/')
    m = re.search(r':root\{.*?(?=\n\*\{box-sizing)', css_site, re.S)
    assert m, 'a nyitóoldal style.css-ében nem található a :root blokk'
    css = fonts + '\n' + m.group(0) + '\n' + read(here, 'parok.css')
    guard = read(ksrc, 'fmt', 'guard.orig.js')
    for name, val in (('BLOCK', "main p, .plead, .crow > div > span, footer p, footer li"),
                      ('HYPH', "main p, .plead, footer p"),
                      ('NOHY', "sub, sup, code, button, label, output, td, th, .nw, .fx, h1, h2, h3, h4, h5, .kick, .mono, small, .tile b, .tmeta, .pch, .dchip, .dbk, .dar, .dpos, figcaption, .crow > div, .qcard strong, .qend b, .dnx b, .pl, .pgo, .def a, .qmiss a, .qact a")):
        guard, n = re.subn(r"const %s = '[^']*';" % name, "const %s = '%s';" % (name, val), guard, count=1)
        assert n == 1, name
    js = '\n'.join([
        "const EN = (document.documentElement.lang || '').toLowerCase().startsWith('en');",
        "const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => Array.from(r.querySelectorAll(s));",
        'const TX = ' + json.dumps({k: nb(v[li]) for k, v in TX.items()}, ensure_ascii=False) + ';',
        guard,
        read(ksrc, 'fmt', 'rag3.js'),
        read(here, 'start.js'),
        read(here, 'parok.js'),
    ])
    data = {'order': [r['id'] for r in recs], 'p': {r['id']: {k: v for k, v in r.items() if k not in ('fa', 'fb')} for r in recs}}
    rep = {k: nb(v[li]) for k, v in T.items()}
    rep.update({
        'LANG': lang, 'CSS': css, 'JS': js.replace('</script>', '<\\/script>'),
        'DATA': json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'),
        'FMTJUST': read(ksrc, 'fmt', 'fmtjust.js'),
        'KEEPPOS': read(here, '..', 'keep-pos.js').strip(),
        'DEFS': ABR.DEFS, 'TILES': tiles(recs, li), 'NAV': nav(recs, li), 'N': str(len(recs)),
        'OTHER': ('/parok/en', '/parok')[li], 'HOME': ('/', '/en')[li],
        'OGIMG': ('parok.jpg', 'parok-en.jpg')[li],
        'LANGSW': ('<b>HU</b><span>EN</span>', '<span>HU</span><b>EN</b>')[li],
        'LANGREDIR': ("<script>/*nyelv*/try{if(localStorage.getItem('alap-lang')==='en'&&!/[?&]hu\\b/.test(location.search))location.replace('/parok/en'+location.search+location.hash)}catch(e){}</script>", '')[li],
        'OTHERLANG': ('en', 'hu')[li],
        'HYPHLANG': ('"hu": "FORCEHYPHENOPOLY"', '"en-gb": "FORCEHYPHENOPOLY"')[li],
        'ALT_HU': B + '/parok', 'ALT_EN': B + '/parok/en',
    })

    def sub(mo):
        k = mo.group(1)
        if k not in rep: raise SystemExit('hiányzó sablonkulcs: ' + k)
        return rep[k]
    return re.sub(r'\{\{(\w+)\}\}', sub, tpl)


def main():
    assert all(len(v) == 2 for v in list(T.values()) + list(TX.values()))
    used = [f for p in PAROK for f in p['fig']]
    assert all(f in ABR.SCENES for f in used), [f for f in used if f not in ABR.SCENES]
    for li, lang in enumerate(('hu', 'en')):
        recs = collect(li)
        html = page(li, recs)
        open(os.path.join(out_dir, ('index.html', 'en.html')[li]), 'w', encoding='utf-8').write(html)
        print(lang, 'pár', len(recs), '| oldal', len(html) // 1024, 'KB')


if __name__ == '__main__':
    main()
