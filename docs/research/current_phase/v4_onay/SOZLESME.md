# τDRIVE V4-Astra • Mimari karar ve bağlantı sözleşmesi

29 Aralık 2026 · CARLA 0.9.15 · Onaya sunulan tasarım

[Beş şema ve sekiz katmanlık atlas](V4-Astra.pdf) · [Etkileşimli bağlantılar](atlas.html) · [Makine tarafından okunabilir tablo](baglantilar.csv) · [Ana dosya](README.md)

**Kapsam kararı.** M00–M38’in 39 işlevi ile 29 alt bileşen, arabirim ve ortam sınırı birlikte tasarlanmıştır. Şemadaki her kutu bir işlevi veya veri sınırını temsil eder. Her işlevin ayrı süreçte çalışması gerekmez. Bu belgedeki görevler V4 için zorunludur. Kanıt sütunları geçmişe aittir. Deney alternatifleri ve karşılaştırma kolları da korunur. Hiçbir kapatma deneyi normal sürüş profiline taşınmaz.

**Yetki kararı.** M24 hangi manevranın uygun olabileceğini, M35 hangi uzman bilgisinin hangi bağlamda güvenilir olduğunu, M11 hangi somut yörüngenin izleneceğini belirler. M13 uygunluk denetimini, M22 tek kullanım yetkisini, M15 teslimi üstlenir. Bu ayrımın test edilebilir sonucu şudur. Normal bir uygulama alındısından geriye gidildiğinde tam bir M11 seçimine, o adayın ham üretimine ve kullandığı gözlemlere ulaşmak zorunludur.

## 1 • Önceki çalışmaları yeniden okuyunca ne değişti?

[24 V1 kartı](../../../../../TAUDRIVE_Entegrasyon/04_Moduller/README.md), [39 satırlık entegrasyon matrisi](../../../../../tdrive/outputs/v1_1_optimized/reuse/integration_matrix.csv), [Neon denetimi](../../../../../neon_full_audit_report.md), [Carbon denetimi](../../../../../carbon_full_audit_report.md), [V2 tasarımı](../../../../../TAUDRIVE_V2.md), [urban_v2 sonuçları](../../../../../urban_v2/SONUCLAR.md) ve [pilot kaynakları](../../../../src/) ayrı dönemler olarak ele alındı. Geçmişin [kopya envanterinde](../../../../manifests/prior.csv) 239 araştırma, 873 denetim, 3.407 aksiyon ve 50 test kaydı var. Sayılar bağımsız deney adedi değildir. Önceki [53 koruma maddesi](KORUMA.md), [V1 depo listesi](v1_depolar.csv), [67 kaynak yolu](v1_kaynaklar.csv) ve [modül envanteri](ENVANTER.md) bu kararın ekleridir.

Yerel Git geçmişi V1.1 ve urban_v2 arşivlerinden sonra be26abe, ed2dd5b ve c249c40 pilotlarını içeriyor. Çalışma ağacında sonraki değişiklikler de var. Çalışma ağacındaki kodun tamamının bu kayıtları ürettiğini varsaymıyorum. Ayrı bir ad taramasında tdrive içindeki src, scripts, workers, V1.1 denetim kopyası, urban_v2 ve thesis_v3 içindeki src ve scripts altında sırasıyla 61, 74, 9, 136, 972, 14 ve 34 Python dosya yolu tarandı. Kopyalar dahil 1.300 yolda SAM2, FastSAM, EfficientTAM, segment_anything, mask_id, WoTE ve world_model adlarıyla doğrudan eşleşme çıkmadı. Farklı adlar, dış süreçler ve arşivler nedeniyle bu tek başına yokluk kanıtı sayılmaz. Asıl kontrol çağıran, tüketen ve uygulanan komut zinciridir.

[Ham koşu bazında yeniden sayım](pilot_izleri.csv) pilot1, pilot2, loo1, trial2 ve trial3 altındaki 36 sıkıştırılmış kayıttan 14.974 karar içerir. Her satırda dosya yolu ve SHA-256 var. Kısmi, farklı kol ve kapatma koşuları da sayıldı. Bir zamanlama alanı çağrı izidir. İlgili ölçümün dolu, doğru ve etkili olduğunu tek başına göstermez.

