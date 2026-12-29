# τDRIVE V4 · Koruma ve yetki envanteri

29 Aralık 2026 · Mimari onay dosyası · CARLA araştırma ortamı

[Karar dosyasına dön](README.md) · [Ölçüm ve deney protokolü](PROTOKOL.md) · [Dayanak dosyalarının özetleri](dayanak.csv)

## Okuma anahtarı

İlk iki sütun yerel kanıtı ve sınırını, son sütun önerilen V4 sorumluluğunu gösterir. Bir model dosyasının varlığı, canlı yetki için yeterli kanıt sayılmadı. V1 kartları ve sonraki entegrasyon matrisi 39 işlev tanımlıyor. M24–M38 öneri olarak girilmiş. Bunların bir bölümü sonradan başka dosyaların içine uygulanmış. Kapsam erişilebilir kaynaklar ve saklanmış kayıtlarla sınırlı.

Yerel kaynak adresleri tez köküne göredir. V1 kartları [modül dizininde](../../../../../TAUDRIVE_Entegrasyon/04_Moduller/README.md), V2 rolleri [entegrasyon matrisinde](../../../../../tdrive/outputs/v1_1_optimized/reuse/integration_matrix.csv) ve [V2 tasarımında](../../../../../TAUDRIVE_V2.md). Aşağıdaki kısa yolların kökleri T = tdrive/src/taudrive, W = tdrive/workers, S = tdrive/scripts/v2, U = urban_v2, P = thesis_v3. Eski kod dağıtımındaki adlar korunuyor.

## V1 ve V1.1

| Kimlik | Bulunan çalışma ve sınırı | V4 kararı ve doğrulama |
|---|---|---|
| M00 | T/io/observations.py, P/scripts/sensors.py. Altı RGB ve ön radar, ayrı hakem görüntüsü | Kamera kimliği, kare, kaynak özeti, sensör sağlık, zaman ve split kaydı. Eksik akış kesinti |
| M01 | T/io/scene.py, T/contracts. CARLA sağ pozitif, bazı planlayıcılar sol pozitif | İç ve dış kalibrasyon, distorsiyon, poz ve yaw dönüşümü, kırpma sonrası K matrisi, ileri ve geri dönüş testi |
| M02 | T/perception/export.py, W/bev.py. UniAD/Bench2DriveZoo bağdaştırıcısı ve kanıt dışa aktarımı | Bağımsız nesne, maske, yol, ışık ve doluluk kanıtları. Ortak görsel omurgayı bağımsız oy diye sayma |
| M03 | T/semantics/teacher.py, W/teacher.py, P/scripts/brain.py. Son pilotta iki soru aynı InternVL ailesinden | Asenkron niyet, park veya kuyruk, yaya, kesme, kendi ışığı. Gemma 4 ve Qwen ile eşli doğruluk sınavı |
| M04 | T/semantics/claims.py. Pilot altı etiket döndürüyor | İddiaya nesne kimliği, bölge, kaynak, ufuk, belirsizlik, geçerlilik ve karşı kanıt ekle |
| M05 | T/semantics/compact.py, U/policy.py. AutoE2E beş ufuklu ağırlık 9.783.973 bayt | Kısa ufuk tehlike dağılımı ve zaman tutarlılığı. VLM çağrılarının arasında taze görsel kanıtla güncelle |
| M06 | T/grounding/verify.py, P/src/planner.py. İkincisinde sınırlı uyum testi | İddia ve kanıt eşleştirme, çelişki, desteksiz, bayat, doğrulanmış ve belirsiz durumlar. Kör alanı OPEN ile silme |
| M07 | T/planners/flow.py, W/qwen_drive_carla_worker.py, S/flow.py. Gerçek ağırlık ve ayrı kinematik adaptör var | Qwen-Drive Flow doğrudan örnekler. Üretim izine ağırlık özeti, sahne özeti, seed, örnekleme adımı ve gerçek model çağrısı bağla |
| M08 | T/planners/diffusion.py, S/diffusion.py, P/src/frozen.py ve P/scripts/brain.py | ReCogDrive DiT ve görsel bağlam. Tüm doğal pozları sakla. DDIM 2 ve 5 yol geçerliliği, çeşitlilik ve maliyetle karşılaştırılır |
| M09 | T/planning/canonical.py. V1 belgeleri iki doğal üretici üzerine kurulu | Flow, DiT ve bağımsız geometri için ortak zaman, koordinat, destek maskesi, kaynak ve ham aday arşivi |
| M10 | T/planning/features.py ve S/gtrs.py | Gerçekleşebilirlik, izlenebilirlik, risk dağılımı, uzman skorları. Eğitimde görülen özellik anlamı birim testine bağlanır |
| M11 | T/policy/selector.py ve ppo_cvar.py. 824.879 baytlık NAVSIM ağırlığı, GRU, kategorik seçim, ödül ve kuyruk değeri | Tüm uygun yörüngeleri ve önceki uygulama geri bildirimini gören tek nominal seçici. Seçimden sonra kural puanı ile yeniden sıralama yok |
| M12 | T/policy/residual.py. Koşullu sekiz boyutlu sınırlı artık. U/policy.py yalnız ilk bileşeni kullanıyor | Koşullu artığı seçili zamanlı yörüngeye uygula. Düzeltme geçmezse aynı ham adayı yeniden doğrula |
| M13 | T/control/supervisor.py. P/src/decision.py içinde kısa ufuk taraması | Araç ayak izi, engel ve duruş, sürüş alanı, frenlenebilirlik, QP ve kontrol sonrası ortak ileri simülasyon |
| M14 | T/control/nmpc.py, T/v2/control.py, U/dynamic.py. acados ve CasADi kodu mevcut | Yanal A, boyuna B, ortak C. İki kol aynı seçilmiş referans sürümünü kullanır. NMPC, LQR ve takip kıyasları korunur |
| M15 | T/vehicle/writer.py. Pilot geri dönüş kipinde istemciye komut teslim ediyor | Tek yetkili çıkış süreci, tek kullanım ve aktüatör teslim alındısı. Socket erişimi ile yazma yetkisi ayrılır |
| M16 | T/runtime/scheduler.py. generation, max_age, stale_generation ve ayrı saatler var | Aynı semantiği tüm IPC sınırlarına gen_id, ttl_ms, epoch ve STALE_DROP ile taşı. VLM arka planda |
| M17 | T/trace/events.py, P/records. Model ve kontrol izi | Adaydan uygulanmış pedala eksiksiz neden zinciri, kaynak ve karar kimliği, kuyruk kaybı, olay ve başarısızlık |
| M18 | T/explain/replay.py, U/replay.py, P/scripts/causal.py | Aynı ön durum ve rastgelelik ile tek karar müdahalesi, ayrı tam kapalı çevrim ablasyonları |
| M19 | T/evaluation/metrics.py, U/metrics.py, P/scripts/score.py | Açık ve kapalı çevrim, olay geçerliliği, uç risk, gecikme, konfor, güven aralığı ve dağılım |
| M20 | T/baselines/registry.py, U/v1copy, P/src/legacy.py | Yalıtılmış V1.1, klasik ve çekirdek referansları. Rakiplere hakem verisi veya farklı süre verilmez |
| M21 | T/data/iteration.py, tdrive/experiments/e14_real_data_iteration.py | Hata madenciliği, karar ve aday damıtma, alan aktarımı. Test kayıtlarını öğretmen verisine katma |
| M22 | T/runtime/guardian.py, P/src/guardian.py | Çevrim, referans, sayaç, süre, sahiplik ve komut için tek seferlik yetki. Hazır QP çıktısına otomatik onay verilmez |
| M23 | T/perception/propagate.py, U/vision_fix.py, P/src/vision.py | Ego hareketi telafisi, Doppler ve MOT zaman güncellemesi, radarın son kayıt olduğu sıra testi, belirsizlik büyümesi |

