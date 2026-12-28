# 02 · Daha fazla veri ve eğitim ne zaman işe yarar?

## Önce neyin büyüdüğünü ölç

[Geliştirme manifesti](arsiv/tdrive/outputs/v1_1_optimized/plan/development.json) Boston için beş klip, dört toplama oturumu ve iki araç gösteriyor. 1 Ekim tarihli iki kesit aynı oturumdan. Pittsburgh doğrulamasında dört klip, dört oturum ve üç araç var. Eğitim ve doğrulama kesişimi yok. Queenstown kalibrasyonu başka bir veri ailesinden on log içeriyor. Bu yapı sızıntıyı azaltırken harita, araç ve veri kaynağı etkilerini birbirine bağlıyor. Bir doğrulama başarısızlığını yalnız şehre veya yalnız araca bağlayamayız.

**Önerdiğim ilk harcama yeni bağımsız olaylar.** Önce mevcut dört eğitim oturumunu sekiz ve ardından on altı oturuma çıkaran iç içe alt kümeler oluştur. Bunlar teklif edilen bütçeler. Erişilebilirlikleri henüz doğrulanmadı. Mevcut Pittsburgh doğrulaması ve kilitli test ayrımı korunur. Nihai model seçimi için tekrar tekrar görülmemiş yeni bir geliştirme doğrulaması ayır. Harita, oturum ve araç kümelerini gruplar arasında kesiştirme. Yeni veri bulunamazsa aynı oturumdan çoğaltmayı bağımsız artış diye raporlama.

|Olay çifti|Hangi kestirmeyi ayırır?|Öncelikli modül ve sonuç|
|---|---|---|
|Aynı düşük hızda kırmızı ve yeni yeşil|Hızdan dur kararı çıkarmak|M03, M05, M06. Yanlış hareket ve izinli kalkış gecikmesi.|
|Aynı görüşte yaya bekliyor veya yola giriyor|Tek kare yerine yön ve zaman kullanımı|M02, M23, M13. Kaçırma, doğru erken fren ve gereksiz HOLD.|
|Duruşta boş yol veya gizlenmiş araç|Boş nesne listesini açıklık saymak|M06, M22. Yanlış destek, görüş türüne göre belirsizlik ve kapsama.|
|Benzer rota, farklı eğrilik ve tutunma|Hız ile izleme zorluğunu ayırmak|M10, M12, M14. Tepe yanal ivme, yol dışına çıkma ve RC.|
|Aynı hızda iki araç, aynı araçta iki yük|Filo ve yük değişimi|M14, M15. İvme ve yaw-rate tahmin hatası, duruş mesafesi.|
|Aynı sahnede doğal, gecikmiş ve kopan akış|Veri yaşı ile sahne zorluğunu ayırmak|M01, M16, M23. Yetkisiz kullanım, yaş ve kuyruğun büyümesi.|
|Her iki üreticinin de kaçırdığı ve yalnız birinin kurtardığı olaylar|Üretici ile seçici sınırını ayırmak|M07–M11. Geçerli en iyi aday, seçici kaybı ve model başına kurtarma.|

Kritik olayları eğitimde zenginleştir. Doğal sıklıktaki doğrulama ile zor olay doğrulamasını ayrı yayımla. Aynı koşunun kareleri aynı grupta kalır. Veri miktarı, benzersiz oturum, farklı aktör olayı, km ve simülatör saati ayrı kaydedilir. Olay başlangıcına göre kümelenmiş sayımlar kullanılmalı.

## Veriyi beş katına çıkarmanın ölçülmüş sonucu

![Üç tohumlu öğrenme taraması](bulgular/ogrenme.png)

[M21 tablosu](bulgular/veri.csv) · [M05 ufuk tablosu](bulgular/ufuk.csv) · [RL bütçesi](bulgular/rl.csv)

|M21 uniform|4 s makro F1 ↑|Tüm ufuklar NLL ↓|Optimizasyon adımı|
|---|---:|---:|---:|
|400|0,2974|1,5212|40|
|800|0,3009|1,7527|70|
|1.200|0,3209|1,8378|100|
|2.000|0,3327|1,8205|160|

