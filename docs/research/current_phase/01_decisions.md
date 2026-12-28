# Sekiz araştırma sorusu ve deney kararları

Deneyler yalnız CARLA 0.9.15 Linux ortamını kapsar. Kaynaklardaki başarı rakamları yerel ölçüm yerine kullanılmadı. Aynı koridordan alınmış farklı fotoğraflar bağımsız rota sayılmadı. Kesişim ve küçük örnek sorunları nedeniyle aşağıdaki kararlar araştırma profili içindir.

## 1. Aktüatör ve konfor

[CARLA hareket bileşeni](https://raw.githubusercontent.com/carla-simulator/carla/0.9.15/Unreal/CarlaUE4/Plugins/Carla/Source/Carla/Vehicle/MovementComponents/DefaultMovementComponent.cpp) normal vites seçimi ile elle hedef dişli seçimini ayırır. [Fizik alt adımları](https://carla.readthedocs.io/en/0.9.15/adv_synchrony_timestep/) ve [PhysX araç modeli](https://github.com/NVIDIAGameWorks/PhysX-3.4/blob/master/PhysX_3.4/Documentation/PhysXGuide/_sources/Manual/Vehicles.txt) denklemlerin entegrasyon adımı ile 20 Hz komut adımını ayrı sınamayı gerektiriyor. [Autoware kalibrasyonu](https://autowarefoundation.github.io/autoware_universe/main/vehicle/autoware_accel_brake_map_calibrator/) hız ve pedal hücrelerini kullanır. [Durma kontrolü](https://raw.githubusercontent.com/autowarefoundation/autoware_universe/main/control/autoware_pid_longitudinal_controller/src/smooth_stop.cpp) fren talebini duruş evresine göre yönetir. [Öncelikli MPC](https://arxiv.org/abs/2505.05933) ve [konfor kısıtlı eylem uzayı](https://arxiv.org/abs/2609.13011) güvenlik ve konforun tek ağırlık altında eritilmesi riskine iki farklı yanıt verir.

| Karşılaştırma | Ölçüm ve karar |
|---|---|
| Stok otomatik ve ayrık vites | gears.log ilk satırında +9,247 m/s². 5,4 ve 10 m/s eşikli açık vites yönetimi +12,689'a kadar çıktı. İki durum da reddedildi. |
| Sabit üçüncü oran, 10 ve 5 ms | Teşhis gazında P95 jerk 55,717 ve 2,382. Yalnız tezgâh. 20 alt adımlı ek tarama geçersiz. Sonraki deneyler 16 × 3,125 ms. |
| Harita A ve B | Birikimli konum sapması nedeniyle ilk 1.680 örnek elendi. Ayrı başlangıçlarla 1.680 kurulum ve 1.680 doğrulama gözlemi. 21 hücrede son beş örnek kullanıldı. Her hücrede 8 pedal/direksiyon düzeyi, 40 doğrulama karesi. [Ham ters hatalar](../../../reports/benchmarks/inverse.csv). |
| Gözetimli pedal | İleri besleme, ivme hatası, vites sonrası integral tutma ve normal tek işaretli komut kullanıldı. Acil fren bütün yumuşatmayı atlar. Ölçülen ivme değiştirilmez. Başlangıç taşması açık raporlanır. Mevcut kodda bağımsız optimizasyon değişkenli slack çözücüsü yoktur. |

Tek oranlı profil şanzıman değişimini kapsamıyor. Bu yüzden v2.1 onayına yeterli değil. Tezgâh hız kurulumu yalnız scripts/calibrate.py içindedir. Sürüşün yürütülmesinde ego hızına atama yapılmaz.

## 2. Radar, 3B ve takip

[CenterFusion](https://arxiv.org/abs/2011.04841) görüntü etrafındaki radar ilişkilendirmesini, [TacoDepth](https://arxiv.org/abs/2504.11773) radar destekli yoğun derinliği, [2026 nesne koşullu derinlik](https://arxiv.org/abs/2601.19314) nesne öncüllerini, [FoundationStereo](https://github.com/NVlabs/FoundationStereo) rektifiye eşlenik görünüşleri kullanır. Mevcut iki yan kamera farklı eksenlere bakıyor. Stereo için yeni eş eksenli kurulum ve eşleme testi gerekli. [OC-SORT](https://arxiv.org/abs/2203.14360) kısa gözlem hatalarının hız kestirimine etkisine dikkat çekiyor. Radarın yanal hızı doğrudan ölçtüğü varsayılmadı.

[RT-DETR](https://arxiv.org/abs/2304.08069) [R18 ağırlığı](https://huggingface.co/PekingU/rtdetr_r18vd), [metrik Depth Anything V2](https://huggingface.co/depth-anything/Depth-Anything-V2-Metric-Outdoor-Small-hf) ve SSDLite aynı 48 görüntüde incelendi. Eşleşme, sınıf maskesinin yatay alanına düşen iz merkezidir. İki boyutlu AP ya da kısmen örtülü yaya için eksiksiz geri çağırma ölçümü değildir.

| Aday, radar açık | Minibüs / 12 | Açık yaya / 6 | Eşleşmelerde merkez MAE, m |
|---|---:|---:|---:|
| SSDLite tek | 4 | 0 | 2,166 |
| Üç kırpma | 8 | 2 | 2,058 |
| RT-DETR | 12 | 5 | 2,071 |
| İki algılayıcı | 12 | 5 | 1,904 |

Örnek başına ölçümler [photo_perception.csv](../../../reports/benchmarks/photo_perception.csv) içinde. Merkez ve radar yüzeyi farklı referanslar. Mesafe hatası tek başına radar katkısına karar veremez. Örneğin 18_visible_ped_48'de ağ 75,5 m verdi, aktör merkezi 49,09 m. Bunun üzerine yoğun derinliğin tek başına fren ölçümü olarak kullanılması reddedildi. İkinci pilotta RT-DETR + radar + MOT denendi. 3B radar isabetleri yükseklikle filtrelenip kuşbakışı hücrelere düşürülüyor. Açısal gölge yaklaşımı tam yoğun 3B görünürlük çözümü sunmuyor.

## 3. Haritasız koridor ve sinyal

[TwinLiteNet+](https://github.com/chequanghuy/TwinLiteNetPlus), [YOLOPv2](https://github.com/CAIC-AD/YOLOPv2) ve [OpenLane-V2](https://github.com/OpenDriveLab/OpenLane-V2) ayrı sorunlara odaklanır. İlk ikisi piksel başlıkları, sonuncusu şerit ve trafik öğesi bağlantısı için değerlendirme sunar. [Autoware renk sınıflandırması](https://github.com/autowarefoundation/autoware_universe/tree/main/perception/autoware_traffic_light_classifier) ayrıca bölge tespitine ihtiyaç duyar. Bu ağların bu rig üzerinde en iyi olduğu gösterilmedi.

İlk çözüm zemin düzlemi ters izdüşümü, parlak şerit sırtları, dayanıklı eğri uyumu ve zamansal koordinat aktarımıdır. 48 durağan örnekte 12 m yanal mutlak hata ortalaması 0,0063 m, hedef doğrusu 0,0011 m. Düz ve merkezli örnekler yanlıdır. Fotoğraflardaki 28 m değerlendirme hedefi, sürüşün 35 m alt sınırından ayrıdır. Trafik ışığı için üst görüntüde renk, koyu çevre ve yola göre hizalama ile üç oydan ikisi kullanıldı. Bu işlem tek başına 60 m doğrulaması sağlamaz. [Sensör sözleşmesi](https://carla.readthedocs.io/en/0.9.15/ref_sensors/) gereği örnek segmentasyonu sadece puanlayıcıya gider.

## 4. M03

[DriveVLM](https://arxiv.org/abs/2402.12289), [VLM-CASE](https://arxiv.org/abs/2607.05180), [InternVL3](https://arxiv.org/abs/2504.10479) ve [Qwen3-VL](https://github.com/QwenLM/Qwen3-VL) incelendi. Aynı donuk ReCogDrive görsel omurgasında iki ayrı sorunun altı tek belirteçli cevabı puanlandı. Birinci soru örtü odaklı, ikincisi görünür nesne odaklıdır. 48 görüntüde sırasıyla 41, 33 ve birleştirilmiş 44 doğru. Etiketler düz yol, minibüs ve görünür yaya bağlamını ayırıyor. Niyet tahmini, park veya ışık başarısı bu veriden çıkarılamaz. Farklı VLM ağırlıkları arasında eşli doğruluk sınavı tamamlanmadı. Geçmiş Qwen 8/8 yanlış OPEN bulgusu başka protokoldendir.

## 5. M04/M06

[Yerel konformal denetim](https://arxiv.org/abs/2610.02765) ve [anomaliye dayalı kalibrasyon](https://arxiv.org/abs/2605.21109) alan kaymasının önemini gösterir. Konformal kapsama iddiası yoktur. Görsel sınıflandırmada 24 geliştirme görüntüsünde beş sıcaklık arasında negatif log olasılığı en küçük olan T=0,75 seçildi. Ayrılan 24 yakın karede T=1 için 0,503 ve T=0,75 için 0,428 ölçüldü. Doğru sayısı 23/24 kaldı. [Brier ve NLL](../../../reports/benchmarks/temperature.csv). Rotalar bağımsız değildir. İkinci profil bu sıcaklığı kullanır. CONFLICT, VERIFIED ve HIGH_UNCERTAINTY bayrakları iz ve gölge kanıtından çıkar. Uyuşmazlık ağırlığı henüz kalibre bir kaza olasılığı değildir.

## 6. M07–M10

[DiffusionDrive](https://arxiv.org/abs/2411.15139) kısa gürültü giderimini, [ReCogDrive](https://github.com/xiaomi-research/recogdrive) donuk koşullu başlığı, [CoPlanner](https://arxiv.org/abs/2509.17080) etkileşim altında alternatif devamları öne çıkarır. [GTRS](https://github.com/NVlabs/GTRS/blob/master/docs/gtrs_inference.md) için ek bir öğrenci ya da uzman yönlendirici eklenmedi. İki adımlı DDIM'de 347/347 tensör doğrulandı. Altı adet 8 noktalı örnek yerel eksenlere çevriliyor. Durağan 48 sahnedeki 288 örnekten 0'ı ilk süzgeci geçti. Dinamik Rota 107'de 405 karenin 36'sında aday kabul edildi ve 5'inde DiT seçildi. Denetleyici yörüngeden ilk 1,5 saniyenin ivme uyumunu ve yanal öneriyi alır. Kör nokta için ortak ön ek ve frenlenme mesafesi hesabı var. Eksiksiz dallanmış dünya modeli yoktur.

## 7. M11

[Belirsizliğe duyarlı kural sıralaması](https://arxiv.org/abs/2603.04603), [örnek koşullu planlama](https://arxiv.org/abs/2606.03296) ve [kısmi gözlenebilirlik](https://arxiv.org/abs/2605.22189) dikkate alındı. Aday maliyetinde dört olası örtü sınırının beklenen kaybı ve en kötü çeyreği kullanılır. Önceki CVaR-PPO ağırlığı V1 kopyasında kalır. Yeni seçici analitiktir. İlk Rota 107 pilotunda seçici kapalıyken 388, açıkken 405 kare gerekti. Fizik ihlali 9'dan 3'e inerken diğer sonuçların iyileştiği genellenemez.

## 8. Sınav

[CARLA Leaderboard](https://leaderboard.carla.org/evaluation_v2_1/), [Bench2Drive](https://arxiv.org/abs/2406.03877), [Fail2Drive](https://arxiv.org/abs/2604.08535) ve [Comfortably Stuck](https://arxiv.org/abs/2610.21741) temelinde aynı örnek, rota ve hızla karşılaştırma, hareketli konfor ve olay geçerliliği ayrıldı. [nuPlan](https://raw.githubusercontent.com/motional/nuplan-devkit/master/docs/metrics_description.md) eşikleri kullanıldı. Özel etkin pencere yüzdesi resmî sıralama puanı değildir. Planlanan rota, gerçekleşen rota ve geçerli olay sayıları ayrı okunmalıdır. Town03/05/10HD_Opt geçmişte kısa deneylerde görüldüğü için bunlara mutlak görülmemiş şehir denemez. Yeni rota ve olay kombinasyonları dış sınav olarak ayrılır.

## İşçi maliyeti

Aynı 48 örnekte ilk çağrılar dahil. Süreler ms, bellek MiB. Birleşik süreçteki tepe değerler alt modüller arasında toplanamaz.

| Bileşen | P50 | P95 | P99 | En yüksek | İşçi tepe tensör belleği |
|---|---:|---:|---:|---:|---:|
| SSDLite |5,22|6,90|8,93|10,22|64|
| RT-DETR |24,97|30,76|823,87|1507,43|196|
| Metrik derinlik |42,09|48,44|225,68|380,28|305|
| Görsel kodlayıcı |99,37|104,48|244,99|368,08|4370|
| İlk soru |31,77|33,38|91,91|143,64|4168|
| İkinci soru |31,08|33,44|35,01|36,05|4170|
| Plan bağlamı |99,40|100,94|101,37|101,54|4355|
| DiT |50,11|57,03|2119,22|3947,83|4245|

RT-DETR ve derinlik tekrar oynatımında tepe sayacı modeller arasında sıfırlandı. Gerçek kapalı çevrimdeki çağrıların dökümü ayrı [profil](../../../reports/benchmarks/profile.csv) dosyasındadır.
