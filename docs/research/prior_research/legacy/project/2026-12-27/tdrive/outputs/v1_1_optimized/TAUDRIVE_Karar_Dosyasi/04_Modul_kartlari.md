# 04 · M00–M23 görev ve yerleşim kartları
Her kartın ilk satırı entegrasyon belgesindeki sözleşmedir. Diğer satırlar öneridir. P0 önce ölçüm ve kontrol, P1 izole geliştirme, P2 önceki aşama kanıt ister. P2 etiketi M11 ve M12 referansını korur, görev değişikliğinin sırasını belirtir. [Karar tablosu](bulgular/modul_kararlari.csv)
## M00 · Gözlem ve veri kökeni · P0
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M00.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|Kamera geçmişi, ego, izinli rota ve kalibrasyon → ObservationBatch → M01 ve M17|
|görev A ve bağlantı|Girişte veri kökenini ve izinli kanalları denetle. M21 örneği kabul ederken aynı kimliği kullansın.|
|alternatif görev B|M19 için sensör erişim kaydı üret. Her kararda hangi veri görünürdü sorusunu yanıtla.|
|hazır kaynak ve yerel iş|NAVSIM ve CARLA okuyucuları. Yerel oturum, harita, araç ve kare anahtarı.|
|eğitim veya veri etkisi|Yeni oturum yüksek değerli. Aynı kareyi çoğaltmak bilgi eklemez.|
|ayırt edici deney ve ret şartı|Sahte oturum çakışması, gelecek kare, kamera kopyası ve kilitli kimlik reddedilmeli. Tek yanlış kabul veto.|

## M01 · Zaman ve koordinat hizalama · P0
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M01.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|ObservationBatch → SceneEnvelope → M02, M03, M07, M08|
|görev A ve bağlantı|M02, M03, M07 ve M08 öncesinde aynı gözlem anını yayınla. Her model kendi geçmiş ritmini alsın.|
|alternatif görev B|M09 ve M14 sınırında koordinat ve zaman denetçisi ekle. Ham yol ile dönüştürülmüş kopyayı izle.|
|hazır kaynak ve yerel iş|SE(2) ve kaynak model ön işleme kodu. Tek dönüşüm etiketi ve kalibrasyon özeti.|
|eğitim veya veri etkisi|Eğitim gerekmez. Viraj, geri yön, açı sarması ve saat sapması kapsanmalı.|
|ayırt edici deney ve ret şartı|Sabit nokta ve dönüşte gidiş dönüş hatası, kayıp kare ve çift dönüşüm. İlerideki kareye yuvarlama veto.|

## M02 · Bağımsız görsel kanıt · P1
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M02.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|SceneEnvelope → ActorEvidence ve ForecastEvidence → M23|
|görev A ve bağlantı|Görüntüden bağımsız nesne ve ışık kanıtını M23'e ver. M03 ile paralel çalıştır.|
|alternatif görev B|M06 için görünebilirlik ve kör bölge haritası üret. Boş ve güvenle gözlenmiş alanı ayır.|
|hazır kaynak ve yerel iş|UniAD Zoo ve ışık modeli. Sensör sayısı uyumu ve aktör kimliği köprüsü yerel.|
|eğitim veya veri etkisi|Önce dondur. Simülatör gerçek konumları yalnız ayrı tanı kolunda. Yağmur, örtülme ve yaya örneği ekle.|
|ayırt edici deney ve ret şartı|Aynı sahnede algı ile ayrıcalıklı girdinin kaçırma farkını ölç. Eksik görüşte sahte açık yol veto.|

