#!/usr/bin/env python3
"""„Mi ez?” – képfelismerő kvíz – építő.

  python3 _src/miez/build.py      → miez/index.html, miez/en.html, miez/img/k<…>.webp

Bemenet:
  miez.py                            a képek válogatása (kép, témakör, forrás, rövid név)
  ../kereso/adat/<app>.<nyelv>.json  a magyarázat (a videó alcíme vagy a fogalom meghatározása) és az ugrás helye
  a testvér-repók képei (a szülőmappában: talajfelderites, munkaterhatarolasok, melyalapozasok) – csak akkor kellenek,
  ha egy kép még nincs a miez/img mappában (a kész képek a repóban vannak)
  page.tpl.html, miez.css, miez.js, start.js, ../parok/parok.css eleje (alap, fejléc, hős), a kereső formázó részletei, ../style.css
A képek egységesen 16 : 10 arányúak: az álló kép mögé a saját, elmosott, sötétített mása kerül.
"""
import hashlib, importlib.util, json, os, re

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, '..', '..'))
up = os.path.normpath(os.path.join(root, '..'))
out_dir = os.path.join(root, 'miez'); img_dir = os.path.join(out_dir, 'img')
os.makedirs(img_dir, exist_ok=True)
B = 'https://bme-alapozas.vercel.app'
ksrc = os.path.join(here, '..', 'kereso')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


KB = _load('kereso_build', os.path.join(ksrc, 'build.py'))
APPS, ANCHOR_FIX = {a[0]: a for a in KB.APPS}, KB.ANCHOR_FIX
MZ = _load('miez_adat', os.path.join(here, 'miez.py'))

T = {
    'title': ('Mi ez? – képfelismerő kvíz – Alapozás', 'What is this? – picture quiz – Foundation Engineering'),
    'desc': ('Felismered a fúrógépet, a szondát, a réselőgépet, a dúcolatot? Képfelismerő kvíz az Alapozás tárgy egész tananyagából: a kép mozaik alól tárul fel, és minél előbb tudod, annál több pontot kapsz.',
             'Can you recognise the drilling rig, the probe, the shoring? A picture quiz for Foundation Engineering: the image is revealed from under a mosaic, and the sooner you know it, the more points you get.'),
    'name': ('Mi ez?', 'What is this?'),
    'course': ('Alapozás', 'Foundation Engineering'),
    'home': ('Nyitóoldal', 'Home page'),
    'home_aria': ('Alapozás – nyitóoldal', 'Foundation Engineering – home page'),
    'skip': ('Ugrás a játékhoz', 'Skip to the game'),
    'kick': ('BME Alapozás · képfelismerő kvíz', 'Foundation Engineering · picture quiz'),
    'h1': ('Mi <em>ez?</em>', 'What <em>is this?</em>'),
    'lead': ('Felismered a fúrógépet, a szondát, a dúcolatot? A kép mozaik alól, lassan tárul fel: minél előbb rávágod a jó választ, annál több pontot kapsz. Minden kép után ott a magyarázat, és egy ugrással a tananyagban vagy.',
             'Can you recognise the drilling rig, the probe, the shoring? The image is slowly revealed from under a mosaic: the sooner you pick the right answer, the more points you get. Each image is followed by an explanation, and one jump takes you to the module.'),
    'st_l': ('legjobb eredményed', 'your best score'),
    'mix': ('Vegyes kör indítása', 'Start a mixed round'),
    'theme': ('Világos vagy sötét téma', 'Light or dark theme'),
    'lang_aria': ('English version', 'Magyar változat'),
    'note': ('A képek a tananyagok animációs videóiból és fényképeiből valók. Az eredményedet csak ez a böngésző tárolja, belépés nélkül.',
             'The images come from the animated videos and photographs of the modules. Your score is stored only in this browser, with no sign-in.'),
}
TX = {
    'all': ('Minden témakör', 'All topics'),
    'sTitle': ('Válassz témakört!', 'Choose a topic!'),
    'sLead': ('Válaszd ki a témakört és a kör hosszát. Minden képnél négy válasz közül választasz – koppintással vagy az 1–4 billentyűvel.', 'Choose the topic and the length of the round. For each image you choose from four answers – by tapping or with the 1–4 keys.'),
    'len': ('Hány kép legyen?', 'How many images?'),
    'img': ('kép', 'images'),
    'h1': ('A kép kilenc másodperc alatt tárul fel', 'The image is revealed in nine seconds'),
    'h2': ('Minél előbb jó a válasz, annál több a pont', 'The sooner you are right, the more points'),
    'h3': ('A végén megnézheted, amit elrontottál', 'At the end you can review your misses'),
    'go': ('Indítás', 'Start'),
    'pts': ('pont', 'pts'),
    'q': ('Mi látható a képen?', 'What does the picture show?'),
    'more': ('Megnézem a tananyagban', 'See it in the module'),
    'next': ('Következő kép', 'Next image'),
    'result': ('Eredmény', 'Result'),
    'endLine': ('{n} képből {k} képet ismertél fel.', 'You recognised {k} of the {n} images.'),
    'record': ('Ez az eddigi legjobb eredményed!', 'This is your best score so far!'),
    'missed': ('Ezeket érdemes megnézni', 'These are worth a look'),
    'again': ('Új kör', 'New round'),
    'other': ('Másik témakör', 'Another topic'),
}
RANKS = (('Gyakornok', 'Terepi technikus', 'Geotechnikus', 'Vezető tervező'), ('Trainee', 'Field technician', 'Geotechnical engineer', 'Lead designer'))


