"""Her şekli kaynağıyla yan yana gösterir ve kesim kutusunun sınırını kesen kaynak içeriğini ölçer.

python -W ignore kaynak_kiyas.py <work> <kaynak.pdf>
  <work>/figs.json ({ad: [sayfa idx, kutu (pt)]}) gerekir; <work>/parcalar.json varsa (slayt_sekil.py) slayt kipidir.
  <work>/kaynak_kiyas_<n>.png: sayfa başına 4 şekil; her satırda solda kesim, sağda kaynakta aynı bölge çevresiyle,
  kırmızı = kesim kutusu (slaytta her parçanın kutusu). Kutunun dışına taşan çizim/yazı/cisim kesiktir; kutunun içine giren
  gövde metni ya da başka şekil fazlalıktır; soldaki kesim sağdaki kutunun içeriği değilse şekil yanlıştır.

KESEN satırları (PDF'in kendi konum bilgisinden, gözden bağımsız):
  resim      kutunun aldığı gömülü resim kutudan büyük: resim kesilmiş (slaytta tek ölçüt budur)
  çizim      kitapta kutunun sınırından taşan vektör çizgi/şekil
  yazı yarım kitapta kutunun ortadan böldüğü kısa yazı
  etiket     kitapta kutunun hemen dışında kalan kısa, tek başına etiket (eksen başlığı, '(a)', ölçü harfi)
Her KESEN şeklini kıyas görselinde mutlaka incele; kaynakta da öyleyse (çerçeve, sayfa kenarı) hata değildir.
"""
import json, os, re, sys
import pymupdf as fitz
from PIL import Image, ImageDraw, ImageFont

TOL = 2.0          # pt: bu kadarlık taşma ölçüm gürültüsüdür
YAKIN = 14.0       # pt: kutunun bu kadar dışındaki kısa etiket "dışarıda kalmış" sayılır
YAKIN_CIZIM = 22.0
DPI = 110
SATIR_H = 300
SAYFA_W = 1500


def sira(n):
    return [(int(x), '') if x.isdigit() else (0, x) for x in re.findall(r'\d+|[a-z]+', n)]


def _tasma(dis, ic):
    t = {'sol': ic.x0 - dis.x0, 'üst': ic.y0 - dis.y0, 'sağ': dis.x1 - ic.x1, 'alt': dis.y1 - ic.y1}
    return {k: round(v) for k, v in t.items() if v > TOL}


def _etiket_bloklari(p):
    """Tek başına duran kısa yazı blokları: (kutu, metin). Şekil başlığı, kenar notu ve gövde metni blokları (çok satırlı
    ya da uzun) elenir; 'Fig.'/'Figure'/'Şekil' ile başlayan ve sayfa üst bilgisi de."""
    out = []
    H = p.rect.height
    for b in p.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        satirlar = [''.join(s['text'] for s in l['spans']).strip() for l in b['lines']]
        satirlar = [s for s in satirlar if s]
        metin = ' '.join(satirlar)
        r = fitz.Rect(b['bbox'])
        if not metin or len(satirlar) > 2 or len(metin) > 40 or r.y1 < 0.06 * H or r.y0 > 0.95 * H:
            continue
        if re.match(r'(Fig\.?|FIG\.?|Figure|FIGURE|Şekil|ŞEKİL|Table|TABLE|Tablo)\s*\d', metin):
            continue
        out.append((r, metin))
    return out


def kesenler(d, pg, kutular, slayt):
    """Kesim kutularının (pt) sınırını kesen kaynak içeriği: ['resim üst 32', ...]."""
    p = d[pg]
    kutular = [fitz.Rect(k) for k in kutular]
    out = []
    resimler = [fitz.Rect(i['bbox']) & p.rect for i in p.get_image_info() if fitz.Rect(i['bbox']).get_area() >= 500]
    for r in kutular:
        es = [im for im in resimler if (im & r).get_area() >= 0.8 * r.get_area()]
        if es:
            t = _tasma(min(es, key=lambda x: x.get_area()), r)
            if t:
                out.append('resim ' + ', '.join('%s %d' % kv for kv in t.items()))
    if slayt:
        return out
    birlesik = kutular[0]
    for r in kutular[1:]:
        birlesik |= r
    alan = p.rect.get_area()
    cizim = [fitz.Rect(x['rect']) for x in p.get_drawings()]
    # yatay/dikey çizginin kutusu sıfır kalınlıktadır (boş dikdörtgen kesişmez): yarım pt şişir; sayfa zeminini ele
    cizim = [fitz.Rect(c.x0 - 0.5, c.y0 - 0.5, c.x1 + 0.5, c.y1 + 0.5) for c in cizim if not c.is_infinite]
    cizim = [c for c in cizim if c.get_area() < 0.5 * alan]
    for c in cizim:
        if c.intersects(birlesik) and not birlesik.contains(c) and not c.contains(birlesik):
            t = _tasma(c, birlesik)
            if t:
                out.append('çizim ' + ', '.join('%s %d' % kv for kv in t.items()))
    g = fitz.Rect(birlesik.x0 - YAKIN_CIZIM, birlesik.y0 - YAKIN_CIZIM, birlesik.x1 + YAKIN_CIZIM, birlesik.y1 + YAKIN_CIZIM)
    for c in cizim:
        if not c.intersects(birlesik) and g.intersects(c) and c.get_area() < 0.25 * birlesik.get_area():
            out.append('çizim dışarıda')
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                y, m = fitz.Rect(s['bbox']), s['text'].strip()
                if 0 < len(m) <= 30 and birlesik.intersects(y) and not birlesik.contains(y) \
                        and (birlesik & y).get_area() > 0.15 * y.get_area():
                    out.append('yazı yarım "%s"' % m)
            m = ''.join(s['text'] for s in l['spans']).strip()
            y = fitz.Rect(l['bbox'])
            if len(m) > 45 and (birlesik & y).get_area() > 0.5 * y.get_area():
                out.append('metin içeride "%s"' % m[:40])
    g = fitz.Rect(birlesik.x0 - YAKIN, birlesik.y0 - YAKIN, birlesik.x1 + YAKIN, birlesik.y1 + YAKIN)
    for y, m in _etiket_bloklari(p):
        if not birlesik.intersects(y) and g.intersects(y):
            out.append('etiket "%s"' % m)
    return list(dict.fromkeys(out))


