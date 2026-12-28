# τDRIVE V1.1 • Ekip 10 • Optimizasyon deney planı

## A. Deneyin sınırı ve sistem teşhisi

[OPT] Bu bölümde kaynak, ağırlık, eğitim, parametre ve test setine müdahale edilmedi. Original tarihsel çıktı, Audited düzeltilmiş kod ve sınırlı tekrar, Optimized henüz ölçülmemiş adaydır. Aşağıdaki tüm sayısal taramalar yeni deney tasarımıdır. Makalelerden τDRIVE için beklenen artış çıkarılamaz. Bu nedenle her kartta farkın yönü veya deneyin başarılı sayılması için gereken fark var. Sayısal etki büyüklüğü ölçülene kadar bilinmiyor.

**Dosya anahtarı**. E dizini `experiments/`, W dizini `workers/`, S dizini `scripts/audit_astra/`, F dizini `outputs/figures/audit_astra/`, T dizini `outputs/tables/`. Aşağıda E4 = `experiments/e4_e5_real_navsim_semantics.py`, E6 = `experiments/e6_real_navsim_cvar_ppo.py`, E14 = `experiments/e14_real_data_iteration.py`, C = `workers/taudrive_carla_server.py`, O = `workers/solver.py`. Satırlar Audited çalışma ağacına aittir.

### Karar kuralları

[GATE] Her karta şu tekrarlanabilir deney uygulanır.

1. `S/rl_validated.txt:1,19–20` ortak kayıt kökenleri ve test değerlerine eşit eski seçim verisi gösteriyor. `S/manifest.py:18–31` ve `S/manifest.log` son satırdaki 28/7/8/12 ayrımı yalnız tanı adayıdır. Dondurulmuş 12 loga dokunmadan yeni geliştirme verisini toplama oturumu, harita ve araç bazında ayır. Geliştirme kolunda test yükleyicisini çalıştırma. Yapılandırma, bölme, ağırlık, paket ve cihaz özetini sabitle. Tüm pilotları bağımsız geliştirme senaryolarında yürüt.
2. Aynı rota, hava, zaman, başlangıç, çekiliş ve hesap bütçesinde Audited ile tek değişkeni eşleştir. Önce 0,1,2 tohumlarında mekanizma, ardından önceden kayıtlı 0–9 tohumlarında doğrulama çalıştır. Oturum/rota bloklarını birlikte, eğitim tohumlarını üst düzeyde yeniden örnekle. 20.000 tekrar ile eşli %95 aralık, IQM, yarım beraberlikli kazanım, Holm düzeltmeli iki yönlü eşli permütasyon ve ham sayımları sakla. Aynı 797 bölümü üç kez kullanmak bağımsız 2.391 bölüm sağlamaz.
3. Güvenlik kapısı, öğrenme, çizelgeleme ve sayısal denemelerde ortaktır. Yeni temaslı bölüm, yanlış M22 kabulü, doğrulanmamış M13 yolu, yinelenen M15 yazımı, eski gözleme yeni zaman damgası verilmesi, iz kopması veya test kaybı adayın ilerlemesini durdurur. Donma için azalan çarpışma maruziyetini km ve saat başına da raporla. Her adayın alakasız görünen metriklerini de yeniden ölç. Güven aralığı kötüleşmeyi dışlamıyorsa ilgili üstünlük kararı askıda kalır.
4. Geliştirme verisinde kazananı, tüm eşikleri, tohumları ve durdurma kuralını mühürle. Bağımsız son değerlendirmeyi bir kez yap. Olumsuz sonuçtan sonra aynı final kümesinde yeni seçim yapma. Tarihsel kohort ve yeni kohort puanları ayrı kalır.

### Gerekli farklar

