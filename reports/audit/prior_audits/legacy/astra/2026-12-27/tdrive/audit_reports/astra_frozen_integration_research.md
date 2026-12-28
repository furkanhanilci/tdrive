# τDRIVE | Hazır bileşenlerle mimari güncelleme

**Karar** · İlk yatırım, hazır modellerden gelen veriyi canlı karar zincirinin sonuna kadar izlenebilir kılmak. Yeni öğrenilmiş bileşen için ilk seçim NAVSIM’de GTRS-Aug. CARLA’da ilk seçim araç kalibrasyonu ve hız profili. Dünya modeli ve RL uzmanı ayrı deney kollarında kalır. Bu çalışma kaynak ve arayüz incelemesidir. Yeni model çalıştırılmadı, performans kazanımı ölçülmedi.

## 1. Entegrasyon belgesinin getirdiği sınır

[Kaynak sürümleri](../../TAUDRIVE_Entegrasyon/03_Plan/02_Kaynaklar.md), [entegrasyon](../../TAUDRIVE_Entegrasyon/03_Plan/03_Entegrasyon.md), [öğrenme](../../TAUDRIVE_Entegrasyon/03_Plan/04_Ogrenme.md) ve [M00–M23 kartları](../../TAUDRIVE_Entegrasyon/04_Moduller/README.md) birlikte okunmalı. M03 ve M07 aynı aileden yararlanıyor. M08 ayrı bir uzman kullanıyor. M05 başlığını ve M11 kaybını dışarıdan almak, gerekli görev ağırlıklarının da hazır olduğu anlamına gelmiyor. İlk turda büyük modeller dondurulur. Mevcut küçük başlıklar sabit referans olarak korunur. Gerekirse yalnızca arayüze özgü kalibrasyon ve küçük başlıklar temiz geliştirme verisiyle eğitilir. LoRA, yeni dünya modeli eğitimi ve RL algoritmasını değiştirme ilk tur dışında.

[39 satırlık matris](../outputs/v1_1_optimized/reuse/integration_matrix.csv) ilk 24 kartın hazır parçalarını, yerel görevlerini ve bağlantılarını içerir. M24–M38 önceki önerilerin izleme numaralarıdır. Bu işlerin çoğu mevcut modüllere eklenebilir. İlk 24 boyut belgeden, son 15 entegrasyon maliyeti nitel tahmindir.

|Yerel inceleme|Sonuç|Sınır|
|---|---|---|
|[Kaynak kilidi](../outputs/v1_1_optimized/reuse/pins.csv)|19/19 HEAD eşleşti. ReCogDrive'daki altı izlenen değişiklik .pyc.|İzlenmeyen dosyalar karşılaştırılmadı. Ortam uyumluluğu ayrı test.|
|[Ağırlık doğrulaması](../outputs/v1_1_optimized/reuse/verified.csv)|25/25 yerel SHA-256, tam sürümdeki Hugging Face LFS bilgisiyle aynı. Qwen 4, ReCogDrive 3, AutoE2E 2, Zoo 9, ışık sınıflandırıcı 7.|Dosya sayısı model sayısı değildir. Yükleme ve çıkarım ayrıca kanıtlanmalı.|
|[Yerel envanter](../outputs/v1_1_optimized/reuse/weights.csv)|25/25 boyut eşleşti. Bu tablonun son alanı yalnız yerel SHA256SUMS kontrolüdür.|Dış doğrulama için verified.csv esas alınır.|

Tekrar üretim için tdrive dizininde aşağıdaki komutlar çalışır. verify.py aynı klasörde saklanan altı sürüm yanıtını okur. Kaynak adres kalıbı `https://huggingface.co/api/models/{repo}/revision/{revision}?blobs=true`.

```bash
python3 outputs/v1_1_optimized/reuse/check.py
python3 outputs/v1_1_optimized/reuse/verify.py
python3 outputs/v1_1_optimized/reuse/matrix.py
```

## 2. Önce hazır parçaların canlı karşılığını doğrula

