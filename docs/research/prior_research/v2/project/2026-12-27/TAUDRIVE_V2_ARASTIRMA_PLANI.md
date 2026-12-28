# τDRIVE V2 • Trafikte duruş, yeniden kalkış ve planlama araştırması

27 Aralık 2026 · CARLA 0.9.15, Lincoln MKZ 2020, NAVSIM geliştirme kayıtları · Simülasyon araştırması

**Karar önerisi.** Mevcut kalibre edilmiş lateral kontrolü, M11’i ve bağımsız komut denetimini koruyalım. İlk geliştirme turunu kalkış dinamiğine, çelişen hız sınırlarının nedenlerini izlemeye ve örtülü alanlarda iki olasılığı birlikte planlamaya ayıralım. Yeni bir görsel modelin katkısını, aynı karşılaşmada hangi kararı değiştirdiğiyle ölçelim. Bu çalışma yeni eğitim veya runtime taşıması gerektirmiyor.

[16 koşunun dökümü](tdrive/outputs/v2/vision/planning_audit.csv) · [Komut geçişleri ve NAVSIM hesabı](tdrive/outputs/v2/vision/planning_analysis.json) · [Harita envanteri](tdrive/outputs/v2/vision/route_inventory.csv) · [Analiz kodu](tdrive/scripts/v2/diagnose_plan.py)

## 1. Kayıtlardan öğrendiklerimiz

Üç geliştirme grubunda 16 bölüm, 9.599 kare ve bölüm sınırları çıkarıldığında 9.583 komut geçişi incelendi. Gruplar farklı algılama girdileri kullanıyor. Bulgular sahne bazında yorumlanmalı. Bu turda yeni sürüş yapılmadı.

| Olay | Ölçülen durum | Planlama açısından sonucu |
|---|---|---|
| Kalıcı fren | Öndeki araca 45. adımdan itibaren sürekli tam fren veriliyor. Filtreli koşu sonunda iki aracın merkezleri 12,77 m uzakta. | Geçiş izni yoksa durmak doğru olabilir. Tamamlama yerine yaklaşma hızı, tampon açıklığı ve duruş kararlılığı ölçülsün. |
| Yeniden kalkış | Ön araca 340. adımda gaz veriliyor. Görsel bekleme 390’da kalkıyor. Araç 478’de art arda beş kare 0,5 m/s üzerinde kalmaya başlıyor. | 6,9 s gecikmenin 2,5 s kısmı izin öncesi, 4,4 s kısmı sonrasında. Süre gaz komutundan başlıyor. Öndeki araç da anında hızlanmıyor. |
| Şeride giriş | Son aktör hızı 0,054 m/s. 361 karede RELEASE, pozitif üst hedef, taze görsel bekleme ve sıfır nihai hedef birlikte görülüyor. | Aktörün gerçekten koridora girip girmediğini geometriden doğrula. Senaryo adı tek başına yeterli kanıt sağlamıyor. |
| Örtülü yaya | Üç rotada 393 + 265 + 366 = 1.024 karede aynı durum var. Son hedefler 2,70–2,86 m/s, kamera tavanı sıfır. Van merkezleri yaklaşık 11,7–12 m ötede. | Bekleme üç koşu toplamında 51,2 simülasyon saniyesi. Aracın yolu ve vanın kapladığı alan ile görünmeyen yaya riskini ayrı hesapla. |
| Görünür yaya | Üç koşuda görsel bekleme hiç kilitlenmedi. Bitişte araçlar 2,83–3,84 m/s ile CRUISE durumundaydı. | 32,5 saniyelik sınırda hareket sürüyor. Süre dolması ile kalıcı duruşu ayır. |
| Açık yol | Ek üç rota hedefin 5 m yakınına geldi. | Her değişiklik bu üç rotaya ve önceki sekiz kalibrasyon rotasına karşı sınansın. |

