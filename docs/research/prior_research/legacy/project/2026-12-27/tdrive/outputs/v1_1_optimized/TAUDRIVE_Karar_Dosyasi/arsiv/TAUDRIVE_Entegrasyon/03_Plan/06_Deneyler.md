# Deney tasarımı ve karşılaştırma planı

## Araştırma soruları

| Soru | Sınanacak ilişki | Deney |
|---|---|---|
| RQ1 | İki üretici aynı K ve ayrı bir eşit hesap bütçesinde birbirini tamamlıyor mu? | E2, E18 |
| RQ2 | Aynı adaylarda öğrenilmiş seçim kazanç sağlıyor mu? | E3 |
| RQ3 | Çok ufuklu yapılandırma karar kalitesini değiştiriyor mu? | E4, E10 |
| RQ4 | Bağımsız kanıt hatalı ifadelerin etkisini sınırlıyor mu? | E5, E13 |
| RQ5 | Kuyruk maliyeti düşerken ilerleme kaybı oluşuyor mu? | E6, E7 |
| RQ6 | Takip talebi ve geçmiş kontrol müdahaleleri sürüşü etkiliyor mu? | E3, E8, E17 |
| RQ7 | Kayıtlı verideki bulgular yeni çevrelerde sürüyor mu? | E9, E14, E15 |
| RQ8 | Alternatif VLM’nin semantik kazancı hesap maliyetini karşılıyor mu? | E11 |
| RQ9 | Kompakt model hangi koşullarda yararlı hız ve doğruluk dengesi sunuyor? | E11, E12, E16 |

## Deney kartları

| ID | Değiştir | Sabit tut | Ölç ve yorumla |
|---|---|---|---|
| E1 | Doğal ve uyarlanmış işleme | Aynı kayıt, model, seed, sürüm | Tensör ve poz farkı, resmî skor sapması. İlk ayrışan aşamayı sakla. |
| E2 | A, B, eşit karışım. K=2,6,12 | Ortak sahne, dört saniye, aynı sıralayıcı | Oracle kazancı, çeşitlilik, tekrar ve kayıp aday. Eşit hesap bütçesini ayrı koş. |
| E3 | Sezgisel, denetimli, bandit, eğitilmiş PPO. GRU ve attention ayrı kapalı | Aynı dondurulmuş havuz, eşit geçmiş erişimi | Oracle farkı, seçim sırası ve kuyruk maliyeti. CARLA eğitimini kayıtlı değerlendirmeden ayır. |
| E4 | Dil yok, metin, tek ufuk, beş ufuk, karışık ufuk | Önceden üretilmiş aynı yollar | Seçimin değişimi, risk, ilerleme. A’nın iç reasoning etkisini ayrı tut. |
| E5 | Doğrulama yok, öz güven, fiziksel kanıt, kalibrasyon | Aynı iddialar ve görünürlük katmanları | Sınıf bazlı kesinlik, duyarlılık, Brier ve ECE. Oracle yalnız eğitim/tanı üst sınırı. |
| E6 | Ortalama PPO, sabit ceza, Lagrange, CVaR | Ortak kontrol, yedek yol ve maliyet tanımı | Bölüm maliyeti, kuyruk sayısı, çarpışma/km, ilerleme ve takılma. |
| E7 | Kapalı, hız, yanal, iki kanal | Aynı seçilmiş ham yol | Minimum açıklık, jerk, eğrilik, M13 müdahale oranı. |
| E8 | Kinematik MPC, dinamik NMPC, ufuk, ağ, sıcak başlangıç, üst 1/3/6 | Aynı araç ve rota | Takip RMSE, gevşeme, çözüm başarısı ve süre dağılımı. |
| E9 | Şehir, trafik, hava, sürtünme, örtülme, kamera kaybı, ego hatası | Aynı model, eşli rota | Bozulma eğrisi. Görülmemiş şehir ile aynı şehir bozulmasını ayır. |
| E10 | Tek bir iddiayı kaldır, güveni veya ilişkiyi değiştir | Aday, GRU, RNG ve fiziksel kanıt | Olasılık değişimi, aday, düzeltme ve komut etkileri. Çevre müdahalesini ayrı koş. |
| E10-H | Açıklamasız, kısa, kanıt bağlantılı | Dengeli vaka zorluğu ve sunum sırası | Anlama, süre, yanlış karara güven ve uygun güven. Önce kurum süreci ve onam. |
| E11 | 3.5/3.8 kaynak model, kompakt model, desteklenen hassasiyetler | Görüş ve soru kümesi | Ufuk doğruluğu, kalibrasyon, hesap ve bellek. Desteksiz hassasiyeti boş bırak. |
| E12 | Cache açık/kapalı, ardışık/paralel, P0–P3 | Eşli sahne sırası | İşlemci süresi/sahne, veri yaşı, risk ve gerçek çağrı sayısı. |
| E13 | Görsel ve dil, piksel/BEV/nesne, doğrudan ve gerekçeli kip | Desteklenen aynı model içinde kıyas | Temsil veya ek girdi etkisini model ailesi farkından ayır. |
| E14 | Tek geçiş, çeşitlendirme, hata odaklı yeniden toplama | Eşit örnek ve ayrıca eşit hesap | Görülmeyen rota başarısı, tekrar ve sınıf dengesi. |
| E15 | AlpaSim ve NuRec aktarımı | Uyumlu sahne, kamera ve araç | Desteklenen sahne sayısı ve aktarım kaybı. Gerekli varlık yoksa eksik olarak bildir. |
| E16 | Periyodik, EDF, yaş/olay odaklı, M23 açık/kapalı | Ortak iş yükü ve kayıt geçmişi | Yaş dağılımı, kuyruk kaybı, risk ve kaçırılan sonuç. |
| E17 | Gecikme, takılan çözücü, yanlış nesil ve M22 etkisi | Aynı olay enjeksiyonu | Geç kabul, müdahale ve takip. Yetkisiz alternatifleri yalnız gölge kayıtta incele. |
| E18 | Doğal sistem, ortak kontrol, sabit havuz, eşit K, eşit hesap | Her panelde diğer etkenlerin listesi | Etkin sensör, hesap, harita ve ayrıcalık tablosu olmadan üstünlük çıkarma. |

