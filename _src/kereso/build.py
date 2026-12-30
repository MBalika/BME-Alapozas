#!/usr/bin/env python3
"""Kereső és fogalomtár – építő.

  python3 _src/kereso/build.py            → kereso/index.html, kereso/en.html, kereso/adat-hu.js, kereso/adat-en.js

Bemenet: _src/kereso/adat/<app>.<hu|en>.json  (a scrape.mjs kimenete: az állomás-appok fogalomtára, fejezetei, videói),
         page.tpl.html, kereso.css, kereso.js, fmt/*.js, a nyitóoldal ../style.css (betűk, színek) és ../keep-pos.js.
Ha egy app tartalma változik:  node _src/kereso/scrape.mjs <a repók szülőmappája> [app]  →  python3 _src/kereso/build.py
Minden szöveg két nyelven a T táblában áll (magyar, angol); a „~” nem törő szóköz.
"""
import json, os, re, hashlib, sys, unicodedata

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, '..', '..'))
out_dir = os.path.join(root, 'kereso')
os.makedirs(out_dir, exist_ok=True)
B = 'https://bme-alapozas.vercel.app'

# kulcs, állomás, színsorszám (--c1…--c9), magyar név, angol név, rövid magyar, rövid angol, magyar cím, angol cím
APPS = [
    ('talaj', '2', 2, 'Talajfelderítés', 'Ground investigation', 'Talajfelderítés', 'Ground investigation', 'https://talajfelderites.vercel.app/', 'https://talajfelderites.vercel.app/en'),
    ('tervezes', '3', 3, 'Síkalapok tervezése', 'Design of shallow foundations', 'Síkalapok tervezése', 'Design', 'https://sikalapoktervezese.vercel.app/', 'https://sikalapoktervezese.vercel.app/en'),
    ('teherbiras', '3b', 3, 'Síkalapok teherbírásszámítása', 'Bearing resistance of shallow foundations', 'Teherbírásszámítás', 'Bearing resistance', 'https://sikalapok-teherbirasszamitasa.vercel.app/', 'https://sikalapok-teherbirasszamitasa.vercel.app/en'),
    ('allekonysag', '4', 4, 'Síkalapok állékonyságvizsgálata', 'Stability of shallow foundations', 'Állékonyságvizsgálat', 'Stability', 'https://sikalapokallekonysagvizsgalata.vercel.app/', 'https://sikalapokallekonysagvizsgalata.vercel.app/en'),
    ('sullyedes', '5', 5, 'Síkalapok süllyedésszámítása', 'Settlement of shallow foundations', 'Süllyedésszámítás', 'Settlement', 'https://sikalapok-sullyedesszamitasa.vercel.app/', 'https://sikalapok-sullyedesszamitasa.vercel.app/en'),
    ('vedekezes', '5b', 5, 'Védekezés a káros süllyedések ellen', 'Protection against harmful settlement', 'Védekezés a süllyedések ellen', 'Protection against settlement', 'https://vedekezesakarossullyedesekellen.vercel.app/', 'https://vedekezesakarossullyedesekellen.vercel.app/en'),
    ('kedvezotlen', '6', 6, 'Alapozás kedvezőtlen altalajon', 'Foundations on unfavourable ground', 'Kedvezőtlen altalaj', 'Unfavourable ground', 'https://kedvezotlen-altalaj.vercel.app/', 'https://kedvezotlen-altalaj.vercel.app/en'),
    ('hatasok', '7', 7, 'Síkalapokat érő hatások', 'External effects on shallow foundations', 'Síkalapokat érő hatások', 'External effects', 'https://sikalapokaterohatasok.vercel.app/', 'https://sikalapokaterohatasok.vercel.app/en'),
    ('mely', '8', 8, 'Mélyalapozások', 'Deep foundations', 'Mélyalapozások', 'Deep foundations', 'https://melyalapozasok.vercel.app/', 'https://melyalapozasok.vercel.app/en'),
    ('munkater', '9', 9, 'Munkatérhatárolások', 'Excavation support', 'Munkatérhatárolások', 'Excavation support', 'https://munkaterhatarolasok.vercel.app/', 'https://munkaterhatarolasok.vercel.app/en'),
]
# az egész félévet átfogó oldalak (a keresőben „Tananyagok” találatként jelennek meg)
EXTRA = [
    ('1', 1, 'Alapozás – nyitóoldal', 'Foundation Engineering – home page', 'Bevezetés, a tárgy felépítése kilenc állomásban és minden tananyag egy helyen.', 'Introduction, the course structure in nine stations and every module in one place.', B + '/', B + '/en'),
    ('1–9', 1, 'Egy telek, egy félév', 'One site, one semester', 'Esettanulmány: egy kitalált telek a kilenc állomáson át, lépésről lépésre épülő 3D-makettel.', 'Case study: one fictional site through the nine stations, with a 3D model that grows step by step.', B + '/telek', B + '/telek/en'),
    ('3–9', 4, 'Geotechnikai helyszínelők', 'Geotechnical CSI', 'Kárügyek nyomozása: mi okozta a repedést, a süllyedést vagy a dőlést?', 'Investigating damage cases: what caused the cracks, the settlement or the tilt?', B + '/helyszinelok', B + '/helyszinelok/en'),
    ('1–9', 3, 'Tippelj, aztán számolj', 'Guess, then calculate', 'Becslős kérdések minden előadáshoz: előbb tippelsz, aztán megnézed a számítást.', 'Estimation questions for every lecture: guess first, then check the calculation.', B + '/tippelj', B + '/tippelj/en'),
    ('2–9', 9, 'Mi ez? – képfelismerő kvíz', 'What is this? – picture quiz', 'Közel kilencven kép az egész tananyagból: a kép mozaik alól tárul fel, és minél előbb felismered, annál több pontot kapsz.', 'Nearly ninety images from the whole course: the image is revealed from under a mosaic, and the sooner you recognise it, the more points you get.', B + '/miez', B + '/miez/en'),
    ('1–9', 3, 'Vizsgakérdések válaszokkal', 'Exam questions with answers', 'A kérdésbank mind a 125 kérdése fejezetenként: a lényeg egy-két mondatban, a válasz pontjai, és ugrás a tananyag megfelelő részére; tételhúzással.', 'All 125 questions of the question bank chapter by chapter: the essence in a sentence or two, the points of the answer and a jump to the right part of the modules; with a question draw. (For now in Hungarian.)', B + '/kerdesek', B + '/kerdesek'),
    ('1–9', 8, 'Ne keverd össze! – fogalompárok', 'Don’t mix them up! – concept pairs', 'Huszonnégy könnyen összekeverhető fogalompár egymás mellett: mozgó ábrák, a különbség egy mondatban és gyorspróba.', 'Twenty-four easily confused pairs of concepts side by side: animated figures, the difference in one sentence and a quick test.', B + '/parok', B + '/parok/en'),
    ('1–9', 5, 'Napi 10 kérdés', 'Daily 10 questions', 'Naponta tíz igaz–hamis állítás mind a tíz tananyagból; amit elrontasz, másnap visszajön.', 'Ten true-or-false statements a day from all ten modules; what you get wrong comes back the next day.', B + '/napi10', B + '/napi10/en'),
    ('1–9', 9, 'Alapozás AR labor', 'Foundation Engineering AR lab', '3D-modellek kiterjesztett valóságban: a telefonoddal az asztalra teheted őket.', '3D models in augmented reality: place them on your desk with your phone.', B + '/ar-labor', B + '/ar-labor/en'),
]
# horgonyok, amelyeket az app érkezéskor nem tud megnyitni – a legközelebbi, megnyitható szakaszra mutatnak
ANCHOR_FIX = {
    # a Talajfelderítés csak a fejezeteit és a felsorolt alfejezeteit nyitja meg érkezéskor (CHAPTER_SUBSECTIONS)
    'talaj': {'kozvetlen-furasok': 'kozvetlen', 'kozvetlen-godrok': 'kozvetlen', 'kozvetett-geofiz': 'kozvetett', 'kozvetett-szondazasok': 'kozvetett'},
    # az Állékonyság mintapélda-panelének azonosítója futás közben keletkezik
    'allekonysag': {'mp-1': 'mintapeldak'},
}

