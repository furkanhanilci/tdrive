# Astra V1.1 · Geliştirme ve geri alma kaydı

27 Aralık 2026 · **Terfi reddedildi. Faz 3 açılmadı.** Bu kayıt, önceki oturumdan devralınan kilitli [deney planını](astra_opt_blueprint.md) izler. D, [outputs/v1_1_optimized](../outputs/v1_1_optimized/) dizinidir. Kod yolları aksi belirtilmedikçe tdrive köküne göredir.

## A · Yönetici karnesi

|Ölçüt|Original, tarihsel|Audited, eş protokol|Optimized, final|Geliştirme kanıtı ve karar|
|---|---:|---:|---:|---|
|v1.1 PDMS|87,68|—|—|4 klipte N8 90,354 → çiftli 90,875. Δ +0,521 [−1,286, +2,944], Holm 1,00. Açık|
|v2.1.2 ilk aşama|87,82|—|—|94,078 → 94,131. Δ +0,053 [0, +0,158], Holm 1,00. Açık|
|Kent DS / RC|69,63 / %74,84|—|—|Tek geliştirme rotası. Ortak 46 DS 52,42 yeniden ölçülmedi|
|Temas / freezing|8 / 11|—|—|553,13 m, 120 s, 0 temas. Freezing ve aktör dağılımı açık|
|Yanal tepe m/s²|16,27|—|—|Dört geliştirme kolunda en yüksek 7,349. Kaldı|
|Jerk P95 m/s³|83,13 bölüm ortalaması|—|—|W0 bölüm ortalaması 84,613, birleşik 94,076. Kaldı|
|CVaR90 / ilerleme|138,70 / %85,78|—|—|Ayrık doğrulamada 47,59 / %73,50 → 42,25 / %73,23. İlerleme geriledi|
|P3 P95|96,36 ms vekil|—|—|Sürekli işçili 10.000 çevrim açık|
|CARLA P95|46,15 ms sunucu|—|—|W0 40,147 → rota 35,077 ms, birleşik gözlemden uygulamaya. Kaldı|
|Yazılım|243 istenen asgari|287/293 ilk koşu|—|314/314 geçti. 59 alt test, 189 uyarı|

Boş hücreler ölçülmedi. Tarihsel satırlar kullanıcının ve önceki denetimin referanslarıdır. Audited tam test tabanı için kilitli verilere girilmedi. [Makine karnesi](../outputs/v1_1_optimized/tables/gate.csv) ve [36 eşli karşılaştırma](../outputs/v1_1_optimized/tables/paired_development.csv) ayrı tutulur. Geliştirme karşılaştırmalarında 20.000 eşli blok bootstrap, %95 yüzdelik aralık, %25 kırpılmış ortalama, bağlara yarım puan veren eşli PI ve tüm işaret kombinasyonlarıyla iki yönlü permütasyon uygulandı. Tek Holm ailesinde en küçük düzeltilmiş p 1,00. D/stats.py bağımsız uygulamadır. Üç tohumda kırpma sıfır gözlem çıkarır. NAVSIM blokları tohum ortalamalı dört doğrulama logu, diğerleri üç tohumdur. Tek CARLA rotasının tekrarları şehir örneklemi sayılamaz. Sonuçlar keşifseldir.

## B · Dalga defteri

### D0 · O6, O13, O14

