# Astra V1.1 · Terfi hakemliği

**Karar REJECT · Optimized sürümüne terfi reddedildi.** 27 Aralık 2026. Bu karar geliştirme kanıtı içindir. Kilitli final ölçümü yapılmadı. Bağımsız bir dış hakem görev almadı. İnceleme, önceden mühürlenen ölçütlerin mevcut sonuçlara uygulanmasıdır.

[Plan](astra_opt_blueprint.md) · [Deney kayıtları](astra_optimization_execution_report.md) · [Geliştirme karşılaştırmaları](../outputs/v1_1_optimized/tables/paired_development.csv)

## Veto defteri

İstek sekiz başlıktan söz ediyor. Ayrı sonuç gerektiren dokuz maddeyi tek tek izledik.

|Madde|Durum|Kararı belirleyen kanıt|
|---|---|---|
|Oturum sızıntısı|KISMEN KAPANDI|Yeni 5/4/10 ayrımında harita, araç ve oturum ayrık. Eski ağırlıklar ve tarihsel bölünme geçerli temiz eğitim sayılmıyor.|
|Checkpoint seçimi|KISMEN KAPANDI|M05 doğrulama NLL, RL sabit son güncelleme. Ortak üç tohumlu sürüm seçilemedi.|
|0/24 tamamlama|AÇIK|Geliştirme rotasında 12 kısa bölümün hiçbiri tam bitmedi. Önceki 24 senaryoyla eşdeğer ölçüm yok.|
|16,27 m/s² tepe|AÇIK|2.400 geliştirme karesinde 7,349 m/s². Hedef 4. C19 en yüksek kabul 8/45.|
|50 ms saat ve yetki|KISMEN KAPANDI|Tek saat ve ret yolu eklendi. Yeniden denetim kolunda 50,004187 ms dönüş, gerçek P3 testi eksik. En hızlı birleşik CARLA P95 35,077 ms.|
|M06 kayıp ve yanlış destek|KISMEN KAPANDI|20 kayıpta gölge kolu UNKNOWN verdi. Gerçek kamera kapsamı ve 43/506 tekrar ölçümü açık.|
|M05 ufuk özgüllüğü|AÇIK|Ters karekök kayıpta 4 s F1 0,339, yanlış ufuklar 0,350.|
|0,1 m/s altı işaret değişimi|AÇIK|Bir durgun doğrulama klibinde tüm yöntemler 100 aldı. Bu örnek ayırt edici değil.|
|C13 aktör belirsizliği|KISMEN KAPANDI|Aktör kimliği, tipi, darbe ve kare için kayıt ve birim testi var. Yeni C13 temas kanıtı yok.|

### Ek veto

M17 kaydının bütünlüğü tek başına M14 yolunun M13 tarafından denetlendiğini göstermiyor. Doğrudan bağlantı laboratuvarda örnek dizisi eşliğini sağladı. Canlı deneyde toplam dört şerit ihlali oluştu. Bu kol reddedildi. M11 indeks değişikliğinin fiziksel çıktıya etkisi mimariye bağımlı kaldı. Acil fren M15 kabulü sayılmadı.

### İstatistik ve protokol

Dört Pittsburgh doğrulama klibinde çiftli seçicinin v1 farkı +0,521 puan, %95 aralığı [−1,286, +2,944]. V2 ilk aşama +0,053 [0, +0,158]. 36 karşılaştırmanın tamamında Holm p 1,00. Bir klibin üç tohumu üç bağımsız sahne olarak sayılmadı. Sıfır temasın 0,553 km maruziyetle gözlenmesi güvenlik üstünlüğü sağlamaz. Özellikle yeniden denetim kolundaki gecikme aşımı ve şerit ihlalleri ortak kapıyı kapatır.

### 2024–2026 konumu

* [NAVSIM 2024](https://arxiv.org/abs/2406.15349) kayıt tabanlı, tepkisiz değerlendirme çerçevesini verir. Boston ve Pittsburgh alt kümesi yayımlanmış navtest karşılaştırmasını desteklemez.
* [Pseudo-Simulation 2025](https://arxiv.org/abs/2506.04218) ve [resmî sürüm notları](https://github.com/autonomousvision/navsim/releases) takip sahneleri ile iki aşama ayrımını gerektirir. Bu çalışmanın ilk aşama sonuçları tam EPDMS sıralamasına giremez.
* [DiffusionDrive, CVPR 2025](https://openaccess.thecvf.com/content/CVPR2025/papers/Liao_DiffusionDrive_Truncated_Diffusion_Model_for_End-to-End_Autonomous_Driving_CVPR_2025_paper.pdf) çok modlu örnekleme ve hesap bütçesini birlikte inceler. Burada yalnız ReCogDrive başlığını hızlandırmak v2 aday tavanını düşürdü. Cihaz, girişler ve ölçüm sınırları farklı olduğundan FPS sıralaması yapılmadı.
* [NAVSIMv2+, Aralık 2026 ön baskısı](https://arxiv.org/abs/2612.18155) sentetik gece ve LiDAR koşullarını ayrı değerlendirir. Mevcut üç kameralı alt kümede bu koşullar yok. Gece veya algı dayanıklılığı üstünlüğü çıkarılamaz.

**Sonuç.** 314 yazılım testinin geçmesi sürüm onayı için yetersiz. Yetki ve geometri, gerçek sürekli çalışma zamanı, doğrulanmış temas verisi, kamera kaynaklı belirsizlik, dinamik aktörlü RL ve zamansal özgüllük açıkken final seti korunmalıdır. Aynı final setinde ikinci bir ayar denemesi planlanmadı.