| Kayıt veya önceki bulgu | V4 için bağlayıcı sonuç |
|---|---|
| [Girdi](../../../../scripts/sensors.py) ve [istemci](../../../../scripts/run.py) altı RGB ile radar iletiyor. [Görsel işçi](../../../../src/vision.py) ön görüntü, [semantik istek](../../../../src/semantic.py) bir veya üç görüntü, [beyin](../../../../scripts/brain.py) iki soruda ilk görüntüyü kullanıyor. [BEV](../../../../src/mapfree.py) radar ve izden oluşuyor. 14.584 karede bev zaman alanı var. | Her görüş için hücre, iz ve aday düzeyinde kaynak kanıtı tutulacak. Sağlık denetimi ile füzyon ayrı sınanacak. |
| SSDLite 9.955, RT-DETR 5.019 kare. Birlikte zaman kaydı 0. [Seçim kodu](../../../../src/drive_service.py) iki ayrı yol kurmuş. [48 statik karede](../../../../reports/benchmarks/photo_perception.csv) radarlı küçük eşleştirme deneyi tek ölçek, üç ölçek, RT-DETR ve birleşim için yaya grubunda 0, 2, 5, 5 / 6 ve van grubunda 4, 8, 12, 12 / 12 verdi. | Bu sınıf ve yatay izdüşüm deneyi AP ölçmüyor. Birleştirmenin ek getirisi burada kanıtlanmadı. Uzak, küçük, yan ve kesilmiş hedef dilimlerinde ortak algılayıcı sınavı gerekli. |
| [Depth deneyi](../../../../scripts/experts.py) 48 görüntüde kutu merkezi çevresini ölçmüş. [Fotoğraf analizi](../../../../scripts/photometry.py) kutuyu alırken ek derinlik değerini atıyor. | Kutu eşleşme tablosu, radar destekli metrik derinlik başarısı olarak kullanılamaz. Füzyon öncesi ve sonrası aynı yüzeyde hata gerekir. |
| [M05](../../../../../urban_v2/policy.py) beş ufuk üretiyor. Eski hazard_prob_0_4s özeti probs[:3] kullanıyor. Ağırlık yüklenemediğinde CLEAR_FLOWING dönen yol var. | Beş ufuk tek tek tüketilir. Eksik model veya ufuk için geçersiz işareti verilir. Eksiklik düşük risk üretemez. |
| M03 iki soru için ayrı ayrı 1.260 çağrı izi, M08 için 1.261 çağrı izi ve 118 dit eylem etiketi var. 1.237 karede kayıtlı semantik yaş 450 ms. [Pilot seçici](../../../../src/planner.py) yörüngeyi iki sayıya indirmiş. | Çağrı adedi ile eylem adedinin paydaları farklı. Pilot etiketi V4 RL kullanımı anlamına gelmez. Gözlem yaşı ile çıkarım zamanı ayrı, tüm aday geometrisi korunacak. |
| [M32 deneyi](../../../../reports/benchmarks/temperature.csv) 24 kalibrasyon, 24 doğrulama örneği. T=0,75’te doğrulama Brier 0,182593, T=1’de 0,234771. İkisinde de 23/24 doğru. | Sınıf doğruluğu ve güven kalitesi farklı. Bu sıcaklık M26 temas riskine veya başka VLM’ye doğrudan taşınmaz. |
| [Eski çıkış](../../../../src/control.py) saat olarak çevrim açılışını döndürüyor. 14.799 kayıtta issued ve written eşit. 14.974 kayıtta ratio alanı 3. İstemci uygulamayı kendisi yapıyor. | Eşit zaman damgaları sıfır gerçek gecikme kanıtı olamaz. Stok otomatik MKZ sınavı, gerçek teslim saati, bağımsız dönüş kaydı ve dış yazım testi gerekli. |
| Eski Carbon P-ARCH-01/02 ve Neon denetimleri yetkilendirme sonrası değişiklik, seçili yanal referansın kaybı ve ayrıcalıklı bilgi riskini bildirmiş. | Onaylanan komut ile teslim edilen baytların eşitliği, M11→M14 yanal iz korunumu ve hakemden bağımsızlık ayrı regresyonlar. Eski bulgunun bugünkü pilotta sürdüğü varsayılmıyor. |

