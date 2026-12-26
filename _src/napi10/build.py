#!/usr/bin/env python3
"""Napi 10 kérdés – építő.

  python3 _src/napi10/build.py      → napi10/index.html, napi10/en.html, napi10/adat-hu.js, napi10/adat-en.js

Bemenet: _src/kereso/adat/<app>.<hu|en>.json  „tf” listája (a kereső scrape.mjs-e gyűjti az állomás-appok igaz–hamis
         állításait: állítás, helyes válasz, magyarázat), page.tpl.html, napi10.css, napi10.js, start.js,
         a kereső formázó részletei (../kereso/fmt), a nyitóoldal ../style.css (betűk, színek) és ../keep-pos.js.
Új kérdést itt nem kell írni: ha egy app igaz–hamis állításai változnak,
  node _src/kereso/scrape.mjs <a repók szülőmappája> [app]  →  python3 _src/kereso/build.py  →  python3 _src/napi10/build.py
Az állítás azonosítója az app kulcsa + a magyar szöveg ujjlenyomata: ha egy állítás szövege változik, újnak számít
(a hallgató haladása a többi állításnál megmarad). A magyar és az angol lista sorrendben párban áll.
Minden szöveg két nyelven a T (sablon) és a TX (böngészőben futó kód) táblában áll; a „~” nem törő szóköz.
"""
import hashlib, importlib.util, json, os, re

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, '..', '..'))
out_dir = os.path.join(root, 'napi10')
os.makedirs(out_dir, exist_ok=True)
B = 'https://bme-alapozas.vercel.app'
ksrc = os.path.join(here, '..', 'kereso')

# az állomások táblája (kulcs, állomásszám, szín, nevek, címek) a keresőével közös
_spec = importlib.util.spec_from_file_location('kereso_build', os.path.join(ksrc, 'build.py'))
_kb = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_kb)
APPS = _kb.APPS

