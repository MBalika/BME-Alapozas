#!/usr/bin/env python3
"""Egyoldalas összefoglaló lapok – építő.

  python3 _src/lapok/build.py      → lapok/index.html, lapok/en.html, lapok/img/<app>-<hu|en>.webp

Bemenet:
  lapok.py                         a tíz lap válogatása (melyik állítás, képlet, szám, fogalom, ábra kerül a lapra)
  ../kereso/adat/<app>.<nyelv>.json  az appok igaz–hamis állításai („tf”) és fogalomtára („gloss”) – a kereső scrape.mjs-e gyűjti
  img/<app>-<nyelv>.png            a kulcsábrák képe (fig.mjs készíti az appok oldaláról)
  fit.json                         laponként a nyomtatási betűméret-szorzó (fit.mjs méri: a lap pontosan egy A4-es oldalt töltsön ki)
  page.tpl.html, lapok.css, lapok.js, a kereső formázó részletei (../kereso/fmt), a nyitóoldal ../style.css (betűk, színek)
Teljes újraépítés, ha egy app tartalma változott:
  node _src/kereso/scrape.mjs <szülőmappa> <app>  →  (lapok.py sorszámainak átnézése)  →  node _src/lapok/fig.mjs <szülőmappa> <app>
  →  python3 _src/lapok/build.py  →  node _src/lapok/fit.mjs  →  python3 _src/lapok/build.py
Minden szöveg két nyelven a T (sablon) és a TX (böngészőben futó kód) táblában áll; a „~” nem törő szóköz.
"""
import hashlib, importlib.util, io, json, os, re

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, '..', '..'))
out_dir = os.path.join(root, 'lapok')
os.makedirs(os.path.join(out_dir, 'img'), exist_ok=True)
B = 'https://bme-alapozas.vercel.app'
ksrc = os.path.join(here, '..', 'kereso')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


APPS = _load('kereso_build', os.path.join(ksrc, 'build.py')).APPS
LAPOK = _load('lapok_adat', os.path.join(here, 'lapok.py')).LAPOK

T = {
    'title': ('Egyoldalas összefoglaló lapok – Alapozás', 'One-page summary sheets – Foundation Engineering'),
    'desc': ('Az Alapozás tárgy tíz tananyaga egy-egy nyomtatható A4-es lapon: a lényeg, a kulcsábra, a képletek, a fejből tudandó számok, a fogalmak és a gyakori tévedések – zárthelyi és vizsga előtt.',
             'The ten Foundation Engineering modules on one printable A4 sheet each: the essentials, the key figure, the formulas, the numbers to know by heart, the terms and the common mistakes – before the tests and the exam.'),
    'name': ('Összefoglaló lapok', 'Summary sheets'),
    'course': ('Alapozás', 'Foundation Engineering'),
    'home': ('Nyitóoldal', 'Home page'),
    'home_aria': ('Alapozás – nyitóoldal', 'Foundation Engineering – home page'),
    'skip': ('Ugrás a laphoz', 'Skip to the sheet'),
    'kick': ('BME Alapozás · zárthelyi és vizsga előtt', 'Foundation Engineering · before the tests and the exam'),
    'h1': ('Egy tananyag, <em>egy lap</em>', 'One module, <em>one sheet</em>'),
    'lead': ('Mind a tíz tananyaghoz egy nyomtatható A4-es lap: a lényeg, a kulcsábra, a képletek, a fejből tudandó számok, a fogalmak és a gyakori tévedések. Minden a tananyagokból való – a lap nem helyettük van, hanem az utolsó átnézéshez.',
             'One printable A4 sheet for each of the ten modules: the essentials, the key figure, the formulas, the numbers to know by heart, the terms and the common mistakes. Everything comes from the modules – the sheet does not replace them, it is for the final review.'),
    'pick': ('Melyik tananyag?', 'Which module?'),
    'print1': ('Nyomtatás vagy PDF', 'Print or save as PDF'),
    'printAll': ('Mind a tíz lap', 'All ten sheets'),
    'theme': ('Világos vagy sötét téma', 'Light or dark theme'),
    'lang_aria': ('English version', 'Magyar változat'),
    'note': ('Nyomtatáskor egy lap pontosan egy A4-es oldal. A PDF-be mentéshez a nyomtatási ablakban a „Mentés PDF-ként” célt válaszd; a háttérszínek nyomtatását érdemes bekapcsolni.',
             'When printed, one sheet is exactly one A4 page. To save a PDF, choose “Save as PDF” as the destination in the print dialog; it is worth switching on the printing of background colours.'),
    # a lapok blokkcímei és állandó szövegei
    'b_sub': ('Alapozás · egyoldalas összefoglaló', 'Foundation Engineering · one-page summary'),
    'b_leny': ('A lényeg', 'The essentials'),
    'b_fig': ('Kulcsábra', 'Key figure'),
    'b_kep': ('Képletek', 'Formulas'),
    'b_kepszab': ('Képletek és szabályok', 'Formulas and rules'),
    'b_szab': ('Szabályok, összefüggések', 'Rules and relationships'),
    'b_szam': ('Fejből tudandó számok', 'Numbers to know by heart'),
    'b_fog': ('Fogalmak', 'Terms'),
    'b_tev': ('Gyakori tévedések', 'Common mistakes'),
    'b_wrong': ('Tévhit', 'Myth'),
    'b_right': ('Valójában', 'In fact'),
    'b_open': ('A teljes tananyag', 'The full module'),
    'b_qr': ('A tananyag megnyitása', 'Open the module'),
    'b_foot': ('Minden állítás, képlet és szám a tananyagból való · gyakorlás: Napi 10 kérdés', 'Every statement, formula and number comes from the module · practice: Daily 10 questions'),
    'b_station': ('állomás', 'station'),
}
TX = {
    'docTitle': ('{t} – összefoglaló lap', '{t} – summary sheet'),
}