## 2 • Çevresel algının zorunlu bağlantıları

**M00 → M01 → M23.** Her kamera için kimlik, çözünürlük, renk sırası, görüş açısı, iç ve dış kalibrasyon sürümü, kare ve yakalama zamanı doğrulanır. M16 kuyruk ve üretim kimliğini tutar. M23 yakalama anındaki ego pozundan karar anına dönüşüm üretir. Hareketli izler kendi hareket ve kovaryanslarıyla taşınır. Yeniden izdüşüm yeni ölçüm sayılmaz. Tekrarlanan piksel özeti hareket beklenirken, ego ve komşu akışlarla karşılaştırılır. Duran sahne yalnız aynı görüntü nedeniyle arıza sayılmaz. Eksik kamera tam profilin geçerliliğini bozar. Kaybolmuş görüntü önceki kareyle doldurulmaz.

### 2.1 • Çift kamera ve çevresel BEV

[Pilot düzeninde](../../../../scripts/rig.py) ön 960×540, diğerleri 384×216, yatay görüş 70°. Yaw sırası 0°, −55°, +55°, 180°, −110°, +110°. [NAVSIM düzeninde](../../../../../tdrive/scripts/v2/surround.py) dördüncü kamera sol arkadır. Veri sırasıyla taşıma arka yönleri karıştırabilir. [Eski stereo düzeneği](../../../../../tdrive/scripts/v2/stereo_probe.py) altı kameranın geometrisinden ayrıdır.