## Başvuru sistemleri

| Grup | Kimlikler ve yöntemler |
|---|---|
| Kayıt tabanlı | N0 sabit hız, N1 EgoStatusMLP, N2 TransFuser, N3 yalnız A, N4 yalnız B |
| Aday ve seçim | N5 ikili sezgisel, N6 öğrenilmiş seçici, N7 yapılandırılmış gerekçe, N8 kanıt ve risk |
| Kendi protokolü | N9 AutoE2E BEV-GRU, KITScenes. Doğal 6,4 s çıktının ortak ufuk kıyası ayrı tutulur. |
| Ayrıcalıklı CARLA | C0 BasicAgent, C1 BehaviorAgent, C2 Traffic Manager |
| Ortak NMPC | C3 klasik rota ve engel, C4 yalnız A, C5 yalnız B, C6 ikili sezgisel, C7 RL ve statik gerekçe, C8 tam sistem |
| Doğal öğrenilmiş | C9 SimLingo, C10 UniAD. Ortak takip uyumu varsa ikinci bir panel üret. |

Autoware Classic, AutoE2E CARLA uyarlaması ve VAD, E18 ana kıyaslarına dahildir (G31–G45, s. 72–77). Önce rota, harita, sensör ve kontrol izinlerini belgelemek gerekir. C3’ü tüm Autoware yığını çalıştırılmış gibi adlandırma. Farklı erişim düzeyindeki ajanları sistem karşılaştırmasında göster, bu farklardan doğrudan yöntem etkisi çıkarma.

## Hesap ve istatistik