## M03 · Görsel dil modeli · P1
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M03.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|İzinli görüntü ve ego geçmişi, rota → ClaimDraft → M04|
|görev A ve bağlantı|Qwen'i yavaş niyet ve kısıt danışmanı yap. M04 ve M06 üzerinden M10'a zaman sınırlı bağla.|
|alternatif görev B|M21 için zor sahne açıklayıcısı ve öğretmen olarak da kullan. Canlı rehberlik katkısını ayrıca ölç.|
|hazır kaynak ve yerel iş|Qwen-Drive frozen. Gerekçeli ve doğrudan kip, süre ve kaynak ayrımı yerel.|
|eğitim veya veri etkisi|Ağırlığı uzatılmış eğitimden etkilenmez. Önce aynı hızda farklı ışık ve farklı hızda aynı görüntü çiftleri.|
|ayırt edici deney ve ret şartı|Niyet değişince doğru adayın sırası, kırmızı ihlali ve yaş. Geç yanıtın yetki alması ya da hız tabanı veto.|

## M04 · Yapılandırılmış gerekçe · P1
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M04.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|ClaimDraft → ClaimSet → M05, M06 ve M18|
|görev A ve bağlantı|Serbest ifadeyi aktör, ilişki, ufuk, güven ve kanıt kimliğine çevir. M06 öncesinde sözleşme denetle.|
|alternatif görev B|M18'e karşıolgusal soru şablonu, M21'e çelişki etiketi sağla.|
|hazır kaynak ve yerel iş|AutoE2E taksonomisi. Yerel şema, kaynak ve geçerlilik maskesi.|
|eğitim veya veri etkisi|Önce ayrıştırıcı testleri. Yeni dil eğitimi önceliksiz.|
|ayırt edici deney ve ret şartı|Bozuk JSON, eksik aktör ve çelişkili zaman. Ayrıştırılamayan iddia doğru kabul edilirse ret.|

## M05 · Beş ufuklu kompakt anlam modeli · P1
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M05.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|Kaynak model etiketleri, izinli görsel özellikler ve ego → HorizonClaims → M06|
|görev A ve bağlantı|M03 ile paralel hızlı öğrenci. M10'a ufuk bazlı semantik özellik sağla.|
|alternatif görev B|M16 için erken uyarı üret. Sınıf değişimi beklenince P3 iste. M06 bağımsız kanıtı korusun.|
|hazır kaynak ve yerel iş|AutoE2E HorizonReasoningHead ve küçük yerel başlık. Algıdan özellik köprüsü.|
|eğitim veya veri etkisi|Geçiş etiketleri ve gözlenen izler kritik. İlk altı epoch tanısı sonrası veri büyürse tekrar süre tara.|
|ayırt edici deney ve ret şartı|4 s doğru eksi yanlış ufuk F1, son durumu kopyalama, yalnız hız kontrolü, NLL ve P3 kaçırma. Negatif farkta terfi yok.|

## M06 · İddia ve kanıt eşleştirme · P0
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M06.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|ClaimSet, HorizonClaims ve M23 kanıtı → GroundedClaim → M11, M17, M18|
|görev A ve bağlantı|M23 kanıtını M04 ve M05 ile eşleştir. Aday üretimiyle paralel, M10 öncesinde güveni aktar.|
|alternatif görev B|M21 için anlaşmazlık ve M16 için yeniden algı isteği üret. İki rolü ayrı tetiklerle sına.|
|hazır kaynak ve yerel iş|Atama ve kalibrasyon araçları. Bağımsız gözlem sayacı ve algı kaybı durumu yerel.|
|eğitim veya veri etkisi|Tekrarlanan aynı kare kanıt sayılmaz. Miss ile gerçekten boş yolu ayrı etiketle.|
|ayırt edici deney ve ret şartı|Yanlış destek, gereksiz HOLD ve toparlanma gecikmesi birlikte ölçülür. Kırmızı veya bayat kanıtta çıkış veto.|

