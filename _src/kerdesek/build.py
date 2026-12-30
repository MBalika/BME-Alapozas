#!/usr/bin/env python3
"""Vizsgakérdések – a kérdésbank kérdései válaszokkal – építő.

  python3 _src/kerdesek/build.py      → kerdesek/index.html

Bemenet:
  kerdesek.py            a fejezetek (cím, rövid név, állomásszín, tananyag-appok, a bank első kérdésszáma), a bank elírásainak javítása
  k1.py … k7.py          fejezetenként a kérdések a bank sorrendjében: Q(kérdés, a lényeg 1–2 mondatban, [a válasz pontjai], [(felirat, app, horgony), …])
                         – a tények a tananyag-appok szövegéből valók; a horgony az app szakaszazonosítója (üres = az app eleje), 'parok' = a „Ne keverd össze!” oldal egy párja
  ../kereso/build.py     az appok címe és listája (APPS), a horgonyjavítások (ANCHOR_FIX); ../kereso/adat/<app>.hu.json: a szakaszazonosítók ellenőrzéséhez
  page.tpl.html, kerdesek.css, kerdesek.js, start.js, ../parok/parok.css eleje (alap, fejléc, hős), a kereső formázó részletei (../kereso/fmt), ../style.css
Jelölés a szövegekben:  x_y, x_{yz} alsó index · ~ nem törő szóköz · [[…]] hosszú képlet: nem törik, keskeny kijelzőn a saját dobozában görgethető.
A build hibával leáll, ha egy hivatkozás nem létező szakaszra mutat, vagy egy fejezet kérdésszáma eltér.
"""
import glob, importlib.util, json, os, re, html as _html

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, '..', '..'))
out_dir = os.path.join(root, 'kerdesek')
os.makedirs(out_dir, exist_ok=True)
B = 'https://bme-alapozas.vercel.app'
ksrc = os.path.join(here, '..', 'kereso')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


KB = _load('kereso_build', os.path.join(ksrc, 'build.py'))
APPS, ANCHOR_FIX = {a[0]: a for a in KB.APPS}, KB.ANCHOR_FIX
META = _load('kerdesek_meta', os.path.join(here, 'kerdesek.py'))
PAROK = {p['id'] for p in _load('parok_adat', os.path.join(here, '..', 'parok', 'parok.py')).PAROK}
WORDS = {}   # fejezetenként a bővített válaszok szószáma: [(szó, kérdésszám), …]
EXPECT = {1: 27, 2: 25, 3: 24, 4: 5, 5: 4, 6: 22, 7: 17}

T = {
    'title': 'Vizsgakérdések válaszokkal – Alapozás',
    'desc': 'Az Alapozás tárgy kérdésbankjának mind a 124 kérdése fejezetenként: a lényeg egy-két mondatban, a válasz pontjai, és ugrás a tananyag megfelelő részére – vizsga előtt.',
    'name': 'Vizsgakérdések', 'course': 'Alapozás', 'home': 'Nyitóoldal', 'home_aria': 'Alapozás – nyitóoldal', 'skip': 'Ugrás a kérdésekhez',
    'kick': 'BME Alapozás · vizsgára készülve',
    'h1': 'Vizsgakérdések <em>válaszokkal</em>',
    'lead': 'A kérdésbank 124 kérdése lefedi a teljes tananyagot, a vizsgán ezekből a kérdésekből fogtok kapni összesen ötöt – sokszor kombinálva több kérdést. Itt minden egyes kérdésről egy rövidebb összefoglalót, „emlékeztetőt” láthattok (ábrák és képek nélkül), a kérdésekhez csatolt linkeken keresztül a részletes válaszokat is megtaláljátok.',
    'st_l': 'kérdést már tudok', 'mini_aria': 'Haladás fejezetenként', 'draw': 'Húzz egy kérdést!', 'pick': 'Melyik fejezet?',
    'search': 'Keresés a kérdésekben és a válaszokban', 'todo': 'Még nem tudom', 'theme': 'Világos vagy sötét téma',
    'empty': 'Nincs a szűrésnek megfelelő kérdés. Töröld a keresőszót, vagy kapcsold ki a „Még nem tudom” szűrőt.',
    'note': 'A válaszok a tananyag szövegéből készült összefoglalók: a vizsgán a saját szavaiddal, ábrával felelj. A „már tudom” jelöléseidet csak ez a böngésző tárolja, belépés nélkül.',
}
TX = {
    'lead': 'A lényeg', 'points': 'A válasz pontjai', 'where': 'Hol van a tananyagban?', 'know': 'Ezt már tudom', 'stOk': 'Már tudom', 'stNo': 'Még nem jelöltem',
    'res': '{n} kérdés a szűrésben', 'openAll': 'Mindet kinyit', 'closeAll': 'Mindet becsuk', 'close': 'Bezárás',
    'drawn': 'Húzott kérdés · {n}.', 'show': 'Mutasd a választ', 'other': 'Másikat húzok', 'notYet': 'Még nem tudtam', 'knew': 'Tudtam',
    'sum': 'Ebben a körben: {n} kérdés, ebből {k} ment', 'searchShort': 'Keresés',
}