def read(*p):
    return open(os.path.join(*p), encoding='utf-8').read()


def nb(s):
    return s.replace('~', '\u00a0')


def plain(h):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).strip()


def clean(h):
    return re.sub(r'\s+', ' ', h).strip()


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def fml(src):
    """képletjelölés → HTML:  _x, _{…} alsó index;  ^{…} felső index;  « ; » új sor (külön képlet)"""
    def one(s):
        s = esc(s.strip())
        s = re.sub(r'\^\{([^{}]*)\}', r'<sup>\1</sup>', s)
        s = re.sub(r'_\{([^{}]*)\}', r'<sub>\1</sub>', s)
        s = re.sub(r'_([A-Za-z0-9γφαδπξ])', r'<sub>\1</sub>', s)
        return s
    return ''.join('<span class="fx' + (' fx-c' if x.strip().startswith('+') else '') + '">' + one(x) + '</span>' for x in src.split(' ; '))


def val(src):
    """számérték: a « · »-tal elválasztott részek külön-külön nem törnek, közöttük törhet a sor"""
    return '<i class="sep"> · </i>'.join(re.sub(r'^<span class="fx">', '<span class="fx fx-i">', fml(x)) for x in src.split(' · '))


def to_en(src):
    """a magyar képletből az angol: tizedespont, tan / cot"""
    s = re.sub(r'(\d),(\d)', r'\1.\2', src)
    s = s.replace('ctg', 'cot')
    return re.sub(r'(?<![a-zA-Z])tg(?![a-zA-Z])', 'tan', s)


