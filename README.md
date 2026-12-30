# Alapozás – nyitóoldal

A tárgy nyitóoldala: bevezetés (talaj és szerkezet kölcsönhatása, az alapozás feladata, alaptípusok, határállapotok, interaktív feladatok),
a tárgy útja kilenc állomásban (görgetésre felépülő, ráközelítő metszettel), gyűjtőoldal az összes tananyaghoz, a félév menete, bevezető animáció.

- Egyfájlos `index.html` (a CSS és a JS beágyazva), mellette `fonts/`, `img/`, `vendor/hyphenopoly/`, `video/bevezeto.html`, `video/bevezeto-en.html`, `video/elozetes.mp4` (a hős kártyájának néma előzetese).
- Forrás: `_src/` (index.src.html, style.css, app.js) → `cd _src && python3 build.py` → `../index.html` (és `../artifact.html` az előnézethez).
- „A tárgy felépítése” (korábbi nevén „A tárgy útja”) szakasz metszete külön fájlban van: `_src/xs.js` (a build az `app.js` `/*XS*/` jelének helyére illeszti). Egyetlen telek metszete méterben megadott koordinátákkal, állomásonként más nézettel (`VIEWS`) és rárajzolt réteggel; a feliratok két nyelven a fájl `TX` táblájában vannak (az `i18n_en.py`-ba nem kell párt írni hozzájuk). A feliratok keskeny kijelzőn nagyobbak, a másodlagosak (`S2T` tábla) ott nem látszanak; az `arrange()` gondoskodik róla, hogy egyik se lógjon ki a keretből, ne kerüljön az állomásjelző alá, és ne takarják egymást.
- A tananyagok adatai (címek, URL-ek, leírások, jelvények) az `_src/app.js` elején, az `S` tömbben vannak; a félév órarendje a `W` tömbben (2026-os dátumokkal).
- Formázás: sorkizárás + magyar elválasztás (Hyphenopoly hu.wasm), nem törő egységek őre, keskeny dobozban lyuk esetén balra zárt tartalék.
- A bevezető videó forrása: `Claude videók/_forras/bevezeto_forras.zip` (a kit a `hatasok_forras.zip`-ben van).
- Átfogó tananyagok almappákban: `telek/` (Egy telek, egy félév – esettanulmány 3D-makettel), `helyszinelok/` (Geotechnikai helyszínelők – kárügyek), `tippelj/` és `ar-labor/` (Alapozás AR labor). Mindegyik önálló, kész oldal. Az AR labor modelljeinek forrása itt van: `_src/ar/` (three.js-ből épülő, animált modellek: `models/*.js`, közös segédek: `lib/common.js`; `cd _src/ar && npm install && node build.mjs [id…] [--models|--poster] [--labels] [--t=…]` → `ar-labor/models/<fájl>{,-feliratok,-feliratok-en}.glb/.usdz`, poszter: `_src/ar/out/`; a CFA-modell korábbi, kész fájl). Az oldal magyar forrása az `ar-labor/index.html`, az angol a `python3 _src/build_sub.py` kimenete.
- **Angol változat (/en):** a nyitóoldalé az `_src/i18n_en.py` párjaival készül (`python3 build.py` → `../en.html`). Három extra – `helyszinelok/` (Geotechnical CSI), `tippelj/` (Guess, then calculate), `telek/` (One site, one semester) – angolul is elérhető (`<app>/en.html` → `/<app>/en`): `cd _src && python3 build_sub.py` (előfeltétel: `cd _src/sub_i18n && npm install`). A fordítások: `_src/sub_i18n/en_*.tsv` (azonosító = a magyar szöveg sha1-ének első 7 jegye); ha a magyar szöveg változik, a build leáll, a hiányzók: `_src/sub_i18n/missing.tsv`. A magyar `index.html`-ekben benne van a HU | EN nyelvváltó, az `EN` jelző és az angol tördelési szabályok; ha valamelyiket külső forrásból újragenerálják, `python3 sub_prep_hu.py` visszateszi ezeket.
- **„Áll vagy dől?” (`allvagydol/`, alapozós játék, 2026-11-25) – a felhasználó kérésére egyelőre nincs a nyitóoldalon (sem a csempék, sem a menü, sem a gyűjtőrács nem hivatkozik rá), de az oldal megmaradt a címén; visszatételéhez a `git log -S allvagydol -- _src/index.src.html _src/app.js _src/i18n_en.py` mutatja a kivett sorokat:** `python3 _src/allvagydol/build.py` → `allvagydol/index.html` és `en.html` egy forrásból. Sablon: `page.tpl.html`; a számítás DOM nélküli magja: `core.js` (hat telek, teherbírás, süllyedés, cölöp, költség, legolcsóbb megfelelő megoldás – `node _src/allvagydol/test.cjs` kiírja a telkek egyensúlyát); a jelenet és a panel: `game.js`; minden szöveg mindkét nyelven a `build.py`-ban (a „~” nem törő szóköz; a build ellenőrzi, hogy a két nyelv kulcsai egyeznek, és a játék minden szövegkulcsa létezik). A Vizsgaszimulátor (`vizsga/`) 2026-11-25-én a felhasználó kérésére teljesen kikerült az oldalról.
- **AR labor (`ar-labor/`, 2026-11-22 óta saját generátorból, mindkét nyelven):** `python3 _src/ar-labor/build.py` → `ar-labor/index.html`, `en.html`, `qr.html` és `qr-en.html` (nyomtatható QR-lap), `xr.js`. A sablon (`_src/ar-labor/page.tpl.html`) az Építőmérnök bemutató AR Laborjából való (`MBalika/geotechnika-bemutato`), az előadásokhoz igazítva; minden szöveg és modelladat a `build.py`-ban van. A saját modellek forrása: `_src/ar/models/` – `cd _src/ar && npm install && EN=1 node build.mjs <id…>` (`--poster`: indexkép-alap az `_src/ar/out/` mappába); öt modell (MOL Campus, M4-metró, rázóasztal, mobilgát, Néprajzi Múzeum) fájljai a kari repóból valók. 2026-11-27: a talajtörés a teherbírás-app mechanizmusa szerint, a talaj alakváltozása morf-animáció (glTF morph target; az iPhone-os USDZ-be a törött állapot sül bele – a modell `pose()` függvénye); a feszültséghagyma a süllyedés-app mintapéldája szerint (Kany, n = 5, határmélység); a feliratokban alsó index: `m_0`, `σ_g` (`lib/common.js`, `label`). A CFA-modell angol feliratos változata: `cd _src/arlab_en && python3 build.py`.