1. NAVSIM v1.1 PDMS ile v2.1.2 EPDMS için farklı veri, metrik cache ve resmî değerlendirici sürümü kaydet. İki skoru tek ortalamada birleştirme.
2. Kayıtlı karşılaştırmada oracle farkını aynı havuzda `en yüksek ödül − seçilen ödül` tanımla. Maliyet için işareti ters çevir. İki yöntemin de geçerli adayı olmayan sahnelerinde bu farkı sıfır yapma. Kapsama ve boş havuz oranını ayrıca hesapla.
3. ADE için eşleşen zaman noktalarındaki Öklid uzaklıklarını ortala. FDE için yalnız tanımlanan son zamanda geçerli pozları kullan. 1/2/3/4 s raporla. Doğal beş saniye çıktısı olmayan modeli beş saniye kıyasına sokma.
4. CARLA’da rota başarısı, Driving Score, tamamlanma, ihlal, yakın geçiş ve müdahaleyi ayrı sun. Kilometre başına oran için toplam olayı toplam geçerli mesafeye böl. Sıfır mesafeyi ayrıca göster. Bench2Drive tam sonuç listesinde 220 rota kimliğini, tekrarları ve çökmeleri denetle. Geliştirme alt kümesini tam test gibi sunma.
5. Aynı rota ve trafik seed’ini eşleştir. Eğitim seed’i ile ortam seed’ini ayır. Önerilen analizde rota/log kümelerini geri koyarak örnekle, iki sistemin eşlerini birlikte taşı. Her yinelemede oran ve CVaR’ı yeniden hesapla. %95 yüzdelik aralığı, yineleme sayısını ve örnek sayısını bildir. Çoklu birincil testlerde Holm düzeltmesini önceden belirt.
6. E10-H için açıklamaları bağımsız anotatörle doğrula. Örnek büyüklüğünü pilot varyansı ve hedef etkiyle planla. Katılımcı ile senaryoyu tekrarlı ölçüm faktörleri olarak ele al. Teknik sadakat ile insan güvenini tek ölçüde toplama.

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


| ID | Başlık | Tür ve X | Y veya renk | Karşılaştırma | Yer |
| --- | --- | --- | --- | --- | --- |
| G31 | Genel mimari performansı | Sistem bazlı çubuk | Sürüş skoru | Doğal sistem, eşlenmiş rota | Ana T15 |
| G32 | Modüler, uçtan uca ve hibrit | Gruplu çubuk | Skor, tamamlama ve başarı | Autoware Classic, UniAD, τDRIVE | Ana T15 |
| G33 | Autoware Classic ve τDRIVE | Senaryo bazlı fark | Başarı farkı (yüzde puan) | G45 üzerinden τDRIVE eksi Autoware | Ana T15 |
| G34 | Planlayıcı karşılaştırması | Yöntem bazlı çubuk | Sürüş skoru | Ortak NMPC ve aynı araç | Ana T15 |
| G35 | Çarpışma sıklığı | Yöntem bazlı çubuk | 100 km başına olay | Toplam çarpışma ve mesafe | Ana T16 |
| G36 | Rota tamamlama | Yöntem bazlı çubuk | Ortalama tamamlama (%) | Erken durma ve başarısızlıklar dahil | Ana T16 |
| G37 | Sürüş konforu | Üç panel | İvme ve jerk RMS | Aynı hız aralıklarında boyuna ve yanal ivme ile jerk | Ana T16 |
| G38 | Kritik olaylar | Gruplu çubuk | Başarı (%) | Örtülme, önüne geçme, sola dönüş ve acil fren | Ana T16 |
| G39 | Çevresel dayanıklılık | Koşul ısı haritası | Başarı (%) | Açık hava, yağmur, sis, gece ve sensör kaybı | Ana T16 |
| G40 | Hesaplama verimliliği | Gruplu çubuk | Gecikme (ms) | Gözlemden komuta p50, p95 ve p99 | Ana T17 |
| G41 | Güvenlik ve ilerleme sınırı | Tamamlamaya göre dağılım | 100 km başına çarpışma | Yüksek tamamlama ve az çarpışma | Ana T17 |
| G42 | Yeni haritalara genelleme | Gruplu çubuk | Başarı (%) | Aynı trafikte bilinen ve yeni haritalar | Ana T17 |
| G43 | Hata türleri | Yığılmış çubuk | Başarısız koşulardaki pay (%) | Her başarısız koşuya tek ana neden | Ana T18 |
| G44 | Açıklama ve izlenebilirlik | Gruplu çubuk | Denetlenen kararlar (%) | Karar izi, kanıt bağı ve tekrar | Ana T18 |
| G45 | Senaryo bazında başarı | Senaryo ve yöntem matrisi | Başarı (%) | Eşlenmiş olaylar, sayılar ve aralıklar | Ana T18 |