def read(*p):
    return open(os.path.join(*p), encoding='utf-8').read()


def nb(s):
    return s.replace('~', '\u00a0')


def clean(h):
    return re.sub(r'\s+', ' ', re.sub(r'<(?!/?(?:sub|sup|i|em|b)\b)[^>]+>', '', h)).strip()


def image(src):
    """→ a kész kép fájlneve; 16 : 10, 960 × 600 WebP"""
    name = 'k' + hashlib.sha1(src.encode()).hexdigest()[:7] + '.webp'; dst = os.path.join(img_dir, name)
    if not os.path.exists(dst):
        from PIL import Image, ImageFilter, ImageEnhance
        im = Image.open(os.path.join(up, src)).convert('RGB'); W, H = 960, 600
        k = max(W / im.width, H / im.height); bg = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
        if im.width / im.height < 1.45:
            bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(26))).enhance(.55)
            k = min(W / im.width, H / im.height); fg = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
            bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
        bg.save(dst, 'WEBP', quality=74, method=6)
    return name


def collect(li):
    lang = ('hu', 'en')[li]; data = {}; items = []
    for iid, cat, ihu, ien, src, nhu, nen in MZ.ITEMS:
        kind, app, n = src[0], src[1], src[li + 2] if len(src) > 3 else src[2]
        if app not in data: data[app] = json.loads(read(ksrc, 'adat', '%s.%s.json' % (app, lang)))
        e = data[app]['vids' if kind == 'v' else 'gloss'][n]; a = APPS[app]
        if ien and not os.path.exists(os.path.join(up, ien)) and not os.path.exists(os.path.join(img_dir, 'k' + hashlib.sha1(ien.encode()).hexdigest()[:7] + '.webp')): ien = None
        anc = ANCHOR_FIX.get(app, {}).get(e['a'], e['a'])
        items.append({'c': cat, 'n': (nhu, nen)[li], 'd': clean(e['s'] if kind == 'v' else e['d']), 'l': a[7 + li] + ('#' + anc if anc else ''), 'f': image(ien if (li and ien) else ihu)})
    for c in MZ.CATS:
        assert len({x['n'] for x in items if x['c'] == c[0]}) >= 4, c[0]
    return {'base': '/miez/img/', 'cats': [[c[0], c[1], c[2 + li]] for c in MZ.CATS], 'items': items}


