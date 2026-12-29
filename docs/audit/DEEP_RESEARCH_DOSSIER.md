Version: v1_pre_antigravity | Commit: d280f8bd7c40f93fb483775c8996b4dd1e676bc6 | Date: 2026-12-29

# V4-Astra • araştırma dosyası ve yöntem notları

[Karar ve köprü matrisi](ALTERNATIVE_MODELS_PLAN.md) · [Deney tasarımı](TEST_ENGINEERING_PLAN.md) · [Zotero / BibTeX](references.bib)

Bu metin kaynakların özgün teknik sentezidir. Arama kapsamı 2023–2026 algı, hareket üretimi, seçici, kontrol ve simülasyon. Yöntem kökeni, ölçü tanımı ve sınıflandırma için eski birincil çalışmalar da dahil edildi. Seçim ölçütleri giriş eşdeğerliği, kamusal teknik ayrıntı, çalıştırılabilir ağırlık, aynı simülasyon saatinde denenebilirlik ve yanlışlanabilir uzman katkısıdır. İncelenen yöntemler arasında kodu açık olsa da sürüşe hazır ağırlığı veya ağırlık lisansı teyit edilmeyenler var. Bunlar araştırma yönü olarak tutuldu. Bu kayıt meta-analiz, standarda uygunluk sertifikası veya üçüncü tarafların tam metinlerinin kopyası değildir.

**Okuma anahtarı.** L yerelde ölçülmüş, Y yazarın kendi protokolünde raporlanmış, H yalnız deney hipotezi. Bilinmeyen maliyet sıfır sayılmaz. ArXiv DOI'leri arşiv sürümüne, makale yılı ilk gönderime karşılık gelir. Standartlar için kamuya açık kapsam incelendi. Lisans sütununda depo bilgisi ayrıca belirtilmişse ağırlığı kapsadığı varsayılmaz. Sayısal karşılaştırma birimi aynı olmayan satırlar sıralama için birleştirilmez.

## 1. Altı görüşte eksik derinlik, algı ve kimlik

