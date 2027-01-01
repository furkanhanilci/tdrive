# V4-Astra · Güncel durum ve aksiyon defteri

**31 Aralık 2026 · main · NO-GO.** Tek çalışma kökü `$HOME/Desktop/FH/Academic/Thesis/Astra-Runner`. Dosya düzeni ve çalışma ortamı birleştirildi. İlk iş N-01, D-005, D-006 ve D-011 için güvenli komut sürekliliğidir. AETHRA beklemede. Bu düzenleme sırasında sürüş, kampanya, ağırlık eğitimi veya PID taraması yapılmadı.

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

**Hız ölçütü · son kullanıcı kararı.** Yukarıdaki 50 km/sa maddesini yorumlar. Sabit 50 km/sa şart değil. Koşul izin verdiğinde 50'ye çıkılmalı ve o hızda güvenli kalınmalı. Güvenlik gerekçesiyle yavaş gitmek başarı sayılmaz.

[Bilimsel ölçüm planı](docs/KARSILASTIRMA_METRIKLERI.md) · [Karar kronolojisi ve yetki sınırları](docs/gecmis/06_KARAR_KRONOLOJISI.md) · [Karşılaştırma süresi ve hızlandırma planı](reports/pre_antigravity/KARSILASTIRMA_SURESI.md) · [CPU tekrar sonuçları](reports/pre_antigravity/review_0d854fd.json)

## Bugün ne değişti?

| Konu | İşlem | Doğrulama |
|---|---|---|
| Çalışma kopyaları | 40 eski üst dizin ve dosya çalışma alanından kaldırıldı. Bir çalışma ağacı ve tek çalışma dalı var. | Önce tam arşiv, kaynak karşılaştırması ve tüm Git başvuruları için kurtarma paketi alındı. Eski tez dalının aktarım kaydı [burada](sync_pack/README.md). |
| Çalışan bağımlılıklar | Ortam, iki üretici, kontrol kitaplığı, ağırlıklar, test verileri ve kayıt yolları aynı kök altında. | M11/M12 çekirdek dosyaları [src/policy_core](src/policy_core) altında. Eski kopyalarla bayt düzeyinde karşılaştırıldı. |
| Eski hizmetler | Eski dizinlere bağlı 11 servis kapatıldı. Eski tdrive taslağı yeniden oluşunca projeye özel eşitleme bağlantısı yedeklendi. | Yeni kökte eski hizmetleri tekrar başlatma. Bu işlem VRAM altında canlı başarım ölçümü sayılmaz. |
| Karşılaştırmalar | 18 dalın özgün JSON sonuçları [tek dizinde](reports/comparisons/README.md). | Her kaydın SHA-256 değeri devir dosyasıyla eşleşir. İki çalıştırılamayan seçenek ile bir mükerrer ad ayrı sonuç sayılmadı. |
| Belgeler | Bağlantılar, çalışma kılavuzu, manuel denetim ve AETHRA yolları güncellendi. | [Geçmiş](docs/gecmis/README.md) · [Sınama](ASTRA_RUNBOOK.md) · [Dosya düzeni](docs/gecmis/04_DIZIN_GECISI.md) |

## Devreye alma turu · `V4_aethra` dalı

Ara raporlar [ayrı klasörde](aethra_governance_reports/README.md). Etkin dal `V4_aethra`. Yukarıdaki kilitli bloktaki `main` ifadesi önceki döneme aittir.

31 Aralık 2026. **NO-GO sürüyor.** Aşağıdaki satırlar eski N ve D kayıtlarının özgün metnini değiştirmez, üzerine sonuç ekler. Dal adı AETHRA kampanyasının başladığı anlamına gelmez. Kanıtın yerel kopyası `.local/results/devreye_alma_20261231`.

