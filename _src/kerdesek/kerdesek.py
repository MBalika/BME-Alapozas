# -*- coding: utf-8 -*-
"""Vizsgakérdések – a kérdésbank fejezetei.  A kérdések és a válaszok: k1.py … k7.py (KERDESEK listák, a kérdésbank sorrendjében).

FEJEZETEK: (a bank fejezetszáma, cím, rövid név a szűrőgombra, állomásszín, a fejezethez tartozó tananyag-appok, a bank első kérdésszáma)
  – a kérdésbank számozása fejezetenként nem mindig 1-től indul (a 4. fejezet 26-tól, az 5. fejezet 31-től): a bank számait mutatjuk.
A címekben a „|” lágy elválasztási hely.
ELIRAS: a kérdésbank elírásai, amelyeket a megjelenítéskor javítunk (a k*.py fájlokban a bank szövege áll betűre).
"""
FEJEZETEK = [
    (1, 'Talajfelderítés', 'Talajfelderítés', 2, ['talaj'], 1),
    (2, 'Síkalapok tervezése, teher|bírás|számítása, állékonyság- és stabilitás|vizsgálata', 'Síkalapok', 3, ['tervezes', 'teherbiras', 'allekonysag'], 1),
    (3, 'Síkalapok feszültség- és süllyedés|számítása', 'Süllyedés', 5, ['sullyedes', 'vedekezes'], 1),
    (4, 'Síkalapokat érő hatások', 'Hatások', 7, ['hatasok'], 26),
    (5, 'Alapozás kedvezőtlen altalajon', 'Kedvezőtlen altalaj', 6, ['kedvezotlen'], 31),
    (6, 'Mélyalapozás', 'Mélyalapozás', 8, ['mely'], 1),
    (7, 'Munkatér határolás', 'Munkatér', 9, ['munkater'], 1),
]
ELIRAS = [('veselkedés', 'viselkedés'), ('játszathatnak', 'játszhatnak'), ('fa-és', 'fa- és'), ('(m0)', '(m_0)')]
