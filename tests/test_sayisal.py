"""Sayısal soru kitapçığı: şık bazında sonuç denetimi, çözüm düzeltmeleri, istem, tectonic bulucu ve (kuruluysa) derleme."""
import contextlib, hashlib, io, json, os, shutil, sys, tarfile, tempfile, unittest
from unittest import mock

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(KOK, 'skills', 'soru-kitapcigi')
sys.path[:0] = [os.path.join(SK, 'scripts'), os.path.join(KOK, 'ortak')]
import cozdur, sayisal_denetim as sd, sayisal_derle as ss, sayisallib, tectonic_bul

BAS = "from sayisallib import *\nkitap('Ders', 'Ad')\nkonular({'1': 'Konu'})\nbolum('B')\n"


def S(no='1.1', sonuc="{'': ['5,0 m']}", metin='Metin', **k):
    ek = ''.join(', %s=%r' % x for x in k.items() if x[0] != 'zorluk')
    return "soru(%r, 'Başlık', ['1'], %r, 'Kaynak', %r, 'Yönerge', sonuc=%s%s)\n" % (no, k.get('zorluk', 'Orta'), metin, sonuc, ek)


class Sayilar(unittest.TestCase):
    def bir(self, t):
        return [round(x[0], 10) for x in sd.sayilar(t)]

    def test_latex_yazimi(self):
        self.assertEqual(self.bir(r'Q = 1{,}83 \times 10^{-5}\text{ m}^3/\text{s}'), [1.83e-5])
        self.assertEqual(self.bir(r'V_1 = 8{,}48 \text{ m/s}'), [8.48])
        self.assertEqual(self.bir(r'p = 772\,500 \text{ Pa}'), [772500])
        self.assertEqual(self.bir(r'A^* = 7{,}10 \text{ cm}^2'), [7.1])
        self.assertEqual(self.bir('1,22·10⁻³ kg/s'), [0.00122])

    def test_birimdeki_us_sayi_sayilmaz(self):
        self.assertEqual(self.bir('0,0659 m³/saat'), [0.0659])
        self.assertEqual(self.bir(r'0{,}0659 \text{ m3/saat}'), [0.0659])

    def ayni(self, a, b):
        return sd.ayni(sd.sayilar(a)[0], sd.sayilar(b)[0])

    def test_yuvarlama(self):
        self.assertTrue(self.ayni('0,0241', '0,024'))
        self.assertTrue(self.ayni('3498', '3500'))
        self.assertFalse(self.ayni('3,18', '2,95'))
        self.assertFalse(self.ayni('3,18', '3'))       # tek basamak yeterli kanıt değil
        self.assertFalse(self.ayni('32,7', '117,6'))
        self.assertFalse(self.ayni('0,0305', '30,5'))  # birim çarpanı hoş görülmez


class Karsilastir(unittest.TestCase):
    def kar(self, sonuc, cozum):
        return sd.karsilastir({'sonuc': sonuc}, cozum)

    def test_dogru(self):
        self.assertEqual(self.kar({'a': ['5,0 m'], 'b': ['7,0 m']}, '\\sik{a} x \\[\\boxed{5{,}0}\\]\n\\sik{b} y \\[\\boxed{7{,}0}\\]'), [])

    def test_yanlis_sikta(self):
        h = self.kar({'a': ['5,0 m'], 'b': ['7,0 m']}, '\\sik{a} \\[\\boxed{7{,}0}\\]\n\\sik{b} \\[\\boxed{5{,}0}\\]')
        self.assertEqual(len(h), 2)
        self.assertIn('şık b kutusunda var', h[0])

    def test_kutu_yok(self):
        self.assertIn('kutulu sonuç yok', self.kar({'a': []}, '\\sik{a} x = 5')[0])

    def test_ic_ice_parantezli_kutu(self):
        self.assertEqual(self.kar({'': ['0,5 m']}, r'\[\boxed{ \frac{a}{b} = 0{,}5 \text{ m} }\]'), [])

    def test_cizim_sikki(self):
        self.assertEqual(self.kar({'a': None}, '\\sik{a} çizim'), [])
        self.assertIn('çözümde yok', self.kar({'a': None}, 'çizim')[0])
        self.assertEqual(self.kar({'': None}, 'Yorum.'), [])

    def test_cumle_icindeki_sik_bolmez(self):
        self.assertEqual(self.kar({'a': ['5,0']}, '\\sik{a} bu kabul \\sik{b} şıkkında doğrulanır \\[\\boxed{5{,}0}\\]'), [])


