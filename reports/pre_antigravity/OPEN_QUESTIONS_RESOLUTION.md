# Faz 0 · Kanıt ve açık sorular

**KALAN AÇIKLAR** · Bu kayıt, sürüş onayı vermez. 17. maddedeki RTF yalnız gerçek sürekli koşudan çıkarılabilir. Arşivlerin tamamı için oturum anahtarı, tarihsel karşılaştırmalı video belleği deneyi ve tüm web kaynaklarının yayın tarihi mevcut değil. Boş hücre bilinmeyen ölçümdür.

## 1 · Sürüm kimliği

`git log --oneline -n 20`, `git status`, `git rev-parse HEAD`, `git rev-parse v4-astra-baseline-frozen`, `git rev-parse v4-astra-baseline-frozen^{commit}`, `git tag -v v4-astra-baseline-frozen` çıktısı dış arşivde phase0/git.txt. Temiz V4-Astra HEAD 0b114ca2e0f4cfa6ca868ff45fef45a9eb9aef34 ölçüm altyapısını, ebeveyni 3eead1a planları, onun ebeveyni d280f8bd7c40f93fb483775c8996b4dd1e676bc6 sürüş kodunu ve FULL_MODULE_AUDIT anlık görüntüsünü taşır. Ek açıklamalı etiket nesnesi 7c00d1d4c6499577c79c34f45f700396ecbe4b63 sonuncuya açılır. Kriptografik imza yok. Geçmiş değiştirilmedi.

## 2 · Kart ve dal ilişkisi

[CSV](checks/branch_map.csv) içinde Plan51 ayrı filtrelenir. 44 kartın öncelikleri 18/13/13, düzeyleri 18/26. scripts/benchmark_audit.py kart sayısı ve benzersiz dal anahtarı denetler. On ek Self-Fix kaydı ayrı, runner_base_commit etiketten önce boş.

|Kart|Açılım|Ek satır|
|---|---|---:|
|M08 çözücü|exp/l3-ddim2, exp/l3-ddim5, exp/l3-dpm-solver|2|
|Dünya modeli|exp/l4-wote, exp/l4-auto-jepa|1|
|Yerleşim|exp/l6-placement-p1, exp/l6-placement-p2, exp/l6-placement-p3|2|
|M03 değişince M08 koşullaması|exp/m08-vision-retained, exp/m08-context-bridge|2|

## 3 · Kaynaklar ve lisans

