# 03 | Değişmez kurallar ve değerlendirme

<!-- guncel-karar-baslangic -->
## Geçerli kararlar · 31 Aralık 2026

**Proje için zaman kısıtı ve bağlayıcı teslim tarihi yok.** 3 Ocak 2027 tarihsel planlama notudur. Süre gerekçesiyle kapsam daraltma, doğrulamayı erken bitirme veya eşikleri gevşetme. Deney başına kaynak sınırları ve gerçek zaman ölçütleri yürürlükte.

- **Hız.** Son “50–50” talimatı açık ve güvenli yolda **50 km/sa** nominal seyir hedefidir (13,889 m/s). 20–50 kısa hareket kontrolü, 40–50 eski çalışma bandıydı. Kilitli karşılaştırmada 960 tarif 40 ve 960 tarif 50 km/sa hedefli kalır. Ayrı raporla. Güvenli yavaşlama, kalkış ve gerçek duruş zorunluluklarını koru. Hedef, M11 yolu, M14-B isteği, M15 komutu ve ölçülen hız farklıdır. Tolerans, uygun kesit ve asgari seyir süresi önceden sayısallaşmadan kabul verme.
- **Donanım ve yetki.** Altı RGB kamera, radar, GNSS/IMU ve seyrek NAV korunur. LiDAR, HD harita, yoğun rota, aktör ve ışık gerçeği sürüşe giremez. Ayrı hakem ve uyaran yalıtılır. Yalnız ayrıcalıklı RB-1 açıkça etiketlenir. Modül çıkarma, pasifleştirme, sessiz ikame ve tam yeniden yazım yasak. Tasarımda beklenen fakat canlı kanıtı eksik bir düğümü kapsamdan düşürme. M07/M08/Geo → M09/M10 → M11 → M12. M13 veto ve güvenlik, M22 yetki, yalnız M15 yazım. Normal Ackermann, tehditte aynı karede gaz 0 ve BRK 0,95. Yeni vites PID taraması yok.
- **Eğitim.** Bu inceleme eğitim izni vermez. Yetkili onarımda M03/M06 bağlantısı ve M11 çevresindeki küçük uyarlama için önce eğitimsiz kontrol, sonra gerekçeli kısa A/B. 28 eğitim günlüğü (24 oturum), 7 ayrı doğrulama günlüğü. Uyum yalnız eğitimde. Sekiz kalibrasyon kaydı, 1.920 tarif ve saklı haritalar ayar ve seçim dışı. Hedefli uyarlama 60–90 dk planlanır, modül başı en çok 90, tur toplamı en çok 120 dk. Tek VLM, kuantizasyon yok, ağlar BF16/FP16, M11 ve sayısal kontrol FP32/FP64. Başlangıç ağırlıklarını koru.
- **Teknik eşikler.** OOM ve yabancı yazıcı 0. Hızlı hat P95 ≤25 ms. Sıcak RTF hedefi ≥0,50, taban 0,25. NVML v2 kapanış artışı kart başına ≤64 MiB, projeden kalan işçi ve simülatör 0. Başlangıç, sıcak ve kapanış ayrı ölçülür.
- **Kapsam.** Tek geliştirme dalı `main`. Tez aktarımı aynı dalda `sync_pack/`. Bağımsız Denetim salt okunur. AETHRA manuel ve beklemede. Eski otomasyon, deney dalı zinciri ve geniş dış model taraması açılmaz. Tam sistem, sekiz ablasyon ve iki referans korunur. 42 × 11 için 65,44 saat, sistem hazır olduktan sonraki karşılaştırma sürüşlerinin sıcak duvar süresi tahminidir. Eğitim, devreye alma, kurulum, tekrar ve teslim süresi bu hesapta yok. Öncelik 462 sürüşü korumak. 6–8 saat verimlilik hedefi, örnek azaltma yetkisi vermez.
- **Ölçüt seçimi.** Araştırma sorusu ve ilgili yayımlanmış protokol ölçütleri belirler. Kolay elde edilen göstergelerle zorunlu sonuçları ikame etme. Önce ortak tam rota başarısı, güvenlik, etkileşim, ilerleme, fizik, konfor ve dayanıklılık ölçülerini, ayrıca her uzman için görev doğruluğu ve davranışa etkisini tanımla. Sonra maliyeti optimize et. Tanım, birim, payda, örneklem, filtre ve toplama aynıysa tek kanıt kaydına bağla. Eksik ölçüme KANIT EKSİK yaz. Uygulanmayan ve maruziyeti bulunmayan sonuçları ayrı tut. Ayrıntılı eşleme `docs/KARSILASTIRMA_METRIKLERI.md` içinde, kör incelemede A kaydını kilitledikten sonra aç.
<!-- guncel-karar-son -->

