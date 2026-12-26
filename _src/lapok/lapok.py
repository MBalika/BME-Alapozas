"""Egyoldalas összefoglaló lapok – a tíz lap tartalmának válogatása.

Minden tartalom az állomás-appokból való; ide csak a VÁLOGATÁS kerül:
  fig   – a kulcsábra: (az ábra sorszáma az app oldalán – _src/lapok/adat/<app>.hu.json „fig” listájának i értéke –, magyar képaláírás, angol képaláírás)
  leny  – „A lényeg”: igaz állítások sorszáma (az app igaz–hamis listájában; _src/kereso/adat/<app>.hu.json „tf”)
  kep   – képletek: (képlet, magyar magyarázat, angol magyarázat[, angol képlet, ha más, mint a magyarból gépiesen adódó])
          jelölés: _x vagy _{…} alsó index, ^{…} felső index; több képlet egy tételben „ ; ”-vel elválasztva külön sorba kerül
          (a hosszú összeg is így törik: a „+”-szal kezdődő sor a folytatás).
          Az angol képlet magától készül: tizedesvessző → tizedespont, tg → tan, ctg → cot.
  szab  – szabályok: igaz állítások sorszáma (a képletek alá, illetve képlet nélküli lapon helyettük)
  szam  – „Fejből tudandó számok”: (érték, magyar felirat, angol felirat[, angol érték]) – mind az app szövegéből (állítás, magyarázat, fogalomtár)
  fog   – fogalmak: (magyar sorszám, angol sorszám, az angol fogalom elvárt eleje) a fogalomtárban („gloss”); a két nyelv sorrendje több appban eltér
  tev   – „Gyakori tévedések”: hamis állítások sorszáma (az állítás és az app magyarázata együtt jelenik meg)
A build.py ellenőrzi, hogy a „leny” és a „szab” csak igaz, a „tev” csak hamis állításra mutat, és hogy az angol fogalom neve egyezik.
Ha egy app állításai vagy fogalomtára változik (kereső scrape.mjs újrafuttatva), a sorszámokat itt át kell nézni.
"""

