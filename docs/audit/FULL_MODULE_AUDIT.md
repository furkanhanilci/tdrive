Version: v1_pre_antigravity | Commit: d280f8bd7c40f93fb483775c8996b4dd1e676bc6 | Date: 2026-12-29

# τDRIVE V4-Astra • bütünlük denetimi

**30 Aralık 2026 ek kaydı.** [Sürekli kısa sürüş ve müdahale kanıtı](../../reports/pre_antigravity/E2E_INTEGRITY_AUDIT.md) · [Donanım ve hız](../../reports/pre_antigravity/SPEEDUP_AND_METHODOLOGY_LOG.md). Tarihsel satırlar ilk inceleme kapsamındadır. Güncel sensör taraması 8 haritada 480/480, bağımsız hakem kontrolü 5/5, tamamlanmış dinamik rota 0. Dış model ve sinerji çalışmaları 61 kayıtla makale kapsamına ayrıldı.

**Karar açık.** [Kabul kaydı](../../records/qualification.json) · [Fizik ve model kıyasları](../../reports/astra/STATUS.md) · [Onaylı 68 düğüm](../research/current_phase/v4_onay/baglantilar.csv)

Bu belge sürüm öncesi inceleme içindir. 39 numaralı modül ve 29 bileşenin hiçbirine altı koşulu birlikte geçti statüsü verilmedi. 68 satırın tamamında izlenen sözleşme ve eksik kanıt ayrıdır. Çevrimdışı hakem ve regresyonlara aktüasyon yetkisi verilmez.

## Kanıtların okunması

1. Kod ve çağrı için [sensör istemcisi](../../scripts/live_tick.py), [işçi grubu](../../scripts/resident_probe.py), [üretici ve algı kayıtları](../../reports/astra/live17), [politika](../../scripts/policy_replay.py) ve [geri okuma](../../reports/astra/live17/intervention.json) birlikte kullanıldı. Yol bağlantısı tek başına çağrı kanıtı vermez. Tasarım belgesi verilen satırlarda doğrulanmış bir canlı uygulama bulunamadı.
2. [Statik tarama](../../reports/astra/source_audit.csv) Python dosyalarındaki sabit dönüşleri, istisnaları, olası ikameleri, sayısal işlemleri ve CARLA sınırını listeler. **İncele** işareti o dosyada elle değerlendirilmesi gereken bir dal olduğu anlamına gelir. **Tarandı** otomatik kontrolde işaretli istisna veya boş gövde bulunmamasını ifade eder. Tedarikçi modellerinin tüm iç kodunu kapsamaz.
3. Birimler, eksenler ve türler uygulanan sözleşmenin kısa özetidir. Tek başına kalibrasyon testi sayılmaz.
4. Hedef çıkışlar sözleşmeden gelir. Fiili kullanım veya eksik bağlantı son iki sütundadır. [Kaynak kayıt](../../reports/astra/live17/vision.log) ile [aynı girişte başlık değişimleri](../../reports/astra/live17/audit.json) ayrıdır.
5. Sayısal sonuçlar sadece ilgili gözlem kapsamındadır. Ayrı çıkarma ölçümü bulunmayan satırda bağımsız nedensellik açıktır. Hiçbir kayıt kesintisiz sürüşten elde edilmiş bir katkı puanı değildir.
6. **Açık** sürekli asenkron sürüş, süreklilik ve bellek kararlılığı kanıtı bulunmadığını gösterir. **Dış** deney, hakem veya ölçüm katmanıdır.