[Başlangıç](README.md). Aşağıda hedeflenen sistemin yükümlülükleri tanımlanır. Kalibrasyon, canlı deney ve eğitim maddeleri geçmiş işlemlerin uygunluğunu sınamak içindir. Bu dosya onları çalıştırma izni vermez. Sabit test manifestini içerik incelemesi veya ayar için açma. Yalnız özetini karşılaştır.

- `scenarios_manifest.json` SHA-256 `f5f7796bbf4bddd05d626f89957f6c07984b43b6ef067190703d60cc49b9b663`. 1.920 tarif, 960 saklı örnek. Test örnekleri ile eğitim, validasyon ve geliştirme ayrımı değerlendirme kodundan ve bağımsız köken kayıtlarından doğrulanır.
- Eski 61 satırlık dal haritası korunur. Autoware, eski 15 dış muadil ve 16’lı sinerji taramasını açma. Sonraki onaylı küçük deneyler B aşamasında yalnız kanıt türü ve yöntem açısından incelenir. Bu deneyleri ana tez karşılaştırmasına ekleyip sonuçları birleştirme.
- `MAP_FREE` için izinli kaba hedef ile ölçüm verisinin nerede birleştiğini işaretle. OpenDRIVE, yoğun geometri, aktör gerçekliği ve ışık API’si V4 girişinde yasaktır. Uyaran ve hakem ayrı tutulur. RB-1'in ayrıcalığını ayrıca beyan et.

## Kapsam, değişmez sınırlar ve başarı kapıları

BUÜ FBE yüksek lisans tezi. CARLA 0.9.15, Lincoln MKZ 2020, 50 ms fizik adımı, altı RGB, radar ve eş zamanlı atalet/konum ölçümleri. Görülmüş Town03, Town04, Town05, Town10HD_Opt ile saklı Town01, Town02, Town06, Town07. Her grupta 960, toplam 1.920 kapalı tarif. `scenarios_manifest.json` SHA-256 `f5f7796bbf4bddd05d626f89957f6c07984b43b6ef067190703d60cc49b9b663`. Simülatör gerçeği yalnız senaryo ve hakem süreçlerinde. Tek istisna ayrı etiketli RB-1 koludur.

| Kol | İzin ve sözleşme |
|---|---|
| V4-Astra | MAP_FREE, tek seyrek hedef ve araç üstü algı. Flow + DiT + Geo, M11 seçimi, M13 veto ve M15 tek yazıcı. |
| Sekiz tek müdahale | M26, BEV, GRU, M24, M35, M24+M35, M03, M06 ayrı ayrı. Bağımlı özellikleri yeniden hesapla. Tek başına M26 veya BEV çıkarımı diğerini sökmez. |
| RB-1 | CARLA BehaviorAgent, **Harita-Destekli Ayrıcalıklı Referans**. Harita erişimi ve varsa aktör erişimi kayda girer. Ayrıcalığı MAP_FREE kolların hesabına katma. Gerçek çağrıyı ayrıca doğrula. |
| RB-2 | **Haritasız Saf Geometrik Kontrol**. VLM, öğrenilmiş üreticiler ve risk seçici yok. Aynı sürüş alanı, hedef, fizik ve adım bütçesi. |

Tüm kollarda aynı Ackermann VCU kazançları, aynı araç, aynı acil fren ve altı ölçüm görünümü. Referansın ham pedalı doğrudan yazamaz. Karşılaştırmayı rota, uyaran ve rastgele akış kimlikleriyle eşleştir. Uygun olmayan olayı, önleyici başarıyı ve altyapı kesintisini ayrı tut.

### Kırmızı çizgiler

