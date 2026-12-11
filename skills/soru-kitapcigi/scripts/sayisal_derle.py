"""Sayısal soru kitapçığını LaTeX ile derler ve denetler.

python -W ignore sayisal_derle.py <work> <out.pdf> [--gordum] [--taslak]
  okur:  <work>/sorular.py, coz/*.txt, duz/*.tex, fig/*.png
  yazar: <work>/kitapcik.tex, <out.pdf>, <work>/bak_<n>.png (yalnız görülmemiş sayfalar, görselde 6 sayfa)
--gordum: önceki çalıştırmanın AÇILACAK listesindeki görsellerin hepsi açıldı.
--taslak: sonuç denetimindeki ENGEL'e rağmen derle (çözümü eksik soru, çözümsüz basılır).

Düzen: her soru yeni sayfada, çözüm sorunun altında, paragraf bölünmez, denklem kendi cümlesiyle kalır.
Sorunun son sayfasında yalnız birkaç satır kalıyorsa o soru sıkıştırılıp yeniden derlenir; kısalmıyorsa eski haline döner.
"""
import argparse, json, os, re, shutil, subprocess, sys
import pymupdf as fitz
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'ortak'))
from sayisallib import cozumler, yukle
from sayisal_denetim import rapor
import tectonic_bul
from sayfa_fark import imza

AZ_DOLU = 6.0      # cm: sorunun son sayfasındaki içerik bundan kısaysa sıkıştırma denenir
BOSLUK = 9.0       # cm: çözümün ortasında bundan büyük sayfa altı boşluğu bildirilir
UST, ALT = 60, 775  # pt: metin alanının sınırları (üst bilgi ve sayfa numarası dışarıda)

ONSOZ = r'''\documentclass[11pt,a4paper]{article}
\usepackage{amsmath,amssymb,fontspec,booktabs,fancyhdr,tikz,graphicx,enumitem,needspace,longtable,array}
\usepackage[a4paper,left=2.5cm,right=2.5cm,top=2.4cm,bottom=2.3cm,headheight=15pt]{geometry}
\usetikzlibrary{arrows.meta,patterns,calc,decorations.pathmorphing}
\usepackage{polyglossia}\setmainlanguage{turkish}
\setmainfont{DejaVuSerif}[Extension=.ttf,BoldFont=*-Bold,ItalicFont=*-Italic,BoldItalicFont=*-BoldItalic,Scale=.88]
\usepackage[hidelinks]{hyperref}
% fontspec \implies okunun '=' parçasını metin fontundan alır, ok iki ayrı kalınlıkta görünür.
\AtBeginDocument{\DeclareRobustCommand\Relbar{\mathrel{=}}}
\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}\emergencystretch=3em\tolerance=2000
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{.4pt}
\lhead{\small @UST@}\rhead{\small @AD@}\cfoot{\small\thepage}
\setlist{itemsep=1pt,topsep=2pt,leftmargin=1.6em}
\newcommand{\sik}[1]{\par\smallskip\textbf{#1)}\ }
\newcommand{\adim}[2]{\par\smallskip\textbf{Adım #1 — #2.}\ }
\newcommand{\kontrol}[1]{\par\smallskip\textit{Kontrol:} #1\par}
\newcommand{\nott}[1]{\par\smallskip\textit{Not:} #1\par}
\newcommand{\baslik}[2]{\par\noindent{\large\textbf{#1}}\hfill{\small\textbf{#2}}\par}
\newcommand{\bolumb}[1]{\begin{center}{\Large\textbf{#1}}\end{center}}
\renewcommand{\arraystretch}{1.15}
\setlength{\abovedisplayskip}{6pt plus 2pt minus 2pt}\setlength{\belowdisplayskip}{6pt plus 2pt minus 2pt}
\raggedbottom\makeatletter\@beginparpenalty=10000\makeatother\postdisplaypenalty=50\interlinepenalty=10000
\clubpenalty=10000\widowpenalty=10000\displaywidowpenalty=10000
'''
SIKI = {1: r'\parskip=3pt\abovedisplayskip=3pt\belowdisplayskip=3pt\abovedisplayshortskip=0pt\belowdisplayshortskip=3pt'
           r'\enlargethispage{14pt}',
        2: r'\parskip=2pt\abovedisplayskip=2pt\belowdisplayskip=2pt\abovedisplayshortskip=0pt\belowdisplayshortskip=2pt'
           r'\enlargethispage{20pt}'}
