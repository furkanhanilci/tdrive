Version: v1_pre_antigravity | Commit: d280f8bd7c40f93fb483775c8996b4dd1e676bc6 | Date: 2026-12-29

# Antigravity öncesi test mühendisliği

[Araştırma ve karşılaştırmalar](DEEP_RESEARCH_DOSSIER.md) · [Adaylar ve karar eşikleri](ALTERNATIVE_MODELS_PLAN.md)

Bu sürüm ön kayıttır. Sürücü kodu ve ağırlıklar üst bilgide sabittir. Senaryo tarifi, gerçekleştirilen dünya ve geçerli sürüş farklı varlıklardır. Tanım kilidi üretimden sonra değişmez. **BENCHMARK_FREEZE** ancak gerçekleşme, yeterlilik ve ham veri kapıları geçilirse verilir. Eksik doğrulamayı geçti saymak yasaktır.

## Roller ve sorumluluk

| Rol | Girdi ve teslim | Durdurma yetkisi |
|---|---|---|
| 0A Senaryo mimarı | scripts/generate_scenarios.py, ana seed 307, paket×ölçek×hücreden türetilen alt seed. Düzenli JSON, birim ve olay takvimi | Çakışan kimlik, geçersiz başlangıç kutusu veya zaman bütçesi |
| 0B Koşu mühendisi | scripts/run_benchmark_suite.py, sabit model sürümü ve tek profil. JSONL ham durum, CSV karşılaştırma, her girişim için açık neden | CUDA OOM, asılı işçi, farklı saat, bozuk girdi, model veya dünya uyuşmazlığı |
| 0C Test kalite denetçisi | Ayrı kodla manifest, girdi bütünlüğü, olay, çekimserlik, eşlenebilirlik, etki ve örneklem kontrolü | Sızıntı, zayıf güç, yetersiz olay çeşitliliği, doğrulanamayan canlı kapsam |

Rol ayrımı görev sınırıdır. Aynı yazılım oturumunda üretilen kod ve raporlar bağımsız üçüncü taraf incelemesi olarak adlandırılmaz.

## Parametre uzayı

11 odak × 128 + 256 bileşik + 256 genel = 1.920 mantıksal tarif. Her pakette dört eşit tabaka, tabaka başına 32 veya 64 tarif. Her dört tariften biri alt kümeye ayrılır. 480 kapalı çevrim tarifi. Alt küme seçimi sonuç bilinmeden yapılır. Bir modül birden fazla pakette sınanır. Bir paket içinde bulunan ortak sahneleri her alt bileşen aynı karşılaştırma kimliğiyle devralır.

| Paket | Birincil olaylar ve karıştırıcılar | Aday ve hakem ölçüsü |
|---|---|---|
| surround | Kör yandan yaklaşma, iki yandan daralma, kesme, T geçişi | StreamPETR, SparseDrive. Doğru hücre, kesme öncesi tespit, iz devri |
| perception | Küçük yaya, bisiklet, koni, devrilmiş cisim, parlama | DINO / YOLOE, RT-DETR, SSD, Stereo / TacoDepth, SAM. Mesafe dilimi bazında recall, MAE ve maske IoU |
| memory | Otobüs arkasında kayıp, iki yaya kesişmesi, kesik görünürlük, kuyruk | OC-SORT, EfficientTAM, GRU/SSM. HOTA, AssA, IDF1, yeniden yakalama |
| cognition | Arıza, gerçek kuyruk, yol çalışması, ambulans ve sinyal çelişkisi | M03 ve M06 ayrı, tüm VLM'ler tek tek. JSON geçiş, makro F1, yanlış OPEN, çelişki isabeti |
| planning | Dar geçit, kıvrım, çift engel ve birleşim | M07/M08/GEO, Hydra ve CoPlanner. Geçerli mod, oracle yakınlığı ve seçilen yol RMS |
| routing | Sabit park engelini geçme, sırada kalma, çıkışa erken yönelme, çok şeritli dönüş | M24/M35. Yanlış seçenek, erken sonlanma, kararsızlık |
| risk | Ani lider freni, etkileşimli geçiş, ikincil temas ve gecikmeli niyet | M26, M11, WoTE. Eşlenmiş risk, Brier, tepe ve CVaR90 |
| control | 0,34 m/s sürünme, 1→2 vites, iniş ve düşük tutunma | M12–M15, M28/M29. Duruş, ±3 vites karesi, 1 s bırakma, fren yolu |
| freshness | İleri zaman damgası, gecikmeli işçi, tekrar, kısmi yazım | M16/M22/M23. STALE_DROP, yanlış kabul, yayın yaşı, tek yazım |
| signal | Komşu şerit yeşil, dönüş oku, ters ışık, kavşakta şerit kaybı | LAMP, ROAD, M06. 40–60 m durum, yanlış şeride atama ve gerçek çizgi geçişi |
| recovery | Dur-kalk, kapı açılması, kamera donması, yağmurdan çıkış | M32–34. OOD, kalibrasyon, güvenli geri dönüş ve kilitlenme |
| compound | Üç kritik eşzamanlı olay ve hava koşulu, ayrı tekil kontrol karşılığı | Çift çıkarım ve etkileşim, kuyruk ve güvenlik |
| general | Dört olgunun üçü normal akış, biri seyrek olay. Zor havuzdan ayrı dağılım | Akış, ilerleme, gereksiz müdahale, hız bandı ve konfor |