- Öğrenilmiş modülü kuralla ikame, tam yeniden yazım, etkin kodda stub, mock, dummy, TODO, sessiz sabit dönüş, yetkisiz aktüatör yazımı, NaN/Inf ve test atlama sayısı sıfır. M13 ve fizik zarfı güvenlik sınırlarıdır. Tek aktif VLM. Sinirsel katmanlar kuantizasyonsuz BF16/FP16. 4-bit QLoRA ve INT8 yasak. M11 ve sayısal denetim CPU FP32/FP64.
- İki kartın her biri 24.564 MiB. OOM sıfır. Hızlı hat P95 ≤25 ms. Sıcak uçtan uca RTF ≥0,50. 0,25 altı durdurur. 0,25 ile 0,50 arası hedefe ulaşmamıştır. Soğuk RTF, yavaş işçi süreleri, TTFT, kart başına NVML v2 zaman serisi ve ayrılmış/kullanılmış tensör tepeleri ayrıca verilir. Kapanış farkı her kartta ≤+64 MiB. CARLA, hesap işçisi ve deneye ait zombi sıfır. Yabancı süreçlere dokunma, sistem genelindeki artıkları ayrıca raporla.
- Değişmez test evreni ve saklı haritalar eğitim, normalizasyon, model seçimi, öğretmen ve parametre ayarına kapalı. Yalnız oturum-ayrık 28 eğitim ve 7 doğrulama günlüğü. Gradyan ve istatistik uyumu yalnız 28 üzerinde. 7 kayıtlık küme doğrulama içindir. Kalibrasyon ve hedefli BF16 uyarlama için bölünme özeti, eski ağırlık özeti ve önceden belirlenmiş kısa A/B kabul sınırı gerekir. Modül bütçesi 60–90 dk, sert üst sınır 90 dk. Kısa kalibrasyon daha erken bitebilir. Tur toplamı en çok 120 dk. Tahmin taşarsa gerekçeyi göster ve dur. Eğitim verisi ile kanıt yoksa uygulama.
- Başlangıç etiketi `v4-astra-baseline-frozen` → `d280f8bd7c40f93fb483775c8996b4dd1e676bc6`. Başlangıç ağırlıkları salt okunur. Tek geliştirme dalı `main`. Tez aktarımı aynı daldaki sync_pack/ üzerinden yapılır. Geçmiş silme, zorla gönderim ve otomatik birleştirme yasak. Mevcut testleri silme, gevşetme, skip veya xfail ile geçiştirme. Başarısız yamayı izlenebilir bir geri alma commit’i ile ayır.

### Fizik ve canlı katkı

0→1, 1→2 ve 2→3 kavrama darbesi belgelenmiş PhysX MKZ simülasyon kısıtı olarak kabul edildi. Yeni PID taraması açma. Ham ihlali silme. İlk iki geçiş ve sonraki geçişlerin ±3 karelerini ayrıca ayır. Ham 50 ms ve beş örnek ikinci derece SG aynı zaman dizisinin iki görünümüdür. Olay önceliği BRK=0,95 → bırakma sonrası 20 örnek → vites → v>0,5 m/s seyir. Kalan düşük hızları da say. Her görünümde n, ivme en küçük/en büyük ve mutlak jerk P95/tepe ver. Seyir ve SG değerlendirmesinde kavramaya bağlı olanı ayrıca göster. Normal ivme aralığı [−6,5, +3,5] m/s². BRK o karede gaz 0, fren 0,95 ile ham keser. Dönüşte sarılma ve istenmeyen tam fren yasak.

250–300 adımlık telemetriyi kullan. v_ref ve v_actual, Flow/DiT/Geo ilk ve son seçimleri, M11 veto ve yeni karar sayısı, M06 tetiklenmesi ile gerçek |Δsteer| ve |Δaccel| ayrı. Sistem-1 Flow ve DiT yaşları ile Sistem-2 M03 bağlam yaşını ayrı kaynak damgalarından hesapla. Her birine medyan/P95, STALE_DROP pay/payda, saat alanı ve uygulama nesli yaz. Özgün zamanı yenilemek yasak.

### Karşılaştırmaların duvar süresi

Öncelik 42 × 11 karşılaştırmayı aynen korumaktır. Kol başına 228.720 adım × 50 ms ve 11 kol için toplam 34,9433 simülasyon saati. Ortak sıcak RTF 0,534 varsayımıyla 65,44 duvar saati. Hazırlık ve tekrarlar ayrıca eklenir. 6–8 saat için 5,824–4,368 etkin RTF gerekir. Kalıcı işçi, her tekrar için dünya ve bellek sıfırlama, sensör teslimi ve plan yaşı birlikte incelenir. 8–12 izinli pilotta vekil korelasyonu ve maliyet ölçülür. 60–90 s kritik kesit ancak ayrı bir tanı deneyidir. Birincil sürüşleri kısaltma. İkincil örnekleme tasarımı sonuçlardan önce ayrıca kaydedilmelidir.

