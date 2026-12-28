# τDRIVE • Eğitim ve runtime taşıması olmadan performans önerileri

27 Aralık 2026 | 02.41 oturumu, Carbon, Neon, Astra ve son karar dosyasındaki tekrarlar birleştirildi. Bu bir öneri envanteri. Kaynakların durumu önceki incelemeye dayanıyor. Yeni deney, indirme veya bağımsız uyumluluk testi yapılmadı.

**Okuma anahtarı** — Yerel = elimizdeki kod, kayıt veya ağırlıkla başlanabilir. Hazır = dışarıdan alınabilecek kod ya da araç var, arayüz ve doğrulama bize ait. Donuk = yayımlanmış ağırlıkla deney adayı. Tasarım = yöntem alınabilir, τDRIVE uygulamasını biz kurarız. Gölge deneyde araç komutu değişmez. Kalibrasyon burada fiziksel ölçüm ve mevcut ayarların karşılaştırılmasıyla sınırlı.

## 1. Neden bu sıra?

|Geliştirme kaydındaki bulgu|Karara etkisi|
|---|---|
|12 kısa CARLA bölümünde tamamlama 0/12. 2.400 kare boyunca hedef hız 8,5 m/s. Yanal tepe 7,349 m/s², hedef ≤4.|Önce viraja giriş hızı, fiziksel durum ve pedal cevabını ayır. Bu bölümler eski 24 senaryonun tekrarı sayılmaz.|
|Komut kaynağı değiştiğinde yüksek jerk %37,5, sabitken %11. C19’da 53 ayarın hiçbiri 8/45 kabulü aşmadı.|Geçişleri ve başlangıç durumunu ölç. Birlikte görülme nedenselliği kanıtlamaz.|
|M13→M14 doğrudan bağlantısı laboratuvarda 24/24 eşleşti. Canlıda dört şerit ihlali çıktı.|Reddedilen bağlantıyı kapalı tut. Hangi aşamada yolun veya zamanın değiştiğini saptamadan devreye alma.|
|Dört NAVSIM klibinde N8 → seçici → havuzdaki en iyi aday v1 için 90,35 → 90,87 → 91,73. V2 ilk aşamada 94,08 → 94,13 → 94,17.|V2’de bu havuzun kalan payı küçük. Bir durgun klipte herkes 100 aldı. Yeni dur-kalk sahneleri ve aday çeşitliliği gerekli.|
|M05’te beş yöntemde de 0 s başlığı 4 s hedefini 4 s başlığından daha iyi tahmin etti.|Uzun ufuk iddiasını sınırlı tut. Mevcut başlıkları erken uyarı olarak ayrıca ölç.|
|Önceki envanterde 19 kaynak sürümü ve 25 ağırlık dosyası eşleşti. Qwen altı aday ortalaması 2,345 s, yaş sınırı 0,5 s.|Dosyanın varlığı canlı katkıyı kanıtlamaz. Her adayın kaynağını ve yaşını izle.|

## 2. Hierarchical RL ve M11’in dört alternatif rolü

**İlk deney için önerim** üstte durum makinesi, ortada mevcut CVaR-PPO + GRU ile aday seçimi, altta sabit NMPC profilleri. Böylece hiyerarşinin faydasını yeni politika eğitmeden sınayabiliriz. Tam öğrenilmiş Hierarchical RL için uyumlu üst ve alt politikalar gerekir. Önceki taramada bu sözleşmeye uyan bir paket doğrulanmadı.