Her olay için script kimliği, hedef hız 40 veya 50 km/sa, ön aralık, yaklaşma hızı ve TTC, yanal taraf, açı, örtülme, tur uzunluğu, yol tipi, aktör sayısı, yağmur, ışık, yüzey, sürücüden gizlenen zamanlama kaydedilir. TTC yalnız pozitif göreli hızda tanımlı. Yanal tehdit için çatışma noktasına varış zamanları ayrıca ölçülür. Hava parametreleri sürüş etiketi olarak politikaya aktarılmaz. Uzun rota bir mikro klibin döngüsü değildir.

| Ölçek | Mesafe | Süre | Denetim |
|---|---|---|---|
| small | 50–150 m | 10–30 s | Tek kritik pencere, duruş sonrası yeniden açılma |
| medium | 300–800 m | 45–120 s | 2–3 olay, geçmiş ve kavşak devamı |
| large | 1.500–3.000 m | 180–360 s | En az dört olay, rota ve hareketli konfor |
| marathon | ≥5.000 m | ≥600 s | En az altı olay, geçişli hava, sıra yaşı, RAM/VRAM eğimi |

Her tarif için tek üst süre ve tek 0,05 s fizik adımı. Bütçe sonuç görüldükten sonra artmaz. Mikro testlerin hızlanma alanı olay önkoşuluyla belirlenir. Uzun yol tutarlılığı, bağlantılı şerit grafiğinde rota izi, benzersiz kesit oranı ve olay aralıklarıyla hakemde doğrulanır. Yeni yol üretilmediği sürece kısa bir rotanın çok kez aynı şekilde tekrarı maraton sayılmaz.

## Somutlaştırma ve test verisinin karantinaya alınması

1. Manifestin JSON bytes özeti, üretici, sürücü commit'i, harita adı ve sürümü, rig ve kalibrasyon özetleri ayrı saklanır. Gerçekleştirme tablosuna harita içeriği özeti, OpenDRIVE yol kimlikleri, spawn pozları, başlangıç kutuları, ışık çizgisi ve olay tetik koşulları yazılır. Bunlar hakem girdisidir. Sürücüye yalnız seyrek komut, altı kamera, radar ve telemetri gider.
2. İlk tarama başlangıç OBB çakışması, yol dışı spawn, farklı seviyelerdeki üst geçitler, yeniden başlayan fizik saati, altı görüşte sıfır/donuk görüntü ve yanlış radar birimini denetler. En az bir bağımsız referans ön geçişte gerçekleşme kaydı istenir. Gerçekleşmeyen kesmede koridor IoU ve yaklaşma yönü, örtülü yayada eş pozdaki engelsiz piksel paydası, kırmızıda ön tamponun çizgiyle işaret değişimi kontrol edilir.
3. Tarihsel Town04 eğitim/ayar ortamı. Town03/05/10HD önceki çalışmalarda görülmüştür. Yeni seed bu kentleri hiç görülmemiş yapmaz. Ayrı test olarak atanacak kent için eski bütün sürüşler, eğitim ve kalibrasyon yol kimlikleri karşılaştırılır. Harita eksikse test başarısızlığı açık kalır. Sahne kimliklerinin, günlük öneklerinin ve içerik özetlerinin kesişimi ayrıca raporlanır.
4. Geçersiz tarifler kilit öncesi sebeple dışlanır. Kilit sonrası bozuk örnek silinemez, durum koduyla kalır. Tüm kollar için aynı payda ve ayrıca geçerli eş sayısı. Hatalı senaryoların en kötü durum duyarlılığı ayrıca hesaplanır. Beklenen düşük riskli negatif kontroller kolay diye silinmez.
5. Dondurma iki ayrı kayıt kullanır. Mantıksal liste salt okunur ve SHA-256 korumalıdır. Harita, olay, aktör, kamera ve istatistik gücü geçmeden bilimsel BENCHMARK_FREEZE yazılmaz. Düzeltmeler yalnız yeni, bağımsız ve açıkça numaralandırılmış havuza girebilir.