| Kimlik ve işlev | 1 · Kaynak | 2 · Tarama | 3 · Veri | 4 · Hedef çıkış | 5 · Gözlem ve bağımsız etki sınırı | 6 · Sürekli |
|---|---|---|---|---|---|---|
| CAR · CARLA · MKZ 2020 | [live_tick.py](../../scripts/live_tick.py) | Tarandı | MKZ 0,05 s | RGB RAD EGO GT | 311→312 fizik geri okuması | Açık |
| RGB · Altı RGB kamera | [sensors.py](../../scripts/sensors.py) | Tarandı | BGRA×6 | M00 | Altı görünüm ve dört geçmiş anı | Açık |
| RAD · Ön radar | [vision.py](../../src/vision.py) | Tarandı | metre,Doppler | M00 | Ön izde radyal hız −11,80 m/s | Açık |
| EGO · Ego telemetrisi | [live_tick.py](../../scripts/live_tick.py) | Tarandı | m/s,m/s² | M00 | Gerçek hız ve ivme M11 ile M28'e girdi | Açık |
| NAV · Kaba navigasyon | [policy_replay.py](../../scripts/policy_replay.py) | İncele | ego-m | M00 | Düz ileri 50 m sabit deney hedefi, genel navigasyon yok | Açık |
| M00 · Girdi ve sağlık | [sensors.py](../../scripts/sensors.py) | Tarandı | kare | M01 M16 M33 M17 | Sekiz akış bariyeri, donmuş piksel denetimi açık | Açık |
| M01 · Koordinat dönüşümü | [surround.py](../../src/surround.py) | Tarandı | x-ileri,y-sağ | M23 M02 ROAD | Altı kamera dış dönüşümü, eksen testleri var | Açık |
| M16 · Zaman ve IPC | [response_probe.py](../../scripts/response_probe.py) | Tarandı | JSON,Nesil | M23 M02 M03 M04 M05 M07 M08 M25 M13 CHECK BRK M22 M17 | Atomik dosya, eski canlı 5 yarış hatası düzeltildi | Açık |
| M23 · Hareket telafisi | [evidence.py](../../src/evidence.py) | Tarandı | 10-kare | FUS MOT MID PAIR BEV ROAD LAMP M04 M29 BRK M17 | Geçmişte gerçek ego pozu, simülasyon zamanı TTL 50 ms, duvar zamanı telafisi açık | Açık |
| M02 · Görsel kanıt | [astra_bench.py](../../scripts/astra_bench.py) | İncele | BF16 | DET SSD TXT DEP PAIR BEV ROAD LAMP M03 M07 M08 GTRS M17 | RT-DETR ve SSD kutuları MOT'a gitti | Açık |
| DET · RT-DETR | [astra_bench.py](../../scripts/astra_bench.py) | İncele | 6×300×80 | SAM MOT | Altı kamera yüklü, iz girişinde yalnız ön görünüm | Açık |
| SSD · SSDLite320 | [astra_bench.py](../../scripts/astra_bench.py) | İncele | 3×320 | SAM MOT | Üç ölçek kutuları 384×216'ya çevrildi, ayrı katkı sayılmadı | Açık |
| TXT · Açık sözlük | [astra_bench.py](../../scripts/astra_bench.py) | İncele | BF16 | SAM | Grounding DINO ilk olayda SAM 2 kutularını verdi | Açık |
| SAM · SAM 2 segmentasyonu | [astra_bench.py](../../scripts/astra_bench.py) | İncele | maske-logit | FUS MID | İlk olay BEV, ayrıca dört ön kareye ayrı maske çağrısı | Açık |
| DEP · Metrik derinlik | [surround.py](../../src/surround.py) | Tarandı | metre | FUS | 6×518×924 derinlik, yalnız önde radar ölçeği | Açık |
| FUS · Radar ve derinlik | [surround.py](../../src/surround.py) | Tarandı | metre | MOT PAIR BEV | Radar örneği yetersizse ham ölçek riski | Açık |
| MOT · Sınıf tutarlı izler | [vision.py](../../src/vision.py) | Tarandı | ego-m | MID M30 SCN BRK | Cins tutarlılığı ve poz telafisi, rgb1 üç gözlem | Açık |
| MID · Maske ve iz kimliği | [mask_link.py](../../src/mask_link.py) | Tarandı | piksel→ID | PAIR BEV M31 | 291,301,311 aynı kimlik, iki devam, kameralar arası kanıt yok | Açık |
| PAIR · Çift kamera füzyonu | [surround.py](../../src/surround.py) | Tarandı | 0,25m | BEV | Örtüşme bitleri var, ayrı stereo kestirim yok | Açık |
| BEV · Çevresel BEV | [mask_link.py](../../src/mask_link.py) | Tarandı | 400×400 | M31 ROAD M30 SCN M26 | Aday ayak izi desteği M10 yan açıklığını etkileyebilir | Açık |
| M31 · Görüş ve örtülme | [mapfree.py](../../src/mapfree.py) | Tarandı | gölge-hücresi | M30 SCN M06 M09 BRK | Radar ile kısmi kör bölge, tam 3B görünürlük yok | Açık |
| ROAD · Yol ve kavşak | [mapfree.py](../../src/mapfree.py) | Tarandı | ego-m | LAMP M30 SCN | Görsel koridor, desteksiz yolda veto, kavşak kanıtı yok | Açık |
| LAMP · Uzak ışık ve çizgi | [heads.py](../../src/heads.py) | Tarandı | RGB+oy | SCN BRK | 17'de unknown, ışıklı kavşak testi yok | Açık |
| M30 · Çoklu aktör geleceği | [future_world.py](../../src/future_world.py) | Tarandı | 8×0,5s | SCN M09 M26 M10 | M26 içinde komşu gelecekleri, bağımsız yaya çıkışı eksik | Açık |
| SCN · Sahne anlık kaydı | [response_probe.py](../../scripts/response_probe.py) | Tarandı | JSON | M03 M05 M32 M33 M06 M34 M24 M07 M08 GEO M25 M13 JOINT CHECK M17 | Aynı kare ve iz bağlama, piksel özeti eksik | Açık |
| M03 · Asenkron VLM | [intent_json.py](../../src/intent_json.py) | Tarandı | BF16,JSON | M04 | InternVL altı alan, gerçek kuyrukta hatalı clear | Açık |
| M04 · İddia kaydı | [intent_json.py](../../src/intent_json.py) | Tarandı | altı-alan | M32 M06 | Şema ve çift anahtar denetimi, kalıcı iddia geçmişi yok | Açık |
| M05 · Beş ufuklu damıtma | [evidence.py](../../src/evidence.py) | Tarandı | 4→5×6 | M32 M06 | Beş ufuk riskte, maske devamı güven girişinde | Açık |
| M32 · Güven kalibrasyonu | [photometry.py](../../scripts/photometry.py) | Tarandı | çevrimdışı | M33 M06 M35 | Eksik. V4 olasılık kalibrasyonu ve Brier yok | Açık |
| M33 · Dağılım dışı girdi | [SOZLESME.md](../../docs/research/current_phase/v4_onay/SOZLESME.md) | Dış | OOD | M06 M24 M35 M13 M22 | Eksik. Girdi tutarlılığı dağılım dışı sınıflandırma değildir | Açık |
| M06 · Epistemik doğrulama | [astra_policy.py](../../src/astra_policy.py) | Tarandı | iddia×iz | M34 M24 M35 M26 M10 M17 | Duran araç ve hareketli iddiası CONFLICT, risk 1 | Açık |
| M34 · Toparlanma | [SOZLESME.md](../../docs/research/current_phase/v4_onay/SOZLESME.md) | Dış | toparlanma | M24 | Eksik. Pedal geçişi davranış toparlanması sayılmadı | Açık |
| M24 · Üst RL politikası | [options_head.py](../../src/options_head.py) | Tarandı | FP32 | M35 M07 M08 GEO M10 M11 M17 | Üç seçenekli taklit başlığı, öğrenilmiş sonlanma ve HRL eksik | Açık |
| M35 · Uzman yönlendirme | [options_head.py](../../src/options_head.py) | Tarandı | 3-olasılık | M07 M08 GEO GTRS M10 M17 | M11 aile terimi. Çıkarılınca 18/21 çevrimdışı değişim | Açık |
| M07 · Qwen-Drive Flow | [astra_flow.py](../../scripts/astra_flow.py) | Tarandı | BF16,6×8×3 | M09 | Ön üç kamera Qwen-Drive. 17'de 6/6 maskeli | Açık |
| M08 · ReCogDrive DiT | [astra_intern.py](../../scripts/astra_intern.py) | Tarandı | BF16,6×8×3 | M09 | ReCogDrive DDIM2, 17'de 6/6 maskeli | Açık |
| GEO · Geometrik üretici | [astra_policy.py](../../src/astra_policy.py) | Tarandı | 6×8×3 | M09 | Altı geometrik profil, 2 seçildi | Açık |
| M09 · Birleşik havuz | [astra_policy.py](../../src/astra_policy.py) | Tarandı | 18×8×3 | M25 M17 | Tüm aileler zorunlu, iki devamlı dallanma açık | Açık |
| M25 · Ön doğrulama | [policy_replay.py](../../scripts/policy_replay.py) | İncele | geçerlilik | M26 GTRS M10 M11 M17 | İlk dört noktada koridor, tüm ufukta geri gitme denetimi | Açık |
| M26 · Öğrenilmiş dünya | [future_world.py](../../src/future_world.py) | Tarandı | FP32,18×8 | M10 M17 | Kapalı karşı olgu Flow 4, açık ilk seçim Geo 2 | Açık |
| GTRS · Öğretmen skorları | [PLANLAMA.md](../../docs/research/current_phase/v4_onay/PLANLAMA.md) | Dış | tarihsel | M10 | Eksik. Çevrimdışı öğretmen kaydı mevcut, canlı puan yok | Açık |
| M10 · Aday özellikleri | [astra_policy.py](../../src/astra_policy.py) | Tarandı | 18×10 | M11 M17 | Ölçek düzeltmesi Geo 4 → 5, BEV ve M26 açıklığı | Açık |
| M11 · GRU · CVaR-PPO | [astra_policy.py](../../src/astra_policy.py) | Tarandı | FP32,GRU | ↺M24 M12 M17 | Bellek fark aralığı 0,04719, maskeli Geo 5 → Geo 2 | Açık |
| M12 · Sınırlı artık | [scoring.py](../../src/scoring.py) | Tarandı | 4×2 | M27 M17 | Sekiz kanal puanı, 17'de öneri reddi ve ham yol tekrarı | Açık |
| M29 · Çevrimiçi tanılama | [release.py](../../src/release.py) | Tarandı | kazanç | ↺M25 M27 M13 M14 JOINT M28 CHECK | Yerel pedal kestirimi, çevrimiçi lastik ve kütle tanılama yok | Açık |
| M27 · Zaman profili | [longitudinal.py](../../src/longitudinal.py) | Tarandı | 20×50ms | M13 M17 | Seçilmiş yolun yay uzunluğu ve hız referansı | Açık |
| M13 · Guardian · ön kontrol | [policy_replay.py](../../scripts/policy_replay.py) | İncele | zarf | ↺M34 ↺M11 M14 M17 | İlk veto sonrası aynı durumdan ikinci seçim live7, tam QP/CBF yok | Açık |
| M14 · Takip kolları | [dynamics.py](../../src/dynamics.py) | Tarandı | SI | LAT LON M17 | İki kol ve ortak ilk adım sınırı | Açık |
| LAT · M14-A · yanal | [dynamics.py](../../src/dynamics.py) | Tarandı | 23×24 | JOINT | Derlenmiş CasADi yanal örnek tarama, tam TUM NMPC kanıtı yok | Açık |
| LON · M14-B · boyuna | [longitudinal.py](../../src/longitudinal.py) | Tarandı | FP64,QP | JOINT | live17 ilk istek +2,663 m/s² | Açık |
| JOINT · M14-C · ortak zarf | [policy_replay.py](../../scripts/policy_replay.py) | İncele | ivme-elipsi | M28 | İlk adımda boyuna ve yanal birlikte, tahmin ufku tamamı eksik | Açık |
| M28 · Aktüatör dönüşümü | [release.py](../../src/release.py) | Tarandı | pedal±1 | CHECK M17 | Gerçek pedal ve ivme ile devralma, E tepe 114,69 | Açık |
| CHECK · M13 · çıkış kontrolü | [writer.py](../../src/writer.py) | İncele | son-komut | ↺M11 RTR M17 | Tek işaretli pedal ve çıkış doğrulaması | Açık |
| BRK · Bağımsız fren | [release.py](../../src/release.py) | Tarandı | 0,95 | RTR M17 | E tezgâhında 10/10 anında, canlı 17'de tetik yok | Açık |
| RTR · Komut yönlendiricisi | [control.py](../../src/control.py) | Tarandı | üçlü-komut | M22 M17 | Yetkili ana yol ve bağımsız fren talebi | Açık |
| M22 · Son yetki | [guardian.py](../../src/guardian.py) | Tarandı | nesil,token | M15 M17 | Tek çevrim yetkisi, izole istemci | Açık |
| M15 · Tek yazıcı | [writer.py](../../src/writer.py) | İncele | gaz,yön,fren | ↺CAR ↺M34 ↺M11 ↺M29 M17 | Tek onay ve sonraki karede 3/3 bileşen eşleşmesi | Açık |
| HW · İki GPU ve CPU | [resident_probe.py](../../scripts/resident_probe.py) | Tarandı | MiB,ms | M16 M17 | 79 eşzamanlı örnek, kapanışta işçi kalmadı | Açık |
| M17 · Karar ve aday izi | [policy_replay.py](../../scripts/policy_replay.py) | İncele | JSON | M18 M19 M21 | Ham aday ve karşı olgu dökümü | Dış |
| M36 · Senaryo üretimi | [stimulus.py](../../scripts/stimulus.py) | Tarandı | simülatör | M20 GT | Sadece kuyruk müdahalesi ve iki tezgâh olayı | Dış |
| M20 · Eşli rakipler | [matrix.py](../../scripts/matrix.py) | Tarandı | eşler | M19 | Eksik. Eski kıyas betiği V4 dört kol kanıtı sağlamıyor | Dış |
| GT · Yalıtılmış hakem | [stimulus_metrics.py](../../scripts/stimulus_metrics.py) | Tarandı | hakem | M19 | Eksik. Kamera örneği ayrı, canlı puan kampanyası yok | Dış |
| M18 · Replay ve XAI | [scoring.py](../../src/scoring.py) | Tarandı | karşı-olgu | M19 M21 | Aynı girişte çıkarma farkı, XAI sadakati açık | Dış |
| M19 · Ölçüm | [release_metrics.py](../../scripts/release_metrics.py) | Tarandı | 20Hz,SG5 | M37 M38 | Ham ve hareketli kırılım, tam konfor puanı açık | Dış |
| M21 · Damıtma ve veri | [adapt_options.py](../../scripts/adapt_options.py) | Tarandı | bölüm-kimliği | M37 M38 | Çevrimdışı taklit verisi, canlı sürekli damıtma yok | Dış |
| M37 · Pareto seçimi | [ENVANTER.md](../../docs/research/current_phase/v4_onay/ENVANTER.md) | Dış | Pareto | M38 | Eksik. Çok amaçlı seçim deneyi yok | Dış |
| M38 · Regresyon | [legacy_tests](../../scripts/legacy_tests) | Dış | CPU |  | Regresyon kopyası ve yeni dal birim sınamaları | Dış |
| SPEC · Deney protokolü | [PROTOKOL.md](../../docs/research/current_phase/v4_onay/PROTOKOL.md) | Dış | tasarım | M36 | Beş kapı, sürüm dondurulmadı | Dış |

