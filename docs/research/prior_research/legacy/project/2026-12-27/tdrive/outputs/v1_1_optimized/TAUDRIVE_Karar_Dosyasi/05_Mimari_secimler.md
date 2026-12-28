# 05 · Mimari değişiklikler ve görev paylaşımı

[24 modül kartı](04_Modul_kartlari.md) · [Hazır yöntem araştırması](arsiv/tdrive/audit_reports/astra_frozen_integration_research.md) · [M00–M38 hazır bileşen envanteri](arsiv/tdrive/outputs/v1_1_optimized/reuse/integration_matrix.csv)

**İlk mimari adayım B.** Ölçülebilir bağlantı kurulduktan sonra en az yeni öğrenme gerektiren seçenek. Daha sonra ölçüm hangi sınırlamayı gösteriyorsa C, D veya E ayrı ayrı denenir. Bu adlar deney koludur. Mevcut çalışan sürümün adı değişmez.

## A · İzlenebilir referans

Aynı çalışma yolunda iki giriş profili tutulur. Birinde tarihsel C8 rota üreticileri ve ayrıcalıklı girdiler açık etiketlidir. Diğerinde gerçek kameralarla dondurulmuş Qwen ve ReCogDrive çıktıları kaydedilir. [Sunucu 104–174](arsiv/tdrive/workers/taudrive_carla_server.py#L104) ve [880–900](arsiv/tdrive/workers/taudrive_carla_server.py#L880) sırasıyla sentetik profil ve sabit iddia yollarını gösteriyor. Yalnız model adını veya ağırlığın diskte bulunmasını gerçek kullanım sayma. Her karar için girdi özeti → model sürümü → aday → maske → seçim → onay → fiziksel komut zincirini doğrula.

Kamera zamanı, odometri ve kamera kalibrasyonu aynı örnekte özgün model çalıştırıcısıyla karşılaştırılır. K=3+3 canlı ve K=6+6 NAVSIM ayrı tutulur. İlk gölge koşuda kontrol yetkisi değişmez. Tam canlı deney iki aileden taze katılım gösterilmeden başarılı sayılmaz.

## B · Paralel kanıt, iki aşamalı fizik, sınırlı karar

```text
M00 → M01 ┬→ M02 → M23 ──────────────────┐
          ├→ M03 → M04 ──────────────────┼→ M06 → kanıt ve güven
          ├→ M05 ────────────────────────┘
          ├→ M07 Flow ─────┐
          └→ M08 Diffusion ┴→ M09 → M13 ön eleme
                                      ↓
                 M06 + M23 ────────→ M10 → M11 → M12
                                                       ↓
                   M15 ← M22 ← M14 ← M13 tam ← hız profili
                    └── gerçekleşen komut → sonraki M14 ve M11

M16 zaman ve işçi yönetimi     M17 uçtan uca kayıt
M18 müdahale → M21 örnekleme → M00   M19 değerlendirme   M20 uzman
```

İlk M13 ancak kesin geçersizliği ucuz biçimde saptayabildiği adayları eler. Düzeltilebilir adayları erken silmek Oracle'ı düşürebilir. Belirsizlikte tam kontrol gerekir. M12 ve hız planı sonrasında aktörle aynı anda aynı noktada bulunma koşulu değişebildiğinden tam denetim tekrarlanır. M22 nihai yetki olarak kalır. M15 olağan tek yazıcıdır. Bağımsız ret freni farklı olaydır.

**Beklenen kazanç mekanizması.** M11'in kapasitesi fiziksel olarak geçersiz adayları ayıklamaya harcanmaz. Ağır görüntü işçisi her kontrol çevriminde zorunlu bekleme oluşturmaz. Ön elemeden önce ve sonra geçerli en iyi aday farkı, M11 seçiminin M13 tarafından reddi, çözüm kabulü ve yaş birlikte ölçülür. İkinci kontrol maliyeti bütçeyi aşarsa hızlı aşama küçültülür.

## C · Seçiciyi ayır ve RL'yi farklı görevlerde sına

İlk kolda aynı CVaR-PPO ve GRU korunur. Seçici rolündeki mevcut M11 referanstır. Alternatif kolların her biri ayrı eylem sözleşmesi taşır. Eski çıkış ağırlıklarını yeni anlamlarla yorumlamak geçersizdir.

|Kol|Yeni düzen ve eylem|Neden düşünüyorum?|Başarısızlık belirtisi|
|---|---|---|---|
|C1 · Davranış|M06 + M23 + M09 özeti → M11 tercih profili → M10 sıralama → M12 sınırlı zaman düzeltmesi|Dur-kalk ve takip bağlamı aday indeksinden daha uzun yaşayabilir. GRU geçmişi burada değerli olabilir.|Her durumda en ağır fren, gereksiz bekleme, P95 kalkış uzaması veya fiziksel risk artışı.|
|C2 · NMPC ayarı|M10 geçerli adayı seçer. M11 yol ve durumdan sınırlı maliyet profili seçer. M12 değişime sınır koyar. M13 onaylı yol M14'e gider.|Araç kalibrasyonu sonrası kalan izleme ve konfor çatışmasına doğrudan etki eder.|Sık profil değiştirme, status kaybı, yeni derleme, gecikme, izleme hatası veya konfor gerilemesi.|
|C3 · Aday bütçesi|Önceki M06/M13/M14 → M11 → M16 üzerinden ek Flow veya Diffusion örnekleri. M12 sınırlı düzeltme yapar.|İki üreticinin birbirini kurtardığı koşullarda aynı hesapla daha çok geçerli aday mümkün.|Bir aileye sıfır kaynak, azami yaş aşımı veya sabit bütçe kolundan daha kötü kapsama.|
|C4 · Yardımcı eleştirmen|M11 her geçerli aday için beklenen ilerleme ve kuyruk maliyeti özelliği verir. M10 bunları fiziksel özelliklerle sıralar.|Nihai indeks kararındaki oynaklığı azaltma ve hatayı açıklama imkânı.|Birden çok adayın karşıolgusal hedefi yoksa değer tahmini doğrulanamaz. Aynı riskin iki defa cezalandırılması.|

C1'i ilk tercih ediyorum. Önce 2–3 sabit tercih profilini aynı izlerde test et. Eylemler birbirinden anlamlı sonuç üretmiyorsa eğitime geçme. C2, araç ve gerçek zaman koşulları doğrulandıktan sonra ikinci tercihim. [TUM'un 2024 çalışması](https://portal.fis.tum.de/en/publications/a-safe-reinforcement-learning-driven-weights-varying-model-predic/) ve [TUM-CONTROL uygulaması](https://github.com/bzarr/TUM-CONTROL) önceden optimize edilmiş ağırlık kataloglarından RL ile seçim örneği sağlıyor. τDRIVE'a uygun katalog ve politika yerelde doğrulanmalı. [Yerel çözücü](arsiv/tdrive/workers/solver.py#L200) maliyetleri önbellek anahtarına katıyor. Serbest ağırlık üretimi canlı derlemeye yol açabilir. Profilleri önceden derle, ayrı dışa aktarma dizinleri kullan, geçişte ilk komut farkını sınayıp gözle. Fiziksel sınır, trafik kuralı, süre, M13 ve M22 eylem uzayının dışında kalır.

C3 ancak sabit zamanlayıcı iki aileye taze sonuç sağlayabiliyorsa mantıklı. Ortalama 2.345 ms süren altı adaylı ölçümden 500 ms yaş garantisi çıkmaz. C4 daha çok karşıolgusal veri gerektiriyor. Her rolde sabit profil, aynı girdili küçük denetimli başlık ve öğrenilmiş politika geliştirme karşılaştırmalarıdır. Son mimaride RL’nin gerçek katkısı müdahaleyle ispatlanmalı. Başka algoritmaya geçiş ancak doğru ortamda mevcut formülasyonun tıkanması gösterildikten sonra değerlendirilir.

## D · Dünya modeli ve çoklu üretici görevleri

- **D1, sıralama sınırlıysa.** [GTRS-Aug](https://github.com/NVlabs/GTRS) donuk M10 uzmanı. [Resmî kod](https://github.com/NVlabs/GTRS/blob/92a740def80610e4096962d25cc837b21e72ef78/navsim/agents/gtrs_aug/hydra_model.py#L263-L308) harici adayları kabul ediyor. M09'dan 4 saniye × 10 Hz × x,y,yaw kopyası üret. 8.192 sözlük adayının sıralamaya etkisini kontrol et. Yalnız özgün K kimliğini seçime geçir. Üç kameranın tensör eşitliği ve yan kamera bağımlılığı açık. Önce gölge.
- **D2, aday havuzu sınırlıysa.** M07 için geçmişe dayalı yasal hedefler, M08 için özgün ReCogDrive ve ayrı [DiffusionDrive](https://github.com/hustvl/DiffusionDrive) deneyleri. K ve zaman bütçesi ayrı sabitlenir. İncelenen Flow RL kolu 0,0529 m ayrım ve ortalama 1 mod üretmiş. K'yi iki katına çıkarmanın değerini yeni geçerli mod ve RC ile test et.
- **D3, gelecek yanlış tahmin ediliyorsa.** [WoTE](https://github.com/liyingyanUCAS/WoTE) kendi aday ailesinde gölge plan değerlendirmesi, [FIERY](https://github.com/wayveai/fiery) M23'te olası işgal alanları için ayrı adaydır. İşgal öngörüsü, ego eylemine koşullu trafik tepkisiyle aynı şey değildir. Her iki yöntemde sensör alanını doğrula ve basit hareket modellerini geçip geçmediğini ölç. Hazır ağırlık varlığı doğrudan K=12 uyumu sağlamaz.
- **D4, algı sınırlıysa.** M02 ile M05 aynı görüntü gövdesini paylaşabilir. Bellek ve hız yararı, ortak hatanın M06'da sahte bağımsız destek oluşturma riskine karşı tartılır. Aynı özelliğin iki başlığı iki bağımsız tanık sayılmaz. Hata korelasyonu artarsa bağımsız kolu koru.

Önceki dört klipte v1 eşli puan farkı +0,521 ve %95 aralığı [−1,286, +2,944]. V2 ilk aşama +0,053 ve [0, +0,158]. V2 için aynı havuzdaki N8 ve Oracle puanları arasındaki küçük farkı bütün veri kümesine taşımıyoruz. Durgun tek örnek 100 verdi. Daha çok dur-kalk klibi gelmeden hangi uzmanın gerekli olduğunu belirlemek zor.

## E · Hata kayıtlarından veri üreten mimari

M17'den gelen son komut ve M18'in müdahale sınıfı, M21'de birbirinden farklı kuyruklara gider. Aday yoksa üreticiye, iyi aday elendiyse M13'e, iyi aday seçilmediyse M10/M11'e, doğru aday izlenemediyse M14/M15'e ve zaman aşımında M16'ya örnek gönderilir. Hepsini RL eğitim hatası kabul etmek yanlış teşvik yaratır.

[M20 uzmanları](https://github.com/autonomousvision/CaRL) aynı simülasyon durumundan farklı davranış gösteren eşli kayıtlar sağlayabilir. Ayrıcalıklı uzman çıktısı eğitim hedefi olarak işaretlenir. Canlı algıya gizli bilgi taşınmaz. M19 tekrar eden sahneleri, öğrenme ve ölçüm ayrımını denetler. Kazanç yeni bağımsız olay başına raporlanır. Altyapı erken kurulur, otomatik veri toplama ancak elle doğrulanmış hata sınıflarıyla başlar.

## Hangi düzenin kazandığını nasıl anlayacağız?

Her kol için giriş ve eylem dışında aynı veri, aynı simülatör başlangıcı, aynı bütçe ve aynı güvenlik kapıları. M18'de seçici için indeks, danışman için niyet, tahminci için ufuk, davranış için profil, denetleyici için katalog kimliği, zamanlayıcı için ek örnek bütçesi değiştirilir. İlgisiz alan değişiminde komutun sabit kalması, gerçek müdahalede beklenen ara çıktının değişmesi ve tehlikeli müdahalenin M13 veya M22 tarafından engellenmesi birlikte aranır. Son komut değişmese bile hangi kapının etkiyi durdurduğu ayrı raporlanır.
