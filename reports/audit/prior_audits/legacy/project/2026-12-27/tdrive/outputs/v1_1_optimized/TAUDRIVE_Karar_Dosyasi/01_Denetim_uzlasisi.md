# 01 · Denetimlerin ortak kararı ve ayrıştığı noktalar

## Kanıt hiyerarşisi

Önce aynı sürüme ve koşula ait ham ölçüm, ardından çalıştırılan kod, deney raporu, tasarım önerisi ve dış makale dikkate alındı. Üç inceleme aynı eski veriyi kullandığında bağımsız örnek sayısı artmıyor. Eski denetimlerin kararları ayrı tutuldu. Bu incelemede önceki çapraz hükümlerin satırları yeniden sayıldı. Tüm tarihsel deneyler tekrar çalıştırılmadı.

|Kaynak|Modelin ana yorumu|Bugünkü kullanım|
|---|---|---|
|[Carbon ana rapor](arsiv/carbon_full_audit_report.md) ve [7 bölümün dizini](arsiv/carbon_report/00_YONETICI_OZETI_VE_DENETIM_KARNESI.md)|Kendi karnesinde 44 bulgu, 7 darboğaz ve 34 doğrudan düzeltme bildiriyor. Kontrol, zaman, GRU ve fiziksel takip için somut değişiklikler öneriyor.|Her düzeltme için çalışma yolunu ve sürümü kontrol et. Kendi test sayısını güncel birleşik sonuçla toplama.|
|[Neon tam denetim](arsiv/neon_full_audit_report.md)|Dokuz kritik gerekçe ile Strong Reject öngörüyor. Özellikle M13 sonrası yol değişimi ve politika etkisinin ölçülememesi üzerinde duruyor.|Canlı karar izinin sonuna kadar geometri, saat ve yetkiyi takip et. Eski ölçümün başka kola aktarılmasını engelle.|
|[Astra tam denetim](arsiv/tdrive/audit_reports/astra_full_audit_report.md) ve [ilk hakem](arsiv/tdrive/audit_reports/astra_reviewer_sota_verdict.md)|23/24 özel başarı ile 0/24 tamamlama ayrımını, adil karşılaştırmayı ve kontrol yetkisini sorguluyor. İlk karar REJECT.|Özel başarı, rota kapsamı ve tamamlama farklı sütunlarda kalır.|
|[Astra uygulama](arsiv/tdrive/audit_reports/astra_optimization_execution_report.md) ve [son karar](arsiv/tdrive/audit_reports/astra_post_opt_verdict.md)|Geliştirme deneylerinde ortak terfi sağlanmadı. Son karar REJECT. Dış bağımsız hakem yok.|Yeni rapor bu kararı değiştirmiyor. Son ölçüm hakkı korunuyor.|
|[G0–G7](arsiv/tdrive/docs/FULL_AUDIT_G0_G7.md), [mimari uygunluk](arsiv/tdrive/docs/ARCHITECTURE_CONFORMANCE_AUDIT.md), [devreye alma](arsiv/tdrive/docs/INTEGRATION_STATUS.md)|Tarihsel kampanyanın ve modül varlığının kapsamını belgeliyor. Son durum C8 girdilerinin sınırlarını açıkça yazıyor.|24 senaryonun koşulmuş olması 24 rotanın tamamlandığını göstermez. Modül adı da yüklenen ağırlığın kanıtı sayılmaz.|

## Önerilerin tamamına erişim

|Model|Teyit|Revize|Güncel değil|Çürütüldü|Toplam|
|---|---:|---:|---:|---:|---:|
|Neon|34|95|32|8|169|
|Carbon|40|82|36|5|163|
|Toplam|74|177|68|13|332|

[Birleştirilmiş 332 hüküm](bulgular/neon_carbon.csv) her modelin özgün kimliği, kaynak satırı, kanıtı, gerekçesi ve plan kararını içerir. [Astra’nın 24 kartı](bulgular/astra.csv) tam metin olarak ayrı. Farklı ayrıntı düzeyindeki kartları bağımsız fikir sayısına çevirmedim. Neon'un 13 reçetesi ve Carbon'un yedi büyük önceliği birçok alt karara ayrılmıştır. Teyit, deney gerekçesinin desteklendiğini gösterir. Terfi için deney sonucu gerekir.

## Konu bazında sentez

