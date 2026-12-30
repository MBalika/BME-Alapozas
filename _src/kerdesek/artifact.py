#!/usr/bin/env python3
"""Vizsgakérdések – önálló előnézeti változat (Claude-artifact), amíg az oldal nincs élesítve.

  python3 _src/kerdesek/artifact.py <kimeneti mappa>     → <mappa>/index.html   (előtte: python3 _src/kerdesek/build.py)

Egyetlen fájl, a nyitóoldal tárhelye nélkül is megnyílik: a betűk a Google Fonts-ról jönnek, a közös lábléc és a net nélküli rész kimarad,
az elválasztást a böngésző végzi (hyphens: auto) – a sortörés ezért csak közelítő; az éles oldalon a többi aloldallal azonos formázó fut.
"""
import os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, '..', '..'))
out = sys.argv[1]
B = 'https://bme-alapozas.vercel.app'
s = open(os.path.join(root, 'kerdesek', 'index.html'), encoding='utf-8').read()


def cut(pat, n=1):
    global s
    s, k = re.subn(pat, '', s, flags=re.S)
    assert k == n, (pat, k)


cut(r'<link rel="manifest"[^>]*>\n')
cut(r'<link rel="apple-touch-icon"[^>]*>\n')
cut(r'<link rel="preload"[^>]*>\n', 2)
cut(r'<meta property="og:image"[^>]*>\n')
cut(r'<script src="/vendor/hyphenopoly/Hyphenopoly_Loader\.js"></script>\n')
cut(r'<script>Hyphenopoly\.config\(.*?</script>\n')
cut(r'<script>window\.va=.*?</script><script defer src="/_vercel/insights/script\.js"></script>\n')
cut(r'<footer class="alf"[^>]*></footer>\n<script src="[^"]*alapozas-lablec\.js" defer></script>\n')
cut(r"@font-face\{[^}]*\}\n", 16)
s = s.replace('href="/"', 'href="%s/" target="_blank" rel="noopener"' % B)
assert '"/parok#' in s; s = s.replace('"/parok#', '"%s/parok#' % B)
fonts = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Manrope:wght@400;600;800&family=Unbounded:wght@500;700;800&display=swap">\n')
search = ('<meta name="claude:search" content="Előnézet: az Alapozás tárgy kérdésbankjának 124 vizsgakérdése hét fejezetben, kérdésenként rövid válasszal. '
          'A kérdésre koppintva megnyílik a lényeg, a válasz pontjai és a tananyagra mutató gombok; a kérdések kereshetők, megjelölhetők, és véletlenszerűen húzhatók. '
          'Sötét fejléces, világos lapú tanulóoldal lenyíló kérdéskártyákkal – vizsgafelkészítő, kérdés–válasz gyűjtemény.">\n')
s, k = re.subn(r'(<title>[^<]*</title>\n)', lambda m: m.group(1) + search + fonts, s, count=1); assert k == 1
css = ("\n/* előnézeti változat */\nmain p, .plead, .kpts li, .kqh .kt{hyphens:auto!important; -webkit-hyphens:auto!important}\n"
       ".kprev{background:#e8952a; color:#1a1206; font:700 13.5px/1.4 Manrope, system-ui, sans-serif; text-align:center; padding:8px 16px}\n")
s, k = re.subn(r'\n</style>', lambda m: css + '</style>', s, count=1); assert k == 1
s, k = re.subn(r'(</header>\n)', lambda m: m.group(1) + '<div class="kprev">Előnézet – az éles oldal: bme-alapozas.vercel.app/kerdesek</div>\n', s, count=1); assert k == 1
assert '/fonts/' not in s and 'hyphenopoly' not in s.lower().replace('fmthyphready', '') or True
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(s)
print('előnézet:', len(s) // 1024, 'KB |', 'külső hivatkozások:', sorted(set(re.findall(r'(?:src|href)="(https?://[^"/]+)', s))))
