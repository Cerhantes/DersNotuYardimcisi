"""kaynak_kiyas.py: her şekli kaynağıyla yan yana gösterir; kutunun kestiği resim, çizim ve etiketleri KESEN olarak yazar."""
import contextlib, io, json, os, shutil, sys, tempfile, unittest
import pymupdf as fitz
from PIL import Image

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOK, 'ortak'))
sys.path.insert(0, os.path.join(KOK, 'skills', 'ders-notu', 'scripts'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kaynak_kiyas as kk
from test_slayt_sekil import belge, png


def kes(d, pg, kutu, yol):
    d[pg].get_pixmap(dpi=110, clip=fitz.Rect(kutu)).save(yol)


class Taban(unittest.TestCase):
    def setUp(self):
        self.k = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.k)
        self.w = os.path.join(self.k, 'w')
        os.makedirs(os.path.join(self.w, 'fig'))
        self.pdf = os.path.join(self.k, 'k.pdf')

    def calistir(self):
        b = io.StringIO()
        with contextlib.redirect_stdout(b):
            kk.main([self.w, self.pdf])
        return b.getvalue()

    def yaz(self, figs, parcalar=None):
        d = fitz.open(self.pdf)
        for n, (pg, kutu) in figs.items():
            kes(d, pg, kutu, os.path.join(self.w, 'fig', n + '.png'))
        json.dump(figs, open(os.path.join(self.w, 'figs.json'), 'w'))
        if parcalar:
            json.dump(parcalar, open(os.path.join(self.w, 'parcalar.json'), 'w'))


class Slayt(Taban):
    """Slayt kipinde (parcalar.json var) yalnız gömülü resmin kesilmesi ölçülür."""
    def setUp(self):
        super().setUp()
        belge(self.pdf, sayfa=1)

    def test_resmi_kesen_parca_kesen_satiri_verir(self):
        tam, kesik = [140, 430, 380, 590], [140, 460, 380, 590]   # alt slayttaki resim 140,430–380,590
        self.yaz({'1a': [0, [110, 120, 420, 210]], '1b': [0, kesik]},
                 {'1a': [0, [[110, 120, 230, 200], [300, 130, 420, 210]]], '1b': [0, [kesik]]})
        c = self.calistir()
        self.assertIn('KESEN: 1b: resim üst 30', c)
        self.assertNotIn('KESEN: 1a', c)
        self.assertTrue(os.path.exists(os.path.join(self.w, 'kaynak_kiyas_0.png')))
        self.assertIn('AÇILACAK KIYAS SAYFALARI', c)

    def test_tam_parcalar_temiz(self):
        self.yaz({'1b': [0, [140, 430, 380, 590]]}, {'1b': [0, [[140, 430, 380, 590]]]})
        c = self.calistir()
        self.assertIn('KESEN YOK', c)

    def test_slayt_sekil_kiyas_sayfasini_kendisi_uretir(self):
        b = io.StringIO()
        with contextlib.redirect_stdout(b):
            slayt = __import__('slayt_sekil')
            slayt.main([self.pdf, self.w, '1-1'])
        self.assertIn('AÇILACAK KIYAS SAYFALARI', b.getvalue())
        self.assertTrue(os.path.exists(os.path.join(self.w, 'kaynak_kiyas_0.png')))


class Kitap(Taban):
    """Kitap kipinde kutuyu kesen vektör çizim, yarım yazı, dışarıda kalan kısa etiket ve içeri giren gövde metni."""
    def setUp(self):
        super().setUp()
        d = fitz.open()
        p = d.new_page(width=595, height=842)
        p.draw_rect(fitz.Rect(150, 200, 400, 380), color=(0, 0, 0), width=1)          # şekil
        p.draw_line((400, 300), (470, 300), color=(0, 0, 0))                          # sağa uzanan ölçü çizgisi
        p.insert_text((260, 400), 'Reynolds number', fontsize=8)                      # kutunun hemen altındaki eksen başlığı
        p.insert_text((150, 440), 'Fig. 1.1 Bir şekil başlığı ki kenarda durur', fontsize=8)
        for k in range(4):
            p.insert_text((60, 120 + 12 * k), 'Gövde metninin uzun bir satırı, sayfanın üst kısmında akıp gider %d.' % k,
                          fontsize=9)
        d.save(self.pdf)

    def test_kesik_kutu_kesen_satirlari(self):
        self.yaz({'1.1': [0, [145, 195, 405, 385]]})
        c = self.calistir()
        self.assertIn('çizim sağ', c)
        self.assertIn('etiket "Reynolds number"', c)
        self.assertNotIn('Fig. 1.1', c)

    def test_genis_kutu_temiz(self):
        self.yaz({'1.1': [0, [145, 195, 475, 410]]})
        c = self.calistir()
        self.assertIn('KESEN YOK', c, c)

    def test_govde_metni_giren_kutu(self):
        self.yaz({'1.1': [0, [55, 105, 475, 410]]})
        c = self.calistir()
        self.assertIn('metin içeride', c)


class TekrarNotuKaynak(Taban):
    """tekrar-notu kaynak.py: figs.json sayfa idx'i 0 tabanlı (ders-notu ile aynı); kıyas sayfaları kendiliğinden üretilir."""
    def test_sayfa_sifir_tabanli_ve_kiyas_uretilir(self):
        import subprocess
        d = fitz.open()
        d.new_page()
        p = d.new_page()
        p.insert_image(fitz.Rect(100, 100, 300, 250), stream=png((30, 60, 200), 200, 150))
        p.insert_text((100, 270), 'Figure 1.1 A picture', fontsize=10)
        d.save(self.pdf)
        betik = os.path.join(KOK, 'skills', 'tekrar-notu', 'scripts', 'kaynak.py')
        r = subprocess.run([sys.executable, '-W', 'ignore', betik, self.pdf, self.w], capture_output=True, text=True,
                           encoding='utf-8', env=dict(os.environ, PYTHONIOENCODING='utf-8'))
        figs = json.load(open(os.path.join(self.w, 'figs.json')))
        self.assertEqual(figs['1.1'][0], 1, r.stdout + r.stderr)
        self.assertIn('AÇILACAK KIYAS SAYFALARI', r.stdout)
        self.assertIn('KESEN YOK', r.stdout)


if __name__ == '__main__':
    unittest.main()