def qr_svg(url):
    try:
        import qrcode
    except ImportError:
        return ''
    q = qrcode.QRCode(border=0, box_size=1, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(url); q.make(fit=True)
    m = q.get_matrix(); n = len(m)
    d = ''.join(f'M{x} {y}h1v1h-1z' for y, row in enumerate(m) for x, v in enumerate(row) if v)
    return f'<svg viewBox="0 0 {n} {n}" shape-rendering="crispEdges" aria-hidden="true"><path d="{d}"/></svg>'


def images():
    """a kulcsábrák PNG-jéből WebP (ha a PNG újabb); visszaadja a méreteket"""
    from PIL import Image
    dims = {}
    for key in LAPOK:
        for lang in ('hu', 'en'):
            src = os.path.join(here, 'img', f'{key}-{lang}.png'); dst = os.path.join(out_dir, 'img', f'{key}-{lang}.webp')
            assert os.path.exists(src), f'hiányzó ábra: {src}  (node _src/lapok/fig.mjs)'
            im = Image.open(src)
            if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
                w = min(im.width, 1500); im2 = im.convert('RGB').resize((w, round(im.height * w / im.width)), Image.LANCZOS)
                im2.save(dst, 'WEBP', quality=88, method=6)
            with Image.open(dst) as o:
                dims[(key, lang)] = o.size
    return dims


def sheets(li, dims, fit):
    lang = ('hu', 'en')[li]
    t = {k: nb(v[li]) for k, v in T.items()}
    out, nav = [], []
    for key, num, col, nhu, nen, shu, sen, uhu, uen in APPS:
        L = LAPOK[key]
        K = json.loads(read(ksrc, 'adat', f'{key}.{lang}.json'))
        tf, gl = K['tf'], K['gloss']
        name, url = (nhu, nen)[li], (uhu, uen)[li]
        for i in L['leny'] + L['szab']:
            assert tf[i]['a'] == 1, f'{key}: a(z) {i}. állítás nem igaz – nem kerülhet a lényeg / szabályok közé'
        for i in L['tev']:
            assert tf[i]['a'] == 0, f'{key}: a(z) {i}. állítás nem hamis – nem kerülhet a tévedések közé'
        if li == 1:
            for hi, ei, pre in L['fog']:
                assert plain(gl[ei]['t']).lower().startswith(pre.lower()), f'{key}: az angol fogalom ({ei}) nem „{pre}…”, hanem „{plain(gl[ei]["t"])}”'
        h = [f'<article class="lap" id="{key}" data-name="{esc(name)}" style="--c:var(--c{col}); --k:{fit.get(lang, {}).get(key, 1)}">']
        short = re.sub(r'^https://', '', url).rstrip('/')
        h.append(f'<header class="lap-h"><i>{num}</i><div class="lap-t"><small>{t["b_sub"]} · {num}. {t["b_station"]}</small><h2>{esc(name)}</h2></div>'
                 f'<a class="lap-qr" href="{url}" target="_blank" rel="noopener" aria-label="{t["b_qr"]}">{qr_svg(url)}<span>{short}</span></a></header>')
        h.append('<div class="lap-g">')
        # 1. a lényeg
        h.append(f'<section class="lb lb-leny"><h3>{t["b_leny"]}</h3><ul>' + ''.join(f'<li>{clean(tf[i]["s"])}</li>' for i in L['leny']) + '</ul></section>')
        # 2. kulcsábra
        w, hh = dims[(key, lang)]; cap = L['fig'][1 + li]
        h.append(f'<figure class="lb lb-fig"><h3>{t["b_fig"]}</h3><img src="/lapok/img/{key}-{lang}.webp" alt="{esc(cap)}" width="{w}" height="{hh}" loading="lazy" decoding="async"><figcaption>{esc(cap)}</figcaption></figure>')
        # 3. képletek és szabályok
        title = t['b_kepszab'] if L['kep'] and L['szab'] else t['b_kep'] if L['kep'] else t['b_szab']
        blk = [f'<section class="lb lb-kep"><h3>{title}</h3>']
        for it in L['kep']:
            src = it[3] if li == 1 and len(it) > 3 else (to_en(it[0]) if li == 1 else it[0])
            lab = fml_text(it[1 + li])
            blk.append(f'<div class="fm"><div class="fm-f">{fml(src)}</div><p>{lab}</p></div>')
        if L['szab']:
            blk.append('<ul>' + ''.join(f'<li>{clean(tf[i]["s"])}</li>' for i in L['szab']) + '</ul>')
        blk.append('</section>'); h.append(''.join(blk))
        # 4. fejből tudandó számok
        blk = [f'<section class="lb lb-szam"><h3>{t["b_szam"]}</h3><div class="nts">']
        for it in L['szam']:
            v = it[3] if li == 1 and len(it) > 3 else (to_en(it[0]) if li == 1 else it[0])
            blk.append(f'<div class="nt"><b>{val(v)}</b><span>{fml_text(it[1 + li])}</span></div>')
        blk.append('</div></section>'); h.append(''.join(blk))
        # 5. fogalmak
        blk = [f'<section class="lb lb-fog"><h3>{t["b_fog"]}</h3><dl>']
        for hi, ei, pre in L['fog']:
            g = gl[(hi, ei)[li]]
            blk.append(f'<div><dt>{clean(g["t"])}</dt><dd>{clean(g["d"])}</dd></div>')
        blk.append('</dl></section>'); h.append(''.join(blk))
        # 6. gyakori tévedések
        blk = [f'<section class="lb lb-tev"><h3>{t["b_tev"]}</h3>']
        for i in L['tev']:
            blk.append(f'<div class="tv"><p class="tv-x"><b>{t["b_wrong"]}:</b> {clean(tf[i]["s"])}</p><p class="tv-v"><b>{t["b_right"]}:</b> {clean(tf[i]["e"])}</p></div>')
        blk.append('</section>'); h.append(''.join(blk))
        h.append('</div>')
        h.append(f'<footer class="lap-f"><span>{t["b_foot"]}</span><span>bme-alapozas.vercel.app/lapok</span></footer>')
        h.append('</article>')
        out.append('\n'.join(h))
        nav.append(f'<a class="lch" href="#{key}" data-app="{key}" style="--c:var(--c{col})"><i>{num}</i>{esc((shu, sen)[li])}</a>')
    return '\n'.join(out), '\n'.join(nav)


def fml_text(s):
    """feliratban a _x jelölésből alsó index lesz (a többi szöveg változatlan)"""
    s = esc(s)
    s = re.sub(r'_\{([^{}]*)\}', r'<sub>\1</sub>', s)
    return re.sub(r'(?<=[A-Za-zγφσδ′])_([A-Za-z0-9γφ])', r'<sub>\1</sub>', s)


def page(li, body, nav):
    lang = ('hu', 'en-GB')[li]
    tpl = read(here, 'page.tpl.html')
    css_site = read(here, '..', 'style.css')
    fonts = '\n'.join(l for l in css_site.splitlines() if l.startswith('@font-face')).replace('url(fonts/', 'url(/fonts/')
    m = re.search(r':root\{.*?(?=\n\*\{box-sizing)', css_site, re.S)
    assert m, 'a nyitóoldal style.css-ében nem található a :root blokk'
    css = fonts + '\n' + m.group(0) + '\n' + read(here, 'lapok.css')
    guard = read(ksrc, 'fmt', 'guard.orig.js')
    for name, val in (('BLOCK', "main p, main li, main dd, main dt, main figcaption, main h2, main h3, .llead, .nt span, footer p, footer li"),
                      ('HYPH', "main p, main li, main dd, main figcaption, .llead, .nt span, footer p"),
                      ('NOHY', "sub, sup, code, button, label, output, td, th, .nw, .fx, .fm-f, h1, h2, h3, h4, h5, .kick, .mono, .lch, .lbtn, .lap-h, .lap-f, .nt b, dt")):
        guard, n = re.subn(r"const %s = '[^']*';" % name, "const %s = '%s';" % (name, val), guard, count=1)
        assert n == 1, name
    js = '\n'.join([
        "const EN = (document.documentElement.lang || '').toLowerCase().startsWith('en');",
        "const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => Array.from(r.querySelectorAll(s));",
        'const TX = ' + json.dumps({k: nb(v[li]) for k, v in TX.items()}, ensure_ascii=False) + ';',
        guard,
        read(ksrc, 'fmt', 'rag3.js'),
        read(here, 'lapok.js'),
    ])
    rep = {k: nb(v[li]) for k, v in T.items()}
    rep.update({
        'LANG': lang, 'CSS': css, 'JS': js.replace('</script>', '<\\/script>'),
        'FMTJUST': read(ksrc, 'fmt', 'fmtjust.js'),
        'KEEPPOS': read(here, '..', 'keep-pos.js').strip(),
        'SHEETS': body, 'NAV': nav,
        'OTHER': ('/lapok/en', '/lapok')[li], 'HOME': ('/', '/en')[li],
        'OGIMG': ('lapok.jpg', 'lapok-en.jpg')[li],
        'LANGSW': ('<b>HU</b><span>EN</span>', '<span>HU</span><b>EN</b>')[li],
        'LANGREDIR': ("<script>/*nyelv*/try{if(localStorage.getItem('alap-lang')==='en'&&!/[?&]hu\\b/.test(location.search))location.replace('/lapok/en'+location.search+location.hash)}catch(e){}</script>", '')[li],
        'OTHERLANG': ('en', 'hu')[li],
        'HYPHLANG': ('"hu": "FORCEHYPHENOPOLY"', '"en-gb": "FORCEHYPHENOPOLY"')[li],
        'ALT_HU': B + '/lapok', 'ALT_EN': B + '/lapok/en',
    })

    def sub(mo):
        k = mo.group(1)
        if k not in rep: raise SystemExit('hiányzó sablonkulcs: ' + k)
        return rep[k]
    return re.sub(r'\{\{(\w+)\}\}', sub, tpl)


def main():
    assert all(len(v) == 2 for v in list(T.values()) + list(TX.values()))
    assert set(LAPOK) == {a[0] for a in APPS}, 'a lapok.py és az APPS tábla kulcsai eltérnek'
    dims = images()
    fit = json.loads(read(here, 'fit.json')) if os.path.exists(os.path.join(here, 'fit.json')) else {}
    for li, lang in enumerate(('hu', 'en')):
        body, nav = sheets(li, dims, fit)
        html = page(li, body, nav)
        open(os.path.join(out_dir, ('index.html', 'en.html')[li]), 'w', encoding='utf-8').write(html)
        print(lang, 'lap', len(LAPOK), '| oldal', len(html) // 1024, 'KB | betűszorzó', 'mérve' if fit.get(lang) else 'NINCS MÉRVE (node _src/lapok/fit.mjs)')


if __name__ == '__main__':
    main()
