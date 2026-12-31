# V4-Astra karşılaştırmalarında hangi kanıt gerekir?

**31 Aralık 2026 · Ölçüm planı · NO-GO.** Bu belge yeni deney sonucu, koşu izni veya yeni bir başarı eşiği getirmez. [Önceki deney tasarımı](audit/TEST_ENGINEERING_PLAN.md), [mimari ölçüm protokolü](research/current_phase/v4_onay/PROTOKOL.md) ve [güncel kararlar](../DURUM.md) birlikte değerlendirilmiştir.

**Önce bilimsel soruyu ve o soruyu sınayan ölçütleri belirle. Ardından deney maliyetini optimize et.** Ölçülmesi zor bir sonuç için gerekli etiket, hakem, uzun rota veya telemetri eksikse eksikliği kaydet ve ilgili iddiayı açık bırak. Elde hazır bulunan süre, komut farkı veya birleşik skor bu boşluğu kapatamaz.

## 1. Sonuç tabloları ve ortak paydalar

| Tablo | Soru ve deney birimi | Karşılaştırılacak sonuçlar | İddianın sınırı |
|---|---|---|---|
| T1 · Uçtan uca sürüş | Aynı tam rotayı hangi kol başarıyla bitirdi? Birim rota × tohum × kol. | Tamamlanma yüzdesi (RC), ihlal çarpanı (IP), sürüş skoru (DS), görev başarı oranı (SR), temas ve kural ihlalleri, başarısızlık nedeni, süre ve ilerleme. | 11 kol için aynı hakem ve bütçe. Başarı tanımını ve ceza katsayılarını önceden sabitle. Kısmi rota tamamlama ile kusursuz bitiş ayrıdır. |
| T2 · Güvenlik ve kurallara uyum | Tehlike karşısında ne oldu? Birim olay, rota ve kat edilen km. | Yaya/araç/statik temasları, temaslı rota sayısı, benzersiz olay/km ve temas kareleri, kusur ayrımı yapılabiliyorsa kusurlu çarpışma, kırmızı çizgisi, dur işareti, şerit/yol dışı süre ve mesafe, ters yön, hız sınırı, rota sapması, engellenme ve zaman aşımı. | Her cezada ham pay/payda. Sıfır km’de mesafe başına oran tanımsızdır. Hakem kusur atayamıyorsa tüm temasları ver ve kusuru belirsiz bırak. |
| T3 · Etkileşim ve yetenek | Hangi olay çözüldü? Birim geçerli tetiklenen olay ve eşli negatif kontrol. | Olay sınıfı başına başarı, en düşük TTC, kritik TTC altında süre, en küçük açıklık, fren başlangıç uzaklığı, kesme yönü ve koridor IoU, geçiş sonrası zaman aralığı (PET), tam duruş ve yeniden kalkış gecikmesi, güvenli geçiş veya doğru bekleme. | Aynı şeritte TTC yalnız yaklaşma hızı pozitifken tanımlı. Kesişimde ortak çatışma alanına giriş ve çıkışları kullan. Önleyici kaçınmayı geçersiz olay sayma. |
| T4 · Verim ve pasiflik | Hedefe güvenli ilerliyor mu? Birim tam rota ve önceden tanımlanmış uygun seyir kesiti. | İlerleme, bitiş süresi, genel ve hareketli ortalama hız, tepe, hedef hız MAE/RMSE, uygun seyir süresi, en uzun kesintisiz hedef takibi, zorunlu bekleme, gereksiz duruş, kilitlenme ve yeniden kalkış. | Hız hedefi ile yasal sınır ayrı. 40 ve 50 km/sa tariflerini ayır. Açık yol nominal 50. Tolerans ve asgari süre kayıt altına alınmadan başarı verme. |
| T5 · Kontrol ve konfor | Gerçekleşen hareket nasıldı? Birim rota, kesintisiz saniye ve manevra. | Enine ve boyuna takip RMSE, yön hatası, fren mesafesi, boyuna/yanal ivme, jerk, yaw hızı ve ivmesi, direksiyon değişim hızı, pedal geçişleri, konforlu segment oranı, fizik aşımı sayısı ve süresi. | Planlanan ve gerçekleşen ayrı. Seyir, acil kesme, bırakma ve kavrama görünür kalır. Aşağıdaki filtre sözleşmesini kullan. |
| T6 · Dayanıklılık ve sistem | Her kol hangi maliyetle ve ne kadar kararlı çalıştı? Birim adım, benzersiz çıkarım ve kesintisiz uzun sürüş. | Hızlı/orta/yavaş P50/P95/P99/maks, TTFT ve tam yanıt, yakalama–uygulama, yaş ve STALE_DROP, zaman aşımı, sıcak/soğuk RTF, duvar süresi, aktarım, CPU/GPU yükü, NVML ve ayrılmış/kullanılan bellek tepe MiB, MiB/dk, OOM, kapanış, kayıp işçi, yeniden başlama ve eksik çıktı. | Bir planın 20 kez kullanımı tek çıkarım ve 20 kullanım eder. Aynı anda süren hatların yüzdeliklerini toplama. Kısa test maraton veya sızıntısızlık kanıtı vermez. |