|Hat|Yerel bulgu|Küçük bağlantı işi ve kabul şartı|
|---|---|---|
|M03 → M04 → M06|[CARLA sunucusu 880–900](../workers/taudrive_carla_server.py#L880) yolu açık, geçit açık ve ışık yeşil taslaklarını sabit kuruyor.|Ham öğretmen yanıtı, kare kimliği, zaman ve ayrıştırma durumu taşı. Doğrudan planlama gerekçe üretmezse eksik olarak işaretle. Kırmızı, boş algı ve eski karede yanlış destek sıfır olmalı.|
|M07 + M08 → M09|[Sunucu 104–174](../workers/taudrive_carla_server.py#L104) Flow ilk adayında dış yörünge alabiliyor. Diğer profiller rota üzerinde üretiliyor. Diffusion kodlayıcısı görüntüyü okumuyor. [Koşucu 468–473](../experiments/carla_complete_c01_c24_and_c4.py#L468) dış girişi C4'e veriyor. C8 varsayılanı 3+3.|İki ayrı sürekli işçiden aday, poz saati, model özeti, kamera özeti ve tohum taşı. Geometri adaylarını ayrı kontrol kolunda etiketle. C8 3+3 ile NAVSIM 6+6 metriklerini ayır.|
|M13 → M14|[Denetçi](../src/taudrive/control/supervisor.py#L326) ve [sunucu 1322–1351](../workers/taudrive_carla_server.py#L1322) arasında ego dönüşümünün tekrarı veya rotadan yeniden üretim riski var.|Koordinat sistemini tipte taşı. M14'e giden örneklerin M13 onaylı önekle zaman ve geometri eşitliğini denetle. Hız tekrar zamanlanırsa M13 tekrarlanır.|
|M14 → M15|[Sunucu 1408–1426](../workers/taudrive_carla_server.py#L1408) gazda 0,22 ofset, ivmede %55 NMPC ve %45 hız geri beslemesi uyguluyor.|İstenen ivme, karışım, pedal ve gerçekleşen ivmeyi aynı karede kaydet. Karışım ve kalibrasyonu ayrı faktörler olarak sınamadan jerk için neden ilan etme.|

[Önceki deney kaydı](astra_optimization_execution_report.md) ve [ham XAI](../outputs/v1_1_optimized/tables/xai.csv) doğrudan bağlantının laboratuvarda 24/24 giriş eşleşmesi verdiğini gösteriyor. [Canlı koşularda](../outputs/v1_1_optimized/tables/live.csv) dört şerit ihlali görüldü. Bu kol geri alınmış durumda kalmalı. Tek başına bağlantı düzeltmesi terfi sağlamıyor.

[Qwen-Drive](https://github.com/QwenLM/Qwen-Drive-1.0) için aynı sahnede doğrudan ve gerekçeli kipleri ayrı ölç. [Model kartındaki](https://huggingface.co/Qwen/Qwen-Drive-1.0-4B) görev ayrımını koru. [ReCogDrive](https://github.com/xiaomi-research/recogdrive) için [VLM](https://huggingface.co/owl10/ReCogDrive-VLM-2B) ve [RL planlayıcı](https://huggingface.co/owl10/ReCogDrive-2B-RL) eşleşmesini kaydet. [Özgün okuyucu](../vendor/recogdrive/navsim/agents/recogdrive/recogdrive_features.py#L98) tek ön kamera kullanıyor. Üç gerçek görüşü birleştiren yerel yol için farklı önbellek ve deney kimliği gerekir.

[Geliştirme profilleri](../outputs/v1_1_optimized/tables/profiles.csv) üzerinde Qwen RL altı aday ortalama 2.345 ms, bilgi yaşı hedefi 500 ms. DDIM 5 → 2 yalnız başlıkta 171,32 → 69,74 ms kazandırdı, v2 ilk aşama Oracle 78,83 → 75,00 geriledi. Paralel işçi, tek isteğin yaşını kendiliğinden düşürmez. Tam görüntüden sonuç dönüşüne kadar ölç. Bayat çıktı kontrol yetkisi alamaz. İki üreticinin taze katkısı kanıtlanana kadar tam canlı sistem iddiası askıda kalır.

## 3. En güçlü yeni bağlantı adayı · GTRS-Aug

[NVIDIA GTRS](https://github.com/NVlabs/GTRS) için [ağırlık deposunda](https://huggingface.co/Zzxxxxxxxx/gtrs/tree/main) gtrs_aug_vov.ckpt ve gtrs_dense_vov.ckpt listeleniyor. [Resmî çıkarım](https://github.com/NVlabs/GTRS/blob/master/docs/gtrs_inference.md) Navhard üzerinde üreteç ve puanlayıcıyı ayırıyor. Bu ayrım mevcut M07 ve M08'i koruyarak M10'u güçlendirme olanağı veriyor.

1. [Puanlama kodu 263–308](https://github.com/NVlabs/GTRS/blob/92a740def80610e4096962d25cc837b21e72ef78/navsim/agents/gtrs_aug/hydra_model.py#L263-L308) sahne anahtarına bağlı `interpolated_proposal` alanını B × N × 40 × 3 biçiminde alıyor. N girişten okunuyor. [Yapılandırmada](https://github.com/NVlabs/GTRS/blob/92a740def80610e4096962d25cc837b21e72ef78/navsim/planning/script/config/common/agent/gtrs_aug_vov.yaml) 8.192 sözlük adayı bulunuyor. Yerel K=12 deneyi harici öneri yoluna uyarlanabilir. Bu henüz çalıştırılmış bir uyumluluk testi değil.
2. M09 adaylarını aynı ego anında 4 s boyunca 0,1 s aralıklarla x, y, yaw olarak örnekle. Açı sarması, eksen, ilk örnek, birim ve kaynak kimliği için sentetik doğru, dönüş ve duruş kontrolleri ekle. M08'in sekiz noktasını sıklaştırmak yeni gözlem sağlamaz. Puanlayıcıya verilen kopya denetçinin asıl yolunu değiştiremez.
3. [Ajan](https://github.com/NVlabs/GTRS/blob/92a740def80610e4096962d25cc837b21e72ef78/navsim/agents/gtrs_aug/gtrs_aug_agent.py#L111-L122) sekiz kamerayı talep ediyor. [Özellik kodu](https://github.com/NVlabs/GTRS/blob/92a740def80610e4096962d25cc837b21e72ef78/navsim/agents/gtrs_aug/hydra_features_aug.py#L152-L182) üçlü birleştirme öncesinde L1 ve R1'i de okuyor. Önce tam okuyucuda referans oluştur. Üç kamera adaptörünün aynı görüntü tensörünü ve aynı aday sırasını verdiğini göster. Eksik görüntüleri kopyalama.
4. Sözlük ve dış adayları birlikte işleyen referans geçişini koru. Yerel köprü yalnız son K satırdaki başlıkları ilk sıralama aşamasında alır. Genel argmax ve sonraki iyileştirilmiş yörünge aracın girdisi olamaz. Işık uyumu, TTC, ilerleme, şerit ve sürülebilirlik skorlarını M10'a taşı. Skorları kalibre 2 s temas olasılığı sayma. M13 ön maskesi → M11 → M12 → tekrar M13 → M14 → M22 → M15. Tüm adaylar elenirse bağımsız fren yolu korunur.
5. Aynı K havuzu ve aynı tohumlarla mevcut puanlama, çiftli yerel seçici, dondurulmuş GTRS sıralaması ve GTRS özellikli M11'i karşılaştır. Sözlük adayı seçimi sıfır olmalı. Test skor önbelleği ve geleceğe ait PDM etiketleri çıkarıma girmemeli. Ağırlığın ön eğitim verisiyle örtüşme belirsizse dış doğrulama iddiasını sınırla.

[Önceki seçim ölçümü](../outputs/v1_1_optimized/tables/select.csv) hareketli kliplerde çiftli seçicinin v1 farkını +0,695, v2 farkını +0,070 puan gösteriyor. Durgun tek klipte iki yöntem de 100 aldı. Yeni dur-kalk klipleri olmadan eski durgunluk kaybının kapandığı söylenemez. Her hız diliminde en iyi mevcut aday ile seçilen arasındaki farkı izle. İyi aday yoksa sıradaki yatırım üretici, iyi aday seçilemiyorsa puanlayıcı olmalı. Navhard makale skorları yerel ilk aşama EPDMS ile doğrudan karşılaştırılamaz.

## 4. Hazır alternatifler ve uzun vadeli mimari kararlar

|Öneri|Hazır parça ve kanıt|Yerel iş ve karar|
|---|---|---|
|M24, M31, M34 davranış|[Autoware kavşak](https://github.com/autowarefoundation/autoware_universe/blob/main/planning/behavior_velocity_planner/autoware_behavior_velocity_intersection_module/README.md), kör nokta ve görüş engeli kodu yerel vendor ağacında.|Lanelet2, aktör geçmişi ve görüş alanı eşlemesi gerekiyor. ROS 2 komutu bu kabukta bulunmadı. Önce kavşak kayıtlarında durma noktası ve görüş kararını kıyasla. Yerel tazelik, kırmızı kilidi ve HOLD toparlanması korunur.|
|M25 fiziksel denetim|[CommonRoad Drivability Checker](https://github.com/CommonRoad/commonroad-drivability-checker) yol, çarpışma ve uygulanabilirlik denetimleri.|M13 için ikinci çevrimdışı denetçi. Araç boyutları, sınır teması, kesikli örnekler arası süpürme ve zaman adımı eşlenmeli. Uyuşmazlıkları ayrı kaydet.|
|M26 dünya modeli|[WoTE](https://github.com/liyingyanUCAS/WoTE) hazır kontrol noktası ve 256 yörünge prototipi sunuyor.|Önce kendi prototipleriyle gölge deney. Harici K adayını doğrudan puanlama doğrulanmadı. En yakın prototip uzaklığı ve kapsama ölçülmeden skoru aktarma. GTRS ile ayrı kollar.|
|M27 hız|[CommonRoad Velocity Planner](https://github.com/CommonRoad/commonroad-velocity-planner) ve [Autoware Velocity Smoother](https://github.com/autowarefoundation/autoware_core/blob/main/planning/autoware_velocity_smoother/README.md). İkincisi autoware_core içinde.|İlk deneme Python CommonRoad. Yolun yay uzunluğu, eğrilik, durma çizgisi ve başlangıç durumundan zamanlı hız üret. Konfor maliyeti dış fizik sınırlarını gevşetemez. Acil fren bu işlem için beklemez.|
|M28–29 aktüatör|[Autoware kalibratörü](https://github.com/autowarefoundation/autoware_universe/blob/main/vehicle/autoware_accel_brake_map_calibrator/README.md) ve [komut dönüştürücü](https://github.com/autowarefoundation/autoware_universe/tree/main/vehicle/autoware_raw_vehicle_cmd_converter) yerelde mevcut.|Araç başına hız, pedal, boyuna ivme ve gecikme ölç. Ayrı rotada tablo hatası, jerk ve duruş mesafesini değerlendir. Bu araçlar lastik sürtünmesi veya tüm dinamik parametreleri otomatik tanımlamıyor. Tek yazıcı M15.|
|M30 gelecek işgali|[FIERY](https://github.com/wayveai/fiery) nuScenes için eğitilmiş olasılıksal BEV tahmini.|Sensör yerleşimi ve alan değişimi yüksek maliyetli. Kimlikli aktör izleri ve ego eylemine koşullu simülasyon ayrı görevler. Önce M23 basit hareket modeliyle karşılaştır.|
|M32–33 risk ve aykırılık|[scikit-learn](https://scikit-learn.org/stable/modules/calibration.html) ve [PyTorch-OOD](https://github.com/kkirchheim/pytorch-ood).|M05 doğruluğu ve fiziksel temas ayrı hedefler. Eksik 2 s takip sansürlü tutulur. Kalibrasyon oturumlarında Brier, güvenilirlik ve yanlış destek ölç. OOD uyarısı tek başına fren izni vermez.|
|M35 RL uzmanı|[CaRL](https://github.com/autonomousvision/CaRL/blob/main/CARLA/README.md), [Think2Drive yeniden uygulaması](https://github.com/autonomousvision/CaRL/blob/main/Think2Drive/README.md) ve [TransFuser++](https://github.com/autonomousvision/carla_garage) için eğitilmiş ağırlıklar yayımlanmış.|M20/M21 uzman karşılaştırması ve zor durum üretimi için güçlü radikal seçenek. Girdileri ve simülatör ayrıcalıklarını kaydet. M11'in K adaylı eylem uzayıyla doğrudan eşdeğer değiller. Yerel CaRL klasöründe kullanılabilir HEAD doğrulanmadı.|
|M36, M38 stres|[Bench2Drive-Robust](https://github.com/Thinklab-SJTU/Bench2Drive-Robust) ve [AlpaSim](https://github.com/NVlabs/alpasim) kaynakları sabitlenmiş.|Önce eşli kamera bozulması ve gecikme senaryoları. AlpaSim sahne ve simülatör uyumu ayrıca ispatlanır. CARLA sonuçlarıyla birleştirilmez.|
|M37 arama|[Optuna](https://github.com/optuna/optuna) kısıtlı ve çok amaçlı arama.|Güvenlik ihlali bulunan koşuyu önce ele. Kalanlarda ilerleme, gecikme ve konforu karşılaştır. Yalnız geliştirme bölümü.|
|M08 alternatif|[DiffusionDrive](https://github.com/hustvl/DiffusionDrive) önceden eğitilmiş model ve çıkarım kodu yayımlıyor.|ReCogDrive ile eşli bağımsız Diffusion kolu. Algı girdisi, aday sayısı ve süre birlikte ölçülmeli. Mevcut DDIM adım sayısını değiştirmek aynı model sonucunu vermez.|
|M14 ve olağan geçiş|[acados](https://docs.acados.org/features/) ve [Ruckig](https://github.com/pantor/ruckig).|Çözücü değişimini aktüatör eşlemesinden sonra izole et. Ruckig yalnız olağan geçişte yerel durum hedefleri için aday. Yolu ve lastik kuvvetini kendiliğinden doğrulamaz.|

### Yanlış hazır varsayımlarını eleme

- [AutoE2E v1 model kartı](https://huggingface.co/AutowareFoundation/auto_e2e) yayımlanan iki ağırlıkta Reactive kolunun etkin olduğunu belirtiyor. World Action ve Reasoning kapalı. [M05 kartı](../../TAUDRIVE_Entegrasyon/04_Moduller/M05.md) için ufuk başlığı kodu alınabilir. Yerel eğitimin geçerliliği ufuk karıştırma kontrolüyle ölçülmeli. M26 için bu ağırlıklar yeterli değil.
- [M11 kartı](../../TAUDRIVE_Entegrasyon/04_Moduller/M11.md) ve [TorchRL](https://github.com/pytorch/rl) PPO ve tensör araçlarını sağlıyor. Yerel ödül, maske, GRU belleği ve aday sıralama davranışı ayrı. Mevcut RL kolunu tut. Hazır CARLA uzmanını öğrenciye çevirmek için önce ortak gözlem ve eylem sözleşmesi gerekir.
- [Zoo ağırlık kartı](https://huggingface.co/rethinklab/Bench2DriveZoo) ve [kaynak lisansı](https://github.com/Thinklab-SJTU/Bench2DriveZoo/blob/main/LICENSE) farklı etiket taşıyor. Yerel [UniAD ajanı](../vendor/Bench2DriveZoo/team_code/uniad_b2d_agent.py#L104) altı kamera istiyor. Üç görüntüyü çoğaltarak altı kamera sonucu bildirme. AutoE2E kodu ve model şartları da ayrı. Yeni bileşenler için kod, ağırlık, veri ve yeniden dağıtım koşulları farklı kayıtlarla incelenmeli. Bu tarama lisans izni vermiyor.

## 5. En küçük karar verdiren deneyler

1. **Kaynak eşitliği.** Aynı izinli örnekte özgün çalıştırıcı ve adaptör için ağırlık, kamera, poz, zaman, tohum ve çıktı özeti. Sayısal tolerans önceden sabitlenir. Tek bir kaynağı belirsiz aday bile tam model iddiasını durdurur.
2. **CARLA 2×2.** Mevcut veya ölçülmüş pedal haritası × mevcut veya CommonRoad hız profili. Aynı araç, başlangıç, rota ve 42/43/44 tohumları. M13 geçerliliği tüm kollarda zorunlu. Ham 20 Hz birleşik ve bölüm jerk P95, en yüksek yanal ivme, RC, DS, gecikme, şerit, olay ve maruziyet kaydı. Etkileşim her metrikte y11−y10−y01+y00. Yeni ihlal, geciken acil fren veya yetki hatası terfiyi durdurur.
3. **NAVSIM.** Önce sabit aday havuzunda GTRS. Ardından kazanç varsa GTRS özelliği açık/kapalı × mevcut/alternatif Diffusion. Durgun ve hareketli rejimi ayrı göster. Tek durgun örnekle seçim yapma. İkinci deneyde havuz değiştiği için seçici etkisini her havuz içinde hesapla.
4. **Uzun vade.** GTRS ile çözülemeyen hataları ayır. Hata yanlış gelecek tahminiyse WoTE veya FIERY, davranış ve toparlanmaysa CaRL uzmanı, aktüatör izleme hatasıysa önce kontrol zinciri. Tüm adaylar için p95, azami yaş, kuyruk büyümesi ve kaynak tüketimini aynı cihazda ölç.
5. **Terfi.** [Mevcut kapılar](astra_opt_blueprint.md) geçerli. Canlı 25 ms, gerçek P3 50 ms, yaş 0,5 s, küresel yanal ivme 4 m/s², jerk P95 50 m/s³ ve sıfır yetki/iz hatası ayrı denetlenir. Tek bir doğrulama rotasıyla genel sonuç ilan edilmez. Kilitli 12 log bu araştırmada açılmadı.