T = {
    'title': ('Napi 10 kérdés – Alapozás', 'Daily 10 questions – Foundation Engineering'),
    'desc': ('Napi tíz igaz–hamis állítás az Alapozás tárgy mind a tíz tananyagából, telefonra szabva. Amit elrontasz, az másnap visszajön – így a zárthelyire és a vizsgára apránként, de biztosan készülsz fel.',
             'Ten true-or-false statements a day from all ten Foundation Engineering modules, made for your phone. What you get wrong comes back the next day – steady, bite-sized preparation for the tests and the exam.'),
    'name': ('Napi 10 kérdés', 'Daily 10 questions'),
    'course': ('Alapozás', 'Foundation Engineering'),
    'home': ('Nyitóoldal', 'Home page'),
    'home_aria': ('Alapozás – nyitóoldal', 'Foundation Engineering – home page'),
    'skip': ('Ugrás a kérdésekhez', 'Skip to the questions'),
    'kick': ('BME Alapozás · napi felkészülés', 'Foundation Engineering · daily practice'),
    'h1': ('Napi <em>10</em> kérdés', 'Daily <em>10</em> questions'),
    'lead': ('Naponta tíz igaz–hamis állítás a tárgy mind a tíz tananyagából, vegyesen. Amit elrontasz, az másnap visszajön, amit tudsz, az egyre ritkábban – öt perc naponta, és a félév végére az egész anyagon végigértél.',
             'Ten true-or-false statements a day, mixed from all ten modules of the course. What you get wrong comes back the next day, what you know comes back less and less often – five minutes a day, and by the end of the semester you have covered the whole course.'),
    'st_streak': ('napos sorozat', 'day streak'),
    'st_seen': ('megismert állítás', 'statements seen'),
    'st_acc': ('találati arány', 'hit rate'),
    'st_due': ('ma ismétlendő', 'due today'),
    'pr_h': ('Miből kérdezzen?', 'Which modules?'),
    'pr_p': ('Koppints egy tananyagra a ki- vagy bekapcsolásához. A sáv és a szám azt mutatja, hány állítását tudod már biztosan.',
             'Tap a module to switch it off or on. The bar and the number show how many of its statements you already know for sure.'),
    'pr_all': ('Mind a tíz tananyag', 'All ten modules'),
    'reset': ('Haladás törlése', 'Reset progress'),
    'theme': ('Világos vagy sötét téma', 'Light or dark theme'),
    'lang_aria': ('English version', 'Magyar változat'),
    'note': ('A haladásod csak ezen az eszközön, ebben a böngészőben tárolódik – bejelentkezés nincs, adat nem megy sehova. Az állítások a tananyagok igaz–hamis tesztjeiből valók, ott fejezetenként is gyakorolhatod őket.',
             'Your progress is stored only on this device, in this browser – there is no sign-in and no data leaves it. The statements come from the true-or-false tests of the modules, where you can also practise them chapter by chapter.'),
}
# a böngészőben futó kód szövegei
TX = {
    'open': ('A~tananyag megnyitása', 'Open the~module'),
    'prC': ('biztos', 'known'), 'prW': ('ismétlendő', 'to repeat'), 'mixA': ('A mai kör tananyagai', "The modules of today's round"),
    'dots': ('{i}. kérdés a {n}-ből', 'Question {i} of {n}'),
    'todayK': ('Mai kör', "Today's round"), 'sumK': ('A kör vége', 'End of the round'),
    'startH': ('Tíz állítás, öt perc', 'Ten statements, five minutes'),
    'startP': ('Ma {due} visszatérő és {nw} új állítás vár rád.', 'Today {due} returning and {nw} new statements are waiting for you.'),
    'startPR': ('Ma {n} visszatérő állítás vár rád – kiderül, mi maradt meg belőlük.', 'Today {n} returning statements are waiting for you – time to see what has stuck.'),
    'startP0': ('Ma {n} új állítás vár rád a kiválasztott tananyagok {tot} állításából.', '{n} new statements today, out of {tot} in the selected modules.'),
    'startB': ('Kezdjük', "Let's start"),
    'contH': ('Folytasd, ahol abbahagytad', 'Carry on where you left off'),
    'contP': ('A mai körből {i} állítás megvan a {n}-ből.', '{i} of the {n} statements of today’s round are done.'),
    'contB': ('Folytatás {a} {i}. kérdéstől', 'Continue from question {i}'),
    'pickHint': ('Minden válasz után rövid magyarázatot kapsz.', 'You get a short explanation after every answer.'),
    'weekH': ('Az elmúlt hét', 'The last seven days'),
    'how1': ('Naponta tíz állítás, vegyesen', 'Ten mixed statements a day'),
    'how2': ('Amit elrontasz, másnap visszajön', 'Mistakes come back the next day'),
    'how3': ('Amit tudsz, egyre ritkábban jön', 'Known ones come back less often'),
    'keys': ('Billentyűk: I = igaz · H = hamis · Enter = következő', 'Keys: T = true · F = false · Enter = next'),
    'tagNew': ('Új', 'New'), 'tagRev': ('Ismétlés', 'Repeat'),
    'yes': ('Igaz', 'True'), 'no': ('Hamis', 'False'), 'keyT': ('I', 'T'), 'keyF': ('H', 'F'),
    'vOk': ('Helyes!', 'Correct!'), 'vBad': ('Nem talált.', 'Not quite.'),
    'isTrue': ('Az állítás igaz.', 'The statement is true.'), 'isFalse': ('Az állítás hamis.', 'The statement is false.'),
    'back': ('Holnap újra megkapod ezt az állítást.', 'You will get this statement again tomorrow.'),
    'next': ('Következő', 'Next'), 'toSum': ('Eredmény', 'Result'),
    's10': ('Hibátlan kör!', 'A perfect round!'), 's8': ('Szép munka!', 'Well done!'), 's5': ('Jó úton jársz', 'You are on the right track'), 's0': ('Ezt még ismételni kell', 'This needs more practice'),
    'fStreak': ('napos sorozat', 'day streak'), 'fTom': ('holnap visszajön', 'back tomorrow'), 'fSeen': ('megismert a {N} közül', 'seen of {N}'),
    'again': ('Még 10 kérdés', '10 more questions'), 'search': ('Kereső és fogalomtár', 'Search and glossary'), 'searchU': ('/kereso', '/kereso/en'),
    'missH': ('Amit most elrontottál ({n})', 'What you got wrong this time ({n})'),
    'noMiss': ('Egyet sem rontottál el – holnap tíz újabb állítás vár.', 'You got none wrong – ten more statements are waiting tomorrow.'),
    'reset': ('Haladás törlése', 'Reset progress'), 'resetSure': ('Biztos? Koppints újra', 'Sure? Tap again'),
}


