# τDRIVE V2 • Taktik planlama, radar ve gerçek diffusion

27 Aralık 2026 • CARLA 0.9.15 Town04 ve NAVSIM geliştirme verileri

**Sürüm kararı.** 19523 kalibre edilmiş profil ve 19526 kamera izi profili korundu. 19529 yeni deney köprüsü. Kapalı çevrim sonuçları genel bir iyileşme göstermediğinden ana sürüm değiştirilmedi. Hiçbir araca fiziksel komut gönderilmedi. Model eğitimi veya runtime taşıması yapılmadı.

[Önceki araştırma](TAUDRIVE_V2_ARASTIRMA_PLANI.md) · [Koşu tablosu](tdrive/outputs/v2/vision/plan.csv) · [Toplu metrikler](tdrive/outputs/v2/logs/plan_metrics) · [Kontrol ölçüm kodu](tdrive/scripts/v2/plan_report.py)

## V1.1 ile ne değişti?

Bu envanter aynı [CARLA köprüsünün](tdrive/workers/taudrive_carla_server.py) iki kod yolunu karşılaştırıyor. V1.1 giriş noktası ve eski ağırlıklar korundu. Projenin geçmiş tüm sürümleri için işlevsel eşdeğerlik iddiası taşımıyor.

| İşlev | V1.1 | V2 |
|---|---|---|
| M02 ve trafik ışığı | Boş sinyal listesi için yeşil örnek üretilebiliyor | Sadece verilen sinyal listesi kullanılıyor. Yeni kamera izi profili aktör listesi yerine görsel iz gönderiyor. Rota ve ışıklar simülatörden. |
| M04 ve M06 | Simülatörün oluşturduğu iddia taslakları | Bu yapay taslaklar boşaltılıyor. Kanıt eksikliği UNKNOWN olarak ele alınıyor. Qwen olay yorumu bu kanala doğrudan bağlanmadı. |
| M05 | Tam başlığın ileri geçişi | Aynı ağırlıkların sınıflandırma için kullanılan decoder yolu. Yardımcı başlıklar çalıştırılmıyor. |
| M07 ve M08 | Standart canlı köprüde rota tabanlı üretim. Ayrı Qwen dış yörünge girişi mevcut. | Standart hızlı yolda yine geometrik üretim. Yeni M07 profili aktör varken altı, M08 üç aday sunuyor. Gerçek ReCogDrive ayrıca görüntüden gölge aday üretiyor. |
| M10, M11, M12, M13 | Puanlama, öğrenilmiş seçim, düzeltme, referans denetimi | Çalışıyor. Geçersiz aday maskesi ve ortak dinamik denetim ekleniyor. M13 bağımsız fren yolu korunuyor. |
| M14 | Birleşik acados SQP-RTI NMPC | Ayrık kontrol, kalibre edilmiş direksiyon, hız ve ortak kuvvet kontrolü. Yeni QP, bu katmanın önünde hız tavanı üretiyor. |
| M22 ve M15 | Doğrulamaya alternatif takip komutu sunuluyor | M22’ye eski pure pursuit alternatifi iletilmiyor. Geçerli komut oluşmadığında fren uygulanabiliyor. M15 tek yetkili normal yazıcı olarak kalıyor. |

## Yeni kontrol katmanı

[Tactical](tdrive/src/taudrive/v2/tactical.py), kalibre edilmiş sınıftan türetiliyor. 15 × 200 ms ufukta jerk değişkenleriyle yoğunlaştırılmış karesel program çözüyor. Hız, ivme ve jerk sınırları ile öndeki aracın frenleyebileceği durumdaki boyuna mesafe üst sınırını kullanıyor. Aktörün yanal hızı ve hata zarfı zamanla genişleyen koridoru etkiliyor. Sabit yanal riskte ek duruş sınırı var. Hedefi yalnızca azaltabiliyor. Ana M14 50 ms adımla çalışmaya devam ediyor.