* **D0.1 METHOD** · D/devdata.py:1–47. SHA-256 ile protokol, izin listesi ve dosya kontrolü. Boston 5 eğitim klibi, Pittsburgh 4 doğrulama klibi, Queenstown 10 kalibrasyon logu. Harita, oturum kökü ve araç kesişimi sıfır. Geliştirme yükleyicisi yalnız train ve validation kabul eder. Kalibrasyon ayrıca nuScenes trainval metadatasından çıkarılır. Donmuş 12 log yalnız engel listesinde. Python açma denetimi bir işletim sistemi erişim kilidi sağlamaz.
* **D0.2 SAFETY** · workers/taudrive_carla_server.py:486–495,609–615,1355–1369,1455–1506 ve experiments/carla_extended_campaign.py:353–467,600–620. İki kampanyada gözlem, yetki, yazım, gönderim ve uygulama dönüşü aynı ana makine monoton saatinde. Eski fikstürlerin simülasyon saati ayrı. M15 reddi ayrı acil fren, gecikmiş aktarım ayrı neden. Komutun dört basamağa yuvarlanması kaldırıldı. CARLA API dönüşü fiziksel aktüatör geri bildirimi değildir. M15 son saat okuması ve hassasiyet düzeltmesi son yazılım testinde doğrulandı. Daha önce alınan W0 canlı ölçümü bu iki son değişikliği içermiyor.
* **D0.3 INFRA** · experiments/carla_complete_c01_c24_and_c4.py:329–520 ve diğer kampanya. Çarpışma kaydı aktör kimliği, tip, kare ve darbe vektörü içerir. Gözlem ve sonuç kareleri, ham boyuna/yanal ivme, fark jerk ve fren nedeni JSON/CSV alanlarıdır. İlk kare jerki tanımsız. Yeni kampanya yolları D altında. Önceki JSON birleştirilmez. Başka eski koşuculara genel yazma izni verilmedi.
* **D0.4 GATE** · src/taudrive/trace/events.py:298 ve grounding/verify.py:35. Özet ve ebeveyn bağları tekrar hesaplanıyor. Bölüm sıfırından eski ölçüm yaşı artık küçülmüyor. Paket keşfi, CandidatePool ve iz erişimi uyumluluğu geri geldi. Önceki altı hatanın biri yerel TCP erişim engeliydi. D/logs/test_base → resume0 → suite_final. Bu altyapı değişiklikleri çalışma ağacında, sürüm mühürlenmedi.

### D1 · O8–O10, O12–O14

