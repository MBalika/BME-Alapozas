# -*- coding: utf-8 -*-
"""„Mi ez?” – képfelismerő kvíz: a képek válogatása (a build.py olvassa).

Egy kép: (azonosító, témakör, kép HU, kép EN vagy None, forrás, rövid név HU, rövid név EN)
  kép     a testvér-repókban lévő fájl (a szülőmappához képest) – a build kicsinyítve a miez/img mappába másolja
  forrás  ('v', app, n)  az app n. animációs videója: a magyarázat a videó alcíme, az ugrás a videó szakasza
          ('g', app, n)  az app fogalomtárának n. fogalma (a két nyelven azonos sorrendű appoknál): a magyarázat a meghatározás
  A magyarázat és az ugrás tehát a tananyagból jön (../kereso/adat/<app>.<nyelv>.json); itt csak a kép és a gombra írt rövid név áll.
A válaszlehetőségek mindig ugyanabból a témakörből kerülnek ki. Csak olyan kép kerüljön be, amelyen nincs az eszközt megnevező felirat.
"""
CATS = [('fel', 2, 'Fúrás és szondázás', 'Boring and probing'), ('geo', 7, 'Geofizika', 'Geophysics'),
        ('mun', 9, 'Munkatérhatárolás', 'Excavation support'), ('val', 4, 'A valóságban', 'In real life')]