NAMES = re.compile(r'\b(Schneebeli|Rankine|Boussinesq|Steinbrenner|Terzaghi|Larssen|Hoesch|Brinch Hansen|Casagrande|Burland|Dywidag|Prandtl|Meyerhof|Coulomb|Winkler|Kögler|Geobor|Franki|Siemens|Jáky|Kany|Gauss|Mohr)(?![a-záéíóöőúüű])')


def read(*p):
    return open(os.path.join(*p), encoding='utf-8').read()


def nb(s):
    return s.replace('~', '\u00a0')


OPS = set('=≤≥<>≈·×/+−±∝:→')
_SYM = re.compile(r"[\d_′²³⁰-⁹α-ωΑ-Ωσ]")
_FN = re.compile(r'(^|[^a-záéíóöőúüű])(tg|ctg|sin|cos|ln|log)$')
_UNIT = re.compile(r'^(g/cm³|t/m³|kN/m³|kN/m²|kN/m|kNm|kPa|MPa|MN|mBf|m/s|m²|m³|mm|cm|km|kN|m|°|%|db)(?![a-záéíóöőúüűA-Z])')


def _sym(t):
    t = t.strip('(),.;:!?„”')
    return bool(_SYM.search(t)) or len(t) <= 2 or t in ('tg', 'ctg')


def formulas(s):
    """képletek védelme: az operátor körüli szóköz nem törhet (indexhatáron sem), az egész képlet egy egység:
    \x01…\x02 = .nw (rövid), \x03…\x02 = .fx (hosszú: keskeny kijelzőn görgethető)"""
    t = s.split(' '); n = len(t); j = [False] * n
    for i in range(n - 2):
        if t[i + 1] in OPS and t[i] and t[i + 2]:
            a, b = _sym(t[i]), _sym(t[i + 2])
            if (a and b) if t[i + 1] == '→' else (a or b): j[i] = j[i + 1] = True
    for i in range(n - 1):
        if _FN.search(t[i]) and t[i + 1]: j[i] = True
    for i in range(n - 1):                                   # a képlet végén álló szám + mértékegység
        if not j[i] and i and j[i - 1] and re.search(r'[\d⁰-⁹²³]$', t[i]) and _UNIT.match(t[i + 1]): j[i] = True
    out = []; i = 0
    while i < n:
        k = i
        while k < n - 1 and j[k]: k += 1
        if k > i:
            run = '\u00a0'.join(t[i:k + 1]); m = re.match(r'^(.*?)([.,;:!?)”]*)$', run, re.S)
            body, tail = m.group(1), m.group(2)
            while tail.startswith(')') and body.count('(') > body.count(')'): body += ')'; tail = tail[1:]
            vis = len(re.sub(r'[_{}^]', '', body))
            out.append(('\x03' if vis > 26 else '\x01') + body + '\x02' + tail)
        else: out.append(t[i])
        i = k + 1
    return ' '.join(out)


def fmt(s):
    parts = re.split(r'(\[\[.+?\]\])', s)
    s = ''.join(x if x.startswith('[[') else formulas(x) for x in parts)
    s = _html.escape(s, quote=False)
    s = re.sub(r'\[\[(.+?)\]\]', r'<span class="fx">\1</span>', s)
    s = s.replace('\x01', '<span class="nw">').replace('\x03', '<span class="fx">').replace('\x02', '</span>')
    s = NAMES.sub(r'<span class="nw">\1</span>', s)
    s = re.sub(r'\^\{([^}]+)\}', r'<sup>\1</sup>', s)
    return nb(re.sub(r'_(\{[^}]+\}|\w)', lambda m: '<sub>' + m.group(1).strip('{}') + '</sub>', s)).replace('|', '\u00ad')


def fix(s):
    for a, b in META.ELIRAS: s = s.replace(a, b)
    return s


def link(l, where):
    lab, app, anc = l
    if app == 'parok':
        assert anc in PAROK, '%s: nincs ilyen fogalompár: %s' % (where, anc)
        return [fmt(lab), 'Ne keverd össze!', '/parok#' + anc, 1, '↔']
    a = APPS[app]; ids = SECS[app]
    assert not anc or anc in ids, '%s: a(z) %s appban nincs „%s” szakasz' % (where, app, anc)
    anc = ANCHOR_FIX.get(app, {}).get(anc, anc)
    return [fmt(lab), a[5], a[7] + ('#' + anc if anc else ''), a[2], a[1]]


