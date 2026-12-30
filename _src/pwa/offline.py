#!/usr/bin/env python3
"""Offline változat telepítése / frissítése egy vagy több repóban.

  python3 _src/pwa/offline.py <repó mappája> [<repó mappája> …]

Minden megadott repó gyökerébe:
  - bemásolja a közös service workert (sw.js – forrás: e mappa sw.js fájlja),
  - megírja az offline.json fájllistát: mely fájlok töltendők le „offline használatra”.
    Alak: {"v":1,"files":[[cím, méret (bájt), csoport], …]}  –  csoport: c = tananyag, vh / ve = magyar / angol videó, v = közös videófájl.
A lista a repó követett (git ls-files) fájljaiból készül; ami nem kerül ki a Vercelre (_src, i18n, tools …), kimarad.
A címek a Vercel „cleanUrls” alakjában állnak (index.html → /, en.html → /en, video/v1.html → /video/v1).

Mikor kell újrafuttatni?  Ha a repóban új fájl jött létre vagy fájl szűnt meg (új kép, új videó, új aloldal).
A meglévő fájlok tartalmának változásához nem kell: a böngésző a letöltött fájlokat magától frissíti (ETag szerint).
Ha a lista elavult, az sem hiba: a hiányzó fájlt a böngésző az első megnyitáskor menti el, a megszűntet kihagyja.
"""
import json, os, shutil, subprocess, sys, urllib.parse

here = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = {'lapok', '_src', 'src', '_i18n', 'i18n', 'tools', '_tools', 'node_modules', '.git', '.github', '_to_delete'}
SKIP_FILES = {'README.md', 'build.py', 'vercel.json', '.gitignore', '.vercelignore', 'artifact.html', 'package.json', 'package-lock.json', 'sw.js', 'offline.json', 'LICENSE'}
SKIP_EXT = {'.md', '.py', '.tsv', '.glb', '.usdz', '.map', '.zip'}       # az AR-modellek (glb, usdz) net nélkül úgysem használhatók
VIDEO_DIRS = ('video/', 'videok/')
VIDEO_EXT = {'.html', '.mp3', '.mp4', '.webm', '.wav', '.ogg', '.m4a'}


def tracked(repo):
    # a követett és az új (még nem követett, de nem kizárt) fájlok
    out = subprocess.run(['git', '-C', repo, 'ls-files', '-z', '-c', '-o', '--exclude-standard'], capture_output=True, check=True).stdout.decode('utf-8')
    return [f for f in out.split('\0') if f]


def ignored(repo):
    p = os.path.join(repo, '.vercelignore')
    if not os.path.exists(p): return set()
    return {l.strip().strip('/') for l in open(p, encoding='utf-8') if l.strip() and not l.startswith('#')}


def clean(path):
    """a Vercel cleanUrls szerinti cím"""
    if path == 'index.html': return '/'
    if path.endswith('/index.html'): path = path[:-len('/index.html')]
    elif path.endswith('.html'): path = path[:-5]
    return '/' + urllib.parse.quote(path)


def group(path):
    low = path.lower()
    if not low.startswith(VIDEO_DIRS): return 'c'
    ext = os.path.splitext(low)[1]
    if ext not in VIDEO_EXT: return 'c'                      # indexkép, poszter: a tananyag része
    rest = low.split('/', 1)[1]
    name = os.path.basename(low)
    if rest.startswith('en/') or '/en/' in rest or '-en.' in name or '_en.' in name or '_en_' in name: return 've'
    if ext != '.html': return 'v'                            # közös hang- vagy videófájl (mindkét nyelv használja)
    return 'vh'


def build(repo):
    repo = os.path.abspath(repo)
    ign = ignored(repo)
    files = []
    for f in tracked(repo):
        parts = f.split('/')
        if any(p in SKIP_DIRS or p.startswith('_elozo') for p in parts[:-1]): continue
        if parts[0] in ign or f in ign: continue
        base = parts[-1]
        if base in SKIP_FILES or base.startswith('.') or base.endswith('.inc.html'): continue
        if os.path.splitext(base)[1].lower() in SKIP_EXT: continue
        full = os.path.join(repo, f)
        if not os.path.isfile(full): continue
        files.append([clean(f), os.path.getsize(full), group(f)])
    files.sort(key=lambda x: (x[2] != 'c', x[0]))
    # ugyanaz a cím kétszer (pl. x.html és x/index.html) ne szerepeljen
    seen, uniq = set(), []
    for f in files:
        if f[0] in seen: continue
        seen.add(f[0]); uniq.append(f)
    json.dump({'v': 1, 'files': uniq}, open(os.path.join(repo, 'offline.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    src = os.path.join(here, 'sw.js'); dst = os.path.join(repo, 'sw.js')
    if os.path.abspath(src) != os.path.abspath(dst): shutil.copyfile(src, dst)
    tot = {}
    for u, s, g in uniq: tot[g] = tot.get(g, 0) + s
    mb = lambda b: f'{b / 1048576:.1f} MB'
    print(f'{os.path.basename(repo):36} {len(uniq):4} fájl | tananyag {mb(tot.get("c", 0)):>9} | videó HU {mb(tot.get("vh", 0) + tot.get("v", 0)):>9} | videó EN {mb(tot.get("ve", 0) + tot.get("v", 0)):>9}')


if __name__ == '__main__':
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    for r in sys.argv[1:]: build(r)