`scripts/eval_stats.py` için hedef PPI++/IPW-PPI, CRN + kontrol değişkenleri, ön kayıtlı GST, tabakalı Hájek/IPW, çapraz sadakat ve iki aşamalı sözde simülasyon (arXiv:2506.04218). Her birimin seçim olasılığı pozitif ve kaydedilmiş olmalı. Seçimli kesitleri 1.920 rotaya doğrudan genişletme. Ham, tasarım ağırlıklı ve varyans azaltılmış sonuç ile n_eff birlikte. Harita içinde ortak yol kesitlerini blok al. 10.000 tekrar, seed 307 ve %95 GA. Görülmüş/saklı 960/960 ayrı. Comfortably Stuck  pasiflik kontrolü için konforlu hareketli örnek / tüm örnek yerel alt sınırını hareketli skor yanında göster. Hareket yoksa hareketli skor tanımsız. Bu hedef listesi mevcut kodun tamamını uyguladığı iddiası taşımaz.

## Hangi kanıtı kim inceler?

Rakamı tireyle yazılan kimlikler inceleme alanlarıdır. Tiresiz olanlar başarı kapılarıdır. Her satırın sahibi kanıtı toplar, karşı inceleme sütunundaki bakış onu yanlışlamaya çalışır. Tek inceleme içinde bunları iki farklı değerlendirme olarak kaydet.

| Kapı | Başlangıç rolü | Karşı inceleme | Kabulü engelleyen örnek |
|---|---|---|---|
| R1 | R-01, R-02, R-05 | R-03, R-04, R-06, R-10 | 100 farklı yazım aynı planın tekrarlarından oluşurken her birini yeni seçim saymak |
| R2 | R-07, R-08 | R-09, R-12 | Simülasyon yaşını duvar saatiyle karşılaştırmak veya fren bırakmayı seyirden çıkarıp hiç raporlamamak |
| R3 | R-11 | R-01, R-09 | Harita destekli referansın rota geometrisinin algı hattına ulaşması |
| R4 | R-10 | R-03, R-04, R-06 | Bir özelliği kapatıp onun eski sonucunu puanlayıcıda bırakmak |
| R5 | R-11 | R-09, R-12 | Vekil hatasını aynı test rotalarında ayarlamak veya aynı koridordaki kareleri bağımsız örnek saymak |
| R6 | R-01, R-11 | R-02, R-07 | Engelsiz karede görünmeyen yayayı tam örtülmüş saymak |
| R7 | R-12 | R-08, R-10 | Tamamlandı işareti var ancak kanıt başka bir yürütücü sürümünden |

### Kabul

| Kapı | Gerekli kanıt |
|---|---|
| R1 | 250–300 adım kesintisiz kalkış ve nominal 50 km/sa seyir. Ön kayıtlı tolerans ve süreyle ölçülen hız, 0 M15 reddi, sonlu canlı zincir, M11 dağılımı, %100 Geo yasağı, M06 ve kritik modül pertürbasyonları. |
| R2 | Hassasiyet, hız, bellek ve kapanış sınırları, iki yaş hattı, altı fizik görünümü, tekrarlı BRK ve sarılmasız dönüş. |
| R3 | Manifest ve veri ayrıklığı, doğru harita erişim etiketi, ortak VCU ve karşılaştırma bütçeleri. |
| R4 | Sekiz müdahalenin ayrı izolasyonu, bağımlı yeniden hesaplama, hareketli ve pasiflik alt sınırı. |
| R5 | Sentetik testler, pilot ρ̂ ve λ̂, ortak rastgelelik, varyans hesabı, erken durdurma denetimi ve 6–8 saat hedefinin dürüst fizibilitesi. 462 sürüşün süresini ayrıca göster. Takvim baskısıyla kapsam daraltma yok. |
| R6 | Aktörlü beş kontrolün tekrarında 5/5. Temas, ışık, şerit, dur-kalk, eş-poz piksel örtüsü ve negatif kontroller. |
| R7 | Değişmez taban, arşivde 61 satır, soy ağacı, tek main üzerindeki sync_pack/ izlenebilirliği, 4–8 vaka, CSV/JSONL, altı alanlı ham JSON, ön/BEV PNG ve yerel MP4. |

**Ön karar.** Her kapıyı ayrı ayrı `PASS`, `FAIL` veya `KANIT EKSİK` olarak işaretle. İhlal gözlenmişse FAIL, gerekiyorken ölçüm yoksa KANIT EKSİK yaz. Bir kanıtın yetersiz olması kusurun varlığını kanıtlamaz. Açık P0, P1, giderilmemiş itiraz veya doğrulanmamış zorunlu koşul ön devir için NO-GO gerektirir. Tam kapsam ve hiçbir engel kalmadığında en fazla “bağımsız ön inceleme olumlu” denebilir. Nihai kapanış, sonraki süreçte aynı kesitte R-01…R-12 için açık P0=0 ve P1=0, R1–R7 için kanıtlı 4/4 PASS gerektirir.