SEKIL_ORAN = {0: 1, 1: .9, 2: .8}      # yazı boyu hiçbir turda değişmez: kitapçık tek görünür
DIZIN_SATIR = 45                       # bu kadar satıra dek dizin tek sayfaya sığar


def duzelt(t, terim=None):
    """Çözüm gövdesini sayfa bölünmesine hazırlar: kutulu sonuç, art arda denklem ve tablo öncekinden kopmaz."""
    t = re.sub(r'^\s*%+\s*UYARI.*(?:\n|\Z)', '', t, flags=re.M)
    t = re.sub(r'(?m)^```.*\n?', '', t)
    t = re.sub(r'(?<=[^\n{\s])([ \t]*)\\sik\{(\w+)\}', r'\1\2)', t)          # cümle içindeki '\sik{c} şıkkında'
    for a, b in (terim or {}).items():
        t = re.sub(r'(?<!\w)' + re.escape(a), b, t)
    t = re.sub(r'\\sik\{(\w+)\}\s*\\adim\{([^{}]*)\}\{([^{}]*)\}', r'\\sik{\1}\\textbf{Adım \2 — \3.} ', t)
    t = re.sub(r'\\\]\s*\\\[', lambda m: '\\postdisplaypenalty=10000 \\]\n\\[', t)
    return re.sub(r'\n\s*\\begin\{center\}', lambda m: '\\nopagebreak\n\\begin{center}', t)


def tex(v, c, siki=None):
    siki, k = siki or {}, v['kitap']
    no = {x[1]: i + 1 for i, x in enumerate([x for x in v['sira'] if x[0] == 'soru'])}
    o = [ONSOZ.replace('@UST@', k['ust']).replace('@AD@', k['ad']), k['makro'], r'\begin{document}',
         r'\begin{center}{\LARGE\textbf{%s}}\\[4pt]{\Large\textbf{%s}}%s\end{center}' % (
             k['ders'], k['ad'], r'\\[6pt]' + k['alt'] if k['alt'] else '')]
    o += [g + '\n' for g in k['giris']]
    if len(v['sira']) <= DIZIN_SATIR and sum(map(len, k['giris'])) > 900:
        o.append(r'\clearpage')            # uzun girişten sonra dizin bölünmesin
    o.append(r'\begin{center}\small\begin{longtable}{@{}r>{\raggedright\arraybackslash}p{8cm}>{\raggedright\arraybackslash}p{2.9cm}lr@{}}'
             r'\toprule No&Soru&Konular&Zorluk&Sayfa\\\midrule\endhead\bottomrule\endfoot')
    for tur, x in v['sira']:
        if tur == 'bolum':
            o.append(r'\multicolumn{5}{@{}l}{\textbf{%s}}\\*' % x)
        else:
            s = v['sorular'][x]
            o.append(r'%d&%s&%s&%s&\pageref{s%d}\\' % (no[x], s['baslik'], ', '.join(s['konu']), s['zorluk'], no[x]))
    o.append(r'\end{longtable}\end{center}')
    ilk = True
    for tur, x in v['sira']:
        if tur == 'bolum':
            o.append(r'\clearpage\bolumb{%s}' % x)
            ilk = True
            continue
        s, n, d = v['sorular'][x], no[x], siki.get(x, 0)
        o.append('%%@SORU ' + x)
        o.append(r'\par\bigskip' if ilk else r'\clearpage')
        ilk = False
        o.append(r'\begingroup' + SIKI.get(d, ''))
        sekil = s['sekil']
        if isinstance(sekil, str):
            g = r'\begin{center}%s\end{center}' % sekil
        elif sekil:
            w, ad = sekil if isinstance(sekil, tuple) else (sekil, x)
            g = r'\begin{center}\includegraphics[width=%.3f\linewidth]{fig/%s.png}\end{center}' % (w * SEKIL_ORAN[d], ad)
        else:
            g = ''
        o.append(r'\begin{minipage}{\linewidth}\setlength{\parskip}{%dpt}\phantomsection\label{s%d}\baslik{Soru %d — %s}{%s}' % (
            3 if d else 5, n, n, s['baslik'], '(%s puan)' % s['puan'] if s['puan'] else ''))
        o.append(r'{\small\textbf{Konu:} %s\\\textbf{Zorluk:} %s\quad\textbf{Kaynak:} %s}\par\smallskip' % (
            ' + '.join('%s %s' % (a, v['konular'][a]) for a in s['konu']), s['zorluk'], s['kaynak']))
        o.append(s['metin'] + '\n' + g + r'\end{minipage}')
        if x in c:
            cz = r'\rule[.5ex]{.36\linewidth}{.4pt}'
            o.append(r'\par\medskip\needspace{3.5cm}{\centering%s\quad\textbf{Çözüm}\quad%s\par}\nopagebreak' % (cz, cz))
            o.append(duzelt(c[x], k['terim']))
        o.append(r'\par\endgroup')
    o.append(r'\end{document}')
    return '\n'.join(o)