## Modelden bağımsız yürütme

Bir sürüm, konfigürasyon ve profil kimliği tek seferde tek süreç grubuna atanır. Seviye 1 config ile tek uzmanı değiştirir. Seviye 2 ayrı worktree içindeki sürücü adaptörünü seçer, ana dal otomatik değiştirilmez. İşçiler farklı VLM, dedektör alternatifi veya kontrol karşılaştırıcısı yüklemeden önce önceki süreç ve torunları kapanır. İlk ve son NVML envanterinde yabancı süreç varsa müdahale edilmez. OOM sonrası aynı modele düşük çözünürlük veya nicemlemeyle tekrar denenmez. Watchdog tek sahipli süreç grubunu sonlandırır, başarısızlığı saklar, taze dünya ile sınırlı tekrar yapar. Yakalanmayan süreç varsa kampanya kilitlenir.

**Kuru tekrar.** Kayıtlı sensör anı, ego pozu, kimlikler ve başlangıç belleği aynı. Araç yazıcısı yok. Baz, M26 tahmini, BEV aday desteği, GRU, M24, M35, M03 ve M06 ayrı ayrı çıkarılır. M24 ile M35 ortak çıkarımı ek kontrast. Çıkarım bağımlı yeniden hesaplamayı gerektirir. Önceden hesaplanan tam model riskini M03 çıkarımına taşımak yasak. M26 yokken yalnız BEV özelliğini bırakmak ve tersini yapmak gerekir. GRU çarpımını kaldırmak tam GRU ablatif koşusuna eşit sayılmaz. Birleşik görsel ağırlıkta yalnız zorunlu M08 alt grafiği gerekirse bu bağımlılık açıklanır. Eşdeğer köprü yoksa kol bloke edilir.

**Kapalı çevrim.** Aynı seed yeni dünyada çalıştırılır, her adım kendi güncel gözlemine tepki verir. Simülasyonda bekleme süresi ile kontrol ölçüsü ayrılır. P0 senkron, P1 periyodik ve P3 olay tetiklemeli kıyasları aynı olay kaydında ayrıdır. Gerçekleşen sürüşü aynı sensör dosyasıyla zorlamak yasak. Yol bağımlı ayrışma sonuçtur. Tek kare müdahalesi, kontrol tezgâhı veya önceki arşiv sürüşü kampanyaya eklenmez.

**Telemetri.** Koşu kimliği, sürüm, kol, seed, saat, rota ve gerçek girdi özeti, fizik adımı, M11 seçimi ve veto, istenen ve geri okunan komut, hız, ax, ay, vites, BRK, olay ve ihlaller, ileri hareket, üç döngünün zamanları, sahne yaşı, iki kart ve RSS, yazıcı sayısı ve durum kodu. Rota zamanı simülasyon adımıyla, RTF gerçekleşen simülasyon süresi / monoton duvar süresiyle hesaplanır. Deney oturumuna ait dosyalar eklemeli saklanır. Eksik alanı sıfırla doldurma. Canlı karar yaşı ve TTFT ayrı. Eşli komut için maksimum bileşen farkının 10⁻⁶ ve 0,01 aşım oranları, çekimserlik sayısı ve fiziksel etki birlikte gerekir.

## İstatistiksel ön kayıt

Birincil hipotez her paket için tabloda verilen ilk sonuçtur. Güvenlik metrikleri üstünlük aramasından önce gelir. Her test için iki taraflı α=0,05, güç %80. Yaklaşık eşli sürekli fark n=ceil((1,96+0,842)²/d²). d=0,35 için 65, 0,25 için 126 bağımsız eş gerekir. 128 tasarım tek başına 128 bağımsız sürüş kanıtı değildir. Dört ölçeğe bölünmüş 32 ve kapalı alt kümede 8 eş keşifseldir. Aynı rota içinde m tekrar ve korelasyon ρ için tasarım etkisi 1+(m−1)ρ. Tekrar sayısını buna böl. 11 pakette ilk Holm eşiği yaklaşık 0,00455, d=0,35 için yaklaşık 111 eş. Birden çok aday ailesi eklenince yeniden hesaplanır.

İkili başarıda uyumsuz eş oranı 0,20 ve net 0,10 fark varsayımıyla yaklaşık McNemar n=ceil((1,96√0,20+0,842√0,19)²/0,10²)=155. Daha az sayıda kesin iki terimli testi ve geniş aralığı ver. Sıfır temas n=128 bağımsız sürüşte bile tek taraflı %95 üst sınır 1−0,05^(1/128)≈%2,31. Blok Bootstrap 10.000 tekrar, oturum/rota düzeyinde, tohum 307. Aday çıkarımında aynı eşler kullanılır. Eksik kolların etkisi duyarlılık analizine girer. CVaR90 için en kötü %10 maliyet ortalaması ve kuyruk büyüklüğü. 128 koşuda 12,8 eşdeğer örnek, 32'de 3,2. En az 30 kuyruk gözlemi için 300 bağımsız koşu gerekir. Bu yüzden hiçbir tek odak paketinde yüksek güvenli kuyruk üstünlüğü önceden ilan edilmez.