Kaynaklar [senaryo oluşturma ve komutlar](tdrive/experiments/carla_extended_campaign.py#L257), [görsel iz](tdrive/scripts/v2/visual.py#L38), [davranış ve optimizasyon](tdrive/src/taudrive/v2/control.py#L62) ve [kuyrukta bekleme](tdrive/src/taudrive/v2/preview.py#L87). Merkez uzaklıkları tampon açıklığı değildir. RELEASE yola çıkma yetkisi vermiyor. Bir alt sınırın hareketi engellemesi güvenlik açısından gerekebilir.

### Kalkışta görülen geri besleme

Öndeki araç yeniden hareket ederken 417, 418, 438, 439 ve 457. adımlarda kontrol reddediliyor. 417’de ölçülen boyuna ivme +4,30 m/s², fren komutu 0,5. Ardından −9,97 m/s² ölçülüyor ve bir kez daha ret geliyor. 438–439’da benzer bir çift var. Her ikisinde de kayıttaki vites 1.

| Önceki komut kaynağı | Geçiş | Sonraki karede mutlak jerk >100 m/s³ | Oran |
|---|---:|---:|---:|
| M15 | 9.226 | 23 | %0,25 |
| Acil fren | 357 | 106 | %29,69 |

100 eşiği uç değerleri incelemek için seçildi. Bir konfor veya emniyet standardı değildir. Ret ve fren zaten zor fiziksel durumlarda görülebilir. Tablo nedenselliği kanıtlamaz. Sonraki karesi olan 75 initial_constraint reddinin tamamında ölçülen boyuna ivme [−6,5, +3,5] m/s² aralığı dışında. İlk incelenecek zincir gaz artışı → ölçülen ivme → başlangıç koşulu reddi → acil fren → tekrar kalkış. Hatalı ölçüm, gerçek çekiş ve simülatör fiziği ayrı deneyler gerektirir.

**Kontrol deneyi.** Aynı başlangıçlarda vites, teker hızları, eğim, hedef ve gerçekleşen ivme, uygulanan pedal, fren bırakma anı ve fizik alt adımlarını kaydet. Düz yol, yokuş, düşük tutunma ve iki farklı yükte kalkış tepkisini çıkar. Dururken kontrolcü `v < 0.05` eşiğinin iki yanında farklı pedal hedefleri kullanıyor. Otomatiğe dönüşü ve ilk kalkıştan sonraki tekrar kalkışı ayrı incele. Önce ham IMU benzeri ivmeyi hız farkı ve simülatör zamanıyla karşılaştır. İlk müdahale ölçüme dayalı ileri besleme, yumuşak gaz geçişi, integratör taşması engeli ve gerçek pedal durumundan başlatma olsun. Kabul sınırlarını genişletme, ivmeyi kırparak kabul ettirme veya acil freni geciktirme yapılmasın. [Autoware boyuna kontrol](https://autowarefoundation.github.io/autoware_universe/pr-10075/control/autoware_pid_longitudinal_controller/) ve [nuPlan konfor metrikleri](https://github.com/motional/nuplan-devkit/blob/master/docs/metrics_description.md) karşılaştırma için uygun.

### Görsel hız sınırının ikinci etkisi

[Track.limit](tdrive/scripts/v2/visual.py#L60) araç için önce mesafeden 2,5 m ve kapanma payı çıkarıyor, sonra 5,5 m pay uyguluyor. Düz ve bağıl hızı sıfır olan örnekte temel tavan (x−8)/2. Beklemenin çözülmesi için beş farklı taze görüntüde 2,2 m/s üstü gerekiyor. Dolayısıyla bu dalda **x > 12,4 m** gerekli. Ek kısıtlar bu mesafeyi artırabilir. Bu x kamera tahmininden gelen ileri uzaklık. Dünya koordinatlarındaki merkez mesafesiyle aynı büyüklük değil. Mesafe 12 m civarında sabit kalınca bekleme kendi kendine çözülemeyebilir.

Kalman tahmini köprüye gönderilen aktörü iyileştiriyor. Görsel tavan ise [ayrı hesaplanıyor](tdrive/scripts/v2/visual.py#L211) ve izleyicinin kendi kapanma hızını kullanıyor. Bu nedenle yalnızca Kalman hatasının düşmesi kilidi çözmüyor. Yeni günlükte ham sınır, her riskin nesne kimliği, ölçüm yaşı, belirsizlik, koridor kesişim zamanı, kısıtlanan hız, bırakma sayacı ve en kısıtlayıcı neden bulunmalı. Aynı ölçümü kullanan iki katmanı bağımsız kanıt olarak saymayalım. İlk deneyde iki hesabı gölge modda karşılaştırıp sistemin mevcut güvenlik kararını koruyalım.

## 2. Planlayıcı ve kontrol seçenekleri

| Yaklaşım | V2’ye alınacak parça | Karar |
|---|---|---|
| [PDM-Closed](https://github.com/autonomousvision/tuplan_garage) ve [CARLA Garage](https://github.com/autonomousvision/carla_garage) | Yol merkezine göre birden fazla koridor, farklı hız politikaları, ileri simülasyon, aday puanlama | İlk sırada. Aynı M11 seçicisine daha çeşitli fiziksel adaylar sun. Ayrıcalıklı uzmanı ayrı karşılaştır. |
| [Autoware Occlusion Spot](https://autowarefoundation.github.io/autoware_universe/latest/planning/behavior_velocity_planner/autoware_behavior_velocity_occlusion_spot_module/) ve [örtülü alan planlaması](https://arxiv.org/abs/2502.06359) | Olası çıkış sınırı ve erişilebilir alan, ortak ilk harekete sahip ilerleme ve frenleme planları | Van arkasındaki yayaya uyarlanacak. Makaledeki hayalet araç varsayımı için yaya modeli ayrıca doğrulanmalı. |
| [MARC](https://arxiv.org/abs/2308.12021) | Birden fazla davranış ve gerektiğinde uygulanabilir alternatif plan | İlk turda sadece iki dal. Her dal için ayrı risk ve fizik denetimi. |
| [Apollo parça parça jerk optimizasyonu](https://apollo.baidu.com/docs/apollo/9.x/piecewise__jerk__speed__optimizer_8cc_source.html) | Boyuna konum, hız ve ivmeyi zaman boyunca kısıtlayan karesel program | Hareketli engeller için ilk yeni kontrol karşılaştırması. Çözüm süresi ve çözümsüzlük oranı kaydedilmeli. |
| [CommonRoad](https://commonroad.in.tum.de/tools/velocity-planner) ve [openpilot](https://github.com/commaai/openpilot) | Mevcut ileri/geri hız filtreleri ve takip mesafesi kodunu referans olarak koru | İkisinden de parçalar yerelde kullanılıyor. Tam kontrolcü kurulmuş sayılmamalı. |
| [TUM-CONTROL](https://github.com/TUM-AVS/TUM-CONTROL) | Parametre belirsizliği altında daraltılmış kısıtlar, doğrusal olmayan araç tahmini | Düşük hız kalkışı çözüldükten sonra farklı tutunma ve hızlarda karşılaştır. |
| [CommonRoad Drivability Checker](https://github.com/CommonRoad/commonroad-drivability-checker) | Bağımsız yol sınırı, çarpışma ve uygulanabilirlik denetimi | Önce çevrimdışı. Araç ayak izi, koordinat ve zaman dönüşümleri doğrulanmalı. |

### Önerilen hareket üretimi

1. Ego ve tüm nesneleri ölçüm zamanında aynı koordinat sistemine getir. Kodda kamera izdüşümünün sağ yönü, CARLA dünya dönüşümü ve kontrolün sola pozitif tanımı için sağda ve solda aynı uzaklıktaki hedeflerle birim testi yap. Bu aşamada işaret hatası kanıtlanmadı.
2. Rotaya izdüşümle boyuna mesafe ve yanal sapma üret. Engelin genişliği, araç ayak izi, dönüşte süpürülen alan ve konum belirsizliğini kat. Sabit yanal pencere yakınlığı ile yolun gerçekten kapanmasını ayır. İlk adaylar şerit merkezinde takip, duruş, yavaş yaklaşma ve şerit içinde izinli küçük kaymalar olsun. Şerit dışına taşan veya izinsiz geçiş içeren adayları ele.
3. Örtülü alanda bir dalda yaya çıkıyor, diğerinde görünür alan genişliyor. Her iki dalın ortak başlangıcından çatışma çizgisinden önce durma olanağı bulunmalı. Gecikme, aracın ölçülen fren tepkisi, eğim ve belirsizlik bu hesaba girmeli. Görüş ilerlemeyle artmıyorsa, geçerli duruş dalı yoksa veya sensör bayatsa beklemeye devam et. Bekleme süresi tek başına geçiş izni üretmesin.
4. Geçerli adayları önce çarpışma, yol sınırı, sinyal, uygulanabilirlik ve frenlenebilirlik açısından ele. Ardından ilerleme, konfor, görüş kazanımı ve önceki karara yakınlıkla sırala. Duruş için bekleme gerekçesi, kalkış için gerekçenin ne zaman kalktığı tutulmalı. En iyi mevcut aday, seçilen aday ve daha önce elenen aday farkını ayrı kaydet.
5. Boyuna çözümde mevcut 24 × 50 ms ufuk ve 61 ivme hedefini referans al. Alternatifte 3–5 saniyeyi kapsayan değişken çözünürlüklü zaman ızgarası ve ileri zamandaki engel konum sınırlarını dene. Yakında yoğun, uzakta seyrek örnekle. Yol geometrisini sabitleyerek boyuna QP’yi önce tek başına sınamak hata kaynağını daraltır. Acil durum ve fiziksel sınırlar sert kalsın. Takip tercihi ve konfor maliyetleri ayarlanabilir. M14-C ortak tutunma bütçesini ve M22 yetkisini koru.
6. Yanal tarafta mevcut kalibre profil, kinematik bisiklet + LQR ve TUM’dan uyarlanmış dinamik modeli aynı boyuna planla karşılaştır. Önceki [kalibrasyon](TAUDRIVE_V2_KALIBRASYON.md) olumlu. Kütle, dingil mesafesi, direksiyon gecikmesi, lastik tutunması ve boşluk belirsizliklerinde 0,5/1/2 saniye konum ve başlık hatası raporla. Sonraki hız basamağına geçmeden önce pedal ve fren modeli yeniden doğrulansın.

## 3. Yeni algılama, tahmin ve karar modülleri

### Hangi model hangi hatayı çözer?

| Öncelik | Aday | Kullanım ve ilk deney | Başarısızlık ölçütü |
|---|---|---|---|
| A | [ByteTrack](https://github.com/FoundationVision/ByteTrack) ile çoklu iz | Mevcut tek öncelikli nesne yerine kutuları zaman içinde eşleştir, zayıf algılamalarla kurulmuş izi sürdür. Görüntü düzlemi kimliğini dünya koordinatındaki hız filtresinden ayır. | Yakındaki araç kaybolunca yaya kimliği devralınıyorsa, yol üzerindeki nesne kaçırma artıyorsa geri al. |
| A | [CARLA radar](https://carla.readthedocs.io/en/0.9.15/ref_sensors/#radar-sensor) | Ön kameranın mesafe ve kapanma hızına ikinci ölçüm. Önce yalnız iz kalitesini puanla. Zaman ve açı eşleştirmesiyle radyal hızı ölçüm doğrultusunda karşılaştır. | Yan şeritte yanlış eşleştirme, durgun nesne kaybı, radar kesilince güvenli düşüşün bozulması. |
| A | [RT-DETR R18](https://github.com/lyuwenyu/RT-DETR/blob/main/rtdetr_pytorch/README.md) | Hazır COCO ağırlıklarıyla aynı etiketlenmiş görüntülerde SSDLite karşılaştırması. Önce çevrimdışı zor kareler. | Küçük ve örtülü yayalarda kazanç yoksa ya da gecikme bütçesi taşıyorsa ana modele alma. |
| B | [Depth Anything V2 dış ortam metrik derinlik](https://github.com/DepthAnything/Depth-Anything-V2/blob/main/metric_depth/README.md) | Virtual KITTI ağırlığı ile eğim ve kutu tabanı hatalarını karşılaştır. Nesne maskesi içinde uzaklık dağılımı kullan. | Ölçek kayması ve mesafe yanlılığı, özellikle 5–20 m aralığında. |
| B | [QCNet](https://github.com/ZikangZhou/QCNet) | AV2 için yayımlanmış marjinal tahmin ağırlığını harita ve iz geçmişi adaptöründen sonra sabit hız, sabit dönüş ve şerit izleme karşısında ölç. | Her aktörün ayrı olasılıklarını bağımsız çarparak ortak trafik tahmini varsayma. Kötü kalibrasyonda kurallı tahmine dön. |
| B | [CaRL](https://github.com/autonomousvision/CaRL) ve [Diffusion Planner](https://github.com/ZhengYinan-AIR/Diffusion-Planner) | Hazır politikayı veya nuPlan ağırlığını çevrimdışı uzman yap. Yol, geçmiş, harita ve eylem formatından M11 aday uzayına dönüşüm gerektirir. | Simülatör gerçeği kullanan uzman ile kamera sistemini aynı girdi bütçesinde göstermemek gerekir. |
| C | Yerel Bench2DriveZoo BEVFormer-tiny, UniAD-tiny, VAD ve TCP | Önce kamera kalibrasyonları, görüntü sırası, geçmiş uzunluğu, bağımlılıklar ve ağırlık uyumu doğrulansın. Aynı sahnelerde hata çeşitliliğini incele. | Ağırlığın diskte olması uçtan uca çalıştığını kanıtlamıyor. Ayrı runtime gerektiren canlı entegrasyonu ertele. |

**Radar seçeneği.** Tek kamera ile altı kamera arasına üçüncü deney kolu ekleyelim. Ön kamera + radar, şimdiki en pahalı hatalardan biri olan bağıl hız hatasını doğrudan sınar. Radar görüşü kapalı yayanın varlığını garanti edemez. Kamera odaklı tez sonuçlarıyla karışmaması için sensör bütçesi ayrı raporlansın.

**Altı kamera.** Önceki dual_live grubunda karar P95 43,95 ms ve 14/1.748 aşım, gece six_rgb grubunda 48,01 ms ve 17/720 aşım görüldü. Gruplar farklı koşullarda. Ön 20 Hz, ön yanlar 10 Hz, diğerleri 5 Hz başlangıç hipotezi olsun. Zaman damgası ve poz telafisi, en güncel görüntüyü tutan kısa kuyruk, yan riskte geçici öncelik ve bozuk kamera deneyi gerekli. Riskte hızlandırma kararlarının kendi gecikmesi ölçülmeli. CARLA görüntü üretimi, veri aktarımı, ağ, eşleştirme ve komut zamanlarını ayrı yaz. Tek başına ağ hızlanması toplam çevrim süresini açıklamıyor.

### VLM ve Hierarchical RL

[DriveVLM-Dual](https://arxiv.org/abs/2402.12289) ve [DriveLM](https://arxiv.org/abs/2312.14150) yaklaşımından yararlanarak olay kaydını ilişkisel sorulara genişletelim. Örneğin hangi nesne görüşü kapatıyor, hangi alan tekrar gözlenmeli, hangi adayın dayandığı varsayım belirsiz? VLM yanıtında görüntü zamanı, ilişkili iz, görünür kanıt ve çekimser kalma seçeneği bulunsun. Görüntüde görünmeyen yaya için kesin yok cevabını kullanma. Süresi geçmiş veya silinmiş izle eşleşen öneriyi geçersiz say. GPU 0’daki VLM asenkron kalsın.

En erken fayda çevrimdışı olay bulma ve deney üretimi olabilir. Acil fren, uzun bekleme ve model anlaşmazlığı çevresinden kısa görüntü dizileri sakla. VLM’nin açıklamasını insanlarca örneklenmiş bağımsız etiketlerle kontrol et. VLM kapalı, yalnız gözlemci ve doğrulanmış ek aday öneren üç kolu aynı sahnelerde kıyasla. Başarıyı doğru görünen metinlerle değil, yeni geçerli aday sayısı, tehlikeli yanlış açık-yol yorumu ve karar değişikliğiyle ölç.

[Hiyerarşik davranış planlaması](https://arxiv.org/abs/2011.04697) için üst düzey seçenekler takip, yol ver, görüş kazan, dur, tekrar kalk ve izinli şerit içi konumlanma olabilir. Her seçeneğe giriş, sonlandırma, zaman aşımı ve güvenlik kesintisi tanımla. Üst seviye 2–5 Hz veya olay tetiklemeli, fiziksel denetim 20 Hz çalışsın. M11 geçerli adaylar arasından seçmeye devam etsin. Üst katman bu aşamada kurallı. Hazır CaRL ağırlığı bu seçenekler için eğitilmiş bir üst politika sayılmaz. Sıfırdan eğitim olmadan önce donmuş uzmanla karşılaştırma ve seçenek kapsamı ölçülebilir. Yeni politika eğitimi bu planın bağımlılığı değil.

### GTRS için yeni çevrimdışı deney

[NVIDIA GTRS](https://github.com/NVlabs/GTRS) ile yerel N8’i, mevcut [50 geliştirme kaydındaki](tdrive/outputs/v2/nav.csv) puanlardan yeniden birleştirdim. Her kaydın üç tohum ortalaması bir gözlem. Önceden raporlanan 0,1 m/s ayrımını kullanıp durgunda N8, hareketlide GTRS seçtim. Bu bir sonradan oluşturulmuş hipotez. Girdi hızı kullanılıyor, geleceğin en iyi adayı yalnız üst sınır hesabında yer alıyor.

| Ölçüm | N8 | GTRS | Hıza göre seçim | En iyi mevcut aday | N8’e göre fark ve %95 eşli bootstrap aralığı |
|---|---:|---:|---:|---:|---|
| v1.1, 50 kayıt | 87,37 | 79,48 | 87,73 | 94,29 | +0,37 [−4,72, +5,75] |
| v2.1.2 ilk aşama, 50 kayıt | 91,80 | 81,17 | 94,60 | 95,87 | +2,81 [+0,29, +7,05] |
| v2 doğrulama, 7 kayıt | 97,13 | 97,84 | 97,84 | 98,87 | +0,71 [−0,17, +2,30] |

v2’de dokuz kayıt iyileşti, altısı geriledi, 35’inde fark yok. En fazla fayda sağlayan tek kaydı çıkarınca ortalama kazanç +0,95’e iniyor. v1’de aynı kontrol −1,52 veriyor. 10.000 yeniden örnekleme eşik ve yöntem seçimi yanlılığını gidermiyor. Tam iki aşamalı [NAVSIM](https://github.com/autonomousvision/navsim/blob/main/docs/metrics.md) ölçümü yapılmadı. N8 ile M11 farklı seçiciler. Bu veriden canlı CARLA başarısı çıkarılamaz. GTRS’yi önce gölge modda tutup düşük hız, duruşa yaklaşma ve yeniden kalkış için ayrı sonuç isteyelim. 12 kilitli log açılmadı.

## 4. Hangi veriye öncelik verelim?

| Kaynak | Alınacak alt küme ve kullanım | Sınır |
|---|---|---|
| [Bench2Drive](https://github.com/Thinklab-SJTU/Bench2Drive) | Önce Dev10 ve yerel senaryolardan bağımsız oluşturulmuş kalkış, yandan tehlike, geçiş ve görüş kapanması çeşitleri. | Resmî 220 değerlendirmesinde geliştirmeye açılan rotaları açıkça bildir. |
| [OpenACC, JRC](https://publications.jrc.ec.europa.eu/repository/handle/JRC124153) | Ön araç hız profili, takip mesafesi, tepki süresi ve hız dalgasını yeniden üretmek için deneyden kesitler. | ACC deneyleri MKZ pedal kalibrasyonu yerine kullanılamaz. Düşük hız ve tam duruş kapsamını dosya bazında kontrol et. |
| [inD](https://levelxdata.com/ind-dataset/) ve [exiD](https://levelxdata.com/exid-dataset/) | inD kavşak ve yaya etkileşimi, exiD giriş-çıkış ve araç aralığı kabulü. | Kuşbakışı yörünge, sürücünün gördüğü görüntüyü içermez. Kullanım koşullarını doğrula. |
| [INTERACTION](https://interaction-dataset.com/about/) | Birleşme, kavşak ve karşılıklı yol verme anlarını senaryo parametrelerine dönüştür. | Bir kaydı sabit oynatmak, sürüşümüze tepki veren aktör oluşturmaz. |
| [PIE](https://github.com/aras62/PIE) ve [Occluded Pedestrian Dataset](https://github.com/SGPHD/OccludedPedestrianDataset) | Görünürlük oranına göre yaya kaçırma, ilk göründüğü kareden ilk kararlı ize kadar süre, karşıya geçme niyeti. | Tamamen gizli yayayı görüntüden tespit etme iddiası kurulamaz. |
| [Argoverse 2](https://www.argoverse.org/av2) + QCNet | Yaya, dönüş ve şerit değişimi içeren vektör sahnelerini hazır modelle oynat. | Harita yönleri, koordinatlar, tarihçe süresi ve örnekleme oranı CARLA’ya çevrilmeli. |
| [Waymo Motion](https://waymo.com/intl/en-ca/open/data/motion/) + [Waymax](https://github.com/waymo-research/waymax) | Etkileşimli çoklu aktör tahmini ve kayıttan sapınca davranış testi. | Motion kamera temsilleri ham RGB yerine geçmez. Waymax ileride ayrı araştırma kolu. |
| [View of Delft](https://github.com/tudelft-iv/view-of-delft-dataset) | Radar-kamera eşleştirmesi, yaya ve bisikletli menzil değerlendirmesi. | Gerçek radar ile CARLA radarının ölçüm dağılımları farklı. |
| [DENSE](https://www.uni-ulm.de/en/in/institute-of-measurement-control-and-microtechnology/research/data-sets/dense-datasets/) ve [Bench2Drive-Robust](https://github.com/Thinklab-SJTU/Bench2Drive-Robust) | Kötü hava, algılayıcı bozulması, poz hatası ve gecikmeyi ayrı deneylere böl. | Görüntüsüz yağmur deneyi görsel dayanıklılığı kanıtlamaz. |
| [DriveLM](https://arxiv.org/abs/2312.14150) ve [Waymo E2E](https://waymo.com/intl/en-ca/open/data/e2e/) | Açıklama, seçilen davranış ve sahne kanıtını ilişkilendiren değerlendirme örnekleri. | Metin doğruluğu ile kapalı çevrim sürüş başarısını ayrı raporla. |

**Veri edinme sırası.** Önce yerel olayları ve rota XML’lerini kullan. Ardından OpenACC ve örtülü yaya örnekleri, sonra AV2 ve seçilen sensör koluna göre radar verisi. Büyük indirmeden önce örnek dosyada veri sözlüğü, lisans, erişim, yeniden dağıtım, çözünürlük, depolama ve sahne ayrımını doğrula. İnceleme sırasında proje bölümünde yaklaşık 21 GB, model diskinde 664 GB boştu. Bu turda yeni ağırlık veya dış veri indirilmedi. [trajdata](https://github.com/NVlabs/trajdata) desteklediği kaynaklarda çevrimdışı veri dönüştürme için değerlendirilebilir.

### Yerel olarak neye başlayabiliriz?

[XML envanterine](tdrive/outputs/v2/vision/route_inventory.csv) göre Dev10 içinde 25381 Town05 HazardAtSideLane, 25378 Town03 YieldToEmergencyVehicle ve 27494 Town04 BlockedIntersection için harita dosyaları var. Diğer yedi rota Town11, Town12, Town13 veya Town15 istiyor. 220 rotanın 55’iyle eşleşen harita bulundu. Dev10 ve 220 örtüşüyor. Harita dosyası kontrolü, senaryo çalıştırıcısının uyumunu veya başarılı yürütmeyi göstermiyor. Önce Town04 üzerinde tek bağlantı denemesi yap. Town03 görsel sürücü sorununu ayrıca çöz. Tam kıyaslama için [CARLA harita](https://carla.readthedocs.io/en/0.9.15/core_map/) ve Bench2Drive sürüm uyumunu doğrula. Nihai kümede ayar yapma.

## 5. Deney programı ve devreye alma kararı

| Sıra | Değişken | Ölçüm ve karar |
|---|---|---|
| 0 | Senaryo geçerliliği | Aktör oluştu mu, hedef şeride girdi mi, yaya gerçekten örtüldü mü, ön araç ne zaman hareket etti? Olay oluşmazsa geçersiz olarak ayrıca say. |
| 1 | Kalkış ve komut geçişi | Aynı sensör ve aynı referansta kalkış gecikmesi, tekrar duruş, ret nedeni, ham jerk, pedal tepe değeri ve durma açıklığını karşılaştır. |
| 2 | Görsel bekleme | Eski ve yeni koridor riskini aynı kayıtta karşılaştır. Sonra kapalı çevrimde van var/yok × yaya var/yok eşlerini çalıştır. |
| 3 | Planlama | Mevcut adaylar, PDM benzeri adaylar, sonra iki dallı adaylar. Neyi üretemedik, neyi eledik, neyi yanlış seçtik ayrı çıkar. |
| 4 | Boyuna denetim | Aynı referansta mevcut çözüm, gecikme telafili PID, zaman-konum QP. Aynı anda algılayıcı değiştirme. |
| 5 | Algılama | Tek ön kamera, ön + radar, uyarlanır altı kamera. Aynı görünürlük ve olayda ölç. |
| 6 | Üst karar | Gölge GTRS, VLM olay önerisi ve donmuş uzmanları tek tek ekle. Girdi imtiyazı ve gecikme maliyetini yaz. |
| 7 | Genelleme | Görülmemiş rota, hava, ışık, zemin, sensör hatası ve başka araç. Her ana sürüm için tekrarlanabilir ayar özeti sakla. |

**Önerilen deney hacmi.** İlk taramada 8 olay ailesi × 3 rota × 3 tohum × 2 sürüm = 144 koşu. Aileler açık yol, kalıcı fren, yeniden kalkış, gerçekten şeride giren araç, görünür yaya, yalnız van, van arkasından çıkan yaya ve gecikmeli görüntü. Ardından seçilen iki sürüm için 8 × 10 yeni rota × 5 tohum × 2 = 800 koşu. Her rotada gerekli şerit ve görüş geometrisi önceden sınansın. Bunlar iş planı büyüklükleri, istatistiksel güç garantisi taşımıyor. Tohum gerçekten farklı bir gözlem üretiyor mu kontrol et. [Scenic](https://docs.scenic-lang.org/en/latest/modules/scenic.simulators.carla.behaviors.html) ile parametre aramayı ancak temel üretici doğrulandıktan sonra ekle.

**Karar kuralı.** Önce güvenlik ve görev geçerliliği. Yeni temas, yaya önceliği ihlali, geçersiz komut kabulü, durulamayan ortak başlangıç veya bayat veriyle hareket varsa sürümü varsayılan yapma. Ardından gereksiz bekleme, yeniden kalkış süresi, en yakın tampon aralığı, süreye göre ilerleme, konfor ve hesap yükünü birlikte değerlendir. Kontrol bütçesi 50 ms. P50/P95/P99, en kötü süre, aşımlar, ardışık kaçırmalar, sensörden komuta yaş ve gerçek zaman katsayısı ayrı yazılsın. Süre dolan olayları gizleme. Aynı rota ve tohumları eşleştir, belirsizliği bağımsız rota düzeyinde hesapla. Sıfır temas tek başına güvenlik kanıtı oluşturmaz.

## 6. Tekrar üretim

Projenin tdrive dizininde aşağıdaki komut mevcut kayıtları okuyup iki tablo ve bir JSON dosyası üretir. Kontrol ayarları ve köprü servisleri değişmez. Farklı kurulumda CARLA_MAPS değişkeni Maps dizinini göstermeli.

```bash
.venv/bin/python scripts/v2/diagnose_plan.py
```

Önceki çalışmalar [V2 tasarımı](TAUDRIVE_V2.md), [devreye alma](TAUDRIVE_V2_DEVREYE_ALMA.md), [araç kalibrasyonu](TAUDRIVE_V2_KALIBRASYON.md) ve [görsel kontrol](TAUDRIVE_V2_GORSEL_KONTROL.md) belgelerinde bulunuyor.