## M07 · Akış eşleme ile plan üretimi · P1
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M07.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|A görünümü, ego, rota, seed → NativeTrajectorySet A → M09|
|görev A ve bağlantı|Dondurulmuş Flow ile ana rota ve farklı davranış adayları üret. M03'ün yavaş yanıtını bekletme.|
|alternatif görev B|M08 ile paralel, geçmişten türetilen yasal hedeflere göre farklı adaylar üret. Ortak M09'da koru.|
|hazır kaynak ve yerel iş|Qwen planlama uzmanı. Koşul arayüzü destekleniyorsa hedef ver, aksi halde örnekleri sonradan grupla.|
|eğitim veya veri etkisi|Tohum ve koşul çeşitliliğini artır. Yinelenen aday sayısını veri zenginliği sayma.|
|ayırt edici deney ve ret şartı|K sabitken geçerli mod sayısı, minimum ayrım, gerçekleşebilir en iyi puan ve süre. Yasa dışı ayrışma ret.|

## M08 · Difüzyon ile plan üretimi · P1
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M08.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|B görünümü, ego ve yerel bağlam → NativeTrajectorySet B → M09|
|görev A ve bağlantı|ReCogDrive bağımsız aday üretsin. M07 ile ortak saate bağla ve ilk adayların benzerliğini ölç.|
|alternatif görev B|Farklı bir DiffusionDrive uzmanını aynı rolde karşılaştır. Riskli sahnelerde ek örnek bütçesi ayrılabilir.|
|hazır kaynak ve yerel iş|Özgün ön kamera yolunu koru. Üç görüş adaptörünü ayrı kimlikle dene.|
|eğitim veya veri etkisi|Backbone dondurulur. DDIM bütçesi ve görsel alan değişimi ayrı sınanır.|
|ayırt edici deney ve ret şartı|Yalnız M08'in kurtardığı sahne sayısı ve baştan sona gecikme. DDIM2'deki ölçülmüş Oracle kaybı tekrar ederse reddet.|

## M09 · Ortak aday havuzu · P0
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M09.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|A ve B yerel planları → CandidateSet → M10 ve M12|
|görev A ve bağlantı|Adayları kimliklerini koruyarak ortak zamana taşı. M13 ön kontrolü için kopya hazırla.|
|alternatif görev B|M10 öncesi benzer adayları kümele. İki aileden katkı ve güvenli durma seçeneğini izle.|
|hazır kaynak ve yerel iş|Enterpolasyon ve mesafe araçları. Kayıpsız aday-soy ağacı yerel.|
|eğitim veya veri etkisi|Ek eğitim yok. K artışını benzersiz geçerli mod artışından ayır.|
|ayırt edici deney ve ret şartı|Sabit K kontrolünde kümelenme sonucu tek güvenli adayın ya da bir ailenin sistematik kaybı veto.|

## M10 · Kontrol duyarlı aday değerlendirme · P1
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M10.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|CandidateSet, M23, araç ve rota → CandidateFeatures → M11|
|görev A ve bağlantı|Fiziksel ön maske sonrası GTRS başlıkları ile mevcut özellikleri birleştir. M11'e aktar.|
|alternatif görev B|M11 davranış profili sağlarsa uygun adayların nihai sıralamasını M10 yapsın. Eşitlik çözümü sabit olsun.|
|hazır kaynak ve yerel iş|GTRS-Aug frozen veya çiftli lojistik. Yalnız dış K satırını kullan.|
|eğitim veya veri etkisi|Önce eğitim yok. Küçük füzyon başlığını oturum dışı tahminlerle eğitmek ikinci deney.|
|ayırt edici deney ve ret şartı|Oracle açığı ve durgun/hareketli fark. Dış sözlükten seçilen, gelecek skoru kullanan veya maskeyi delen aday veto.|

## M11 · Bellekli risk duyarlı seçici · P2
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M11.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|M10, M06, önceki müdahale ve GRU → aday kimliği, bağlam, değerler → M12|
|görev A ve bağlantı|Aynı CVaR-PPO ve GRU ile M10 öncesi sınırlı davranış tercihi seç. Hız, takip, konfor etkisini ayır.|
|alternatif görev B|M14 için önceden sınanan ağırlık kümesini seç. Üçüncü kol M16 ek örnek bütçesi. Aynı anda tek görev.|
|hazır kaynak ve yerel iş|TorchRL ve TUM-CONTROL yöntem kodu. Yerel eylem sözlüğü, geri bildirim ve politika eğitimi.|
|eğitim veya veri etkisi|Etkileşimli ortam gerekli. Eşit geçiş, tohum ve doğrulama kuralı kullan.|
|ayırt edici deney ve ret şartı|Aynı rolün sabit referansına ve eski seçiciye göre risk ve ilerleme. Yetki sınırını etkileyen eylem veto.|

