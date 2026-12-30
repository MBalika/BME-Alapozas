# -*- coding: utf-8 -*-
"""„Ne keverd össze!” – a fogalompárok ábrái: saját rajzú, színes, mozgó SVG-jelenetek (240 × 180 egység).

Minden jelenet egy függvény: név(en) → az <svg> belseje. A színek CSS-változók (parok.css: .fg …), így a sötét témát
is követik; a kiemelés (.hl, .hf, .ha) a pár oldalának színe (A narancs, B ibolya). A mozgás CSS-animáció (an-…),
tehát a DOM nem változik. Feliratként csak jel és szám áll az ábrán (a szöveg az ábra alatti feliratban van);
az alsó index valódi (x_y, x_{yz}). A betonalaptest teteje mindig vízszintes, a szakadólap a fal aljától indul,
a horgonyok távolsága arányos, a spirál menetei talajjal teltek.
"""
import math, random, re

W, H = 240, 180


def n(v):
    return ('%.1f' % v).rstrip('0').rstrip('.')


def rect(x, y, w, h, c, rx=0, x_=''):
    return '<rect class="%s" x="%s" y="%s" width="%s" height="%s"%s%s/>' % (c, n(x), n(y), n(w), n(h), ' rx="%s"' % n(rx) if rx else '', x_)


def path(d, c, x_=''):
    return '<path class="%s" d="%s"%s/>' % (c, d, x_)


def line(x1, y1, x2, y2, c):
    return '<line class="%s" x1="%s" y1="%s" x2="%s" y2="%s"/>' % (c, n(x1), n(y1), n(x2), n(y2))


def circ(x, y, r, c):
    return '<circle class="%s" cx="%s" cy="%s" r="%s"/>' % (c, n(x), n(y), n(r))


def poly(pts, c, x_=''):
    return '<polygon class="%s" points="%s"%s/>' % (c, ' '.join('%s,%s' % (n(x), n(y)) for x, y in pts), x_)


def pline(pts, c):
    return '<polyline class="%s" points="%s"/>' % (c, ' '.join('%s,%s' % (n(x), n(y)) for x, y in pts))


def g(inner, c='', x_=''):
    return '<g%s%s>%s</g>' % (' class="%s"' % c if c else '', x_, inner)


def text(x, y, s, c='t', a='middle'):
    out, pos, down = '', 0, False
    for m in re.finditer(r'_(\{[^}]+\}|\w)', s):
        pre = s[pos:m.start()]
        if pre: out += ('<tspan dy="-4">%s</tspan>' % pre) if down else pre; down = False
        out += '<tspan class="sb" dy="%s">%s</tspan>' % ('0' if down else '4', m.group(1).strip('{}')); down = True; pos = m.end()
    rest = s[pos:]
    if rest: out += ('<tspan dy="-4">%s</tspan>' % rest) if down else rest
    return '<text class="%s" x="%s" y="%s" text-anchor="%s">%s</text>' % (c, n(x), n(y), a, out)


HEAD = {'hl': 'hf', 'k': 'kf', 'k2': 'kf', 'mu': 'muf', 'wl': 'wlf'}


def arrow(x1, y1, x2, y2, c='hl', hw=4, hl=7.5):
    """vonal + kitöltött nyílhegy a (x2, y2) végén"""
    L = math.hypot(x2 - x1, y2 - y1) or 1; ux, uy = (x2 - x1) / L, (y2 - y1) / L
    bx, by = x2 - ux * hl, y2 - uy * hl
    return line(x1, y1, bx, by, c) + poly([(x2, y2), (bx - uy * hw, by + ux * hw), (bx + uy * hw, by - ux * hw)], HEAD.get(c.split()[0], 'kf'))


def barrow(x, y_tail, y_tip, w, c):
    """függőleges, tömör nyíl"""
    s = 1 if y_tip > y_tail else -1; hh = w * 0.62
    return poly([(x - w * .28, y_tail), (x + w * .28, y_tail), (x + w * .28, y_tip - s * hh), (x + w / 2, y_tip - s * hh), (x, y_tip), (x - w / 2, y_tip - s * hh), (x - w * .28, y_tip - s * hh)], c)


def sbox(x, y, w, h, k):
    """talajtömb: szín + minta"""
    return rect(x, y, w, h, 's-' + k) + rect(x, y, w, h, 'pp', x_=' fill="url(#pp-%s)"' % k)


def spoly(pts, k):
    return poly(pts, 's-' + k) + poly(pts, 'pp', x_=' fill="url(#pp-%s)"' % k)


def soil(y0, y1, k, x0=0, x1=W):
    return sbox(x0, y0, x1 - x0, y1 - y0, k)


def surf(y, x0=0, x1=W):
    return line(x0, y, x1, y, 'k')


def wmark(x, y, c='wl'):
    return poly([(x - 5, y - 8), (x + 5, y - 8), (x, y)], HEAD.get(c, 'wlf')) + line(x - 6, y + 3, x + 6, y + 3, c) + line(x - 3, y + 6, x + 3, y + 6, c)


def water(y, x0=0, x1=W, y1=H, mark=None):
    o = rect(x0, y, x1 - x0, y1 - y, 'wf') + line(x0, y, x1, y, 'wl')
    return o + (wmark(mark, y) if mark is not None else '')


