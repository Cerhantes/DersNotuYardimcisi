---
name: soru-kitapcigi
description: Use when the user asks for a solved question booklet ("soru kitapçığı", "çözümlü sorular", "soruları çöz", "bölüm sonu problemlerini çöz", "soru bankası") from a textbook's end-of-chapter problems or from a question-set PDF, in any course. Selects the questions that belong to the topics the user names, keeps each question and its solution together on one card labelled with its topic, and adds the book's figures and tables a question depends on. For notes without solved problems use ders-notu or tekrar-notu instead. Starts by asking only for the source file path.
---

# Soru Kitapçığı (Kaynaktan Türkçe Çözümlü Soru PDF'i)

Ders kitabının bölüm sonu problemlerinden ya da toplu soru PDF'lerinden, belirtilen konulara giren soruları seçip konu konu dizilmiş, Türkçe **çözümlü soru kitapçığı** üretir. Altyapı `scripts/` içindedir; her seferinde `sorular.json`, `hesap.py` ve içerik betiği yazılır. Skill hiçbir derse bağlı değildir.

## İki tür

| Tür | Sorular | Görünüm | Nasıl |
|---|---|---|---|
| **Sayısal** | Hesap ya da türetim isteyen; hesap ve yorumu birlikte isteyen | LaTeX, gerçek kesirli denklem, her soru yeni sayfada | Sınıflandırmadan sonra **`$SK/SAYISAL.md`'yi oku** ve oradan devam et |
| **Sözel** | Açıklama, karşılaştırma, sayma isteyen | Renkli kartlar | Bu dosya |

- Tür sorulmaz, sorulardan anlaşılır. İki tür de varsa **iki ayrı PDF** yapılır: `<Konu>_Cozumlu_Sorular_Sayisal.pdf` ve `..._Sozel.pdf`. Kullanıcı tek kitapçık isterse ya da bir türden en çok 3 soru varsa hepsi çoğunluktaki türde basılır.
- Seçim ve `sorular.json` ortaktır, bir kez yapılır. İkinci kitapçık yeni oturumda `.kaynak/` içindeki listeden devam eder.

## Sözel kitapçığın biçimi (kullanıcının standardı)

- **Soru ve çözüm tek karttır.** Kart bir sayfaya sığıyorsa bölünmez. Sığmıyorsa adım arasından bölünür, bant `(devam)` ile tekrar eder; soru metni ile çözümün başı aynı sayfada kalır.
- **Bant:** `Soru 5.82` ve sağda sorunun konu başlığı. Birkaç konu birlikte gerekiyorsa `KARMA · 5.2 Katılaşma + 5.8 Kum Döküm`.
- **Kart sırası:** soru metni, gerekirse kitaptan şekil ve tablo, `ÇÖZÜM`, adımlar, `Sonuç` kutusu, kısa not.
- **Numaralar kaynakla aynıdır;** sorunun verileri ve değerleri değiştirilmez.
- **Sayfa düzeni önceliklidir:** kartlar ölçülür, aynı konu içinde en az boşluk kalacak biçimde sayfalara dağıtılır (otomatik). Numara sırası korunmaz; konular karışmaz, `bagli` sorular yan yana kalır.
- **Belge:** kapak, içindekiler, konu başına soru numaralı dizin, kapsam notu, konu konu kartlar.
- Çıktı: `<kaynağın klasörü>/<Konu>_Cozumlu_Sorular.pdf`. Dil Türkçe, ondalık ayırıcı virgül.

Yasaklar: şekli olmayan "şekilden" sorusu, kaynağı belirtilmeden kullanılan tipik değer, kontrol edilmemiş sayısal sonuç, yeni soru uydurmak.

## Seçim