## V2 genişlemesi

| Kimlik | Yerel dayanak | V4 rolü |
|---|---|---|
| M24 | V2 §6–8, T/v2/control.py davranış fonksiyonu | Süreli davranış seçeneği ve sonlandırma. Öğrenilmiş üst yönetici için ayrı eğitim ve aktarım kanıtı gerekir |
| M25 | V2 §10, T/control/supervisor.py | Koordinat, zaman ve fizik için kesin geçersizleri ön ele. Belirsiz olanı M11'e risk özelliğiyle gönder |
| M26 | V2 §11, S/gtrs.py, GTRS-Aug yerel skoru. WoTE çalışması öneri | Adaya koşullu dünya modeli ve bağımsız öğretmen puanları. GTRS skoru tek başına dünya modeli sayılmaz |
| M27 | T/v2/jerk_filter.py, distance.py, tactical.py, CommonRoad ve openpilot uyarlamaları | M11 zamanlamasına en yakın uygulanabilir ilerleme profili. Yeni davranış veya kestirme yol seçmez |
| M28 | U/dynamic.py, P/src/actuator.py | Hız, vites, eğim ve işarete bağlı ters pedal ve direksiyon, tek işaretli komut, süzülme, PI ve anti-windup |
| M29 | S/identify.py, vehicle_eval.py, T/v2/observer.py, P/scripts/calibrate.py | Lastik ve aks modeli, tutunma, aktarım gecikmesi, uyarım yeterliği ve yeniden ölçüm. İzleme hatasıyla adaptasyon doğrulanır |
| M30 | V2 §11. FIERY adayı ve M23 hareket öncülü | Çoklu aktör geleceği, yaya çıkışı, kesme, bekleme ve kalkış. Ego koşullu tahmin ayrıca sınanır |
| M31 | U/bridge.py ve P/src/mapfree.py | Görülen boş, dolu ve görünmeyen alan ayrı. Işınların görüş sınırından kontingensi dalı çıkar |
| M32 | P/scripts/photometry.py ve sıcaklık tablosu | Semantik doğruluk ve fiziksel risk için ayrı kalibrasyon, NLL, Brier, ECE ve kapsama |
| M33 | V2 §11, kamera ve iz tutarlılık denetimleri | Dağılım kayması, sensör arızası ve uzmanlar arası çelişkiyi ayır. Yeni değerlendirmeyi tetikle |
| M34 | V2 §8, önceki recovery ve resume deneyleri | Bekleme nedeni, durmuş araç ile serbest koridor ayrımı, yeni gözlem ve yeniden planlama. Zaman doldu diye ilerleme yetkisi yok |
| M35 | V2 §22, S/route_experts.py, S/expert_replay.py | Uzmanların bağlama göre güvenilirliğini M10'a taşı. Alternatif uzman ve öğretmenleri aynı adaylar üzerinde ölç |
| M36 | V2 §22, U/suite.py, P/scripts/stimulus.py | Senaryo üretimi, gerçek uyaran ve olay zamanları, piksel ve koridor geçerliliği |
| M37 | V2 §24 ve §29, tarihsel parametre taramaları | Güvenlik koşullarının altında konfor, ilerleme ve hesap yükü için Pareto analizi. Görülmemiş haritada ayar yok |
| M38 | U/tests, U/archive_tests, P/tests | Sürüm regresyonu, kesintiler, karşı olgu, deterministik tekrar, veri bütünlüğü ve dondurma kapıları |