İlk sürümde çok düşük hızda ölçülen negatif ivme, ilk düğümde negatif olmayan hız koşuluyla çelişti. Öndeki araç frenlerken bölüm ilerlemesi %0 oldu. Son sürümde 1,2 m/s altında kalibre edilmiş kalkış kolu devrede. Pozitif pedal üst sınırı 0,36, kare başı artış en çok 0,028. Fren komutu değiştirilmiyor. HOLD, RESUME, CREEP, FOLLOW, CRUISE ve bozuk sensör durumları kurallı. CREEP aday hızlarını azaltıyor. Bu sürüm kapsamlı bir iki dallı görüş planlayıcısı veya öğrenilmiş üst politika içermiyor.

| Aynı altı olay, rota 1 | Kamera izi kontrolü | Son taktik profil |
|---|---:|---:|
| Kare | 3.816 | 3.865 |
| Yeniden kalkış, s | 4,85 | 4,20 |
| İlk koşul reddi | 16 | 15 |
| M15 dışı komut | 75 | 75 |
| Karar P95, ms | 24,03 | 26,30 |
| 50 ms aşımı | 2 | 1 |
| Mutlak jerk P95, m/s³ | 20,76 | 27,12 |
| Örtülü yaya ilerlemesi | %9,41 | %9,59 |

Kalkış ölçümü öndeki araca gaz verilmesinden itibaren beş ardışık kare 0,5 m/s üstüne çıkışın ilk karesine kadar. Her iki sürüm açık yolu ve görünür yaya rotasını tamamladı. Örtülü yaya sorunu devam ediyor. Kalıcı fren durumunda öndeki araç kalkmadığı için tamamlama tek başına uygun başarı ölçütü değil. Ölçümler geliştirme denemeleri. Hizmetlerin ve GPU işlerinin eşzamanlı yükü birebir sabit tutulmadı.

## Diffusion ve uzman seçimi

- ReCogDrive-2B-RL DiT başlığında 347/347 tensör yüklendi. [DDIM tekrarında](tdrive/outputs/v2/diffusion_repeat/parity.json) üç eğitim kaydı × üç tohum × iki adım seçeneği × altı aday = 108 yörünge. Arşivle en büyük mutlak fark sıfır. Tokenizer sürümü regex uyumluluk uyarısı veriyor. Tekrar aynı tokenizer ile yapıldığından bu sonuç metin kodlamasının doğruluğunu kanıtlamıyor.
- [CARLA diffusion işçisi](tdrive/scripts/v2/dit_shadow.py) hareket geçmişinden 0,5 s aralıklı dört durum ve son eşzamanlı ön, ön sol ve ön sağ kareleri kullanıyor. Düz rota komutu sabit. DDIM-2 ile [15 pakette 90 aday](tdrive/outputs/v2/dit_live/predictions.jsonl) üretti. Altı kameralı yakalama profilinde denetleyici 540 karede hedefe ulaştı. Karar P95 46,67 ms, altı aşım. Tahmin yaşının medyanı 1.024 ms, en düşüğü 891 ms. Sonuçların hareket yetkisi yok.
- [Uzman yönlendirme](tdrive/scripts/v2/route_experts.py) kilitli test verisini dışarıda tutarak 50 NAVSIM kaydında üçer tohumla 150 karar verdi. 0,1 m/s altında N8, diğerlerinde GTRS çalıştı. [Seçim dosyasında](tdrive/outputs/v2/vision/expert_choices.json) 122 Flow, 28 gerçek diffusion yörüngesi var. Bu sayı aday kalitesine ilişkin bağımsız bir başarı ölçümü değil.

## Algılama ve veri