- Konuları kullanıcı yazar ya da ders belgesinden (DUB) çıkarılır. Belli değilse konu listesi sorulur.
- Konuya giren soruların **tamamı** alınır. Kullanıcı sayı verirse farklı alt konu ve türlerden o kadar soru seçilir.
- Karma soru, ana konusu kapsamdaysa alınır ve ana konunun altına yazılır. Çözümü esas olarak kapsam dışı konuyu gerektiriyorsa çıkarılır ve kapsam notunda anılır.
- Sınavda çıkmayacak türden, çözümü çok uzun tablo gerektiren sorular (kabaca 20 satırdan uzun) alınmaz; `cikarilan` listesine ve kapsam notuna yazılır.
- Kitap verisine dayanan soru kitaptan tamamlanır. Kitapta da bulunamayan değer için `varsayim=` ile açıkça varsayım yapılır ya da soru nedeniyle birlikte çıkarılır.

## Ortam (Windows / Mac / Linux)

Kullanıcının elle bir şey kurması gerekmez.

- `SK` = bu skill yüklenirken en üstte yazan **Base directory** yolu (yolu varsayma). `DN=$SK/../ders-notu`.
- **İşe başlarken bir kez:** Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File "$SK/../../ortak/kur.ps1"`; Mac/Linux: `bash "$SK/../../ortak/kur.sh"`. İlk seferde 1–3 dk sürer, kullanıcıya haber ver.
- Çıktının son satırı `PY=<yol>`. Sistemdeki `py`/`python` kullanılmaz. `KURULUM BAŞARISIZ` derse mesajı ilet.
- Her komutta `PYTHONIOENCODING=utf-8` ve `$PY -W ignore`. Komutlar Bash sözdizimindedir.

## Renk

Renkler yalnız `ortak/tema.py` paletinden gelir: `petrol kiremit yesil hardal mavi kirmizi turkuaz zeytin`. Her `konu()` sıradaki rengi alır; `konu('...', renk='yesil')` ile seçilebilir. Karma bant sabit renktedir. Hex renk yazma, koyu dolgulu bant kullanma.

## Konum bağımsızlığı

Bütün yollar mutlak. `<work>` = oturum scratchpad'i varsa `<scratch>/sk-<konu>`, yoksa `$TEMP/soru-kitapcigi/<konu>`. Son PDF kaynağın klasörüne yazılır; yazılamıyorsa sor. Ders belgesi kaynağın klasöründe ve üst klasöründe aranır.

## Akış

0. **Yalnızca kaynak yolunu iste.** Birden çok kaynak verilebilir (ör. toplu soru PDF'i + kitap). Toplu soru PDF'i verildiyse aynı klasörde ya da mesajda kitap var mı bak; şekil ve tablolar kitaptan gelir.
   - **Birden çok soru kaynağı** (ör. bölüm bölüm problem slaytları + ayrı örnek soru PDF'i): her kaynak kendi `bolum()`'ünde, kaynağın adıyla ("Bölüm 3 Problemleri", "Bölüm 3 Örnek Soruları (PDF)"); konular bölümün içinde. Kaynaklar konulara karıştırılmaz. Numara biçimi kaynağı göstermiyorsa (iki kaynakta da `3-42` gibi) kapakta açıkla.
   - **Google Drive klasörü:** Drive bağlayıcısı varsa onu kullan. Yoksa ve klasör herkese açıksa: `$PY -W ignore $SK/../../ortak/drive_klasor.py <bağlantı> <work>/drive` → alt klasörlerle birlikte `envanter.json` ve `pdf/`. `BOŞ` dönerse kullanıcıdan "bağlantıya sahip herkes" paylaşımı iste. Dosyaları yalnız oku; metni olmayan (taranmış) PDF'leri görüntü olarak aç.
   - **Geçmiş sınavlar:** ayrı `bolum('Geçmiş Sınavlar ...')`, sınav başına bir `konu()` (dönem ve tarih), tarih sırasıyla; içerik betiğinde sınav başına ayrı dosya. Numara kaynakta yoksa `V<yıl><dönem>-<soru>` (G güz, B bahar, Y yaz). Kapsam dışı konudaki sorular (ör. geçici rejim, taşınım, sonlu fark) alınmaz, kapsam notunda yazılır. Sınav çözümleri genelde taranmış el yazısıdır: her kartta `notu=` ile kaynakla karşılaştırma ve kaynaktaki hatalar; çözüm sayfası boş ya da okunamıyorsa `claude=`. **Aynen tekrar edilen soru ayrı kart olmaz:** ilk sorulduğu kartın notuna "… sınavında tekrar soruldu" yazılır, tekrarın ek şıkları o karta eklenir. Sayıları farklı benzer soru ayrı karttır.
   - **PowerPoint (.pptx):** `$PY -W ignore $SK/../../ortak/pptx_slayt.py <sunum.pptx> <work>/sl --onek b3` → sunum sırasıyla slayt PNG'leri ve `slaytlar.txt`. Yalnız metin içeren slayt PNG'de boş görünür, metni `slaytlar.txt`'tedir; el yazısı ve görsel sorular PNG'den görerek okunur. Şekiller bu PNG'lerden kesilir.
1. **Envanter:** `$PY -W ignore $SK/../../ortak/envanter.py $B` → içindekiler ve önceki içerik betikleri. Konuları ve problem sayfalarını belirle, sonra `envanter.py $B <problem aralıkları> --work <work>`. Bu adımda yalnız soru sayfaları okunur; konu anlatımı için 4. adıma bak. Metni okunmayan (taranmış) sayfaları `$SK/../formul-kagidi/scripts/review.py $B <work> 130 --pages n` ile render edip görerek oku.
2. **Sınıflandır:** kapsama giren soruları `<work>/sorular.json`'a yaz:
   ```json
   {"cozen": "gemini", "sorular": [{"no": "5.82", "konular": ["5.2 ...", "5.8 ..."], "sayfa": 412, "sekiller": ["5.10"], "tablolar": ["8.3"], "bagli": "5.84", "sayisal": true, "cevap": "≈ 0,5 dk"}],
    "cikarilan": [{"no": "5.92", "neden": "..."}]}
   ```
   `konular`da ilki ana konudur ve bantta aynen yazılan metinle eşleşir. `cozen` (3. adımda yazılır), `sekiller`, `tablolar`, `bagli`, `sayisal`, `cevap` isteğe bağlıdır; `cevap` kaynakta cevap varsa yazılır.
3. **Çözmeden önce sor:** konu başına soru sayısını ve toplamı `AskUserQuestion` ile bildir: devam mı, daraltılsın mı? Soru sayısı token'ı doğrudan belirler; 100 soru üzerinde bunu açıkça söyle. Tür dağılımını da yaz (kaç sayısal, kaç sözel).
   - **Sayısal soru varsa aynı `AskUserQuestion`'a ikinci soru ekle: çözümleri kim yazsın?** Önce `PYTHONPATH=$SK/scripts $PY -W ignore $SK/scripts/cozdur.py --gemini-var` çalıştır. `GEMINI: VAR` ise seçenekler: "Gemini yazsın (Claude token'ı harcanmaz; soru metinleri Google'a gönderilir)" ve "Claude yazsın". `GEMINI: YOK` ise soruyu atla, çözümleri Claude yazar; raporda Gemini'nin kurulu olmadığını söyle. Cevabı `sorular.json`'a `"cozen": "gemini"` ya da `"claude"` olarak yaz: ikinci oturum yeniden sormaz. Sözel çözümleri her zaman Claude yazar. Sayısal kitapçık için buradan sonra `SAYISAL.md` geçerlidir (şekiller için 5. ve 6. adıma döner).
4. **Okuma, soru türüne göre:** soru sayfaları dışında yalnız gereken kadar okunur; konu başlıkları içindekilerden gelir.
   - **Sayısal soru:** yalnız dayandığı denklem, tablo ya da şeklin sayfası. `$PY -W ignore $SK/../../ortak/envanter.py $B --bul 8.30,8.4` ile bul, `envanter.py $B 495-495 --work <work>` ile çıkar, `metin_NN.txt` parçalarını `cat` ile oku (Read satır numarası ekler). Veri kitap tablosundaysa tahmin etme, tabloyu oku.
   - **Sözel soru:** konunun kendi alt bölümü okunur, cevap kitabın maddeleriyle yazılır; kitap "şu kadar neden, şu kadar görev" sayıyorsa hepsi verilir, olumsuz yönler de atlanmaz. Bölümün tamamı, özet ve kaynakça okunmaz.
   - **Çok uzun alt bölüm (kabaca 10 sayfadan uzun):** tamamı değil, sözel soruların ilgilendirdiği sayfalar okunur.
   - Soru başka bir bölüme gönderiyorsa (ör. `see Section 4.4.4`) ve cevap için gerekliyse o sayfa da okunur.
5. **Şekiller:** `$PY -W ignore $SK/../../ortak/envanter.py $B --sekil-eksik 5.1,5.2` → yalnız `EKSİK ŞEKİL` satırındakiler kesilir: `$PY -W ignore $DN/scripts/detect_figs.py $B <work> <ilk> <son>` → `$PY -W ignore $DN/scripts/crop_figs.py $B <work>` → temas sayfalarını ve `kaynak_kiyas_*.png` kıyas sayfalarını aç (kesim | kaynak, kırmızı = kesim kutusu; `KESEN` satırlı şekle özellikle bak) (hata düzeltmeleri `ders-notu` skill'inde: `split.json`, `over.json`) → `envanter.py $B --sekil-kaydet <work> --yalniz <eksik numaralar>` (aralıktaki eski, elle düzeltilmiş kesimler ezilmez). Sonra `envanter.py $B --sekil-al <work>`. Problem şekilleri (`FIGURE P5–32` gibi) varsayılan başlık aramasına takılmaz: `--cap` ver ya da `over.json` ile kes; numarasız şekle soru numarasıyla ad ver. Kitap tabloları değerleriyle `TB(..., baslik='Tablo n – Açıklama')` ile yazılır.
6. **Bağlı sorular:** "Problem 5.84'teki yolluk" gibi soruda eksik veri karta eklenir; hem `sorular.json`'a hem `soru(..., bagli='5.84')`'e yazılır, iki soru yan yana kalır.
7. **Hesap:** `<work>/hesap.py` (kalıp `$SK/examples/ornek_hesap.py`), `PYTHONPATH=$SK/scripts $PY -W ignore <work>/hesap.py <work>`. Kartta yazılacak sonuçları `h.kaydet(no, ad, deger, birim, ondalik)` ile kaydet, ara değerleri kaydetme. Kaynakta cevap varsa karşılaştır, uyuşmazlığı raporla.
8. **İçerik:** önce `$SK/USLUP.md` ve `$SK/examples/ornek_soru_kitapcigi.py`'yi oku. Konu konu `<work>/p01.py`, `p02.py`… **Write aracıyla** yaz (ilki `start` ve `kapak`, sonuncusu `make()`), `cat p*.py > kitapcik.py`. Sonuçlar elle değil `R(no, ad)` ile yazılır.
9. **Derle:** `PYTHONPATH=$SK/scripts $PY -W ignore <work>/kitapcik.py <work>/out.pdf <work>`. stderr'deki `VARSAYIM` ve `UYARI` satırlarına bak. Düzeltmeyi ilgili `pNN.py` parçasında `Edit` ile yap, parçayı baştan `Write` etme. Bağlam sıkıştırıldıysa soru sayfalarını baştan okuma: yalnız yazacağın ya da düzelteceğin sorunun sayfasını oku. Açtığın görseli, dosyası değişmedikçe yeniden açma.
10. **Denetle:** `$PY -W ignore $SK/scripts/denetim.py <work>/out.pdf <work>`. `DENETİM TAMAM` görmeden bitirme. Sayısal sorular ayrı kitapçıktaysa `--sozel` ekle. `UZUN KART` sayfalarına bak, `CEVAP KARŞILAŞTIR` satırlarını çözümle karşılaştır.
    - **Kaynak listesiyle karşılaştır:** her kaynağın sorularını (slayt slayt, sayfa sayfa) `sorular.json` ile eşle; eksik ya da kaynakta olmayan soru kalmasın, her kart doğru bölümde dursun. Denetim betiği yalnız `sorular.json` ile kitapçığı karşılaştırır, kaynağa bakmaz.
11. **Gözle kontrol:** `$PY -W ignore $SK/../../ortak/sayfa_fark.py <work>/out.pdf <work>` → yalnız `AÇILACAK` görsellerini aç, `TAŞMA` ve `BÖLÜNMÜŞ HÜCRE?` satırlarını gider. `AÇILACAK` listesinin hepsini açtıktan sonraki çalıştırmaya `--gordum` ekle; açmadan yeniden derlediysen ekleme, liste yeniden verilir. Görüntü aracının sonucu boş ya da `media removed` dönerse o görsel görülmemiş sayılır: yeniden aç; görmediğin sayfa için "temiz" deme.
    - **Kırpık şekil:** `$PY -W ignore $SK/../../ortak/sekil_kenar.py <work>/fig` → her `KENAR` satırının şeklini kaynağıyla karşılaştır; kesik yazı/çizgi varsa kesimi genişlet, komşu yazıdan kalan izi beyazlat. Küçük ölçekli temas sayfasında bu kesikler kolay kaçar.
12. **Başlık kontrolü (son kontrol):** aşağıdaki "Başlık kontrolü" bölümünü uygula.
13. **Kopyala ve raporla:** PDF'i `dirname $B`'ye; `kitapcik.py`, `hesap.py`, `sorular.json`, `sonuc.json`'u `<dirname $B>/.kaynak/<PDF adı>/` içine kopyala. Rapor: yol, sayfa ve soru sayısı, çıkarılanlar ve nedenleri, varsayımlar, cevap karşılaştırması, başlık kontrolünün sonucu, soru dışında okunan sayfalar. Kullanıcı sıradaki belgeyi isterse yeni oturumda (`/clear`) başlamasını öner: gereken her şey `.kaynak/` içinde, bu oturumun kaynak metni ve betiği bağlamda boşuna taşınır.

## Başlık kontrolü (iki türde de, teslimden önce)

Soruları başlıklara dağıtan Claude kendi dağıtımını zor eleştirir; bu yüzden son kontrolü ayrı bir ajan yapar. Kullanıcı bunu standart adım olarak istedi, ayrıca sorma.

1. `PYTHONPATH=$SK/scripts $PY -W ignore $SK/scripts/baslik_kontrol.py <work>` (sözel PDF `<work>/out.pdf` değilse yolunu ekle). Sondaki `İSTEM:` satırı görev dosyasının yoludur.
2. `Agent` aracını bir kez çağır: `subagent_type: "general-purpose"`, `model: "sonnet"`, istem: "`<İSTEM yolu>` dosyasını oku ve içindeki görevi yap." Dosyaları kendin okuma. `Agent` aracı yoksa görevi kendin yap ve raporda söyle.
3. Son satırdaki `BAKILAN` sayısı soru sayısıyla aynı değilse kontrol eksiktir, ajana eksik soruları tamamlat.
4. Bulgular öneridir: her birini sorunun metni ve çözümüyle kendin doğrula. Haklıysa başlığı ya da konu etiketini içerik betiğinde ve `sorular.json`'da düzelt, yeniden derle, denetle ve değişen sayfalara bak. Haklı değilse değiştirme. Düzeltmeden sonra ajanı yeniden çağırma.
5. Raporda yaz: kaç soruya bakıldı, ne düzeltildi, hangi öneri neden kabul edilmedi.

## Çözümlerin güvenilirliği

- Kaynakta cevap yoksa çözümü Claude yapar; `kapak(..., kaynakta_cevap=False)` bunu kapağa yazar.
- Kaynakta cevap varsa `kaynakta_cevap=True`, çözüm cevapla karşılaştırılır.
- **Bir kısmının çözümü kaynakta varsa** `kaynakta_cevap='kismen'`; çözümü olmayan her kartta `soru(..., claude=True)` → kartın başında "Çözüm Claude'a aittir". Çözümün yalnız bir şıkkı Claude'unsa `claude="(c) şıkkı Claude'a aittir."`. Derleme bu kartları `CLAUDE ÇÖZÜMÜ:` satırında listeler; raporda say.
- Soruda ve kaynakta olmayan sayısal veri (malzeme özelliği vb.) kitaptan alınırsa `varsayim=` ile hangi tablodan alındığı yazılır.
- Emin olunmayan çözüm kesin gibi yazılmaz: `notu=` ile söylenir ve raporda listelenir.
- Kitapta karşılığı bulunmayan açıklama genel bilgi olarak `notu=` ile belirtilir; kitabın verdiği bilgiyle karıştırılmaz.

## solib API (`from solib import *`)

```python
d = start(out, work, 'KONU', 'Konu – Çözümlü Sorular', 'Kaynak: Yazar, Kitap')
kapak(['<b>Kapsam:</b> ...'], kaynakta_cevap=False, kapsam_notu='Çıkarılan sorular ve nedenleri')
bolum('Bölüm 5 – Döküm')                 # içindekilerde 1. düzey
konu('5.2 Metallerin Katılaşması')       # 2. düzey, sıradaki renk
soru('5.82', ['5.2 Katılaşma', '5.8 Kum Döküm'], 'Soru metni',
     ['paragraf adım', H('hesap satırı'), M(['madde', 'madde']), TB([['Başlık', 'B'], ['a', 'b']], [0.6, 0.4], baslik='Tablo 8.5 – Açıklama'), G(work + '/grafik.png', 'Altyazı')],
     sonuc='≈ %s' % R('5.82', 't'), notu='kısa not', varsayim='k = 50 W/m·K alındı', sekil=[('5.10', 'Türkçe altyazı')], ek=[TB(soruda_verilen_tablo)], bagli='5.84', claude=True)