LAPOK = {
    'talaj': dict(
        fig=(33, 'Az összefüggő talajvíz és a vízjáték', 'Continuous groundwater and its fluctuation range'),
        leny=[2, 45, 34, 25],
        kep=[],
        szab=[37, 29, 40, 20],
        szam=[
            ('≥ 3', 'feltárás magasépületnél, ipari csarnoknál', 'explorations for tall buildings and industrial halls'),
            ('25–40 m', 'a feltárások legnagyobb távolsága ugyanott', 'maximum spacing of these explorations'),
            ('5·D', 'feltárás az egyedi cölöp talpa alatt (D: cölöpátmérő)', 'exploration below the base of a single pile (D: pile diameter)'),
            ('0,5–1,0 m', 'a vízjáték általában', 'usual fluctuation of the groundwater level'),
            ('6–8 m', 'vízjáték élővíz közelében', 'fluctuation near surface waters'),
            ('1–2. · 3–4. · 5.', 'mintaminőségi osztály: zavartalan · részben zavart · teljesen zavart', 'sample quality class: undisturbed · partly disturbed · fully disturbed', '1–2 · 3–4 · 5'),
        ],
        fog=[(31, 31, 'Sampling category'), (30, 30, 'Sample quality class'), (43, 43, 'Water strike'), (44, 44, 'Rest water level'), (46, 46, 'Construction water level'), (47, 47, 'Fluctuation range')],
        tev=[13, 19, 35],
    ),
    'tervezes': dict(
        fig=(14, 'A síkalapok tervezésének folyamatábrája', 'Flowchart of shallow foundation design'),
        leny=[0, 35, 21, 38],
        kep=[
            ('R/A′ = c′·N_c·b_c·s_c·i_c + q′·N_q·b_q·s_q·i_q ; + 0,5·γ′·B′·N_γ·b_γ·s_γ·i_γ', 'a talajtörési ellenállás drénezett esetben', 'bearing resistance in the drained case'),
            ('T_{re} = (e_{max} − e)/(e_{max} − e_{min})', 'relatív tömörség – a törés módját ez dönti el', 'density index – it decides the failure mode', 'I_D = (e_{max} − e)/(e_{max} − e_{min})'),
        ],
        szab=[26, 19],
        szam=[
            ('0,8 m', 'fagyhatár szemcsés talajban (500 mBf alatt kedvező esetben 0,5 m)', 'frost depth in granular soil (0.5 m below 500 m a.s.l. in favourable cases)'),
            ('1,0 m', 'fagyhatár kötött talajban 500 mBf felett', 'frost depth in cohesive soil above 500 m above sea level'),
            ('0,5 m', 'fagyhatár szilárd kőzeten álló alapnál', 'frost depth for a footing on solid rock'),
            ('≥ 50 cm', 'a sávalap szélessége és magassága', 'width and depth of a strip footing'),
            ('≈ 2 m', 'kiszáradási határ térfogatváltozó agyagon – az alapsík ez alá kerül', 'desiccation depth in expansive clay – the foundation level goes below it'),
            ('≤ 30°', 'lépcsőzetes mélyítésnél a sarokpontokat összekötő egyenes hajlása', 'slope of the line through the corners of stepped footings'),
        ],
        fog=[(2, 2, 'Deepened shallow'), (23, 23, 'Depth of foundation'), (24, 24, 'Frost depth'), (26, 26, 'Desiccation depth'), (34, 34, 'GEO'), (35, 35, 'STR')],
        tev=[22, 27, 20],
    ),
    'teherbiras': dict(
        fig=(0, 'Dolgozó keresztmetszet külpontos tehernél', 'Effective foundation area under eccentric load'),
        leny=[15, 20, 5, 2],
        kep=[
            ('R_k/(B′·L′) = 0,5·B′·γ′·N_γ·s_γ·i_γ·b_γ ; + q′·N_q·s_q·i_q·b_q + c·N_c·s_c·i_c·b_c', 'drénezett eset: szélességi + mélységi + kohéziós tag', 'drained case: width + depth + cohesion term'),
            ('N_q = e^{π·tgφ}·tg²(45° + φ/2) ; N_c = (N_q − 1)·ctgφ ; N_γ = 2·(N_q − 1)·tgφ', 'teherbírási tényezők – csak φ-től függnek', 'bearing resistance factors – they depend on φ only'),
            ('σ_t = R_k/(B′·L′) = (2 + π)·c_u·b_c·s_c·i_c + q', 'drénezetlen eset (φ_u = 0)', 'undrained case (φ_u = 0)'),
            ('B′ = B − 2·e_B ; L′ = L − 2·e_L', 'dolgozó méretek külpontos tehernél', 'effective dimensions under eccentric load'),
            ('V_d = γ_G·G_k + γ_Q·Q_k ≤ R_d = R_k/γ_R', 'megfelelőség talajtörésre', 'verification against bearing failure'),
            ('H_d ≤ R_d + R_{p;d} ; R_d = V′_k·tg δ_k/γ_{R;h}', 'elcsúszás, drénezett eset', 'sliding, drained case'),
        ],
        szab=[],
        szam=[
            ('γ_R = 1,4', 'ellenállási tényező talajtörésre', 'resistance factor for bearing failure'),
            ('γ_{R;h} = 1,1', 'ellenállási tényező elcsúszásra', 'resistance factor for sliding'),
            ('N_c = 5,14', 'drénezetlen esetben (2 + π)', 'in the undrained case (2 + π)'),
            ('0,5·B′ … 1,5·B′', 'az alapsík alatt ebben a sávban lineárisan változik a talajvíz hatása (γ′)', 'below the foundation level the effect of groundwater on γ′ varies linearly in this zone'),
            ('δ_k = φ′_k · ⅔·φ′_k', 'talp–talaj súrlódási szög: monolit · előregyártott alaptest', 'interface friction angle: cast-in-situ · precast footing'),
            ('R_d ≤ 0,4·V_d', 'a drénezetlen elcsúszási ellenállás felső korlátja', 'upper limit of the undrained sliding resistance'),
        ],
        fog=[(13, 13, 'Effective width'), (15, 15, 'Effective unit weight'), (18, 18, 'Design groundwater'), (29, 29, 'Drained case'), (42, 42, 'Width'), (43, 43, 'Surcharge')],
        tev=[9, 1, 18],
    ),
    'allekonysag': dict(
        fig=(17, 'Elcsúszás: helyben betonozott sávalap az erőkkel', 'Sliding: a cast-in-situ strip footing with the forces'),
        leny=[0, 36, 13, 2],
        kep=[
            ('H_d ≤ R_d + R_{p;d}', 'elcsúszás (GEO)', 'sliding (GEO)'),
            ('R_d = V′_k·tg δ_k/γ_{R;h}', 'elcsúszási ellenállás, drénezett eset', 'sliding resistance, drained case'),
            ('R_d = A_c·c_{u;k}/γ_{R;h} ; R_d ≤ 0,4·V_d', 'drénezetlen eset, felső korláttal', 'undrained case, with its upper limit'),
            ('M_{dst;d} ≤ M_{stb;d}', 'felborulás (EQU)', 'overturning (EQU)'),
            ('V_{dst;d} ≤ G_{stb;d} + R_d', 'felúszás (UPL)', 'uplift (UPL)'),
            ('tg φ′_d = tg φ′_k/γ_φ ; c′_d = c′_k/γ_c', 'általános állékonyság (DA‑3): a szilárdsági paramétereket osztjuk', 'overall stability (DA‑3): the strength parameters are factored'),
        ],
        szab=[],
        szam=[
            ('γ_{R;h} = 1,1', 'ellenállási tényező elcsúszásra', 'resistance factor for sliding'),
            ('γ_{G;dst} = 1,1 · γ_{G;stb} = 0,9', 'felborulás (EQU): állandó hatások', 'overturning (EQU): permanent actions'),
            ('γ_{Q;dst} = 1,5', 'felborító esetleges hatás (a kedvező esetleges: 0)', 'destabilising variable action (favourable variable: 0)'),
            ('e ≤ B/6', 'a teljes talp nyomott', 'the whole base is in compression'),
            ('e = B/3', 'a talp fele elemelkedik', 'half of the base lifts off'),
            ('γ_φ = γ_c = 1,35 · γ_{cu} = 1,5', 'DA‑3 szilárdsági tényezői (hazai értékek)', 'strength factors of DA‑3 (Hungarian values)'),
        ],
        fog=[(17, 18, 'EQU'), (26, 17, 'Effective width'), (48, 24, 'Interface friction'), (34, 52, 'Utilisation'), (37, 28, 'Method of slices'), (25, 21, 'Global safety')],
        tev=[1, 6, 35],
    ),
    'sullyedes': dict(
        fig=(7, 'Jáky-féle eljárás: a többletfeszültség és a határmélység', 'The Jáky method: stress increase and influence depth'),
        leny=[25, 21, 1, 23],
        kep=[
            ('σ_{z,0} = σ_{talp} − σ_g', 'a süllyedést csak a többletfeszültség okozza', 'only the stress increase causes settlement', 'σ_{z,0} = σ_{base} − σ_g'),
            ('σ_z = σ_{z,0}·B/(B + 2·z·tg α)', 'Kögler-módszer, sávalap (itthon α = 45° a szokásos)', 'Kögler method, strip footing (α = 45° is usual in Hungary)'),
            ('m_0 = 2·B·(1 − B/(2·L))', 'Jáky-féle határmélység: sávalapnál 2B, négyzetes alapnál B', 'Jáky influence depth: 2B for a strip footing, B for a square footing'),
            ('Δε_z = Δσ_{z,átl}/E_{oed}', 'egy réteg fajlagos összenyomódása', 'strain of one layer', 'Δε_z = Δσ_{z,mean}/E_{oed}'),
            ('s = ∫ ε_z(z) dz ≈ Σ h_i·Δε_{z,átl}', 'a süllyedés: összegzés a határmélységig (h_i: rétegvastagság)', 'settlement: summation down to the influence depth (h_i: layer thickness)', 's = ∫ ε_z(z) dz ≈ Σ h_i·Δε_{z,mean}'),
            ('t = T_v·h²/c_v', 'a konszolidáció ideje (h: a drénút hossza)', 'consolidation time (h: length of the drainage path)'),
        ],
        szab=[],
        szam=[
            ('σ_z = σ_g/5', 'határmélység a hazai gyakorlatban: a terhelési feszültség az önsúlyfeszültség 20 %-a', 'influence depth in Hungarian practice: stress from the load = 20 % of the overburden stress'),
            ('2B · B', 'Jáky-féle határmélység: sávalap · négyzetes alap', 'Jáky influence depth: strip footing · square footing'),
            ('0,37·B', 'a karakterisztikus pont távolsága a középvonaltól', 'distance of the characteristic point from the centre line'),
            ('I = 0,25', 'hatástényező a sarokpont alatt a felszínen', 'influence factor below the corner at the surface'),
            ('T_v = 0,197 · 0,848', 'időtényező U = 50 % · U = 90 % konszolidációs foknál', 'time factor at U = 50 % · U = 90 % consolidation'),
            ('γ = 1,0', 'a süllyedést karakterisztikus, tartós terhekkel számítjuk', 'settlement is calculated with characteristic, permanent loads'),
        ],
        fog=[(11, 25, 'Influence depth'), (12, 26, 'Influence factor'), (34, 40, 'Oedometer modulus'), (35, 1, 'Additional settlement'), (50, 53, 'Superposition'), (13, 27, 'Isobar')],
        tev=[7, 10, 24],
    ),
    'vedekezes': dict(
        fig=(1, 'A és B eset: meddig ér a határmélység?', 'Cases A and B: where does the influence depth lie?'),
        leny=[0, 32, 35, 6],
        kep=[],
        szab=[3, 21, 24, 12],
        szam=[
            ('50–80 cm', 'a talajcsere szokásos vastagsága', 'usual thickness of soil replacement'),
            ('6–30 t · 10–30 m', 'dinamikus tömörítés: az ejtősúly tömege · az ejtés magassága', 'dynamic compaction: mass of the pounder · drop height'),
            ('6–8 m', 'a dinamikus tömörítés legnagyobb hatásmélysége', 'maximum effective depth of dynamic compaction'),
            ('2–2,5 m', 'ennél mélyebb sávalap már nem gazdaságos', 'a strip footing deeper than this is no longer economical'),
            ('≤ 5 m', 'a tömegstabilizáció szokásos mélysége', 'usual depth of mass stabilisation'),
            ('7–10 atm', 'cementbesajtolás nyomása (perforált csövek 50–100 cm-enként)', 'cement grouting pressure (perforated pipes every 50–100 cm)'),
        ],
        fog=[(22, 53, 'Waiting time'), (43, 20, 'Embedment'), (37, 50, 'Twofold effect'), (29, 13, 'Deep mixing'), (12, 21, 'Flexible service'), (34, 36, 'Oedometer modulus')],
        tev=[1, 14, 4],
    ),
    'kedvezotlen': dict(
        fig=(33, 'A javítási módszerek hatásmélysége', 'Effective depth of the improvement methods'),
        leny=[21, 1, 31, 12],
        kep=[],
        szab=[8, 23, 34, 39],
        szam=[
            ('> 100 kPa', 'ekkora is lehet a térfogatváltozó agyag duzzadási nyomása', 'the swelling pressure of expansive clay can exceed this'),
            ('2–2,5 m', 'a meteorológiai határmélység', 'depth of seasonal movement'),
            ('i_r > 0,01', 'roskadásveszélyes talaj (i_r = Δh/h, azaz 1 %)', 'soil at risk of collapse (i_r = Δh/h, i.e. 1 %)'),
            ('150–200 kPa', 'feltöltésen a talpfeszültség ne haladja meg', 'contact pressure on made ground should not exceed this'),
            ('2–4 m', 'ilyen vastag feltöltés tömöríthető ejtett döngölőlappal', 'thickness of made ground a dropped tamping plate can compact'),
            ('w > 50–70 %', 'a szerves talaj víztartalma (rostos tőzegnél akár 2000 %)', 'water content of organic soil (up to 2000 % for fibrous peat)'),
        ],
        fog=[(21, 25, 'Limited contact pressure'), (25, 42, 'Secondary compression'), (14, 19, 'Fresh fill'), (34, 39, 'Plasticity index'), (42, 35, 'Organic soil'), (46, 13, 'Displacement pile')],
        tev=[2, 13, 9],
    ),
    'hatasok': dict(
        fig=(31, 'Meddig ér a rezgés? – a hatászóna', 'How far does vibration reach? – the zone of influence'),
        leny=[7, 21, 34, 36],
        kep=[
            ('S(x) = S_{max}·e^{−x²/(2·i²)}', 'süllyedési teknő az alagút fölött (Gauss-görbe)', 'settlement trough above a tunnel (Gaussian curve)'),
            ('i = K·z_0', 'az inflexiós pont távolsága: K ≈ 0,5 agyagban, 0,25–0,35 homokban (z_0: az alagúttengely mélysége)', 'distance of the inflection point: K ≈ 0.5 in clay, 0.25–0.35 in sand (z_0: depth of the tunnel axis)'),
            ('i_{kr} = γ′/γ_w ≈ 1', 'kritikus hidraulikus gradiens felfelé áramlásnál', 'critical hydraulic gradient for upward flow', 'i_{cr} = γ′/γ_w ≈ 1'),
            ('r ≈ 3·D + L/2', 'a süllyedési kráter sugara laza homokba vert cölöp körül', 'radius of the settlement crater around a pile driven into loose sand'),
        ],
        szab=[5, 32],
        szam=[
            ('≤ 30 km', 'a földrengések döntő többségének fészekmélysége', 'focal depth of the vast majority of earthquakes'),
            ('≈ 32×', 'ennyivel több energia magnitúdó-egységenként (a kitérés 10×)', 'more energy per unit of magnitude (the amplitude is 10×)'),
            ('10 % / 50 év', 'a tervezési rengés valószínűsége (≈ 475 éves visszatérési idő)', 'probability of the design earthquake (return period ≈ 475 years)', '10 % / 50 years'),
            ('0,08–0,15 g', 'a hazai referencia-talajgyorsulás', 'reference ground acceleration in Hungary'),
            ('45° + φ/2', 'a szakadólap hajlása az üreg alsó sarkától a felszínig', 'inclination of the failure plane from the lower corner of the cavity to the surface'),
            ('0,8 m', 'a fagyhatár a hazai gyakorlatban általában', 'usual frost depth in Hungarian practice'),
        ],
        fog=[(27, 2, 'Critical gradient'), (16, 32, 'Rapid drawdown'), (37, 40, 'Settlement trough'), (13, 31, 'Quicksand'), (8, 15, 'Frost heave'), (28, 27, 'Magnitude')],
        tev=[3, 20, 35],
    ),
    'mely': dict(
        fig=(36, 'A mélyalapozás típusai egy terepmetszeten', 'Types of deep foundation in one ground section'),
        leny=[0, 7, 14, 19],
        kep=[
            ('σ_p = (z − t)·γ_b', 'zagynyomás a résben (t: a zagyszint mélysége, γ_b: a zagy térfogatsúlya)', 'slurry pressure in the trench (t: depth of the slurry level, γ_b: unit weight of the slurry)'),
            ('σ_v = (z − h)·γ_v', 'víznyomás (h: a talajvízszint mélysége)', 'water pressure (h: depth of the groundwater level)'),
            ('G + G_b − U > S + R_v', 'kútalap: a süllyedés feltétele (súly + ballaszt − felhajtóerő > köpenysúrlódás + a vágóél alatti ellenállás)', 'well foundation: condition of sinking (weight + ballast − buoyancy > skin friction + resistance under the cutting edge)'),
            ('p ≈ γ_v·h_v', 'keszon: a szükséges túlnyomás (h_v: a vágóél mélysége a vízszint alatt)', 'caisson: the air pressure needed (h_v: depth of the cutting edge below the water level)'),
        ],
        szab=[31, 36],
        szam=[
            ('≥ 2/3', 'álló cölöp: a teherbírás ekkora része csúcsellenállás (lebegő cölöpnél köpenymenti)', 'end-bearing pile: this share of the resistance is tip resistance (skin friction for a friction pile)'),
            ('> 80 cm', 'nagyátmérőjű cölöp – csak talajhelyettesítéssel készül', 'large-diameter pile – made by replacement only'),
            ('22–24 m', 'a CFA‑cölöp legnagyobb hossza (átmérő: 40–120 cm)', 'maximum length of a CFA pile (diameter: 40–120 cm)'),
            ('250–300 mm', 'a fúrt mikrocölöp legnagyobb átmérője (vert: 150 mm)', 'maximum diameter of a bored micropile (driven: 150 mm)'),
            ('350–400 bar', 'a jet-grouting injektálási nyomása', 'injection pressure of jet grouting'),
            ('1,03–1,12 g/cm³', 'a bentonitzagy sűrűsége', 'density of the bentonite slurry'),
        ],
        fog=[(3, 3, 'End-bearing pile'), (4, 4, 'Friction pile'), (5, 5, 'Mixed'), (22, 22, 'Tremie pipe'), (19, 19, 'Necking'), (39, 39, 'Caisson')],
        tev=[2, 17, 23],
    ),
    'munkater': dict(
        fig=(7, 'Mi tartja meg a falat?', 'What holds the wall?'),
        leny=[31, 4, 26, 2],
        kep=[
            ('m_0 = 4·c/(n·γ)·tg(45° + φ/2) − p/γ', 'szabadon megálló mélység (n: biztonsági tényező, általában 1,5–2; p: felszíni teher)', 'free-standing depth (n: safety factor, usually 1.5–2; p: surface load)'),
            ('p_h(z) = K_h·σ′_v(z) + u(z)', 'vízszintes nyomás a dúcolatra (drénezett állapot)', 'horizontal pressure on the shoring (drained state)'),
            ('p_{Ed} = 1,35·p_{h,G} + 1,5·p_{h,Q} ; N_{Ed} = p_{Ed}·s·h_t', 'tervezési nyomás és dúcerő (s: dúctávolság, h_t: a dúcra jutó magasság)', 'design pressure and strut force (s: strut spacing, h_t: height carried by the strut)'),
            ('σ_p = (z − t)·γ_b', 'zagynyomás a résben', 'slurry pressure in the trench'),
            ('γ_w·(H + t) ≤ 0,9·γ_c·t + R_d/a²', 'víz alatti alaplemez felúszása 1 m²-re (a: horgonyraszter)', 'uplift of an underwater base slab per m² (a: anchor grid)'),
        ],
        szab=[7, 33],
        szam=[
            ('0,5 · 1,0 · 2,0 m', 'ennél mélyebb árkot dúcolni kell: finomhomok · átmeneti talaj · kemény agyag', 'a deeper trench needs shoring: fine sand · intermediate soil · hard clay'),
            ('1,5–2,5 m', 'a berlini dúcolat acéltartóinak távolsága', 'spacing of the soldier piles of a Berlin wall'),
            ('80–90 %', 'a horgonyok előfeszítése a tervezett igénybevételhez képest (8–12 nap szilárdulás után)', 'prestress of the anchors relative to the design load (after 8–12 days of hardening)'),
            ('0,6–1,2·H', 'a talajszegek hossza (H: gödörmélység)', 'length of the soil nails (H: excavation depth)'),
            ('4–9 m', 'a talajhorgony befogott szakasza jellemzően', 'typical fixed length of a ground anchor'),
            ('0,5–1,4 MPa', 'az önszilárduló zagy 28 napos nyomószilárdsága', '28‑day compressive strength of self-hardening slurry'),
        ],
        fog=[(1, 0, 'active slip surface'), (4, 14, 'fixed length'), (46, 15, 'free length'), (21, 57, 'wale'), (54, 40, 'soil nail'), (55, 50, 'top-down')],
        tev=[14, 27, 41],
    ),
}
