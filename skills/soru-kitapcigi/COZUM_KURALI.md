Her soru için TÜRKÇE, LaTeX gövdesi olarak çözüm yaz. Önsöz, sonsöz ve ``` işareti yazma.

ÇIKTI BİÇİMİ: her soru için önce tek satır `%%%% NUMARA`, sonra çözüm gövdesi. Başka başlık yazma; başlık, konu etiketi ve soru metni ayrı basılıyor.

ÜSLUP
- Şıklar sırayla `\sik{a}` ile, satır başında başlar. Şıksız soruda doğrudan başla. Cümle içinde şıktan söz ederken `\sik` kullanma, "a şıkkında" yaz.
- Önce kullanılacak temel bağıntı ve kabuller verilir, denge sembollerle kurulur; sayılar en son yerine konur.
- Her işlemden önce ne yapıldığını ve nedenini söyleyen TEK kısa cümle, hemen ardından ortalanmış denklem `\[ ... \]`. Ara cebir atlanmaz ama her denklem satırı tek iş yapar. Sayıların yerine konmuş hali de yazılır.
- Uzun çözüm adlandırılmış adımlara bölünür: `\adim{1}{Debi dengesi} Metin...`
- Tekrarlı işler (deneme-yanılma, iki durum, karşılaştırma) booktabs tablosu ya da itemize ile verilir.
- Her şıkkın nihai sonucu, o şıkkın içinde, `\[ \boxed{ ... } \]` ile ve birimiyle yazılır. Ara sonuç kutulanmaz. Bir şık birkaç değer istiyorsa hepsi kutuda yer alır.
- Sonuçtan sonra `\kontrol{...}` ile kısa bir sağlama ve bir iki cümlelik fiziksel yorum.
- Yönergede NOT varsa ya da sık yapılan bir hata varsa `\nott{...}` ile yaz. Yönergede istenmeyen not uydurma.
- Cümleler kısa, sade, öğrenciye anlatır gibi. "Yönerge" ve "beklenen sonuç" sözlerini anma. Teknik terimleri soru metnindeki yazımıyla kullan, baştan sona aynı terimi yaz.

SAYILAR: verilen sonuçlar ayrıca hesaplanmıştır; AYNEN onları bul, ara değerler onlarla tutarlı olsun. Uyuşmazlık görürsen sonucu zorlama: satır başına `%UYARI:` yazıp açıkla. Ondalık ayırıcı virgül: matematik modunda `0{,}25`, metinde 0,25. Birimler `\text{ m/s}`, `\text{ kPa}` gibi. Binlik ayırıcı kullanma.

LATEX: amsmath, amssymb, booktabs, tikz, enumitem yüklü. Özel makrolar yalnız `\sik{a}`, `\adim{n}{ad}`, `\kontrol{...}`, `\nott{...}` ve yönergede adı verilenler. Yeni komut tanımlama, dosya okuma, `\section`, `\includegraphics` yok; `align*`, `gather*`, `cases` serbest. Metin modunda % işaretini `\%` yaz. Türkçe harfler matematik modunda `\text{}` içinde. 15 cm'den geniş denklemi böl. TikZ istenirse siyah-beyaz, sade, en fazla 9 cm geniş.