def box3(x, y, w, h, dx, dy, c, soil_k=None):
    """ferde vetítésű hasáb: homlok-, felső és oldallap"""
    top = [(x, y), (x + w, y), (x + w + dx, y + dy), (x + dx, y + dy)]
    side = [(x + w, y), (x + w + dx, y + dy), (x + w + dx, y + h + dy), (x + w, y + h)]
    if soil_k:
        return spoly(top, soil_k) + poly(top, 'lt') + spoly(side, soil_k) + poly(side, 'dk') + sbox(x, y, w, h, soil_k) + poly(top, 'k0') + poly(side, 'k0') + rect(x, y, w, h, 'k0')
    return poly(top, c) + poly(top, 'lt') + poly(side, c) + poly(side, 'dk') + rect(x, y, w, h, c)


def house(x, y, w, h, c='bd'):
    """kis ház: y a fal alja"""
    o = rect(x, y - h, w, h, c) + poly([(x - 6, y - h), (x + w / 2, y - h - h * .5), (x + w + 6, y - h)], 'roof')
    o += rect(x + w * .16, y - h * .72, w * .24, h * .34, 'win') + rect(x + w * .6, y - h * .6, w * .22, h * .6, 'door')
    return o


def block(x, y, w, h):
    """emeletes épület ablakokkal: y a teteje"""
    o = rect(x, y, w, h, 'bd')
    cols = max(2, int(w // 20)); rows = max(2, int(h // 22)); cw = w / cols; rh = h / rows
    for i in range(cols):
        for j in range(rows):
            o += rect(x + i * cw + cw * .28, y + j * rh + rh * .26, cw * .44, rh * .44, 'win')
    return o


def sun(x, y):
    o = circ(x, y, 9, 'sunf')
    for i in range(8):
        a = i * math.pi / 4; o += line(x + 12 * math.cos(a), y + 12 * math.sin(a), x + 17 * math.cos(a), y + 17 * math.sin(a), 'sun')
    return o


def cloud(x, y, rain=True):
    o = path('M%s %s a9 9 0 0 1 4 -17 a11 11 0 0 1 21 -3 a8 8 0 0 1 9 20 z' % (n(x - 16), n(y + 8)), 'cloud')
    if rain:
        for i in range(3): o += line(x - 8 + i * 9, y + 13, x - 11 + i * 9, y + 22, 'wl an-rain')
    return o


def clock(x, y, frac=0):
    o = circ(x, y, 13, 'clk')
    if frac:
        a = 2 * math.pi * frac - math.pi / 2
        o += path('M%s %s L%s %s A11 11 0 %d 1 %s %s Z' % (n(x), n(y), n(x), n(y - 11), 1 if frac > .5 else 0, n(x + 11 * math.cos(a)), n(y + 11 * math.sin(a))), 'ha2')
        o += line(x, y, x + 9 * math.cos(a), y + 9 * math.sin(a), 'k')
    o += line(x, y, x, y - 9, 'k') + circ(x, y, 1.6, 'kf')
    return o


def crane(x, y, tipx, tipy):
    """lánctalpas daru: y a terepszint; a fülkében a kezelő"""
    o = line(x - 10, y - 26, tipx, tipy, 'boom')
    o += rect(x - 24, y - 10, 48, 10, 'kf', rx=5) + rect(x - 20, y - 26, 40, 16, 'mach', rx=2)
    o += rect(x - 2, y - 42, 20, 17, 'mach', rx=2) + rect(x + 3, y - 39, 11, 9, 'win') + circ(x + 8.5, y - 34, 2.7, 'kf')
    return o


def star(cx, cy, r1, r2, k, c):
    pts = []
    for i in range(k * 2):
        a = i * math.pi / k - math.pi / 2; r = r1 if i % 2 == 0 else r2; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return poly(pts, c)


def zig(pts, c):
    return pline(pts, c)


# ------------------------------------------------------------------ 2 · Talajfelderítés
def zavart(en):
    rnd = random.Random(7); o = line(26, 154, 214, 154, 'k')
    bag = 'M86 46 C62 82 54 122 62 142 Q66 154 84 154 H156 Q174 154 178 142 C186 122 178 82 154 46 Z'
    o += path(bag, 'bagf')
    for i in range(34):
        y = rnd.uniform(86, 146); hw = 40 + (y - 86) * .1; x = 120 + rnd.uniform(-hw, hw)
        o += circ(x, y, rnd.uniform(5, 9), ('s-sand', 's-clay', 's-soft', 's-grav', 's-clay')[i % 5] + ' k0')
    o += path(bag, 'bag') + poly([(100, 46), (140, 46), (133, 30), (107, 30)], 'bag') + rect(102, 42, 36, 7, 'hf', rx=3.5)
    o += path('M98 110 q10 -16 24 -4 q12 10 22 -6', 'hl') + poly([(146, 96), (139, 105), (149, 107)], 'hf')
    return o


def zavartalan(en):
    x, y, w, h = 90, 30, 60, 116; o = line(26, 154, 214, 154, 'k'); yy = y
    for k, t in (('sand', 28), ('clay', 24), ('soft', 18), ('sand', 22), ('clay', 24)):
        o += sbox(x + 6, yy, w - 12, t, k) + line(x + 6, yy, x + w - 6, yy, 'k2'); yy += t
    o += rect(x, y, 6, h, 'st') + rect(x + w - 6, y, 6, h, 'st')
    o += rect(x - 5, y - 9, w + 10, 10, 'hf', rx=3) + rect(x - 5, y + h - 1, w + 10, 10, 'hf', rx=3)
    o += line(168, 40, 168, 140, 'mu') + line(164, 40, 172, 40, 'mu') + line(164, 140, 172, 140, 'mu')
    return o


def _furas(mode):
    o = soil(56, 122, 'clay') + soil(122, H, 'sand') + rect(0, 122, W, H - 122, 'wf') + surf(56)
    o += rect(112, 56, 16, 80, 'wh') + line(112, 56, 112, 136, 'k') + line(128, 56, 128, 136, 'k')
    if mode == 'a':
        o += line(120, 12, 94, 56, 'k') + line(120, 12, 146, 56, 'k') + rect(118.5, 12, 3, 116, 'st') + poly([(115, 126), (125, 126), (120, 136)], 'kf')
        o += rect(113, 124, 14, 12, 'wf2') + line(128, 122, 206, 122, 'hl da') + wmark(170, 122, 'hl') + clock(202, 28, 0)
    else:
        o += rect(113, 84, 14, 52, 'wf2') + line(128, 84, 206, 84, 'hl da') + wmark(170, 84, 'hl')
        o += line(128, 122, 206, 122, 'mu da') + arrow(150, 120, 150, 90, 'hl') + clock(202, 28, .36)
    return o


def megutott(en): return _furas('a')
def nyugalmi(en): return _furas('b')


def cpt(en):
    o = soil(50, 110, 'sand') + soil(110, H, 'clay') + surf(50)
    o += rect(96, 32, 48, 14, 'mach', rx=2) + rect(98, 46, 6, 4, 'kf') + rect(136, 46, 6, 4, 'kf') + rect(118, 32, 4, 108, 'st') + poly([(115, 140), (125, 140), (120, 152)], 'kf')
    o += g(barrow(120, 4, 30, 26, 'hf'), 'an-push') + text(60, 26, '2 cm/s', 'th')
    o += line(176, 56, 176, 172, 'k2') + line(176, 56, 226, 56, 'k2')
    o += pline([(197, 58), (206, 70), (199, 84), (212, 98), (202, 108), (185, 114), (183, 130), (187, 148), (184, 170)], 'hl')
    o += text(218, 138, 'q_c', 'th')
    return o


def dph(en):
    o = soil(50, 110, 'sand') + soil(110, H, 'clay') + surf(50)
    o += rect(119, 4, 2, 40, 'kf') + rect(110, 42, 20, 6, 'st') + rect(118, 48, 4, 92, 'st') + poly([(114, 140), (126, 140), (120, 152)], 'kf')
    o += g(rect(104, 12, 32, 20, 'hf', rx=2), 'an-hammer') + text(60, 28, '50 kg', 'th')
    o += line(176, 56, 176, 172, 'k2') + line(176, 56, 226, 56, 'k2')
    for i, L in enumerate((24, 31, 26, 34, 11, 8, 10, 9)):
        o += rect(176, 59 + i * 14, L, 10, 'hf')
    o += text(216, 138, 'N_{20}', 'th')
    return o


# ------------------------------------------------------------------ 3 · Síkalapok tervezése
def _sav(mode):
    dx, dy = 104, -46
    o = box3(18, 134, 100, 32, dx, dy, '', 'sand')
    if mode == 'a':
        o += box3(40, 116, 56, 18, dx, dy, 'cc') + box3(56, 62, 24, 54, dx, dy, 'bd hlo')
    else:
        o += box3(44, 108, 48, 26, dx, dy, 'cc')
        for t in (.84, .47, .1):
            o += box3(59 + dx * t, 108 + dy * t - 46, 18, 46, dx * .1, dy * .1, 'bd hlo')
    return o


def savalap(en): return _sav('a')
def szalagalap(en): return _sav('b')


def merev(en):
    o = soil(92, H, 'sand') + surf(92)
    o += poly([(60, 92), (180, 92), (180, 124), (60, 124)], 'ha')
    for x in range(72, 180, 19): o += arrow(x, 122, x, 95, 'hl', 3, 6)
    o += line(60, 124, 180, 124, 'hl') + rect(60, 58, 120, 34, 'cc') + rect(78, 32, 14, 26, 'cc') + rect(148, 32, 14, 26, 'cc')
    o += arrow(85, 6, 85, 30, 'k') + arrow(155, 6, 155, 30, 'k')
    return o


def hajlekony(en):
    gf = lambda x: math.exp(-((x - 85) / 22.0) ** 2) + math.exp(-((x - 155) / 22.0) ** 2)
    xs = list(range(30, 211, 6)); top = [(x, 79 + 6 * gf(x)) for x in xs]; bot = [(x, y + 9) for x, y in top]
    pr = [(x, y + 6 + 26 * gf(x)) for x, y in bot]
    o = soil(88, H, 'sand') + poly(bot + pr[::-1], 'ha') + pline(pr, 'hl')
    for x in (42, 62, 85, 104, 120, 136, 155, 178, 198):
        yb = 88 + 6 * gf(x); o += arrow(x, yb + 4 + 26 * gf(x), x, yb + 1, 'hl', 3, 6)
    o += poly(top + bot[::-1], 'cc')
    for cx in (85, 155): o += rect(cx - 7, 53 + 6, 14, 26, 'cc') + arrow(cx, 28, cx, 57, 'k')
    return o


def _hatar(mode):
    o = soil(110, H, 'clay')
    b = rect(84, 104, 72, 12, 'cc') + block(92, 30, 56, 74)
    if mode == 'a':
        o += path('M162 110 Q188 92 216 110 Z', 's-clay') + path('M162 110 Q188 92 216 110', 'k') + line(0, 110, 80, 110, 'k') + line(216, 110, W, 110, 'k')
        o += g(b, '', ' transform="rotate(15 156 116) translate(2 8)"')
        o += path('M70 116 Q118 184 206 112', 'hl') + poly([(210, 106), (198, 108), (206, 118)], 'hf')
    else:
        o += surf(110) + rect(92, 23, 56, 74, 'mu da nf') + g(b, '', ' transform="translate(0 7)"')
        o += zig([(100, 50), (109, 60), (104, 68), (115, 82)], 'hl') + zig([(141, 66), (132, 76), (137, 86), (126, 98)], 'hl')
        o += line(152, 23, 176, 23, 'mu') + line(152, 37, 176, 37, 'mu') + arrow(168, 8, 168, 22, 'hl', 3.4, 6) + arrow(168, 52, 168, 38, 'hl', 3.4, 6) + text(190, 35, 's', 'th')
    return o


def uls(en): return _hatar('a')
def sls(en): return _hatar('b')


# ------------------------------------------------------------------ 3b · Teherbírás
def _dren(mode):
    k = 'sand' if mode == 'a' else 'clay'
    o = soil(70, H, k) + water(86, mark=24) + surf(70)
    if mode == 'a':
        for d, p in (('M98 94 Q70 112 36 106', [(28, 105), (39, 100), (38, 111)]), ('M142 94 Q170 112 204 106', [(212, 105), (201, 100), (202, 111)]),
                     ('M110 98 Q102 138 72 152', [(64, 156), (71, 146), (77, 156)]), ('M130 98 Q138 138 168 152', [(176, 156), (169, 146), (163, 156)])):
            o += path(d, 'wl2 an-flow') + poly(p, 'wlf')
        o += text(120, 172, 'Δu ≈ 0', 'th') + text(40, 42, 'c′, φ′', 'th')
    else:
        rnd = random.Random(3)
        for i in range(11):
            o += circ(120 + rnd.uniform(-34, 34), 104 + rnd.uniform(-10, 26), rnd.uniform(4, 7), 'wf2 an-pulse', )
        o += rect(190, 18, 8, 104, 'wh') + rect(190, 30, 8, 92, 'wf2 an-fill') + line(190, 18, 190, 122, 'k2') + line(198, 18, 198, 122, 'k2')
        o += text(120, 172, 'Δu ≈ Δσ', 'th') + text(40, 42, 'c_u', 'th')
    o += rect(86, 56, 68, 22, 'cc') + rect(112, 26, 16, 30, 'cc') + arrow(120, 2, 120, 24, 'k')
    return o


def drenezett(en): return _dren('a')
def drenezetlen(en): return _dren('b')


def _ell(mode):
    o = soil(64, H, 'sand') + surf(64)
    o += path('M120 106 Q172 132 216 64', 'mu da') + path('M120 106 Q68 132 24 64', 'mu da') + poly([(84, 72), (156, 72), (120, 106)], 'k2 nf')
    if mode == 'a':
        o += barrow(120, 174, 76, 40, 'hf') + text(120, 150, 'R_k', 'tw')
    else:
        o += barrow(120, 174, 76, 40, 'mu da nf') + barrow(120, 140, 76, 40, 'hf') + text(120, 122, 'R_d', 'tw') + text(190, 126, '÷ γ_R', 'th')
        o += arrow(120, 0, 120, 20, 'k') + text(146, 16, 'V_d', 't')
    o += rect(84, 50, 72, 22, 'cc') + rect(112, 22, 16, 28, 'cc')
    return o


def rk(en): return _ell('a')
def rd(en): return _ell('b')


# ------------------------------------------------------------------ 4 · Állékonyság
def _stab(mode):
    o = soil(124, H, 'sand') + surf(124) + rect(96, 60, 48, 64, 'mu da nf')
    if mode == 'a':
        o += g(rect(96, 60, 48, 64, 'cc'), 'an-slide') + arrow(52, 84, 94, 84, 'k') + text(66, 76, 'H_d', 't')
        o += arrow(150, 134, 108, 134, 'hl') + arrow(150, 146, 108, 146, 'hl') + text(182, 144, 'R_d', 'th')
    else:
        o += g(rect(96, 60, 48, 64, 'cc'), 'an-tip', ' style="transform-origin:144px 124px"') + arrow(52, 72, 94, 72, 'k')
        o += circ(144, 124, 4.5, 'hf') + path('M88 46 A46 46 0 0 1 160 40', 'hl') + poly([(167, 46), (155, 44), (162, 34)], 'hf') + text(128, 22, 'M_{dst}', 'th')
    return o


def elcsuszas(en): return _stab('a')
def felborulas(en): return _stab('b')


def feluszas(en):
    o = soil(50, H, 'sand') + water(66, mark=22) + surf(50) + rect(70, 72, 100, 62, 'mu da nf')
    o += g(rect(70, 72, 100, 62, 'cc') + rect(79, 81, 82, 44, 'wh'), 'an-up')
    for x in range(82, 170, 19): o += arrow(x, 166, x, 140, 'hl')
    o += text(206, 158, 'V_{dst}', 'th')
    return o


def hyd(en):
    o = spoly([(0, 44), (114, 44), (114, H), (0, H)], 'sand') + spoly([(114, 104), (W, 104), (W, H), (114, H)], 'sand')
    o += rect(0, 58, 114, H - 58, 'wf') + rect(114, 104, W - 114, H - 104, 'wf') + line(0, 58, 114, 58, 'wl') + wmark(34, 58) + line(120, 104, W, 104, 'wl')
    o += line(0, 44, 114, 44, 'k') + line(120, 104, W, 104, 'k2')
    for d in ('M84 68 C86 132 102 160 117 160 C132 160 138 140 138 112', 'M54 68 C54 150 98 172 118 172 C144 172 158 150 158 112', 'M24 68 C22 172 110 180 132 178 C170 176 182 150 182 112'):
        o += path(d, 'wl2 an-flow')
    for x in (138, 158, 182): o += arrow(x, 122, x, 106, 'hl', 4.5, 8)
    for i, x in enumerate((132, 146, 152, 166, 176)): o += circ(x, 100 - (i % 2) * 3, 2.6, 's-sand k0 an-rise')
    o += rect(114, 26, 6, 124, 'st')
    return o


def _fold(mode):
    o = spoly([(130, 50), (W, 50), (W, H), (130, H)], 'sand') + spoly([(0, 100), (130, 100), (130, H), (0, H)], 'sand')
    o += line(130, 50, W, 50, 'k') + line(0, 100, 118, 100, 'k')
    act, pas = [(130, 150), (130, 50), (188, 50)], [(118, 150), (118, 100), (31, 100)]
    if mode == 'a':
        o += poly(act, 'ha') + line(130, 150, 188, 50, 'hl') + poly(pas, 'mu da nf')
        for y in (64, 84, 104, 124, 144): L = 8 + (y - 50) * .26; o += arrow(132 + L + 8, y, 131, y, 'hl', 3.4, 6.5)
        o += text(208, 96, 'K_a', 'th')
    else:
        o += poly(pas, 'ha') + line(118, 150, 31, 100, 'hl') + poly(act, 'mu da nf')
        for y in (108, 122, 136, 148): L = 14 + (y - 100) * .62; o += arrow(116 - L - 6, y, 117, y, 'hl', 3.6, 7)
        o += text(40, 150, 'K_p', 'th')
    o += rect(118, 34, 12, 116, 'cc') + arrow(132, 22, 106, 22, 'k')
    return o


def aktiv(en): return _fold('a')
def passziv(en): return _fold('b')


# ------------------------------------------------------------------ 5 · Süllyedés
def _talp(mode, en):
    o = soil(44, H, 'sand') + sbox(84, 44, 72, 30, 'fill') + surf(44)
    if mode == 'a':
        o += rect(84, 96, 72, 46, 'ha')
        for x in range(92, 156, 14): o += arrow(x, 99, x, 140, 'hl', 3.4, 6.5)
        o += text(200, 124, 'σ_{base}' if en else 'σ_{talp}', 'th')
    else:
        o += rect(84, 96, 72, 17, 'gh') + rect(84, 113, 72, 29, 'ha') + line(84, 113, 156, 113, 'k2')
        for x in range(92, 156, 14): o += arrow(x, 116, x, 140, 'hl', 3.4, 6.5)
        o += text(46, 110, 'σ_g', 't') + text(200, 134, 'σ_{z,0}', 'th') + line(64, 105, 82, 105, 'mu')
        o += line(22, 44, 22, 96, 'mu') + line(18, 44, 26, 44, 'mu') + line(18, 96, 26, 96, 'mu')
    o += rect(84, 74, 72, 22, 'cc') + rect(110, 16, 20, 58, 'cc')
    return o


def talpfesz(en): return _talp('a', en)
def tobbletfesz(en): return _talp('b', en)


def _epulet():
    return rect(54, 36, 132, 9, 'roof') + block(60, 45, 120, 70) + rect(60, 115, 26, 14, 'cc') + rect(154, 115, 26, 14, 'cc')


def abszolut(en):
    o = soil(128, H, 'clay') + surf(128) + rect(60, 45, 120, 70, 'mu da nf') + rect(54, 36, 132, 9, 'mu da nf')
    o += g(_epulet(), '', ' transform="translate(0 12)"')
    for x in (36, 204): o += arrow(x, 30, x, 47, 'hl')
    o += text(22, 44, 's', 'th') + text(218, 44, 's', 'th')
    o += path('M240 140 H200 l-7 11 h-13', 'pipe') + circ(196, 146, 7, 'hl nf')
    return o


def kulonbseg(en):
    o = soil(128, H, 'clay') + surf(128) + rect(60, 45, 120, 70, 'mu da nf') + rect(54, 36, 132, 9, 'mu da nf')
    o += g(_epulet(), '', ' transform="translate(60 2) skewY(6.4) translate(-60 0)"')
    o += zig([(112, 60), (121, 72), (115, 82), (126, 96), (120, 106)], 'hl') + zig([(138, 66), (146, 78), (141, 88), (150, 100)], 'hl')
    o += line(186, 117, 222, 117, 'mu') + line(186, 131, 222, 131, 'mu') + arrow(212, 102, 212, 116, 'hl', 3.4, 6) + arrow(212, 146, 212, 132, 'hl', 3.4, 6) + text(214, 96, 'Δs', 'th')
    return o


def jaky(en):
    o = soil(40, H, 'sand') + surf(40)
    o += poly([(120, 48), (178, 48), (120, 156)], 'ha') + line(178, 48, 120, 156, 'hl') + line(120, 48, 120, 172, 'k2 da')
    for y in (58, 78, 98, 118, 138): L = 58 * (156 - y) / 108.0; o += arrow(121, y, 120 + L, y, 'hl', 3, 6)
    o += line(52, 156, 206, 156, 'hl da') + text(222, 161, 'm_0', 'th') + text(206, 64, 'σ_{z,0}', 'th')
    o += rect(96, 22, 48, 26, 'cc') + rect(112, 2, 16, 20, 'cc')
    return o


def kogler(en):
    o = soil(40, H, 'sand') + surf(40) + poly([(96, 48), (144, 48), (240, 144), (240, H), (0, H), (0, 144)], 'ha2')
    o += line(96, 48, 0, 144, 'hl da') + line(144, 48, 240, 144, 'hl da')
    for z in (0, 32, 64, 96):
        y = 48 + z; x0, x1 = 96 - z, 144 + z; L = 26 * 48.0 / (48 + 2 * z)
        o += rect(x0, y, x1 - x0, L, 'ha') + line(x0, y, x1, y, 'hl')
        k = max(3, int((x1 - x0) // 22))
        for i in range(k): o += line(x0 + (i + .5) * (x1 - x0) / k, y, x0 + (i + .5) * (x1 - x0) / k, y + L, 'hl t1')
    o += line(144, 48, 144, 80, 'k2 da') + path('M144 74 A26 26 0 0 0 162.4 66.4', 'k2') + text(160, 92, 'α', 'th')
    o += rect(96, 22, 48, 26, 'cc') + rect(112, 2, 16, 20, 'cc')
    return o


# ------------------------------------------------------------------ 5b · Védekezés
def vibro(en):
    o = soil(70, H, 'sand') + sbox(136, 70, 28, 88, 'grav') + surf(70) + crane(46, 70, 150, 6) + line(150, 6, 150, 98, 'k2')
    for d in ('M130 122 q-9 14 0 28', 'M121 116 q-13 20 0 40', 'M170 122 q9 14 0 28', 'M179 116 q13 20 0 40'): o += path(d, 'hl an-pulse')
    o += g(rect(143, 96, 14, 58, 'st hlo', rx=7), 'an-shake')
    return o


def dinamikus(en):
    o = soil(70, H, 'sand') + path('M0 70 H138 q22 9 44 0 H240', 'k') + crane(46, 70, 160, 4) + line(160, 4, 160, 18, 'k2')
    for d in ('M134 86 q26 15 52 0', 'M124 100 q36 22 72 0', 'M114 116 q46 28 92 0'): o += path(d, 'hl an-pulse')
    o += g(rect(143, 18, 34, 20, 'hf', rx=2) + line(152, 18, 160, 10, 'k2') + line(168, 18, 160, 10, 'k2'), 'an-drop')
    return o


# ------------------------------------------------------------------ 6 · Kedvezőtlen altalaj
def roskadas(en):
    o = soil(96, H, 'loess') + path('M40 112 q44 -14 86 2 q14 22 -8 40 q-44 16 -82 -4 q-12 -20 4 -38 z', 'wf') + surf(96)
    o += rect(0, 108, 56, 7, 'pipe2') + line(0, 108, 56, 108, 'k2') + line(0, 115, 56, 115, 'k2')
    for i, (x, y) in enumerate(((60, 114), (66, 122), (58, 128))): o += circ(x, y, 2.6, 'wf2 an-rise2')
    o += g(rect(98, 96, 16, 10, 'cc') + rect(160, 96, 16, 10, 'cc') + house(96, 96, 80, 44), '', ' transform="rotate(-6 176 100)"')
    o += arrow(78, 52, 78, 88, 'hl', 5, 9) + text(56, 66, '1×', 'th')
    return o


def agyag(en):
    o = soil(100, H, 'clay') + surf(100)
    for x, d in ((22, 20), (48, 14), (176, 16), (204, 22), (226, 12)): o += zig([(x, 100), (x + 3, 100 + d * .4), (x - 2, 100 + d * .7), (x + 1, 100 + d)], 'k2')
    o += sun(34, 30) + cloud(204, 28)
    o += g(rect(86, 100, 14, 12, 'cc') + rect(140, 100, 14, 12, 'cc') + house(84, 100, 72, 40), 'an-breathe')
    o += arrow(176, 72, 176, 52, 'hl') + arrow(176, 72, 176, 92, 'hl')
    return o


def fesz_hm(en):
    o = soil(48, H, 'sand') + surf(48)
    o += poly([(120, 56), (166, 56), (120, 146)], 'ha') + line(166, 56, 120, 146, 'hl') + line(120, 56, 120, 160, 'k2 da')
    for y in (66, 86, 106, 126): L = 46 * (146 - y) / 90.0; o += arrow(121, y, 120 + L, y, 'hl', 3, 6)
    o += line(36, 146, 204, 146, 'hl da') + arrow(60, 100, 60, 58, 'hl', 3.6, 7) + arrow(60, 100, 60, 144, 'hl', 3.6, 7) + text(38, 106, 'm_0', 'th')
    o += rect(100, 42, 40, 14, 'cc') + house(94, 42, 52, 26)
    return o


def met_hm(en):
    o = soil(48, H, 'clay') + rect(0, 48, W, 58, 'ha') + surf(48)
    for x, d in ((20, 26), (58, 18), (182, 22), (220, 28)): o += zig([(x, 48), (x + 3, 48 + d * .4), (x - 2, 48 + d * .7), (x + 1, 48 + d)], 'k2')
    o += sun(30, 22) + cloud(210, 18) + line(0, 106, W, 106, 'hl da')
    o += arrow(72, 77, 72, 51, 'hl', 3.6, 7) + arrow(72, 77, 72, 104, 'hl', 3.6, 7) + text(196, 126, '2–2.5 m' if en else '2–2,5 m', 'th')
    o += rect(98, 48, 10, 62, 'cc') + rect(132, 48, 10, 62, 'cc') + house(96, 48, 48, 26)
    return o


# ------------------------------------------------------------------ 7 · Hatások
def _renges(mode):
    fx, fy = 120, 134
    o = soil(58, 102, 'clay') + soil(102, H, 'rock')
    wave = 'hl an-wave' if mode == 'int' else 'mu'
    for r in (26, 48, 70): o += circ(fx, fy, r, wave + ' nf')
    o += rect(0, 0, W, 58, 'bgf') + surf(58) + line(152, 178, 84, 86, 'k2')
    for x, cr in ((40, 0), (120, 3), (200, 1)):
        o += house(x - 12, 58, 24, 17)
        if mode == 'int':
            for i in range(cr): o += zig([(x - 9 + i * 7, 43), (x - 6 + i * 7, 49), (x - 9 + i * 7, 55)], 'hl t1')
    if mode == 'mag':
        o += g(star(fx, fy, 20, 9, 8, 'hf'), 'an-pulse2') + rect(152, 118, 62, 30, 'hf', rx=15) + text(183, 139, 'M 6', 'tw')
    elif mode == 'int':
        o += star(fx, fy, 14, 6, 8, 'muf') + text(40, 24, 'IV', 'th') + text(120, 24, 'VIII', 'th') + text(200, 24, 'VI', 'th')
    elif mode == 'hipo':
        o += line(fx, fy, fx, 58, 'mu da') + circ(fx, 58, 5, 'muf') + g(star(fx, fy, 20, 9, 8, 'hf'), 'an-pulse2') + arrow(178, 150, 146, 138, 'hl')
    else:
        o += star(fx, fy, 14, 6, 8, 'muf') + line(fx, fy, fx, 58, 'hl da') + g(circ(fx, 58, 12, 'hl nf'), 'an-pulse2') + circ(fx, 58, 6, 'hf') + arrow(fx, 110, fx, 76, 'hl')
    return o


def magnitudo(en): return _renges('mag')
def intenzitas(en): return _renges('int')
def hipo(en): return _renges('hipo')
def epi(en): return _renges('epi')


def buzgar(en):
    o = soil(110, 124, 'clay') + soil(124, H, 'sand') + rect(0, 124, W, H - 124, 'wf')
    o += poly([(0, 74), (84, 74), (60, 110), (0, 110)], 'wf3') + line(0, 74, 84, 74, 'wl') + wmark(22, 74)
    o += spoly([(60, 110), (92, 62), (124, 62), (156, 110)], 'clay') + poly([(60, 110), (92, 62), (124, 62), (156, 110)], 'k nf') + line(156, 110, W, 110, 'k')
    for d in ('M30 114 C44 156 150 164 196 130', 'M12 114 C30 178 176 178 204 132'): o += path(d, 'wl2 an-flow')
    o += rect(196, 108, 8, 18, 's-sand') + poly([(182, 110), (200, 96), (218, 110)], 's-sand k')
    for i, x in enumerate((195, 200, 205)): o += circ(x, 92 - (i % 2) * 4, 2.6, 'wf2 an-rise')
    o += arrow(200, 160, 200, 132, 'hl', 4.5, 8) + text(200, 64, 'i ≥ i_{cr}' if en else 'i ≥ i_{kr}', 'th')
    return o


def folyosodas(en):
    o = g(g(block(96, 30, 48, 74), 'an-shake'), '', ' transform="translate(0 6) rotate(9 120 96)"') + soil(84, H, 'sand') + water(92, mark=24) + surf(84)
    for x in (56, 190): o += poly([(x - 12, 84), (x, 74), (x + 12, 84)], 's-sand k') + line(x, 74, x, 64, 'wl2')
    o += zig([(14, 158), (28, 146), (44, 170), (60, 146), (76, 170), (92, 146), (108, 170), (124, 146), (140, 170), (156, 146), (172, 170), (188, 146), (204, 170), (218, 158)], 'hl an-wave')
    o += text(190, 128, 'σ′ → 0', 'th')
    return o


# ------------------------------------------------------------------ 8 · Mélyalapozások
def _colop(mode):
    if mode == 'a':
        o = soil(36, 118, 'soft') + soil(118, H, 'grav') + line(0, 118, W, 118, 'k2') + surf(36) + rect(111, 38, 18, 96, 'cc')
        o += barrow(120, 176, 136, 30, 'hf')
        for y in (70, 96): o += arrow(104, y + 10, 104, y, 'mu', 3, 5) + arrow(136, y + 10, 136, y, 'mu', 3, 5)
    else:
        o = soil(36, H, 'clay') + surf(36) + rect(111, 38, 18, 112, 'cc')
        for y in (50, 70, 90, 110, 130): o += arrow(102, y + 15, 102, y, 'hl', 3.6, 7) + arrow(138, y + 15, 138, y, 'hl', 3.6, 7)
        o += barrow(120, 172, 152, 14, 'muf')
    o += rect(96, 22, 48, 16, 'cc') + rect(112, 2, 16, 20, 'cc')
    return o


def allo(en): return _colop('a')
def lebego(en): return _colop('b')


def kiszoritas(en):
    o = soil(64, H, 'sand') + rect(94, 64, 52, 98, 'ha') + surf(64) + rect(146, 0, 5, 64, 'st') + rect(138, 60, 22, 5, 'kf')
    o += rect(112, 26, 16, 108, 'cc') + poly([(112, 134), (128, 134), (120, 152)], 'cc') + rect(108, 21, 24, 6, 'st')
    o += g(rect(103, 0, 34, 18, 'hf', rx=2), 'an-hammer2')
    for y in (84, 108, 132): o += arrow(110, y, 88, y, 'hl') + arrow(130, y, 152, y, 'hl')
    return o


def helyettesites(en):
    o = soil(64, H, 'clay') + surf(64) + spoly([(26, 64), (46, 44), (66, 64)], 'clay') + poly([(26, 64), (46, 44), (66, 64)], 'k nf')
    o += rect(72, 64, 22, 96, 'wh') + line(72, 64, 72, 160, 'k2') + line(94, 64, 94, 160, 'k2') + rect(81.5, 8, 3, 150, 'st') + rect(74, 2, 18, 9, 'mach', rx=1.5)
    for y in range(68, 152, 12): o += spoly([(73, y), (93, y + 6), (93, y + 12), (73, y + 6)], 'clay') + line(73, y, 93, y + 6, 'k2')
    o += arrow(54, 142, 54, 76, 'hl', 4.5, 8)
    o += rect(150, 58, 22, 102, 'cc') + line(155, 60, 155, 156, 'k2') + line(167, 60, 167, 156, 'k2')
    for y in range(68, 156, 14): o += line(155, y, 167, y, 'k2')
    return o


# ------------------------------------------------------------------ 9 · Munkatérhatárolások
def horgony(en):
    o = spoly([(80, 40), (W, 40), (W, H), (80, H)], 'sand') + spoly([(0, 130), (80, 130), (80, H), (0, H)], 'sand')
    o += line(80, 40, W, 40, 'k') + line(0, 130, 70, 130, 'k') + line(80, 150, 143.5, 40, 'k2 da')
    for y0, tf, tb in ((62, 78, 126), (96, 64, 112)):
        p = lambda t: (70 + .94 * t, y0 + .342 * t)
        o += line(*(p(0) + p(tf) + ('k2',))) + line(*(p(tf) + p(tb) + ('bond',))) + rect(63, y0 - 6, 7, 12, 'kf')
        o += arrow(34, y0 - 13, 58, y0 - 4.3, 'hl', 3.6, 7)
    o += rect(70, 34, 10, 116, 'cc') + text(22, 46, 'P', 'th')
    return o


def szeg(en):
    o = spoly([(80, 40), (W, 40), (W, H), (80, H)], 'sand') + spoly([(0, 130), (80, 130), (80, H), (0, H)], 'sand')
    o += line(80, 40, W, 40, 'k') + line(0, 130, 80, 130, 'k') + line(80, 130, 132, 40, 'k2 da')
    for y0 in (52, 70, 88, 106, 122):
        o += line(80, y0, 80 + 64 * .978, y0 + 64 * .208, 'bond2') + rect(70, y0 - 3.5, 5, 7, 'kf')
    o += rect(74, 40, 6, 90, 'cc')
    return o


def _horg(mode):
    o = spoly([(44, 30), (W, 30), (W, H), (44, H)], 'sand') + spoly([(0, 150), (44, 150), (44, H), (0, H)], 'sand')
    o += line(44, 30, W, 30, 'k') + line(0, 150, 30, 150, 'k') + line(44, 160, 119, 30, 'k2 da')
    p = lambda t, off=0: (30 + .951 * t - .309 * off, 62 + .309 * t + .951 * off)
    fa, fb = ('hl', 'mu') if mode == 'a' else ('mu', 'hl')
    o += line(*(p(100) + p(185) + ('grout' if mode == 'a' else 'grout hlo',)))
    o += line(*(p(14, -4.5) + p(100, -4.5) + (fa,))) + line(*(p(14, 4.5) + p(100, 4.5) + (fa,))) + line(*(p(0) + p(185) + ('k2',)))
    if mode == 'a':
        o += poly([p(14, -4.5), p(100, -4.5), p(100, 4.5), p(14, 4.5)], 'ha')
    else:
        for t in (112, 138, 164):
            for off in (-13, 13): o += arrow(*(p(t + 16, off) + p(t - 4, off) + ('hl', 3.2, 6.5)))
    o += rect(30, 20, 14, 140, 'cc') + rect(21, 55, 9, 14, 'kf')
    return o


def szabad(en): return _horg('a')
def befogott(en): return _horg('b')


# ------------------------------------------------------------------ minták (az oldalon egyszer, rejtett <svg>-ben)
DEFS = (
    '<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>'
    '<pattern id="pp-sand" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="2" cy="3" r="1"/><circle cx="8" cy="7" r="1.1"/><circle cx="5" cy="11" r=".8"/><circle cx="11" cy="1.5" r=".7"/></pattern>'
    '<pattern id="pp-clay" width="16" height="10" patternUnits="userSpaceOnUse"><path d="M1 3h7M9 8h6"/></pattern>'
    '<pattern id="pp-grav" width="16" height="14" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="3"/><circle cx="12" cy="9" r="3.4"/><circle cx="3" cy="11" r="1.6"/></pattern>'
    '<pattern id="pp-soft" width="18" height="9" patternUnits="userSpaceOnUse"><path d="M0 5q4.5 -4 9 0t9 0"/></pattern>'
    '<pattern id="pp-rock" width="26" height="20" patternUnits="userSpaceOnUse"><path d="M0 6l9 5 8-7 9 4M6 20l3-9M17 4l4 16"/></pattern>'
    '<pattern id="pp-loess" width="10" height="16" patternUnits="userSpaceOnUse"><path d="M3 1v7M8 9v6"/><circle cx="7" cy="4" r=".8"/></pattern>'
    '<pattern id="pp-fill" width="14" height="12" patternUnits="userSpaceOnUse"><path d="M2 3l3 2M9 8l3-2M4 10h3"/><circle cx="10" cy="3" r="1"/></pattern>'
    '</defs></svg>')

SCENES = {k: v for k, v in list(globals().items()) if callable(v) and not k.startswith('_') and k not in (
    'n', 'rect', 'path', 'line', 'circ', 'poly', 'pline', 'g', 'text', 'arrow', 'barrow', 'sbox', 'spoly', 'soil', 'surf', 'wmark', 'water', 'box3', 'house', 'block', 'sun', 'cloud', 'clock', 'crane', 'star', 'zig')}


def svg(name, en, label=''):
    return '<svg class="fg" viewBox="0 0 %d %d" role="img" aria-label="%s" preserveAspectRatio="xMidYMid meet">%s</svg>' % (W, H, label.replace('"', '&quot;'), SCENES[name](en))