**Soru.** Düşük kontrastta yaya ilk kez görüldüğünde gecikmenin ne kadarı semantik doğrulama, ne kadarı yanlış görüşte veya eski karede yapılan eşleştirmedir? [Önceki 48 görüntü incelemesi](../research/current_phase/01_decisions.md#L22) iz merkezini yatay sınıf alanıyla karşılaştırdı. Bu testteki eşleşmeyi AP diye kullanmak görünür alan ve kutu boyutunu gözden kaçırır. Yeni denemede 0–20, 20–35, 35–60 m dilimlerinde ilk doğru kimlik mesafesi, geri çağırma, görüntü başına hatalı pozitif ve HOTA'nın DetA/AssA parçaları ayrı tutulmalı.

**Yerel envanter.** [Algı kaynakları](../../scripts/astra_models#L16), [algı işçisi](../../scripts/astra_bench.py), [kuyruk 19 işçi CSV](../../reports/astra/live19/timing.csv). Boyutlar yerel safetensors üst bilgisindeki tüm tensörlerin eleman sayılarıdır. Eğitilebilir parametre sayısıyla birebir eşit olmaları gerekmez. Ayrılan bellek bir süreçte önceki bileşenleri de içerdiğinden toplanamaz.

| L · bileşen | Eleman veya sürüm | n | P50 / P95 / P99 / maks ms | PyTorch ayrılmış canlı tepe MiB |
|---|---|---:|---|---:|
| [RT-DETR R18](https://huggingface.co/PekingU/rtdetr_r18vd) | 20.209.726 | 12 | 31,21 / 231,30 / 365,45 / 398,98 | 8495 |
| [Depth Anything V2 Outdoor Small](https://huggingface.co/depth-anything/Depth-Anything-V2-Metric-Outdoor-Small-hf) | 24.785.089 | 12 | 54,26 / 57,13 / 57,24 / 57,26 | 2342 |
| [SSDLite320](https://pytorch.org/vision/stable/models/generated/torchvision.models.detection.ssdlite320_mobilenet_v3_large.html) | MobileNet V3 Large | 12 | 51,89 / 53,06 / 53,13 / 53,14 | 1076 |
| [Grounding DINO Tiny](https://huggingface.co/IDEA-Research/grounding-dino-tiny) | 172.277.902 | 1 | 680,37 tek anahtar kare | Ayrıştırılamadı |
| [SAM 2.1 Hiera Tiny](https://github.com/facebookresearch/sam2) | 38.963.010 | 1 | 234,03 tek anahtar kare | Ayrıştırılamadı |
| M05 | beş ufuk | 12 | 2,52 / 2,77 / 2,78 / 2,78 | 1046 |

Birden fazla işçinin ilerlemesi anahtar karenin kritik yoldan çıktığı anlamına gelmiyor. [future.result](../../scripts/astra_bench.py#L205) birleşimden önce bekliyor. RT-DETR çıkışında altı görüşün boyutu ölçülse de [fiili iz kutuları](../../src/evidence.py#L45) ön kameradandır. Arka ve yan görüşlerin bağımsız takip katkısı belirsiz. [19. BEV](../../reports/astra/live19/vision.log) 4.457 hücrenin 180'inde en az iki görüş gördü. Örtüşme oranı %4,04. Bu sayı stereo derinlik isabeti değildir. 86 tutulan radar dönüşünde ham 3,8012 ve ölçekli 3,7235 m MAE, aynı kare içi yaklaşık %2 fark. Yansıma yüzeyi ile görüntü maskesinin merkezini eşleştirme hatası, derinlik yanlılığı ile karışabilir.

| Alternatif | Teknik karşılaştırma ve harici ölçüm | Eleme veya öncelik |
|---|---|---|
| [YOLO-World](https://github.com/AILab-CVC/YOLO-World), 2024, GPL-3.0 kod | Eğitimde bölge-dil eşleme ve çıkarımda sabit sözcük gömmeleri. Y LVIS sıfır atış 35,4 AP ve V100'de 52 FPS [makale](https://arxiv.org/abs/2401.17270) | Kısıtlı trafik sözlüğünde anahtar kare maliyetini düşürme adayı. Yeni sınıf sayısını aynı tut |
| [YOLOE](https://github.com/THU-MIG/yoloe), 2025, AGPL-3.0 kod | Görsel örnek, metin veya istemsiz tespit, önceki maskeden nesneye özgü sorgu açabilir | Tekrarlayan hatalı maskeyi yayma riski. DINO tabanından bağımsız doğrula |
| [EfficientTAM](https://github.com/yformer/EfficientTAM), 2024, Apache-2.0 kod | Küçük görüntü kodlayıcı ile zamansal bellek. Y iPhone 15 Pro Max üzerinde yaklaşık 10 FPS. [SAM 2](https://github.com/facebookresearch/sam2) Tiny 38,9 M ve repo tablosunda 91,2 FPS | Donanım ve girişler farklı. İki ölçümden A5000 sırası çıkarılamaz. FastSAM depo etiketi AGPL ve README beyanı uyuşmadığından lisans teyidi gerekir |
| [OC-SORT](https://github.com/noahcao/OC_SORT), CVPR 2023, MIT kod | Gözlemden hız ve kayıp aralığını yeniden kurar. Y MOT17 özel tespit HOTA 63,2, IDF1 77,5. Genel tespit 52,4 ve 65,1 | Aynı dedektör sabit tutulmalı. Uzun kayıpta yanlış kimliği yeniden canlandırabilir |
| [TacoDepth](https://github.com/RaymondWang987/TacoDepth), 2025 | Tek aşamada radar-görüntü füzyonu, eksik radar bölgelerine uzamsal komşuluk. [CVPR tablosu](https://openaccess.thecvf.com/content/CVPR2025/papers/Wang_TacoDepth_Towards_Efficient_Radar-Camera_Depth_Estimation_with_One-stage_Fusion_CVPR_2025_paper.pdf) RadarCam-Depth karşısında parametre ve işlem sayısı azalmasını ayrı raporlar | Aynı radar yoğunluğu ve dönüş tipi olmadan aktarım belirsiz. Doppler, yüzey ve zaman belirsizliği maskesi zorunlu |
| [FoundationStereo](https://github.com/NVlabs/FoundationStereo), 2025 | Öğrenilmiş eşleştirme, sıfır atış stereo. Mevcut altı kamera farklı yönlere bakıyor | Ortak görüş, yeterli paralaks ve doğrultma yoksa elenir. Ek LiDAR yok |
| [StreamPETR](https://github.com/exiawsh/StreamPETR) 2023 ve [SparseDrive](https://github.com/swc-17/SparseDrive) 2024 | Nesne sorgusu belleği ve seyrek sahne temsili, yoğun ızgaraya göre başka bir bilgi darboğazı | İlk deney yalnız iz temsili. Hazır planlayıcıyı içeri almak M11 rolünü değiştirir |

[Depth V2](https://github.com/DepthAnything/Depth-Anything-V2) Small ağırlık ailesinde Apache-2.0, Base/Large/Giant için CC-BY-NC-4.0 bildirir. Başka dönüştürmelerde ilgili model kartı tekrar incelenir. Yukarıdaki açık lisans işareti olmayan varyantlarda ağırlık lisansı, seçili boyut ve A5000 çalıştırması teyitsizdir. **Karar** önce mevcut kimliğin kamera devri, sonra OC-SORT ve EfficientTAM tek tek. Hedefler arası etkileşimi eşlenmiş 2×2 faktöriyel düzenle kontrol et. Öğrenilmiş derinlik artığı, bağımsız oturumlarda tutarlı radar hatası düşüşü olursa bir sonraki adımdır.

## 2. Çok-kipli anlam, epistemik tutarlılık ve model seçimi

**Soru.** JSON üreten bir modelin başarılı sözdizimi ne kadar tehlikeli bir hareket iddiasını gizliyor? L [kare 581](../../reports/astra/live19/heads.log) clear olasılığı 0,9043. Altı alanın tamamı geçerli olmasına rağmen duran ön araç moving, risk low ve sinyal green. [Kinematik denetim](../../src/astra_policy.py#L32) CONFLICT verdi. Sinyalin gerçekten yeşil olduğu bu ölçümden çıkmaz. Erken dönüş M05 farkını örttü. [DriveVLM](https://arxiv.org/abs/2402.12289) yavaş bağlam ile hızlı planlayıcı arasında anlam temsili, [SimLingo](https://arxiv.org/abs/2503.09594) dil-eylem hizalaması getiriyor. Bu ayrımı doğrulamak için benzer görünümlü park ve kuyruk sahnelerinde radar hızını sabitleyip zaman sıralı görüntü ve bağlamı tek tek değiştir.

| Muadil ve kaynak | Lisans ve kapasite | Tez için ölçülebilir fark |
|---|---|---|
| [Gemma 2](https://huggingface.co/google/gemma-2-2b-it) 2024 | Gemma koşulları, 2B metin | Görüntü alamadığı için M03 doğrudan yarışına giremez |
| [Gemma 3](https://huggingface.co/google/gemma-3-4b-it) 2025 | Gemma, 4B IT çok kipli | Küçük ışık kırpması ve ardışık görüntüde eşit token sayısı |
| [PaliGemma 2](https://huggingface.co/google/paligemma2-3b-pt-224) 2024 | Gemma, 3B PT 224 | Görev uyarlaması isteyen temel model. Etiketsiz sohbet kıyası geçersiz |
| [Gemma 4](https://ai.google.dev/gemma/docs/core/model_card_4) 2026 | Apache-2.0. E2B 2,3B etkin, gömmelerle 5,1B. E4B 4,5B ve 8B | Y MMMU Pro E2B %44,2 / E4B %52,6. Trafik niyeti isabetine çevrilmez |
| [Qwen2.5-VL 3B](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct/blob/main/LICENSE) 2025 | Qwen Research License | Nesne konumlandırma ile sözlü iddia ve iz kimliğini eşleştir |
| [Qwen3-VL 2B](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct) 2025 | Apache-2.0 | Düşük bellekli görsel taban. 2B etiketi toplam canlı bellek değildir |
| [LLaVA-OneVision 0.5B](https://huggingface.co/lmms-lab/llava-onevision-qwen2-0.5b-ov) 2024 | Apache-2.0 kartı | Tek ve çok görüntü arası transfer. Düşük model boyutunda erken niyet kaybını ara |
| [InternVL ve DiT](../../src/frozen.py#L15) | Yerel VLM 2.088.982.016 tensör elemanı. Türetilmiş lisans ayrıca kontrol edilmeli | L n=3, medyan 438,31 ms, P95 895,91 ms. İlk alan 89,67 ms. Tam cümle süresiyle aynı ölçü değil |

**Yerleşim hesabı.** [Üretici BF16 tablosu](https://ai.google.dev/gemma/docs/core) E2B için yaklaşık 10.872 MiB, E4B için yaklaşık 17.071 MiB karşılığı bildiriyor. [Flow süreç tepesi](../../reports/astra/live19/gpu.csv) 12.020 MiB ile toplandığında GPU 0'da 24.564 MiB kapasiteden sırasıyla 1.672 MiB kalır veya 4.527 MiB aşım beklenir. Bu kaba eşik ekran, bağlam, geçici tensör ve işçi farkını bütünüyle içermez. GPU 1 de 19. deneyde 18.641 MiB gördü. Bu nedenle bir modelin kartını değiştirmek tek başına sığma kanıtı olamaz. Aynı anda eski görsel omurgayı açık tutarak kıyas yapmak elendi. İlk sıra çevrimdışı 100 sahne, sonra tek kodlayıcılı DiT köprüsü. Çıktıdan ayrıştırma başarısı, nesneyle bağlanma, Brier ve tehlikeli iyimser iddia oranını ayrı raporla.

## 3. Tek üreticiye yığılma, örnekleme ve erişilebilir tavan

**Soru.** M11 geometriyi mi seviyor, yoksa Flow ve DiT fiziksel olarak hiç seçilebilir değil mi? [Kare 581](../../reports/astra/live19/audit.json) M26 ve BEV birlikteyken üst sıralama Geo 2. M26 çıkınca ilk oy Flow 4, fizik kontrolünden sonra Flow 5. M26'nın aday başına sekiz adımının herhangi birinde 32 komşunun yarısı örtüşürse maske uygulanıyor. Komşular kalibre edilmiş bağımsız çarpışma örnekleri değildir. Bu marjı ölçmeden küçültmek güvenlik gevşetmesi olur. Birikmenin ayrıştırılması için her aileye ayrı biçimde taslak sayısı, maske öncesi geçerlilik, M26 riskinin hangi saniyede yükseldiği, M11 logit dağılımı, ilk seçim, veto ve onay sayıları gerekir.

| Çalışma | Mimari veya ölçüm | V4'te nasıl yanlışlanır? |
|---|---|---|
| [Qwen-Drive 1.0](https://arxiv.org/abs/2609.00111) | 3B, soru yanıtlama ve planlama ortak görsel-dil omurgasına bağlı. L 4B taban dosyası 4.539.265.536 eleman, ek planlayıcı ayrı. 6 tekrar M07 medyan 1098,05 ve P95 1111,01 ms | Önek önbelleği aynı karede altı örnekle sınırlı. Kamera yönü, kesit ve dinamik durum değişiyorsa anahtar değişmeli |
| [ReCogDrive](https://arxiv.org/abs/2506.08052) | Y 89,6 PDMS. L 2B RL kontrol noktası, DiT başlığı medyan 49,88, P95 51,08 ms. Bağlam medyan 167,64 ms | Yalnız DiT başlığı VLM dahil uçtan uca süreyle kıyaslanamaz. DDIM2 ve 5 aynı ilk gürültüyle test edilir |
| [DiffusionDrive](https://github.com/hustvl/DiffusionDrive) | MIT kod, ResNet-34 ve çok modlu çapalar. Y NAVSIM 88,1 PDMS ve RTX 4090'da 45 FPS | A5000'de yeniden ölç, gerçek kamera ve harita girdisini eşle. Her çapa için en yakın güvenli aday mesafesi |
| [DiffusionDriveV2](https://arxiv.org/abs/2512.07745) | Y NAVSIM v1 91,2 PDMS ve v2 85,5 EPDMS. RL kısıtlı kısaltılmış yayılım | İki protokol arasında skor farkı performans kaybı sayılamaz. Öğretmen ile değerlendirici paylaşılırsa puan sızıntısı ara |
| [FeasibleFlow](https://arxiv.org/abs/2609.23488) ve [DPM-Solver](https://arxiv.org/abs/2206.00927) | Tek adımlı fizibilite öğrenimi ile çok adımlı olasılık akışı için sayısal integrasyon farklı işlemlerdir | DPM zaman ve gürültü parametrelemesi eşleşmedikçe DiT'ye takılamaz. FeasibleFlow için hazır aktarılabilir checkpoint doğrulanmadı |
| [Hydra-MDP](https://arxiv.org/abs/2406.06978), [PLUTO](https://arxiv.org/abs/2404.14327), [CoPlanner](https://arxiv.org/abs/2509.17080) | Çok hedefli damıtma, taklit planlayıcı ve ortak geçmişe sahip koşullu gelecekler | Harita bağımlı öğretmen sadece eğitimde. M11 tek seçim, iki geleceğin ortak ilk hareketi kontrol edilir |

**Sentez.** Fiziksel QA'da sabit sekiz düğüm, 0,5 s aralık, x ileri, y sağ, yaw sağ pozitif radyan. Yeniden örnekleme sonrası kümülatif yay uzunluğu ile hız sınanmalı. Yönü ±π çevresinde önce aç. Hareketsiz adayda eğriliği hızla bölme. Aynı girişte altı aday için raporlanacak kayıp, bağımsız hakem skorunda en iyi geçerli aday eksi fiili seçilendir. 18'li havuz ile tekil 6'lı kaynak için hem eşit K hem doğal bütçe gösterilir. Eşit K örneklemesi değerlendirme içindir. Sürüş seçimine kaynak kotası eklenmez.

## 4. Dünya modelinin katkısı ve seçicinin bilgi taşıması

**Soru.** Tek frame müdahalesinde M26'nın marjinal katkısı sürüş boyunca da kalıyor mu? [KNN yaklaşımı](../../src/future_world.py) gözlenen aktör hareketi ve iki saniye sonraki aday pozundan komşuları getiriyor. 4 saniye boyunca sabit hızdan sapmaları kullanıyor. 32 komşu için örtüşme frekansı 1/32 çözünürlüklü. Bu yoğunluk epistemik olasılık etiketi değildir. [WoTE](https://arxiv.org/abs/2504.01941) çevrimiçi aday değerlendirmesini, [Auto-JEPA](https://arxiv.org/abs/2607.29031) niyete koşullu gizli gelecek fikrini gündeme getiriyor. Birincide seçiciyle aynı dağılıma bağımlılık, ikincide yetersiz çeşitlilikte temsillerin çökmesi riski var. 28 eğitim günlüğünde yeni büyük dünya modelini sıfırdan kurmak elendi.

| L · bölüm ve deney | ADE m | FDE m | Hata P95 m |
|---|---:|---:|---:|
| 7 doğrulama günlüğü sabit hız | 0,7796 | 1,7851 | 3,7934 |
| Önceki 35 eğitim günlüğü | 0,7326 | 1,6762 | 3,4592 |
| Oturumları ayrılmış 28 eğitim günlüğü | 0,7416 | 1,6981 | 3,5048 |

[Ham karşılaştırma](../research/emergent_research/session_split.md). Ölçü gelecekteki ego konumuyla koşullandırıldı. Girdi dağılımındaki farkın etkisini ayrıca görmek için kalibrasyonda gerçek gelecek yerine yalnız o an üretilen adayla ikinci hata ölçümü yapılmalı. Tahmin iyileşmesi komutun doğruluğunu kendiliğinden göstermez. [19. aynı girdi](../../reports/astra/live19/audit.json) tahmini çıkarınca maksimum komut farkı 0,050715. BEV özellik desteğinin tekil çıkarımı sıfır. Yönetici, yönlendirici ve GRU çarpımının her biri için de sıfır. Çalışan bir işlemin yararlı bir sinyal üretmekten farklı olduğunu bu bulgu gösteriyor.

**Seçici tasarımı.** [DRAMA](https://arxiv.org/abs/2408.03601) üzerinden SSM durumu, [nedensel dikkat](https://arxiv.org/abs/1706.03762) üzerinden sınırlı geçmişin doğrudan sorgulanması ve [çok zaman ölçekli RL](https://arxiv.org/abs/2506.23771) üzerinden öğrenilmiş sonlanma karşılaştırılacak. GRU'nun sabit skaler ekleme kusuru için aday×durum etkileşimi ilk adım oldu. Tekil logit farkı tanımlanabilir olsa da rota yeterliliği için aynı rota başlangıcından hafıza sıfırlama, sıra karıştırma ve geçmişi bir kare öteleme karşı olguları gerekir. Rota başlangıcında durum sıfırlanır. Veto, aynı seçimin belleğini ikinci kez ilerletemez.

[Risk duyarlı RL](https://arxiv.org/abs/2403.06323) ve [conformal hareket planlama](https://arxiv.org/abs/2210.10254) iki ayrı araçtır. Birinde amaç dağılım kuyruğunu önemser, diğerinde belirsizlik kümesinin marjinal kapsamı sınanır. Kalibrasyonun birimi bağımsız oturumdur. Sekiz kalibrasyon günlüğü ile tek yanlı %95 sonlu bölünmüş conformal sıra indeksi ceil(9×0,95)=9, mevcut 8 gözlemin üzerindedir. Bu düzeyde dağılımdan bağımsız sonlu bir %95 sınır iddiası elenir. En az 19 bağımsız kalibrasyon birimi gerekir. Koşullu ve OOD kapsamı ayrıca değerlendirilir. Brier, güvenilirlik eğrisi, kapsama karşı çekimserlik ve yoğunluk dilimleri raporlanır.

## 5. Elektronik fren önceliği ve aktarım fiziği

**Soru.** Duruştaki türev zirvesi, aktüatörün fren torku, vites, zaman örneklemesi ve kontrolcü değişimi arasında nasıl ayrıştırılır? [E izi](../../reports/astra/E_lead_resume_slew.csv) komut anında 0,29183 m/s, sonraki örnekte 0,00290 m/s. 50 ms'de ortalama ivme yaklaşık −5,78 m/s². Sonraki ivme −0,044. Farkın 0,05 s'ye bölümü 114,69 m/s³. Sadece bırakma filtresini ağırlaştırmak daha önce oluşmuş fiziksel hızı geri alamaz. Aynı senaryonun [D kolunda](../../reports/astra/D_lead_resume_slew.csv) fren darbesi daha erken oluştu. Pencere kaydırarak konfor kazancı yazılması reddedildi.

| L · kontrol | Bırakma ham P95 / tepe m/s³ | Tüm iz tepe | Sınır dışı kare |
|---|---|---:|---:|
| Örtülü B → E | 6,56 / 7,72 → 6,41 / 10,15 | 25,31 → 25,30 | 0 → 0 |
| Ön araç B → E | 7,23 / 133,65 → 6,19 / 114,69 | 133,65 → 114,69 | 1 → 0 |
| Ön araç C ve D | 0 / 0 | 185,64 ve 152,31 | 1 ve 1 |

[Gerçek tekrarlar](../../reports/astra/physics.csv) tarihsel oranlı tezgâhta yapıldı. Otomatik şanzımanlı [87. adım](../../reports/astra/live19.approach.csv) ayrıca 4,617 m/s². İki bitişik boş vites adımında dahi fren varken tork yükselmiş olması yalnız gaz talebiyle açıklamayı zayıflatıyor. [Kim 2024](https://doi.org/10.3390/machines12040239) kavrama transferinde titreşim ve tork yönetimini ele alıyor. MKZ simülatöründe aynı dahili tork yetkisi yok. Parametre aktarımı yerine vites öncesi hız, eğim, pedal ve beklenen tork ivmesi ile geçiş yanıtı tanılanmalı.

**Karar.** [Ruckig](https://arxiv.org/abs/2105.04830) jerk-sınırlı erişim fikrini ölçülen duruma uygula. Sabit pozitif j ile negatif a değerini sıfıra döndürmek için gereken hız kaybı a²/(2j). 4 m/s³ ve −2 m/s² için 0,5 m/s gerekir. Kalan hız daha düşükse fren bırakma planı önceden başlamalı. [Düşük boyutlu artık MPC](https://arxiv.org/abs/2412.03874) ile [L4acados](https://arxiv.org/abs/2411.19258) doğrudan çok büyük ağ yerine sınırlı yerel hata modeli denemeyi destekliyor. [Örneklemeli bariyer](https://arxiv.org/abs/2103.03677) sıfır mertebe tutucu ve ölçüm belirsizliğini hesaba katmalı. Sadece sürekli zaman koşulunu 20 Hz'de değerlendirmek güvenlik ispatı sağlamaz. M13 yeni yol seçemez. BRK tetiklenince 0,95 aynı karede uygulanır. Farklı sürüş rejimlerinde tork, eğim, vites ve doğrudan fiziksel ivme kaydı olmadan mekanizma doğrulanmış sayılmaz.

## 6. Veri yaşı ve cihaz yerleşimi

**Soru.** Birikme sahne hesaplamasında mı, yoksa birleştirme noktasında mı? [CARLA 0.9.15](https://carla.readthedocs.io/en/0.9.15/adv_synchrony_timestep/) GPU sensörlerinin kare gecikmesi ihtimalini belirtir. [ROS 2 gecikme analizi](https://arxiv.org/abs/2101.02074) iletişim ve yürütücü bileşenlerini ayırmayı gerektirir. [Cyclone DDS](https://cyclonedds.io/docs/cyclonedds/latest/shared_memory/shared_mem_config.html) tarzı paylaşımlı bellek için değişken boyutlu JSON yerine üst sınırı belli bölümler ve ödünç tampon ömrü gerekir. CPU tarafında ortak bellek, otomatik olarak GPU'lar arası sıfır kopya anlamına gelmez.

**Ek araştırma deneyi.** [NVIDIA topoloji sorgusu](https://docs.nvidia.com/deploy/nvidia-smi/index.html) iki kartta 24.564 MiB, NODE yolu, NUMA 0 ve iki yönde okunabilir P2P bildirdi. [CUDA eş erişim](https://docs.nvidia.com/cuda/cuda-runtime-api/cuda_runtime_api/group__CUDART__PEER.html) yeteneği tek başına performansı söylemez. [Ölçüm kodu](evidence/measure_transfer.py) 10 ısınma ve 100 ölçüm, iki uç senkronizasyonu, BF16 birler tensörü, yalnız kopya, model yok. [Sıra 01](evidence/transfer_01.jsonl) 0→1 önce. [02](evidence/transfer_02.jsonl) ve [03](evidence/transfer_03.jsonl) ters sıra. JSON alanları sırasıyla P50, P95, P99 ve tepe ms. Aşağıdaki değer her sürecin P95'lerinin medyanıdır.

| Bayt ve yön | Cihazdan cihaza ms | Sabitlenmiş CPU ara tamponu ms |
|---|---:|---:|
| 288 · 0→1 | 0,02168 | 0,02931 |
| 288 · 1→0 | 0,03562 | 0,02683 |
| 3.879.936 · 0→1 | 0,63092 | 1,28489 |
| 3.879.936 · 1→0 | 4,28098 | 1,30990 |
| 18.662.400 · 0→1 | 2,23603 | 4,71980 |
| 18.662.400 · 1→0 | 16,68657 | 4,76246 |

Büyük boyut altı tam çözünürlüklü sentetik tampon, gerçek karışık çözünürlüklü rig değildir. Orta boyut 1263×1536 referans şeklidir. Aşağıdaki yük deneyinde güncel token sayısı ayrıca ölçüldü. Ters yönde dikkat çekici asimetri üç çalıştırmada da var. Kök neden olarak PCIe veya sürücü tek başına atanamaz. PyTorch doğrudan copy_ yolunun gerçekte hangi motoru kullandığı izlenmedi. **Seçim** 0→1 büyük tensör için doğrudan, 1→0 için host aktarımı ilk deney adayı. Kart yerlerini değiştirirken yalnız model sürelerine bakmak elendi. Kopya çakışması aşağıda ölçüldü. Canlı karar kuyruğunun yaşı ayrı bir sonuçtur.

Gelecek halka için sözleşme sürüm, oturum UUID, kamera, kaynak simülasyon zamanı, yayın zamanı, üretim sayacı, son geçerlik, boyut, dtype, stride, poz ve kalibrasyon özeti. Üretici yazım sırasında tek, tamamlandığında çift sıra yayınlar. Okur sıra sabit ve çiftken ödünç alır, işlem sonrası yeniden doğrular. Bellek düzeni acquire/release ve tüketici ömrü olmadan sıradan Python ataması yeterli değildir. Ego hareketi sadece geçerli paketi taşır. TTL dolunca STALE_DROP. M22'ye yeni zaman etiketi yapıştırarak eski üretim zamanı sıfırlanamaz.

## 7. Deney tasarımı ve geçerlilik

**Soru.** Farklı model hızları, hareketsizlik ve olayın hiç gerçekleşmemesi kazananı değiştirebilir mi? İncelenen beş değerlendirme ailesinde gözlemin birimi farklı. Bir protokolde alınan puanın diğerine dönüştürülmesi reddedildi.

| Kaynak | Protokolden alınan unsur | Uygulanmayacak çıkarım |
|---|---|---|
| [CARLA Leaderboard 2.0](https://leaderboard.carla.org/evaluation_v2_0/) | Rota bazında tamamlanma × ihlal cezası, sonlandırma nedenleri ve rota düzeyi toplama | Tüm filonun ortalama ilerlemesiyle ortalama cezayı çarpmak veya radar farklıyken resmî puan ilan etmek |
| [Bench2Drive](https://github.com/Thinklab-SJTU/Bench2Drive) | 220 rota, ayrı beceri grupları. Aynı beceriyi farklı geometri ve koşulda tekrarla | Sadece kısa görevler üzerinden kalıcı bellek ve dayanıklılık iddiası |
| [NAVSIM v2](https://github.com/autonomousvision/navsim) | İlk aşama ve devam sahnesi, EPDMS ve ilerleme bileşenleri. Aynı kayıtta hızlı karşı olgu | Günlükteki diğer sürücüler gerçek kapalı çevrimde aynı tepkiyi gösterirmiş gibi yorumlamak |
| [nuPlan](https://arxiv.org/abs/2403.04133) | Tepkisiz ve etkileşimli ajan ayrımı, açık ve kapalı döngü ölçülerini ayırma | HD şeridi sürücüye geçirip MAP_FREE demek |
| [Comfortably Stuck](https://arxiv.org/abs/2610.21741) | Durma yanlılığını ve segment tanımını ayrı denetleme | Frenlemenin hemen ardından duran aracı yalnız hareketli SG ile ödüllendirmek |

[NHTSA tipolojisi](https://rosap.ntl.bts.gov/view/dot/6281) ortak başlangıç hareketi, kritik olay ve kaçınma fırsatı ayrımı için 37 çarpışma öncesi sınıf sunar. Tasarımda arkadan yaklaşma, şerit kesişimi, yanal sürtme, görüşü kapanan geçiş ve yoldan çıkma riskleri bu mantıkla kodlanır. ABD'deki kaza sıklıklarını CARLA trafik dağılımına kopyalamak elendi. [ISO 34502](https://www.iso.org/standard/78951.html) senaryo temelli güvenlik incelemesi ile [ISO 21448](https://www.iso.org/standard/77490.html) algı ve işlev yetersizliği kapsamını ayırır. Doğru çalışan sensörde parlamayla yanlış renk, fiziksel sensör eksikliği ve yazılımın paket yutması farklı neden kodları alır. Bunlar tam ISO kapsamının kanıtı değildir.

[ASAM OpenSCENARIO dağılım mekanizması](https://publications.pages.asam.net/standards/ASAM_OpenSCENARIO/ASAM_OpenSCENARIO_XML/v1.3.1/09_reuse_mechanisms/09_03_parameter_distribution.html) mantıksal parametre ile somut koşu ayrımına dayanak. [Scenic ve VerifAI](https://arxiv.org/abs/2108.13796) kısıtlı üretim ve hata aramayı destekler. Tam rastgele örnekleme aynı kolay yolu fazla üretebilir. Yalnız başarısız köşelere yönelen üretim ise nüfus ortalamasını bozar. O yüzden sabit tabakalı test ve ayrı keşif havuzu, iki farklı örnekleme amacıyla ayrılır. Keşif başarısızlığı mevcut sınavdan örnek silme gerekçesi olamaz.

**Deneysel kontrol.** Ön hız, kapanma, fren mesafesi, aktör başlangıç gövdesi, kamera açısı ve semantik örtülme sırasıyla cebirsel, harita ve piksel denetiminden geçer. Örtülen yaya için aynı kameralı iki bağımsız hakem görüntüsü gerekir. Görünürlük, engel varken görünen yaya piksel sayısının engelsiz eş pozdaki sayıya oranıdır. Payda sıfırsa geçersiz. Araç yaklaşımı olayı önlediyse müdahale öncesi olay çizelgesi ayrıca kontrol edilir. Politikanın önleyici başarısı yanlışlıkla senaryo hatası olarak elenmez.

[HOTA](https://arxiv.org/abs/2009.07736) tespit ve eşleme doğruluğunu birlikte inceler. Uzun kayıplarda IDF1 ve kamera devir kopma sayıları ayrıca gerekir. Konfor için 50 ms ham fizik farkı, beş örnek ikinci derece SG, hareketli bölüm ve BRK çevresini ayrı tut. Özgün lojik değişiyorsa Bench2Drive'un resmî çıktısı olduğu ileri sürülmez. Hata başına km ve her 100 olayda temas ölçüleri ayrı verilir. Uzun maratonda tek ihlal dört kısa testle aynı ağırlıkta değildir.

**Güç ve çıkarım.** [Eşli bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html) birim olarak kareyi değil oturumu tekrar örnekler. [Grup ayrımı](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html) ile coğrafi ayrım ayrı hipotezlerdir. Oturum ve bölge etiketi bilinmiyorsa genelleme sonucu açık kalır. [Sayısal güç planı](TEST_ENGINEERING_PLAN.md) ikili olaylara ayrı gereksinim koyar. Örneklem gücü yeterli olmadan fark yok demek veya 30 Hz video karelerini bağımsız n saymak elendi.

## Kaynak dizini

[Zotero içe aktarımı için 63 kayıt](references.bib). Tam yazar alanları BibTeX dosyasındadır. İkincil kod ve model bağlantıları ilgili tablolardadır. DOI verilmeyen yazılım ve standart sayfalarında kararlı URL ve sürüm kullanılmıştır. İlave dikkat kaynağı [Vaswani ve arkadaşları, 2017](https://arxiv.org/abs/1706.03762).

- **arXiv250307465** · Ao Wang ve ark. (2025). [YOLOE: Real-Time Seeing Anything](https://arxiv.org/abs/2503.07465). [DOI](https://doi.org/10.48550/arXiv.2503.07465)
- **arXiv220314360** · Jinkun Cao ve ark. (2022). [Observation-Centric SORT: Rethinking SORT for Robust Multi-Object Tracking](https://arxiv.org/abs/2203.14360). [DOI](https://doi.org/10.48550/arXiv.2203.14360)
- **arXiv240117270** · Tianheng Cheng ve ark. (2024). [YOLO-World: Real-Time Open-Vocabulary Object Detection](https://arxiv.org/abs/2401.17270). [DOI](https://doi.org/10.48550/arXiv.2401.17270)
- **arXiv230311926** · Shihao Wang ve ark. (2023). [Exploring Object-Centric Temporal Modeling for Efficient Multi-View 3D Object Detection](https://arxiv.org/abs/2303.11926). [DOI](https://doi.org/10.48550/arXiv.2303.11926)
- **arXiv240519620** · Wenchao Sun ve ark. (2024). [SparseDrive: End-to-End Autonomous Driving via Sparse Scene Representation](https://arxiv.org/abs/2405.19620). [DOI](https://doi.org/10.48550/arXiv.2405.19620)
- **arXiv250608052** · Yongkang Li ve ark. (2025). [ReCogDrive: A Reinforced Cognitive Framework for End-to-End Autonomous Driving](https://arxiv.org/abs/2506.08052). [DOI](https://doi.org/10.48550/arXiv.2506.08052)
- **arXiv260900111** · Xin Zhou ve ark. (2026). [Qwen-Drive-1.0: An Initial Step towards a Vision-Language Foundation Model for Autonomous Driving](https://arxiv.org/abs/2609.00111). [DOI](https://doi.org/10.48550/arXiv.2609.00111)
- **arXiv241115139** · Bencheng Liao ve ark. (2024). [DiffusionDrive: Truncated Diffusion Model for End-to-End Autonomous Driving](https://arxiv.org/abs/2411.15139). [DOI](https://doi.org/10.48550/arXiv.2411.15139)
- **arXiv250309594** · Katrin Renz ve ark. (2025). [SimLingo: Vision-Only Closed-Loop Autonomous Driving with Language-Action Alignment](https://arxiv.org/abs/2503.09594). [DOI](https://doi.org/10.48550/arXiv.2503.09594)
- **arXiv240212289** · Xiaoyu Tian ve ark. (2024). [DriveVLM: The Convergence of Autonomous Driving and Large Vision-Language Models](https://arxiv.org/abs/2402.12289). [DOI](https://doi.org/10.48550/arXiv.2402.12289)
- **arXiv251207745** · Jialv Zou ve ark. (2025). [DiffusionDriveV2: Reinforcement Learning-Constrained Truncated Diffusion Modeling in End-to-End Autonomous Driving](https://arxiv.org/abs/2512.07745). [DOI](https://doi.org/10.48550/arXiv.2512.07745)
- **arXiv240606978** · Zhenxin Li ve ark. (2024). [Hydra-MDP: End-to-end Multimodal Planning with Multi-target Hydra-Distillation](https://arxiv.org/abs/2406.06978). [DOI](https://doi.org/10.48550/arXiv.2406.06978)
- **arXiv220600927** · Cheng Lu ve ark. (2022). [DPM-Solver: A Fast ODE Solver for Diffusion Probabilistic Model Sampling in Around 10 Steps](https://arxiv.org/abs/2206.00927). [DOI](https://doi.org/10.48550/arXiv.2206.00927)
- **arXiv260923488** · Xiang Li ve ark. (2026). [FeasibleFlow: One-Step Joint Transport of Configuration Feasibility and Trajectories for End-to-End Driving](https://arxiv.org/abs/2609.23488). [DOI](https://doi.org/10.48550/arXiv.2609.23488)
- **arXiv250917080** · Ruiguo Zhong ve ark. (2025). [CoPlanner: An Interactive Motion Planner with Contingency-Aware Diffusion for Autonomous Driving](https://arxiv.org/abs/2509.17080). [DOI](https://doi.org/10.48550/arXiv.2509.17080)
- **arXiv240306323** · Kaiwen Wang ve ark. (2024). [A Reductions Approach to Risk-Sensitive Reinforcement Learning with Optimized Certainty Equivalents](https://arxiv.org/abs/2403.06323). [DOI](https://doi.org/10.48550/arXiv.2403.06323)
- **arXiv210504830** · Lars Berscheid ve ark. (2021). [Jerk-limited Real-time Trajectory Generation with Arbitrary Target States](https://arxiv.org/abs/2105.04830). [DOI](https://doi.org/10.48550/arXiv.2105.04830)
- **arXiv260729031** · Jiwei Yang ve ark. (2026). [Auto-JEPA: A Latent World Model of Continuous Intent for End-to-End Autonomous Driving](https://arxiv.org/abs/2607.29031). [DOI](https://doi.org/10.48550/arXiv.2607.29031)
- **arXiv240803601** · Chengran Yuan ve ark. (2024). [DRAMA: An Efficient End-to-end Motion Planner for Autonomous Driving with Mamba](https://arxiv.org/abs/2408.03601). [DOI](https://doi.org/10.48550/arXiv.2408.03601)
- **arXiv250623771** · Guizhe Jin ve ark. (2025). [Multi-Timescale Hierarchical Reinforcement Learning for Unified Behavior and Control of Autonomous Driving](https://arxiv.org/abs/2506.23771). [DOI](https://doi.org/10.48550/arXiv.2506.23771)
- **arXiv240304133** · Napat Karnchanachari ve ark. (2024). [Towards learning-based planning:The nuPlan benchmark for real-world autonomous driving](https://arxiv.org/abs/2403.04133). [DOI](https://doi.org/10.48550/arXiv.2403.04133)
- **arXiv240603877** · Xiaosong Jia ve ark. (2024). [Bench2Drive: Towards Multi-Ability Benchmarking of Closed-Loop End-To-End Autonomous Driving](https://arxiv.org/abs/2406.03877). [DOI](https://doi.org/10.48550/arXiv.2406.03877)
- **arXiv210303677** · Joseph Breeden ve ark. (2021). [Control Barrier Functions in Sampled-Data Systems](https://arxiv.org/abs/2103.03677). [DOI](https://doi.org/10.48550/arXiv.2103.03677)
- **arXiv241119258** · Amon Lahr ve ark. (2024). [L4acados: Learning-based models for acados, applied to Gaussian process-based predictive control](https://arxiv.org/abs/2411.19258). [DOI](https://doi.org/10.48550/arXiv.2411.19258)
- **arXiv210102074** · Tobias Kronauer ve ark. (2021). [Latency Analysis of ROS2 Multi-Node Systems](https://arxiv.org/abs/2101.02074). [DOI](https://doi.org/10.48550/arXiv.2101.02074)
- **arXiv261021741** · Emad Aghajanzadeh ve ark. (2026). [Comfortably Stuck: Evaluation Pitfalls in Bench2Drive's Closed-Loop Protocol](https://arxiv.org/abs/2610.21741). [DOI](https://doi.org/10.48550/arXiv.2610.21741)
- **arXiv210813796** · Kesav Viswanadha ve ark. (2021). [Addressing the IEEE AV Test Challenge with Scenic and VerifAI](https://arxiv.org/abs/2108.13796). [DOI](https://doi.org/10.48550/arXiv.2108.13796)
- **arXiv240800714** · Nikhila Ravi ve ark. (2024). [SAM 2: Segment Anything in Images and Videos](https://arxiv.org/abs/2408.00714). [DOI](https://doi.org/10.48550/arXiv.2408.00714)
- **arXiv250213923** · Shuai Bai ve ark. (2025). [Qwen2.5-VL Technical Report](https://arxiv.org/abs/2502.13923). [DOI](https://doi.org/10.48550/arXiv.2502.13923)
- **arXiv250109898** · Bowen Wen ve ark. (2025). [FoundationStereo: Zero-Shot Stereo Matching](https://arxiv.org/abs/2501.09898). [DOI](https://doi.org/10.48550/arXiv.2501.09898)
- **arXiv200907736** · Jonathon Luiten ve ark. (2020). [HOTA: A Higher Order Metric for Evaluating Multi-Object Tracking](https://arxiv.org/abs/2009.07736). [DOI](https://doi.org/10.48550/arXiv.2009.07736)
- **arXiv241203874** · Yaoyu Li ve ark. (2024). [Learning Based MPC for Autonomous Driving Using a Low Dimensional Residual Model](https://arxiv.org/abs/2412.03874). [DOI](https://doi.org/10.48550/arXiv.2412.03874)
- **arXiv250604218** · Wei Cao ve ark. (2025). [Pseudo-Simulation for Autonomous Driving](https://arxiv.org/abs/2506.04218). [DOI](https://doi.org/10.48550/arXiv.2506.04218)
- **arXiv240609414** · Lihe Yang ve ark. (2024). [Depth Anything V2](https://arxiv.org/abs/2406.09414). [DOI](https://doi.org/10.48550/arXiv.2406.09414)
- **arXiv230305499** · Shilong Liu ve ark. (2023). [Grounding DINO: Marrying DINO with Grounded Pre-Training for Open-Set Object Detection](https://arxiv.org/abs/2303.05499). [DOI](https://doi.org/10.48550/arXiv.2303.05499)
- **arXiv241118933** · Yunyang Xiong ve ark. (2024). [Efficient Track Anything](https://arxiv.org/abs/2411.18933). [DOI](https://doi.org/10.48550/arXiv.2411.18933)
- **arXiv221010254** · Lars Lindemann ve ark. (2022). [Safe Planning in Dynamic Environments using Conformal Prediction](https://arxiv.org/abs/2210.10254). [DOI](https://doi.org/10.48550/arXiv.2210.10254)
- **arXiv250401941** · Yingyan Li ve ark. (2025). [End-to-End Driving with Online Trajectory Evaluation via BEV World Model](https://arxiv.org/abs/2504.01941). [DOI](https://doi.org/10.48550/arXiv.2504.01941)
- **arXiv240803326** · Bo Li ve ark. (2024). [LLaVA-OneVision: Easy Visual Task Transfer](https://arxiv.org/abs/2408.03326). [DOI](https://doi.org/10.48550/arXiv.2408.03326)
- **arXiv230408069** · Yian Zhao ve ark. (2023). [DETRs Beat YOLOs on Real-time Object Detection](https://arxiv.org/abs/2304.08069). [DOI](https://doi.org/10.48550/arXiv.2304.08069)
- **arXiv240414327** · Jie Cheng ve ark. (2024). [PLUTO: Pushing the Limit of Imitation Learning-based Planning for Autonomous Driving](https://arxiv.org/abs/2404.14327). [DOI](https://doi.org/10.48550/arXiv.2404.14327)
- **arXiv180104381** · Mark Sandler ve ark. (2018). [MobileNetV2: Inverted Residuals and Linear Bottlenecks](https://arxiv.org/abs/1801.04381). [DOI](https://doi.org/10.48550/arXiv.1801.04381)
- **NHTSA** · Najm, Wassim G. ve ark. (2007). [Pre-crash scenario typology for crash avoidance research (DOT HS 810 767)](https://rosap.ntl.bts.gov/view/dot/6281).
- **ISO34502** · ISO (2022). [ISO 34502 Road vehicles — Test scenarios for automated driving systems — Scenario based safety evaluation framework](https://www.iso.org/standard/78951.html).
- **SOTIF** · ISO (2022). [ISO 21448 Road vehicles — Safety of the intended functionality](https://www.iso.org/standard/77490.html).
- **ASAM** · ASAM (sürüm belgesi). [OpenSCENARIO XML v1.3.1 §9.3 Parameter value distribution file](https://publications.pages.asam.net/standards/ASAM_OpenSCENARIO/ASAM_OpenSCENARIO_XML/v1.3.1/09_reuse_mechanisms/09_03_parameter_distribution.html).
- **CARLA** · CARLA Team (sürüm belgesi). [Evaluation Criteria for the Leaderboard 2.0](https://leaderboard.carla.org/evaluation_v2_0/).
- **Clock** · CARLA Team (sürüm belgesi). [Synchrony and time-step, CARLA 0.9.15](https://carla.readthedocs.io/en/0.9.15/adv_synchrony_timestep/).
- **Kim** · Kim, Sooyoung (2024). [Experimental Investigation and Control of Driveline Torsional Vibrations during Clutch-to-Clutch Shifts of Electrified Vehicles](https://www.mdpi.com/2075-1702/12/4/239). [DOI](https://doi.org/10.3390/machines12040239)
- **Taco** · Wang, Yiran ve ark. (2025). [TacoDepth: Towards Efficient Radar-Camera Depth Estimation with One-stage Fusion](https://openaccess.thecvf.com/content/CVPR2025/papers/Wang_TacoDepth_Towards_Efficient_Radar-Camera_Depth_Estimation_with_One-stage_Fusion_CVPR_2025_paper.pdf).
- **CUDA** · NVIDIA (sürüm belgesi). [CUDA Runtime API • Peer Device Memory Access](https://docs.nvidia.com/cuda/cuda-runtime-api/cuda_runtime_api/group__CUDART__PEER.html).
- **Topo** · NVIDIA (sürüm belgesi). [NVIDIA System Management Interface](https://docs.nvidia.com/deploy/nvidia-smi/index.html).
- **DDS** · Eclipse Foundation (sürüm belgesi). [Cyclone DDS • Shared memory configuration](https://cyclonedds.io/docs/cyclonedds/latest/shared_memory/shared_mem_config.html).
- **Group** · scikit-learn developers (sürüm belgesi). [GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html).
- **Paired** · SciPy developers (sürüm belgesi). [scipy.stats.bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html).
- **G4** · Google DeepMind (2026). [Gemma 4 model card](https://ai.google.dev/gemma/docs/core/model_card_4).
- **G4RAM** · Google DeepMind (2026). [Gemma 4 inference memory requirements](https://ai.google.dev/gemma/docs/core).
- **G2** · Google (2024). [Gemma 2 2B IT](https://huggingface.co/google/gemma-2-2b-it).
- **G3** · Google (2025). [Gemma 3 4B IT](https://huggingface.co/google/gemma-3-4b-it).
- **PG** · Google (2024). [PaliGemma 2 3B PT 224](https://huggingface.co/google/paligemma2-3b-pt-224).
- **Q3** · Qwen (2025). [Qwen3-VL 2B Instruct](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct).
- **Q25** · Qwen (2025). [Qwen2.5-VL 3B Instruct](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct).
- **FAST** · CASIA-LMC-Lab (2023). [FastSAM](https://github.com/CASIA-LMC-Lab/FastSAM).

## Yük altında aktarım

**Soru.** Boş kartlarda görülen yön farkı, aynı yerleşimde model işçileri çalışırken ve gerçek sensör verisi gelirken sürüyor mu? Tek bir M03 seçimi M08 için ne kadar ek iş gerektiriyor?

**Kaynak ve deney.** [nvidia-smi topo -m, P2P, PCIe ve IOMMU gözlemi](../../reports/pre_antigravity/topology.txt) iki kart arasında NODE, NUMA 0, CPU 0–23 ve 48–71 gösterdi. İki yönde P2P okuma ve yazma OK, CUDA eş erişim sorgusu olumlu. PCIe üst sınırı iki kartta Gen3 ×16, ön ölçümde GPU 0 Gen3 ×16 ve GPU 1 Gen2 ×16. Ortak yük pencerelerinde her ikisi de Gen3 ×16. Görünür IOMMU grubu sıfır. Bununla BIOS veya çekirdekte IOMMU kapalı sonucuna varılamaz. Bağlantı yeteneği ve fiilen seçilen DMA yolu ayrıdır. Asimetriyi yalnız bağlantı hızına atfetmek için kanıt yok.

**Yöntem.** [Yük düzeneği](../../scripts/benchmark_load.py) ve [pencere hesabı](../../scripts/summarize_load.py) her tekrarda yeni işçiler başlatır. Aynı CARLA sunucusu Town04 dünyasını yeniden yükler. Altı RGB, ön radar ve hakem akışı gerçek, araçlar sabit. İşçiler geçmiş örtülü yaya görüntülerinden çıkarım yapar. Trafik üreten kameralar aynı anda çalışır, bu görüntüler işçilerin girdisi değildir. CPU tarafı live19 karar yolunu ve sabitlenmiş giriş durumunu 20 Hz zamanlayıcıyla tekrarlar. M14, M28 ve dönüş değerli yazıcı çalışır. CARLA komutu uygulanmaz. M11 yeniden seçimi, tam Guardian, M23 tazeliği ve zincirin tamamı ölçüme dahil değildir.

BF16 kopya işçisi ayrı bir CUDA bağlamı kullanır, her kartta 320 MiB ek gözlendi. Yön ve kopya sırası dönüşümlü. Her kopyada iki uç tamamlanması, sabitlenmiş bellek yolunda ayrıca ilk bacağın tamamlanması beklenir. Zaman, başlatma ve kuyruk beklemesini de içerir. İlk işçinin bitişi öncesi son ortak monitör örneği kesim noktasıdır. Monitör örnek aralığı dışındaki tepe kaçabilir. Bu pencere eşzamanlı hizmet yükünü gösterir, her modülün her mikrosaniyede GPU kullandığını göstermez. [Ham diziler ve özetler](../../reports/pre_antigravity/) aynı numarayı taşır.

| BF16 şekil ve yön | Boş P95 doğrudan / sabitlenmiş ms | Yükte P95 doğrudan / sabitlenmiş ms | Tekrarlar |
|---|---:|---:|---|
| 1263×1536 0→1 | 0,631 / 1,285 | 0,718 / 0,927 | 1–3 |
| 1263×1536 1→0 | 4,281 / 1,310 | 3,659 / 1,004 | 1–3 |
| 1264×1536 0→1 | ölçülmedi | 0,670 / 1,042 | 4–6 |
| 1264×1536 1→0 | ölçülmedi | 3,717 / 0,958 | 4–6 |
| 6×8×3 1→0 | 0,036 / 0,027 | 2,407 / 2,055 | 4–6 |
| 6×3×540×960 1→0 | 16,687 / 4,762 | 11,120 / 4,872 | 4–6 |

Her hücre üç P95'in medyanıdır. 1263 ve 1264 birleştirilmedi. İkinci seri [gerçek bağlamın](../../reports/pre_antigravity/load4/heads.jsonl) bir token daha uzun çıkması üzerine eklendi. Yüklü, küçük pakette de yüksek P95 çıkıyor. Bu ölçüm senkronizasyonlu sürekli baskı deneyidir. Tek başına bayt sayısını küçültmek kuyruk maliyetini çözmüyor. Yükle bazı sürelerin düşmesi hızlanma iddiası sağlamaz. CARLA süreç kullanım tepesi tekrarlar arasında 7106'dan 4318 MiB'ye kadar değişti. Saat, trafik sırası ve bellek yerleşimini bağımsız kontrol eden bir nedensellik testi yapılmadı.

| Tekrar | Ortak s | Sensör karesi | CPU n | CPU P95 / zamanlayıcı dahil P95 ms | GPU 0 / 1 örneklenmiş tepe MiB |
|---|---:|---:|---:|---:|---:|
| 1 | 7,938 | 94 | 159 | 16,845 / 16,980 | 17549 / 19139 |
| 2 | 7,803 | 88 | 156 | 16,688 / 16,784 | 17549 / 18399 |
| 3 | 7,863 | 85 | 157 | 16,810 / 16,901 | 17549 / 18317 |
| 4 | 7,189 | 79 | 144 | 16,790 / 16,930 | 17549 / 17680 |
| 5 | 7,153 | 77 | 143 | 17,035 / 17,175 | 17549 / 17125 |
| 6 | 7,892 | 91 | 158 | 17,845 / 17,936 | 17549 / 16656 |

**Karar.** 917/917 CPU ölçümü bir kopyayla çakıştı. Bu süreç CUDA cihazı görmüyor ve kontrol adımı bir CUDA olayı veya veri kopyası beklemiyor. Zamanlayıcı dahil en yüksek tek örnek 20,593 ms. Sonuç bu bağımsız kontrol tezgâhında 25 ms eşiğini karşılıyor. 514 sensör karesi ayrı akışta geldi. Canlı uçtan uca zamanlama ve uzun süreli sızıntı kanıtı açık. 0→1 tek bağlamı doğrudan aktarmak ve 1→0 yönünde mümkünse yalnız seyrek sonuç döndürmek ilk tercih. Büyük ters dönüşte sabitlenmiş tamponla işçi düzeyinde kopya denenir. İki yönde her zaman doğrudan kopya ve hızlı kontrol iş parçacığında bekleme elendi.

**M08 bağımlılık hesabı.** [Kod](../../scripts/astra_intern.py#L20) eski görsel gövdenin ardından dil modeli gizli durumunu da hesaplar. İlk üç tekrarda bu ayrı bağlam çağrısının P95 değerleri 172,120 / 171,698 / 171,010 ms. Ortak G0 işçisi 4534 MiB, bunun içinde PyTorch ayrılmış canlı tepe 4229,32 MiB. G1 başlık süreci aynı PID'nin diğer kart kaydıdır. İlk tekrarda 414 MiB gözlendi. Bunlar iki bağımsız VLM olarak toplanmaz. Birinci tekrarda DiT P95 78,465 ms, bağlam aktarımı ayrı operasyondur. Ortak işçiden görsel gövdenin tek başına maliyeti çıkarılamaz. Gemma yanında gövdeyi tutan L2 deneyinde gövde tepe MiB, ileri geçiş süresi, adapter, kopya, alıcı ve kart toplamı tek yapılandırma altında ölçülmeden sığma kararı verilemez. [Deney kolları](ALTERNATIVE_MODELS_PLAN.md#m03-değişiminin-m08-maliyeti-ve-aktarım-kararı) ikinci bir dil modeline izin vermez.

### Yeni gözlem · ilk hareket öncesi semantik çelişki

Kilitli [kuyruk başlangıcında](../../reports/pre_antigravity/startup.json) güncel bağlam 1258×1536 oldu. [M03 ve DiT işçisi](../../reports/pre_antigravity/queue/heads.log) bağlam P95 205,014 ms verdi. 1263 ve 1264 örnekleriyle birlikte bu bulgu, farklı geçmiş hızlarında tek sabit dizi biçimine güvenmenin hatalı olacağını gösteriyor. Dolgu maskesi ve gerçek token sayısı her pakette kaydedilmeli. Birden fazla işçide farklı şekilde dizi kesme elendi. [Yükleyici uyarıları](../../reports/pre_antigravity/warnings.txt) InternVL tokenizer deseni ile SAM 2 video kontrol noktasının görüntü sınıfıyla açılmasını ayrıca incelemeyi gerektiriyor. Yükleyici uyarısı tek başına yanlış niyetin nedeni olarak gösterilemez.

[Karşı olgu](../../reports/pre_antigravity/queue_cf.jsonl) M06 denetimi kaldırıldığında riskin 1'den 0,182006'ya düştüğünü, seçilen adayın ve komutun sabit kaldığını gösterdi. [Üretici denklemi](../../src/astra_policy.py#L43) bu durumu açıklıyor. Başlangıç hızı sıfırken negatif ivmeli tüm geometrik adaylarda hareket süresi sıfır. Risk yalnız negatif ivmelerin bir kısmına katılıyor. Aynı aday matrisini [M26 özeti](../../src/future_world.py#L9) doğruluyor. Bu gözlem M06'nın genel etkisizliğini kanıtlamıyor, fakat başlangıçta M11'e ulaşan risk bilgisinin kaybolabildiğini gösteriyor. Deney önerisi aynı sahnenin farklı başlangıç hızlarında semantik özellik, aday konumu, sıralama ve komut farklarını ayrı kaydetmek. M06 riskini aday bazlı öğrenilen etkileşime bağlamak ayrı deney gerektirir. Sabit bir risk eşiğiyle komutu devralmak elendi.