def calistir(work, metin):
    """Derler. (hata cümleleri, uyarılar): LaTeX satırı, ait olduğu soruyla söylenir."""
    ad = os.path.join(work, 'kitapcik')
    with open(ad + '.tex', 'w', encoding='utf-8') as f:
        f.write(metin)
    if os.path.exists(ad + '.pdf'):
        os.remove(ad + '.pdf')
    r = subprocess.run([tectonic_bul.bul(), '--untrusted', '--keep-logs', 'kitapcik.tex'], cwd=work, capture_output=True,
                       text=True, encoding='utf-8', errors='replace')
    satir = metin.split('\n')

    def yer(n):
        for i in range(min(n, len(satir)) - 1, -1, -1):
            if satir[i].startswith('%%@SORU '):
                return satir[i][8:]
        return 'giriş'
    hata = ['%s: %s' % (yer(int(m[1])), m[2].strip()) for m in re.finditer(r'error: kitapcik\.tex:(\d+): (.*)', r.stderr)]
    if not os.path.exists(ad + '.pdf') and not hata:
        hata = [r.stderr.strip()[-800:] or 'tectonic PDF üretmedi']
    uyari = []
    if os.path.exists(ad + '.log'):
        with open(ad + '.log', encoding='utf-8', errors='replace') as f:
            log = f.read()
        uyari += ['%s: satır %s pt taşıyor' % (yer(int(m[2])), m[1]) for m in
                  re.finditer(r'Overfull \\hbox \(((?:[5-9]|\d{2,})\.\d)\d*pt too wide\).*?lines? (\d+)', log)]
        uyari += ['yazı tipinde olmayan karakter: ' + x for x in sorted(set(re.findall(r'Missing character: There is no (\S+)', log)))]
        uyari += ['tanımsız atıf: ' + x for x in sorted(set(re.findall(r"Reference `([^']+)' on page", log)))]
    return hata, sorted(set(uyari))


def doluluk(p):
    """Metin alanındaki son içeriğin sayfa başından uzaklığı (pt)."""
    y = [b[3] for b in p.get_text('blocks') if b[4].strip() and b[1] > UST - 10 and b[3] < ALT + 15]
    y += [fitz.Rect(i['bbox']).y1 for i in p.get_image_info()]
    y += [g['rect'].y1 for g in p.get_drawings() if g['rect'].y0 > UST and g['rect'].y1 < ALT + 15]
    return max(y, default=UST)


def olc(pdf, v):
    """{no: [doluluk (pt), ...]}: sorunun her sayfası"""
    sira, out = [x[1] for x in v['sira'] if x[0] == 'soru'], {}
    with fitz.open(pdf) as d:
        bas = {}
        for i, p in enumerate(d):
            for m in re.finditer(r'^Soru (\d+) — ', p.get_text(), re.M):
                bas.setdefault(int(m[1]), i)
        for n, x in enumerate(sira, 1):
            if n in bas:
                son = bas.get(n + 1, len(d))
                out[x] = [(i + 1, doluluk(d[i])) for i in range(bas[n], max(son, bas[n] + 1))]
    return out


def derle(work, v, c):
    """Sıkıştırma turlarıyla derler; (hata, uyarı, ölçü, {no: sıkıştırma})"""
    pdf, siki = os.path.join(work, 'kitapcik.pdf'), {}
    hata, uyari = calistir(work, tex(v, c, siki))
    if hata:
        return hata, uyari, {}, siki
    ilk = o = olc(pdf, v)
    for tur in (1, 2):
        aday = [x for x, s in o.items() if len(s) > 1 and s[-1][1] - UST < AZ_DOLU * 28.35 and len(s) == len(ilk[x])]
        if not aday:
            break
        siki.update({x: tur for x in aday})
        h, u = calistir(work, tex(v, c, siki))
        if h:
            return h, u, {}, siki
        uyari, o = u, olc(pdf, v)
    bos = [x for x in siki if len(o[x]) >= len(ilk[x])]     # kısalmayanı boşuna küçültme
    if bos:
        for x in bos:
            del siki[x]
        hata, uyari = calistir(work, tex(v, c, siki))
        o = olc(pdf, v)
    return hata, uyari, o, siki


