"""LaTeX derleyicisi tectonic'i bulur; yoksa --kur ile resmî sürümü indirir. Yalnız sayısal soru kitapçığı kullanır.

python -W ignore tectonic_bul.py          -> TECTONIC=<yol> ya da TECTONIC YOK
python -W ignore tectonic_bul.py --kur    -> yoksa ~/.claude/ders-notu-yardimcisi/tectonic altına kurar (yönetici hakkı istemez)
Sürüm ve özet (sha256) sabittir; özeti tutmayan dosya kurulmaz. LaTeX paketleri ilk derlemede kendiliğinden iner.
"""
import hashlib, io, os, platform, shutil, subprocess, sys, tarfile, tempfile, urllib.request, zipfile

SURUM = '0.17.0'
ADRES = 'https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%%40%s/' % SURUM
DOSYA = {
    ('Darwin', 'arm'): ('tectonic-0.17.0-aarch64-apple-darwin.tar.gz', 'a3f1cac7c5678f01661a92212f58480ae3b0634115d880dbc59e2953ded45667'),
    ('Darwin', 'x86'): ('tectonic-0.17.0-x86_64-apple-darwin.tar.gz', '7c90ef5b6ddb1eb1937e4337add5237b79338e4b9676459fa91187d24d6cdf80'),
    ('Linux', 'arm'): ('tectonic-0.17.0-aarch64-unknown-linux-musl.tar.gz', 'b10954a95404f3ab2328d2fa59a5ebab8e657f893fab096f98be8db7c0c979b8'),
    ('Linux', 'x86'): ('tectonic-0.17.0-x86_64-unknown-linux-musl.tar.gz', '8533d07f9ccbd7a65824b9e0459041bca34af1eb33daba48f59215593753a3b7'),
    ('Windows', 'x86'): ('tectonic-0.17.0-x86_64-pc-windows-msvc.zip', 'f61ce51f0b0ade1015b7de7ef368541c5424e9756ecbd0d7af97d6d48030845f'),
}


def _ev():
    return os.path.join(os.environ.get('DERS_NOTU_EV') or os.path.join(os.path.expanduser('~'), '.claude', 'ders-notu-yardimcisi'), 'tectonic')


def _ad():
    return 'tectonic.exe' if platform.system() == 'Windows' else 'tectonic'


def bul():
    yerel = os.path.join(_ev(), _ad())
    return yerel if os.path.isfile(yerel) else shutil.which('tectonic')


def paket():
    s, m = platform.system(), platform.machine().lower()
    t = 'arm' if m in ('arm64', 'aarch64') and s != 'Windows' else 'x86'   # Windows ARM, x86_64'ü kendisi çalıştırır
    if (s, t) not in DOSYA or m in ('i386', 'i686', 'armv7l'):
        raise SystemExit('KURULUM BAŞARISIZ: bu bilgisayar için hazır tectonic yok (%s %s)' % (s, m))
    return DOSYA[s, t]


def indir(url):
    if shutil.which('curl'):
        with tempfile.TemporaryDirectory() as k:
            y = os.path.join(k, 'p')
            if subprocess.run(['curl', '-fsSL', '--max-time', '300', '-o', y, url]).returncode == 0:
                with open(y, 'rb') as f:
                    return f.read()
    with urllib.request.urlopen(url, timeout=300) as r:
        return r.read()


def kur():
    ad, ozet = paket()
    print('tectonic indiriliyor (yalnız ilk seferde, ~20 MB)...', flush=True)
    try:
        veri = indir(ADRES + ad)
    except Exception as e:
        raise SystemExit('KURULUM BAŞARISIZ: tectonic indirilemedi (%s)' % e)
    if hashlib.sha256(veri).hexdigest() != ozet:
        raise SystemExit('KURULUM BAŞARISIZ: inen dosyanın özeti beklenenle aynı değil, kurulmadı')
    if ad.endswith('.zip'):
        with zipfile.ZipFile(io.BytesIO(veri)) as z:
            icerik = z.read(next(n for n in z.namelist() if os.path.basename(n) == 'tectonic.exe'))
    else:
        with tarfile.open(fileobj=io.BytesIO(veri)) as z:
            icerik = z.extractfile(next(n for n in z.getmembers() if os.path.basename(n.name) == 'tectonic')).read()
    os.makedirs(_ev(), exist_ok=True)
    yol = os.path.join(_ev(), _ad())
    with open(yol + '.yeni', 'wb') as f:
        f.write(icerik)
    os.chmod(yol + '.yeni', 0o755)
    os.replace(yol + '.yeni', yol)
    return yol


if __name__ == '__main__':
    y = bul() or (kur() if '--kur' in sys.argv else None)
    print('TECTONIC=' + y if y else 'TECTONIC YOK')
    sys.exit(0 if y else 1)