## Numaraların dışında kalan ve korunacak çalışmalar

* **Algı.** Üç ölçekli SSDLite320, CUDA Graphs deneyi, RT-DETR R18, Depth Anything V2 Metric Outdoor Small, stereo tezgâhı, tek iz filtresi, dünya koordinatında çoklu iz, radar eşleştirme düzeltmesi, IPM şerit, seyrek yönlendirme, RGB renk oylaması, yükseklik filtreli radar BEV ve açısal gölge. SSDLite ve RT-DETR için ortak koşulda uzak ve yakın nesne katkısı ayrı sınanır. SSDLite'ı sessiz yedek yapmak veya iki çıktıyı çift engel saymak kabul edilmez.
* **Doğrulanması gereken algı.** S/stereo_probe.py iki paralel kamera ile deney kuruyor. W/bev.py bir adaptör. P/scripts/rig.py içindeki ön ve yan kameralar aynı optik eksende değil. Erişilen sürüş kodunda tamamlanmış SAM segmentasyonu, kalıcı maske–iz kimliği, kalibre çift kamera BEV ve eyleme koşullu öğrenilmiş dünya modelini doğrulayamadım. Bunlar V4 kapsamına zorunlu entegrasyon olarak yazıldı. Simülatör instance görüntüsü bunların yerine kullanılamaz.
* **Kontrol.** TUM-CONTROL esinli dinamik bisiklet, kinematik ve Garage karşılaştırmaları, lastik doygunluğu, ortak yanal-boyuna elips, önizleme, durum gözlemcisi, ters pedal, adaptif hata giderme, bağımsız fren isteği, komut yönlendiricisi, tek yetki ve tek yazıcı. Son üç işlevin bir arada dış yazıma kapalı olduğu ayrıca sınanacak.
* **Çalıştırma.** NAVSIM v1.1 ve v2.1.2 değerlendirmeleri, Bench2Drive adaptörleri, kayıtlı Qwen ve ReCogDrive havuzları, GTRS öğretmeni, 3 ve 6 kamera ölçümleri, GPU işçileri, CPU kontrolü, yerel soketler, derlenmiş CasADi direksiyon modeli, Cython yolları, izleme, kesinti ve tekrar günlükleri, Excel ve HTML doğrulaması korunur. Derlenmiş ve kaynak yolların sayısal eşitliği sürüm bazında yeniden sınanır.
* **Koruma sınırı.** Eski yapay hız ve pedal kısıtları, ilk vitesi zorlayan istemci, ayrıcalıklı şerit ve ışık girdileri, sabit bekleme ve başarısızlığı örten süre uzatımı yalnız geçmiş arıza kanıtı olarak saklanır. Tam profilde çalıştırılmaz. Deneyde bir modülün bilinçli kapatılması yalnız önceden isimlendirilmiş ablasyon kolunda mümkündür.

[Önceki araştırma dizini](../../prior_research/INDEX.md) · [Önceki denetimler](../../../../reports/audit/prior_audits/INDEX.md) · [Kaynak, tarih ve özet kayıtları](../../../../manifests/prior.csv)