def _yazi():
    try:
        return ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'Carlito-Regular.ttf'), 15)
    except OSError:
        return ImageFont.load_default()


def satir(d, no, pg, kutu, parca_kutulari, yol, not_):
    p = d[pg]
    kutu = fitz.Rect(kutu)
    pay = max(0.25 * max(kutu.width, kutu.height), 30)
    alan = fitz.Rect(kutu.x0 - pay, kutu.y0 - pay, kutu.x1 + pay, kutu.y1 + pay) & p.rect
    s = DPI / 72
    pm = p.get_pixmap(dpi=DPI, clip=alan, alpha=False)
    kay = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
    dr = ImageDraw.Draw(kay)
    for k in [fitz.Rect(x) for x in parca_kutulari] or [kutu]:
        dr.rectangle([(k.x0 - alan.x0) * s, (k.y0 - alan.y0) * s, (k.x1 - alan.x0) * s, (k.y1 - alan.y0) * s],
                     outline=(220, 0, 0), width=3)
    kes = Image.open(yol).convert('RGB')
    kes = kes.resize((max(1, round(kutu.width * s)), max(1, round(kutu.height * s))))
    o = min(1.0, SATIR_H / kay.height, (SAYFA_W - 30) / (kes.width + kay.width))
    kes = kes.resize((max(1, int(kes.width * o)), max(1, int(kes.height * o))))
    kay = kay.resize((max(1, int(kay.width * o)), max(1, int(kay.height * o))))
    etiket = '%s%s   |   solda kesim, sağda kaynak (kırmızı = kesim kutusu)' % (no, ('   KESEN: ' + not_) if not_ else '')
    return etiket, kes, kay


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if len(a) != 2:
        sys.exit(__doc__)
    work, kaynak = a
    figs = json.load(open(os.path.join(work, 'figs.json'), encoding='utf-8'))
    yol_p = os.path.join(work, 'parcalar.json')
    parcalar = json.load(open(yol_p, encoding='utf-8')) if os.path.exists(yol_p) else {}
    slayt = bool(parcalar)
    d = fitz.open(kaynak)
    for f in os.listdir(work):
        if re.fullmatch(r'kaynak_kiyas_\d+\.png', f):
            os.remove(os.path.join(work, f))
    satirlar, kesen = [], []
    for no in sorted(figs, key=sira):
        pg, kutu = figs[no]
        yol = os.path.join(work, 'fig', no + '.png')
        if not os.path.exists(yol):
            continue
        pk = parcalar.get(no, [pg, []])[1]
        k = kesenler(d, pg, pk or [kutu], slayt)
        notu = '; '.join(k)
        if k:
            kesen.append(no)
            print('KESEN: %s: %s' % (no, notu[:200]))
        satirlar.append(satir(d, no, pg, kutu, pk, yol, notu[:90]))
    yazi = _yazi()
    yazilan = []
    for n in range(0, len(satirlar), 4):
        grup = satirlar[n:n + 4]
        H = sum(max(x.height, y.height) + 26 for _, x, y in grup)
        W = max(x.width + y.width + 30 for _, x, y in grup)
        sh = Image.new('RGB', (max(W, 600), H), 'white')
        dr = ImageDraw.Draw(sh)
        yy = 0
        for etiket, kes, kay in grup:
            dr.text((4, yy + 2), etiket, fill=(200, 0, 0), font=yazi)
            sh.paste(kes, (4, yy + 20))
            dr.rectangle([4, yy + 20, 4 + kes.width, yy + 20 + kes.height], outline=(0, 0, 160))
            sh.paste(kay, (kes.width + 26, yy + 20))
            yy += max(kes.height, kay.height) + 26
        ad = 'kaynak_kiyas_%d.png' % (n // 4)
        sh.save(os.path.join(work, ad))
        yazilan.append(ad)
    if not kesen:
        print('KESEN YOK: %d şeklin hiçbirinin kutusu kaynakta bir resmi%s kesmiyor' % (len(satirlar), '' if slayt else ', çizimi ya da etiketi'))
    print('AÇILACAK KIYAS SAYFALARI (hepsi): ' + ' '.join(os.path.join(work, x) for x in yazilan))
    return 0


if __name__ == '__main__':
    sys.exit(main())
