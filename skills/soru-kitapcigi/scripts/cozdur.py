"""Çözümleri yazdırır: istem = COZUM_KURALI.md + soru metni + yönerge + hesaplanmış sonuçlar.

python -W ignore cozdur.py <work> --model gemini-4-neon-high [--yalniz 6.83,6.84]
    Gemini (agy komut satırı) beşerli gruplar halinde yazar -> <work>/coz/NN.txt; eksik kalanları bir kez daha ister.
    Soru metinleri Google'a gider: önce kullanıcıya sorulmuş olmalı.
python -W ignore cozdur.py --gemini-var
    Gemini kullanılabilir mi: 'GEMINI: VAR <yol>' ya da 'GEMINI: YOK'. Hiçbir şey göndermez.
python -W ignore cozdur.py <work> --istem [--yalniz ...]
    Hiçbir yere göndermez; istemi basar (çözümü Claude'un kendisi yazacaksa).
--model verilince yalnız çözümü olmayan sorular istenir; --yalniz verilen sorular çözümü olsa da yeniden yazılır.
"""
import argparse, concurrent.futures as cf, os, re, shutil, subprocess, sys
from sayisallib import cozumler, yukle
from sayisal_denetim import rapor

GRUP, PARALEL, SURE = 5, 4, 1500
KURAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'COZUM_KURALI.md')


def soru_istemi(s, konular):
    son = '; '.join('%s%s' % (k + ') ' if k else '', 'çizim/yorum, kutulanmaz' if d is None else ', '.join(d) or 'ifade, yönergede') for k, d in s['sonuc'].items())
    return '\n==== NUMARA %s: %s\nKONULAR: %s\nSORU:\n%s\n\nHESAPLANMIŞ SONUÇLAR: %s\nYÖNERGE: %s\n' % (
        s['no'], s['baslik'], ', '.join(konular[k] for k in s['konu']), s['metin'], son, s['yonerge'])


def istem(v, nolar):
    with open(KURAL, encoding='utf-8') as f:
        kural = f.read()
    return ('Sen "%s" dersinin öğretim üyesisin. Araç kullanma, dosya açma, dosya yazma; cevabı doğrudan metin olarak ver.\n\n' % v['kitap']['ders']
            + kural + ''.join(soru_istemi(v['sorular'][n], v['konular']) for n in nolar))


def gonder(work, v, no, nolar, model):
    bos = os.path.join(work, 'bos')       # agy'nin göreceği klasör boştur
    os.makedirs(bos, exist_ok=True)
    try:
        r = subprocess.run([shutil.which('agy'), '-p', istem(v, nolar), '--model', model, '--mode', 'plan', '--sandbox'], capture_output=True,
                           text=True, encoding='utf-8', errors='replace', timeout=SURE, cwd=bos, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return no, nolar, 'süre doldu'
    if '%%%%' not in r.stdout:
        return no, nolar, (r.stderr or r.stdout).strip()[-300:] or 'boş cevap'
    with open(os.path.join(work, 'coz', '%03d.txt' % no), 'w', encoding='utf-8') as f:
        f.write(r.stdout)
    return no, nolar, ''


def main():
    a = argparse.ArgumentParser()
    a.add_argument('work', nargs='?')
    a.add_argument('--gemini-var', action='store_true')
    a.add_argument('--model')
    a.add_argument('--istem', action='store_true')
    a.add_argument('--yalniz', default='')
    a = a.parse_args()
    if a.gemini_var:
        yol = shutil.which('agy')
        print('GEMINI: VAR ' + yol if yol else 'GEMINI: YOK')
        return
    if not a.work:
        sys.exit('<work> gerekli')
    work = os.path.abspath(a.work)
    v = yukle(work)
    sec = [x for x in re.split(r'[,\s]+', a.yalniz) if x]
    yok = [x for x in sec if x not in v['sorular']]
    if yok:
        sys.exit('sorular.py içinde yok: ' + ', '.join(yok))
    if a.istem:
        print(istem(v, sec or [n for n in v['sorular'] if n not in cozumler(work)]))
        return
    if not a.model:
        sys.exit('--model ya da --istem ver')
    if not shutil.which('agy'):
        sys.exit('agy yok: çözümleri --istem çıktısına göre Claude yazar')
    os.makedirs(os.path.join(work, 'coz'), exist_ok=True)
    nolar = sec or [n for n in v['sorular'] if n not in cozumler(work)]
    for deneme in range(2):
        if not nolar:
            break
        son = max([int(m[1]) for m in (re.match(r'(\d+)', f) for f in os.listdir(os.path.join(work, 'coz'))) if m] or [0])
        gruplar = [nolar[i:i + GRUP] for i in range(0, len(nolar), GRUP)]
        yazilan = set()
        with cf.ThreadPoolExecutor(PARALEL) as ex:
            for f in cf.as_completed([ex.submit(gonder, work, v, son + i + 1, g, a.model) for i, g in enumerate(gruplar)]):
                no, g, hata = f.result()
                if not hata:
                    with open(os.path.join(work, 'coz', '%03d.txt' % no), encoding='utf-8') as h:
                        yazilan |= set(re.findall(r'^%%%%[ \t]*(?:ID[ \t]+|NUMARA[ \t]+)?(\S+)', h.read(), re.M))
                print('grup %d: %s%s' % (no, ', '.join(g), '  HATA ' + hata if hata else ''), flush=True)
        nolar = [n for n in nolar if n not in yazilan]
    if nolar:
        print('YAZILMADI: ' + ', '.join(nolar))
    sys.exit(0 if rapor(work, v) else 1)


if __name__ == '__main__':
    main()