P, M, I = 'talajfelderites/video/poster/', 'munkaterhatarolasok/img/thumb/', 'talajfelderites/img/'
ITEMS = [
 ('hordozhato', 'fel', P + 'hordozhato.jpg', None, ('v', 'talaj', 0), 'Hordozható motoros fúrás', 'Portable powered auger'),
 ('gepispiral', 'fel', P + 'gepispiral.jpg', None, ('v', 'talaj', 1), 'Gépi spirálfúrás', 'Machine auger boring'),
 ('uregescso', 'fel', P + 'uregescso.jpg', None, ('v', 'talaj', 2), 'Üreges csőspirál', 'Hollow-stem auger'),
 ('geobor', 'fel', P + 'geobor.jpg', None, ('v', 'talaj', 3), 'Geobor S magfúrás', 'Geobor S core drilling'),
 ('cptu', 'fel', P + 'cptu.jpg', None, ('v', 'talaj', 4), 'CPTu szondázás', 'CPTu testing'),
 ('dp', 'fel', P + 'dp.jpg', None, ('v', 'talaj', 5), 'Dinamikus verőszondázás', 'Dynamic probing'),
 ('spt', 'fel', P + 'spt.jpg', None, ('v', 'talaj', 6), 'SPT szondázás', 'SPT testing'),
 ('szarnyas', 'fel', P + 'szarnyas.jpg', None, ('v', 'talaj', 7), 'Szárnyas nyírószondázás', 'Field vane testing'),
 ('pressziometer', 'fel', P + 'pressziometer.jpg', None, ('v', 'talaj', 8), 'Presszióméteres mérés', 'Pressuremeter test'),
 ('dmt', 'fel', P + 'dmt.jpg', None, ('v', 'talaj', 9), 'DMT lapdilatométer', 'DMT flat dilatometer'),
 ('em', 'geo', P + 'geo-em.jpg', None, ('v', 'talaj', 10), 'Elektromágneses indukció', 'Electromagnetic induction'),
 ('gpr', 'geo', P + 'geo-gpr.jpg', None, ('v', 'talaj', 11), 'Földradar (GPR)', 'Ground-penetrating radar'),
 ('ert', 'geo', P + 'geo-ert.jpg', None, ('v', 'talaj', 12), 'Geoelektromos tomográfia', 'Resistivity tomography'),
 ('mag', 'geo', P + 'geo-mag.jpg', None, ('v', 'talaj', 13), 'Mágneses mérés', 'Magnetic survey'),
 ('masw', 'geo', P + 'geo-masw.jpg', None, ('v', 'talaj', 16), 'MASW', 'MASW'),
 ('downhole', 'geo', P + 'geo-downhole.jpg', None, ('v', 'talaj', 17), 'Downhole-mérés', 'Downhole test'),
 ('crosshole', 'geo', P + 'geo-crosshole.jpg', None, ('v', 'talaj', 18), 'Crosshole-mérés', 'Crosshole test'),
 ('m01', 'mun', M + '01.jpg', M + 'en/01.jpg', ('v', 'munkater', 0), 'Munkaárok dúcolása', 'Trench shoring'),
 ('m02', 'mun', M + '02.jpg', M + 'en/02.jpg', ('v', 'munkater', 1), 'Táblás dúcolat', 'Trench box'),
 ('m03', 'mun', M + '03.jpg', M + 'en/03.jpg', ('v', 'munkater', 2), 'Ferde dúcos megtámasztás', 'Raking struts'),
 ('m12', 'mun', M + '12.jpg', M + 'en/12.jpg', ('v', 'munkater', 4), 'Pászmás talajhorgony', 'Strand ground anchor'),
 ('m15', 'mun', M + '15.jpg', M + 'en/15.jpg', ('v', 'munkater', 5), 'Passzív hátrahorgonyzás', 'Passive tieback'),
 ('m13', 'mun', M + '13.jpg', M + 'en/13.jpg', ('v', 'munkater', 6), 'Acél csőtámaszok', 'Steel tubular struts'),
 ('m14', 'mun', M + '14.jpg', M + 'en/14.jpg', ('v', 'munkater', 7), 'Támaszfödém (top-down)', 'Top-down slab'),
 ('m11', 'mun', M + '11.jpg', M + 'en/11.jpg', ('v', 'munkater', 8), 'Talajszegezés', 'Soil nailing'),
 ('m16', 'mun', M + '16.jpg', M + 'en/16.jpg', ('v', 'munkater', 9), 'Fagyasztott fal', 'Frozen wall'),
 ('m18', 'mun', M + '18.jpg', M + 'en/18.jpg', ('v', 'munkater', 10), 'Víz alatti alaplemez', 'Underwater base slab'),
 ('v-cpt', 'val', I + 'cpt-szondazo-teherauto.jpg', None, ('g', 'talaj', 19), 'CPT-szondázó jármű', 'CPT truck'),
 ('v-cpt2', 'val', I + 'cpt-csucs.jpg', None, ('g', 'talaj', 19), 'CPT-szondacsúcs', 'CPT cone'),
 ('v-dph', 'val', I + 'dph-szondazas.jpg', None, ('g', 'talaj', 21), 'Dinamikus verőszondázás', 'Dynamic probing'),
 ('v-spt', 'val', I + 'spt-mintaval.jpg', None, ('g', 'talaj', 22), 'SPT-mintavevő', 'SPT sampler'),
 ('v-vst', 'val', I + 'vst-szarnyas-fej.jpg', None, ('g', 'talaj', 23), 'Szárnyas nyírószonda', 'Field vane'),
 ('v-pmt', 'val', I + 'preszsziometer-menard.jpg', None, ('g', 'talaj', 24), 'Presszióméter', 'Pressuremeter'),
 ('v-dmt', 'val', I + 'dmt-eszkoz.jpg', None, ('g', 'talaj', 25), 'Lapdilatométer (DMT)', 'Flat dilatometer (DMT)'),
 ('v-gpr', 'val', I + 'geofiz-foldradar-meres.jpg', None, ('g', 'talaj', 26), 'Földradar (GPR)', 'Ground-penetrating radar'),
 ('v-geobor', 'val', I + 'geobors-magladak.jpg', None, ('g', 'talaj', 16), 'Magládák (GEOBOR S)', 'Core boxes (GEOBOR S)'),
 ('v-godor', 'val', I + 'kutatogodor.jpg', None, ('g', 'talaj', 17), 'Kutatógödör', 'Trial pit'),
 ('v-alap', 'val', I + 'alapfeltaras.jpg', None, ('g', 'talaj', 18), 'Alapfeltárás', 'Foundation inspection pit'),
 ('v-zavartalan', 'val', I + 'zavartalan-mintavetel.jpg', None, ('g', 'talaj', 32), 'Zavartalan mintavétel', 'Undisturbed sampling'),
 ('v-zavart', 'val', I + 'zavart-minta-zacskoban.jpg', None, ('g', 'talaj', 33), 'Zavart minta', 'Disturbed sample'),
 ('v-spiral', 'val', I + 'furogep-folyamatos-spiral.jpg', None, ('g', 'talaj', 14), 'Gépi spirálfúrás', 'Machine auger boring'),
 ('v-cfa', 'val', 'melyalapozasok/img/yt/wqOU4bcUiCk/p1.jpg', None, ('g', 'mely', 17), 'CFA-cölöp fúrása', 'CFA piling'),
]
