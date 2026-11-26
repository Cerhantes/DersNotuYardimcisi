"""ortak/sayfa_fark.py: bir sayfa ancak AÇILACAK listesinde verildikten sonra --gordum ile görülmüş sayılır."""
import os, re, shutil, subprocess, sys, tempfile, unittest

import pymupdf as fitz

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BETIK = os.path.join(KOK, 'ortak', 'sayfa_fark.py')


def pdf(yol, metinler):
    d = fitz.open()
    for t in metinler:
        d.new_page().insert_text((72, 100), t)
    d.save(yol)


def calistir(*arg):
    r = subprocess.run([sys.executable, '-W', 'ignore', BETIK] + list(arg), capture_output=True, text=True,
                       encoding='utf-8', env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    return r.stdout + r.stderr


def acilacak(c):
    return re.findall(r'rv(\d+)\.png', re.search(r'AÇILACAK: (.*)', c).group(1))


class SayfaFarkTest(unittest.TestCase):
    def setUp(self):
        self.k = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.k)
        self.pdf = os.path.join(self.k, 'out.pdf')

    def test_ilk_derleme_hepsini_verir(self):
        pdf(self.pdf, ['a', 'b', 'c'])
        self.assertEqual(acilacak(calistir(self.pdf, self.k)), ['1', '2', '3'])

    def test_onaylanmadan_yeniden_derlenince_liste_kaybolmaz(self):
        pdf(self.pdf, ['a', 'b', 'c'])
        calistir(self.pdf, self.k)
        pdf(self.pdf, ['a', 'B', 'c'])                     # açmadan düzeltip yeniden derledi
        c = calistir(self.pdf, self.k)
        self.assertEqual(acilacak(c), ['1', '2', '3'])
        for n in (1, 2, 3):
            self.assertTrue(os.path.exists(os.path.join(self.k, 'rv%d.png' % n)))

    def test_gordum_ile_yalniz_degisen_sayfa_kalir(self):
        pdf(self.pdf, ['a', 'b', 'c'])
        calistir(self.pdf, self.k)
        pdf(self.pdf, ['a', 'B', 'c'])
        c = calistir(self.pdf, self.k, '--gordum')
        self.assertEqual(acilacak(c), ['2'])
        self.assertFalse(os.path.exists(os.path.join(self.k, 'rv1.png')))

    def test_gordum_degismeyen_derlemede_liste_bosalir(self):
        pdf(self.pdf, ['a', 'b'])
        calistir(self.pdf, self.k)
        c = calistir(self.pdf, self.k, '--gordum')
        self.assertEqual(acilacak(c), [])
        self.assertIn('görülmemiş sayfa kalmadı', c)


if __name__ == '__main__':
    unittest.main()