## Videók zenéje

A videók zenéje (2026-11) valódi hangszerek felvett mintáiból készült – zongora, vonósok, akusztikus és elektromos gitár, basszusgitár, fúvósok, akusztikus dob –, ütemre igazítva a képhez; a gép- és effekthangok a korábbi hangkönyvtárból vannak. Hangminták: Salamander Grand Piano (Alexander Holm, CC BY 3.0); tonejs-instruments (nbrosowsky; VSCO2, Karoryfer, Iowa, Freesound – CC BY 3.0); Tone.js dobminták.

## Kereső és fogalomtár (`kereso/`, 2026-12-26, HU + EN)

A tíz állomás-app fogalomtára, fejezetei, alfejezetei és animációs videói egy helyről kereshetők: `/kereso` és `/kereso/en`. A találat a tananyag megfelelő horgonyára ugrik; keresés nélkül a teljes fogalomtár (betűrendben), a tartalomjegyzék és a videók lapozhatók, tananyag szerint szűrve. Az állapot az URL-ben van (`?q=…&t=all|f|s|v&a=<app>`). Belépési pontok: a nyitóoldal hősének keresőmezője, a fejléc „Kereső” pontja, a lenyíló menü, a „Kereső, fogalomtár – net nélkül is” blokk és a közös lábléc.

- Adat: `node _src/kereso/scrape.mjs <a repók közös szülőmappája> [app,…]` – fej nélküli böngészővel megnyitja az appok kész `index.html` / `en.html` oldalát, és kiírja az `_src/kereso/adat/<app>.<hu|en>.json` fájlokat (fogalomtár-kártyák, azonosítós szakaszok és címsorok, `.vcard` videókártyák). Ha egy app fogalomtára, fejezetcíme vagy horgonya változik, ezt kell újrafuttatni.
- Oldal: `python3 _src/kereso/build.py` → `kereso/index.html`, `kereso/en.html`, `kereso/adat-hu.js`, `kereso/adat-en.js`. Minden szöveg két nyelven a `build.py` `T` és `TX` táblájában; a betűk és a színek a nyitóoldal `style.css`-éből jönnek; a formázó őr (`fmt/`) a többi aloldaléval azonos.
- Az appok listája, rövid neve, színe és címe a `build.py` `APPS` táblájában áll; a nem megnyitható horgonyok kiváltása az `ANCHOR_FIX` táblában.