### Kırmızı çizgileri bağımsız uygulama

| Korunan özellik | Doğrudan bakılacak kanıt | Kabul edilemeyecek çıkarım |
|---|---|---|
| Öğrenilmiş karar | M09 aile ve indeks → M11 makbuzu → M12 ham/düzeltilmiş → M13 kabul/veto → M22 referans → M15 | Geo seçildiyse ihlal var demek veya yalnız model yüklendi diye seçici çalışıyor saymak. Soru, kararı kimin verdiğidir. |
| Acil yetki | Kaynak tehlike zamanı, o anki dünya karesi, komut, geri okuma, takip çerçevesi ve yazar | Sonraki karede doğru freni görüp ilk kare gecikmesini yok saymak. |
| Duyusal özerklik | Sürücü paket anahtarları, ithal edilen modüller, yan dosyalar ve hakem çıktı dizinlerine erişimler | API adı görünmüyor diye görüntüye çizilmiş gerçekliği, hedef dizisini veya geçmişe gömülen yol kimliğini dışlamak. |
| Hassasiyet ve tek VLM | Yerleşik parametre/buffer tipleri, işlem tipi, süreç ve kart envanteri, yükleme/boşaltma zamanı | Otomatik karma hassasiyet kapsamından bütün ağırlıkların doğru tipte olduğunu çıkarmak. |
| Eğitim bütünlüğü | Oturum kimliği, ham içerik özetleri, zaman komşuluğu, özellik standardizasyonu ve ağırlık kökeni | Farklı dosya adları veya farklı kareler aynı kaydı bağımsız oturum yapmaz. |
| İstatistik | Tam uygunluk evreni, seçim olasılığı, eşlenemeyenler ve durdurma kararı | Yalnız başarılı klipleri veya yüksek vekil puanlı kesitleri seçerek nadir güvenlik kazancı bildirmek. |
| Test kalitesi | Hata sürümünde kırmızı ve yama sürümünde yeşil aynı iddia, korunan mevcut test kimlikleri | Kontrol akışının hiç ulaşmadığı bir satıra sayaç ekleyerek nedensellik iddia etmek. |
| Kaynak tüketimi | Kart başına kapatma öncesi ve sonrası aynı ölçüm yöntemi, işlem sahibi, bekleyen işler | İki kartın boşluğunu toplayıp tek kart taşmasını veya başka sürece taşınmış yükü gizlemek. |

**Bağımsızlık gerektiren dört ayrım**

1. Kodun doğru matematikle çalışması ve o matematiğe gerçek girdinin ulaşması ayrı sınanır. Örneğin algının sağ yönü birim testi geçse bile üst modelde ikinci işaret değişimi olabilir. Tek bir pikselin ışınını BEV, aday, M12 ve son direksiyona kadar taşı.
2. Sayısal fark ile bilimsel kazancı ayır. Aynı girdi ve farklı modül çıktısı nedensel bağlantıyı gösterir. Kazanç için eşli rota, karşılıklı müdahale ve güvenlik kaybı olmadığının ayrı kanıtı gerekir. İşaretli fark, mutlak fark ve sıfıra yakın gürültü sayısını birlikte ver.
3. Kaynak damgası ile hesap bitişini ayrı tut. `scripts/continuous_policy.py` içindeki `Evidence(frame,frame*50,50)` üretim içi tazeliği aynı simülasyon referansında denetler. Bu damga tek başına M15 anında 50 ms yaş garantisi değildir. M23'ün teslim ve kullanım sınırları da ayrı ayrı denetlenir.
4. Görevdeki avantajı ve ölçümdeki avantajı ayır. Duran bir araç daha az jerk üretebilir, sabit aday daha az hesap tüketebilir, bekleyen dünya yüksek algoritmik doğruluk gösterebilir. İlerleme, durgunluk, görev süresi, güncellenen gerçek seçim sayısı ve çarpışma birlikte olmadan bunları iyileşme sayma.

**Karar sırası.** İlk önce güvenliği ve veri ayrıklığını kontrol et. Ardından yükleme, etkinlik ve ölçüm güvenilirliğini kanıtla. Sonra hız, konfor ve istatistiksel kazancı değerlendir. Bir kritik sınırın ihlali ortalama başarıyla telafi edilemez. Bir kapının tek bir gereği ölçülememişse o kapı PASS alamaz. Kapanış için sayısal kanıtın yanına gerçek gözlemin hangi koşullarda genellenemeyeceğini de ekle.