T = {
    'title': ('Kereső és fogalomtár – Alapozás', 'Search and glossary – Foundation Engineering'),
    'desc': ('Az Alapozás tárgy összes tananyaga egy helyről kereshető: fogalmak, fejezetek és animációs videók, közvetlen ugrással a tananyag megfelelő helyére.', 'Search every Foundation Engineering module from one place: terms, chapters and animated videos, with a direct jump to the right spot in the module.'),
    'name': ('Kereső és fogalomtár', 'Search and glossary'),
    'course': ('Alapozás', 'Foundation Engineering'),
    'home': ('Nyitóoldal', 'Home page'),
    'home_aria': ('Alapozás – nyitóoldal', 'Foundation Engineering – home page'),
    'skip': ('Ugrás a kereséshez', 'Skip to search'),
    'kick': ('BME Alapozás · minden tananyag egy helyről', 'BME Foundation Engineering · every module from one place'),
    'lead': ('Írd be, mit keresel – fogalmat, fejezetet vagy videót –, és a találatról egyetlen kattintással a tananyag megfelelő helyére jutsz.', 'Type what you are looking for – a term, a chapter or a video – and one click on a result takes you to the right spot in the module.'),
    'ph': ('Mit keresel? Pl. határmélység, résfal, CPT', 'What are you looking for? E.g. influence depth, diaphragm wall, CPT'),
    'q_aria': ('Keresés az összes tananyagban', 'Search all modules'),
    'clear': ('A keresőmező törlése', 'Clear the search box'),
    'try': ('Próbáld ki:', 'Try:'),
    'st_f': ('fogalom', 'terms'), 'st_s': ('fejezet és alfejezet', 'chapters and sections'), 'st_v': ('animációs videó', 'animated videos'), 'st_a': ('tananyag', 'modules'),
    'theme': ('Világos vagy sötét téma', 'Light or dark theme'),
    'lang_aria': ('English version', 'Magyar változat'),
    'filters': ('Szűrők', 'Filters'),
    'note': ('A találatok a tananyagok mostani állapotát tükrözik; a hivatkozások a tananyag megfelelő fejezetére ugranak.', 'The results reflect the current state of the modules; the links jump to the relevant chapter of the module.'),
}
# a böngészőben futó kód szövegei
TX = {
    'all': ('Minden találat', 'All results'), 'f': ('Fogalmak', 'Terms'), 's': ('Fejezetek', 'Chapters'), 'v': ('Videók', 'Videos'),
    'fAll': ('Fogalomtár', 'Glossary'), 'sAll': ('Tartalomjegyzék', 'Contents'), 'vAll': ('Videók', 'Videos'),
    'every': ('Mind', 'All'), 'stations': ('Tananyag szerint', 'By module'),
    'open': ('Megnyitás a~tananyagban', 'Open in the~module'), 'openApp': ('A~tananyag megnyitása', 'Open the~module'),
    'cF': ('{n} / {N} fogalom', '{n} / {N} terms'), 'cS': ('{n} / {N} fejezet és alfejezet', '{n} / {N} chapters and sections'), 'cV': ('{n} / {N} animációs videó', '{n} / {N} animated videos'),
    'cAll': ('{n} találat', '{n} results'), 'cAll1': ('1 találat', '1 result'),
    'hF': ('Fogalmak', 'Terms'), 'hS': ('Fejezetek és alfejezetek', 'Chapters and sections'), 'hV': ('Animációs videók', 'Animated videos'), 'hP': ('Tananyagok', 'Modules'),
    'more': ('Mind {a} {n} találat', 'All {n} results'),
    'none': ('Erre nincs találat', 'No results for this'),
    'noneTip': ('Próbáld rövidebben vagy más szóval – az ékezetek és a kis- és nagybetűk nem számítanak.', 'Try a shorter or a different word – accents and capital letters do not matter.'),
    'near': ('Pontos találat nincs – a hasonlók:', 'No exact match – similar results:'),
    'also': ('Több tananyagban is szerepel – válassz:', 'Appears in several modules – choose:'),
    'abc': ('Ugrás betűre', 'Jump to letter'),
    'phShort': ('Mit keresel?', 'What are you looking for?'),
    'chapter': ('fejezet', 'chapter'),
    'video': ('Animáció', 'Animation'),
    'loadMore': ('További fogalmak', 'More terms'),
    'sugg': ('határmélység|résfal|CPT|talajtörés|fagyhatár|roskadás|talajhorgony|konszolidáció', 'influence depth|diaphragm wall|CPT|bearing failure|frost depth|collapse|ground anchor|consolidation'),
}