make()
```

`sekil` kitap şekli, `ek` sorunun kendi verisi (ikisi de ÇÖZÜM'den önce); `G` soruda istenen ve `hesap.py`'de çizilen grafik (çözümün içinde).

Metinler `S()`'den geçer: `t_o`, `D_{ort}`, `f^2`, `V^{−1/n}`; kalın `<b>`, `&` → `&amp;`, `<` → `&lt;`.

## Sık hatalar

| Belirti | Çözüm |
|---|---|
| `ValueError: adım bir sayfadan uzun` | Tabloyu ikiye böl ya da uzun adımı `M` ile maddelere ayır |
| `KeyError: şekil yok (figs.json)` | 5. adım: kes, `--sekil-kaydet`, `--sekil-al` |
| `KeyError: hesap.py içinde yok` | `hesap.py`'yi çalıştır ya da kaydı ekle |
| `SORUN: bantta konu uyuşmuyor` | `soru()` konuları ile `sorular.json` aynı metin olmalı |
| `SORUN: şekilsiz atıf` | Şekli `sekil=` ile karta ekle ya da atfı kaldır; karşılanamıyorsa soruyu kapsam notuna taşı |
| `SORUN: soru Tablo n'e atıf yapıyor` | Tabloyu `TB(..., baslik='Tablo n – ...')` ile karta ekle |
| `SORUN: hesap sonucu kartta yok` | Sonucu `R()` ile yaz ya da ara değeri `hesap.py`'den çıkar |
| `ModuleNotFoundError` / `UnicodeEncodeError` | Kurulum betiğinin verdiği `$PY`, `PYTHONIOENCODING=utf-8` |