**Puanların kökeni.** [CARLA Leaderboard 2.0](https://leaderboard.carla.org/evaluation_v2_0/) için rota başına DSᵢ = RCᵢ × IPᵢ hesaplanır. Rotaya ait çarpımları ortala. Ortalama RC ile ortalama IP'nin çarpımı farklı bir sonuç verebilir. IP ceza tablosu, rota sonlandırma ve sürüm eşleşmesi gerektirir. [Bench2Drive](https://github.com/Thinklab-SJTU/Bench2Drive) sürüş skoru, başarı, yetenek, verim ve akıcılığı ayrıca inceler. Yerel 42 rotada uyarlanan ölçüleri V4 yerel adıyla ve formülüyle yayımla. Özgün veri, kod ve sürümle koşulmamış bir deneyi resmî liderlik tablosu satırına taşıma.

[nuPlan ölçüm tanımları](https://github.com/motional/nuplan-devkit/blob/master/docs/metrics_description.md) yörünge hatasını, sürülebilir alanı, çarpışmayı, ilerlemeyi, TTC'yi ve konforu farklı sorular için kullanır. [NAVSIM](https://github.com/autonomousvision/navsim/blob/main/docs/metrics.md) v1 PDMS ve v2 EPDMS sonuçlarını ayrı tut. V2'de çarpanlar NC, DAC, DDC, TLC, ağırlıklı bileşenler EP, TTC, LK, HC, EC'dir. İnsan referansı ve ardışık tahmin gereksinimlerini koru. Bu tablo yalnız uygun kayıtlı veri ve özgün değerlendiriciyle doldurulur. CARLA yolculuklarından resmî PDMS türetme.

## 2. Bileşen düzeyinde ölçüm matrisi

Her bileşen ortak, etiketlenmiş ve izinli girdiler üzerinde sınanır. Aşağıdaki ölçüler görevle ilgileri nedeniyle seçilmiştir. Bir bileşenin iç ölçütünü o bileşeni içermeyen referansa zorla uygulama. Bütün kollarda gerçek sürüş sonuçları T1–T6 üzerinden ortak kalır.

| Görev ve karşılaştırma | Gerekli bileşen ölçümleri | Sonraki karar ve davranış kontrolü |
|---|---|---|
| 2B nesne algısı, D1–D3 | Sınıf bazında AP, AP50, AP75, IoU 0,50–0,95 ortalama AP, AR, sabit eşikte precision/recall, küçük nesne, mesafe, hava ve örtülme kırılımı. | 35 m kapsama, ilk doğru tespit mesafesi, kayıp yaya/bisikletli, yanlış fren ve temas. Üretilen kutu sayısı doğruluk ölçmez. |
| Maske, MOT ve kamera devri | Maske IoU ve örnek maskesi AP, HOTA, DetA, AssA, IDF1, ID-switch, iz parçalanması, kamera geçişinde kimlik kaybı, örtülme sonrası tekrar yakalama. | Aynı aktör için bölünme, kimlik birleşmesi, sınıf sıçraması ve BEV'e yanlış izdüşüm. Gerçek kimlikler yalnız hakemde. |
| Metrik derinlik, radar, BEV ve örtülme | Geçerli ortak piksellerde AbsRel, RMSE, MAE (m), δ₁, yönlü sapma, radar eşleşme kapsaması, dolu/boş sınıf IoU, bilinmeyen alan payı, çoklu görüş uyumu. | Radar düzeltmesi öncesi/sonrası aynı yüzey ve menzil. Ölçeği kuran radar noktası bağımsız doğruluk dayanağı olamaz. Gerçek maske görünürlüğü için eş pozlu 2×2 kontrol. |
| Yol ve trafik ışığı | Sürüş alanı IoU, şerit merkez ve yön hatası, kavşakta koridor kaybı süresi, 40–60 m durum karışıklık matrisi, şerit–ışık eşlemesi, kırmızıyı kaçırma ve yanlış duruş. | Işık algı doğruluğu ile ön tamponun gerçek çizgi geçişi ayrı. Yalnız hakem haritaya erişir. |
| M03/M05/M06, CM-07–09 ve S grubu | Şema geçişi, ayrıştırma hatası ve çekimserlik, altı alanın her biri için sınıf desteği ve makro F1, park/kuyruk ve yaya niyeti, tehlikede yanlış açık yol, çelişki precision/recall, beş ufukta kalibrasyon. | Bozuk yanıtları paydadan gizleme. Doğru çelişki → risk → aday → M11 → M15 etkisi, erken ve gereksiz fren. JSON başarısı anlamsal başarı sayılmaz. |
| M07/M08/Geo, CM-04–06 | Aynı K ile minADE, minFDE, miss rate, geçerli ve benzersiz manevra sayısı, fiziksel fizibilite, kaynak başına ret, seçilen yolun ADE/FDE ve yön hatası. | Eşit aday bütçesi ve doğal 6+6+6 havuzu ayrı. Ham ve düzeltilmiş üretimi, oracle tavanını, gerçek seçimi ve seçim kaybını ayrı göster. Çok sayıda makul yol varsa tek uzman izine yakınlık tek başına üstünlük sağlamaz. |
| M26, M30, W1 ve CM-01–03 | Gerçek geleceğe göre ufuk başına tahmin hatası, çoklu gelecekler varsa minADE/minFDE ve kaçırma, olay riskinde PR-AUC, kalibre olasılıkta Brier, güvenilirlik eğrisi ve ECE. Risk nötr, en kötü, ortalama artı sapma ve kuyruk ölçüsünde aynı adaylar. | Risk skoru otomatik olasılık değildir. Seçilmeyen adayın gerçek karşı-olgusal sonucu gözlenmediyse vekil etiketi açıkça belirt. Kör nokta ve ani frende gerçek zarar, ilerleme ve konforu ayrı ölç. |
| M11, GRU, M24/M35, M12 | Logit ve maske dağılımı, seçim payı ve marjı, yanlış seçenek, sonlanma, kararsızlık, veto sonrası yeniden seçim, sekiz artık kanalının etkisi, ham adaya dönüş ve tekrar doğrulama. | Farklı seçim → farklı istek → farklı fizik → güvenlik veya ilerleme yararı. Tek aile yoğunluğu tanı sinyalidir. Kota koyma. |
| Guardian, takip, M15, CM-10–12 | Kaçırılan tehlike, yanlış veto, çözücü reddi, izleme hatası (0,5/1/2 s), müdahale gecikmesi, BRK 0,95 geri okuma, bırakma tepe jerk, doygunluk ve dış yazım. | Aynı yörünge ve araçta tezgâh, ardından uygun kapalı karşılaştırma. Komut gönderilemeyen kareyi de başarısızlık olarak kaydet. |

**Açıklama ve izlenebilirlik.** M18 bir modüle karar etkisi atfediyorsa aynı girdide önceden tanımlı müdahale ile iddiayı yeniden sınamak gerekir. Desteklenen açıklama sayısını sınanabilen açıklama sayısına böl. Sınanabilir açıklama oranını, yanlış atıfları ve sonuç üretilemeyen örnekleri de ver. Karar farkı ve fiziksel davranış farkı için ayrı doğruluk tut. Açıklama metninin akıcılığı bu ölçümün yerine geçemez.

**Özgün ölçüm tanımları.** [COCO değerlendirme kodu](https://github.com/cocodataset/cocoapi/blob/master/PythonAPI/pycocotools/cocoeval.py) kutu ve maske AP'sinde, [TrackEval](https://github.com/JonathonLuiten/TrackEval) çoklu takipte, [metrik derinlik ölçümleri](https://github.com/DepthAnything/Depth-Anything-V2/blob/main/metric_depth/util/metric.py) yüzey hatasında, [nuScenes tahmin protokolü](https://github.com/nutonomy/nuscenes-devkit/blob/master/python-sdk/nuscenes/eval/prediction/README.md) çoklu gelecekte ve [kalibrasyon çalışması](https://proceedings.mlr.press/v70/guo17a.html) güvenilirlikte dayanak sağlar. V4'te örnek sıklığı, K, geçerli maske, ufuk, eşleştirme, eşik ve kalibrasyon kutularını önceden yaz. Uyarlanmış ölçüm için veri kümesi adıyla resmî puan iddia etme.

## 3. Hangi müdahale hangi soruyu yanıtlar?

[Deney kolları](../scripts/experiment_arms.py) ve [önceki bileşen denemeleri](../reports/comparisons/README.md) ayrı karşılaştırmalardır. Aşağıda her satır için T1–T6'ya ek olarak incelenecek mekanizma yer alır.

| Kol | Eşleştirme ve zorunlu ek kanıt |
|---|---|
| `full` | Tam sistemin 18 adayı, seçimi, yetki zinciri, fizik ve ortak sonlanma nedenleri. Diğer on kol aynı koşullardaki bu bazla eşlenir. |
| `no_m26` | BEV desteğini tut, dünya tahmini etkisini çıkar. Aday sıralaması, gerçek risk ve hassas aktör olayları. |
| `no_bev` | M26'yı koru. BEV aday desteği kaldırıldığında seçim ve temas farkını ölç. Tüm çevresel algının kapandığını iddia etme. |
| `no_gru` | Sıfırlanan bellek kanalını belirt. Aynı sıra, rota başı reset ve geçmişe bağımlı doğru seçim. Dur-kalk ve tekrar görünme dahil. |
| `no_m24` | Yönetici olmadan seçenek ve aday indeksini karşılaştır. Aile aynı kalsa da indeks değişebilir. |
| `no_m35` | Aynı fiziksel adaylarda aile etkisi, seçim kaybı ve kaynak yanlılığı. |
| `no_m24_m35` | İki tekil müdahale ve tam kolla dört hücreli eşli fark. Etkileşimi iki marjinal etki toplamıyla özdeş sayma. |
| `no_m03` | Semantik katkı kesildiğinde M05 ve geometriyi izle. Model bellekte kalıyorsa çıkarım maliyeti tasarrufu yazma. |
| `no_m06` | Aynı semantik girdide doğrulama kesildiğinde iyimser hata, çelişki, karar ve fren farkı. |
| `rb1` | Hedef ayrıcalıklı harita destekli referans. Özel takipçi sürümüyle alınmış kaydı hedef referans sayma. |
| `rb2` | Haritasız geometrik referans. Aynı algı sınırı, VCU, fren, fizik, adım bütçesi ve hakemle karşılaştır. |

[On üç paket](../scripts/generate_scenarios.py) için ana ölçülerin dayanağı [ilk paket matrisi](audit/TEST_ENGINEERING_PLAN.md). `surround` ve `perception` için görüş kapsaması ve tespit, `memory` için kimlik sürekliliği, `cognition` için semantik doğruluk, `planning` için yol kalitesi, `routing` için taktik seçim, `risk` için zarar dağılımı, `control` için fizik, `freshness` için yaş ve hatalı kabul, `signal` için ışık ilişkilendirmesi ve ihlal, `recovery` için güvenli dönüş, `compound` için eşlenmiş tekil olaylara göre etkileşim, `general` için olağan akış ve gereksiz müdahale raporlanır. Özel paket kazanımı genel sürüşte gerilemeyi gizleyemez.

## 4. Kodda bugün hangi sonuçlar var?

| Kaynak | Kapsam ve açık |
|---|---|
| [Kısa koşu](../scripts/smoke_evidence.py) ve [bütünlük denetimi](../scripts/verify_prefix.py) | Hız, gerçek boyuna hareket, fizik pencereleri, video, paket ve istek bağı var. Altı anahtarın varlığı tek başına doğru anlam, tam rota puanı veya bütün kolların hazır olduğunu göstermez. |
| [Olay hakemi](../scripts/event_judge.py) | Kesme, eş pozlu örtülme, tampon çizgisi ve dur-kalk işlevleri var. Her olay için olumlu ve olumsuz aktörlü kontrol, tüm rota ve kol entegrasyonu ayrıca gerekir. |
| [Kare tekrarı](../scripts/replay_keyframes.py) | Seçim ve istek farklarını m/s, m/s² ve rad cinsinden verir. Birimleri karıştırmadan her kanal için 10⁻⁶ ve 0,01 üstü oranı, payda ve mutlak tepeyi göster. M15 sonrası gerçekleşen hareket ayrıca ölçülür. |
| [Fizik](../scripts/smoke_evidence.py) ve [tarihsel puanlayıcı](../scripts/score.py) | İlkinde SG 5 örnek ve derece 2, ikincisinde 11 ve 3. İkisi de 0,05 s kullanır. Tarihsel serileri kaynaştırma. İlkinde BRK bayrağı istekten gelir. Gerçek pedal ve olası 1,0 sıçramasını ayrı izle. |
| [İstatistik](../scripts/eval_stats.py) | Sabit katsayılı düzeltme, HT, Hájek ve harita içinde kesit örneklemesi var. Tam 1.920 çerçeve ve 960/960 ayrımı bekleniyor. 42 sonucu bu evrene zorla genişletme. 42 rota düzeyinde eşli analiz ayrıca gerekir. |
| [Yürütücü](../scripts/run_antigravity.py) | Kısa koşu sınırı sürüyor. Buradaki tablolar henüz bütünüyle uygulanmış veya ölçülmüş sayılmaz. |

**Fizik ayrımı.** Ham 20 Hz jerk ve SG5 derece 2 türevi (Δt=0,05 s) iki hesap biçimidir. Olay sınıfları BRK, bırakma sonrası 20 örnek, vites ±3 kare, kalan hareketli seyir ve diğer olarak bu öncelikle ayrılır. Genel hareketli (v > 0,5 m/s) sonuç ile olay dışı seyri ayrıca ver. Ham ivme sınırı −6,5 ile +3,5 m/s² ve yerel yanal 3,2 m/s² korunur. Referans jerk hedefi ile ölçülen jerk farklıdır. P95, RMS, tepe ve aşım adedi ile tam bir saniyelik kesintisiz hareketli segment konforunu raporla. Duraklamaları birleştirme. Geçerli pencere yoksa sonuç tanımsızdır. [Özgün akıcılık kodunu](https://github.com/Thinklab-SJTU/Bench2Drive/blob/main/tools/efficiency_smoothness_benchmark.py) ayrıca sürümle. [Duruş yanlılığı](https://arxiv.org/abs/2610.21741) için hareketli oran, bekleme ve ilerlemeyi birlikte göster.

## 5. Karşılaştırma öncesi ve sonrası denetim

1. Her iddia için sonuçları görmeden önce birincil ölçüt, yön, güvenlik engelleri, ikincil ölçüler, eşikler, hakem sürümü, formül ve paydaları yaz. Önceki protokoldeki birincil ölçütleri sonuca göre değiştirme. Henüz sayısallaşmayan eşikleri açık bırak ve ölçümden önce kesinleştir.
2. Her tablonun girdisini rota, tohum, kol, harita, ölçek, hedef hız, olay, commit ve ölçüm sürümüyle eşleştir. Görülmüş/saklı, 40/50 km/sa, dört ölçek ve olay ailelerini ayrı göster. Aynı aktör, yol ve oturuma ait kareler bağımsız örnek oluşturmaz.
3. Önce uygun güvenlik ve görev ölçümlerini doğrula. Her kol için denenen, biten, başarısız, kesilen, geçersiz uyaran ve ölçümü eksik sayıları ver. Sensör kaybı, plan reddi ve çökme nedeniyle elenen satırları görünür tut. Sıfır ihlal görüldüğünde maruziyet ve belirsizliği ver.
4. Aynı rotadaki eşli farkları, ortalama ve medyanı, %95 güven aralığını, tabaka ve bağlı yol kesitlerini koruyan 10.000 blok tekrarını (seed 307), uygun ikili sonuçlarda kesin McNemar ve ön-kayıtlı hipotez ailesinde Holm düzeltmesini bildir. Yetersiz bağımsız küme veya destek varsa belirsizliği raporla. CVaR90 en yüksek kayıplı %10'un ortalamasıdır. 42 rotada kuyruk çok küçüktür. Mevcut planda n < 300 için kuyruk üstünlüğü ilan etme.
5. Tekrarı yalnız tanım, birim, örneklem, filtre, zaman penceresi, payda ve toplama biçimi aynıysa kaldır. Aynı olayı özet ve ekte tek kayıt kimliğiyle göster. Çarpışmalı rota oranı ve temas/km, ham ve süzülmüş jerk, oracle ve gerçek seçim, sıcak ve soğuk RTF ayrı soruları yanıtlar.
6. Eksik etiket veya hesaplayıcı için **KANIT EKSİK**, ilgili mimaride bulunmayan bileşen için gerekçeli **UYGULANMAZ**, ölçüm fırsatı olmayan olay için **MARUZİYET YOK** kullan. Hiçbirini 0 veya PASS olarak doldurma. Zorunlu kanıt eksikse ilgili iddia kapanmaz.
7. [Süre optimizasyonu](../reports/pre_antigravity/KARSILASTIRMA_SURESI.md) tüm bu ölçülerden sonra değerlendirilir. Aynı ham veriden birden çok sonuç hesaplanabilir. Olay kesiti, replay ve vekil etiketler tanı ve uygun bileşen sorularını destekler. Tam rota başarısı, etkileşim ve uzun dönem dayanıklılık için gereken gözlemlerin yerine geçmez.

| İddia | Birincil ve tamamlayıcı ölçüler | Protokol ve sürüm | Kol ve eşleşme | Birim, payda, n | Ham kanıt ve kod | Sonuç, GA ve eksikler |
|---|---|---|---|---|---|---|
| Her iddia için bir satır | Ön kayıt kimliği | Özgün veya yerel | Rota, olay, tohum | Maruziyet ve kayıplar | Dosya, satır, hash | Durum ve çıkarım sınırı |
