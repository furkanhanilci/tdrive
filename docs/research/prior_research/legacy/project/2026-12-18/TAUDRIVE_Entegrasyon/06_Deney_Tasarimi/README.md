# Deney kaydından deney grafiğine

[CARLA senaryoları](C_CARLA.md) · [NAVSIM seçimleri](N_NAVSIM.md) · [Şekil rehberi](G_Grafikler.md) · [Ana deney matrisi](../03_Plan/06_Deneyler.md)

Katalogların aynı adlı CSV sürümleri takip içindir. Senaryolar araştırma tasarımıdır. Harita ve spawn koordinatları ile gerçek log kimlikleri, kurulu veri sürümünde doğrulandıktan sonra doldurulur. tasarim.py katalogları yeniden yazar. Elle yaptığın takip değişikliklerini ayrı kopyada tut.

## 1. CARLA yürütme protokolü

1. CARLA 0.9.15 ve [Bench2Drive](https://github.com/Thinklab-SJTU/Bench2Drive) sürümlerini kilitle. Resmî rotaları, özel olayları ve Robust bozulmalarını ayrı koşu gruplarında çalıştır. Dev10 geliştirme için kullanıldıysa tam küme ile örtüşmesini bildir. Tam listede 220 benzersiz rota kimliğini ve başarısız dönüşleri kontrol et.
2. Özel testlerde haritayı yükle. Başlangıç, olay çizgisi ve bitişi rota yay uzunluğu ile kaydet. Yol, şerit, ego modeli, kamera kalibrasyonu, aktör başlangıç pozları, hava ve trafik seed’ini JSON olarak sakla. Bir referans turla olayın gerçekten oluştuğunu doğrula.
3. [Senkron mod](https://carla.readthedocs.io/en/0.9.15/adv_synchrony_timestep/) için özel pilotta 0,05 s adım önerilir. Dünyayı yalnız bir istemci ilerletsin. Traffic Manager kullanılıyorsa aynı senkron ayarı ve seed’i uygula. Resmî benchmark kendi zaman sözleşmesini korur.
4. Her bölümde GRU, izler, önbellek, sıcak başlangıç ve yetkiyi sıfırla. Gerekli görüntü geçmişini doldur. Olay tetikleyicisini politika çıktısına bakmadan tanımla. Değişen ego hareketi yüzünden gerçekleşmeyen olayı ayrı kaydet.
5. C3, C6 ve C8 ile temel turu al. Kaynak ayrımı için C4 ve C5 ekle. Aynı rota ve ortam seed’ini eşleştir. Başlangıç pilotunda üç ortam seed’iyle varyansı incele. Nihai örnek büyüklüğünü hedef etki ve rota içi bağımlılıkla belirle. Pilot tekrarlarını bağımsız rota sayma.
6. Rota sonu, simülatör hatası, zaman aşımı ve protokolün tanımladığı ihlalleri ayrı bitiş kodlarıyla kaydet. Başarısız turu yeni başarılı turla değiştirme. Yeniden denemeyi aynı ana kimliğe bağla. Bölüm sonunda aktörleri kaldır ve dünya ayarlarını geri yükle.

## 2. NAVSIM yürütme protokolü

1. [Sürümler](https://github.com/autonomousvision/navsim/releases) ve [metrikler](https://github.com/autonomousvision/navsim/blob/main/docs/metrics.md) için yerel kilitli kaynak önceliklidir. Sürüm, split, log, token ve evaluator hash ile manifest oluştur. v1.1 ve v2.1.2 özellik ve metrik önbelleklerini ayır.
2. Resmî temel ajanı çalıştır. Beklenen ve okunan token listelerini karşılaştır. v2 çok aşamalı değerlendirmesinde resmî ilişkilendirme ve ağırlıkları koru. Sahne skorlarının basit ortalamasını resmî sonuç diye yayımlama.
3. Alt küme etiketlerini ayrı analiz tablosunda üret. Gelecek izleri yalnız değerlendirmede kullan. Veri yoksa boş kümenin sayısını sıfır göster, performansı tanımsız bırak. Her alt kümenin toplam içindeki payını ve diğer kümelerle kesişimini kaydet.
4. A ve B için yerel K=1 paritesinden sonra K=2,6,12 havuzlarını üret. Karma havuzda yarı yarıya böl. Aynı aday kimlikleriyle N5–N8 seçimini tekrarla. Eksik üretimi maskele. Resmî skor için protokolün istediği seçilmiş tahmini ver. En iyi aday hesabını ayrı tanı dosyasında tut.
5. Kayıt tabanlı kazanımın kapalı çevrime geçişini karşılaştırırken aynı hipotezin yönünü incele. NAVSIM puanı ile CARLA başarı oranını birbirinden çıkarma. NAVSIM sahne etiketleri ile CARLA olaylarını fiziksel olarak eşlenmiş örnek sayma.

## 3. Veriyi grafiğe dönüştürme

[episodes.csv](episodes.csv) her denemeye bir satır, [events.csv](events.csv) her modül olayına bir satır içerir. Anahtar run_id benzersiz deneme kimliğidir. Ham aday pozlarını ayrıca run_id, frame, candidate_id, t_s, x_m, y_m, yaw_rad ve valid ile uzun formatta sakla. Eksik ölçüyü sıfırla doldurma. Grafik için özet veriyi ayrı dosyada üret.

- **G07** Aynı token ve K için geçerli adayların en yüksek tanı ödülünden seçilen ödülü çıkar. Önce log kümelerini eşleştir. K başına farkı ve boş havuz sayısını göster.
- **G09** [0,1] güven aralığını örneğin 10 eşit kutuya böl. 1 değerini son kutuya al. Her kutuda ortalama güven ve doğru oranını çiz. ECE için mutlak farkları kutu payıyla ağırlıklandır. Boş kutuya çizgi uydurma.
- **G11** Başarıyı önceden tanımlanmış rota paydasıyla raporla. Aynı rota ve seed eşlerini koruyarak rota kümelerini geri koymalı örnekle. Önerilen 2000 tekrarda metriği yeniden hesapla. %2,5 ve %97,5 yüzdeliklerini ver. Bağımsız rota azsa ham noktaları da göster.
- **G15** Olay zamanını sıfırla. Örneğin −2 ile +4 s arasında aynı simülasyon saatinde hız, ivme ve açıklık çiz. Jerk için ardışık ivme farkını gerçek pozitif zaman farkına böl. Kayıp karelerin üzerinden türev alma. En küçük açıklık ile M13, M22 ve uygulama zamanlarını işaretle.
- **G16–17** İlk görünüm, iddia, seçilen aday ve uygulama karelerini frame kimliğiyle dışarı al. Birinci panelde kamera, ikincide aynı ego çerçevesinde BEV, üçüncüde karar izi kullan. Tahminleri kesikli, gerçekleşmiş izi düz çiz. Gerçekleşmiş iz yalnız sonradan eklenir.
- **G24** Her tamamlanmış bölüm için bir maliyet üret. Üst %10 ve %5 kuyrukları ayrı incele. Eşik eşitliklerinde kesirli ağırlık veya önceden tanımlanan CVaR formülünü kullan. Her yeniden örneklemede eşiği yeniden hesapla.
- **G29** C8 ve tek bileşeni kapatılmış varyant arasındaki farkı aynı rotada al. Pozitif yönün hangi metriğe göre iyi olduğunu yaz. Birimleri farklı sonuçları ayrı panellere koy.

## 4. Grafik dışa aktarımı

Python ortamında pandas ve matplotlib gerekir. [plot_input.csv](plot_input.csv) başlığını her şekil için yeni bir CSV’ye kopyala. Her satır bir çizim noktasıdır. figure, protocol, xlabel, ylabel ve kind dosya içinde sabit kalır. series yöntem adıdır. order seri içinde benzersiz çizim sırasıdır. x ve y sayısaldır. point için low ve high güven sınırlarıdır. Diğer türlerde iki sütunu kaldır. Özet verileri önceden hesapla.

```bash
python plot.py G07.csv
```

[plot.py](plot.py) line, point, scatter ve bev türlerini PDF, SVG ve 300 dpi PNG olarak üretir. Matris, kamera montajı, mimari şema ve özel çok panelli şekiller için katalogdaki tariflere göre ayrıca çizim gerekir. Betik resmî skor veya güven aralığı hesaplamaz.

## 5. Grafiklerin son kontrolü

Şekil dosyasına G kodu, veri sürümü ve koşu özeti ekle. Ham veri, seçim filtresi, hesap kodu, özet CSV, vektör çıktı ve açıklamayı aynı klasörde tut. Açıklama kalıbı “Şekil X. [Yöntemlerin] [sürüm ve alt küme] üzerinde [ölçü ve birim] karşılaştırması. Noktalar [özet], çubuklar [aralık yöntemi]. n=[bağımsız birim]. [Yüksek/düşük] değer tercih edilir.” Ana metinde etki büyüklüğü, belirsizlik ve olumsuz örneği birlikte tartış. En iyi sonucu seçmek yerine önceden belirlenen medyan, başarısız ve kritik vakayı göster. Tablodaki sayılarla şekil kaynağını eşleştir.

## E18 · Mimari karşılaştırma akışı

Önce E18_methods ile uygunluğu doğrula. E18_runs içine deneme başına, E18_decisions içine kare başına bir satır yaz. run_id ile birleştir. Çıktıları E18_figures içinde kaydet. Varsayılan E18-A, G32 için E18-B, G34 için E18-C kullan. Ek protokol panellerini ayrı sakla.

[E18_decisions.csv](../06_Deney_Tasarimi/E18_decisions.csv) · [E18_figures.csv](../06_Deney_Tasarimi/E18_figures.csv) · [E18_methods.csv](../06_Deney_Tasarimi/E18_methods.csv) · [E18_runs.csv](../06_Deney_Tasarimi/E18_runs.csv)


## Sistem dizini ve kıyas kapsamı

RQ10 • Sensör erişimi ve takip kontrolü eşlendiğinde hangi farklar korunuyor? Pilot öncesinde on sistemi kaydet. G11, C3–C8 kıyasını korur. G29, τDRIVE içindeki bileşenlerin katkısını ayırır.

| ID | Sistem | Entegrasyon kontrolü |
| --- | --- | --- |
| C1 | BehaviorAgent | Simülatör ayrıcalıklarını kaydet |
| AW | Autoware Classic | Tam sistemi ve harita köprüsünü yükle |
| TF | TransFuser | Sensör dizilimi ve ağırlıkları sınama |
| C10 | UniAD | Özgün planlama başlığını koru |
| VAD | VAD | Vektör harita girdilerini doğrula |
| AE | AutoE2E | Etkin başlık ve zaman ızgarasını denetle |
| C9 | SimLingo | Yol yoksa doğal komutu koru |
| C4 | Qwen-Drive | Akış örneklerini seçimden önce al |
| C5 | ReCogDrive | Difüzyon örneklerini seçimden önce al |
| C8 | τDRIVE | M13, M22 ve M15’i ayrı kaydet |

C3 klasik planlama referansıdır. AW için tam Autoware Classic çalıştırılır. N9, KITScenes kapsamındadır. AE ayrı bir CARLA uyarlamasıdır. N2 ve TF de ayrı kaydedilir.

Her adaptör için sürümü, ağırlıkları, başlatma komutunu, kalibrasyonu ve özgün örneğin tekrarını sakla. Eksik dosyayı veya desteklenmeyen çıktıyı belirt. Çalıştırılamayan yönteme puan verme.

## E18 • Üç karşılaştırma protokolü

### E18-A   Doğal sistem

Ajanı kendi kontrolcüsüyle çalıştır. Kullanılan kameraları, LiDAR, harita, konumlama ve simülatör erişimini kaydet. Rota, desteklenen araç modeli, hava, trafik tohumu ve bitiş kurallarını eşleştir. G31’i sistem düzeyinde yorumla.

### E18-B   Eşlenmiş girdiler

Gerçekte tüketilen verileri esas al. Görüşleri, geçmişi, kalibrasyonu, rota ipuçlarını ve harita erişimini eşleştir. Ayrıcalıklı girdileri ayrı gruplandır. G32’de AW, UniAD ve τDRIVE birer temsilcidir. Tek ajanla bütün mimari ailesine sonuç genellenemez.

### E18-C   Ortak NMPC

Zaman damgalı pozları kontrol öncesinde al. Güncel ego çerçevesine dönüştür, eksik desteği maskele ve M13 ile denetle. M14 ayarlarını, M22 süre sınırını ve M15 komut dönüşümünü sabitle. Doğrudan komut üretenleri A’da tut. G34’te uyarlamaları açıkça belirt.

İki üretici için eşit aday sayısı ve eşit hesap bütçesini ayrı dene. Eşit K aynı gecikmeyi garanti etmez.

## CARLA • Uygulama ve veri kalitesi

### 01   Eşlenmiş koşu hazırla

Değerlendirmeden önce rota listesini sabitle. Protokol, harita, rota, senaryo, hava ve trafik tohumunu eşleştir. Eğitim tohumunu ayrı kaydet. Her denemeye kimlik ver ve tekrarları bağla. Çöken koşuyu başarılı tekrarla değiştirme.

### 02   Köprüyü doğrula

AW için harita hizasını, zaman eşlemesini, konumlamayı ve komut işaretlerini düz yol, viraj ve duruşta denetle. Öğrenilmiş ajanlarda aynı girdiyi uyarlamadan önce ve sonra karşılaştır. İlk farkı kaydet. Uyumsuz yöntemi ilgili panelden çıkar.

### 03   Bölümü kaydet

M16 gözlem ve kuyruk sürelerini kaydeder. M17 gözlem, öneri, yetki ve uygulamayı bağlar. M18 kararı tekrarlar. M19 puanlar ve M20 eşleşmeyi denetler. Resmî rotaları, özel olayları ve gerçekleşmeyen tetikleri ayır.

### 04   Platform sınırlarını koru

NAVSIM v1.1 ve v2.1.2 için özgün değerlendiricileriyle ayrı paneller kullan. PDMS, EPDMS, KITScenes ve CARLA sürüş skorlarını birleştirme. Başarıyla birlikte mesafeyi ve başarısız koşuları bildir.

## Sonuçlar ve kabul ölçütleri

Her protokol ve yöntem için ayrı satır aç. Sayıları, etki büyüklüğünü ve belirsizliği bildir. Atlas yalnızca sentetik örnekler içerir.

| ID | Çıktı | Kabul kaydı |
| --- | --- | --- |
| T15 | G31–G34 | Sistem skorları, protokol ve kontrolcü |
| T16 | G35–G39 | Mesafe, konfor ve olay sayıları |
| T17 | G40–G42 | Gecikme, sınır ve yeni haritalar |
| T18 | G43–G45 | Hata, karar izi ve senaryo paydaları |

G33 ve G45 • Aynı eşlenmiş olayları kullan. τDRIVE başarısından AW başarısını yüzde puan olarak çıkar. Gerçekleşmeyen tetikleri bildir. Boş hücrede tahmin verme.

G35–G42 • Toplam çarpışmayı 100 ile çarpıp toplam kilometreye böl. Sıfır mesafeyi tanımsız bırak. Jerk hesabında ardışık geçerli zamanları kullan. Başka bir nokta, bir ölçüyü iyileştirip diğerini kötüleştirmiyorsa incelenen nokta Pareto sınırının dışında kalır.

G43–G44 • Her başarısızlığa tek ana neden ata. İz bulunabilirliği, kanıt bağlantısı ve karar tekrarını ayrı denetle. İnsan kavrayışını G28’de tut.

Eşlenmiş rota kümelerini 2.000 kez geri koymalı örnekle. Her ölçüyü yeniden hesapla ve %2,5 ile %97,5 yüzdeliklerini ver. Başarısız koşuları koru. Küçük örneklerde ham çiftleri de göster.

