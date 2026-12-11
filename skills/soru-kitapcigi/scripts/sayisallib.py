"""Sayısal soru kitapçığının içerik API'si ve çözüm okuyucusu. <work>/sorular.py bunu içe aktarır:

    from sayisallib import *
    kitap('Akışkanlar Mekaniği II', 'Çıkmış Sorular ve Çözümleri', ust='MAK 229', giris=[r'\\textbf{Kapsam.} ...'])
    konular({'6.4': 'Laminer boru akışı', ...})
    bolum('Boru Akışı (6.1–6.5)')
    soru('18G1-4', 'Düşey boruda yağ akışı', ['6.4', '6.1'], 'Kolay', '2018–2019 Güz, Soru 4', r'''LaTeX soru metni''',
         'çözüm yönergesi', sonuc={'a': [R('18G1-4', 'Q')], 'b': ['0,0659 m³/saat']}, sekil=.4)

Çözümler <work>/coz/*.txt içindedir: her soru '%%%% <no>' satırıyla başlar, aynı numaranın son dosyadaki hali geçerlidir.
<work>/duz/<no>.tex varsa o sorunun çözümünün yerine geçer.
"""
import glob, json, os, re

ZORLUK = ('Kolay', 'Orta', 'Zor')
__all__ = ['kitap', 'konular', 'bolum', 'soru', 'R']

_d = {}


def _sifirla(work):
    _d.clear()
    _d.update(work=work, kitap=None, konular={}, sira=[], sorular={})


def kitap(ders, ad, ust='', alt='', giris=(), makro='', terim=None):
    """ust: sayfa üstünde solda (ör. ders kodu; boşsa ders). alt: kapakta küçük satır. giris: LaTeX paragrafları.
    makro: ek LaTeX tanımları (çizim makrosu). terim: {yanlış yazım: doğrusu}, çözüm metinlerine uygulanır."""
    _d['kitap'] = dict(ders=ders, ad=ad, ust=ust or ders, alt=alt, giris=list(giris), makro=makro, terim=terim or {})


def konular(sozluk):
    _d['konular'].update(sozluk)


def bolum(ad):
    _d['sira'].append(('bolum', ad))


def soru(no, baslik, konu, zorluk, kaynak, metin, yonerge, sonuc, sekil=None, puan=''):
    """konu: konular() anahtarları, ilki ana konu. sonuc: {şık: [değer, ...]}; şıksız soruda şık ''.
    Değer sayı içermiyorsa (ör. 'laminer') denetim yalnız kutunun varlığına bakar. Sonuç ifadeyse {'a': []}: kutu
    aranır, sayı aranmaz. Çizim ya da yorum şıkkıysa {'a': None}: kutu da aranmaz, şıkkın yazılmış olması yeter.
    sekil: None | genişlik oranı (fig/<no>.png) | (genişlik, dosya adı) | TikZ kodu."""
    if no in _d['sorular']:
        raise ValueError('soru iki kez yazılmış: %s' % no)
    if re.search(r'[\s/\\]', no):
        raise ValueError('soru numarasında boşluk ya da bölü olamaz: %r' % no)
    if zorluk not in ZORLUK:
        raise ValueError('%s: zorluk %s olmalı' % (no, ' / '.join(ZORLUK)))
    for k in konu:
        if k not in _d['konular']:
            raise KeyError('%s: konu tanımsız: %s' % (no, k))
    if not isinstance(sonuc, dict) or not sonuc:
        raise ValueError("%s: sonuc={'a': [...]} gerekli; şıksız soruda {'': [...]}" % no)
    _d['sorular'][no] = dict(no=no, baslik=baslik, konu=list(konu), zorluk=zorluk, kaynak=kaynak, metin=metin.strip(),
                             yonerge=yonerge.strip(), sonuc={k: None if v is None else [v] if isinstance(v, str) else list(v) for k, v in sonuc.items()},
                             sekil=sekil, puan=puan)
    _d['sira'].append(('soru', no))


def R(no, ad):
    """hesap.py'nin sonuc.json'a yazdığı biçimli değer."""
    yol = os.path.join(_d['work'], 'sonuc.json')
    veri = json.load(open(yol, encoding='utf-8')) if os.path.exists(yol) else {}
    try:
        return veri[no][ad]
    except KeyError:
        raise KeyError('hesap.py içinde yok: %s / %s' % (no, ad)) from None


def yukle(work):
    """<work>/sorular.py'yi çalıştırır; {'kitap', 'konular', 'sira', 'sorular'} döndürür."""
    _sifirla(os.path.abspath(work))
    yol = os.path.join(work, 'sorular.py')
    with open(yol, encoding='utf-8') as f:
        exec(compile(f.read(), yol, 'exec'), {'__name__': 'sorular', '__file__': yol})
    if not _d['kitap']:
        raise ValueError('sorular.py içinde kitap(...) yok')
    return dict(_d)


def cozumler(work):
    """{no: ham çözüm metni}"""
    c = {}
    for f in sorted(glob.glob(os.path.join(work, 'coz', '*.txt'))):
        with open(f, encoding='utf-8') as h:
            t = h.read()
        for m in re.finditer(r'^%%%%[ \t]*(?:(?:ID|NUMARA)[ \t]+)?(\S+)[ \t]*\n(.*?)(?=^%%%%|\Z)', t, re.S | re.M):
            c[m[1]] = m[2].strip()
    for f in glob.glob(os.path.join(work, 'duz', '*.tex')):
        with open(f, encoding='utf-8') as h:
            c[os.path.basename(f)[:-4]] = h.read().strip()
    return c