## Napi 10 kérdés (`napi10/`, 2026-12-26, HU + EN)

Napi vegyes kör a tíz állomás-app igaz–hamis állításaiból (423 állítás, magyarázattal): `/napi10` és `/napi10/en`. Új kérdést nem kell írni hozzá – a kör az appok meglévő állításaiból áll össze.

- Működés: a nap köre megnyitáskor összeáll (10 állítás), félbehagyva folytatható. A rossz válasz másnap visszajön; a jó válasz egyre ritkábban (Leitner-dobozok: 1, 3, 7, 16, 35, 90 nap; az elsőre tudott állítás 7 nap múlva). Egy körben a korábban elrontott esedékesek mennek előre (legfeljebb 8), a már tudott esedékesekkel együtt legfeljebb 5 ismétlés, a többi új állítás – a tananyagok között felváltva. „Még 10 kérdés” gombbal aznap további kör kérhető.
- A tananyagok a „Miből kérdezzen?” panelen ki- és bekapcsolhatók (pl. zárthelyi előtt csak az érintett előadások); a sáv a már biztosan tudott állításokat mutatja.
- A haladás csak a böngészőben tárolódik (`localStorage`, kulcs: `alap-n10-v1`): dobozok, esedékesség, napi sorozat, az utolsó 60 nap. Bejelentkezés, kiszolgáló nincs.
- Adat: az állításokat a kereső `scrape.mjs`-e gyűjti (`tf` lista az `_src/kereso/adat/<app>.<hu|en>.json` fájlokban: állítás, helyes válasz, magyarázat). Ha egy app igaz–hamis állításai változnak: `node _src/kereso/scrape.mjs <szülőmappa> <app>` → `python3 _src/napi10/build.py`. Az állítás azonosítója a magyar szöveg ujjlenyomata: a megváltozott szövegű állítás újnak számít, a többi haladása megmarad.
- Oldal: `python3 _src/napi10/build.py` → `napi10/index.html`, `napi10/en.html`, `napi10/adat-hu.js`, `napi10/adat-en.js`. Szövegek két nyelven a `build.py` `T` és `TX` táblájában; a működés a `napi10.js`, a megjelenés a `napi10.css` fájlban.
- Csempeképek (`img/apps/napi10*.jpg`, `kereso*.jpg`): `node _src/napi10/tile.mjs`.
- Belépési pontok: a nyitóoldal hősében a keresőmező melletti gomb (élő napi sorozatnál a számával), a fejléc „Napi 10” pontja (széles kijelzőn), a lenyíló menü, az extrák első csempéje, széles kártya a tananyagok rácsában, a közös lábléc (`alapozas-lablec.js`) minden appban, a kereső „Tananyagok” találatai és a telepített alkalmazás gyorsindítója.

## Haladástérkép a nyitóoldalon (2026-12-26, HU + EN)

Az útvonaltérkép („Kilenc állomás, egy félév”) állomásai annyira telnek fel a saját színükkel, amennyire a hallgató a Napi 10 kérdés állításait már **biztosan tudja** (a 3. doboztól: egyszer már jól felelt rá); a kör sarkában a százalék. Alatta a `#rprog` sáv: hány állítás megvan az összesből, a leggyengébb pont (ahol a már látott állításokból a legkisebb hányad biztos), „Gyakorlás ebből” és „Napi 10 kérdés” gomb. „A tárgy felépítése” állomáskártyáin (2–9.) haladássáv és „Gyakorlás ebből az állomásból” hivatkozás (`.stpg`).

- Az adat a Napi 10 oldalé (`localStorage 'alap-n10-v1'`), a nyitóoldal csak olvassa – belépés és kiszolgáló nincs, a haladás eszközönként és böngészőnként külön él. Az 1. állomáshoz (Bevezetés) nincs állítás, az nem telik.
- Kód: `_src/app.js` „HALADÁSTÉRKÉP” blokk (`N10T`: állítások száma tananyagonként – a `python3 _src/napi10/build.py` hibával leáll, ha eltér az adatoktól; `N10S`: melyik állomáshoz mely tananyagok tartoznak), stílus: `_src/style.css` vége, szövegek angol párjai: `_src/i18n_en.py`.
- A „Gyakorlás” hivatkozások a Napi 10-et a megadott tananyagokra szűkítve nyitják: `/napi10?t=tervezes,teherbiras` (a választó erre áll; ha a mai kör még nem indult el vagy már kész, új kör áll össze ezekből).