|Kayıt ve dayanak|Geçiş koşulu|Farkın yorumu|
|---|---|---|
|F/atlas_stats.csv, N8 v1 87,677 ve v2 87,823|89–91 ve 89–90|Alt sınıra +1,323 ve +1,177 puan. Karma 62 kayıt yeni geliştirme hedefinin karşılaştırma tabanı olamaz.|
|T/T06_carla.csv:6, kentsel 24|DS 73–76, RC ≥%85|En az +3,37 ve +10,16 puan. Ortak 46 bölüm DS 52,42 ayrı izlenir.|
|S/atlas.py:51–77 ve F/atlas_carla.csv, ortak 46|8 temas karesi → ≤5, 11 duraklama → ≤5|En az 3 kare ve 6 duraklama azalma. İki temaslı bölüm ve bağımsız olay sayısı ayrı kaydedilir.|
|T/T06_carla.csv:6 ve outputs/carla_extended_eval.json:3756|max yanal ivme ≤4 m/s², jerk P95 ≤50 m/s³|Gerçek tepe 16,269 için −12,269 gerekir. Bölüm P95 ortalaması 83,127 için −33,127 gerekir. Ham birleşik P95 ayrıca hesaplanır.|
|T/T08_risk.csv:5|CVaR90 ≤130,1 ve ilerleme ≥%90|138,7023 ve %85,78 üzerinden −8,6023 ve +4,22 puan. Tohum ortalamasıyla havuz kuyruğunu karıştırma.|
|outputs/figures/G23.csv:2–5, T/T06_carla.csv:6|P3 ≤50 ms, canlı ≤25 ms|Tarihsel farklar −36,105 ve −21,154 ms. Yeni koşuda kare başlangıcından aktüatöre ölç.|
|S/final.log ve önceki oturum kaydı|Tüm eski ve yeni testler, sıfır kayıp|S/complete.log içinde 174 özgün ve 69 yeni vaka geçti. Alt testleri ayrı say.|

### Yedi eksende ortak değerlendirme

[OPT] Her kartın karar vektörü şu yedi öğeyi taşır. Amaç için yukarıdaki gerçek sonlanımı ve yerel vekili ayrı yaz. Yakınsama için tohumlar arası dağılımı, adaylar için 0,25 m eşiğinde benzersiz modları tut. Sayısal doğruluk için sonlu değer, artık, koşullandırma ve hassasiyet sapmasını kaydet. Kapalı çevrim için kalkış gecikmesi, yetki geçişi ve teması raporla. Veri için oturum karışması ve ufuk bazlı kalibrasyonu ölç. Sıcak yol için tekil ve kapsayıcı süreleri ayır. Pareto kararında geçersiz adayları önce ele. Puan, bu koşulları değiştiremez.

## B. Ayrı doğrulanacak deney kartları

### 10.1 • Yöntem ve eğitim

#### 10.1a [METHOD] Uzun • Kuyruk örneklemesi ve GRU