## Bağımsız ek kontroller

### Veri bölümleri ve aktarım

[Oturum denetimi](../research/emergent_research/session_split.md) eğitim günlüklerini 35'ten 28'e düşürdü. Kaynak arşivi değiştirilmedi. M26 için 89.823 aktör penceresinden oluşturulan 32 komşulu, eyleme koşullu konum belleği FP32 hesaplanıyor. Sinirsel görüntü üreticisi veya fotogerçekçi gelecek simülatörü değildir. [Ayrılmış doğrulama](../../reports/astra/world_fit.json) üzerinde 18.527 pencere, ADE 0,7796 → 0,7416 m, hata P95 3,7934 → 3,5048 m. Gerçek yörüngeye koşullu bu ölçü CARLA çarpışma olasılığının kalibrasyonunu kanıtlamaz. Temel ağırlıkların eğitim geçmişinin tamamı elde yok.

[M11 uyarlaması](../../reports/astra/options_fit.json) donuk politika üzerinde 655 parametreli taklit başlığıdır. 80 çağ, 28 eğitim günlüğü, 8 kalibrasyon, 7 doğrulama günlüğü, günlük başına 3 tohum. ADE 6,332 → 0,254 m. Yönlendiriciyi çıkarınca 18/21 seçim değişti ve ADE 2,778 m oldu. Tam başlık 84/84 eğitim ve 21/21 doğrulama kararında Flow seçti. Bu kaynak yığılması ve seçenek sonlandırmanın eksikliği nedeniyle genel bir HRL üstünlüğü çıkarılamaz. M12'nin sekiz bileşeninin ortalama kare yer değiştirmesine etkileri aday kaydında tutulur. Eski PPO ödülünü yeniden eğitmedik.