def read(*p):
    return open(os.path.join(*p), encoding='utf-8').read()


def nb(s):
    return s.replace('~', '\u00a0')


def plain(h):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).strip()


def clean(h):
    return re.sub(r'\s+', ' ', h).strip()


def build_data():
    """→ (magyar adat, angol adat); az állítások azonosítója a két nyelven közös"""
    hu = {'apps': {}, 'order': [a[0] for a in APPS], 'q': []}
    en = {'apps': {}, 'order': [a[0] for a in APPS], 'q': []}
    seen = set()
    for key, num, col, nhu, nen, shu, sen, uhu, uen in APPS:
        hu['apps'][key] = {'n': num, 'c': col, 'name': nhu, 'sh': shu, 'u': uhu}
        en['apps'][key] = {'n': num, 'c': col, 'name': nen, 'sh': sen, 'u': uen}
        a = json.loads(read(ksrc, 'adat', f'{key}.hu.json')).get('tf') or []
        b = json.loads(read(ksrc, 'adat', f'{key}.en.json')).get('tf') or []
        assert a and len(a) == len(b), f'{key}: a magyar és az angol igaz–hamis lista nem egyforma hosszú ({len(a)} / {len(b)})'
        for x, y in zip(a, b):
            assert x['a'] in (0, 1) and x['a'] == y['a'], f'{key}: eltérő helyes válasz – {plain(x["s"])[:60]}'
            assert plain(x['s']) and plain(x['e']) and plain(y['s']) and plain(y['e']), f'{key}: üres állítás vagy magyarázat'
            qid = key[:3] + hashlib.sha1(plain(x['s']).lower().encode('utf-8')).hexdigest()[:7]
            assert qid not in seen, f'{key}: kétszer szereplő állítás – {plain(x["s"])[:60]}'
            seen.add(qid)
            hu['q'].append([qid, key, clean(x['s']), x['a'], clean(x['e'])])
            en['q'].append([qid, key, clean(y['s']), y['a'], clean(y['e'])])
    return hu, en