[64 kayıt](../../docs/audit/references.bib) ve [alan denetimi](phase0/sources.csv). Vaswani vd. 2017 eklendi. Qwen2.5-VL kayıt sonundaki yazar olmayan tarayıcı notu çıkarıldı. 27 yazar arXiv meta etiketinden alındı. scripts/audit_bibliography.py noktalama ve aksanları sadeleştirir. Web sayfasında citation_author olmaması eşleşme kanıtı sayılmaz. NHTSA başlığındaki rapor numarası ayrı alana taşındı. [ISO 34502](https://www.iso.org/standard/78951.html), [21448](https://www.iso.org/standard/77490.html), [Kim](https://www.mdpi.com/2075-1702/12/4/239) ve [TacoDepth](https://arxiv.org/abs/2504.11773) yayın sayfası/ön baskısı ile çapraz kontrol edildi. Otomatik HTTP hataları korundu. Tarihsiz hareketli belgelerde erişim yılı yayın yılı yerine yazılmadı.

|2026 kaydı|Kanıt ve ağırlık erişimi|
|---|---|
|[Zhou vd. Qwen-Drive](https://arxiv.org/abs/2609.00111)|[4B](https://huggingface.co/Qwen/Qwen-Drive-1.0-4B) API gated=false, safetensors var|
|[Li vd. FeasibleFlow](https://arxiv.org/abs/2609.23488)|Makale doğrulandı, kullanılabilir resmi ağırlık teyitsiz|
|[Yang vd. Auto-JEPA](https://arxiv.org/abs/2607.29031)|Makale doğrulandı, kullanılabilir resmi ağırlık teyitsiz|
|[Aghajanzadeh vd. Comfortably Stuck](https://arxiv.org/abs/2610.21741)|Ölçüm eleştirisi, çalışan üretici adayı olarak sayılmaz|
|[Gemma 4](https://ai.google.dev/gemma/docs/core/model_card_4)|[E2B](https://huggingface.co/google/gemma-4-E2B-it) ve [E4B](https://huggingface.co/google/gemma-4-E4B-it) gated=false, safetensors var. Üç API kaydında da Apache-2.0. Dosya listesi indirme ve sürüş kanıtı vermez.|

|Denetlenen kaynak|Beyan ve karar|
|---|---|
|[ReCogDrive VLM 2B](https://huggingface.co/owl10/ReCogDrive-VLM-2B), [kod](https://github.com/xiaomi-research/recogdrive)|Kart ve kod Apache-2.0. InternVL türevindeki her alt dosyanın ve RL ağırlığının yeniden dağıtım hakkı ayrıca denetlenmeli. Ağırlıklar paylaşılmaz.|
|[Qwen2.5-VL 3B](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct/blob/main/LICENSE)|Qwen Research License|
|[FastSAM](https://github.com/CASIA-LMC-Lab/FastSAM)|LICENSE AGPL-3.0, README model için Apache-2.0 der. Belirsizlik çözülmeden paketlenmez.|
|[YOLO-World](https://github.com/AILab-CVC/YOLO-World/blob/master/LICENSE), [YOLOE](https://github.com/THU-MIG/yoloe/blob/main/LICENSE)|Sırasıyla GPL-3.0 ve AGPL-3.0|
|[Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2)|Small Apache-2.0, Base/Large/Giant CC-BY-NC-4.0. Metrik varyantın kartı ayrıca gerekli.|

Altı eksen için başlangıç kapsamı algıda YOLOE/Depth/HOTA, bilişte DriveVLM/Qwen/Gemma, üretimde DiffusionDrive/DPM, seçimde DRAMA/Auto-JEPA, kontrolde Ruckig/CBF/Kim, sistemde ROS2/DDS/CUDA. Açık literatür ihtiyaçları sırasıyla radar dış kalibrasyon, VLM güvenilirlik kalibrasyonu, kısıtlı akışların aktarımı, oturum altında CVaR gücü, MKZ kavrama dinamiği ve çoklu GPU kuyruk gecikmesi. Bu sınıflama 1.000 kaynağın tamamlandığı anlamına gelmez.

## 4 · Beş kapı

[Protokol](../../docs/research/current_phase/v4_onay/PROTOKOL.md) ve [kayıt](../../records/qualification.json) birlikte okunur. Protokolde sayısal eşiği olmayan kararlar için sonradan eşik atanmadı.

|Kapı|Ölçüt|Durum ve gereken kanıt|
|---|---|---|
|Hız ve bütünlük|40 ve 50 km/sa, 6 kamera, bütçe değişikliği 0|Doğrulanmadı. Açık/dinamik rota hız payı gerekli|
|MAP_FREE|0 yoğun geometri ve ışık sızıntısı|Doğrulanmadı. Kavşakta görsel ışık ve çizgi ihlali gerekir|
|Fizik ve konfor|−6,5 ≤ ax ≤ 3,5 m/s², 0 ihlal, ham ve SG5|Kaldı. 4,616853 m/s², bırakma tepesi 114,6904 m/s³. Ayrı mutlak jerk eşiği uydurulmadı|
|Kapalı çevrim üstünlüğü|2 rakibe karşı eşli yararlı fark|Doğrulanmadı. Aynı rotalarda güvenlik ve genelleme gerekli|
|Nedensellik ve zamanlama|Her katmanda olumlu etki, hızlı P95 ≤25 ms, OOM=0, dış yazıcı=0|Doğrulanmadı. Tek karar yetmez|

## 5–6 · Altı hızda karşı olgu

[66 satır](phase0/speed.csv) ve dış arşiv phase0/speed.jsonl. scripts/audit_vision.py tek BF16 GPU1 işçisiyle 12.410 hücre, 441 örtüşme, 696 maskeli hücreyi yeniden üretti. Başlangıç ve kapanış 700/1560 MiB. scripts/audit_speed.py görüntüyü, izleri, M07/M08'i sabit tutup son ego hız normunu değiştirir. Geometri, CPU FP32 M26, parmak izi, BEV, veto, M11 ve kontrol yeniden hesaplanır. Duruşta orijinal risk ve BEV dizileriyle uyum zorunlu. Altı hız için tekrar farkı 0. Bu, farklı hızlarda çekilmiş altı gözlem değildir.

|km/sa|Taban onayı|GRU kapalı Δu max|M35 kapalı Δu max|M26 kapalı Δu max|
|---:|---|---:|---:|---:|
|0|Flow4|0,039898|0,000000179|0|
|5|Flow4|0,056065|0,028808|0|
|10|Geo1|0,005056|≈0,000001|<0,000001|
|20|Flow4|0,013729|0,015990|0,030626|
|30|Flow4|0,000628|<0,000001|<0,000001|
|40|Flow4|0,010513|<0,000001|0,002759|

Kare 3307, scripts/policy_replay.py cmd sırası gaz, normalize yön, fren. src/dynamics.py:71 fiziksel açıyı ters haritayla dönüştürür. GRU kapatılınca Flow4 aynı kalır. M12 ölçeği 0,1241267 → 0,1092647, en büyük konum farkı 0,030965 m, normalize yön 0,01574022 → −0,02415800. Gaz 0,06153846, fren 0 sabit. M35 ve M24+M35 için ilk Geo0 vetosu sonrası Flow4 seçilir. Maske değişince yeniden kodlanan havuzun M12 ölçeği 0,1241280, konum farkı 0,000001856 m olur. Yön değişimi bu büyüklükte yaklaşık 96 FP32 ULP. Tek çıktı yuvarlamasından büyük, 1e−6 eşiğinden küçük. Birikimli FP32 etkisi dışlanmadı. 5 ve 20 km/sa son seçim de değişiyor.

M03 çıkarıldığında bağımsız örtü kanıtı kalır. M06 kapatılınca risk 1 → 0,182006 olur. src/astra_policy.py:43–56 içinde v=0 iken negatif ivme adaylarının duruş integrali 0. M05 çıkarıldığında CONFLICT erken dönüşü sürer. Bu karede BEV, M24, M03, M05 ve M06 tekil müdahalelerinin hiçbiri altı hızda 1e−6 komut eşiğini geçmez. 84/84 eğitim ve 21/21 doğrulama Flow yığılması genelleme kanıtı sunmaz. Kayıtlar eğitim veya ayar için kullanılmadı.

## 7 · Uyarılar

[Deney](phase0/loaders.jsonl) aynı 417 tokenlık istem ve alan seçenekleriyle 65 dizi üzerinde düzeltme bayrağı açık/kapalı farkını 0 buldu. Qwen2Tokenizer için bu yol iki yanlış clear iddiasını açıklamıyor. SAM görüntü yüklemesinde eksik, beklenmeyen ve boyutu yanlış anahtar 0. scripts/astra_bench.py:20 ve :199 görüntü çağrıları video geçmişi taşımıyor. Gerçek video bankası ve live19 aynı görüntü tekrarının davranış farkı henüz ölçülmedi.

## 8–9 · Seçilim ve ayrıklık

[13 × 4 × 8](phase0/allocation.csv) ilk haritaya göre retleri ve son atamayı sayar. İlk 197 ret sırasıyla geometri 75, eğim 22, tekrar 91, tekrar ve geometri 7, tekrar ve eğim 2. Ölçeğe göre 480 içinde ilk ret küçük 25, orta 27, büyük 26, maraton 119. Maraton %24,79, diğerleri birlikte %5,42. Routing 40/128 ve surround 38/128. Sonraki 16 yeniden eşleme küçükte 12, ortada 3, büyükte 1. Sayılar korunurken topoğrafya değişebiliyor. [5 m yol/şerit kesiti Jaccard](phase0/overlap.csv) aynı harita içinde 243.539 çiftin 100.441'inde kesişim buldu. Town05 ve Town06 azami 1. Sıralı SHA eşsizliği bağımsızlık sağlamıyor. Oturum/rota bootstrap yanında harita ve ortak kesit duyarlılığı raporlanmalı.

Town01/02/06/07 sayıları 207/157/367/229. [NAVSIM](phase0/split.json) 50 oturumda altı bölünme çakışmasını ayıklıyor. 28/8/7/12 günlük kalıyor. NAVSIM yol kimlikleri CARLA ile kıyaslanamaz. reports/astra ve urban_v2/records içindeki JSON/CSV taramasında dört harita ismi çıkmadı. Eksik geçmiş kimliklerinden sıfır kesişim çıkarılamaz. discarded/ego1.log world_setup.py:33 ilk sorguda kimlik uyuşmazlığı, sonraki sorguda doğru dünya. İlk gerçek kimlik loglanmamış. Harita yükleme yarışı olası, kesin nedeni belirlenemedi.

## 10–13 · Bellek ve zaman sözleşmesi

[Google](https://ai.google.dev/gemma/docs/core) 11,4 ve 17,9 için GB yazıyor, bölen belirtilmiyor. Flow 12.020 MiB ile 24.564 MiB kartta ondalık yorumda E2B 10.872 MiB ve +1.672 MiB, E4B 17.071 MiB ve −4.527 MiB. İkili yorumda 11.674 / 18.330 MiB ve +870 / −5.786 MiB. Bunlar ağırlık ve çalışma tamponu garantisi vermez. GPU1 20.544 MiB başlangıç seviyesinden kalan 4.020 MiB, CARLA farkı 2.788 MiB de eklenirse 1.232 MiB kalabilir. Aynı anda iki VLM yok. M08 için tutulan eski dil/görsel gövde bütçeye girer.

M23'te 50 ms simülasyon adımı korunur. 1.111/896/680 ms işçileri ana iş parçacığında beklemek duvar saati 20 Hz iddiasını geçersiz kılar. Senkron doğruluk deneyinde simülasyon adımından önce üretici bariyeri ve ardından ayrı hızlı ölçüm, ikisinin yanında toplam süre ve RTF gerekir. Duvar saatinde 50 ms geçerse aynı üretimmiş gibi yeniden damgalanamaz. Geciken paket STALE_DROP, yeni poz için yalnız izinli yaşta SE(2) taşıma. 1→0 aktarım 5,55× ve 288 B'de 2,407 ms sıçrama nedeniyle aktarım hızlı iş parçacığına alınmaz. M08 bağlamı B×T×D, T gerçek azami uzunluk, 1258/1263/1264 için sağ dolgu ve B×T geçerlilik maskesi. Maskeyi desteklemeyen başlığa yalnız gerçek tokenlar verilir.

NAV girdisi sürücüye yalnız tek seyrek ego hedefi (ileri, sol, metre), manevra, nesil ve zaman. Hakem dışına yol/lane kimliği, ışık, yoğun nokta dizisi, aktör veya rota dosyası geçmez. Sızıntı testi faz 1'de.

## 14–18 · Fizik, kapsam ve güç

14. reports/astra/live19.approach.csv 85–87 sırasıyla vites 0/0/2 ve imzalı komut −0,60/−1/−1. 87'de (7,18235−6,95151)/0,05 ≈ 4,61685. src/release.py:149–165 yaklaşma tezgâhı. Gerçek tork ölçülmedi. reports/astra/physics.csv E_lead_resume_slew BRK 1 kare, 114,0658, sonraki 20 kare tepe 114,6904. src/release.py:25–28 ve :103 acil yol sınırsız. 2,86 ve 2,86047 farkı 0,47 mm. Kalibrasyon, derlenmiş çözücü ve çalışma zamanı eşleştirilmeden tek sabit değişimi yapılmaz.

15. [Öz denetim](SELF_AUDIT_AND_DISCOVERIES.md) ve [68 düğüm](../../docs/audit/FULL_MODULE_AUDIT.md) ayrı değerlendirilir. M32 için 8 bağımsız birim 19 koşulunu sağlamaz.

16. Birincil karşılaştırma 480 eşli rota ve ayrı 1.920 kuru tanım. 10.000 blok tekrarı, seed 307, %95 GA, Holm ailesi ve eşli ikili sonlanımda kesin McNemar. n=32, ölçek başına 8 keşifseldir. d=0,35 için 111/140 (Holm 11/51), McNemar 155, kuyruk için en az 300 bağımsız birim. Tekrarlı kesitler nedeniyle nominal n etkin n garantisi vermez.

17. RTF ölçülmeden süre tahmini yayımlanmaz. Her ölçek için toplam simülasyon saniyesi / o ölçekte ölçülen RTF + hazırlık, harita yükleme ve temizleme duvar süreleri gerekir. Bu madde gerçek koşuya bağlıdır.

18. Bağımsız keşifler, sınıflandırma, kanıt ve eksikler ayrı denetim tablosunda.