class Is(unittest.TestCase):
    def setUp(self):
        self.w = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.w)
        os.makedirs(os.path.join(self.w, 'coz'))

    def yaz(self, ad, t):
        with open(os.path.join(self.w, ad), 'w', encoding='utf-8') as f:
            f.write(t)

    def kur(self, sorular, coz=''):
        self.yaz('sorular.py', BAS + sorular)
        self.yaz('coz/001.txt', coz)

    def test_temiz(self):
        self.kur(S(), '%%%% 1.1\n\\[\\boxed{5{,}0 \\text{ m}}\\]\n')
        self.assertEqual(sd.denetle(self.w), ([], {}))

    def test_eksik_ve_fazla_cozum(self):
        self.kur(S(), '%%%% 9.9\nx\n')
        e = sd.denetle(self.w)[0]
        self.assertTrue(any('1.1: çözüm yok' in x for x in e))
        self.assertTrue(any('9.9' in x for x in e))

    def test_son_dosya_ve_duz_gecerli(self):
        self.kur(S(), '%%%% 1.1\neski\n')
        self.yaz('coz/002.txt', '%%%% ID 1.1\nyeni\n')
        self.assertEqual(sayisallib.cozumler(self.w)['1.1'], 'yeni')
        os.makedirs(os.path.join(self.w, 'duz'))
        self.yaz('duz/1.1.tex', 'elle')
        self.assertEqual(sayisallib.cozumler(self.w)['1.1'], 'elle')

    def test_yasak_komut(self):
        self.kur(S(), '%%%% 1.1\n\\input{/etc/hosts}\\[\\boxed{5{,}0}\\]\n')
        self.assertTrue(any('yasak komut' in x for x in sd.denetle(self.w)[0]))
        self.kur(S(), '%%%% 1.1\n\\left(x\\right)\\[\\boxed{5{,}0}\\]\n')      # \left, \let değildir
        self.assertEqual(sd.denetle(self.w)[0], [])

    def test_uyari_ve_zor_okunur(self):
        self.kur(S() + S('1.2', zorluk='Zor'), '%%%% 1.1\n%UYARI: x\n\\[\\boxed{5{,}0}\\]\n%%%% 1.2\n\\[\\boxed{5{,}0}\\]\n')
        self.assertEqual(sorted(sd.denetle(self.w)[1]), ['1.1', '1.2'])

    def test_sekil_ve_sik_eksigi(self):
        self.kur(S(metin='Şekildeki boru. \\sik{a} x'), '%%%% 1.1\n\\[\\boxed{5{,}0}\\]\n')
        e = ' '.join(sd.denetle(self.w)[0])
        self.assertIn('şekil yok', e)
        self.assertIn('şık yok: a', e)

    def test_liste_karsilastirmasi(self):
        self.kur(S(), '%%%% 1.1\n\\[\\boxed{5{,}0}\\]\n')
        self.yaz('sorular.json', json.dumps({'sorular': [{'no': '1.1', 'sayisal': True}, {'no': '1.5', 'sayisal': True}, {'no': '1.6'}]}))
        e = sd.denetle(self.w)[0]
        self.assertEqual(len(e), 1)
        self.assertIn('1.5', e[0])

    def test_hatali_icerik(self):
        for k in (S() + S(), S(no='1 1'), S(zorluk='Çok zor'), S(sonuc='{}')):
            self.kur(k)
            with self.assertRaises(ValueError):
                sayisallib.yukle(self.w)

    def test_istem(self):
        self.kur(S() + S('1.2', sonuc="{'a': None, 'b': []}"))
        t = cozdur.istem(sayisallib.yukle(self.w), ['1.2'])
        self.assertIn('NUMARA 1.2', t)
        self.assertNotIn('NUMARA 1.1', t)
        self.assertIn('a) çizim/yorum, kutulanmaz; b) ifade, yönergede', t)
        self.assertIn('%UYARI', t)

    def test_agy_yoksa_gondermez(self):
        self.kur(S())
        with mock.patch.object(sys, 'argv', ['cozdur.py', self.w, '--model', 'm']), mock.patch('shutil.which', return_value=None):
            with self.assertRaises(SystemExit) as h:
                cozdur.main()
        self.assertIn('Claude yazar', str(h.exception))

    def test_gemini_var_mi(self):
        for yol, beklenen in (('/x/agy', 'GEMINI: VAR /x/agy'), (None, 'GEMINI: YOK')):
            out = io.StringIO()
            with mock.patch.object(sys, 'argv', ['cozdur.py', '--gemini-var']), mock.patch('shutil.which', return_value=yol), \
                    contextlib.redirect_stdout(out):
                cozdur.main()
            self.assertEqual(out.getvalue().strip(), beklenen)

    @unittest.skipUnless(tectonic_bul.bul(), 'tectonic kurulu değil')
    def test_derleme(self):
        uzun = ''.join('Bu satır sayfayı dolduran bir cümledir, sonra denklem gelir: \\[ x_{%d} = \\frac{a}{b} \\]\n' % i for i in range(13))
        self.kur(S() + S('1.2'), '%%%% 1.1\n' + uzun + '\\[\\boxed{5{,}0}\\]\n%%%% 1.2\n\\[\\boxed{5{,}0}\\]\n')
        v = sayisallib.yukle(self.w)
        hata, uyari, o, siki = ss.derle(self.w, v, sayisallib.cozumler(self.w))
        self.assertEqual((hata, uyari), ([], []))
        self.assertEqual(len(o), 2)
        self.assertNotEqual(o['1.1'][-1][0], o['1.2'][0][0])      # her soru yeni sayfada
        self.assertEqual(len(ss.bak(self.w, os.path.join(self.w, 'kitapcik.pdf'), False)), 1)
        self.assertEqual(ss.bak(self.w, os.path.join(self.w, 'kitapcik.pdf'), True), [])
        hata = ss.calistir(self.w, ss.tex(v, {'1.1': 'x', '1.2': '\\tanimsiz'}))[0]
        self.assertTrue(hata and hata[0].startswith('1.2:'), hata)  # hata ait olduğu soruyla söylenir

    @unittest.skipUnless(tectonic_bul.bul(), 'tectonic kurulu değil')
    def test_birlesik_ok_tek_fonttan(self):
        self.kur(S(), '')
        ss.derle(self.w, sayisallib.yukle(self.w), {'1.1': '\\[a \\implies b \\impliedby c \\boxed{5}\\]'})
        with ss.fitz.open(os.path.join(self.w, 'kitapcik.pdf')) as d:
            fontlar = {s['font'] for p in d for b in p.get_text('dict')['blocks'] for l in b.get('lines', [])
                       for s in l['spans'] if '=' in s['text']}
        self.assertTrue(fontlar)
        self.assertFalse([f for f in fontlar if 'DejaVu' in f], fontlar)