def section_ids():
    """szakaszazonosítók appként: a kereső gyűjtése + (ha a testvér-repó megvan) az app oldalának minden id-je"""
    repos = {'talaj': 'talajfelderites', 'tervezes': 'sikalapoktervezese', 'teherbiras': 'sikalapok-teherbirasszamitasa', 'allekonysag': 'sikalapokallekonysagvizsgalata', 'sullyedes': 'sikalapok-sullyedesszamitasa',
             'vedekezes': 'vedekezesakarossullyedesekellen', 'kedvezotlen': 'kedvezotlen-altalaj', 'hatasok': 'sikalapokaterohatasok', 'mely': 'melyalapozasok', 'munkater': 'munkaterhatarolasok'}
    out = {}
    for k, r in repos.items():
        d = json.loads(read(ksrc, 'adat', k + '.hu.json'))
        ids = {s['id'] for s in d['secs']} | {g['a'] for g in d['gloss'] if g.get('a')} | set(ANCHOR_FIX.get(k, {}))
        p = os.path.join(root, '..', r, 'index.html')
        if os.path.exists(p): ids |= set(re.findall(r'\bid="([^"]+)"', read(p)))
        out[k] = ids
    return out


SECS = section_ids()


def collect():
    chs, total = [], 0
    for no, title, short, col, apps, first in META.FEJEZETEK:
        K = _load('k%d' % no, os.path.join(here, 'k%d.py' % no)).KERDESEK
        BOV = {}
        for f in sorted(glob.glob(os.path.join(here, 'bov', 'b%d_*.py' % no))):
            part = _load(os.path.basename(f)[:-3], f).B
            assert not (set(part) & set(BOV)), 'kétszer bővített kérdés: %s %s' % (f, sorted(set(part) & set(BOV)))
            BOV.update(part)
        assert all(first <= n < first + len(K) for n in BOV), '%d. fejezet: nem létező kérdésszám a bővítésben: %s' % (no, sorted(BOV))
        assert len(K) == EXPECT[no], '%d. fejezet: %d kérdés a várt %d helyett' % (no, len(K), EXPECT[no])
        qs = []
        for i, q in enumerate(K):
            n = first + i; where = '%d/%d' % (no, n)
            assert q['q'].strip() and q['a'].strip() and len(q['p']) >= 3 and q['l'], where
            if n in BOV:
                a, blocks = BOV[n]
                assert a.strip() and len(blocks) >= 3 and all(t.strip() and len(pts) >= 1 for t, pts in blocks), where
                p = [[fmt(t), [fmt(x) for x in pts]] for t, pts in blocks]
                w = len(re.sub(r'<[^>]+>', ' ', fmt(a) + ' ' + ' '.join(x for b in p for x in b[1])).split()); WORDS.setdefault(no, []).append((w, n))
            else:
                a, p = q['a'], [fmt(x) for x in q['p']]
            qs.append({'id': '%d-%d' % (no, n), 'no': n, 'q': fmt(fix(q['q'])), 'a': fmt(a), 'p': p, 'l': [link(l, where) for l in q['l']]})
        total += len(qs)
        chs.append({'no': no, 't': fmt(title), 'ts': short, 'c': col, 'apps': [[APPS[a][5], APPS[a][7], APPS[a][2], APPS[a][1]] for a in apps], 'q': qs})
    return {'n': total, 'ch': chs}


CHEV = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'


def chapters(data):
    o = []
    for c in data['ch']:
        o.append('<section class="kch" id="f%d" data-ch="%d" style="--c:var(--c%d)">' % (c['no'], c['no'], c['c']))
        apps = ''.join('<a href="%s" target="_blank" rel="noopener" style="--a:var(--c%d)"><i>%s</i>%s</a>' % (a[1], a[2], a[3], a[0]) for a in c['apps'])
        o.append('<header class="kchh"><span class="kno" aria-hidden="true">%d</span><div class="kk">%d. fejezet · %d kérdés</div><h2>%s</h2>'
                 '<div class="kcnt"><b><span>0</span><small>/ %d</small></b><button class="kall" type="button">%s</button></div><div class="kapps">Tananyag: %s</div></header>'
                 % (c['no'], c['no'], len(c['q']), c['t'], len(c['q']), TX['openAll'], apps))
        o.append('<ol class="klist">')
        for q in c['q']:
            o.append('<li class="kq" id="k-%s" data-id="%s"><button class="kqh" type="button" aria-expanded="false" aria-controls="a-%s"><span class="kn">%d.</span><span class="kt">%s</span><i class="kst" aria-hidden="true"></i>%s</button><div class="kqa" id="a-%s" hidden></div></li>'
                     % (q['id'], q['id'], q['id'], q['no'], q['q'], CHEV, q['id']))
        o.append('</ol></section>')
    return '\n'.join(o)