### Geometri, hassasiyet ve algı

[17. denemenin izi](../../reports/astra/live17/vision.log) altı görüntüden 4.458 dolu hücre, 174 örtüşen görüş hücresi ve 1.872 semantik destekli hücre içeriyor. Aynı kareden ayrılan 86 radar dönüşünde yüzey mesafesi MAE 3,794 → 3,717 m. Görüntüler arası genelleme testi yok. Ön maskede rgb1 kimliği 291, 301 ve 311'de korunuyor. Ortak ızgarada tüm kameralar arası kalıcı kimlik, HOTA ve IDF1 doğrulaması açık. CARLA yerel y sağa, NAVSIM y sola pozitif. Çevrimdışı uyarlamada y ve açı işareti, yanal çözücü girişinde yerel yanal hız ve açısal hız tersleniyor. Araç hesabındaki 2,86 m yuvarlaması ve hedef 2,86047 m arasındaki fark sürüyor. Yol geometrisi senaryo kurulumunda kullanılıyor. Yoğun şerit ve ego ışık durumuna karşı tam süreç izolasyonu ve bağımsız kavşak testi tamamlanmadı.

DDIM katsayıları FP32 korunuyor. [Görüntü işçisi](../../scripts/astra_bench.py) ile [InternVL](../../scripts/astra_intern.py) ve [Flow](../../scripts/astra_flow.py) arasında süreç sınırı var. Düşük bit kuantizasyon uygulanmadı. FP16/BF16, FP32 ile bit düzeyinde özdeşlik iddiası taşımaz. M03 JSON altı alanı şemayla sınırlar. Kuyrukta yanlış clear ve hareketli ön araç beyanı hız kanıtı ile çelişti. M06 CONFLICT üretti. Bu erken dönüşte M05'in beş ufku doğrulanıyor ama risk sabit 1 olduğu için ufukların bu örnekte marjinal etkisi yok.