## M12 · Sınırlı yörünge düzeltmesi · P2
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M12.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|Seçilen aday ve politika bağlamı → PolicyProposal → M13|
|görev A ve bağlantı|Yanal artık yerine adayın sınırlı zaman profili düzeltmesini üret. Ardından tam M13.|
|alternatif görev B|M11 tercihini izinli hız ve maliyet aralığına yansıtan adaptör ol. Öğrenilmiş artığın katkısını ölç.|
|hazır kaynak ve yerel iş|TorchRL dağılımları ve eğri kodu. Fiziksel birime dönüşüm yerel.|
|eğitim veya veri etkisi|Yeni eylem ölçeğinde eski checkpoint doğrudan taşınmaz. Uygulanan ve istenen artığı kaydet.|
|ayırt edici deney ve ret şartı|Doyma oranı, fren mesafesi, düzeltme öncesi ve sonrası uygunluk. Yeniden denetimsiz değişim veto.|

## M13 · Fiziksel uygulanabilirlik ve alternatifler · P0
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M13.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|Ham ve düzeltilmiş yollar, M23 ve araç sınırları → AcceptedReference → M14|
|görev A ve bağlantı|M09 sonrası ucuz kesin eleme, M12 ve hız planından sonra tam süpürülmüş denetim.|
|alternatif görev B|M14 tahminini ve alternatif yolu ayrı denetle. Hangi kısıt hangi zamanda bozuldu bilgisini M11'e geri ver.|
|hazır kaynak ve yerel iş|CommonRoad bağımsız çapraz kontrol. Yerel sürekli zaman ve harita eşlemesi.|
|eğitim veya veri etkisi|Öğrenme gerekmez. Köşe, sınır teması ve adımlar arası çarpışma üret.|
|ayırt edici deney ve ret şartı|Tam denetimle uyuşmazlık, yanlış güvenli kabul ve tüm adaylar elenince yetkisiz hareket veto.|

## M14 · Dinamik doğrusal olmayan MPC · P0
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M14.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|AcceptedReference, ego, M23 ve önceki giriş → ControlResult → M22|
|görev A ve bağlantı|Kalibre edilmiş araçla onaylı yolu izle. M10'a önceki çevrim izleme zorluğunu geri ver.|
|alternatif görev B|Düşük maliyetli kısa kestirimi M10'a ekle. Tam dinamik çözüm yetkili kontrol kolunda kalır.|
|hazır kaynak ve yerel iş|CasADi ve acados. Yerel kalibrasyon, geçiş maliyeti ve çözüm yapılandırması.|
|eğitim veya veri etkisi|Daha fazla araç manevrası faydalı. Aynı çözücü taramasını körlemesine uzatma.|
|ayırt edici deney ve ret şartı|C19 ret sınıfları, takip hatası, ham jerk, küresel yanal tepe ve P95. Başlangıç ihlalini gizleme veto.|

## M15 · Tek araç komut yazıcısı · P0
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M15.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|M22 yetkisi ve kontrol dizisi → CARLA isteği ve M17 kayıtları|
|görev A ve bağlantı|M22 sonrası tek olağan yazıcı. İvme-pedal eşlemesini sabit kalibrasyondan seç.|
|alternatif görev B|Gerçekleşen komut ve zaman bilgisini M14'e sonraki kare için geri besle. Ret freni ayrı sınıflansın.|
|hazır kaynak ve yerel iş|CARLA VehicleControl ve Autoware dönüştürücü. Araç başına tablo yerel.|
|eğitim veya veri etkisi|Araç ve zemin tabakalı komut yanıtı gerekir. Sürüş ağırlığı eğitilmez.|
|ayırt edici deney ve ret şartı|Tek yazım, komut dönüş zamanı ve ters pedal hatası. Çift yazım veya acil fren gecikmesi veto.|