400 → 2.000 pencerede F1 yaklaşık 0,0353 arttı, NLL yaklaşık 0,2993 kötüleşti. [Eğitim betiği](arsiv/tdrive/outputs/v1_1_optimized/mining.py) her bütçede modeli yeniden başlatıyor ve 128'lik partilerle 10 epoch çalıştırıyor. Böylece veriyle birlikte güncelleme sayısı dört katına çıkıyor. Örtüşen pencereler ortak geçmiş taşıyor. Sonucu yalnız veri miktarına bağlamak hatalı olur. 2.000'de hata madenciliği F1 0,3258, anlaşmazlık 0,2982. İkisi de NLL'de uniformdan iyi, ikisi de 400 örneğin NLL'sinden kötü.

**Ayırıcı deney.** Aynı sürümde ve aynı başlangıç ağırlıklarında 400/2.000 pencere × 40/160 güncelleme. Kısmi partilerin etkisini kontrol etmek için sabit parti büyüklüğü kullan ve toplam görülen örneği kaydet. Sonra pencere sayısını tutup 4/8/16 oturum koşullarını karşılaştır. Aynı 400 pencereyi aynı sayıda yeniden kullanma kolu ezber kontrolüdür. İkinci taramada uniform, olay tabakalı ve yarısı uniform yarısı hata örneği karışımlarını dene. Modelin kendi hatalarını etiket gerçekliği sayma.

## Süre analizi ve eğitim kararı

**M05.** [60 epoch protokolünde](arsiv/tdrive/outputs/v1_1_optimized/semantic.py) seçilen epoch sıfırdan sayılıyor. İnsan sayımıyla 15 koşunun dördü 2., beşi 3., dördü 5., ikisi 6. epoch'ta en iyi doğrulama NLL'sini verdi. Ortanca 3. epoch. Kayıt bütün öğrenme eğrisini içermiyor. Bu gözlem aşırı öğrenmeyi tek başına kanıtlamıyor. Mevcut veriyle 120 epoch ilk yatırım olmamalı. Aynı öğrenme oranı eğrisinin 6, 15, 30 ve 60. noktalarında eğitim ve doğrulama kaybı, ufuk F1 ve kalibrasyonu kaydet. Farklı toplam uzunlukta kosinüs eğrisi kurmak süreye ikinci bir müdahale ekler.

Beş kayıp kolunun her birinde üç tohum ortalamasında doğru 4 s F1, yanlış ufuk ortalamasından düşük. En yüksek F1 veren ters karekök kayıpta fark −0,0118. Bazı tekil tohumlarda fark pozitif. [Özellik ve etiket kodu](arsiv/tdrive/experiments/e4_e5_real_navsim_semantics.py) açıklamalardaki gerçek kutuları kullanıyor. Etiketlerden biri hız 0,8 m/s altına düştüğünde, yaya/bisiklet önceliğinden sonra atanıyor. Bu eşik NAVSIM 0,1 m/s analiz eşiğinden ayrı. Üst üste gelen durumları tek etikete indirmek bilgi kaybettirebilir.

Önce yalnız hız, son etiketi kopyalama, geçmiş sırasını bozma, ufukları değiştirme ve algılanan izleri gerçek kutularla karşılaştırma kontrolleri. Sonra aynı hazır başlıkla iki küçük çıkış dene. Birincisi değişime kalan zaman, ikincisi eşzamanlı ön araç, yaya ve hareket bilgisidir. İlk karşılaştırmada eski altı sınıf değerlendirmesini koru. Farklı etiket tanımıyla alınan F1'i eskiyle doğrudan kıyaslama. [AutoE2E model kartında](https://huggingface.co/AutowareFoundation/auto_e2e) v1 Reasoning kapalı. Hazır başlık kodu, eğitilmiş görev ağırlığı yerine kullanılamaz.

**RL.** [Eğitim kaydı](arsiv/tdrive/outputs/v1_1_optimized/rl.py) 28 güncelleme, bölüm başına 12 adım içeriyor. 48, 96, 192 bölüm grupları sırasıyla 16.128, 32.256 ve 64.512 kayıtlı geçiş kullanıyor. Bunlar benzersiz etkileşim sayıları değil. BPTT 8 sabitken 96 → 192 geçiş grubu artışı CVaR90'ı 42,251'den 45,286'ya taşıdı. 96/8 kolu 48/1 referansına göre vekil CVaR90'ı yaklaşık %11,2 düşürdü. İlerleme 0,268 yüzde puan geriledi. Birden fazla ayar değişti. Katsayı 28 güncellemenin ortalama 26,33'ünde tavanda.