### Zaman, bellek ve yazma yetkisi

[İlk OOM](../../reports/astra/joint5/heads.error) sonrasında yalnız serbest önbellek blokları bırakıldı. Sonraki aynı anda yerleşim denemeleri kısa. İşçi süreleri ve bellek ölçümleri tek programın saf gecikmesi veya kesintisiz hizmet istatistiği olarak okunmamalı. Kart toplamları örneklemeli, PyTorch tepe değerleri süreç ayırıcısına ait. Masaüstü belleği ayrıca var. Saatler toplanmıyor. Simülasyon 50 ms adımda dururken M23 üretim kimliği ve TTL denetimi yapılıyor. M22 saati komutun yetki istemiyle başlıyor. Bu saat model çıkarımını içermez. Uzun akışta kayan gecikme, RAM eğimi, kuyruk taşması, bağımsız tazelik ve zombi süreç deneyi henüz yok.

M07 kare kimliğinin eski arşivde ondalık metin olması sıkı denetimde yakalandı. Yeni paketler tam sayı. Aynı alan iki kez geldiyse yürütme duruyor. [Denetçi](../../scripts/audit_tick.py) yeni kayıtta üretici boyutlarını, M26 riskini ve aktör sayısını, saatleri, maskeleri, 18 benzersiz adayı, seçim alındısını, yazım ve fiziksel geri okumayı denetler. Eski kayıtlar yalnız tarihsel modda okunur. Komut işçisinin hata halinde de beklenerek kapatılması eklendi. Tek müdahale, bütün sistem yollarında dış yazımın sıfır olduğu anlamına gelmiyor.