def read(*p):
    return open(os.path.join(*p), encoding='utf-8').read()


def plain(h):
    return re.sub(r'<[^>]+>', '', h)


def norm(t):
    t = plain(t).lower()
    t = re.sub(r'\s*\([^)]*\)\s*$', '', t)          # a záró zárójeles rész (jelölés, szinonima) nem számít
    t = re.sub(r'[\u2010-\u2015\-]', ' ', t)
    t = re.sub(r'[^\w ]', '', t)
    return re.sub(r'\s+', ' ', t).strip()


def fix(app, a):
    return ANCHOR_FIX.get(app, {}).get(a, a)


def build_data(li):
    """li: 0 = magyar, 1 = angol"""
    lang = ('hu', 'en')[li]
    apps = {}
    for key, num, col, hu, en, shu, sen, uhu, uen in APPS:
        apps[key] = {'n': num, 'c': col, 'name': (hu, en)[li], 'sh': (shu, sen)[li], 'u': (uhu, uen)[li]}
    gl, order = {}, []
    secs, vids = [], []
    for key, *_ in APPS:
        d = json.loads(read(here, 'adat', f'{key}.{lang}.json'))
        ids = {s['id'] for s in d['secs']}
        for g in d['gloss']:
            k = norm(g['t'])
            if k not in gl:
                gl[k] = [g['t'], []]; order.append(k)
            gl[k][1].append([key, fix(key, g['a']), g['d'], g['tp']])
        rows = d['secs']
        if any(s.get('pane') for s in rows):
            # füles app: a fejezetek (fülek) a lista elején állnak – mindegyik alá a saját alfejezetei kerülnek
            tops = [s for s in rows if s.get('pane')]
            rows = [x for t in tops for x in [t] + [s for s in d['secs'] if not s.get('pane') and s.get('chid') == t['id']]]
            rows += [s for s in d['secs'] if s not in rows]
        for s in rows:
            secs.append([s['t'], s['k'], key, fix(key, s['id']), s['ch'], 1 if s.get('pane') else s['lvl']])
        for v in d['vids']:
            vids.append([v['t'], v['s'], v['dur'], key, fix(key, v['a'])])
    pages = [[(hu, en)[li], (dhu, den)[li], (uhu, uen)[li], num, col] for num, col, hu, en, dhu, den, uhu, uen in EXTRA]
    return {'apps': apps, 'order': [a[0] for a in APPS], 'f': [gl[k] for k in order], 's': secs, 'v': vids, 'p': pages}