Daha önemli sorun, aynı j adayı için negatif sürekli artığın vekil maliyeti düşürebilmesi. Kodda maliyet çarpanı 1 − 0,25 × max(−δ, 0). Örneğin uygulanabilir bir δ=−0,4 için maliyet %10 düşer. Çarpışma ve ilerleme aynı j kaydından gelir. Artık ödüle de girer, sonraki fiziksel sahne bu eylemle tekrar üretilmez. Bu mekanizma ölçülen farkın gerçek sebebini ispatlamaz. Önce j sabitken δ müdahalesinde bir sonraki ego durumu, aktör tepkisi, temas ve ilerlemeyi yeniden hesapla. Sonra 48×56, 96×28 ve 192×14 ile eşit 32.256 geçişte karşılaştır. Kazananı 1×/2×/4× bütçede öğrenme eğrisiyle izle. Eğitimi, ayrı doğrulama sahnelerinde risk ve ilerlemede ortak iyileşme sürüyorsa uzat.

**Frozen uzmanlar.** Qwen, ReCogDrive, GTRS ve varsa uzman ağırlıklarını sabit tut. Yeni veri bu aşamada doğru kamera, temiz geçmiş, adayların çeşitliliği, kalibrasyon ve küçük adaptörlerin öğrenmesi yoluyla işe yarar. Aynı ağırlıkla çıkarımı daha uzun çalıştırmak sadece daha çok örnek veya farklı hesap bütçesi verir. Büyük ağırlık güncellemesi mevcut tercih kapsamında önerilmiyor.

**Kalibrasyon ve alan.** Queenstown’dan Pittsburgh’a taşınan 4 s ECE 0,1046 → 0,3094 ve Brier 0,2319 → 0,3321 çıktı. Önce giriş alanlarını, navigasyon komutunun mevcut olup olmadığını ve etiket tanımını eşleştir. Ortak 2 s temas adaptörü ancak pozitif olaylar ve 2 s kesintisiz takip varsa eğitilir. Veri yoksa olasılık yerine eksik kanıt durumu kullan. Gerçek/sim oranları 100/0, 80/20 ve 50/50 sabit örnek ve adım sayısında ayrı koşulmalı. Alan içi kazanım kadar alan dışı gerilemeyi de kaydet.

## Yeni negatif kontrol · Olay gerçekten değiştiğinde ne oluyor?

[15 kayıtlı doğrulama çıktısını](bulgular/ufuk_olay.csv) yeniden puanladım. Aynı 567 pencerenin 199'unda 0 ve 4 s gerçek etiketleri farklı. Diğer 368'inde uçlar aynı. Arada değişip dönenler ikinci grupta kalıyor. Her iki tahmin başlığı da **aynı 4 s etiketi** ile karşılaştırıldı. 0 s karşılaştırması modelin kendi tahminidir. Hesaplanan tam 4 s F1 değerleri 15/15 önceki tabloyla eşleşti.

|Üç tohum ortalaması|Tüm pencere 0 s → 4 s başlığı|Değişen 199 pencere 0 s → 4 s başlığı|
|---|---:|---:|
|CE|0,3565 → 0,3220|0,1925 → 0,1881|
|Kosinüs|0,3323 → 0,3129|0,1920 → 0,1894|
|Focal|0,3443 → 0,3207|0,1928 → 0,1938|
|Ters karekök|0,3495 → 0,3385|0,2105 → 0,2081|
|Son ufuk ağırlığı|0,3310 → 0,3005|0,1969 → 0,1798|

Tam örnekte beş yöntemde de 0 s başlığı daha yüksek makro F1 verdi. Değişim alt grubunda yalnız Focal yaklaşık 0,0010 olumlu fark gösterdi. Bu küçük fark aynı doğrulama örneğinden seçilmiş keşifsel bir bulgudur. Ters karekök kolunda gerçek etiketlerin farklılaştığı pencerelerin yaklaşık %33'ünde 0 ve 4 s tahminleri birbirinden ayrılıyor. Ayrışmak tek başına doğru tahmin anlamına gelmez. Bu yüzden bir sonraki M05 deneyi özellikle geçiş zamanını, değişen sınıf çiftlerini ve gözlem kalitesini hedeflemeli. Bu alt grup seçiminde gelecek etiket kullanımı yalnız çevrimdışı tanıya aittir. Çalışma anında modülün girdisi olamaz.