### Fizik ve süreklilik

[Gerçek aktüatör tekrarları](../../reports/astra/STATUS.md) iki sürüş için tüm ham tepeleri içeriyor. 0,95 acil fren dokuz örtülü yaya ve bir ön araç komutunda korundu. Ön araçta 331. adımda hız 0,292 m/s iken fren 0,95 oldu. Sonraki iki ivme −5,779 ve −0,044 m/s². Tepe 114,69 m/s³ kaldı. Otomatik vitesli yaklaşımda 87. örnekte 4,62 m/s² ölçüldü. 3,5 m/s² üst sınırı aşılmıştır. [İlk QP testi](../../reports/astra/local_17.log) sıcak başlatmada başarısız oldu. Yeni yol aynı kısıtlarla ölçülen ivmeden bir kez yeniden başlatıyor. Başarısızlık yine sürerse aday reddediliyor.

Kabul için açık kalanlar arasında otomatik vites ve tam duruş, sürekli P1/P3 rota 107, 20 Hz hızlı çekirdek P95, yokuş ve düşük tutunma, tüm bileşenler için eşli ablasyon, görülmemiş kavşaklar ve uzun süreli kaynak kararlılığı bulunuyor. Fizik önkoşulu geçilmediği için sürekli tam araç sürüşüne geçilmedi. Tasarımda çevrimdışı kalan bileşenlere yapay komut etkisi verilmedi.