Ölçümlerde toplam ham jerk, hareketli ham P95, mutlak tepe, 5 örnek ikinci derece 0,05 s SG ve v>0,5 m/s hareketli konfor birlikte. Nominal, gerçek BRK ve bırakma sonrası 20 örnek birbirini dışlar. 1 s konfor için 20 ardışık hareketli kare, duruşla kesilen parçalar birleştirilmez. Geçerli pencere yoksa tanımsız. Fizik eşikleri −6,5 ile +3,5 m/s², ortak yanal 3,2 m/s², normal referans jerk 4 m/s³. Gerçek jerk ile referans ayrı alanlarda. BRK yumuşatılmaz, fiziksel tepe saklanır. Hızlı çekirdek tüm kuyrukla birlikte P95 ≤25 ms, OOM ve dış yazım sıfır.

### Test öncesi yerleşim ve iletişim denetimi

Her profil için fiziksel GPU kimliği, NUMA ve PCIe bağlantısı, her iki yönde eş erişim yeteneği, görünür IOMMU grupları, süreç listesi ve boş başlangıç MiB değeri kayda girer. A ve B aynı kart yükü ve aynı paket dizisi ile ayrı süreçlerde çalışır. Önceki işçinin ve çocuklarının çıkışı, CUDA belleğinin başlangıç toleransına dönüşü ve kilidin serbest kalması gerekir. Aktif VLM en fazla bir, kuantizasyon yasak. M08 için kalan görsel gövde ayrı kimlik, tepe MiB ve gecikme dizisi ile bütçelendirilir. Alternatif bağlam projeksiyonu ayrı L2 koludur. Üst katmanlar için yalnız FP16/BF16, sayısal kontrol ve M11 için FP32/FP64 kullanılır.

[Ölçüm protokolü](DEEP_RESEARCH_DOSSIER.md#yük-altında-aktarım) üç boş ve her bağlam uzunluğu için üç yüklü tekrar içerir. Gerçek model yüküyle eşzamanlı sensör trafiği ile gerçek sürüş iki ayrı satırdır. Sürekli sürüşte yük deneyi her adayla tekrarlanır. M23 üretim, tüketim, kopya başlangıç/bitiş ve M22 yayın zamanları aynı monoton saatte tutulur. CPU kontrol iş parçacığında CUDA beklemesi, işçi yanıtı için bloklayan IPC, 25 ms üzeri hızlı P95 veya gizli ikinci VLM ret nedenidir. 1→0 dönüşünde önce küçük ve seyrek çıktı, zorunlu büyük dönüşte sabitlenmiş tampon denenir. M03 değişiminde yalnız eski görsel kodlayıcı bile kalırsa maliyet satırı boş olamaz.

[Bağımsız test raporu](PRE_ANTIGRAVITY_BENCHMARK_REPORT.md) tanım kilidini, harita taramasını, sensör/spawn doğrulamasını ve ölçülmüş davranışı ayrı tutar.

### Adaylara geçiş önkoşulu

V2b için L1 ve L2 aynı yalıtımı kullanır. Her aday `git worktree add -b exp/<katman>-<aday> <ayrı-dizin> v4-astra-baseline-frozen` ile başlar. V4-Astra ve sonraki adaylar birbirinin deney kodunu devralmaz. Aynı tabanın üzerindeki ek commit'ler yalnız ilgili adaya aittir. [Yürütücü](../../scripts/run_benchmark_suite.py) etiket, SHA, temiz çalışma ağacı, dal ortak atası, kayıtlı giriş özeti, kart başına bellek, çıkış temizliği, hızlı P95 ve rol denetimlerini yapar. Deney dosyaları her iki çalışma ağacının dışında tutulur. Hiçbir doğrulama rolü kayıtlı durumu elle geçti olarak işaretleyemez.

V2 ana kaydı her kol için 1.920 kuru ve 480 kapalı örnek gerektirir. Odak kümesi küçük ölçekte kapalı olarak işaretli 120 tanımdır. Aday aşamasında önce odak kuru, sonra odak kapalı, en son dört ölçek gelir. Yetersiz kanıt, ek model için güvenlik reddi veya terfi sayılmaz. Referans ölçüsü olmadığı sürece fark hesaplanmaz.