|No|Yöntem|Bu turda uygulanabilecek kısmı|
|---|---|---|
|01|Üst katman, M24|Şerit takibi, takip, yol verme, durma, kontrollü ilerleme ve yasal şerit değişimi için durum ve çıkış koşulları tanımla.|
|02|Orta katman, M10–M12|Geçerli adayları sırala. Hedef hız ve takip aralığını ayrı profillerde karşılaştır. Mevcut M11 giriş ve çıkış anlamlarını koru.|
|03|Alt katman, M14|Konfor, ilerleme ve takip ağırlıkları ile ufku sınırlı bir katalogdan seç. Başlangıçta her profili ayrı sabit koşuda dene.|
|04|C1 davranış tercihi|2–3 sabit tercih profilini aynı izde karşılaştır. Gereksiz bekleme, yanlış kalkış, ilerleme ve kuyruk riskini ölç.|
|05|C2 NMPC ayarı|[TUM-CONTROL](https://github.com/bzarr/TUM-CONTROL) katalog mantığını al. Araç için profilleri önceden derle. Geçişte ilk komut sıçramasını ölç.|
|06|C3 aday bütçesi|Sabit toplam bütçeyle Flow ve Diffusion kotasını geçerlilik ve tazeliğe göre kurallı değiştir. İki ailenin de katkısını ölç.|
|07|C4 yardımcı eleştirmen|Mevcut değer çıktısının kapsamını incele. Aday başına maliyet yoksa kayıtlı sonuçlarla çevrimdışı kıyasla. Aynı riski iki kez cezalandırma.|

C1–C4 alternatif görevlerdir. M11’in aday indeksini profil, ağırlık, bütçe veya aday değeri olarak yeniden adlandırmak geçersiz sonuç verir. Yeni eylem politikaları sonraya kalır. Hiçbir profil trafik kurallarını, fiziksel sınırları, zaman sınırını, M13 veya M22 yetkisini değiştiremez.

## 3. Birleştirilmiş yöntem listesi

### Girdi, algı, semantik ve gelecek tahmini

|No|Alınabilecek parça|τDRIVE bağlantısı|
|---|---|---|
|08|Yerel · M00–01, resmî okuyucular|Kamera geçmişi, kalibrasyon, odometri, ego dönüşümü ve zaman eşlemesi. Özgün çalıştırıcıyla giriş ve çıktı eşitliği. Gelecek etiketlerini ayır.|
|09|Yerel · M02, ışık sınıflandırıcı ve Bench2DriveZoo|Bağımsız nesne, ışık ve görünürlük kanıtı. UniAD’ın altı kamera gereksinimini üç görüntüyü çoğaltarak karşılama.|
|10|Yerel · [Qwen-Drive](https://github.com/QwenLM/Qwen-Drive-1.0) M03|Doğrudan planlama ve gerekçeli kipi aynı karede kıyasla. Niyet, öncelik, tehlike ve belirsizlik danışmanı olarak değerlendir.|
|11|Yerel · AutoE2E taksonomisi M04|Sabit “yeşil/yol açık” iddialarını kaldır. Ham çıktı, kanıt kimliği, aktör, ilişki, ufuk, güven ve geçerlilik süresi taşı. Eksik gerekçe eksik kalsın.|
|12|Yerel · M05|Ufuk karıştırma, şimdiki zaman ve sabit tahmin kontrolleri. Durum değişimi ve erken uyarı başarısını ayrı ölç. AutoE2E Reactive ağırlıkları hazır dünya modeli sağlamıyor.|
|13|Yerel · M06|Kayıp, bayat ve çelişkili kanıtta UNKNOWN. Yeniden algılama, histerezis ve yanlış destek ölçümü. Paylaşılan görsel özellikleri iki bağımsız kanıt sayma.|
|14|Yerel · M23|Kalman, sabit hız ve çoklu hareket varsayımlarıyla aktör izini karar anına taşı. Görüş kaybında belirsizliği büyüt.|
|15|Donuk · [WoTE](https://github.com/liyingyanUCAS/WoTE) M26|Önce kendi 256 prototipiyle gölgede sınama. Harici adaylara aktarım için kapsama ve yakınlık ölç.|
|16|Donuk · [FIERY](https://github.com/wayveai/fiery) M30|Gelecek doluluk haritasını M23 ile kıyasla. Kamera geometrisi ve alan değişimini denetle. Kimlikli iz ve ego eylemine tepki ayrı görevler.|
|17|Tasarım · M26/30|2–5 s aday bazlı gelecek, zamansal BEV, çok modlu aktör hareketi, eyleme bağlı etkileşim ve modeller arası uyuşmazlık. Hazır uyumlu çıktı bulunursa ayrı deney.|
|18|Hazır · M32–33, scikit-learn ve [PyTorch-OOD](https://github.com/kkirchheim/pytorch-ood)|Semantik doğruluk ile fiziksel temas riskini ayır. Brier, güvenilirlik, dağılım dışı örnek ve yanlış destek ölç. Eksik 2 s takibi negatif sayma.|

### Aday üretimi, çeşitlilik ve sıralama

|No|Alınabilecek parça|τDRIVE bağlantısı|
|---|---|---|
|19|Yerel · M07 Qwen Flow|Gerçek görüntü kaynaklı adayları rota şablonlarından ayır. Geçmiş ve izinli haritadan farklı hedefler dene. Bir kolda ortalama tek mod, 0,0529 m ayrım görülmüş.|
|20|Yerel · M08 [ReCogDrive](https://github.com/xiaomi-research/recogdrive)|VLM ve RL planlayıcı sürümlerini eşle. Özgün ön kamera ile yerel üç görüşü ayrı ölç. Görüntü değişince adayın değiştiğini doğrula.|
|21|Tasarım · davranış çeşitliliği|Takip, hızlanma, konforlu fren, mesafe koruma, yol verme, kontrollü ilerleme, yasal kaçınma ve duruş için kota dene. Desteklenmeyen koşulları sonradan sınıflandır. 8×4 eski deney fikridir.|
|22|Yerel · M09|Ortak zaman ve koordinat, açı sarması, benzer adayları kümeleme, kaynak ve tohum takibi. CARLA 3+3 ile NAVSIM 6+6 ayrı. K artışını yeni geçerli davranış sayısıyla değerlendir.|
|23|Donuk · [DiffusionDrive](https://github.com/hustvl/DiffusionDrive)|Anchor ve truncated diffusion yaklaşımını ayrı M08 kolunda eşit aday sayısı ve süreyle kıyasla.|
|24|Yerel · örnekleyici|DDIM 2–5, uyumlu DPM-Solver ve çıkarımda risk/sürülebilir alan güdümü. Önceki 5→2 denemesinde başlık 171→70 ms, v2 Oracle 78,83→75,00. Otomatik kabul etme.|
|25|Yerel · M10|İlerleme, TTC, şerit, konfor, kural, takip edilebilirlik, belirsizlik ve toparlanma maliyetlerini ayrı raporla. N1/N5/N8 ve mevcut çiftli seçiciyi hız dilimlerinde kıyasla.|
|26|Donuk · [NVIDIA GTRS-Aug](https://github.com/NVlabs/GTRS) M10|M09 kopyasını 4 s × 10 Hz × x,y,yaw biçimine getir. Tam okuyucuyu doğrula. Sadece harici K adayın ilk aşama skorlarını kullan. Sözlükten aday seçme. Skorları temas olasılığı sayma.|
|27|Yerel · M12|Yanal düzeltme ile sınırlı zaman/hız düzeltmesini ayrı dene. Orijinal adayı sakla. Son zamanlı yolu tekrar denetle.|

### Davranış, donma ve fiziksel yetki

|No|Alınabilecek parça|τDRIVE bağlantısı|
|---|---|---|
|28|Hazır · [Autoware](https://github.com/autowarefoundation/autoware_universe) M24/31|Kavşak, kör nokta, görüş engeli, geçiş hakkı ve durma çizgisi mantığını al. Lanelet2, aktör geçmişi ve görüş alanını eşle.|
|29|Tasarım · M34|CRUISE → APPROACH → YIELD → HOLD → OBSERVE → CREEP → RELEASE. Kırmızı kilidi ve güncel koridor kanıtı zorunlu. Zaman aşımı tek başına kalkış izni vermez.|
|30|Yerel · M13/M22|Mesafe eşiği yanında TTC, zaman aralığı, göreli hız, fren mesafesi ve histerezis. Sensör kaybı, blokaj, yeniden planlama ve acil durumu ayrı izle.|
|31|Hazır · [CommonRoad Drivability Checker](https://github.com/CommonRoad/commonroad-drivability-checker) M25|İkinci çevrimdışı denetçi. Yol sınırı, araç boyutu, örnekler arası süpürülmüş alan, çarpışma ve dinamik uygunluk uyuşmazlıklarını kaydet.|
|32|Tasarım · iki aşamalı M13|M09 sonrasında kesin geçersizleri ele. M12 ve hız profili sonrasında tam kontrol yap. Ön elemenin kaybettirdiği geçerli en iyi adayı ölç.|
|33|Yerel · M13→14→22→15|Onaylı önekin zaman ve geometrisini karşılaştır. Çift dönüşüm ve rotadan yeniden üretimi yakala. M22 son yetki, M15 tek olağan yazıcı. Bağımsız acil fren ayrı kaydedilir.|

### Araç, hız ve kontrol

|No|Alınabilecek parça|τDRIVE bağlantısı|
|---|---|---|
|34|Yerel · M14 durum kestirimi|Sıfıra sabitlenen yanal hız yerine gövde hızını hesapla. Direksiyon birimi, ivme sınırı ve doygunlukları ham değerle birlikte izle.|
|35|Tasarım · M29 sistem tanılama|Gaz, fren ve direksiyon basamağı, sabit yarıçap, sinüs, farklı hızda duruş ve düşük tutunma testleri. Kütle, atalet, aks, lastik rijitliği, direnç, direksiyon oranı ve gecikmeyi belirle.|
|36|Tasarım · lastik modeli|Doğrusal, Fiala ve Pacejka modellerini ayrı manevralarda 0,1/0,5/1 s öngörü, yaw ve iz hatasıyla karşılaştır.|
|37|Hazır · Autoware Accel Brake Map Calibrator ve Raw Vehicle Cmd Converter M28|Hız–pedal–ivme tablosu, ölü bölge, doygunluk ve gecikme. Mevcut 0,22 ofseti ve %55 NMPC/%45 hız karışımını ayrı faktörler olarak sına.|
|38|Yerel · M15 geri besleme|İstenen, gönderilen ve gerçekleşen komutları aynı karede izle. Gerçekleşen komutu sonraki kontrol durumuna taşı. Normal devirde süreklilik cezasını dene.|
|39|Hazır · [CommonRoad Velocity Planner](https://github.com/CommonRoad/commonroad-velocity-planner) M27|Yay uzunluğu boyunca ileri–geri hız planı. Eğrilik ve değişimi, görüş, tutunma, kavşak, öndeki araç, fren, yanal ivme ve jerk bütçeleriyle viraj öncesi yavaşla.|
|40|Hazır · [Autoware Velocity Smoother](https://github.com/autowarefoundation/autoware_core/tree/main/planning/autoware_velocity_smoother) ve [Ruckig](https://github.com/pantor/ruckig)|Alternatif hız yumuşatma ve olağan komut geçişi. Acil freni geciktirme. Sonucu fiziksel denetimden geçir.|
|41|Yerel · acados/CasADi|Başlangıç ihlali, sayısal hata, zaman aşımı ve gerçek uygunsuzluğu ayır. C03 sıfır hız başlangıcı, C19 tutunma ve C4 kalkışı ayrı testler.|
|42|Yerel · NMPC ayarları|Q/R ölçekleri, giriş değişim cezası, Hessian düzenleme, CONVEXIFY, Levenberg–Marquardt, HPIPM ve süreye bağlı SQP yedeği. Yumuşak iç hedeflerin dış fizik sınırını aşmasına izin verme.|
|43|Tasarım · tahmin ufku|İlk 1 s için 50 ms, sonraki 2 s için 100–200 ms adımlar. Primal/dual sıcak başlangıç, hazırlık ve geri besleme ayrımı. Çok oranlı kontrolü simülatör fizik adımıyla doğrula.|
|44|Tasarım · toparlanma|Normal takip, başlangıç ihlalinden güvenli dönüş ve bağımsız acil kontrolü ayır. Başlangıç ihlalini gizleme. Dönüş süresi ile tekrar ihlali ölç.|

### Karşılaştırma, verimlilik ve deney kalitesi

|No|Alınabilecek parça|τDRIVE bağlantısı|
|---|---|---|
|45|Yerel · M16|Mevcut ortamda olay tetiklemeli P3, tek saat, sonuç yaşı ve süre aşımı reddi. Gerçek kamera girişinden komuta kadar ölç.|
|46|Yerel · M10/M13/M17|NumPy ile toplu geometri, çarpışma ön elemesi, sınırlı tampon ve diske yazma. Sayısal eşitlik, RAM eğimi ve P95 izle.|
|47|Yerel · M17/M18|Karar izi, karşıolgusal aday/niyet/ufuk/profil değişimi, ilgisiz değişiklik kontrolü. Son komuta etkisini ve engelleyen kapıyı kaydet. XAI kapsamını 30→150 genişletme önerisi.|
|48|Donuk · [CaRL ve Think2Drive](https://github.com/autonomousvision/CaRL), [TransFuser++](https://github.com/autonomousvision/carla_garage) M20/M35|Uzman karşılaştırması ve zor sahne keşfi. Ayrıcalıklı girdileri ayır. M11 yerine doğrudan takılamaz. M35’in damıtma kısmı bekliyor.|
|49|Yerel · M20|AutoE2E, SimLingo, UniAD ve Zoo ajanlarını aynı giriş izinleri ve bütçeyle kıyasla. Kamera uyumsuzluğunu ve ayrıcalıkları raporla.|
|50|Tasarım · M21/M36|Aday üretilmedi, elendi, yanlış seçildi, takip edilemedi veya geç kaldı şeklinde hata sınıflandırması. C13 temasında aktör, tür, darbe ve olay karesini doğrula.|
|51|Hazır · [Bench2Drive-Robust](https://github.com/Thinklab-SJTU/Bench2Drive-Robust), [AlpaSim](https://github.com/NVlabs/alpasim) M36/38|Kamera bozulması, gecikme, örtülme, dinamik aktör ve düşük tutunma regresyonları. Simülatör sonuçlarını ayrı tut.|
|52|Hazır · [Optuna](https://github.com/optuna/optuna) M37|Geliştirme verisinde kısıtlı çok amaçlı parametre araması. İhlalli koşuları ele. Kalanlarda ilerleme, konfor, gecikme ve CVaR–verimlilik dengesini raporla.|
|53|Yerel · M19|Oturum, araç ve harita ayrımı. Durgun, dur-kalk ve hareketli dilimler. NAVSIM tam iki aşama ve CARLA rota kapsamını ayrı genişlet. Eşli güven aralığı, çoklu test düzeltmesi ve km başına olay. Tohumları bağımsız sahne sayma.|

## 4. Deney sırası

1. **A — Referans.** C8 şablonlarıyla gerçek Qwen ve ReCogDrive girdilerini ayır. Önce gölge kayıt. M13’ten geçen yol ile M14 girdisini ve M15 çıktısını eşle.
2. **B — CARLA.** Aynı araç, rota ve 42/43/44 tohumlarında mevcut/ölçülmüş pedal haritası × mevcut/CommonRoad hız planı. Dört koşulda RC, DS, şerit, kalkış, duruş mesafesi, yanal tepe ve ham 20 Hz jerk P95. Ardından iki aşamalı M13’ü izole et.
3. **B + C1 — Hiyerarşi.** Aynı havuz ve M11 ağırlıklarıyla düz seçim, davranış katmanı ve sabit profilleri kıyasla. Sonra C2 kataloğunu ayrı ekle. C3 ve C4 bağımsız araştırma kolları.
4. **D — NAVSIM.** Sabit K=12 üzerinde N8, mevcut çiftli seçici ve GTRS. Sonra havuzu değiştirerek farklı Flow hedefleri ve DiffusionDrive. Her havuz içinde en iyi geçerli aday ile seçilen arasındaki farkı raporla. Gelecek tahmini hatalarında WoTE ve FIERY’yi ayrı değerlendir.
5. **E — Regresyon.** İlk günden itibaren hataları kaydet. Aynı hatayı yeniden üret, ardından uzman ve stres testleriyle kapsamı büyüt.

Ek eşli deneyler: ölçülen durum × pedal tablosu, hız planı × komut devri, M02 × M06 histerezisi, M13 ön eleme × M10, Flow çeşitliliği × M08 uzmanı, M11 profili × M12 zamanı, M05 uyarısı × M16 tetikleme, M23 yayılımı × M13 süpürülmüş alan.

**Önceki proje kabul ölçütleri** canlı P95 ≤25 ms, gerçek P3 ≤50 ms, yaş ≤0,5 s, yanal tepe ≤4 m/s², jerk P95 ≤50 m/s³ ve sıfır yetki/iz hatası. Bunlar proje hedefleri. Son karar REJECT olarak duruyor. Kilitli final verisi geliştirme için kullanılmaz.

## 5. Kaynak dizini

- 27 Aralık 02.41 oturumu, 03.17 V2.0 önerisi ve devamındaki hazır bileşen ve modül kararları.
- [Carbon](carbon_optimization_proposals.md) · [Neon](neon_optimization_proposals.md) · [Astra deney kartları](tdrive/audit_reports/astra_optimization_proposals.md)
- [Gerçekleştirilen deneyler](tdrive/audit_reports/astra_optimization_execution_report.md) · [Ret gerekçeleri](tdrive/audit_reports/astra_post_opt_verdict.md)
- [Hazır bileşen araştırması](tdrive/audit_reports/astra_frozen_integration_research.md) · [M00–M38 kaynak ve bağlantı matrisi](tdrive/outputs/v1_1_optimized/reuse/integration_matrix.csv)
- [Araç ve kontrol](tdrive/outputs/v1_1_optimized/TAUDRIVE_Karar_Dosyasi/03_Arac_ve_kontrol.md) · [24 modül kartı](tdrive/outputs/v1_1_optimized/TAUDRIVE_Karar_Dosyasi/04_Modul_kartlari.md) · [A–E mimarileri](tdrive/outputs/v1_1_optimized/TAUDRIVE_Karar_Dosyasi/05_Mimari_secimler.md) · [Deneyler](tdrive/outputs/v1_1_optimized/TAUDRIVE_Karar_Dosyasi/06_Eylem_plani.md)
