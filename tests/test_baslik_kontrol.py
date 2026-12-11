"""Başlık kontrolü: ajana giden kör dosya yerleşimi sızdırmaz, atama dosyası kitapçıkla aynıdır."""
import json, os, shutil, subprocess, sys, tempfile, unittest

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(KOK, 'skills', 'soru-kitapcigi')
ORNEK = os.path.join(SK, 'examples')


class BaslikKontrol(unittest.TestCase):
    def setUp(self):
        self.w = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.w)

    def calistir(self, *arg):
        env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONPATH=os.path.join(SK, 'scripts'))
        r = subprocess.run([sys.executable, '-W', 'ignore'] + list(arg), capture_output=True, text=True, encoding='utf-8', env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def oku(self, ad):
        with open(os.path.join(self.w, ad), encoding='utf-8') as f:
            return f.read()

    def kontrol(self):
        return self.calistir(os.path.join(SK, 'scripts', 'baslik_kontrol.py'), self.w)

    def test_sayisal(self):
        self.calistir(os.path.join(ORNEK, 'ornek_hesap.py'), self.w)
        shutil.copy(os.path.join(ORNEK, 'ornek_sayisal.py'), os.path.join(self.w, 'sorular.py'))
        with open(os.path.join(self.w, 'baslik_cevap.txt'), 'w') as f:
            f.write('eski')
        c = self.kontrol()
        self.assertIn('BAŞLIK KONTROLÜ: 2 soru', c)
        self.assertFalse(os.path.exists(os.path.join(self.w, 'baslik_cevap.txt')))
        sys.path.insert(0, os.path.join(SK, 'scripts'))
        import sayisallib
        kor, atama = self.oku('baslik_kor.txt'), self.oku('baslik_atama.txt')
        for no, s in sayisallib.yukle(self.w)['sorular'].items():
            self.assertIn('==== %s\n' % no, kor)
            self.assertNotIn(s['baslik'], kor)
            self.assertIn('%s | ' % no, atama)
            self.assertIn(s['baslik'], atama)
        self.assertIn(os.path.join(os.path.abspath(self.w), 'baslik_kor.txt'), self.oku('baslik_istem.txt'))

    def test_sozel(self):
        self.calistir(os.path.join(ORNEK, 'ornek_hesap.py'), self.w)
        self.calistir(os.path.join(ORNEK, 'ornek_soru_kitapcigi.py'), os.path.join(self.w, 'out.pdf'), self.w)
        F, D = '2. Fourier Yasası', '3. Düzlem Duvar ve Isıl Direnç'
        with open(os.path.join(self.w, 'sorular.json'), 'w', encoding='utf-8') as f:
            json.dump({'sorular': [{'no': n, 'konular': k} for n, k in
                                   (('2.1', [F]), ('2.2', [F]), ('2.3', [F]), ('3.1', [D, F]), ('3.2', [D]))]}, f)
        self.assertIn('BAŞLIK KONTROLÜ: 5 soru, 2 konu', self.kontrol())
        atama = self.oku('baslik_atama.txt')
        self.assertIn('2.1 | Bölüm 2 – Isı İletimi / %s | - | %s' % (F, F), atama)
        self.assertIn('3.1 | Bölüm 2 – Isı İletimi / %s | - | %s + %s' % (D, D, F), atama)
        kor = self.oku('baslik_kor.txt')
        self.assertIn('==== 3.2\nSORU: Pencere camı', kor)
        self.assertNotIn('KARMA', kor)


if __name__ == '__main__':
    unittest.main()