Aynı optik merkez varsayımıyla komşu yönler arasında dört bölgede 15° ortak açı, arka kamera ile iki arka yan arasında ise 0° ortak açı bulunuyor. Bu hesap gerçek yakın alan kapsaması değildir. Ayrı konum, eğim, gövde ve örtülme için üç boyutlu görüş hacmi testi gerekir. Bu nedenle eşleşebilir çiftlerde epipolar tutarlılık ve paralaks aranır. Ortak görüşü olmayan hücreye stereo mesafe uydurulmaz. Tekil görüşler de metrik derinlik ve belirsizlikle aynı BEV’e katılır. [BEVFormer](https://github.com/fundamentalvision/BEVFormer) çoklu görünüm ve zamansal birikim için kıyas çizgisidir. Yerel kalibrasyon aktarımı ayrıca sınanır.

BEV hücresi konum, yükseklik aralığı, doluluk olasılığı, hız dağılımı, görünürlük, altı bitlik kamera kaynak maskesi, ölçüm zamanı, iz anahtarı ve belirsizlik taşır. Ön radar görüşü dışındaki hücrede radar yokluğu serbest yol kanıtı olamaz. M31 ışın başına ilk güvenilir yüzeyi ve arkasındaki bilinmeyen hacmi ayırır. M30 bu sınırdan çıkabilecek olası aktörleri hipotez olarak taşır. M09 ortak ön ekli geçiş ve fren dalları üretir. M13 kalan mesafede frenlenebilirliği denetler.

**Kanıt.** [50 NAVSIM kaydında](../../../../../tdrive/outputs/v2/surround.json) 35 m içindeki 2.023 merkezden üç görüntüye 1.009, altı görüntüye 1.876 merkez izdüşmüş. Gerçek görünürlük, tespit ve BEV IoU ayrı ölçülür. V4’te her kameranın tek başına gördüğü olay, çift eşleme hatası, hücre kaynağı, yakın araçta çift sayım ve aynı sahnedeki karar etkisi kaydedilir. Kaldırma testi her kamera için ayrı etiketli deneydir.

### 2.2 • SAM 2 ve açık sözlük

M02 aynı zamanlı RT-DETR ve üç ölçekli SSDLite önerilerini tek görüntü koordinatına geri taşır. Sınıf, örtüşme ve derinlik uyumuyla eşler. Bir minibüsün yanındaki yaya yalnızca yüksek kutu örtüşmesi nedeniyle silinmez. Açık sözlük gerektiren sınıfı metne bağlama işi [Grounding DINO ve Grounded SAM 2](https://github.com/IDEA-Research/Grounded-SAM-2) yolundadır. [SAM 2](https://github.com/facebookresearch/sam2) kutu veya nokta istemiyle piksel desteğini zaman içinde taşır. Bir bölgenin yeniden incelenmesi yeni bir gözlem gerektirir. Doğrulanmamış bir kelime yeni doğrulanmış nesne oluşturamaz.

[FastSAM](https://github.com/CASIA-IVA-Lab/FastSAM) görüntü maskesi, [EfficientTAM](https://github.com/yformer/EfficientTAM) zamansal maske takibi için ayrı kıyaslardır. SAM 2 ana roldedir. Kaynak baskısı modelin sessizce değişmesine yol açmaz. Maske IoU, sınır F skoru, ince yaya kaybı, örtülme sonrası toparlanma, kart başına tepe bellek ve P95 birlikte ölçülür.

### 2.3 • Mask-ID, MOT ve radar

MOT küresel iz sahibidir. Kalıcı anahtar bölüm, iz numarası ve kimlik neslidir. Her görüntü maskesi ayrıca kamera, kare ve yerel maske kimliği taşır. Önceki iz yeni zamana taşınır. Güncel kutu, maske içinde [Depth Anything V2 Metric](https://github.com/DepthAnything/Depth-Anything-V2/tree/main/metric_depth) yüzeyi, uyumlu radar kümesi ve Doppler ortak koordinatta eşlenir. Sonra MOT tek güncelleme yapar ve maskelerin küresel bağlantısı kesinleşir. Bir izin farklı kameralarda birden fazla maskesi olabilir. Tek maske aynı anda iki kesin küresel ize yazılamaz.

[vision_fix](../../../../../urban_v2/vision_fix.py) için radarın sözlükte son veya ilk geldiği anahtar permütasyonlarında aynı kamera güncellemesi aranır. Sınıf çatışması, bölünme, birleşme, geçici örtülme ve geri dönme ayrı olaylardır. Kimlik şüpheliyse birleştirme ertelenir, doluluk ihtimali korunur. Yeniden kullanılan ID, eski SAM belleği veya eski M03 iddiasını devralamaz. [TrackEval](https://github.com/JonathonLuiten/TrackEval) ile HOTA, AssA ve IDF1 yanında kimlik sıçraması, yetim maske, çift güncelleme, yanlış sınıf aktarımı ve kamera değişimindeki kopma raporlanır.

### 2.4 • Haritasız yol ve ışık

Sürüş alanı ve şerit maskesi, IPM, M23 ile taşınan kısa koridor geçmişi ve seyrek hedef kavşakta birlikte kullanılır. Çizgi kaybolduğunda belirsizlik artar. Aday bir yol kendi geçerliliğine tek başına kanıt sağlayamaz. Önceki UniAD-Tiny ve trafik ışığı ONNX bağdaştırıcıları ile TwinLiteNet+ ve YOLOPv2 karşılaştırma envanterinde kalır. Yüksek çözünürlüklü bölge, gövde, renk, zamansal oy, şerit ile bağlantı ve duruş çizgisi ayrı nesnelerdir. [ATLAS](https://arxiv.org/abs/2504.19722) ile karşılaştırılacak. [Pilotun](../../../../src/heads.py) sabit 24 m varsayımı genel mesafe ölçümü kabul edilmez. Kendi şeridi kırmızı ve komşu yeşil durumuyla tersi, sarı geçişi ve 40–60 m ilk güvenilir tespit ayrı sınanır. Kırmızı çizgi ihlalini bağımsız hakem sayar. Fiziksel LiDAR, önceden çıkarılmış bulut, yoğun rota, aktör listesi, gerçek ışık API’si ve instance maskesi sürüş sürecine girmez.

## 3 • Öğrenilmiş planlamanın değişmezleri

### 3.1 • Niyet, doğrulama, kalibrasyon ve OOD

M03, aynı sahnenin zamanlı görüntülerinden park veya kuyruk ayrımı, yaya yönelimi, kesme, kavşak ışığı ve etkileşim niyeti çıkarır. Mevcut InternVL, Qwen ve [Gemma 4 E2B/E4B](https://ai.google.dev/gemma/docs/core/model_card_4) eşli kıyas adayları. Bu aşamada model kazananı ilan edilmedi. M04 çıktısı iddia, nesne anahtarı, bölge, yön, tahmin ufku, kaynak görüntü, kanıt ve geçerlilik taşır. M05 güncel iz geçmişinden her ufuk için dağılım verir. M03 ile M05 ortak öğretmen bilgisine dayanıyorsa aynı iddiayı iki bağımsız oy saymayız.

M32 kaynağa, ufka ve olay tipine göre kalibrasyon uygular. Brier, NLL ve ECE yalnız sonuç etiketi geldiğinde hesaplanır. M33 görüntü kayması, sensör arızası ve uzman çatışmasını ayrı kodlarla M06, M24, M35 ve Guardian’a taşır. OOD uyarısı haklı bir kırmızı ışığı kaldıramaz. M06, kapalı görüşte OPEN iddiasını CONFLICT, desteksiz niyeti HIGH_UNCERTAINTY, zaman ve iz uyumlu iddiayı VERIFIED olarak işaretler. Bayat veya gelmeyen veri ayrıca işaretlenir. Doğrulanmış yaya niyeti M24’ün seçeneğini, M09’un fren dalını, M26’nın geleceklerini ve M10’un riskini değiştirebilir.

### 3.2 • M24, M34 ve M35 birbirinin yerine geçmez

| İşlev | Verdiği karar | Sınırı |
|---|---|---|
| M24 öğrenilmiş üst politika | Takip, yol verme, gözlem, geçiş, yeniden katılım gibi seçenek ve sonlandırma olasılığı | Şerit yetkisi veya pedal vermez. Öğrenilmiş yönetici ve sonlandırma kanıtı olmadan HRL iddiası kurulmaz. [Hybrid Options](https://arxiv.org/abs/2510.24674) karşılaştırma dayanağıdır. |
| M34 toparlanma | Duruş nedenini saklar. Yeni görüş, açılan ışık, hareket eden ön araç ve güvenilir boşlukla M24’ten yeniden karar ister | Süre geçtiği için hareket emri vermez. Yeniden kalkış yeni bir M11 ve M13 kararı gerektirir. |
| M35 uzman yönlendirme | Uzmanların sahneye göre güvenini, sorgu sırasını ve ek örnek payını üretir. M10’a kaynak kalitesi verir | Flow, DiT veya geometriyi kapatamaz. Çıktısı M11 sonrasında kazananı değiştiremez. CaRL ve Think2Drive gibi harici öğretmenlerin ayrıcalıklı girdileri sürüşe aktarılmaz. |

### 3.3 • Üç paralel üretici, iki olası devam

[Flow](https://github.com/QwenLM/Qwen-Drive-1.0), [ReCogDrive](https://github.com/xiaomi-research/recogdrive) ve bağımsız geometri aynı sahne kimliğini taşır. Kendi doğal kamera sayıları, ön işlemleri ve zaman ızgaraları korunur. Yan ve arka kanıtı kabul etmeyen hazır modele kanallar zorla eklenmez. O kanıtlar ortak BEV, M30, M26 ve M10 yoluyla seçime girer. M09 her özgün çıktıyı saklar. Dört saniyede 40 gelecek pozuna dönüşümde gerçek zaman desteğini, yaw açısını, hız, eğrilik ve interpolasyon hatasını izler. M25 kesin zamansal, kinematik ve çarpışma ihlallerini gerekçeli maskeler. Salt epistemik belirsizlikte bütün bir aileyi silmez.

Görüş kısıtlıysa aday, ortak poz, hız ve ivme öneki ile iki devam içerir. Birinde yol görünür ve açık kalır, diğerinde tehlike belirir ve güvenli duruş gerekir. Ayrışma anı yeni kanıtın alınabileceği zaman ile frenleme payına bağlıdır. Aynı hareketi çok kez örneklemek daha fazla oy getirmez. Seçim oranı kotası yoktur. Geometrik aday gerçekten kazanabilir.

### 3.4 • Kritik 4 · M30, M26 ve GTRS

M30 gözlenen aktörlerin geçmişinden olası yörüngeler, karışım olasılıkları ve görünmeyen bölgeden çıkış hipotezleri üretir. [FIERY](https://github.com/wayveai/fiery) çoklu kamera ve gelecek işgali için kıyas kaynağıdır. M26’nın ilk adımı ortak sahne geçmişini bir kez kodlamaktır. M09 ve M25 sonrasında her geçerli ego adayının iki devamı ayrı ileri sarılır. Çıktı aday, dal, gelecek zamanı ve örnek bazında doluluk olasılığı, aktör tepkisi, ayak iziyle temas riski ve belirsizliktir.

[WoTE](https://arxiv.org/abs/2504.01941) öğrenilmiş BEV değerlendirmesi, [GTRS](https://github.com/NVlabs/GTRS) farklı adayların skorlanması için incelendi. Bir modelin kendi sabit adayları için puan vermesi, harici her yörüngeye koşullanabildiğini göstermez. GTRS ayrı öğretmen olarak kalır. M26 tarafından ölçülmüş aynı risk ikinci kez bağımsız kanıt gibi çarpılmaz.

**Ayırt edici sınama.** Aynı sahnede fren, devam ve yanal kaçınma adaylarını değiştir. Tahminleri önce ortak dünya koordinatına getir, ego gövdesini hariç tut. Salt bakış açısı değişimi veya aynı doluluk üstünde farklı ego izi etkileşimli dünya modeli kanıtı değildir. Etkileşimsiz sahnede gereksiz değişim, tepkili aktörde gerçek karşılıklı değişim sınanır. Gerçekleştirilmeyen gelecekler için eşli CARLA dalı yoksa yalnız tahmin duyarlılığı raporlanır. Görünürlük maskeli gelecek IoU, temas Brier, kaçan tehlike, M11 seçim kaybı ve kapalı çevrim katkısı gerekir.

### 3.5 • M10 → M11 → M12 → M27

M10 uygulanabilir her aday için M26, M30, M06, M35, öğretmen alt skorları ve kontrol edilebilirlik özelliklerini aynı kimlikte birleştirir. CVaR için kayıp dağılımı, örnek olasılıkları, kuyruk düzeyi ve eğitim maliyeti ayrıdır. Belirsizlik seçenek ve risk girdilerini koşullandırır. Sabit bir ceza katsayısıyla elle ikinci sıralama yasaktır. M11’in eski 10 özellikli ağırlığına anlamı değişmiş sütunlar yazılmaz. Gerekirse donuk gövde üstünde sınırlı uyarlayıcı ve başlık damıtılır. Yönetici, aday kodlayıcı ve seçici ayrı sürümlenir. Sıfırdan eğitim yok.

M11 geçerli aday kimliğini seçer. M12’nin tek veri girişi M11’in seçim kaydıdır. Bu kayıt değişmez ham referansı, aday kimliğini, sahne sürümünü ve içerik özetini taşır. M12’nin M09 havuzundan başka bir aday okuma yetkisi yoktur. M12 sadece bu adayın sınırlı artığını, M27 aynı manevranın uygulanabilir zaman profilini üretir. Değişiklik beklenen etkileşimi veya kontingensi önekini değiştiriyorsa yeniden değerlendirme zorunludur. M13 salt düzeltmeyi reddederse ham aday kontrol edilir. Aday reddedilirse aynı GRU ön durumundan yeni maskeyle M11 tekrar çağrılır. En fazla bir durum ilerlemesi kayda geçer. Boş maske veya −1 indeks geçerli aday oluşturmaz.

**Kayıp üretici.** VLM zaman aşımı M07 veya M08’i iptal etmez. Kaynak kaybı görünür bir arızadır. Eski önek ancak süre, kalan ufuk, ego hizası ve yeniden doğrulama geçerliyse izlenebilir. Yalnız geometri kalmışsa olağan tam sürüş yetkisi yoktur. Geçerli plan bulunamazsa asgari risk duruşu ve başarısızlık kaydı gerekir. Acil fren bu işlemlerin bitişini beklemez.

## 4 • Fiziksel takip ve yetki sınırı

M29 gerçekleşen komut ile bir sonraki sensör yanıtını eşler. MKZ başlangıcı 1.696 kg ve 2,86047 m. Kütle, sürtünme, lastik rijitliği, pedal kazancı ve gecikme aynı gözlemle birbirinden ayrıştırılamıyorsa güvenilir alt küme güncellenir. Yetersiz uyarımda son güvenilir değer ve artan belirsizlik korunur. M25, M27, M13 ve M14 aynı sürümü kullanır. M28 modelin etkisini takip komutu ve kalibrasyon yoluyla alır. Fizik zarfı otomatik genişletilemez.

M13 seçilen referansı taktik QP, araç ayak izi, durma mesafesi, tutunma ve yol açısından sınar. M14-A [TUM-CONTROL](https://github.com/bzarr/TUM-CONTROL) esinli yanal NMPC, M14-B boyuna MPC ve M14-C ortak sürtünme ve iz kontrolüdür. M28 işaretli pedal, ters harita, PI, anti-windup ve vites olayında integratör koruması uygular. Gerçek başlangıç ivmesi kaydedilir. Çözücüde ilk durum uyumsuzluğu raporlu gevşetmeyle ele alınır, ölçüm kırpılmaz. Stok şanzımanda 2, 4, 6, 8, 10, 12 ve 14 m/s ölçümleri, ilk kalkış, vites ±3 kare, 2–4 m/s fren, 6 m/s gaz, 14 m/s direksiyon ve fren bırakma ayrı denetlenir.

Son M13 denetimi doyuma uğramış gerçek komutu da ileri simüle eder. Bağımsız fren, taze kinematik ve mevcut tehlike kanıtlarıyla asenkron AI, M26 veya QP beklemeden yönlendiriciyi kesebilir. Acil frende normal konfor sınırlaması uygulanmaz. **Her durumda yönlendirici → M22 → M15 → CARLA** geçerlidir. M22 çevrim, tek kullanımlık izin, sahip, son geçerlilik ve değişmez komut özetini bağlar. M15 uygulama alındısı verir. NPC süreçleri ego komutu veremez. Yetkilendirme sonrası gaz, fren, oran veya direksiyon mutasyonu yasaktır.

## 5 • Yürütme, kayıt ve bilimsel doğrulama

- **M16.** İki ayrı zaman çizelgesi tutulur. Sabit 50 ms fizik adımında algoritmik sonuç ile asenkron duvar saati sınavı ayrı raporlanır. M03 için 1–2 Hz veya olay tetiklemesi hedeflenir. M07 ve M08 kendi iş kuyruklarında çalışır. Her tüketicide bölüm, epoch, gen_id, kaynak kare, yakalama anı, model ve koordinat sürümü, ttl_ms ve anlamlı sahne değişimi kontrol edilir. Süresi dolan paket STALE_DROP olur. Tekrar okuma yaşı sıfırlamaz. Eski [model süreleri](model_sureleri.csv) farklı kapsam ölçtüğü için uçtan uca karşılaştırma sayılmaz.
- **Donanım.** Başlangıç deneyi GPU 0’da Flow ve VLM, GPU 1’de DiT ve algı, CPU’da politika ve deterministik kontrol. M26, SAM ve derinlik için ayrı ve birleşik tepe bellek deneyinden sonra yerleşim kesinleşir. Her A5000’in kendi 24 GB sınırı vardır. CARLA ve diğer süreçler de hesaba katılır. IPC soketi, son geçerli iş kuyruğu, CUDA Graphs, CasADi, acados, Cython ve derlenmiş direksiyon yollarında kaynak eşliği sınanır. M14/M13/M22/M15 P95 ≤25 ms hedefi, sensörden komuta toplam süre, asenkron tam yanıt, uygun modellerde TTFT, bilgi yaşı, kaçırılan periyot, P50/P95/P99/Max, RTF ve tepe VRAM ayrı kaydedilir.
- **M17–M21.** Ölçüm → iz → iddia → aday → özellik → RL seçimi → kontrol referansı → doğrulanmış komut → alındı → fizik zinciri saklanır. M18 aynı ön bellek, girdi ve tohumla tek değişkeni değiştirir. M19 eşli kapalı çevrim etkisini ölçer. M20 klasik, çekirdek, tam ve V1.1 kollarını aynı MAP_FREE koşulunda karşılaştırır. M21 karar ve aday damıtmasında yalnız geliştirme bölümünü kullanır.
- **M36–M38.** Senaryo, gerçek olay doğrulama, Pareto ve regresyon hattı sürüş sonrasında değerlendirme yapar. M36 uyaranı önceden kurar. M37 güvenlik ve bütünlüğü koruyan geliştirme ayarlarını seçer. M38 yeni sürümü değerlendirir. Hiçbiri uygulanan komutu değiştiremez. Canlı kararı etkileyen tüm uzmanlar için aynı girişte 10⁻⁶ ve 0,01 eşikleriyle müdahale, ayrıca eşli kapalı çevrim çıkarma testi gerekir. Hakem ve kayıt modülleri için veri bütünlüğü ve kasıtlı hata yakalama sınanır. Güvenlik kilidini kırarak araç sürülmez.
- **Dondurma.** 40 ve 50 km/sa, 620 adım, altı RGB açık, fizik sınırları sabit. Ham 20 Hz ve hareketli Savitzky–Golay, fren öncesi, acil fren ve bırakma ayrı, plan ve gerçek hareket ayrı. [Tam deney protokolü](PROTOKOL.md) ve [eski ayrıştırma](jerk.csv) geçerlidir. Daha önce kullanılan Town03, Town05 ve Town10HD_Opt haritalarında yeni rotalar saklı rota sayılır. Harita düzeyinde genelleme ayrıca ayrılmış harita gerektirir. Beş kapı geçmeden dondurma ve yayın yok.

## 6 • Tek sahnede uçtan uca denetim

**Minibüs ve yaya.** M02 minibüsü bulur, SAM sınırını ayırır, MOT ve MID iki kameradaki görünümleri aynı araca bağlar. FUS yüzeyi sabitler, BEV ve M31 minibüs arkasını bilinmeyen tutar. M03 yanlış OPEN üretirse M06 çelişki verir. M30 yaya çıkışı olasılığını taşır. M24 gözlem seçeneğini önerir. M35 uzman güvenini değiştirir. Üç üretici de çalışır. M09 iki devamı kurar. M26 ve GTRS farklı kanıtları M10’a verir. M11 bir adayı seçer. M13 durabilirliği sınar. Yaya çıkarsa bağımsız fren öncelik alır. Görüş gerçekten açılırsa M34 yeni karar ister. Araç yalnız taze seçimle ilerler.

**Park mı kuyruk mu?** Aynı duran araç kutusunda ilgili kırmızı ışık ve öndeki araç dizisi kuyruk hipotezini, açık yol ve park bağlamı geçiş hipotezini destekleyebilir. Sol arka kameradan yaklaşan araç M30 ve M26 üzerinden geçiş riskini yükseltir. Park iddiası tek başına geçiş izni vermez. İki hipotezin seçeneği, elenen adayları ve son komutu M18 karşılaştırır.

**Kamera ve kimlik geçişi.** Sağ arkadan gelen motosiklet sağ ön görüşe geçerken M23 zamanı taşır. MID küresel kimliği ve hız sürekliliğini korur. Görünüm bir süre kaybolursa iz belirsizliği büyür. Yeniden görüldüğünde önceki iddianın nesle ve zamana uygunluğu denetlenir. Eski M03 paketinin yanlış nesneye bağlanması, bir nesnenin iki kez sayılması ve geç fren ayrı kusurlar olarak kaydedilir.