|Konu|Neon|Carbon|Astra ölçümü ve bu raporun kararı|
|---|---|---|---|
|Seçilen yol|ARCH-01, OPT-02. Seçilen geometri kayboluyor.|OPT-02. Yanal referansı doğrudan aktar.|Laboratuvarda 24/24 eşleşti, canlıda dört şerit ihlali var. Kaynağı ve zamanı koru, yeniden zamanlanan yolu tekrar M13'e ver. Doğrudan kol kapalı kalır.|
|Donma|OPT-01. Bağıl hız ve tehlike süresi kullan.|Takip zarfı ve beklemeden çıkış. CB033 hız zorlaması da öneriyor.|20 kontrollü kayıpta belirsizlik yolu çalıştı. Gerçek donma azalması açık. Zorunlu hız ve kırmızıda çıkış veto.|
|C19|OPT-03/04. Sınırları ve düzenlileştirmeyi incele.|OPT-01. IRK, Hessian, sıcak başlangıç ve iç esneklik.|53 ayarın en iyisi 8/45. Tek sayısal neden varsayımını bırak. Başlangıç uygunluğu ile çözücü hatasını ayır.|
|RL|OPT-08. Maliyet ölçeği ve çarpanı sorgula.|OPT-04. Oturum ayrımı, GRU ve iki hızda dual güncelleme.|96/8 vekil kuyrukta daha iyi, ilerleme daha düşük. Ortamı düzeltip rolü ayrıca sına.|
|NAVSIM|Aday yenileme, N8 ve veri ölçeği.|Üç kamera, komut ve nedensel özellikler.|Dört doğrulama klibi, tek durgun klip var. Yeni skorlayıcıyı ortak havuzda gölge çalıştır. Sabit geçmiş saati her modelin özgün sözleşmesinden türetilir.|
|M05 ve kalibrasyon|Focal, zamansal nitelik ve daha büyük örneklem.|Semantik başarı ve XAI kapsamını genişlet.|Beş kolda da ortalama doğru ufuk üstünlüğü yok. Hedeflerin zaman bilgisini önce doğrula. Kalibrasyonu temas riskiyle karıştırma.|
|Çalışma zamanı|OPT-11/12. Vektörleştirme ve bellek.|Yüksek öncelikli kontrol ve ayrı GPU işleri.|Rota sorgusu hızlandı, jerk yükseldi. 50 ms yazım anı ile dönüş anı farklı. Sıcak işçide çıktı yaşı ayrıca ölçülmeli.|
|XAI|Aday müdahalesinin etkisini takip et.|200 gerçek sahne ve çok adaylı doğrulama öneriyor.|54 laboratuvar müdahalesi var. Geliştirme için kilitli 12 log kullanılamaz. Gerçek geliştirme sahnelerinde M11 rolüyle uyumlu müdahale tasarla.|
|İstatistik|Karşılaştırılabilir alt kümeler ve veri kökeni.|Çoklu tohum ve Pareto taraması.|Önceki 36 karşılaştırmada Holm p=1,00. İyileşme kanıtı yetersiz. Bu sonuç eşdeğerlik de ispatlamaz.|

[Neon önerileri](arsiv/neon_optimization_proposals.md) · [Carbon önerileri](arsiv/carbon_optimization_proposals.md) · [Astra önerileri](arsiv/tdrive/audit_reports/astra_optimization_proposals.md) · [16 rol ve karar matrisi](arsiv/tdrive/audit_reports/astra_opt_blueprint.md)

## Veto kaydı ve kararın değişmesi için gereken kanıt

|Durum|Madde|Kapanış deneyi|
|---|---|---|
|Kısmi|Oturum sızıntısı|Yeni kaynaklar dahil tüm eğitim, kalibrasyon ve doğrulama köklerinin kesişimini boş göster. Devralınan ağırlıklar ayrı izlenir.|
|Kısmi|Checkpoint seçimi|Aynı seçim kuralıyla üç tohumda ortak uygun konfigürasyon, yeni doğrulama oturumunda teyit.|
|Açık|0/24 tamamlama|Yeterli süreli tam rota geliştirme kampanyası ve yalnız mühürden sonra nihai paket.|
|Açık|Yanal ivme|Aynı maruziyette ham küresel tepe en çok 4 m/s².|
|Kısmi|Saat ve yetki|Gözlemden komut dönüşüne gerçek saat, her kararda yaş ve yetki kaydı, 10.000 çevrim.|
|Kısmi|M06|Yanlış destek, doğru destek kapsamı, boş algı ve fiziksel kayıpta ayrı oranlar.|
|Açık|M05 ufuk|Değişim sahnelerinde doğru 4 s çıktısının permütasyon ve sabit sınıf kontrolünü geçmesi.|
|Açık|Durgun NAVSIM|Çok sayıda bağımsız dur-kalk oturumunda eşli alt grup ölçümü.|
|Kısmi|C13 aktörü|Kare, aktör, darbe vektörü ve benzersiz temas eşlemesi olan yeni geliştirme vakası.|
|Ek veto|M13–M14|Tüm onaylı örneklerin zaman ve yol eşitliği, canlı ihlal artışı sıfır.|

Önceki kapılar [gate.csv](arsiv/tdrive/outputs/v1_1_optimized/tables/gate.csv) içinde. Eski ölçüm, geliştirme ve tek seferlik final ayrı sütunlarda. Tarihsel test artışı 174, 243 ve son 314/314 olarak farklı sürümlere ait. [Son test kaydı](arsiv/tdrive/outputs/v1_1_optimized/logs/suite_final) ve [önceki fark dökümü](arsiv/tdrive/outputs/v1_1_optimized/logs/diff.stat) 24 dosya, 197 ekleme, 40 silme bildiriyor. Bu raporlama turunda üretim kodu değişmedi ve bu testler tekrar çalıştırılmadı.
