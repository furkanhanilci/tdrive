# 01 · İlk tasarımdan tek çalışma ağacına

Tarihsel kayıt. [Son kararlar ve geçerlilik sırası](06_KARAR_KRONOLOJISI.md) · Zaman kısıtı yok. Güncel nominal seyir hedefi 50 km/sa.

Tarihler çalışma ve Git kayıtlarına dayanır. İlk kampanyalardaki sayılar dönem raporlarından gelir. Tarihi bir commit'in oluşturulduğu tarih, sürüşün gerçekleştiği tarih sayılmamalıdır.

## Eylül ve Kasım 2026 · Araştırma sorusu

Eylül ayındaki ilk tasarım tartışmalarında çoklu yörünge üretimi, ajan sorumlulukları ve belleğin karar üzerinde nasıl etkili olacağı tartışıldı. Kasımda tez mimarisi ve hangi iddiaların deneyle savunulabileceği ele alındı. Tasarımın ayırt edici sorusu şu oldu. Aynı algı girdilerinde birden çok üretici, öğrenilmiş risk seçimi ve fiziksel veto birlikte kullanıldığında hangi bileşen gerçekten fayda sağlıyor?

Daha sonra üç ayrı ölçüm zorunlu hale geldi. Birincisi üreticinin geçerli aday üretmesi, ikincisi seçicinin bu adayları gerçekten değerlendirmesi, üçüncüsü uygulanan komutun kapalı çevrim sonucunu değiştirmesi. Bir modülün belleğe yüklenmesi bu üç ölçümden hiçbirini tek başına karşılamaz.

## 22–27 Aralık · Ortam, model erişimi ve ilk doğrulama

Yerel tez ortamı kuruldu. Kaynak sabitlemeleri, simülatör bağlantısı, veri bölümleri ve işçi ortamları ayrıldı. Aynı makinede farklı paketlerin yalıtılması gerekiyordu. İki GPU, dış diskte model önbelleği ve CPU çözücüleri bu dönemde çalışma düzeninin parçası oldu. Taslak kod ile çalışan ölçüm arasındaki fark, sonraki testlerin kapsamını belirledi.

İlk kısıtlı değerlendirmede 4,8 m/s hız tavanı, kalkış rampaları, vites ve bekleme müdahaleleri vardı. Sınırlar kaldırılınca 48 koşuda 30, 40 ve 50 km/sa hedefleri için sırasıyla 6/16, 5/16 ve 5/16 bitiş kaydedildi. 27.358 karede 13.746 hareketsiz kare, 4.163 bayat görüntü ve 610 zaman aşımı raporlandı. Üç şerit kesme uyaranı beklenen koridora girmedi. Bu nedenle olayın gerçekten gerçekleşmesi başarı ölçümünden ayrıldı.

