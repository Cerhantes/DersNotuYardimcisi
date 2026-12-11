"""ÖRNEK sayısal kitapçık içeriği (<work>/sorular.py olarak kaydedilir). Sonuçlar ornek_hesap.py'den gelir.
Kaynaktan bağımsız genel bir konudur; soru, veri ve numara her işte kaynaktan alınır."""
from sayisallib import *

kitap('Isı Transferi', 'Örnek Sorular ve Çözümleri', ust='ISI 101', alt='Düzlem duvardan 2 soru',
      giris=[r'\textbf{Kapsam.} 2.1 ve 3.1. Etikette ilk yazan konu sorunun ana konusudur.',
             r'\textbf{Zorluk.} \textit{Kolay}: tek denklem. \textit{Orta}: iki üç denklem birlikte. \textit{Zor}: iterasyon, integral '
             r'ya da birkaç konunun birleşimi. Derecelendirme bu kitapçığa aittir.',
             r'\textbf{Çözümler.} Her çözüm sorunun altındadır. Sayısal sonuçlar ayrıca hesaplanmıştır.'])
konular({'2.1': 'Fourier yasası', '3.1': 'Isıl direnç'})

bolum('Düzlem Duvar (2.1, 3.1)')
soru('2.1', 'Tuğla duvardan ısı kaybı', ['2.1'], 'Kolay', 'Örnek Kitap, Problem 2.1', r'''
Isı iletim katsayısı $k=0{,}7$ W/(m·K) olan bir duvarın alanı $A=10$ m², kalınlığı $L=0{,}2$ m'dir. Yüzeyler arasındaki sıcaklık farkı 20 °C'dir.
\sik{a} Duvardan geçen ısıyı bulunuz.
\sik{b} Kalınlık iki katına çıkarsa ısı kaybı ne olur?''',
     'Q=kA dT/L. (b) şıkkında Q, L ile ters orantılı.',
     sonuc={'a': R('2.1', 'Q'), 'b': R('2.2', 'Q')})
soru('3.1', 'Yalıtımlı duvar', ['3.1', '2.1'], 'Orta', 'Örnek Kitap, Problem 3.1', r'''
Şekildeki duvarda 0,2 m tuğla ($k_1=0{,}7$ W/(m·K)) ve 0,05 m yalıtım ($k_2=0{,}04$ W/(m·K)) vardır. Alan 10 m², toplam sıcaklık farkı 20 °C olduğuna göre geçen ısıyı bulunuz.''',
     'Seri dirençler: R1=L1/(k1 A), R2=L2/(k2 A), Q=dT/(R1+R2).',
     sonuc={'': [R('3.1', 'Rtop'), R('3.1', 'Q')]},
     sekil=r'''\begin{tikzpicture}[scale=.8,font=\small]
\draw[thick] (0,0) rectangle (2,2);\draw[thick,pattern=north east lines] (2,0) rectangle (2.6,2);
\node at (1,1){$k_1$};\node[right] at (2.7,1){$k_2$};\draw[->] (-1,1)--(-.1,1) node[midway,above]{$Q$};
\end{tikzpicture}''')