def nb(s):
    return s.replace('~', '\u00a0')


def page(li, data, ver):
    lang = ('hu', 'en-GB')[li]
    tpl = read(here, 'page.tpl.html')
    css_site = read(here, '..', 'style.css')
    fonts = '\n'.join(l for l in css_site.splitlines() if l.startswith('@font-face')).replace('url(fonts/', 'url(/fonts/')
    m = re.search(r':root\{.*?(?=\n\*\{box-sizing)', css_site, re.S)
    assert m, 'a nyitóoldal style.css-ében nem található a :root blokk'
    css = fonts + '\n' + m.group(0) + '\n' + read(here, 'kereso.css')
    guard = read(here, 'fmt', 'guard.orig.js')
    for name, val in (('BLOCK', "main p, main li, main h2, main h3, main dd, main .gc-d, main .srow-t b, main .srow-t small, main .vr-s, main .stat span, .klead, footer p, footer li"),
                      ('HYPH', "main p, main .gc-d, main .vr-s, .klead, footer p"),
                      ('NOHY', "sub, sup, code, button, label, output, td, th, .nw, h1, h2, h3, h4, h5, .chip, .kick, .mono, .stc, .gc-go, .srow-t, .toc")):
        guard, n = re.subn(r"const %s = '[^']*';" % name, "const %s = '%s';" % (name, val), guard, count=1)
        assert n == 1, name
    js = '\n'.join([
        "const EN = (document.documentElement.lang || '').toLowerCase().startsWith('en');",
        "const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => Array.from(r.querySelectorAll(s));",
        'const TX = ' + json.dumps({k: nb(v[li]) for k, v in TX.items()}, ensure_ascii=False) + ';',
        read(here, 'kereso.js'),
        guard,
        read(here, 'fmt', 'rag3.js'),
        read(here, 'fmt', 'start.js'),
    ])
    rep = {k: nb(v[li]) for k, v in T.items()}
    counts = {'n_f': len(data['f']), 'n_s': len(data['s']), 'n_v': len(data['v']), 'n_a': len(APPS)}
    rep.update({k: str(v) for k, v in counts.items()})
    rep.update({
        'LANG': lang,
        'CSS': css,
        'JS': js.replace('</script>', '<\\/script>'),
        'FMTJUST': read(here, 'fmt', 'fmtjust.js'),
        'KEEPPOS': read(here, '..', 'keep-pos.js').strip(),
        'DATA': f'/kereso/adat-{("hu", "en")[li]}.js?v={ver}',
        'SELF': ('/kereso', '/kereso/en')[li], 'OTHER': ('/kereso/en', '/kereso')[li],
        'HOME': ('/', '/en')[li],
        'LANGSW': ('<b>HU</b><span>EN</span>', '<span>HU</span><b>EN</b>')[li],
        # a magyar oldal angolra irányít, ha legutóbb az angolt választották (a nyitóoldallal egyezően; ?hu kikerüli)
        'LANGREDIR': ("<script>/*nyelv*/try{if(localStorage.getItem('alap-lang')==='en'&&!/[?&]hu\\b/.test(location.search))location.replace('/kereso/en'+location.search+location.hash)}catch(e){}</script>", '')[li],
        'OTHERLANG': ('en', 'hu')[li],
        'HYPHLANG': ('"hu": "FORCEHYPHENOPOLY"', '"en-gb": "FORCEHYPHENOPOLY"')[li],
        'ALT_HU': B + '/kereso', 'ALT_EN': B + '/kereso/en',
    })
    def sub(mo):
        k = mo.group(1)
        if k not in rep: raise SystemExit('hiányzó sablonkulcs: ' + k)
        return rep[k]
    html = re.sub(r'\{\{(\w+)\}\}', sub, tpl)
    return html


def main():
    assert set(T) and all(len(v) == 2 for v in list(T.values()) + list(TX.values()))
    for li, lang in enumerate(('hu', 'en')):
        data = build_data(li)
        js = 'window.KERESO=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';'
        ver = hashlib.sha1(js.encode('utf-8')).hexdigest()[:8]
        open(os.path.join(out_dir, f'adat-{lang}.js'), 'w', encoding='utf-8').write(js)
        html = page(li, data, ver)
        open(os.path.join(out_dir, ('index.html', 'en.html')[li]), 'w', encoding='utf-8').write(html)
        print(lang, 'fogalom', len(data['f']), 'szakasz', len(data['s']), 'videó', len(data['v']), '| adat', len(js) // 1024, 'KB | oldal', len(html) // 1024, 'KB')


if __name__ == '__main__':
    main()