def page(data):
    tpl = read(here, 'page.tpl.html')
    css_site = read(here, '..', 'style.css')
    fonts = '\n'.join(l for l in css_site.splitlines() if l.startswith('@font-face')).replace('url(fonts/', 'url(/fonts/')
    m = re.search(r':root\{.*?(?=\n\*\{box-sizing)', css_site, re.S)
    assert m, 'a nyitóoldal style.css-ében nem található a :root blokk'
    pcss = read(here, '..', 'parok', 'parok.css'); cut = pcss.index('/* ===== állomásszűrő')
    css = fonts + '\n' + m.group(0) + '\n' + pcss[:cut] + read(here, 'kerdesek.css')
    guard = read(ksrc, 'fmt', 'guard.orig.js')
    for name, val in (('BLOCK', "main p, .plead, .kpts li, .kqh .kt, .kdq, footer p, footer li"),
                      ('HYPH', "main p, .plead, .kpts li, .kqh .kt, footer p"),
                      ('NOHY', "sub, sup, code, label, output, td, th, .nw, .fx, h1, h2, h3, h4, h5, .kick, .mono, small, .pch, .kall, .kok, .kdb, .ktodo, .tbtn, .kn, .kk, .kh, .klnk, .kapps, .kdtag, .kdk, .kdsum, .kres, .pl, .pgo, .kbh")):
        guard, n = re.subn(r"const %s = '[^']*';" % name, "const %s = '%s';" % (name, val), guard, count=1)
        assert n == 1, name
    js = '\n'.join([
        "const EN = (document.documentElement.lang || '').toLowerCase().startsWith('en');",
        "const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => Array.from(r.querySelectorAll(s));",
        'const TX = ' + json.dumps({k: nb(v) for k, v in TX.items()}, ensure_ascii=False) + ';',
        guard, read(ksrc, 'fmt', 'rag3.js'), read(here, 'start.js'), read(here, 'kerdesek.js'),
    ])
    nav = ['<button type="button" class="pch kcb all on" data-ch="" aria-pressed="true"><i aria-hidden="true">∑</i><span>Minden fejezet</span><small>0/%d</small></button>' % data['n']]
    mini = []
    for c in data['ch']:
        nav.append('<button type="button" class="pch kcb" data-ch="%d" aria-pressed="false" style="--c:var(--c%d)"><i>%d</i><span>%s</span><small>0/%d</small></button>' % (c['no'], c['c'], c['no'], c['t'], len(c['q'])))
        mini.append('<a href="#f%d" data-ch="%d" style="--c:var(--c%d)" aria-label="%d. fejezet: %s"><span><i></i></span>%d</a>' % (c['no'], c['no'], c['c'], c['no'], c['ts'], c['no']))
    rep = {k: nb(v) for k, v in T.items()}
    rep.update({
        'LANG': 'hu', 'CSS': css, 'JS': js.replace('</script>', '<\\/script>'),
        'DATA': json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'),
        'FMTJUST': read(ksrc, 'fmt', 'fmtjust.js'), 'KEEPPOS': read(here, '..', 'keep-pos.js').strip(),
        'CHAPTERS': chapters(data), 'NAV': '\n'.join(nav), 'MINI': '\n'.join(mini), 'N': str(data['n']),
        'HOME': '/', 'OGIMG': 'kerdesek.jpg', 'HYPHLANG': '"hu": "FORCEHYPHENOPOLY"',
    })

    def sub(mo):
        k = mo.group(1)
        if k not in rep: raise SystemExit('hiányzó sablonkulcs: ' + k)
        return rep[k]
    return re.sub(r'\{\{(\w+)\}\}', sub, tpl)


def main():
    data = collect()
    assert data['n'] == 124, data['n']
    html = page(data)
    open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8').write(html)
    nl = sum(len(q['l']) for c in data['ch'] for q in c['q'])
    print('hu | fejezet', len(data['ch']), '| kérdés', data['n'], '| hivatkozás', nl, '| oldal', len(html) // 1024, 'KB')
    for c in data['ch']:
        w = sorted(WORDS.get(c['no'], []))
        print('  %d. fejezet: bővítve %d / %d' % (c['no'], len(w), len(c['q'])) + ('' if not w else ' | szó: min %d (%d.), átlag %d, max %d (%d.)' % (w[0][0], w[0][1], sum(x[0] for x in w) // len(w), w[-1][0], w[-1][1]))
              + ('' if not [x for x in w if x[0] < 185] else ' | RÖVID (<185): ' + ', '.join('%d.' % x[1] for x in w if x[0] < 185)))


if __name__ == '__main__':
    main()