E6:278–320,374–419 ve `src/taudrive/policy/ppo_cvar.py:32–39,260–276,306–327`. 48 bölüm ile α=0,90 için yalnız 4,8 bölüm eşdeğeri kuyruk kalır. S/rl_validated.txt son üç satırında üstel örneğin standart sapması 48'de 0,620, 797'de 0,153. Bu, sürüş verisinin dağılım tahmini değildir. [Luo ve arkadaşları](https://arxiv.org/abs/2403.11062) kuyruk verimliliği sorununu inceler.

Önce 28 güncelleme × 48 bölüm × 3 geçişi 7 × 192 × 3 ile eşit bölüm bütçesinde eşleştir. Sonra 96 ve 192 bölüm, 56 ve 112 güncelleme, 2/3/5 geçiş, 1/4/8 adım kesik geri yayılımı dene. Bölüm başını maskele ve geçmiş maliyeti yalnız erişim anında ver. γ=0,96 sabitken mevcut getiri eksi değeri ödül GAE λ=0,90/0,95/1 ile karşılaştır. Kuyruk hedefini değiştirme. Adam 0,0025 → 0,0003/0,001, clip 0,2 → 0,1/0,2, entropi 0,01 → 0,005/0,01. Ayrı aşamada α=0,85/0,90/0,95 × ilk çarpan 0,2/0,4/0,8, η ve çarpan hızları (0,05,0,04) → (0,01,0,01) karşılaştır. D=2,5 ve çarpan tavanı 2 değişmeden doygunluk süresini yaz. Tüm kolları CVaR90 ile değerlendir. İlerleme kaybıyla ucuzlayan kuyruk reddedilir.

#### 10.1b [METHOD] Orta • M05 uzun ufuk

E4:315–349 genel CE, 60 epoch, batch 128, AdamW 0,0015 ve bozunma 0,002 kullanıyor. F/atlas_calibration.csv içinde 0–4 s F1 uçları 0,565 ve 0,490. [Focal Loss](https://arxiv.org/abs/1708.02002) zor örneklere odaklanmayı önerir. Önce 30/60/90 epoch, %5 ısınma ve kosinüs, tepe LR 0,0005/0,0015, bozunma 0,002/0,01. Ardından aynı programda CE, eğitim sıklığının ters kareköküyle CE ve focal γ=2 kıyasla. Son iki ufkun 1 → 1,25 ağırlığını ortalama bire normalize et. Seçim doğrulama NLL ile yapılır. 4 s F1 artışı aranır. 0 s yaya duyarlılığı veya ECE bozulursa reddet.

#### 10.1c [METHOD] Uzun • Hız dengeli C4

W/qwen_drive_carla_worker.py:100–140 BF16 doğrudan planlama. S/frames.log:7–9 içinde 44 adım, 10 VLM çağrısı, 0,001 m/s. [Durum bağımlı taklit](https://arxiv.org/abs/2310.20650) hız kestirmesi hipotezi sağlar. Önce aynı görüntülerde tutarlı geçmiş odometri değişimi ve dur/kalk eşli sahnelerle ayrıştır. Ardından duruş, izinli kalkış, 0–2 ve >2 m/s tabakalarını eşit çek. Dondurulmuş model, LoRA r=8/16 ve tam SFT kollarını aynı güncelleme sayısında kıyasla. İlk deneme 1/3 epoch, adaptör LR 0,0001, SFT 0,00001. İzinli kalkış süresi düşmeli, RC artmalı. Engel önünde hareket ve kırmızı ışık ihlali veto. Hız tabanı ekleme.

### 10.2 • Çözücü

#### 10.2a [OPT] Orta • Sayısal hata ayrıştırma

O:308–316,332–409 ERK ve SQP_RTI. S/control_after.log:5–19 ve F/control_solves.csv içindeki C19'da 8/45 kabul, 18 başlangıç reddi, 12 geçersiz aday, 7 solver hatası. Yalnız son kategoriyi kurtarmak sabit örneklerde en çok 15/45 verir. [acados seçenekleri](https://docs.acados.org/python_interface/index.html) üzerinden aynı başlangıç ve referanslarda ERK → örtük artık tanımlı IRK, sonra düzenlemesiz → MIRROR/CONVEXIFY karşılaştır. Merit geri izleme ve desteklenen funnel seçeneğini ayrı tam SQP kolunda dene. Mevcut x,u,pi,lam kaydırmayı soğuk kontrolle eşleştir, t dahili tutuluyorsa elle yazma. Her üretimi farklı derleme dizininde kaydet. QP durumu, KKT, kabul ve süre ölç. Kabul artarken P95 bütçesi aşılırsa taşıma.

#### 10.2b [OPT] Uzun • Düşük tutunma

O:33–69,298–306 ve E/e8_control_benchmark.py:356–363. F/control_solves.csv:190–207 başlangıç reddi, model–bitki ayrımını sınamayı gerektiriyor. [Sağlam MPC](https://arxiv.org/abs/2402.13183) motivasyonuyla doğrusal kuvveti μFz tanh(Cα/(μFz)) ile karşılaştır, işareti mevcut eksenle doğrula. Önce μ kestirim hatası ±%20, sonra ölçülü Pacejka kolu. Mevcut kutu sınırlarına idxsh doğrudan uygulanamaz. Yeni iç konfor hedefi için h tanımla, normalize slack L1/L2 çiftlerini (10,1), (100,10) dene. Fiziksel dış sınırlar ve M13 değişmez. S eğrisi ile canlı lastik sürtünmesini ayrı ölç. Tepe düşüşü ve daha az geçersiz aday aranır. Başlangıç ihlalini gizleyen slack veto.

#### 10.2c [OPT] Orta • Ufuk ve geçiş

C:1274–1376, O:269–298. 1 s referansta 8,5 m/s ve örnek 4 m/s² fren ile ideal duruş 2,125 s ve 9,03 m gerektirir. S/frames.log:1–6 geçişlerde jerk P95 160,788 ve 114,284. [AS-RTI](https://arxiv.org/abs/2403.07101) hesap bütçesini ayrı değerlendirmeyi destekler. Önce doğrulanmış destek varsa 0,1 s adımda N=10/15/25 kıyasla. Sonra jerk ve direksiyon hızı maliyetini ayrı 0,5/1/2 katla. Son uygulanan girişe fark cezasını yalnız olağan devirde ekle. Acil fren gecikmez. Ham jerk ve anahtarlama sayısı düşmeli, izleme ve süre korunmalı.

### 10.3 • Davranış ve yetki

[SAFETY] Üç kartta da [Bench2Drive-Robust](https://arxiv.org/abs/2605.18059) kamera, odometri ve işlem gecikmesini ortak bozucu set olarak motive eder. Ayrı ayrı ve birlikte kare kaybı, ±0,5 m konum hatası, 60/100 ms gecikme, örtülü yaya ve düşük tutunma denenir. Eşiklerin hiçbiri etkinleştirilmedi.

#### 10.3a [SAFETY] Orta • HOLD ve yeniden kalkış

C:1277–1310 içinde 8 m koşulu CONTRADICTED ile birlikte, kırmızı ışık ayrıca etkin. F/atlas_carla.csv ortak kümede 11/18 duraklama bu koşulun neden olduğunu kanıtlamaz. Önce her karede baskın fren nedenini kaydet. Anlık karar → tehlikede anında HOLD, serbestlik kanıtında e(t)=0,8e(t−1)+0,2I(açık), giriş 0,2 ve çıkış 0,8 deney kolu. Yeni tehlikede kanıt sıfırlanır. Eski/eksik gözlem ve kırmızıda çıkış yasak. Engel kalan ve kalkan çiftlerde gecikmeyi ölç. En az altı duraklama azalışı hedeflenir, zorunlu bekleme hata sayılmaz.

#### 10.3b [SAFETY] Orta • Kavşak ve kenar mesafesi

C:1210–1256,1312–1340 varsayılan rota ve sıfır ofset. S/control_probe.log:4–7 aktarım farkı çok küçük. Önce gerçek sınır çokgeniyle süpürülmüş araç izini test et. Sonra hız tavanını min(vref,√(a/ max(|κ|,10⁻⁴))) şeklinde a=2/3 m/s² ile sına. M12 boyuna ve yanal kazançlarını ayrı 1 → 0,75/0,5 yap. Kavşakta çatışma bölgesi işgal aralıklarına 1/2 s tampon kıyasla. Yanal izin yalnız yeni M13 doğrulamasıyla kullanılabilir. Town02 ile C13 benzerlerinde tepe ivme ve temas azalmalı. Aşırı bekleme veto.

#### 10.3c [SAFETY] Orta • Epistemik salınım

C:1107–1126 ve S/frames.log:1–6. Yetki geçişi sayısı 43/39, M06 değişimiyle özdeş kabul edilmez. Önce M06 statüsü, gözlem yaşı, M14 gerekçesi ve M22 kaynağını aynı zaman çizgisine koy. Sonra yalnız destekli duruma dönüşte 1 → 2/3 bağımsız taze gözlem gerektir. Tekrarlanan kare oy değildir. Çelişki ve geçerlilik kaybı derhal işlenir. Dönüş sayısı ve jerk azalmalı, sahte destek ve duraklama artmamalı.

### 10.4 • Çok modlu planlayıcı

#### 10.4a [METHOD] Uzun • Adayların yeniden üretilmesi

E/e2_navsim_real_camera_qwen_drive.py:78–125,166–194 ve S/score.py:16–35. S/score.log v1 iki kolunda yedi doğrulama örneği için N8 94,58 → 80,92. [WoTE](https://arxiv.org/abs/2504.01941) aday değerlendirmesini ayrı sınamayı motive eder. Önce yön aynalama, üç görüş ve geçmiş kare saatini sabitle. Tek tohum 42 → eşli 42/43/44, istem ve görüntü özetli yeni önbellek. Bağımsız geliştirme oturumlarını pilot varyansına göre genişlet. 1,3 puan fark için yaklaşık n=(2,8σ/1,3)² bağımsız grup planla, σ eşli puan farkının pilot standart sapmasıdır. Önce tekrarlanabilirlik aranır. Eski üçlü ön kamera ile yeni skorları birleştirme.

#### 10.4b [METHOD] Uzun • Flow çeşitliliği

E/e2_navsim_real_camera_qwen_drive.py:166–194 ve F/atlas_nav.csv içinde K6 ayrımı 0,08547 m, 1,09677 mod. [CATG](https://arxiv.org/abs/2510.26292) kısıtlı akışı destekler. K=6 sabit. Serbest örneklem → yalnız geçmişten çıkarılmış üç yasal hedefe ikişer örnek, ardından sürülebilir alan ve eğrilik enerji katsayısı 0/0,1/0,3. Koşulsuz eğitim yoksa CFG kullanma. Oracle artışını N8 seçimiyle birlikte ölç. Geçersiz adayla büyüyen çeşitlilik veya artan süre kabul edilmez.

#### 10.4c [METHOD] Uzun • Seçici

E/e2_score_navsim_hetero_dual.py:81–110 içinde uzlaşı cezası −0,52. F/atlas_nav.csv v1 ortalama Oracle açığı 6,087 puan. [WoTE](https://arxiv.org/abs/2504.01941) ışığında aynı K12 havuzunda lineer kontrol → ikili lojistik kayıp → liste softmax çapraz entropi. Yalnız eğitimde simülatör skoru etiket. Çıkarımda GPKGMapsDB sürülebilirlik, BEV, M06 yaşı ve M11 riskini tek tek ekle. Harita ayrıcalığını eşitle. Kayıt bazında kat dışı tahmin kullan. v1 açığının yaklaşık %22 kapanması alt hedefi karşılar, ancak v2 ayrıca geçmelidir. Risk ve zaman bütçesi kötüleşirse veto.

### 10.5 • Gerçek zaman

#### 10.5a [OPT] Kısa • İşlev süresi

C:1043,1210–1256,1376 ve S/control_profile.log:4–22. 100 girdide P95 M13 7,073, çözüm 5,918, score 5,328, JSON 0,705, ground 0,110 ms. [PyTorch profil kılavuzu](https://docs.pytorch.org/docs/main/user_guide/torch_compiler/torch.compiler_profiling_torch_compile.html) ile iç içe zamanları ayır. Önce 1.000 kare değişikliksiz izle, sonra aday ve OBB boyutunda toplu NumPy, gerekirse Numba/Cython kıyasla. Kopyasız salt okunur tamponu ayrı dene. Karar sırası, sınır teması ve M17 izi aynı kalmalı. JSON tek başına 21 ms farkı açıklamıyor. Uçtan uca 25 ms için her kolun net kazancını ölç.

#### 10.5b [OPT] Orta • P3

`configs/profile/P3.json:7–15` ve E/e12_real_runtime_profiles.py:75–122. G23:5 P95 86,105 ms. [Gecikme bozucuları](https://arxiv.org/abs/2605.18059) nedeniyle bekleme taklidinden gerçek sürekli işçilere geçerek karşılaştır. Kalan destek 2 s → 2/2,25/2,5 s ön tetikleme, planlayıcı periyodu 0,2 → 0,1/0,2 s. Yaş tavanı 0,5 s ve 50 ms denetçi korunur. Dört profili aynı donanımda 10 bin çevrim izle. P95 ≤50 ms, yaş artışı ve kuyruk büyümesi sıfır olmalı.

#### 10.5c [OPT] Orta • GPU çıkarımı

W/qwen_drive_carla_worker.py:100–140 ve S/frames.log:7–9 istemci P95 1363,66 ms. [Derleme profili](https://docs.pytorch.org/docs/main/user_guide/torch_compiler/torch.compiler_profiling_torch_compile.html) ile BF16 eager → derlenmiş sabit şekil, ardından FP16 ve CUDA akış önceliğini ayrı ölç. KV yeniden kullanımı yalnız özdeş nedensel önek varsa sınanır. Kamera veya komut değiştiğinde bayat cache veto. İlk çağrı, kararlı çağrı, tepe VRAM, yön hatası ve eylem farkını kaydet. Hedef kuyruk gecikmesinin düşmesi. C4 çıkarımını C8 kontrol P95'iyle toplama.

### 10.6 • Veri ve kalibrasyon

#### 10.6a [METHOD] Uzun • M21

E14:240–287 zaten çok turlu. İlk yorum 2 kat diyordu. Audited açıklama ve değişmeyen formül 1+1,5=2,5 kat. T/T13_data_iteration.csv:3,9 bütçe 800 iken 0,2938 ve 0,3562. [Otomatik müfredat](https://arxiv.org/abs/2505.08264) yaklaşımıyla önce uniform, tam etiketli hata madenciliği ve etiketsiz anlaşmazlığı ayrı karşılaştır. 400 → 800 → 1200 → 2000 örnek, tur başına %20 rastgele kontrol. C08/C13/C19 ve kavşak benzerlerini yeni geliştirme oturumlarından al. Seçilmemiş etiketlerin maliyetini gizleme. Eğri altı nadir F1 artmalı ve genel F1 korunmalı.

#### 10.6b [METHOD] Orta • Kamera aktarımı

E/e2_navsim_real_camera_qwen_drive.py:78–125 ve W/qwen_drive_carla_worker.py:100–140. T/T06_carla.csv:7 C4 RC %0,56. [Bench2Drive-Robust](https://arxiv.org/abs/2605.18059) doğrultusunda gerçek/sim eğitim karışımını 100/0 → 80/20 ve 50/50 dene. Sonra zamansal tutarlı pozlama, JPEG bozulması ve tek görüş kaybını ayrı ekle. Hız tabakaları aynı tutulur. Kamera ve GT vekilini iki ayrı sütunda ölç. C4 kalkış oranı artmalı, NAVSIM yön ve yaya hatası artmamalı.

#### 10.6c [METHOD] Orta • Olasılık ölçeği

E4:357–378 ve F/atlas_calibration.csv. Platt ECE10 0,034962, ECE30 0,039626. [Kalibrasyon](https://arxiv.org/abs/1706.04599) doğrultusunda tek eşleme → ufuk başına Platt, sıcaklık ve izotonik karşılaştır. Kalibrasyon oturumları içinde çapraz tahminle seç. Az destek varsa ortak eşlemeye dön. M05 doğruluk olasılığını CVaR maliyetiyle doğrudan birleştirmek geçersizdir. Ortak risk için ayrı etiket olarak 2 s içinde doğrulanmış temas kullan, her modüle ayrı eşleme öğren. NLL, Brier, ACE ve sınıf duyarlılığında kötüleşme veya etiket yetersizliği veto.

### 10.7 • Verimlilik

#### 10.7a [OPT] Orta • DDIM

E/e2_navsim_real_camera_recogdrive.py:184–192,289–309, T/T01_models.csv:3. [DiffusionDrive](https://arxiv.org/abs/2411.15139) kısaltılmış eğitimi motive eder. Önce aynı altı latentle DDIM 5 → 4/3/2 adım ölç. Ayrı kolda çizelge ve tahmin türü uyumluysa DPM-Solver dene. Omurga ve DiT maliyetini ayır. P95 düşerken Oracle, N8 ve mod kapsamı gerilememeli. Eğitimli kısaltma sonucunu salt adım azaltmaya atfetme.

#### 10.7b [METHOD] Uzun • Kompakt öğrenci

E4:315–349, T/T13_representation_data_loop.csv:2–5 dört sahnede RL doğrudan 0,972 s, akıl yürütme 2,134 s. [Damıtma](https://arxiv.org/abs/1503.02531) için önce öğretmen çıktısını aynı altı sınıf ve beş ufka eşle, eşlenemeyen çıktıyı çıkar. CE → CE ve T² KL, T=2/4, karışım 0,25/0,5. Görsel özellik ve ego kontrolünü ayrı tut. M05'in planlayıcı ikamesi olduğu ileri sürülemez. Eşit F1 için GPU zamanı ve VRAM azalmalı, 4 s ECE korunmalı.

#### 10.7c [OPT] Kısa • Gerçek hesap hesabı

E/e12_real_runtime_profiles.py:64–76,122,226 ve S/runtime.log son dört satır. Shooting tekrarında her profilde 100/100 aşım. [Profil kılavuzu](https://docs.pytorch.org/docs/main/user_guide/torch_compiler/torch.compiler_profiling_torch_compile.html) uyarınca bekleme ve rastgele özellik kolunu etiketle. Aynı cihazda 50 ısınma ve 1000 ölçümde eşli puan farkı / ek ms, / ek GiB ve / ek GFLOP bildir. Sıfır veya negatif ek maliyette oran yerine baskınlık kullan. Ölçülmeyen operatörleri belirt. Gecikme tahmin hatası düşmeli, pilot puanı değişmemeli.

## C. 10.8 • Birlikte tasarım

#### 10.8a [OPT] Kısa • Eşli etkiler

E/e2_score_navsim_hetero_dual.py:81–110 ve F/atlas_stats.csv. N8 v2 farkı +0,3095 puan, düzeltilmiş p=1. [RLiable](https://github.com/google-research/rliable) tabakalama ilkesiyle tekli karşılaştırmadan 2×2 deneye geç. Aday üretimi × seçici, IRK × zamanlama, yeniden kalkış × hız tavanı çiftlerinde I=y11−y10−y01+y00 ölç. Yalnız güvenli kolları birleştir. Hedef ek faydayı ayırmak, performans artışı varsayılmaz.

#### 10.8b [OPT] Orta • Nedensel koruma

E/g5_runtime_xai_benchmark.py:135–181 ve T/T09_xai.csv:2–5. 30 sahnede etkisiz müdahale %0, nedensel silme %30 seçim değişimi. [WoTE](https://arxiv.org/abs/2504.01941) ile ilişkili gelecek etkisi sorusunu karar zincirine taşı. M11 değişimine M13 ret, M22 kaynak ve M15 eylem farklarını ekle. Aynı tohumda boş, ilgisiz, silme ve tersleme uygula. Boş müdahale sıfır kalmalı, sahte destek veto. Daha çok değişiklik kendi başına amaç değildir.

#### 10.8c [OPT] Kısa • Sürüm terfisi

E6:433–473, S/rl_validated.txt:19–20. Tek en iyi tohum → doğrulamada tüm tohumların ortak Pareto kümesi. [RLiable](https://github.com/google-research/rliable) doğrultusunda güvenlik filtresi, sonra eşli aralık, en son maliyet raporu uygula. Test erişimi olmayan kuru koşumda seçim kimliği tekrar üretilebilmeli. Beklenen değişim seçim yanlılığının azalmasıdır. Final skor artışı taahhüdü yoktur.

### Çapraz etkileşim matrisi

Her hücre satır kartından sütun penceresine giden öncelikli bağı gösterir. + tamamlayıcı, ! çatışma, ? etki ölçülmemiş. Sayılar 10.x son ekleridir. Satırların tamamında 8c son karar kuralıdır.

|Kart|1|2|3|4|5|6|7|8|Kritik ayrıştırma|
|---|---|---|---|---|---|---|---|---|---|
|10.1a|+|?|!|+|!|+|!|+|Kuyruk hedefi ile hız ödülü|
|10.1b|+|?|?|+|+|!|!|+|CE ile kalibrasyon|
|10.1c|+|?|!|+|!|+|!|+|Kalkış ile zorunlu duruş|
|10.2a|?|+|!|?|!|?|!|!|IRK ile süre|
|10.2b|?|+|!|!|?|!|?|+|Slack ile gerçek sınır|
|10.2c|?|+|!|?|!|?|!|!|Geçiş ile fren|
|10.3a|!|!|+|!|!|+|?|!|Serbestlik ile temas|
|10.3b|!|+|+|!|!|+|?|!|Hız ile ilerleme|
|10.3c|?|!|+|?|!|+|?|!|Tazelik ile gecikme|
|10.4a|+|?|?|+|!|+|!|+|Görüş ile önbellek|
|10.4b|?|!|!|!|?|!|?|+|Mod ile geçerlilik|
|10.4c|+|!|!|+|!|+|!|+|Seçim ile süre|
|10.5a|?|+|+|+|+|?|+|+|Sayısal eşdeğerlik|
|10.5b|?|!|?|!|+|?|!|!|Yaş ile GPU yükü|
|10.5c|!|?|?|!|+|?|+|!|Karma hassasiyet|
|10.6a|+|?|+|+|?|+|!|+|Etiket maliyeti|
|10.6b|+|?|+|+|?|+|!|+|Alan kayması|
|10.6c|+|?|+|+|?|+|!|+|Risk olayı|
|10.7a|?|?|?|!|+|?|+|!|Adım ile kapsama|
|10.7b|!|?|+|!|+|!|+|!|Öğretmen yanlılığı|
|10.7c|?|?|?|?|?|+|+|+|Cihaz eşliği|
|10.8a|+|+|+|+|+|+|+|+|Etkileşim|
|10.8b|+|?|+|+|!|+|!|+|Yerel ve son etki|
|10.8c|+|+|+|+|+|+|+|+|Kilit|

### Bağımlılık sırası

1. Geliştirme ayrımı, kilit ve tanım kaydı → 7c, 5a ölçüm tabanı → 4a.
2. 4a → 6a, 6b → 1b, 1c ve 7b → 6c. Ayrı dalda 7c → 2a → 2b → 2c.
3. 4a → 7a ve 4b → 4c. 6c ve sabit seçici → 1a. 5a ve 7c → 5c → 5b.
4. 2c, 1a, 5b → 3c → 3b → 3a. Tekil deneyler tamamlanınca 8a → 8b → 8c. Bir dal başarısızsa değişmemiş Audited karşılığı kullanılır. Geçersiz kol sonraki basamağa taşınmaz.

### Kanıt ağırlıklı sıra

Puanlar hakem önceliğidir. 1 zayıf, 3 dolaylı ve 5 güçlü. Sırasıyla deneysel kanıt, matematiksel doğruluk, güvenlik etkisi, beklenen kazanç, mimari uyum ve tekrarlanabilirlik puanlarını 5,4,4,3,2,2 ile çarpıp topla. Bu katsayılar %25/20/20/15/10/10 ağırlıklarını yüzde ölçeğine taşır. P0 ≥90, P1 ≥80, kalanı P2. Maliyet etiketi sonucu değiştirmez. Bağımlılıklar puandan önce gelir.

|Kart|Kanıt|Teknik|Güvenlik|Kazanç|Uyum|Tekrar|Toplam|Sıra|Maliyet|
|---|---|---|---|---|---|---|---|---|---|
|10.5a|5|5|5|5|5|5|100|P0|Kısa|
|10.2a|5|5|5|4|5|5|97|P0|Orta|
|10.4a|5|5|5|4|5|5|97|P0|Uzun|
|10.1a|5|5|5|4|5|4|95|P0|Uzun|
|10.8c|5|5|5|3|5|5|94|P0|Kısa|
|10.6c|5|5|5|3|5|4|92|P0|Orta|
|10.7c|5|5|4|3|5|5|90|P0|Kısa|
|10.8a|4|5|5|3|5|5|89|P1|Kısa|
|10.3a|4|4|5|5|4|4|87|P1|Orta|
|10.4c|4|4|5|5|4|4|87|P1|Uzun|
|10.2c|4|4|5|4|5|4|86|P1|Orta|
|10.5b|4|4|5|4|5|4|86|P1|Orta|
|10.2b|4|5|5|3|4|4|85|P1|Uzun|
|10.8b|4|4|5|3|5|5|85|P1|Orta|
|10.3b|4|4|5|4|4|4|84|P1|Orta|
|10.1c|3|4|5|4|4|5|81|P1|Uzun|
|10.1b|4|4|4|3|5|4|79|P2|Orta|
|10.6a|4|4|4|3|5|4|79|P2|Uzun|
|10.6b|3|4|5|4|4|4|79|P2|Orta|
|10.3c|3|4|5|3|5|4|78|P2|Orta|
|10.4b|3|4|4|4|4|4|75|P2|Uzun|
|10.5c|3|4|4|3|5|4|74|P2|Orta|
|10.7a|3|4|4|3|5|4|74|P2|Orta|
|10.7b|3|3|4|3|4|4|68|P2|Uzun|


### İkili deney planı

[OPT] 10. öneki kısaltıldı. Bu tablo ölçülmüş etki içermez. + ortak deney, ! ayrı kontrol kolu gerektiren potansiyel çatışma, ? henüz sınıflandırılmamış çift anlamındadır. Köşegen kendi kolunu belirtir. Her ! hücresinde önce mekanizmayı ayıran 2×2 çalışma yapılır. İki değişkenin tek başına güvenli olduğu gösterilmeden ortak kola geçilmez.

```text
     1a 1b 1c 2a 2b 2c 3a 3b 3c 4a 4b 4c 5a 5b 5c 6a 6b 6c 7a 7b 7c 8a 8b 8c
1a    -  ?  ?  ?  ?  ?  !  !  ?  ?  ?  +  ?  ?  ?  ?  ?  +  ?  ?  ?  ?  ?  ?
1b    ?  -  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  !  +  +  ?  +  ?  ?  ?  ?
1c    ?  ?  -  ?  ?  ?  !  ?  ?  +  ?  ?  ?  ?  !  ?  +  ?  ?  ?  ?  ?  ?  ?
2a    ?  ?  ?  -  +  +  ?  ?  ?  ?  ?  ?  ?  !  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?
2b    ?  ?  ?  +  -  +  ?  !  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?
2c    ?  ?  ?  +  +  -  !  ?  +  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?
3a    !  ?  !  ?  ?  !  -  !  +  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?
3b    !  ?  ?  ?  !  ?  !  -  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?
3c    ?  ?  ?  ?  ?  +  +  ?  -  ?  ?  ?  ?  !  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?
4a    ?  ?  +  ?  ?  ?  ?  ?  ?  -  +  +  ?  ?  ?  ?  +  ?  +  ?  ?  ?  ?  ?
4b    ?  ?  ?  ?  ?  ?  ?  ?  ?  +  -  +  ?  !  ?  ?  ?  ?  !  ?  ?  ?  ?  ?
4c    +  ?  ?  ?  ?  ?  ?  ?  ?  +  +  -  ?  !  ?  ?  ?  +  !  ?  ?  ?  ?  ?
5a    ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  -  +  ?  ?  ?  ?  ?  ?  +  ?  ?  ?
5b    ?  ?  ?  !  ?  ?  ?  ?  !  ?  !  !  +  -  !  ?  ?  ?  ?  ?  +  ?  ?  ?
5c    ?  ?  !  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  !  -  ?  !  ?  ?  ?  +  ?  ?  ?
6a    ?  !  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  -  +  ?  ?  ?  ?  ?  ?  ?
6b    ?  +  +  ?  ?  ?  ?  ?  ?  +  ?  ?  ?  ?  !  +  -  ?  ?  ?  ?  ?  ?  ?
6c    +  +  ?  ?  ?  ?  ?  ?  ?  ?  ?  +  ?  ?  ?  ?  ?  -  ?  !  ?  ?  ?  ?
7a    ?  ?  ?  ?  ?  ?  ?  ?  ?  +  !  !  ?  ?  ?  ?  ?  ?  -  ?  +  ?  ?  ?
7b    ?  +  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  !  ?  -  ?  ?  ?  ?
7c    ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  +  +  +  ?  ?  ?  +  ?  -  ?  ?  ?
8a    ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  -  +  +
8b    ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  +  -  +
8c    ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  ?  +  +  -
```