def bak(work, pdf, gordum):
    """Görülmemiş sayfaları altışar altışar tek görselde toplar; açılacak dosya adlarını döndürür."""
    kayit = os.path.join(work, '.sayisal_gorulen.json')
    g = json.load(open(kayit, encoding='utf-8')) if os.path.exists(kayit) else {}
    gorulen = set(g.get('gorulen', [])) | (set(g.get('bekleyen', [])) if gordum else set())
    for f in os.listdir(work):
        if re.fullmatch(r'bak_\d+\.png', f):
            os.remove(os.path.join(work, f))
    ad, bekleyen = [], []
    with fitz.open(pdf) as d:
        yeni = []
        for i, p in enumerate(d):
            h = imza(p)
            if h not in gorulen:
                yeni.append(i)
                bekleyen.append(h)
        for k in range(0, len(yeni), 6):
            ims = []
            for i in yeni[k:k + 6]:
                pm = d[i].get_pixmap(dpi=66, clip=fitz.Rect(45, 30, 550, 812), alpha=False)
                ims.append(Image.frombytes('RGB', (pm.width, pm.height), pm.samples))
            w, h = ims[0].size
            s = Image.new('RGB', (min(3, len(ims)) * (w + 6), ((len(ims) + 2) // 3) * (h + 6)), 'gray')
            for j, im in enumerate(ims):
                s.paste(im, ((j % 3) * (w + 6), (j // 3) * (h + 6)))
            yol = os.path.join(work, 'bak_%02d.png' % (k // 6 + 1))
            s.save(yol)
            ad.append('%s (s. %s)' % (yol, ', '.join(str(i + 1) for i in yeni[k:k + 6])))
    with open(kayit, 'w', encoding='utf-8') as f:
        json.dump({'gorulen': sorted(gorulen), 'bekleyen': bekleyen}, f)
    return ad


def main():
    a = argparse.ArgumentParser()
    a.add_argument('work')
    a.add_argument('out')
    a.add_argument('--gordum', action='store_true')
    a.add_argument('--taslak', action='store_true')
    a = a.parse_args()
    work = os.path.abspath(a.work)
    if not tectonic_bul.bul():
        sys.exit('tectonic yok: önce "ortak/tectonic_bul.py --kur" çalıştır')
    v = yukle(work)
    temiz = rapor(work, v)
    if not temiz and not a.taslak:
        sys.exit('Derlenmedi: önce ENGEL satırlarını gider (taslak için --taslak).')
    hata, uyari, o, siki = derle(work, v, cozumler(work))
    for h in hata:
        print('ENGEL LaTeX', h)
    if hata:
        sys.exit(1)
    for u in uyari:
        print('UYARI', u)
    for x, s in o.items():
        for n, y in s[:-1]:
            if ALT - y > BOSLUK * 28.35:
                print('UYARI %s: sayfa %d altında %.1f cm boşluk' % (x, n, (ALT - y) / 28.35))
        if len(s) > 1 and s[-1][1] - UST < 2.5 * 28.35:
            print('UYARI %s: son sayfada (%d) yalnız %.1f cm içerik; çözümü kısalt ya da şekli küçült' % (x, s[-1][0], (s[-1][1] - UST) / 28.35))
    if len(o) != len(v['sorular']):
        print('ENGEL PDF\'te bulunamayan soru: %s' % ', '.join(x for x in v['sorular'] if x not in o))
        temiz = False
    shutil.copyfile(os.path.join(work, 'kitapcik.pdf'), a.out)
    with fitz.open(a.out) as d:
        print('%d soru, %d sayfa -> %s' % (len(o), len(d), a.out))
    if siki:
        print('Sıkıştırılan: ' + ', '.join(siki))
    ad = bak(work, a.out, a.gordum)
    print('AÇILACAK: ' + ('; '.join(ad) if ad else 'yok, görülmemiş sayfa kalmadı'))
    if ad:
        print('Hepsini açtıktan sonraki çalıştırmaya --gordum ekle.')
    print('DENETİM TAMAM' if temiz and not a.taslak else 'TASLAK: teslim edilemez')
    sys.exit(0 if temiz else 1)


if __name__ == '__main__':
    main()