## „Mi ez?” – képfelismerő kvíz (`miez/`, 2026-12-30, HU + EN)

`/miez` és `/miez/en`: 10, 25, 50, 75 vagy 100 képes körök kilenc témakörből (fúrás és szondázás, geofizika, feltárás a valóságban, síkalapok és állékonyság, külső hatások és talajjavítás, cölöpök és gépeik, résfal–jet–mélykeverés, munkatérhatárolás) vagy vegyesen; a képek hét tananyagból valók. A kép kilenc másodperc alatt, mozaik alól tárul fel; a pont a gyorsasággal csökken (100 → 10), négy válaszlehetőség ugyanabból a témakörből. Válasz után a magyarázat (a videó alcíme vagy a fogalom meghatározása a tananyagból) és ugrás a tananyagba; a végén pontszám, rang és az elrontott képek. Állapot: `localStorage` `alap-miez-v1` (legjobb eredmény témakörönként), belépés nélkül.

- `_src/miez/miez.py` – a 100 kép válogatása: forrásfájl a testvér-repókban, témakör, forrás (videó vagy fogalom sorszáma), rövid név két nyelven. Csak olyan kép kerüljön be, amelyen nincs az eszközt megnevező felirat.
- `python3 _src/miez/build.py` → `miez/index.html`, `miez/en.html`, `miez/img/k….webp` (960 × 600; az álló kép mögé a saját elmosott mása kerül). A testvér-repók csak új képhez kellenek.
- `node _src/miez/tile.mjs` → `img/apps/miez.jpg`, `miez-en.jpg`.
- Belépési pontok: a nyitóoldal lenyíló menüje, teljes szélességű kártya a tananyagrács végén, a közös lábléc, a kereső, a net nélküli fájllista.

## „Ne keverd össze!” – fogalompárok (`parok/`, 2026-12-30, HU + EN)

Huszonnégy könnyen összekeverhető fogalompár egymás mellett: `/parok` és `/parok/en` (egy pár: `#<id>`, pl. `/parok#allo-lebego`; vegyes kör: `#vegyes`). Egy pár: a különbség egy mondatban, két saját rajzú, mozgó ábra, a két meghatározás (szó szerint a tananyagok fogalomtárából, ugrással a tananyagba), három összehasonlító sor, emlékeztető és a „Melyik melyik?” gyorspróba (hat állítás; hibátlanul megoldva a pár „megvan” – `localStorage` `alap-parok-v1`, belépés nélkül).

- `_src/parok/parok.py` – a párok válogatása és szövegei két nyelven (a fogalomtár sorszámaival; az angol címet a build ellenőrzi).
- `_src/parok/abrak.py` – az ábrák: jelenetenként egy függvény (240 × 180 egységes SVG), közös rajzkészlettel; a színek CSS-változók (sötét téma), a mozgás CSS-animáció.
- `python3 _src/parok/build.py` → `parok/index.html`, `parok/en.html`; `node _src/parok/tile.mjs` → `img/apps/parok.jpg`, `parok-en.jpg`.
- Belépési pontok: a nyitóoldal lenyíló menüje, kártya a tananyagrács végén, a közös lábléc, a kereső „Tananyagok” találatai, a net nélküli fájllista.

## Vizsgakérdések válaszokkal (`kerdesek/`, 2026-12-30, egyelőre csak magyarul)

A tárgy kérdésbankjának 124 kérdése hét fejezetben (a bank sorrendjében; a bank 1. fejezetének szó szerint kétszer szereplő 9–10. kérdéséből egy maradt, ezért az 1. fejezet 27 kérdés, 1–27. számozással; a 4. és az 5. fejezet a bank szerinti 26–30. és 31–34. számmal), kérdésenként: **a lényeg** egy-két mondatban, **a válasz pontjai**, és **„Hol van a tananyagban?”** gombok a megfelelő app megfelelő szakaszára. Fejezetszűrő, keresés a kérdésekben és a válaszokban, „Ezt már tudom” jelölés (`localStorage` `alap-kerdesek-v1` = `{ v:1, ok:{ '<fejezet>-<a bank kérdésszáma>': 1 } }`), „Még nem tudom” szűrő, haladás fejezetenként, **tételhúzás** („Húzz egy kérdést!”: kérdés → „Mutasd a választ” → „Tudtam / Még nem tudtam”). Közvetlen hivatkozás: `/kerdesek#k-<fejezet>-<szám>` (pl. `#k-6-18`), `#f<fejezet>`, `#huzas`.

