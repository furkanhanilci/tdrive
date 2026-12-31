# V4-Astra · Güncel durum ve aksiyon defteri

**31 Aralık 2026 · main · NO-GO.** Tek çalışma kökü `$HOME/Desktop/FH/Academic/Thesis/Astra-Runner`. Dosya düzeni ve çalışma ortamı birleştirildi. Bir sonraki ortak çalışma D-005, D-006 ve D-011. AETHRA beklemede. Bu düzenleme sırasında sürüş, kampanya, ağırlık eğitimi veya PID taraması yapılmadı.

## Bugün ne değişti?

| Konu | İşlem | Doğrulama |
|---|---|---|
| Çalışma kopyaları | 40 eski üst dizin ve dosya çalışma alanından kaldırıldı. Bir çalışma ağacı ve tek çalışma dalı var. | Önce tam arşiv, kaynak karşılaştırması ve tüm Git başvuruları için kurtarma paketi alındı. Eski tez dalının aktarım kaydı [burada](sync_pack/README.md). |
| Çalışan bağımlılıklar | Ortam, iki üretici, kontrol kitaplığı, ağırlıklar, test verileri ve kayıt yolları aynı kök altında. | M11/M12 çekirdek dosyaları [src/policy_core](src/policy_core) altında. Eski kopyalarla bayt düzeyinde karşılaştırıldı. |
| Eski hizmetler | Eski dizinlere bağlı 11 servis kapatıldı. Eski tdrive taslağı yeniden oluşunca projeye özel eşitleme bağlantısı yedeklendi. | Yeni kökte eski hizmetleri tekrar başlatma. Bu işlem VRAM altında canlı başarım ölçümü sayılmaz. |
| Karşılaştırmalar | 18 dalın özgün JSON sonuçları [tek dizinde](reports/comparisons/README.md). | Her kaydın SHA-256 değeri devir dosyasıyla eşleşir. İki çalıştırılamayan seçenek ile bir mükerrer ad ayrı sonuç sayılmadı. |
| Belgeler | Bağlantılar, çalışma kılavuzu, manuel denetim ve AETHRA yolları güncellendi. | [Geçmiş](docs/gecmis/README.md) · [Sınama](ASTRA_RUNBOOK.md) · [Dosya düzeni](docs/gecmis/04_DIZIN_GECISI.md) |

## Kanıt ayrımı

- [100 adımlık sürüş](reports/pre_antigravity/E2E_INTEGRITY_AUDIT.md) üreticisi `82d54c4`, rapor kesiti `da20f29`, bağımsız inceleme kesiti `346bfd3`. Arada çok kısa yol parçalarının reddi eklendi. Bu sonuçlar yeni çalışma ağacında alınmış değildir.
- 100/100 yazım, 0 M15 reddi, 0 temas, 10,485 m. Ortalama 7,65 ve tepe 21,66 km/sa. 20 km/sa üzeri yalnız 4 kare. Sürekli hızlı sürüş kanıtı açık.
- Hızlı P95 14,645 ms. Sıcak RTF 0,534, soğuk RTF 0,143. GPU 0/1 tepe 17.225,63 / 16.733,44 MiB. Kapanış 0 / −32 MiB. Bu kayıt maraton belleğini sınamıyor.
- Hareketli seyirde 63 kare, en yüksek ivme 3,00 m/s², jerk P95 5,19 ve tepe 6,59 m/s³. İlk kavramada üç ham ihlal görünür kalır. Araç tezgâhı vites kaynaklı darbeyi destekler. Fren bırakma ayrı bir sorundur.
- İlk denetimde 0 P0 bildirildi, 11 P1 ve 3 P2 kaydedildi. 68 × 6 kapsam hücresi ve 14 bulgunun komut alanı boş. İki inceleme bağımsız kör oy oluşturmaz. Önem dereceleri ilk raporun atamasıdır. Kanıt gelene dek hiçbir madde kapatılmadı.

## Ortak onarım sırası

