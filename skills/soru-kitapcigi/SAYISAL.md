# Sayısal soru kitapçığı

Yalnız sayısal türde okunur. Görünüm: LaTeX, siyah-beyaz, gerçek kesirli denklemler; her soru yeni sayfada, çözümü hemen altında, sonuçlar kutulu. Dosya adı `<Konu>_Cozumlu_Sorular_Sayisal.pdf`. Seçim, numaralama, kaynaklar ve kopyalama kuralları `SKILL.md`'dekiyle aynıdır; `solib`, kart düzeni, `denetim.py` ve `ornek_soru_kitapcigi.py` bu türde kullanılmaz.

Kullanıcının onayladığı düzen derleyicinin varsayılanıdır, sorulmaz: konu ve zorluk etiketi soru başında, birkaç konu varsa hepsi yazılır, ilki ana konudur; paragraf iki sayfaya bölünmez; denklem kendi cümlesinden ayrılmaz.

## İki aşama

25 sorudan çoksa iş iki oturuma bölünür: taranmış sayfa görselleri çözüm ve derleme boyunca bağlamda taşınmaz.

| Aşama | İş | Bitince |
|---|---|---|
| 1. Seçim ve hesap | adım 1–4 | `sorular.json`, `hesap.py`, `sonuc.json`, `sorular.py`, `fig/` → `<kaynak klasörü>/.kaynak/<PDF adı>/` |
| 2. Çözüm ve derleme | adım 5–9 | PDF |

Aşama 1 bitince kullanıcıya yeni oturumda (`/clear`) "`<.kaynak yolu>` klasöründen sayısal kitapçığa devam et" yazmasını öner; hemen devam etmek isterse et. Aşama 2'de `.kaynak/<PDF adı>/` klasörü `<work>` olarak kopyalanır, kaynak PDF yeniden okunmaz.

## Akış

1. **LaTeX derleyicisi:** `$PY -W ignore $SK/../../ortak/tectonic_bul.py`. `TECTONIC YOK` derse kullanıcıya söyle (resmî sürüm, ~20 MB, GitHub'dan, yönetici hakkı istemez), onaylarsa `--kur` ile kur. İlk derleme LaTeX paketlerini de indirir, 1–3 dk sürebilir.
2. **Seçim ve şekiller:** `SKILL.md` 1–6. adımlar. Sayısal sorular `sorular.json`'da `"sayisal": true`. Hem hesap hem yorum isteyen soru sayısaldır, bölünmez. Şekil `<work>/fig/<no>.png`; taraması okunmuyorsa TikZ ile yeniden çiz.
3. **Hesap:** `hesap.py` her şıkkın nihai sonucunu `h.kaydet(no, ad, deger, birim, ondalik)` ile yazar (kalıp `examples/ornek_hesap.py`). Kaynakta cevap varsa karşılaştır; kaynağın hatasını yönergeye `NOT yaz: ...` olarak ekle. Hesap çözümden **önce** biter: çözümü yazan model sayı bulmaz, verilen sayıya götürür.
4. **İçerik:** `<work>/sorular.py` (kalıp `examples/ornek_sayisal.py`, önce onu oku). `sonuc` sözlüğü denetimin ölçüsüdür, şık şık doldurulur:

   | Şıkkın istediği | Yazım |
   |---|---|
   | Sayı | `{'a': R('6.83', 'd')}`; birkaç değer varsa liste |
   | İfade | `{'a': []}`: kutu aranır |
   | Çizim ya da yorum (şıksız sözel soru: `{'': None}`) | `{'a': None}`: kutu aranmaz |
   | Şıksız soru | `{'': [...]}` |

   Sonucu sorunun istediği birimde yaz (km/saat isteniyorsa m/s değil). Yönerge kısa tutulur: kullanılacak bağıntı, kabuller ve gerekçeleri, yöntemin neden seçildiği (çözüm bunları anlatacak), iterasyon tablosunun satırları, şekilden okunan bilgi, gerekiyorsa `NOT yaz:`. Aynı çizim birkaç soruda geçiyorsa `kitap(makro=...)` ile bir kez tanımla, yönergede adını ver.
5. **Çözümler:** kimin yazacağı `SKILL.md` 3. adımda sorulup `sorular.json`'da `cozen` olarak kaydedildi; ona uy. Kayıt yoksa (eski iş) 3. adımdaki gibi `--gemini-var` ile bak ve `AskUserQuestion` ile sor. Önceki bir işteki izin bu işe geçmez.
   - Gemini: `PYTHONPATH=$SK/scripts $PY -W ignore $SK/scripts/cozdur.py <work> --model gemini-4-neon-high` (arka planda çalıştır). Kişisel bilgi, sınav kâğıdındaki ad ve numara soru metnine yazılmaz.
   - Claude: `$SK/COZUM_KURALI.md`'yi oku, çözümleri beşer beşer `<work>/coz/001.txt`, `002.txt`… dosyalarına Write ile yaz (kalıp `examples/ornek_sayisal_coz.txt`).
6. **Derle:** `PYTHONPATH=$SK/scripts $PY -W ignore $SK/scripts/sayisal_derle.py <work> <work>/out.pdf`. Önce sonuçları şık şık karşılaştırır, `ENGEL` varsa derlemez.
   - `ENGEL ... kutuda yok`: önce `sonuc`'un şıkkını ve birimini kontrol et. Çözüm yanlışsa `cozdur.py ... --yalniz <no>` ile yeniden yazdır ya da `<work>/duz/<no>.tex`'e düzeltilmiş çözümü yaz. `sonuc`'u çözüme uydurmak için değiştirme.
   - `OKU` satırı varsa `<work>/oku.txt`'yi oku: uyuşmayan, `%UYARI` yazılmış ve zor sorular oradadır. **Diğer çözümleri baştan sona okuma**; denetim sonuçlarını zaten karşılaştırdı. `%UYARI` çoğu kez yönergedeki bir yazım hatasını gösterir: doğruysa yönergeyi düzelt.
   - Aynı terim iki türlü yazılmışsa `kitap(terim={'eşentropili': 'izentropik'})`.
   - Sorunun son sayfasında az satır kalırsa derleyici o soruyu kendisi sıkıştırır. `UYARI` kalırsa şekli küçült ya da `duz/` ile çözümü kısalt; düzen için derleyiciyi değiştirme.
7. **Gözle kontrol:** `AÇILACAK` listesindeki `bak_*.png` görsellerinin hepsini aç (altı sayfa bir görselde). Denklem taşması, şekil, boş kalan yer, çakışan yazı ara; kuşkulu sayfayı tek başına 110 dpi render et. Hepsini açtıktan sonraki derlemeye `--gordum` ekle; açmadıysan ekleme. Görsel boş ya da `media removed` dönerse görülmemiş sayılır.
8. **Başlık kontrolü (son kontrol):** `SKILL.md`'deki "Başlık kontrolü" bölümünü uygula.
9. **Teslim:** son derleme `DENETİM TAMAM` demeden bitirme. PDF'i kaynağın klasörüne; `sorular.json`, `hesap.py`, `sonuc.json`, `sorular.py`, `coz/`, `duz/`, `fig/` → `.kaynak/<PDF adı>/`. Raporda şunları söyle: soru ve sayfa sayısı, zorluk dağılımı (derecelendirme kitapçığa ait), çözümleri kimin yazdığı, kaynakta bulunan hatalar, çıkarılan sorular, başlık kontrolünün sonucu. Denetimin sınırını da yaz: kutulu sonuçlar hesapla karşılaştırıldı, ara adımlar yalnız `OKU` listesindeki sorularda okundu.