## Son kesit ve karar

Tablodaki 17. deney ilk uyarlamaya aittir. [18 ve 19. müdahaleler](../../reports/astra/STATUS.md) oturum ayrımı sonrası aynı düzende ölçüldü. 19. kayıtta altı görüş, 4.457 dolu ve 180 örtüşen hücre, 86 ayrılmış radar dönüşünde 3,801 → 3,723 m hata ölçüldü. [Tekrar dosyasında](../../reports/astra/live19/audit.json) M26 tahmini tek başına kaldırılınca ilk seçim Flow 4, ham tekrar sonrasında onay Flow 5. Etkin seçim Geo 2. En büyük komut farkı 0,050715. M11 bellek duyarlılığı logit aralığı eski 0,000000417, uyarlama ile 0,03389. BEV aday desteği, M24, M35 ve etkileşim teriminin ayrı çıkarımları komut farkı üretmedi. M12 önerisi reddedildi ve ham aday yeniden sınandı.

**Sürüm kabul edilmedi.** 11 tek müdahale girişiminin 7'sinde geri okuma eşleşti. 1, 2, 5 ve 6 başarısız. 8–15 yalnız hazırlık deneyleridir. 7/11 bir rota başarı oranı değildir. Beş kapının dördü ölçüm bekliyor, fizik kapısı başarısız. [Güncel testler](../../reports/astra/tests_final.log), [eski regresyonlar](../../reports/astra/regression_final.log), [işçi kapanışı](../../reports/astra/cleanup_final.log) ve [makine kaydı](../../records/qualification.json) birlikte değerlendirilmelidir.

| Son doğrulama | Sonuç |
|---|---|
| Tarihsel regresyon kopyası | 351 geçti, 59 alt test geçti, 189 uyarı |
| V4 dal testleri | 81 geçti |
| 19. kaydın Python optimizasyonu açıkken tekrar denetimi | 581 → 582, komut geri okundu |
| Simülatör ve V4 işçileri | 0 CARLA, 0 V4 işçisi, 0 GPU hesaplama süreci |
| Modül ve sürüm kabulü | 0/68 tam altı aşama kanıtı, 0/5 kapı geçti |