| Kayıt | Bu daldaki durum | Kanıt |
|---|---|---|
| N-01, D-005 | Düzeltildi. `predicted overlap` aynı adımda BRK 0,95 verir. Şerit veya plan kaybı `MRC` olarak yazılan denetimli duruştur. Yedek sürücü yok, MRC yalnız yavaşlatır. | Birim ve hata enjeksiyonu testleri. Canlıda MRC ve BRK adımları görüldü. Dinamik aktörle canlı deneme yok. |
| D-006 | Düzeltildi. BRK tehdit sürdükçe kalır, eski plana kilitlenmez. | Birim testleri. |
| D-011 | Düzeltildi. Bırakmada fiilî fren 1,0 yerine 0,76'dan düzgün iner. | Canlı tezgâh, 2/2 eş sonuç. Bırakma penceresinde en yüksek jerk 14,8'den 9,1 m/s³'e indi. |
| N-02, D-013 | Kısmen. Geciken plan atılır ve sürüş sürer. Sınır 24 adım, değişmedi. | Canlıda 25 adımlık bir plan atıldı. Teslimler 19–24 adım, pay çok dar. |
| D-015 · yeni | Düzeltildi. Sensör yükünde ham komutların 32/320'si kendi adımına yetişmiyordu, BRK dahil. | `tick` öncesi senkron doğrulama ile 0/320. Ek maliyet P95 0,77 ms. |
| D-016 · yeni | Düzeltildi. 50 hedefinde araç 52,5–56,2 km/sa gidiyordu. CARLA eski gaz isteğini saklıyordu. | Düz yol tezgâhı 2/2 deneme, son 5 s 49,99–50,22 km/sa. Kazanç değişmedi. Tam V4 bu hızı henüz tutmadı. |
| D-008 | Kısmen. D-016 bir nedenini açıklıyor. 49–66. adımlar yeniden ölçülmedi. | Eşleştirme açık. |
| D-017 · yeni P1 | **Açık.** Tam V4 boş yolda hızı koruyamıyor. Flow, kamera koridorundaki viraj kaymasının yaklaşık 0,42'sini, DiT 0,69'unu dönüyor. Plan şeritten 1 m sapınca M13 reddediyor ve araç duruyor. | Dört sürüş, 39 ve 42 plan. Kök neden incelemesi: Flow ağırlıkla ego geçmişini uzatıyor, M11'de şerit girdisi yok. [Rapor 03](aethra_governance_reports/03_2026-12-31_viraj_kok_neden.md). |
| D-018 · yeni P2 | **Açık.** Bir Geo planının reddi 24,9 m'deki noktadan geldi. Kamera koridoru 4,5–22 m arasını ölçüyor. | Tek olay. 73 sahnede koridorun P95 hatası 20 m'de 0,42, 25 m'de 0,74, 30 m'de 1,70 m. Eşik değiştirilmedi. |
| D-019 · yeni P2 | **Açık.** Aktörsüz yolda 9 adım BRK. Kaynağı radar olabilir, doğrulanmadı. | `uzun600d`, 534–542. adımlar. |
| D-020 · yeni P1 | Düzeltildi. Gönderim hata verirse aynı karedeki acil fren `STALE_DROP` ile engelleniyordu. | Dört noktada hata enjeksiyonu, canlıda 3/3 aynı karede 0,95. |
| D-021 · yeni P2 | Kısmen. PhysX 0,5 m/s altında her frende tekeri kilitliyor. MRC freni önceden bırakıyor. | Canlı tezgâhta jerk 200–204'ten 76–151'e indi. Olağan Ackermann duruşu açık. |
| D-022 · yeni P1 | Düzeltildi. İz hazırlığı diğer algı işlerini bekliyordu, artık paralel. | 54 karede çıktı bit düzeyinde aynı. Teslim yaşı 22/24'ten 17/18 adıma indi. |
| D-023 · yeni P2 | Düzeltildi. Fren bırakma kazancı bazen bir adım geç uygulanıyordu. | Canlı tezgâhta 900 adımda geç kalan 0. |
| D-024 · yeni P1 | Düzeltildi. Öğrenilmiş modellere eğitimde görmedikleri ivme sıçramaları giriyordu (12,3'e karşı en çok 2,83 m/s²). | İmkânsız Flow planı 3'ten 0'a indi. Ortalama hız artışı kanıtlanmadı. |
| D-025 · yeni P1 | **Açık.** Sıcak RTF 0,54–0,56'dan 0,49–0,52'ye indi, hedef ≥0,50. | [Rapor 05](aethra_governance_reports/05_2026-12-31_plan_yasi_ve_ivme.md), `n4` 0,494. |
| D-026 · yeni P2 | **Açık.** İki sürüşte tepe hız 52 km/sa. | `n1` ve `n5`. |
| D-027 · yeni P1 | Düzeltildi. Hızlanma istendiğinde CARLA'daki eski yavaşlama isteği sürüyordu. | Tezgâhta gerçekleşen hızlanma oranı 0,17'den 0,38'e çıktı. [Rapor 06](aethra_governance_reports/06_2026-12-31_hizlanma_ve_viraj.md). |
| D-028 · yeni P1 | **Açık.** Seçilen planlar virajda şeritten çıkıyor, M13 durduruyor. 13 planın 7'sinde havuzda iyi bir öğrenilmiş aday vardı, 3'ünde yalnız Geo iyiydi, 3'ünde plan hakeme göre şeritteydi. | [Rapor 08](aethra_governance_reports/08_2027-01-01_denetim_talimatlari.md). NAVSIM uyarlaması işe yaramadı: [Rapor 07](aethra_governance_reports/07_2026-12-31_m11_serit_uyarlamasi.md). Town12 eğitimi de ölçütleri geçmedi, eklenmedi: [Rapor 10](aethra_governance_reports/10_2027-01-01_m11_carla_egitimi.md). Qwen algı başlığı da virajda bugünkü koridoru geçemedi: [Rapor 15](aethra_governance_reports/15_2027-01-01_algi_basligi_viraj.md). |
| D-029 · yeni P1 | Düzeltildi. Kazançlar doğrulanmadan simülasyon ilerlemiyor. Sorgu hatası acil freni de engellemiyor. | Canlı hata enjeksiyonu 12/12, `6609d01`. Rapor 10. |
| D-030 · yeni P2 | **Açık.** MRC girişinde gaz tek karede kesiliyor, jerk 32–54 m/s³. | p1–p4 ham kayıtları, Rapor 08. |
| D-031 · yeni P1 | **Açık.** M06 riski yalnız iki Geo adayına ulaşıyor. M10, M24 ve M26 bağlantıları yok. VLM karşılaştırmasından önce kapatılmalı. | 144 planın 1'inde etkileyebildiği aday seçildi. [Rapor 09](aethra_governance_reports/09_2027-01-01_kontrol_ve_m06.md). |
| D-032 · yeni P2 | **Açık.** M14-A örneklemeli, tasarımdaki NMPC değil. M14-C yanal ivmeyi yalnız ilk adımdan alıyor. | Rapor 09. |
| D-033 · yeni P1 | Onarıldı, canlı kanıt zayıf. Yalnız renkten gelen leke, RT-DETR hiç lamba görmüyorsa duruş başlatamıyor. | `5bfad05`, dört sürüşte olay yok ama yalnız biri o noktayı rahat geçti. [Rapor 12](aethra_governance_reports/12_2027-01-01_ogrenilmis_lamba.md). |
| D-034 · yeni P1 | **Kısmen düzeltildi.** Araç kırmızıda geçiyordu. Artık boyalı çizgiyi kameradan okuyor ve erken yavaşlıyor. Çizgisi okunamayan kavşaklar açık, resmi CARLA ölçütü duruşu yine ihlal sayar. | 1 numaralı kavşakta iki canlı duruş, çizgiden yaklaşık 3 m önce ve acil frensiz. [Rapor 21](aethra_governance_reports/21_2027-01-01_durma_cizgisi.md), [Rapor 22](aethra_governance_reports/22_2027-01-01_erken_yavaslama.md). |
| D-035 · yeni P1 | **Açık.** Kalkışta araç yan dönüp şerit koridoru dışında kaldı, 600 adımın 310'u duruş. | Bir sürüş, s2. Rapor 11. |
| D-036 · yeni P1 | **Yeniden açıldı.** Sıçrama giderildi, ama koridor 1 m'den fazla yanlış okununca hiçbir aday geçemiyor ve araç kalkamıyor (D-037). Geo yolları araçtan değil şerit ortasından başlıyordu. 2.580 adayın 516'sı ilerlemeden yana sıçrıyordu, 7'si uygulandı. | Kayıtlı karelerde 516'dan 0'a indi: [Rapor 16](aethra_governance_reports/16_2027-01-01_geo_baslangic.md). Canlı dört sürüşte de 0. Hız artışı kanıtlanmadı (p = 0,17): [Rapor 17](aethra_governance_reports/17_2027-01-01_geo_canli.md). Gerileme: [Rapor 18](aethra_governance_reports/18_2027-01-01_canli_kirmizi_ve_takilma.md). |
| D-037 · yeni P1 | **Kısmen düzeltildi.** Koridor hedeften ve iki yanından okunuyor, pencere ±8 m. Kavşaklarda takılma sürüyor. Ana karar ile izleyici hâlâ farklı okuyabiliyor. | 2 kırmızı denemesinde 900 adımın 639 adımı duruş. [Rapor 19](aethra_governance_reports/19_2027-01-01_koridor_hafizasi.md), [Rapor 21](aethra_governance_reports/21_2027-01-01_durma_cizgisi.md). |
| D-038 · yeni P1 | **Açık.** Şerit çizgisi olmayan yolda araç hiç kalkmıyor. Geniş koridor kaldırımı şerit sandı, bu düzeltildi. | Sahte okuma 115 kareden 0 kareye indi. [Rapor 18](aethra_governance_reports/18_2027-01-01_canli_kirmizi_ve_takilma.md), [Rapor 21](aethra_governance_reports/21_2027-01-01_durma_cizgisi.md). |
| D-039 · yeni P1 | **Uygulandı, canlı faydası kanıtlanmadı.** Kullanıcı onayıyla, 1 m dışındaki yavaş araç şeride dönen planı izleyebilir. Sınır değişmedi. | Kayıtlı adaysız kare 10 kareden 0 kareye indi, canlı ana karelerde devreye girmedi. [Rapor 20](aethra_governance_reports/20_2027-01-01_donus_istisnasi.md). |
| D-040 · yeni P1 | **Kısmen düzeltildi.** Radar artık kameranın ölçtüğü şeridi izliyor, canlıda radar hayaleti 42 kareden 0 kareye indi. Radar, virajda yol dışındaki korkuluğu şeritte duran engel sanıyor ve hızlı yollar veto ediliyor. | 655 boş yol karesinin 132 tanesinde. Koridor kapısı 42 kareye indiriyor, gerçek araçla sınanmadı. [Rapor 23](aethra_governance_reports/23_2027-01-01_hiz_kaybi.md). |
| D-041 · yeni P1 | **Açık.** Kısa bir frenden sonra Flow adaylarının tümü durmaya yakın hız istiyor, araç önü boşken yavaşlıyor. Ortalama 21,4'ten 28,0 km/h'ye çıktı. Kullanıcı hedefi yaklaşık 30. | [Rapor 23](aethra_governance_reports/23_2027-01-01_hiz_kaybi.md). |
| D-042 · yeni P1 | Düzeltildi. 49 km/h'de virajdan çıkıp çarpma. Biten duruş planı direksiyonu dışa çevirdi, MRC bu açıyı tuttu. | Canlı set, temas 0/6. [Rapor 24](aethra_governance_reports/24_2027-01-01_carpisma_ve_hiz_tavani.md). |
| D-043 · yeni P1 | **Açık, tezde sınırlılık.** Hazır planlayıcılar son hızı sürdürüyor, otoyolda araç 32 km/h'yi geçmedi. 60 km/h tavanı bu yüzden etkisiz ve kapalı. | [Rapor 24](aethra_governance_reports/24_2027-01-01_carpisma_ve_hiz_tavani.md). |
| Pasif modüller | **Açık.** M29, M32, M33, M34, GTRS ve M37 taban sürümden beri canlı yola bağlı değil. Bu dalda modül kapatılmadı. | [Rapor 04](aethra_governance_reports/04_2026-12-31_inceleme_yaniti.md) |

600 adımlık tam V4 sürüşleri, `general-medium-52`, dinamik aktör yok:

| Koşu | Ortalama / tepe km/sa | MRC | BRK | Yol m |
|---|---|---|---|---|
| b · hız düzeltmesinden önce | 16,2 / 54,7 | 99 | 0 | 135,0 |
| c | 12,5 / 36,4 | 86 | 0 | 104,1 |
| d | 13,6 / 36,9 | 86 | 9 | 113,6 |
| e | 7,9 / 33,3 | 31 | 0 | 65,9 |

Dördünde kayıtlı temas 0, M15 reddi 0. İlk deneme 198. adımda D-015 nedeniyle kesildi. Hızlı P95 15,7–16,3 ms, sıcak RTF b, c ve d için 0,53–0,55. e koşusunda girdiler ayrıca kopyalandı.

## Kanıt ayrımı

- [100 adımlık sürüş](reports/pre_antigravity/E2E_INTEGRITY_AUDIT.md) üreticisi `82d54c4`, rapor kesiti `da20f29`, bağımsız inceleme kesiti `346bfd3`. Arada çok kısa yol parçalarının reddi eklendi. Bu sonuçlar yeni çalışma ağacında alınmış değildir.
- 100/100 yazım, 0 M15 reddi, 0 temas, 10,485 m. Ortalama 7,65 ve tepe 21,66 km/sa. 100/100 nominal hedef 50 km/sa. En yüksek VCU hız isteği 26,87 km/sa. Ölçümde 20 km/sa üzeri yalnız 4 kare, 50 ve üzeri 0 kare. Sürekli hızlı sürüş kanıtı açık.
- Hızlı P95 14,645 ms. Sıcak RTF 0,534, soğuk RTF 0,143. GPU 0/1 tepe 17.225,63 / 16.733,44 MiB. Kapanış 0 / −32 MiB. Bu kayıt maraton belleğini sınamıyor.
- Hareketli seyirde 63 kare, en yüksek ivme 3,00 m/s², jerk P95 5,19 ve tepe 6,59 m/s³. İlk kavramada üç ham ihlal görünür kalır. Araç tezgâhı vites kaynaklı darbeyi destekler. Fren bırakma ayrı bir sorundur.
- İlk denetimde 0 P0 bildirildi, 11 P1 ve 3 P2 kaydedildi. 68 × 6 kapsam hücresi ve 14 bulgunun komut alanı boş. İki inceleme bağımsız kör oy oluşturmaz. Önem dereceleri ilk raporun atamasıdır. Kanıt gelene dek hiçbir madde kapatılmadı.

## İlk 14 kayda ek doğrulamalar · kapanış yok

İlk rapordaki 0 P0 geçmiş beyanıdır. Aşağıdaki sınıflar yeniden inceleme önceliğidir. N-02 ve N-03 önceki bulgularla örtüşür. 17 bağımsız kök neden iddiası yok.

| Kayıt | Kanıt ve sınırı | Sonraki kontrol |
|---|---|---|
| N-01 · P0 açık | 7607. kare, 10,915 km/sa. Aynı ilk takip durumunda engelsiz VCU, 2,0–2,2 m BRK 0,95, 2,3–3,7 m arası 0,1 m adımda 15/15 `predicted overlap`, 3,8–4,1 m VCU. Tanımlı boşluk x−2,46 m. | D-005 ile birlikte ilk öncelik. Kontrol kaybında aynı karede yetkili güvenlik isteği ve M15 geri okuması doğrulanmadan hızlı koşuya geçme. |
| N-02 · P1 açık | İlk plan 0, sonraki teslimler 21/21/23/21 adım. `scripts/async_pipeline.py:40–46` içinde 24 kabul, sentetik 25 ret. `scripts/trajectory_tracker.py:60–65` olağan takip için 0 ≤ yaş < 48. | D-007/013. Teslim ve kullanım ayrı. Yaklaşık 35 adım bir tahmin. Kayıtlı 1,97–2,07 s duvar teslimi değişmeden 20 Hz olsaydı yaklaşık 39–42 adım ederdi. Canlı gerçek zamanlı test yapılmadı. Sınırı büyütme. |
| N-03 · P1 açık | `scripts/run_antigravity.py:55–80` yalnız general-medium-52, en çok 100 adım ve bitmiş işi doğrulama. `scripts/continuous_smoke.py:88–93` sadece ilk olayın clear olmasını kontrol ediyor. | D-010. Her iki kısıtın yanında aktör kurma, tetik, hakem, negatif kontrol ve yarıda kesilen sürüşün doğrulaması gerekli. Filtreyi tek başına kaldırma. |

**Komut kaybının yolu.** `src/longitudinal.py:68–83` boşluğu çözümden sonra sınayıp istisna üretiyor. `scripts/trajectory_tracker.py` BRK eşiği dışında hatayı komuta çevirmeden çıkıyor. `scripts/async_pipeline.py:113–119` takip çıktısını yazım bloğundan önce bekliyor. Dolayısıyla takipçi bu denemelerde istek döndürmüyor. Deney gerçek sınıflarla, yapay sabit engelle ve yazıcısız yapıldı. Fiziksel çarpışma veya gerçek fren pedalı gözlemi sayılamaz. Ayrı düz yol çözücü taramasında sıfır ivme, BRK sınırının 0,001 m dışı ve 1 km/sa aralıkla 3–27 km/sa bulundu. Dış tahmin olan yaklaşık 4–25 için birebir aynı deney tanımı yok.

**Karar yolu.** `scripts/continuous_policy.py:92–95` ve `src/astra_policy.py:23–59,130` semantik riski altı geometrik ivmenin yalnız ikisine taşır. M11'e doğrudan risk girişi yok. Dolaylı yol var. M03/M06'nın 0/86 istek farkı bu iki karedeki sonuçtur. Bütün durumlarda etkisizlik çıkarılamaz. M24 için 23/1.564 indeks farkı aynı ailede kaldı. M32, M33, M34 ve GTRS için bağımsız canlı kullanım gösterilmedi. Gereken görev, birleştirme, öğretmen kullanımı ve eksik entegrasyon ayrı ayrı işaretlenecek.

**Tekrar.** Depo kökünde `source scripts/env` ardından `CUDA_VISIBLE_DEVICES='' "$PY" scripts/review_evidence.py`. Yerel arşiv zorunlu. Orijinal sürüş özetinin 80 dosya sağlaması, yedi doğrulama çıktısı ve 55 satırlık karşı-olgu tekrarı eşleşti. Bu 55 satır, aşağıdaki 86 müdahale ile aynı örneklem değildir.

## Ortak onarım sırası

| Sıra ve bulgu | Gözlem | Kapatmak için gereken kanıt |
|---|---|---|
| 1 · D-005 P1 | Koridor veya plan geçerliliği kaybolduğunda takip istisna ile çıkabiliyor. | `scripts/trajectory_tracker.py`, `async_pipeline.py` ve M15 üzerinde son geçerli makbuz, istisna ve güvenli durumu aynı kareyle eşleştir. Sahte sürücü ekleme. |
| 1 · D-006 P1 | Önceki acil planın fren talebi, yeni plan gelene kadar tehlike kalksa da sürüyor. | Yeni tehdit, süren tehdit, kalkmış tehdit ve bayat planı ayrıştır. Gerçek tehditte aynı karede 0,95 fren korunmalı. |
| 1 · D-011 P1 | Bırakma denemesinde sıfır tabanlı 84 ve 92. adımda fiilî fren 1,0 okundu. 84. adım yaklaşık −7,11 m/s². | `scripts/m15_bridge.py` üzerinden komut, Ackermann isteği ve geri okuma ayrımı. İki bağımsız bırakmanın ardından 20 kesintisiz örnek al. Yeni vites PID taraması açma. |
| 2 · D-007 P1 | Altı işte 0/24 önbellek isabeti. İncelenen geçmiş kareler ortak değil. | Gerçekten paylaşılan ve ayrık karelerle sınama yap. İzler ile üretici sürelerini ayır. İsabetsizliği tek başına hata sayma. |
| 2 · D-008 P1 | 49–66. adımlarda hız talebi 18/18 kez giriş hızının altında. Fiilî hız yükseliyor. | Kaynak plan, hız, geçilen yay, tazelik ve teslimi eşleştir. İstek ile ölçümü ayrı tut. |
| 2 · D-013 P2 | Yakalama nesli kontrolü planın kullanım yaşını tek başına sınırlamıyor. | Simülasyon P95 2.050 ms. Soğuk ilk 22 kullanım ayrılınca duvar P95 3.870,36 ms, 78 kullanımda dört yeni plan. Sistem-1 ve M03 yaşları ile bayat paket retlerini ayrı ölç. |
| 3 · D-009 P1 | RB-1 özel takipçi kullanıyor. | Gerçek harita destekli ayrıcalıklı referansı etiketle. RB-2 ve tam kolla aynı araç, VCU, fren ve kayıt protokolünü doğrula. |
| 3 · D-010 P1 | `scripts/run_antigravity.py` tek sahne ve 100 adım ile sınırlı. | 250–300 adımda hedef ve gerçek hız, dinamik aktör, dört ölçek ve kesintiden devam testlerini ayır. |
| 4 · D-001 P1 | 86 eşli uyaranın 44'ünde M03 ve 52'sinde M06 riski değişti. Her ikisinde seçim ve istek farkı 0. | Dururken sıfırlanan geometrik profil ve doygunluğu incele. Dinamik aktörde M05, M03 ve M06 etkisini ayrı ayrı son yazıma izle. |
| 4 · D-002 P1 | 1.600 sentetik havuzun 36’sı seçim üretmedi. 1.564 geçerli eşte tam kol Flow/DiT/Geo sayıları 1.470/5/89. M35 nötrken 375/369/820. | Aynı hız, yollar, bellek ve aktörler korunarak kaynak etiketlerini değiştir. Seçim kotası koyma. |
| 4 · D-003 P1 | M24 çıkarılınca 23/1.564 seçim değişti. Aile değişmedi. | En yüksek seçenek, tam dağılım ve indeks farkını ayrı ölç. Sabit en yüksek sınıfı sabit vektör sayma. |
| 4 · D-004 P1 | 21 doğrulama seçiminin tamamı aynı aileden. Yedi günlükte üçer tohum var. | Oturum bazında oracle kaybı, kaynak maskesi, veto, yazım ve aday niteliğini karşılaştır. Eğitim için 28 günlük 24 bağımsız oturumu temsil ediyor. Kalibrasyonun epoch seçimindeki rolünü ayrıca incele. |
| 4 · D-012 P2 | Sabit geri bildirimin değiştirilmesi 83/86 isteği değiştirdi, seçim değişmedi. | Eğitim ve çıkarım sırasında iki alanın anlamı ve ölçeği eşleşmeden değişiklik yapma. |
| 5 · D-014 P2 | Sınamalar ortak derleme önbelleğinde çakışabiliyor. | Bu geçişte sıralı test yapıldı. Paralel derleme izolasyonu henüz kanıtlanmadı. |

**Bağımsız kontrol.** İki kaynak kare × 43 yapay müdahalede M26 için 39 seçim ve 41 istek, GRU için 47 ve 86, BEV için 1 ve 3, M35 için 44 ve 65 değişti. Müdahalesiz tekrar 0 ve 0. Bunlar VCU istekleridir. Gerçek trafik güvenliği ve fiilî M15 komutu ayrıca ölçülmelidir.

**Yerel kaynaklar.** `Denetim/raporlar/inceleme_346bfd3/INCELEME.md` ve yanındaki dört CSV, ilk raporun `A/bulgular.csv` dosyası ve `KANIT_yeni.sha256`. Orijinaller değiştirilmedi. Kökten `sha256sum -c Denetim/raporlar/inceleme_346bfd3/KANIT_yeni.sha256` kullanılabilir.

## Kapanış ve sabitler

R1–R7 için kanıtlı kapanış, P0 ve P1 temizliği, dört bağımsız oy bekleniyor. Dört ölçekli dayanıklılık, eşli katkılar, 6–8 saatlik bütçe pilotu, izlenebilirlik ve vaka dosyaları açık. Mevcut 5/5 aktör hakem kaydı önceki tezgâh kanıtıdır. Hazırlık etiketi oluşturulmadı.

- `v4-astra-baseline-frozen` → `d280f8bd7c40f93fb483775c8996b4dd1e676bc6`
- `scenarios_manifest.json` → `f5f7796bbf4bddd05d626f89957f6c07984b43b6ef067190703d60cc49b9b663`
- 1.920 senaryo ve 960 saklı harita tarifi eğitim veya ayar için kullanılamaz. Tek VLM, kuantizasyonsuz BF16/FP16, seçici ve fizik FP32/FP64. Hızlı P95 ≤25 ms, sıcak RTF hedefi ≥0,50, alt sınır 0,25. Kapanış artışı kart başına ≤64 MiB.

## Karar ve süre incelemesindeki kontroller · 31 Aralık 2026

[CPU testleri](reports/tests/karar/current.log) 120 geçiş (116 önceki, 4 yeni). [Benchmark](reports/tests/karar/bench.log) 13 geçiş. [Tarihsel testler](reports/tests/karar/legacy.log) tek sıralı çalıştırmada 351 geçiş, 189 uyarı ve 59 alt test. Toplam 484 test ve 59 alt test. Bunlar yazılım kontrolleridir. Hazırlık oyu veya yeni sürüş sayılmaz. Yeni kontroller, denetçi metinlerinin ve R1–R7 kapılarının aynı kalmasını, karşılaştırma hesabını ve zaman damgası eşleşmesini sınar.

## Önceki dizin birleşimi sırasında alınan sonuçlar

| Kontrol | Sonuç |
|---|---|
| [Güncel CPU testleri](reports/tests/yerlesim/verified-tests.log) | 116 geçti |
| [Benchmark birim testleri](reports/tests/yerlesim/verified-bench.log) | 13 geçti |
| [Sıralı regresyon](reports/tests/yerlesim/verified-legacy.log) | 351 geçti, 59 alt test geçti, 189 uyarı |
| [Model dosyaları](manifests/models.csv) | 36/36 SHA-256 eşleşmesi |
| [Yerel algı paketi](manifests/astra_models.sha256) | Görsel bileşenler ve yapılandırmaları doğrulandı |
| Yerel bağımsız inceleme | 26/26 dosya özeti eşleşti |

Toplam 480 test ve ayrıca 59 alt test. Yeni canlı sürüş, bellek tepe ölçümü veya kapanmış denetim bulgusu yok.