## M16 · Asenkron çalışma ve bilgi yaşı · P0
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M16.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|Zaman damgaları, profil ve iş istekleri → geçerli sonuçlar ve yaş → tüketiciler|
|görev A ve bağlantı|Tek monoton saat, son geçerli sonuç ve kapasiteli kuyruk. Ağır işler paralel.|
|alternatif görev B|M05 geçişi ve M06 belirsizliğinde ek hesap ayır. İki üretici için asgari çağrı ve yaş sınırı koru.|
|hazır kaynak ve yerel iş|Süreç ve kuyruk araçları. Önbellek kimliği ve iptal politikası yerel.|
|eğitim veya veri etkisi|Önce sabit periyot ve olay tetikleme. Öğrenilmiş zamanlayıcı ancak ölçülmüş fark sonrası.|
|ayırt edici deney ve ret şartı|10.000 çevrim gerçek işçi, P95, azami yaş, iptal ve açlık. Eski veriye yeni saat verme veto.|

## M17 · Karar izi ve yeniden üretim · P0
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M17.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|Modül olayları → ebeveyn bağlantılı DecisionTrace → M18 ve M19|
|görev A ve bağlantı|Her adayın kökeni, dönüşümü ve kabul edilen yolunu kaydet. M15 sonucu ile kapat.|
|alternatif görev B|M18 tekrar oynatma ve M21 hata seçimi için indeks üret. Karar yolunda özet, ağır serileştirme kontrollü arka planda.|
|hazır kaynak ve yerel iş|Arrow, Parquet ve mevcut iz zinciri. Yerel kimlik ve eksiksizlik kontrolü.|
|eğitim veya veri etkisi|Yeni eğitim gerekmez. Saat, disk ve süreç hatası deneyi gerekir.|
|ayırt edici deney ve ret şartı|İz sürekliliği, yeniden hesaplanan karar, taşma ve kapanış. Kaybolan olay veya farklı yol özeti veto.|

## M18 · Karşıolgusal açıklama · P1
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M18.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|Karar izi ve sabit durum → müdahale etkisi → M19|
|görev A ve bağlantı|Karar sonrası M11 müdahalesi ve M13 nedeniyle değişmeyen kararları sınıflandır.|
|alternatif görev B|M03 gerekçesi, M05 ufku, M10 skoru ve M14 ağırlığı için tek değişkenli müdahale kur. Hataları M21'e besle.|
|hazır kaynak ve yerel iş|Mevcut XAI koşucusu ve kayıt tekrarları. Doğal ve müdahale kolu ayrımı.|
|eğitim veya veri etkisi|Yeni açıklama modeli önceliksiz. Gerçek geliştirme olayları gerekli.|
|ayırt edici deney ve ret şartı|Her adımda etki kaydı ve ilgisiz alan negatif kontrolü. Müdahalenin canlı araca yazması veto.|

## M19 · Değerlendirme ve belirsizlik · P0
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M19.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|Kilitli deney manifesti, olaylar ve başarısız koşular → sürüm bazlı tablolar|
|görev A ve bağlantı|Kampanya sonundaki ölçücüye ek olarak koşu öncesinde bölünme ve veri erişimini kontrol et.|
|alternatif görev B|Her dalgada Pareto, eşli fark ve veto defterini üret. Ağırlık seçiminden bağımsız doğrulama tut.|
|hazır kaynak ve yerel iş|Resmî değerlendiriciler, Optuna ve blok istatistiği. Protokol anahtarı yerel.|
|eğitim veya veri etkisi|Yeni bağımsız oturumlar öncelikli. Tohumlar sahne yerine geçmez.|
|ayırt edici deney ve ret şartı|Farklı protokolleri havuzlama, testle ayar, başarısız koşuyu silme ve maruziyet eksikliği veto.|