def page(li, data):
    lang = ('hu', 'en-GB')[li]
    tpl = read(here, 'page.tpl.html')
    css_site = read(here, '..', 'style.css')
    fonts = '\n'.join(l for l in css_site.splitlines() if l.startswith('@font-face')).replace('url(fonts/', 'url(/fonts/')
    m = re.search(r':root\{.*?(?=\n\*\{box-sizing)', css_site, re.S)
    assert m
    pcss = read(here, '..', 'parok', 'parok.css'); cut = pcss.index('/* ===== állomásszűrő')
    css = fonts + '\n' + m.group(0) + '\n' + pcss[:cut] + read(here, 'miez.css')
    guard = read(ksrc, 'fmt', 'guard.orig.js')
    for name, val in (('BLOCK', "main p, .plead, footer p, footer li"),
                      ('HYPH', "main p, .plead, footer p"),
                      ('NOHY', "sub, sup, code, button, label, output, td, th, .nw, h1, h2, h3, h4, h5, .kick, .mono, small, .mtop, .mhow span, .mrank, .pl, .pgo, .mact a, .mmiss span, .mfb b")):
        guard, n = re.subn(r"const %s = '[^']*';" % name, "const %s = '%s';" % (name, val), guard, count=1)
        assert n == 1, name
    tx = {k: nb(v[li]) for k, v in TX.items()}; tx['ranks'] = list(RANKS[li])
    js = '\n'.join([
        "const EN = (document.documentElement.lang || '').toLowerCase().startsWith('en');",
        "const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => Array.from(r.querySelectorAll(s));",
        'const TX = ' + json.dumps(tx, ensure_ascii=False) + ';',
        guard, read(ksrc, 'fmt', 'rag3.js'), read(here, 'start.js'), read(here, 'miez.js'),
    ])
    rep = {k: nb(v[li]) for k, v in T.items()}
    rep.update({
        'LANG': lang, 'CSS': css, 'JS': js.replace('</script>', '<\\/script>'),
        'DATA': json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'),
        'FMTJUST': read(ksrc, 'fmt', 'fmtjust.js'), 'KEEPPOS': read(here, '..', 'keep-pos.js').strip(),
        'OTHER': ('/miez/en', '/miez')[li], 'HOME': ('/', '/en')[li], 'OGIMG': ('miez.jpg', 'miez-en.jpg')[li],
        'LANGSW': ('<b>HU</b><span>EN</span>', '<span>HU</span><b>EN</b>')[li],
        'LANGREDIR': ("<script>/*nyelv*/try{if(localStorage.getItem('alap-lang')==='en'&&!/[?&]hu\\b/.test(location.search))location.replace('/miez/en'+location.search+location.hash)}catch(e){}</script>", '')[li],
        'OTHERLANG': ('en', 'hu')[li], 'HYPHLANG': ('"hu": "FORCEHYPHENOPOLY"', '"en-gb": "FORCEHYPHENOPOLY"')[li],
        'ALT_HU': B + '/miez', 'ALT_EN': B + '/miez/en',
    })

    def sub(mo):
        k = mo.group(1)
        if k not in rep: raise SystemExit('hiányzó sablonkulcs: ' + k)
        return rep[k]
    return re.sub(r'\{\{(\w+)\}\}', sub, tpl)


def main():
    assert all(len(v) == 2 for v in list(T.values()) + list(TX.values()))
    for li, lang in enumerate(('hu', 'en')):
        data = collect(li); html = page(li, data)
        open(os.path.join(out_dir, ('index.html', 'en.html')[li]), 'w', encoding='utf-8').write(html)
        print(lang, 'kép', len(data['items']), '| oldal', len(html) // 1024, 'KB')
    print('képfájl', len(os.listdir(img_dir)), '|', sum(os.path.getsize(os.path.join(img_dir, f)) for f in os.listdir(img_dir)) // 1024, 'KB')


if __name__ == '__main__':
    main()
