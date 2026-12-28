# τDRIVE V2 • Kamera destekli kontrol ve VLM deneyleri

27 Aralık 2026 · [Önceki profil](TAUDRIVE_V2_KALIBRASYON.md) · [Rota sonuçları](tdrive/outputs/v2/vision/routes.csv) · [Grup sonuçları](tdrive/outputs/v2/vision/metrics.json) · [Denetim betiği](tdrive/scripts/v2/vision_report.py)

**Karar.** CARLA için mevcut düşük hızlı kontrolün önüne görüntüye bağlı hız sınırı ekledim. Varsayılan görsel deneyde 384 × 216 ön kamera, CARLA aktörleri, simülatör rotası ve ışık bilgisi birlikte kullanılıyor. Kamera yalnızca hız tavanını düşürebiliyor. Kontrol CPU’da, SSDLite GPU 1’de, olay yorumu GPU 0’da. Yüklü M11 politikası aday seçmeye devam ediyor. Üst katman kurallı. Hiçbir ağırlık yeniden eğitilmedi. Fiziksel araçta kullanım veya güvenlik onayı yok.

## Görüntüden karara

1. [Torchvision SSDLite320 MobileNetV3](https://docs.pytorch.org/vision/2.0/models/generated/torchvision.models.detection.ssdlite320_mobilenet_v3_large.html) için resmî COCO ağırlıkları alındı. [GPU işçisi](tdrive/scripts/v2/detect.py) ağırlık özetini doğruluyor. Merkezden iki yakın görünüm ile tam ön görüntü beraber işleniyor. İlk denemede uzaktaki araç tam görüntüde bulunamadı. Daha sonraki bir denemede kırpma sınırı hayalî engel oluşturdu. Kırpılmış alt kenara değen kutuları mesafe hesabından çıkarıp yaklaşık fiziksel genişlik kontrolü ekledim. Bu filtre farklı boyut ve eğimlerde engel kaçırabilir.
2. [CARLA perspektif projeksiyonu](https://carla.readthedocs.io/en/0.9.14/tuto_G_bounding_boxes/) kullanılarak kutu tabanının düz zemine temas ettiği varsayılıyor. [ByteTrack](https://arxiv.org/abs/2110.06864) yaklaşımından zayıf algılamalarla mevcut izi sürdürme fikrini aldım. [Yerel izleyici](tdrive/scripts/v2/visual.py) tek öncelikli nesneyi takip ediyor. Sabit bağıl hızla 0 / 0,5 / 1 / 1,5 saniyelik genişleyen konum aralıkları hesaplıyor. Bu sınırlı model yoğun BEV, çoklu nesne takibi ve örtülü nesne tahmini sağlamıyor.
3. Görüntü en fazla altı simülasyon karesi ve 300 ms duvar saati yaşında olabiliyor. Bayat veri hız tavanını sıfıra indiriyor. Taze görüntüde nesne bulunmazsa görsel kısıt kalkabiliyor. Bu yüzden nesne kaçırma riski var. Hız sınırı M07–M08 aday üretiminden önce yol noktalarına yazılıyor. M11, M13, M14, M22 ve M15 hattı korunuyor. Duruş sonrasında beş farklı taze karede yeterli açıklık aranıyor.
4. [DriveVLM-Dual](https://arxiv.org/abs/2402.12289) benzeri görev ayrımında Qwen-Drive’a ön görüntüdeki yol kullanıcısının sınıfı soruluyor. [VQA işçisi](tdrive/scripts/v2/event_vqa.py) risk geçişinde ve yaklaşık üç simülasyon saniyesinde bir çalışıyor. Algılayıcıyla uyuşmazlıklar ve belirsiz yanıtlar incelemeye ayrılıyor. Qwen’in hız, direksiyon ve fren yetkisi yok. VLM yanıtı ölçülmüş doğruluk veya bağımsız güvenlik kanıtı sayılmıyor.

## Deney sonuçları

### Aynı veriyle hızlandırma kontrolü

CUDA Graphs ile ağ ve kutu çözümü sabit boyutlu çalışıyor. Yol kullanıcısı sınıfları için en yüksek 100 kutu adayından seçim yapılıyor. [28 paketlik karşılaştırmada](tdrive/outputs/v2/vision/parity.json) aynı üç görünümle çıkarım P95 62,84 ms’den 4,65 ms’ye düştü. 84 görünümün 44’ünde algılama vardı. En yüksek puanlı kutuların sınıfı eşleşti. Maksimum koordinat farkı 0,0421 pikselin, puan farkı 0,00094’ün altında kaldı. İlk 0,01 piksel eşdeğerlik sınırı geçilmedi. Tüm kutuların eşdeğerliği ve etiketli doğruluk ölçülmedi.

### Kamera karar etkisi

Town04 rota 1’de rgbfinal deneyinde aktör listesi karar isteğinden çıkarıldı. Kayıtlardaki aktörler değerlendirme için saklandı. Rota, ışık ve öz durum hâlâ simülatörden. Ön kamera karar üretti, iki yan kamera bu sürümde yalnız görüntü sağladı. Görsel sınırın M24 hedefinden düşük olduğu ve M15 üzerinden komut yazıldığı kareleri saydım. Bu ölçüm alternatif bir komutla nedensel farkın büyüklüğünü vermiyor.

|Senaryo|Kare|Sınırın etkili olduğu kare|Sonuç|
|---|---:|---:|---|
|Açık yol|513|0|5 m içinde|
|Araya girme|620|502|Son hız 0,049 m/s|
|Öndeki araç frenliyor|620|506|Son hız 0,064 m/s|
|Görünür yaya|525|35|5 m içinde|

2.278 karede çarpışma veya şerit olayı kaydedilmedi. Karar P95 23,15 ms, dünya adımı dahil 25,12 ms. Önceki rgbfast sürümünde araya giren araçla yaklaşık açıklık 0,56 m’ye kadar indi. Takip bölgesini genişlettikten sonra aynı tahmin 8,77 m oldu. Açıklık merkez uzaklığından 2,3 m çıkarılarak hesaplandığı için gerçek gövde açıklığı sayılmaz. Ayarlar aynı geliştirme rotasında değiştirildi.

### Canlı çift GPU deneyi

|Grup|Kare|Karar P95|Dünya adımı dahil P95|50 ms üstü karar|
|---|---:|---:|---:|---:|
|dual_live, altı kamera|1.748|43,95 ms|45,96 ms|14|
|live_final, tek ön kamera|2.979|24,14 ms|26,14 ms|0|

Altı kamera deneyinde ön merkez 20 Hz, ön yanlar 10 Hz, arka üçlü 5 Hz ayarlandı. Arka paketler tanılama için işlendi, hız sınırına girmedi. Bu denemeler farklı senaryo kapsamları içeriyor. Tek kamera varsayılanı toplam gecikme ve geç karar sayısına dayanıyor. Karar ölçümü gözlemden komut uygulamasına kadar geçen süre. Asenkron görüntü yaşını içermez. Sensör okuma ve süreç zamanlaması ayrıca incelenmeli.

Tek kameralı canlı deneyde beş bölümde 53 VLM yanıtı üretildi. 33 araç, 4 yaya ve 16 açık yol yanıtının dördü incelemeye ayrıldı. Medyan çıkarım 630 ms, gözlemden sonuca medyan yaş 725 ms. Açık yol hedefe ulaştı. Takip ve araya girme koşularında araç yavaşladı. Öndeki araç yeniden kalktığında son hız 2,23 m/s oldu. Görünür yaya koşusu %66,79 ilerlemede zaman sınırına ulaştı. O bölümde bağımsız görsel sınırın etkin olduğu M15 karesi sıfırdı. Bu nedenle yaya tepkisini kameraya atfetmiyorum. Jerk P95 78,01 m/s³ düzeyindeydi. Dururken tekrarlayan gaz taleplerini azaltmak için sonraki sürümde yeniden kalkış eşiği 1,2’den 2,2 m/s’ye yükseltildi.

## Araç modeli ve genelleme

[Uyarlamalı MPC literatüründe](https://arxiv.org/abs/2004.01625) parametre güncellemesi için yeterli uyarım önem taşıyor. [Sınırlı hata güncellemesi](tdrive/src/taudrive/v2/observer.py) yalnız yeterli direksiyon girdisi varken kazanç hatasını izliyor. Altı güncelleme oranını 12 uyarlama koşusunda taradım. Seçilen 0,24 ile 12 kontrol koşusunda tek adımlık açı RMSE ortalaması doğrusal modele göre 0,001506 → 0,000611 rad oldu. Sapma hızı hatası 0,03105 → 0,03130 rad/s oldu. Asıl kararı önceki kapalı çevrimden 630 küçük dönüş örneği belirledi. Mevcut ters tablonun ortalama mutlak hatası 0,000248 rad, adaptif yaklaşımın 0,000624 rad. Adaptif tahmin izleme kaydında kaldı.

- 25 km/sa tavanlı dört deneyde hedeflere ulaşıldı. En yüksek ölçülen hız yalnız 21,68 km/sa, jerk P95 80,81 m/s³ oldu. Varsayılan tavan 17,28 km/sa. Daha yüksek kademeler devreye alınmadı.
- Town10HD ağır yağmur ayarında üç rotanın ikisi 620 adımda bitti. Town03 iki grafik motoru çökmesinden sonra görüntüsüz çalıştırıldı. 620 adımda 0/3, 1.800 adım bütçesinde 3/3 hedefe ulaştı. Uzun tekrarda bir şerit olayı görüldü. Bu koşular kamera ve yağmurlu zemin sürtünmesi doğrulaması sağlamıyor.
- Tam öğrenilmiş üst politika, robust MPC garantisi, tam BEV, yüksek hızlı sürüş ve bağımsız kapsamlı benchmark açık kalıyor. Sonuçlar tekil geliştirme koşuları. Yeni model eğitimi veya runtime taşıması yapılmadı.

## Duruş doğrulaması ve kullanım

live_hold tekrarında eşleşen üç senaryoda (öndeki aracın frenlemesi, araya girme, yeniden kalkış) mutlak jerk P95 78,52’den 29,54 m/s³’e geriledi. Tepe değer 433,78’den 392,96 m/s³’e indi ve hâlâ yüksek. İlk iki senaryonun son 300 karesinde pozitif gaz talebi sırasıyla 134 ve 229 kareden sıfıra indi. Yeniden kalkışın sonunda ölçülen hız 2,17 m/s. 1.860 komutun biri 50 ms’yi aştı. Bu tekrarda VQA kapalıydı. Karşılaştırma tek değişkenli bir deney sayılmamalı.

Çalışma dizini tdrive. 19523 portundaki kalibre köprü kullanılır. Süreç kapalıysa ayrı terminalde ilk komutu çalıştırın. İkinci komut sağlık denetimidir.

```bash
bash scripts/v2/calibrated.sh serve
bash scripts/v2/calibrated.sh health
```

Boş 26280 portunda yalnız bu deney için ayrılmış bir CARLA süreci başlatın. İlk satır ayrı terminalde çalışır. RELOAD mevcut dünyayı değiştirir. Town04 yüklendikten sonra sonraki koşular için RELOAD gerekmez. Her koşu yeni bir deney adı ister. Başlangıçta CARLA farklı bir varsayılan harita yükleyebilir, günlüğün Town04 gösterdiğini doğrulayın.

```bash
bash scripts/v2/sim.sh sim
RELOAD=Town04 ROUTES=1 bash scripts/v2/vision.sh yeni_gorsel 620 1 v2 clear lead_brake
ROUTES=6 V2_RGB=fused6 bash scripts/v2/vision.sh yeni_cevre 620 1 v2 clear
```

[Başlatıcı](tdrive/scripts/v2/vision.sh) özel yerel soket açar ve deney bitince iki GPU işçisini sonlandırır. VQA=0 yalnızca görsel soru yanıtlama işçisini kapatır. V2_RGB=only simülatör aktör listesini karar isteğinden çıkaran geliştirme deneyidir. Varsayılan fused profili bu listeyi korur. Gözlem modunda çalışan eski Qwen planlayıcısı ayrı betikte tutuldu.

[Genel test günlüğü](tdrive/outputs/v2/logs/vision_tests) son bekleme eşiği değişikliğinden önce 341 test ve 59 alt testin geçtiğini, 189 uyarı olduğunu gösteriyor. Son değişikliklerden sonra V2’ye özel 29 test geçti. Ölçümlerin kontrolü için aşağıdaki komutlar kullanılabilir.

```bash
.venv/bin/python scripts/v2/vision_report.py
PYTHONPATH=.:src .venv/bin/python scripts/v2/adapt_eval.py
PYTHONPATH=.:src .venv/bin/python -m pytest tests/test_v2*.py -q
```

### Son kontrol • Rota 6

Son duruş eşiği ve iki GPU birlikte validation_rgb grubunda sınandı. Açık rota 489 karede hedefe ulaştı. Yeniden kalkışta 340. adımda hız sıfır ve görsel bekleme etkindi. Araç daha sonra hareket etti, 620. adımda 2,26 m/s hız ve %27,56 ilerlemeyle süre doldu. İki bölüm toplam 1.109 kare, sıfır çarpışma, sıfır şerit olayı ve sıfır 50 ms aşımı verdi. Karar P95 24,73 ms, dünya adımı dahil 26,63 ms, mutlak jerk P95 31,76 m/s³. VLM 20 olay için 9 açık yol ve 11 araç yanıtı verdi. Medyan sonuç yaşı 728 ms. Buradaki doğrulama aynı haritanın ikinci rotasındaki geliştirme tekrarıdır. Bağımsız genelleme sonucu değildir.

## Ek doğrulama ve kamera izleriyle kontrol

Town04 üzerinde 11, 31 ve 41 numaralı rotalarda birleşik profili dokuz kez çalıştırdım. Bu rotalar görsel ayar seçiminde kullanılmadı. Aynı haritadaki geliştirme verileri bağımsız test kümesi sayılmaz. Açık yol denemelerinin üçü de hedefe ulaştı. Görünür yaya koşularında ilerleme %66–71 düzeyinde kaldı. Park etmiş aracın arkasındaki yaya koşularında araç %9 civarında durdu. 5.370 karede temas veya şerit ihlali kaydedilmedi. Karar süresi P95 23,66 ms, dünya adımıyla 25,95 ms oldu. İki karar 50 ms’yi aştı. VLM 94 olayı yorumladı, 12 olay inceleme için işaretlendi. Medyan yanıt yaşı 724 ms olduğundan VLM direksiyon veya fren komutu üretmiyor.

### Deneysel iz profili

19526 portundaki köprüde V2_RGB=tracks ile kamera önündeki öncelikli nesne karar zincirine giriyor. İstemci CARLA aktör listesini karar isteğinden çıkarıyor. Gerçek konum ve hız kayıtları sonradan puanlama için saklanıyor. Kendi aracımızın durumu, rota ve trafik sinyalleri hâlâ simülatörden geliyor. Algılama tam ön görüntü ve kırpmalar üzerinde köprüden önce çalışıyor. Köprüye 4 × 3 önizleme, görüntünün SHA-256 özeti ve simülasyon zamanı gidiyor. Görüntü yaşı sınırı 300 ms. Ham ve filtreli gruplarda sırasıyla 2.355/2.369 ve 1.848/1.860 kare görüntüyle ilişkilendirildi. Saklanan 76 olayın tamamında özgün görüntü özeti doğrulandı. Her karenin ham görüntüsü saklanmadı.

[Araç hareket filtresi](tdrive/src/taudrive/v2/track_filter.py) dünya koordinatlarında iki eksenli sabit hız Kalman modeli kullanıyor. Aynı ölçüm ikinci kez işlenmiyor. Sınıf değişimi, 400 ms üzeri boşluk veya 5 m üzeri konum sıçraması filtreyi sıfırlıyor. Yaya için ilk kayıtta yalnız 26 farklı ölçüm vardı. Hata 2,82’den 2,75 m/s’ye indiği için yayalarda filtreyi açmadım.

| Town04 rota 1, 620 adım | Aynı gözlemlerde hız vektörü ortalama hatası, ham → filtreli (m/s) | Farklı ölçüm sayısı | Ayrı koşularda ilerleme, ham → filtreli |
|---|---:|---:|---:|
| Öndeki aracın freni | 0,718 → 0,181 | 615 | %6,96 → %12,17 |
| Şeride giriş | 0,765 → 0,160 | 616 | %5,71 → %10,29 |
| Yeniden kalkış | 1,220 → 0,362 | 611 | Ham koşu yok → %27,97 |

Hız hatası [filtreli koşuda](tdrive/outputs/v2/filtered_rgb/motion.json) aynı ölçüm anında tek ve aynı sınıftaki aktörle karşılaştırıldı. Kayıttan yeniden hesaplanan filtreli konum ve hızlar çalışan sürümle eşleşti. [İlk koşunun yeniden işlenmesi](tdrive/outputs/v2/traced_rgb/motion.json) farklı bir araç hareketi içerdiğinden hata değerleri farklıdır.

İki ortak senaryonun her sürümünde 1.240 kare var. Mutlak jerk P95 130,44’ten 41,06 m/s³’e, M14 no_reference sayısı 72’den sıfıra indi. Hızın 0,1 m/s altında olduğu kareler 875’ten 935’e çıktı. Üç filtreli koşuda hedefe ulaşan olmadı. 1.860 karede temas, şerit olayı veya 50 ms üstü karar yoktu. Karar P95 23,59 ms, dünya adımı dahil 25,71 ms oldu. Tekrar sayısı düşük ve uzun duruşlar devam ediyor. Varsayılan birleşik profil 19523 portunda kaldı.

### Yeniden çalıştırma

tdrive dizininde köprü ve ayrılmış CARLA sürecini ayrı terminallerde başlatın. Köprü zaten açıksa health yeterli. RELOAD yalnızca bu deney için ayrılan dünyada kullanılmalı.

```bash
bash scripts/v2/tracked.sh serve
bash scripts/v2/tracked.sh health
V2_PORT=26780 bash scripts/v2/sim.sh sim
V2_PORT=26780 RELOAD=Town04 ROUTES=1 bash scripts/v2/tracked.sh run yeni_iz 620 1 v2 lead_brake cut_in lead_resume
PYTHONPATH=.:src .venv/bin/python scripts/v2/filter_eval.py --live
.venv/bin/python scripts/v2/verify_rgb.py filtered_rgb
```

RGB_VELOCITY=raw ile araç filtresi kapatılabilir. Son iki komut arşivdeki filtered_rgb grubunu denetler. [Genel testte](tdrive/outputs/v2/logs/trace_tests) 343 test ve 59 alt test geçti, 189 uyarı kaydedildi. Filtre için eklenen testlerden sonra V2 grubunda 32 test geçti. [Rota tablosu](tdrive/outputs/v2/vision/routes.csv) ve [toplu ölçümler](tdrive/outputs/v2/vision/metrics.json) deney adıyla ayrılıyor.