- **Tartalom:** `_src/kerdesek/k1.py … k7.py` – fejezetenként `Q(kérdés, a lényeg, [pontok], [(felirat, app, horgony), …])`. A kérdés szövege betűre a kérdésbanké; a válaszok tényei a tananyag-appok szövegéből valók (nem külső forrásból). A fejezetek adatai és a bank elírásainak javítása (`veselkedés`, `játszathatnak`, `fa-és`): `kerdesek.py`.
- `python3 _src/kerdesek/build.py` → `kerdesek/index.html`. A build leáll, ha egy hivatkozás nem létező szakaszra mutat (a szakaszazonosítókat a kereső gyűjtéséből és – ha megvan – a testvér-repó oldalából veszi), vagy egy fejezet kérdésszáma nem a várt (27 + 25 + 24 + 5 + 4 + 22 + 17).
- `node _src/kerdesek/tile.mjs` → `img/apps/kerdesek.jpg` (a nyitóoldal csempeképe).
- Jelölés a szövegekben: `x_y`, `x_{yz}` alsó index · `[[…]]` hosszú képlet (nem törik, keskeny kijelzőn a dobozában görgethető) · a címekben `|` lágy elválasztási hely. A tulajdonnevek (Schneebeli, Rankine, Larssen …) nem törnek.
- Belépési pontok (a felhasználó kérése: „felülre, jól látható helyre, felső fejlécben is”): a nyitóoldal **fejlécének zöld gombja** (`.nav-v`; 390–880 px-en kerek ikon: `.vq-tb`), **kiemelt sáv a hős tetején** (`.hvq`, a rács `q` területe), a lenyíló menü első sora, teljes szélességű kártya a tananyagrács végén (`full: 1`), a közös lábléc, a kereső „Tananyagok” találata, a net nélküli fájllista. A fejlécből a „Bevezetés” hivatkozás kikerült (a logó ugyanoda visz), 881–1010 px-en „A tárgy felépítése” is rejtve van – különben nem fér el.
- A fejezetválasztó a hős alatt teljes fejezetcímeket mutat (rács: 4 / 2 / 1 oszlop, nem megálló); a megálló sávban csak a kereső és a „Még nem tudom” szűrő van.
- **Angol változat még nincs** (az angol nyitóoldal kártyája is a magyar oldalra visz): a 124 válasz fordítása külön lépésben készül.
- Az `_src/app.js` `U()` függvénye nem éles címen (előnézet, helyi gép) a nyitóoldal saját aloldalait helyben nyitja – az élesen változatlanul teljes címmel.

## Összefoglaló lapok – törölve (2026-12-30)

Az egyoldalas összefoglaló lapok (`/lapok`, készült 2026-12-26) a felhasználó kérésére **teljesen törölve**: az oldal, a képei, a csempeképek és a forrása (`_src/lapok`) is. Ne készüljön újra, és ne is ajánld fel. A régi cím (`/lapok`, `/lapok/en`) a nyitóoldalra irányít (`vercel.json`), a korábban elmentett példányt a service worker törli az eszközökről (`_src/pwa/sw.js` → `GONE`). Ha valaha mégis kellene: a git-előzményben megvan (az utolsó változat a `2ae760a` commitban).

## Net nélküli használat és telepítés (2026-12-26)

- `sw.js` (forrás: `_src/pwa/sw.js`): közös service worker, ugyanez a fájl áll minden állomás-app gyökerében is. **Hálózat az első**: online mindig a friss változat jön, a tároló (`alapozas-v1`) csak net nélkül szolgál ki – egy élesítés ezért azonnal látszik.
- `offline.json`: az előre elmenthető fájlok listája (tananyag, magyar / angol videók). Készíti és a `sw.js`-t is bemásolja: `python3 _src/pwa/offline.py <repó mappája> […]`. Új vagy megszűnt fájl (kép, videó, aloldal) után érdemes újrafuttatni; a tartalmi változást a böngésző magától követi (ETag).
- `alapozas-lablec.js`: a közös lábléc jegyzi be a service workert (minden appban, a saját címén), kirajzolja a „Net nélkül is” sávot (mentés, állapot), és a nyitóoldal címén a telepítést is kezeli. Kikapcsolni egy helyen lehet: ebben a fájlban a `register('/sw.js')` hívásnál.
- `manifest.webmanifest`, `img/app/`: a telepíthető webalkalmazás jegyzéke és ikonjai (csak a nyitóoldal címén).
