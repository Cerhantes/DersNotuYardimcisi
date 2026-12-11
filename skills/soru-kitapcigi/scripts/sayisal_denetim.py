"""Çözümlerin sonuçlarını sorular.py'deki hesaplanmış değerlerle şık şık karşılaştırır.

python -W ignore sayisal_denetim.py <work>
  ENGEL  giderilmeden kitapçık teslim edilmez
  OKU    çözümü baştan sona okunacak sorular: sonucu tutmayan, %UYARI yazılmış ya da zor olanlar -> <work>/oku.txt
Kutudaki sayıya bakar; ara adımdaki hatayı, birimi ve cümleleri görmez.
"""
import json, os, re, sys
from sayisallib import cozumler, yukle

YASAK = r'\\(?:input|include|includegraphics|write|openin|openout|read|usepackage|documentclass|catcode|def|gdef|edef|let|newcommand|' \
        r'renewcommand|special|directlua|csname|immediate|section|chapter|begin\{document\}|end\{document\})(?![a-zA-Z])'
SIK = r'(?:(?<=\n)|^)[ \t]*\\sik\{(\w+)\}'


def sayilar(t):
    """Metindeki sayılar: [(değer, anlamlı basamak, son basamağın ağırlığı)]. '1{,}83\\times10^{-5}' tek sayıdır."""
    t = t.replace('{,}', ',').replace('−', '-').replace('\\,', '')
    t = re.sub('[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+', lambda m: '^{%s}' % m[0].translate(str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻', '0123456789-')), t)
    t = re.sub(r'\\(?:text|mathrm|textbf)\{([^{}]*)\}', lambda m: ' ' + re.sub(r'(?<=[^\W\d_])\d+|\^\S+', '', m[1]) + ' ', t)
    t = re.sub(r'\s*(?:\\times|\\cdot|×|·)\s*10\s*\^\s*\{?\s*(-?\d+)\s*\}?', r'e\1', t)
    t = re.sub(r'[_^](?:\{[^{}]*\}|\\?\w+|\*)', ' ', t)
    out = []
    for m in re.finditer(r'(?<![\w,.])(-?)\s*(\d+)(?:[.,](\d+))?(?:e(-?\d+))?(?![\d])', t):
        kes, us = m[3] or '', int(m[4] or 0)
        deg = float('%s%s.%se%d' % (m[1], m[2], kes or '0', us))
        out.append((deg, len((m[2] + kes).lstrip('0')) or 1, 10.0 ** (us - len(kes))))
    return out


def ayni(a, b):
    """İki yazım aynı sonucu mu söylüyor: kaba olanın son basamağına yuvarlanınca eşit (en az 2 anlamlı basamak) ya da fark ≤ %0,5."""
    fark = abs(a[0] - b[0])
    if fark <= 0.005 * max(abs(a[0]), abs(b[0])) + 1e-30:
        return True
    kaba = a if a[2] >= b[2] else b
    return kaba[1] >= 2 and fark <= 0.5000001 * kaba[2]


def kutular(t):
    """{şık: [kutu içeriği, ...]}; ilk şıktan önceki kutular '' altında."""
    out, yer = {}, [(m.start(), m[1]) for m in re.finditer(SIK, t)]
    for m in re.finditer(r'\\boxed\s*\{', t):
        i, d = m.end(), 1
        while d and i < len(t):
            d += (t[i] == '{' and t[i - 1] != '\\') - (t[i] == '}' and t[i - 1] != '\\')
            i += 1
        sik = ([s for p, s in yer if p < m.start()] or [''])[-1]
        out.setdefault(sik, []).append(t[m.end():i - 1])
    return out


def karsilastir(soru, cozum):
    """Uyuşmazlık cümleleri (boş = temiz)."""
    k, bul = kutular(cozum), []
    tek = list(soru['sonuc']) == ['']      # şıksız soruda kutu hangi adımda olursa olsun geçerli
    hepsi = [x for v in k.values() for x in v]
    for sik, degerler in soru['sonuc'].items():
        ad = 'şık %s' % sik if sik else 'sonuç'
        if degerler is None:
            if sik and sik not in re.findall(SIK, cozum):
                bul.append('%s: çözümde yok' % ad)
            continue
        kutu = hepsi if tek else k.get(sik, [])
        if not kutu:
            bul.append('%s: kutulu sonuç yok' % ad)
            continue
        var = [x for s in kutu for x in sayilar(s)]
        for d in degerler:
            bek = sayilar(d)
            if bek and not any(ayni(bek[0], v) for v in var):
                baska = [s for s, v in k.items() if s != sik and any(ayni(bek[0], x) for y in v for x in sayilar(y))]
                bul.append('%s: %s kutuda yok%s' % (ad, d, ' (şık %s kutusunda var)' % ', '.join(baska) if baska else
                                                   '; kutuda: ' + ' | '.join(kutu)[:160]))
    return bul


def denetle(work, v=None):
    """(engel, oku): engel cümleleri, {no: neden}"""
    v = v or yukle(work)
    c, engel, oku = cozumler(work), [], {}
    for no, s in v['sorular'].items():
        if re.search(r'[Şş]ekil(?:de|deki|den|e göre)\b', s['metin']) and not s['sekil']:
            engel.append('%s: soru şekle gönderiyor, şekil yok' % no)
        if isinstance(s['sekil'], (float, int, tuple)):
            ad = s['sekil'][1] if isinstance(s['sekil'], tuple) else no
            if not os.path.exists(os.path.join(work, 'fig', ad + '.png')):
                engel.append('%s: fig/%s.png yok' % (no, ad))
        siklar = re.findall(r'\\sik\{(\w+)\}|\\textbf\{(\w)\)\}', s['metin'])
        eksik = {a or b for a, b in siklar} - set(s['sonuc'])
        if eksik:
            engel.append('%s: sonuc sözlüğünde şık yok: %s' % (no, ', '.join(sorted(eksik))))
        if no not in c:
            engel.append('%s: çözüm yok' % no)
            continue
        y = sorted({m[0] for m in re.finditer(YASAK, c[no])})
        if y:
            engel.append('%s: çözümde yasak komut: %s' % (no, ' '.join(y)))
        f = karsilastir(s, c[no])
        if f:
            engel += ['%s: %s' % (no, x) for x in f]
            oku[no] = 'sonuç uyuşmuyor'
        elif re.search(r'^\s*%+\s*UYARI', c[no], re.M):
            oku[no] = 'çözümde UYARI var'
        elif s['zorluk'] == 'Zor':
            oku[no] = 'zor soru'
    engel += ['%s: çözüm var, sorular.py içinde soru yok' % n for n in c if n not in v['sorular']]
    yol = os.path.join(work, 'sorular.json')
    if os.path.exists(yol):
        with open(yol, encoding='utf-8') as f:
            liste = [x['no'] for x in json.load(f)['sorular'] if x.get('sayisal')]
        engel += ['%s: sorular.json listesinde sayısal, kitapçıkta yok' % n for n in liste if n not in v['sorular']]
    return engel, oku


def rapor(work, v=None):
    v = v or yukle(work)
    engel, oku = denetle(work, v)
    c = cozumler(work)
    with open(os.path.join(work, 'oku.txt'), 'w', encoding='utf-8') as f:
        for no, neden in oku.items():
            f.write('==== %s (%s)\nBEKLENEN: %s\nYÖNERGE: %s\n%s\n\n' % (no, neden, v['sorular'][no]['sonuc'], v['sorular'][no]['yonerge'], c[no]))
    for e in engel:
        print('ENGEL', e)
    print('SONUÇ DENETİMİ: %d soru, %d engel' % (len(v['sorular']), len(engel)))
    if oku:
        print('OKU (%s): %s' % (os.path.join(work, 'oku.txt'), ', '.join('%s [%s]' % x for x in oku.items())))
    return not engel


if __name__ == '__main__':
    sys.exit(0 if rapor(sys.argv[1]) else 1)