## M20 · Karşılaştırma adaptörleri · P1
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M20.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|Yerel model, izinler ve bütçe → standart skor veya yerel sonuç → M19|
|görev A ve bağlantı|Karşılaştırma ajanlarını aynı girişle bağımsız koş. Ayrıcalıklı uzmanı ayrı etiketle.|
|alternatif görev B|CaRL veya TF++ ile M21'e karşı örnek sağla. M11'e ancak çevrimdışı öğretmen olarak öner.|
|hazır kaynak ve yerel iş|CaRL, Think2Drive ve CARLA Garage. Giriş hakları ve alan eşleme yerel.|
|eğitim veya veri etkisi|Önce frozen uzman. Öğrencinin erişemediği etiketler gözlem kanalı olamaz.|
|ayırt edici deney ve ret şartı|Görevde başarı, öğretmen-öğrenci farkı ve girdi eşitliği. Simülatör gerçeğinin canlı öğrenciye sızması veto.|

## M21 · Veri üretimi ve alan aktarımı · P1
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M21.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|Eğitim kayıtları ve başarısızlıklar → sürümlü veri kümesi → M05, M11, M12|
|görev A ve bağlantı|M06, M13, M14 ve M18 hata nedenlerinden katmanlı veri seç. M00'a geri gönder.|
|alternatif görev B|Uniform kontrol havuzu ile zor durum havuzunu birlikte yönet. Aynı oturumdan komşu kareleri sınırla.|
|hazır kaynak ve yerel iş|Bench2Drive-Robust, CARLA ve veri okuyucuları. Etiket denetimi yerel.|
|eğitim veya veri etkisi|Yeni oturum, dur-kalk, farklı araç ve alan. Gerçek-sim oranı bağımsız deney.|
|ayırt edici deney ve ret şartı|Bütçe başına F1, NLL ve olay kapsamı. Tekrarlı veri artışını oturum artışı sayma.|

## M22 · Bağımsız komut yetkilendirme · P0
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M22.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|ControlResult, güncel kanıt, alternatifler ve saat → Authorization → M15|
|görev A ve bağlantı|M14 sonrasında bağımsız kesin yetki. Kararın yaşını gözlem anından hesapla.|
|alternatif görev B|M16'ya kalan süre sinyali sağla. Ön bildirim yetki oluşturmaz. Son denetçi yerinde kalır.|
|hazır kaynak ve yerel iş|Mevcut guardian ve Autoware tasarım örneği. Acil sınıf ve saat yerel.|
|eğitim veya veri etkisi|Eğitim yok. Geç, yanlış nesil, eski harita, eksik iz ve yetkisiz komut enjekte et.|
|ayırt edici deney ve ret şartı|Yanlış kabul sıfır. Karar anı ile uygulama dönüşü ayrı. RL'nin eşik değiştirmesi veto.|

## M23 · Kanıtın karar anına taşınması · P0
[Özgün kart](arsiv/TAUDRIVE_Entegrasyon/04_Moduller/M23.md)
|Soru|Karar|
|---|---|
|mevcut sözleşme|M02 izleri ve doğal tahmin zamanları → EvidenceSnapshot → M06, M10, M13, M14, M22|
|görev A ve bağlantı|M02 izlerini karar anına taşı. M06, M10, M13 ve M22 aynı anlık görüntüyü kullansın.|
|alternatif görev B|Birden çok olası hareket ve belirsizlik zarfını M13'e sağla. Öğrenilmiş işgali ayrı gölge karşılaştır.|
|hazır kaynak ve yerel iş|Kalman ve basit hareket modelleri. FIERY yalnız uygun sensörlerle. Yerel yaş ve kovaryans yönetimi.|
|eğitim veya veri etkisi|Örtülme uzunluğu ve dönüşler önemli. Yeni algı yoksa tahmini taze gözlem sayma.|
|ayırt edici deney ve ret şartı|Ufuk bazında kapsama, yanlış açık koridor ve gereksiz HOLD. İz yaşının sıfırlanması veto.|