- [Çoklu izleyici](tdrive/src/taudrive/v2/multi.py) dünya koordinatlarında iki aşamalı güven eşlemesi ve her iz için Kalman filtresi kullanıyor. ByteTrack’in tam uygulaması değil. Şeride girişte aynı konumda araç ve yaya izleri oluştu. İlerleme %4,26’ya indi. Gölgedeki radar ölçümünü kontrole bağlamadım. Yan engel için deneysel bırakma kuralı varsayılan olarak kapalı.
- [Radar incelemesinde](tdrive/outputs/v2/vision/radar_eval.json) aynı anda tek araç, tek görsel iz ve tek radar eşleşmesi arandı. Hata, iki merkez arasındaki uzaklık farkından türetilen radyal hıza göre hesaplandı. İlk ölçümler arasında 4.409,7 m/s görüldü. Mutlak 35 m/s üzeri veya görsel tahminden en az 2 m/s farklı ölçüm reddediliyor. Kalanlarda %70 radar + %30 görsel tahmin kullanıldı. Üç geliştirme sahnesinde ortalama mutlak hata 0,246 → 0,074, 0,245 → 0,077 ve 0,324 → 0,106 m/s. Bu sadece kayıttan hesaplanan sonuç. Genel çoklu eşleştirme doğruluğu henüz bilinmiyor.
- [RT-DETR R18](https://huggingface.co/PekingU/rtdetr_r18vd) ve [Depth Anything V2](https://huggingface.co/depth-anything/Depth-Anything-V2-Metric-Outdoor-Small-hf) yerel GPU’da 68 ön kamera olayına uygulandı. İlk iki örnek çıkarılınca P95 26,02 ve 12,81 ms. [Kutu](tdrive/outputs/v2/control_base/rtdetr.json) ve [derinlik](tdrive/outputs/v2/control_base/depth.json) çıktıları saklandı. Görüntü merkezi yerine kutu merkezi çevresindeki 5 × 5 pencerenin medyanı kullanıldı. Etiketli üstünlük kanıtlanmadı.
- [OpenACC türevi ASta örneği](https://github.com/MarkMaaaaa/open-source-automated-vehicle-data-analysis/tree/6e3173c1e81dda7a5fb8f7a7ccc147fab98fa20b/OpenACC%20Code) 19.840 satır. Düşük hız aralığında seçilen 34 saniyelik kesitin ilk 21,5 saniyesi ön araca hedef hız olarak uygulandı. Gerçek aracın gaz ve fren modeli buradan çıkarılmadı.
- [PIE etiketleri](https://github.com/aras62/PIE/tree/7ffa27bcc9743ae242429bc37bdd886fcdf4ee45/annotations) içindeki 472 pozitif zaman farkından türetilen medyan 21 video karesi, sentetik yaya başlangıcına 14 simülasyon adımı eklenecek şekilde kullanıldı. Gerçek sahnenin birebir yeniden kurulumu değil. [Veri işleme](tdrive/scripts/v2/traffic.py) dosyaları kaynak ağaç kimlikleriyle doğruluyor.
- Qwen 32 olayı değerlendirdi. Ek görüş sorusunun minibüsün tek başına bulunduğu sekiz örneğin tümünde OPEN cevabı vermesi, yanıtı güvenlik kanıtı olarak kullanmamayı destekliyor. Kamera kesintisi için 12 karede veri geçersiz sayıldı ve gaz sıfır kaldı. Altı kamerada 600 karede 16 karar 50 ms’yi aştı. Arka kameralar yardımcı gözlem sağlıyor, çevresel BEV üretmiyor.

## Tekrar denemeleri ve sınırlar

| Town04 yeniden kalkış | Önceki kamera izi, s | Taktik, s |
|---|---:|---:|
| Rota 1 | 4,85 | 4,20 |
| Rota 6 | 4,75 | 4,75 |
| Rota 11 | 5,60 | 5,05 |
| Ortalama | 5,07 | 4,67 |

Ek iki rotada jerk P95 50,12’den 39,33 m/s³’e düştü. Rota 6’da 550 adımlık ilerleme %23,92’den %22,74’e geriledi. Rota 11’de %21,46’dan %22,13’e çıktı. Birer tekrar genelleme için yeterli değil.

Kontrol karşılaştırmalarının ve ara sürümlerin toplamı 34 koşu, 19.759 kare, 21 adet 50 ms aşımı, sıfır kayıtlı çarpışma ve sıfır şerit olayı. Bunlara bağımsız diffusion gölge koşusu dahil değil. 354 saklanan olayın tamamında BGRA özeti ve önizleme kontrolcü kaydıyla eşleşti. Her karenin ham görüntüsü arşivlenmedi. Uzun beklemeler ve düşük hız bu sonuçları sınırlıyor.

[Genel test](tdrive/outputs/v2/logs/plan_tests) 350 test ve 59 alt test geçti, 189 uyarı kaydedildi. Radar sıçraması testi eklendikten sonra V2 için 37 test geçti. 19523, 19526 ve 19529 sağlık sorgularında M05 ve M11 yüklü. Simülasyon ve deney GPU çalışanları koşu sonunda kapatıldı.

**Açık işler.** Yan araç ve yayayı ayıran tutarlı çoklu iz, kapalı görüş için ortak başlangıçlı iki geçerli yörünge, tam öğrenilmiş üst politika, QCNet için harita adaptörü, CaRL ve nuPlan Diffusion Planner karşılaştırması, gerçek çok kameralı BEV, geniş tutunma ve hız deneyleri, kalan veri kaynakları ve büyük benchmark bu sürümde tamamlanmadı. Şu anki QP deneyi tam Apollo veya robust NMPC uygulaması değil. Diğer modellerin araç üzerinde çalıştığı iddia edilmiyor. Önce aynı nesneye çelişkili sınıflar atanması ve gereksiz duruşlar giderilmeli.

## Tekrar çalıştırma

tdrive altında ayrılmış dünyayı ve gerekiyorsa köprüyü ayrı terminallerde başlatın. 19529 zaten çalışıyorsa health yeterli. RELOAD yalnızca ayrılmış deney dünyası içindir. Her koşuya yeni bir klasör adı verin. Aşağıdaki deneyler aynı dünyada sırayla çalıştırılabilir.

```bash
V2_PORT=26780 bash scripts/v2/sim.sh sim
bash scripts/v2/tactical.sh serve
bash scripts/v2/tactical.sh health
RELOAD=Town04 ROUTES=1 VQA=0 bash scripts/v2/tactical.sh run tekrar_01 680 1 v2 lead_resume lead_brake occluded_ped cut_in visible_ped clear
ROUTES=1 MULTI=1 RADAR=1 VQA_CONTEXT=1 bash scripts/v2/tactical.sh run tekrar_02 430 1 v2 acc_sample pie_median van_only camera_gap
ROUTES=1 MULTI=1 RADAR=1 SURROUND=1 VQA=0 bash scripts/v2/tactical.sh run tekrar_03 300 1 v2 clear cut_in
EXPERT=diffusion V2_PORT=26780 bash scripts/v2/live_shadow.sh tekrar_dit
.venv/bin/python scripts/v2/verify_rgb.py tekrar_01
.venv/bin/python scripts/v2/plan_report.py
.venv/bin/python scripts/v2/radar_eval.py
PYTHONPATH=.:src .venv/bin/python scripts/v2/route_experts.py
```

Son üç analiz betiği kayıtlı geliştirme gruplarını kullanır. plan_report.py parametresiz çalıştırıldığında arşivdeki sekiz grubu raporlar. Yukarıdaki yeni tekrarlar son kaynak sürümünü kullanır. plan_qp, plan_multi ve plan_data ara sürüm ölçümleridir. RELEASE_SIDE=1 eski deneysel yan engel kuralını açar. Standart kapalı durumda. Simülasyon dünyası dışında kullanım doğrulanmadı.