* **D1.1 OPT / ARCH-OPT** · D/solver/variants.py:24 ve run.py:18. 53 yapılandırma × 5 E8 senaryosu × 45 adım × 2 geçiş. Her derleme ayrı. RTI, IRK, MIRROR, CONVEXIFY, tam SQP, merit/funnel, sıcak başlatma, doyumlu lastik μ 0,48/0,60/0,72, ayrı iç ay maliyeti ve ufuk/ağırlık ızgarası denendi. C19 en iyi 8/45. Temel tepe 5,159 m/s². Bazı kollar C01 kabulünü 27’den 45’e taşıdı. C19 ve ortak konfor kapısı kapanmadı. Altı IRK senaryo çiftinde tanı açık ve kapalı geçmişler birebir uyuşmadı. KKT ve zaman aynı koşumdan alınmış gibi birleştirilmedi. Süreler eşzamanlı taramadan, üretim bütçesi kanıtı sınırlı. Lastik değişikliği tahmin modelinde, bitki E8. Tüm kollar izole kaldı. D/tables/solver.csv ve D/solver/*/measure.json.
* **D1.2 OPT** · D/route.py:14. Segment kutusundan alt sınırla eleme. 1.050 × 483 uzaklık sorgusu birebir eşit. İlk 50 dışarıda, P95 5,982 → 3,423 ms. Canlı bölüm P95 ortalamaları farkı −4,733 [−6,142, −2,741] ms, Holm 1,00. RC %48,797 → %48,070, bölüm jerk P95 84,61 → 106,48. İki tohumda RC geriledi. Üretime alınmadı.
* **D1.3 SAFETY / ARCH-OPT** · D/xai.py ve recheck.py. M13 yerel koordinat döndürüyor. Eski isteğe bağlı kol ikinci dönüşüm yapıyor, olağan kol farklı polilin üretiyor. Yeniden denetim kolu değiştirilmiş yolu M13’e tekrar verdi. Doğrudan kol serbest sürüşte kabul edilmiş referansı M14’e verdi. İlk çiftte dünya yeniden kurulmadığı için W0/rota nedensellik kanıtı sınırlı. İkinci çiftte ayrı simülatörler ve Town04 sp37 kullanıldı. M05 ve M11 devralınan ağırlıklardı. Araç ve rota sabit, 42/43/44 tohumları bağımsız trafik kampanyası değildir.

|Kol|Birleşik P95 ms|DS ort.|RC %|Tepe ay|Birleşik jerk P95|Şerit ihlali|Acil fren|
|---|---:|---:|---:|---:|---:|---:|---:|
|W0|40,147|48,797|48,797|6,092|94,076|0|2|
|Rota|35,077|48,070|48,070|6,744|110,820|0|1|
|Yeniden denetim|42,474|45,983|45,983|7,349|111,627|0|2|
|Doğrudan|39,518|46,460|47,407|6,601|104,535|4|0|

12 × 200 karede tüm M17 bölüm raporları yeşil. Yeniden denetim 42, kare 25 gönderim öncesi 49,940207 ms, uygulama dönüşü 50,004187 ms. M15 karar anı ile uygulama bitişini ayrı saydık. Doğrudan bağlantı iki bölümde toplam dört şerit ihlali getirdi. İki kol da reddedildi. Bir başlatma port çakışması ve zaman aşımı, üç yanlış harita başlangıcı kaydedildi. Yalnız doğrulanan Town04 koşuları dahil edildi. Kayıtlar D/logs/live*, D/tables/live.csv. Sıfır temas 0/km ve 0/saat gözlemidir. Olay kümelendirme için pozitif örnek yok.

* **D1.4 OPT** · D/compute.py. Aynı 567 doğrulama girdisi döngüsel kullanıldı. 50 ısınma ve 1.000 ölçüm, M05 CPU P95 2,721 ms, GPU 0 2,916 ms. GPU tensörleri önceden yerleştirildi. Örneklenen ayrılmış bellek 32 MiB. Bu sonuçlar M03, P3, 258 bölüm veya GFLOP başına Pareto kanıtı sağlamıyor.

### D2 · O1–O3, O6

* **D2.1 METHOD** · D/devdata.py:34, flow.py, diffusion.py. Dokuz sahnenin son dört geçmiş karesinde üç JPEG özeti farklı. Geçmiş saat farkı 500 ±5 ms filtresinden geçti. Qwen-Drive gerçek üç görüş, 16 nokta odometri, doğrudan RL ve SFT. ReCogDrive güncel üç görüşün birleştirilmiş görüntü yamalarını ve dört poz geçmişini kullandı. Başlık 347/347 tensör. Bu yeni giriş düzeni yayımlanmış tek ön kamera düzeniyle eşdeğer kabul edilmedi. GPU 1 bellek yetersizliği sonrası GPU 0’da yerel ağırlıklarla çalıştı. Tokenizer regex uyarısı D/logs/diff0 içinde. Her seed için DDIM 5/4/3/2 aynı başlangıç latentleri ile çalıştı. 162 paket, 972 aday, iki sürümde 1.944 puan. D/verify_run.py her puan dosyasını aday özeti ve kaynak karelerle eşledi.
* **D2.2 OPT** · Doğrulama Flow RL ayrımı 0,0529 m ve 1,00 mod. SFT 0,0439 m ve 1,00 mod. DDIM 5 → 2 başlık süresi ortalama 171,32 → 69,74 ms. v2 ilk aşama Oracle 78,83 → 75,00. Hız kazancı tek başına yeterli bulunmadı. GPU çıkarım süresi Flow RL ortalama 2.345 ms. Sürekli P3 yaş hedefinin sağlandığı söylenemez. C4 kapalı çevrim ve hız dengeli LoRA açık.
* **D2.3 METHOD** · D/map.py, select.py:21. Resmî önbellekteki sürülebilir poligonlar, dört köşe oranı, mevcut aktör kutularına mesafe, kinematik ve havuz uzlaşması. K=12 aynı Flow RL ve DDIM5 havuzu. Oturum dışı Boston eğitimi ve ayrı Pittsburgh doğrulaması. v2 eğitiminde tek oturum çıkarılınca kalan skorlarda tercih üretmeyen iki klip için 18 kayıt boş bırakıldı. D/logs/select. Hareketli kliplerde N8 → çiftli v1 87,138 → 87,833 ve v2 92,104 → 92,174. Durgun tek klipte 100 → 100, eski işaret değişimine kanıt yok. Ridge v2 hareketli 75,169. Liste kaybı v1 hareketli 86,684. Tam M05/M06/M11 özellikleri ve M13 ön maskesi eksik. Adaylar mühürlenmedi.

### D3 · O4–O7, O14

* **D3.1 METHOD** · D/semantic.py:15. Gerçek AutoE2E başlığı. 645 eğitim ve 567 doğrulama penceresi, 60 epoch, en düşük doğrulama NLL. 15 eğitim, 5 ufuk. 4 s F1 düz CE 0,3220, kosinüs 0,3129, ters karekök 0,3385, focal 0,3207, son ufuk ağırlığı 0,3005. Ters karekök yanlış ufuk ortalaması 0,3503. Focal NLL 1,2674 → 1,1894, F1 geriledi. Hiçbiri geçmedi. Seri çalışmanın dört tamamlanmış kolu korundu, yarım kol yeniden başlatılıp kalanlar ayrı süreçlerde tamamlandı.
* **D3.2 METHOD** · D/nusc.py ve calibrate.py:10. Queenstown 115 sahne, 4.629 örnek, 574 pencere, 10 log. Geçmiş hızlar geri farkla türetildi. Navigasyon komutu bulunmadığı için sıfır kodu kullanıldı. On logu sırayla dışarıda bırakarak ham, Platt, sıcaklık ve izotonik arasından doğruluk NLL ile seçim. Pittsburgh 4 s ECE 0,1046 → 0,3094, Brier 0,2319 → 0,3321. Alan değişimi riski, geri alındı. Sınıf güveni temas olasılığına çevrilmedi. İki saniyelik doğrulanmış temas için yeterli pozitif gözlem yok.
* **D3.3 METHOD** · D/rl.py:28–90. 318 eğitim ve 280 doğrulama bölümü. Doğru maliyet gecikmesi, sıfırlanan GRU ve 1/4/8 adım kesik BPTT. 48 referans, 96/192 tarama, 28 güncelleme ve üç PPO geçişi. 21 eğitim. 96/8 ortalama CVaR90 42,251, ilerleme %73,232. Referans 47,589 ve %73,500. Çarpan 28 yerine ortalama 26,33 güncellemede tavanda. E6 kayıtlı aktörlere dayalı vekil maliyet kullanıyor. Etkileşimli dinamik ortam doğrulanmadı. Optimizasyon ayarları birlikte değişti, kazancı tek parametreye bağlamıyoruz. Kademe 2 için kanıt yetersiz.
* **D3.4 METHOD** · D/mining.py:21. Eğitimde stride 1 ve doğrulamada 6. Aynı 400 başlangıç, 800/1200/2000 bütçe, 10 epoch ve üç tohum. Hata yöntemi etiketli sekiz komşunun hatalarını kullanıyor. Anlaşmazlık üç modelin varyansına dayanıyor. 2.000 örnekte uniform / hata / anlaşmazlık F1 0,3327 / 0,3258 / 0,2982 ve NLL 1,8205 / 1,7253 / 1,7095. Ortak kazanç yok. Bu yöntemler M21 üretim döngüsüne bağlanmadı.

### D4 · O4, O11

**D4.1 SAFETY** · D/recovery.py:13,33 ve recovery_probe.py. 20 dizide 260 karar. Boş gözlem kaybında 20 SUPPORTED → 20 UNKNOWN/HOLD. Kırmızı, bayat ve yeni tehlikede çıkış yok. Açıklık pozitif kontrolünde sekizinci gözlemde 20 çıkış. Açıklık bilgisi deneyde açıkça sağlandı. Karar gölge modunda kaldı. Gerçek algı kaçırmasının ayırt edildiği veya freezing azaldığı gösterilmedi. Hız tavanı birim testinde. Gerçek kavşak poligonu ve kaçınma açık.

## C · D5, O15 ve O16

D/xai.py:50. Üç başlangıç hızı, iki mimari, her birinde doğal seçim, ilgisiz alan, altı zorlanmış M11 indeksi ve yakın tehlike. Toplam 54 müdahale kaydı. Aynı anda hem aktör hem hız değiştirilmedi. Laboratuvar zaman sınırı 500 ms, gerçek gecikme için kullanılamaz. Kabul edilen 24 eski M14 girişinin örnek dizileri M13 kaydıyla birebir eşleşmedi. Doğrudan bağlantıda 24/24 eşleşti. Tehlike başına M13 reddi, M22 yetkisiz, M15 ret, ayrı 0,5 fren. İndeks müdahalesi öğrenilmiş sürekli artığı sabit tutar. Gerçek araç üzerindeki nedensellik açık. [Ham müdahaleler](../outputs/v1_1_optimized/tables/xai.csv).

İki bağımsız kazanan içeren çatışma çifti oluşmadı. 2×2 etkileşim hesaplanmadı. Kontrol, hareket, istatistik ve süre kapıları açık olduğundan nihai ağırlık, topoloji ve test erişim mührü verilmedi. Kalan önemli işler gerçek P0–P3 işçileri, kamera köprüsü, dinamik RL, doğrulanmış temas adaptörü, geometrik sınırlar ve tüm bileşenlerin ortak kapalı çevrim doğrulamasıdır.

## D · Doğrulama, bütünlük ve yapıtlar

D/plan/run.sh Python ortamını ayarlar. Aşağıdaki yollar tdrive kökünden ve mevcut çalışma kayıtlarına göredir. GPU koşuları yerel model ortamları kullanır. Canlı betikler tarihsel deney reçeteleridir. Portlar ve çıktı isimleri yeniden kullanılmadan önce izole edilmelidir. İlk v2 puanlama süreci eşzamanlı oluşturulmuş bir dosyanın üzerine yazmayı reddetti. D/score.py geçici dosya ve özet doğrulamasıyla eksikleri tamamladı.

|Kart|Çalıştırılan betik veya denetim|Ham kanıt, D altında|
|---|---|---|
|D0|sha256sum -c plan/blueprint.sha256 ve plan/sources.sha256, D/diff.sh|logs/original_check, logs/diff.stat|
|D1|plan/run.sh solver/screen.py ve solver/report.py|logs/screen, logs/solver_*, solver/*/measure.json|
|D1|route_probe.py, servers.py, live.sh, recheck.py, live3.sh ve live4.sh|logs/route, logs/live*, logs/dev_*|
|D1|compute.py|logs/compute, tables/compute.csv|
|D2|gpu.sh qwen_drive flow ve gpu.sh recogdrive diffusion|logs/flow0, logs/diff0, pool/*.json|
|D2|parallel.sh, rescore.sh, map.sh, select.py navsim_v1.1 navsim_v2.1.2|scores/*/*.json, logs/navsim*, logs/map, logs/select|
|D3|semantic.py, resume_m05.sh, nusc.py, calibrate.py, rl.py, mining.py|logs/m05*, logs/nusc, logs/calibration_done, logs/rl, logs/mining, logs/*.npz|
|D4–5|recovery_probe.py, xai.py, stats.py, fig.py, verify_run.py|logs/recovery, logs/xai, logs/stats, logs/verify_run|
|Yazılım|bash outputs/v1_1_optimized/plan/run.sh outputs/v1_1_optimized/plan/suite.py|logs/suite_final|

Altı sütuna ait kaynaklar korundu. M03 ve M07/M08 ayrı GPU aday deneyinde, M05/M06 ve M11/M12 sunucuda, M13 ve M14 denetim ve çözücü koşularında kullanıldı. M15/M22 ve M17 kayıtları var. M16 sürekli P3, M18 gerçek müdahale tüketimi ve M21 üretim bağlantısı ortak koşuda kanıtlanmadı. Başarısız çözücüler, seçiciler ve eğitim ağırlıkları D altında kaldı. Son aşama için eski ağırlıkların otomatik yüklenmesi kabul edilmedi.

[SHA-256 yapıt listesi](../outputs/v1_1_optimized/artifacts.sha256) · [Karneler ve ham tablolar](../outputs/v1_1_optimized/tables/) · [300 DPI geliştirme görselleri](../outputs/v1_1_optimized/figures/). Dört grafik ve 72 deney checkpointi var. Eksik final ölçümlerine ait grafik ve kritik kare film şeritleri üretilmedi.

### Son yazılım ve tam kaynak farkı

```text
====== 314 passed, 189 warnings, 59 subtests passed in 108.50s (0:01:48) =======
=== src ===
 /dev/null => src/taudrive/baselines/__init__.py                           |  1 +
 /dev/null => src/taudrive/control/__init__.py                             |  1 +
 /dev/null => src/taudrive/data/__init__.py                                |  1 +
 /dev/null => src/taudrive/evaluation/__init__.py                          |  1 +
 /dev/null => src/taudrive/explain/__init__.py                             |  1 +
 /dev/null => src/taudrive/grounding/__init__.py                           |  1 +
 {backups/v1_1_audited_snapshot/src => src}/taudrive/grounding/verify.py   |  8 ++++++--
 /dev/null => src/taudrive/io/__init__.py                                  |  1 +
 /dev/null => src/taudrive/perception/__init__.py                          |  1 +
 /dev/null => src/taudrive/planners/__init__.py                            |  1 +
 /dev/null => src/taudrive/planning/__init__.py                            |  1 +
 {backups/v1_1_audited_snapshot/src => src}/taudrive/planning/canonical.py |  3 +++
 /dev/null => src/taudrive/policy/__init__.py                              |  1 +
 /dev/null => src/taudrive/runtime/__init__.py                             |  1 +
 {backups/v1_1_audited_snapshot/src => src}/taudrive/runtime/pipeline.py   |  1 +
 /dev/null => src/taudrive/semantics/__init__.py                           |  1 +
 /dev/null => src/taudrive/trace/__init__.py                               |  1 +
 {backups/v1_1_audited_snapshot/src => src}/taudrive/trace/events.py       | 11 ++++++++++-
 /dev/null => src/taudrive/vehicle/__init__.py                             |  1 +
 19 files changed, 35 insertions(+), 3 deletions(-)
=== workers ===
 {backups/v1_1_audited_snapshot/workers => workers}/taudrive_carla_server.py | 43 ++++++++++++++++++++++++++++++++-----------
 1 file changed, 32 insertions(+), 11 deletions(-)
=== experiments ===
 {backups/v1_1_audited_snapshot/experiments => experiments}/carla_complete_c01_c24_and_c4.py | 30 ++++++++++++++++++++----------
 {backups/v1_1_audited_snapshot/experiments => experiments}/carla_extended_campaign.py       | 58 ++++++++++++++++++++++++++++++++++++++++++----------------
 2 files changed, 62 insertions(+), 26 deletions(-)
=== configs ===
=== tests ===
 /dev/null => tests/opt_astra/test_bridge.py   | 46 ++++++++++++++++++++++++++++++++++++++++++++++
 /dev/null => tests/opt_astra/test_recovery.py | 22 ++++++++++++++++++++++
 2 files changed, 68 insertions(+)
24 files 197 insertions 40 deletions
```