V1.1 uyarlamasının Town04 sınavı 0/32 bitiş, 6,70 km/sa ortalama, 96,82 m/s³ ham jerk P95 ve 10.716 istemci güvenlik müdahalesi verdi. Ek haritalar 0/6 kaldı. İlgili dönem [88720b5](https://github.com/furkanhanilci/tdrive/tree/88720b5) kesitinde izlenebilir.

## 27–28 Aralık · Hızlı çekirdek ve sınırları

İkinci dönemde sensör işçileri, radar ve çoklu takip, örtülme ve tek yazıcı güçlendirildi. Son radar kümesi işlendiğinde kamera izini atlayan güncelleme düzeltildi. 152 ana koşu, 357 protokol kaydı ve ek geliştirme tekrarları farklı paydalardır. Town04 sınavında 28/32 bitiş, açık yol 50 km/sa hedefinde 37,68 km/sa ortalama ve 50,70 km/sa tepe kaydedildi. Genel karar P95 19,49 ms idi.

Van ve yaya 2 × 2 düzeninin 16/16 koşusu temassız bitti. Rota 107'de örtülü yaya deneyindeki temas karesi tam sistemde 0, çekirdekte 128, örtülme çıkarılınca 127, takip çıkarılınca 32, radar çıkarılınca 6 oldu. Bu bir senaryoya özgü kanıttır. Klasik kol da ana düz rotalarda 28/32 ve 0 temas aldığı için genel üstünlük gösterilemedi.

421 ivme ihlali, kalkışta sabit gaz, geçiş torku, düşük hız fren doygunluğu ve çözücü reddi incelendi. Ayrıcalıklı şerit ve ışık bilgisi ile eksik öğrenilmiş üst katmanlar da kabulü engelledi. [4c1aa97](https://github.com/furkanhanilci/tdrive/tree/4c1aa97) eski inceleme kesitidir.

## 28–29 Aralık · Planlama yetkisi ve V4

Kamera, radar ve yerel sürüş alanı çalışmaları hızlandı. Hızlı kontrolün bütçesini korumak için semantik yorumlama ve üretici planlama ayrı saatlerde ele alındı. Öğrenilmiş planlamanın sessizce devre dışı bırakılması yasaklandı. M07, M08 ve geometrik üreticinin altışar adayı tek havuza taşındı. Nihai adayın M11 tarafından seçilmesi, M12 düzeltmesinin sınanması ve M13 vetosundan sonra belleğin aynı kararda ikinci kez ilerlememesi kararlaştırıldı.

[Onaylı tasarım](../research/current_phase/v4_onay/README.md) 39 numaralı modül ve 29 ek parçayı tanımlar. 68 düğüm tasarım kapsamıdır. [Modül denetimi](../audit/FULL_MODULE_AUDIT.md) canlı kullanımın hangi aşamada kanıtlandığını gösterir. 81affb5 ile tek karar ve maskeler, d529578 ile aday koşullu dünya modeli, 005d003 ile sekiz artık bileşeninin değerlendirilmesi kaydedildi.

Oturum sızıntısı kontrolünde yalnız dosya adını ayırmanın yetersiz olduğu görüldü. Çakışan yedi günlük eğitimden çıkarıldı. [Yeni ayrım](../research/emergent_research/session_split.md) ile 35 yerine 28 eğitim günlüğü ve 117.599 yerine 89.823 pencere kullanıldı. Doğrulama ADE 0,7326'dan 0,7416 metreye yükseldi. Daha sıkı ayrımın maliyeti korundu. Dondurulmuş `d280f8bd` kesiti bu döneme aittir.

## 30 Aralık · Sürekli yürütme, araç arayüzü ve ölçüm

0b114ca ile senaryo tanımları sabitlendi. 1.920 tarifin 480 kapalı alt kümesinde sensör kontrolleri ile gerçek dinamik olay başarımı ayrı tutuldu. Harita değişiminde kimlik ve fizik hazır olma beklemesi, görüntü tekrar kontrolü, farklı üreticilerin navigasyon indeksleri, değişken belirteç uzunluğu ve M15 geri okuma izleri ele alındı.

Tek karar yolundan sürekli yürütmeye geçişte bölüm başına kalıcı işçiler, GRU durumu, planın kaynağı ve güncel radar ayrıldı. Duruş fizibilitesi ve dejenere çözücü sınırları düzeltildi. Normal sürüş Ackermann üzerinden yürütüldü. Acil fren bağımsız ham komutta kaldı. Yinelenen frenin istemci önbelleğinde bastırılması ayrı araç tanıtıcısı ile incelendi. [Dönemin bütünlük raporu](../../reports/pre_antigravity/E2E_INTEGRITY_AUDIT.md) 100 adımın kapsamını ve kalan sınırları gösterir.

## 30–31 Aralık · Manuel denetim, muadiller ve sadeleştirme

Otomatik denetim yerine dört görev klasörü, bağımsız okuma ve her görev için ayrı raporlama seçildi. Daha sonra denetim öncesi ikinci bir inceleme dizini kuruldu. 18 deneyde sınırlı entegrasyon kontrolleri yapıldı. [Sonuç dizininde](../../reports/comparisons/README.md) her kanıt kendi özgün commit'ine bağlıdır. İki çalıştırılamayan deney ve bir ortak ad toplamı şişirmemelidir.

İlk raporda açıklar bulundu. Yeniden hesaplama, özellikle yönlendirme yanlılığı, zaman damgası anlamı ve fren sonrasındaki geri okuma ayrımını öne çıkardı. Önce çalışma kopyalarının birleştirilmesine karar verildi. Algoritmik onarımların sırası [DURUM.md](../../DURUM.md) içindedir.