class Duzelt(unittest.TestCase):
    def test_cumle_icindeki_sik(self):
        self.assertIn('bu kabul c) şıkkında', ss.duzelt('\\sik{a} bu kabul \\sik{c} şıkkında'))

    def test_satir_basindaki_sik_korunur(self):
        self.assertIn('\n\\sik{b}', ss.duzelt('\\sik{a} x\n\\sik{b} y'))

    def test_sik_ve_adim_birlesir(self):
        self.assertIn(r'\sik{a}\textbf{Adım 1 — Denge.}', ss.duzelt('\\sik{a} \\adim{1}{Denge} x'))

    def test_uyari_silinir_terim_duzelir(self):
        t = ss.duzelt('%UYARI: x\nizantropik akış', {'izantropik': 'izentropik'})
        self.assertEqual(t, 'izentropik akış')


class Tectonic(unittest.TestCase):
    def setUp(self):
        self.ev = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.ev)
        p = mock.patch.dict(os.environ, {'DERS_NOTU_EV': self.ev})
        p.start()
        self.addCleanup(p.stop)
        b = io.BytesIO()
        with tarfile.open(fileobj=b, mode='w:gz') as z:
            i = tarfile.TarInfo('tectonic')
            i.size = 4
            z.addfile(i, io.BytesIO(b'ikil'))
        self.veri = b.getvalue()

    def kur(self, ozet):
        with mock.patch.object(tectonic_bul, 'paket', return_value=('t.tar.gz', ozet)), \
                mock.patch.object(tectonic_bul, 'indir', return_value=self.veri), contextlib.redirect_stdout(io.StringIO()):
            return tectonic_bul.kur()

    def test_kurar(self):
        yol = self.kur(hashlib.sha256(self.veri).hexdigest())
        self.assertEqual(tectonic_bul.bul(), yol)
        with open(yol, 'rb') as f:
            self.assertEqual(f.read(), b'ikil')

    def test_ozeti_tutmayan_kurulmaz(self):
        with self.assertRaises(SystemExit):
            self.kur('0' * 64)
        self.assertFalse(os.path.exists(os.path.join(self.ev, 'tectonic')))

    def test_adres(self):
        self.assertIn('download/tectonic%40' + tectonic_bul.SURUM + '/', tectonic_bul.ADRES)


if __name__ == '__main__':
    unittest.main()