def page(li, data, ver):
    lang = ('hu', 'en-GB')[li]
    tpl = read(here, 'page.tpl.html')
    css_site = read(here, '..', 'style.css')
    fonts = '\n'.join(l for l in css_site.splitlines() if l.startswith('@font-face')).replace('url(fonts/', 'url(/fonts/')
    m = re.search(r':root\{.*?(?=\n\*\{box-sizing)', css_site, re.S)
    assert m, 'a nyitóoldal style.css-ében nem található a :root blokk'
    css = fonts + '\n' + m.group(0) + '\n' + read(here, 'napi10.css')
    guard = read(ksrc, 'fmt', 'guard.orig.js')
    for name, val in (('BLOCK', "main p, main h2, main h3, .nlead, footer p, footer li"),
                      ('HYPH', "main p, .nlead, footer p"),
                      ('NOHY', "sub, sup, code, button, label, output, td, th, .nw, h1, h2, h3, h4, h5, .kick, .kick2, .mono, .stc, .q-go, .nbtn, .nst, .pr, .q-v, .q-top, .sum-f")):
        guard, n = re.subn(r"const %s = '[^']*';" % name, "const %s = '%s';" % (name, val), guard, count=1)
        assert n == 1, name
    js = '\n'.join([
        "const EN = (document.documentElement.lang || '').toLowerCase().startsWith('en');",
        "const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => Array.from(r.querySelectorAll(s));",
        'const TX = ' + json.dumps({k: nb(v[li]) for k, v in TX.items()}, ensure_ascii=False) + ';',
        guard,
        read(ksrc, 'fmt', 'rag3.js'),
        read(here, 'start.js'),
        read(here, 'napi10.js'),
    ])
    rep = {k: nb(v[li]) for k, v in T.items()}
    rep.update({
        'LANG': lang,
        'CSS': css,
        'JS': js.replace('</script>', '<\\/script>'),
        'FMTJUST': read(ksrc, 'fmt', 'fmtjust.js'),
        'KEEPPOS': read(here, '..', 'keep-pos.js').strip(),
        'DATA': f'/napi10/adat-{("hu", "en")[li]}.js?v={ver}',
        'OTHER': ('/napi10/en', '/napi10')[li],
        'HOME': ('/', '/en')[li],
        'OGIMG': ('napi10.jpg', 'napi10-en.jpg')[li],
        'LANGSW': ('<b>HU</b><span>EN</span>', '<span>HU</span><b>EN</b>')[li],
        # a magyar oldal angolra irányít, ha legutóbb az angolt választották (a nyitóoldallal egyezően; ?hu kikerüli)
        'LANGREDIR': ("<script>/*nyelv*/try{if(localStorage.getItem('alap-lang')==='en'&&!/[?&]hu\\b/.test(location.search))location.replace('/napi10/en'+location.search+location.hash)}catch(e){}</script>", '')[li],
        'OTHERLANG': ('en', 'hu')[li],
        'HYPHLANG': ('"hu": "FORCEHYPHENOPOLY"', '"en-gb": "FORCEHYPHENOPOLY"')[li],
        'ALT_HU': B + '/napi10', 'ALT_EN': B + '/napi10/en',
    })

    def sub(mo):
        k = mo.group(1)
        if k not in rep: raise SystemExit('hiányzó sablonkulcs: ' + k)
        return rep[k]
    return re.sub(r'\{\{(\w+)\}\}', sub, tpl)


def main():
    assert all(len(v) == 2 for v in list(T.values()) + list(TX.values()))
    used = set(re.findall(r'\bTX\.(\w+)', read(here, 'napi10.js')))
    assert used <= set(TX), 'hiányzó szöveg a TX táblában: ' + ', '.join(sorted(used - set(TX)))
    datas = build_data()
    # a nyitóoldal haladástérképe (_src/app.js, N10T) tananyagonként ugyanennyi állítással számol
    mt = re.search(r'const N10T = \{([^}]*)\}', read(here, '..', 'app.js'))
    if mt:
        n10t = {k: int(v) for k, v in re.findall(r'(\w+):\s*(\d+)', mt.group(1))}
        real = {k: sum(1 for q in datas[0]['q'] if q[1] == k) for k in datas[0]['order']}
        if n10t != real: raise SystemExit('az _src/app.js N10T táblája eltér az állítások számától – írd át erre: ' + json.dumps(real))
    for li, lang in enumerate(('hu', 'en')):
        data = datas[li]
        js = 'window.NAPI10=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';'
        ver = hashlib.sha1(js.encode('utf-8')).hexdigest()[:8]
        open(os.path.join(out_dir, f'adat-{lang}.js'), 'w', encoding='utf-8').write(js)
        html = page(li, data, ver)
        open(os.path.join(out_dir, ('index.html', 'en.html')[li]), 'w', encoding='utf-8').write(html)
        per = {k: sum(1 for q in data['q'] if q[1] == k) for k in data['order']}
        print(lang, 'állítás', len(data['q']), '| igaz', sum(q[3] for q in data['q']), '|', ' '.join(f'{k}:{v}' for k, v in per.items()), '| adat', len(js) // 1024, 'KB | oldal', len(html) // 1024, 'KB')


if __name__ == '__main__':
    main()