| Sıra ve bulgu | Gözlem | Kapatmak için gereken kanıt |
|---|---|---|
| 1 · D-005 P1 | Koridor veya plan geçerliliği kaybolduğunda takip istisna ile çıkabiliyor. | `scripts/trajectory_tracker.py`, `async_pipeline.py` ve M15 üzerinde son geçerli makbuz, istisna ve güvenli durumu aynı kareyle eşleştir. Sahte sürücü ekleme. |
| 1 · D-006 P1 | Önceki acil planın fren talebi, yeni plan gelene kadar tehlike kalksa da sürüyor. | Yeni tehdit, süren tehdit, kalkmış tehdit ve bayat planı ayrıştır. Gerçek tehditte aynı karede 0,95 fren korunmalı. |
| 1 · D-011 P1 | Bırakma denemesinde sıfır tabanlı 84 ve 92. adımda fiilî fren 1,0 okundu. 84. adım yaklaşık −7,11 m/s². | `scripts/m15_bridge.py` üzerinden komut, Ackermann isteği ve geri okuma ayrımı. İki bağımsız bırakmanın ardından 20 kesintisiz örnek al. Yeni vites PID taraması açma. |
| 2 · D-009 P1 | RB-1 özel takipçi kullanıyor. | Gerçek harita destekli ayrıcalıklı referansı etiketle. RB-2 ve tam kolla aynı araç, VCU, fren ve kayıt protokolünü doğrula. |
| 2 · D-010 P1 | `scripts/run_antigravity.py` tek sahne ve 100 adım ile sınırlı. | 250–300 adımda hedef ve gerçek hız, dinamik aktör, dört ölçek ve kesintiden devam testlerini ayır. |
| 3 · D-007 P1 | Altı işte 0/24 önbellek isabeti. İncelenen geçmiş kareler ortak değil. | Gerçekten paylaşılan ve ayrık karelerle sınama yap. İzler ile üretici sürelerini ayır. İsabetsizliği tek başına hata sayma. |
| 3 · D-008 P1 | 49–66. adımlarda hız talebi 18/18 kez giriş hızının altında. Fiilî hız yükseliyor. | Kaynak plan, hız, geçilen yay, tazelik ve teslimi eşleştir. İstek ile ölçümü ayrı tut. |
| 3 · D-013 P2 | Yakalama nesli kontrolü planın kullanım yaşını tek başına sınırlamıyor. | Simülasyon P95 2.050 ms. Soğuk ilk 22 kullanım ayrılınca duvar P95 3.870,36 ms, 78 kullanımda dört yeni plan. Sistem-1 ve M03 yaşları ile bayat paket retlerini ayrı ölç. |
| 4 · D-001 P1 | 86 eşli uyaranın 44'ünde M03 ve 52'sinde M06 riski değişti. Her ikisinde seçim ve istek farkı 0. | Dururken sıfırlanan geometrik profil ve doygunluğu incele. Dinamik aktörde M05, M03 ve M06 etkisini ayrı ayrı son yazıma izle. |
| 4 · D-002 P1 | M35 nötrken 1.564 geçerli eşte Flow seçimi 1.470'ten 375'e düşüyor. | Aynı hız, yollar, bellek ve aktörler korunarak kaynak etiketlerini değiştir. Seçim kotası koyma. |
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

## Bu düzenlemeden sonra yeniden çalıştırılan kontroller

| Kontrol | Sonuç |
|---|---|
| [Güncel CPU testleri](reports/tests/yerlesim/verified-tests.log) | 116 geçti |
| [Benchmark birim testleri](reports/tests/yerlesim/verified-bench.log) | 13 geçti |
| [Sıralı regresyon](reports/tests/yerlesim/verified-legacy.log) | 351 geçti, 59 alt test geçti, 189 uyarı |
| [Model dosyaları](manifests/models.csv) | 36/36 SHA-256 eşleşmesi |
| [Yerel algı paketi](manifests/astra_models.sha256) | Görsel bileşenler ve yapılandırmaları doğrulandı |
| Yerel bağımsız inceleme | 26/26 dosya özeti eşleşti |

Toplam 480 test ve ayrıca 59 alt test. Yeni canlı sürüş, bellek tepe ölçümü veya kapanmış denetim bulgusu yok.
