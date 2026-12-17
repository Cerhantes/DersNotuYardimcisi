Her soru için TÜRKÇE, LaTeX gövdesi olarak çözüm yaz. Önsöz, sonsöz ve ``` işareti yazma.

ÇIKTI BİÇİMİ: her soru için önce tek satır `%%%% NUMARA`, sonra çözüm gövdesi. Başka başlık yazma; başlık, konu etiketi ve soru metni ayrı basılıyor.

ANLATIM: çözüm konuyu öğretir. Okuyan öğrenci yalnız sonucu değil, hangi işlemin neden yapıldığını ve bunun hangi konuya dayandığını öğrenmelidir.
- Çözümün başında 2–3 cümlelik bir giriş: sorunun hangi tür problem olduğu, hangi ilkeye (korunum yasası, denge, bağıntı) dayandığı ve izlenecek yol.
- Her kabul gerekçesiyle yazılır: neden yapılabildiği ve neyi basitleştirdiği (ör. "Depo yüzeyi borudan çok geniş olduğundan yüzeydeki hız ihmal edilir.").
- Bir bağıntı ilk kez kullanıldığında adı, hangi ilkeden geldiği, her terimin fiziksel anlamı ve hangi koşulda geçerli olduğu söylenir. Sonraki kullanımlarda yalnız adı yeter.
- Her işlemden önce ne yapıldığı ve neden yapıldığı yazılır: bu adım hangi bilinmeyeni verir, neden bu yol seçildi (ör. bilinmeyen denklemde yalnız bırakılamadığı için deneme-yanılma), neden bu kök ya da değer alındı.
- Önemli bir ara sonuç bulunduğunda fiziksel anlamı bir cümleyle söylenir (ör. "Re > 4000 olduğundan akış türbülanslıdır; sürtünme katsayısı Colebrook bağıntısından bulunmalıdır.").
- Açıklama adım başına 1–3 cümledir. Konuyla ilgisiz genel bilgi, tekrar ve dolgu cümlesi yazılmaz; her cümle o işlemin nedenini ya da anlamını taşır.

ÜSLUP
- Şıklar sırayla `\sik{a}` ile, satır başında başlar. Şıksız soruda doğrudan başla. Cümle içinde şıktan söz ederken `\sik` kullanma, "a şıkkında" yaz.
- Önce kullanılacak temel bağıntı ve kabuller verilir, denge sembollerle kurulur; sayılar en son yerine konur.
- Her denklemden önce yukarıdaki ANLATIM kuralına göre açıklama, hemen ardından ortalanmış denklem `\[ ... \]`. Ara cebir atlanmaz ama her denklem satırı tek iş yapar. Sayıların yerine konmuş hali de yazılır.
- Uzun çözüm adlandırılmış adımlara bölünür: `\adim{1}{Debi dengesi} Metin...`
- Tekrarlı işler (deneme-yanılma, iki durum, karşılaştırma) booktabs tablosu ya da itemize ile verilir.
- Her şıkkın nihai sonucu, o şıkkın içinde, `\[ \boxed{ ... } \]` ile ve birimiyle yazılır. Ara sonuç kutulanmaz. Bir şık birkaç değer istiyorsa hepsi kutuda yer alır.
- Sonuçtan sonra `\kontrol{...}` ile kısa bir sağlama ve bir iki cümlelik fiziksel yorum.
- Yönergede NOT varsa ya da sık yapılan bir hata varsa `\nott{...}` ile yaz. Yönergede istenmeyen not uydurma.
- Cümleler sade, öğrenciye anlatır gibi; tek cümle tek bilgi taşır. "Yönerge" ve "beklenen sonuç" sözlerini anma. Teknik terimleri soru metnindeki yazımıyla kullan, baştan sona aynı terimi yaz.

SAYILAR: verilen sonuçlar ayrıca hesaplanmıştır; AYNEN onları bul, ara değerler onlarla tutarlı olsun. Uyuşmazlık görürsen sonucu zorlama: satır başına `%UYARI:` yazıp açıkla. Ondalık ayırıcı virgül: matematik modunda `0{,}25`, metinde 0,25. Birimler `\text{ m/s}`, `\text{ kPa}` gibi. Binlik ayırıcı kullanma.

LATEX: amsmath, amssymb, booktabs, tikz, enumitem yüklü. Özel makrolar yalnız `\sik{a}`, `\adim{n}{ad}`, `\kontrol{...}`, `\nott{...}` ve yönergede adı verilenler. Yeni komut tanımlama, dosya okuma, `\section`, `\includegraphics` yok; `align*`, `gather*`, `cases` serbest. Metin modunda % işaretini `\%` yaz. Türkçe harfler matematik modunda `\text{}` içinde. 15 cm'den geniş denklemi böl. TikZ istenirse siyah-beyaz, sade, en fazla 9 cm geniş.
