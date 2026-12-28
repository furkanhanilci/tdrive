# τDRIVE V2 | 40–50 km/sa CARLA sınavı

28 Aralık 2026 · CARLA 0.9.15 · Lincoln MKZ 2020 · İki RTX A5000

**Sürüm reddedildi.** İzole simülasyon hizmetleri çalışıyor. Tam sürümün karar gecikmesi hedefi tuttu. Beklenen hızda yeterli süre sürüş, fiziksel sınırlar, her modül için net fayda ve birebir V1.1 kıyası kanıtlanamadı. Deney kopyaları dışında dağıtım yapılmadı. Gerçek araç kullanımı için onay yok.

[Etkileşimli 152 sürüş](incele.html) · [30 sekmeli Excel dosyası](tauDRIVE_Kanit.xlsx) · [Kabul kaydı](records/qualification.json) · [Çalıştırma](RUNBOOK.md) · [Yöntem](docs/PROTOKOL.md) · [Servis sağlığı](logs/health.json) · [CARLA ayarları](logs/simcheck.json)

## Sonucu değiştiren bulgular

1. **Düşük hızdaki eski sonuç ana sınavı karşılamıyordu.** 4,8 m/s ile biten rotalar ve uzatılmış süreler yüksek hız için kanıt sayılamaz. Sınırlamalar söküldüğünde eski çekirdek üç hedefin hiçbirine ulaşamadı. Yeni tam aday açık yolda 50 km/sa hızını görebildi. Bütün Town04 koşularının toplam 13.532 karesinin %14,08'i 40–50 km/sa aralığındaydı. Sadece tepe hızıyla başarı yazılamaz.
2. **Örtülü yaya olayında radar, çoklu takip ve görüş hesabı etkiliydi.** 107 numaralı rotada 50 km/sa hedefiyle çekirdek 128 temas karesi üretti. Tam sürümde aynı eşleşmede temas yoktu. Yeniden kurulan deneyde örtülmeyi, çoklu takibi ve radarı ayrı ayrı devreden çıkarmak sırasıyla 127, 32 ve 6 temas karesi üretti. Bunlar üç koşu. Bir temas karesi bir kaza anlamına gelmiyor.
3. **Öğrenilmiş seçici komuta sık müdahale etti. Net üstünlük belirsiz.** Öğrenilmiş grup 2.709 eş girdi örneğinin 1.753'ünde komutu değiştirdi. 32 eşli sürüşte bitişler ve temaslar değişmedi. Grubun açık olması ortalama hızı 0,41 km/sa düşürdü, koşuların ortalama karar P95'ini 4,89 ms artırdı ve 156 daha az ilk durum reddiyle sonuçlandı. Yarar ve maliyet aynı yönde değil. Grup varsayılan deney adayından çıkarıldı. Tam deney arşivi, karşılaştırma hizmetleri ve donuk ağırlıklar korundu.
4. **Fizik sorunu sürüyor.** Town04 tam sürümde 421 karede boyuna ivme sınırı aşıldı. En küçük ve büyük değerler −27,00 ve +9,08 m/s². 238 kare, önceki komut fren değilken vites değişiminin ±3 karesindeydi. 83 kareden önce fren vardı. 100 kare bu iki sınıfa girmedi. Bu bir zaman ilişkisi. Tüm ihlalleri vitesle açıklamıyor. [421 karenin komut dökümü](tables/06_force.csv)
5. **Klasik rakip karşısında genel üstünlük çıkmadı.** Tam sürümde koşu başına ortalama jerk P95 daha düşük, hız 0,68 km/sa daha düşük ve bitiş sayısı aynı. Klasik rakipte de temas görülmedi. Ölçülen etkiler bu iki düz rotaya ait.

## Tablo 1 · Araştırma ve teknik kararlar

[36 kaynak ve uygulama kararı](tables/01_decisions.csv) · [Gecikme ve veri yaşı](tables/01_timing.csv) · [Eski model ölçümleri](tables/01_frozen_models.csv) · [GPU bellek örneği](logs/gpu.csv) · [CPU süreçleri](logs/cpu.log)

| Faz | Kaynak ve proje kararı | Sınır |
|---|---|---|
| 1 | [CARLA zamanlama](https://carla.readthedocs.io/en/0.9.15/adv_synchrony_timestep/) ve [Bench2Drive ölçüm eleştirisi](https://arxiv.org/abs/2610.21741) doğrultusunda tek tick, 620 adım, ilerleme, duruş ve bitiş birlikte izlendi. | Grafik çökmesi sonrası her turda tam dünya yenilemesi yapılmadı. |
| 2 | [TUM-CONTROL](https://github.com/TUM-AVS/TUM-CONTROL) ve [Autoware kalibrasyon](https://autowarefoundation.github.io/autoware_universe/main/vehicle/autoware_accel_brake_map_calibrator/) incelendi. Yanal tek iz kestirimi ve hız bazlı pedal terslemesi ayrıldı. | Tam Tube MPC veya sertifikalı dinamik model aktarılmadı. |
| 3 | [ByteTrack](https://arxiv.org/abs/2110.06864) ve [CenterFusion](https://arxiv.org/abs/2011.04841) incelendi. Dünya düzleminde tekil atama, yeni iz ve devam için farklı eşikler, medyan Doppler ve koridor kümesi kullanıldı. | Hazır modellerin tümü yerel olarak karşılaştırılmadı. Yalnız ön kamera çıkarıma giriyor. |
| 4 | [DriveVLM](https://arxiv.org/abs/2402.12289), [ReCogDrive](https://github.com/xiaomi-research/recogdrive), [DiffusionDrive](https://arxiv.org/abs/2411.15139) ve [PDM](https://arxiv.org/abs/2306.07962) karşılaştırıldı. Ağır görsel dil ve çevrimiçi difüzyon kaldırıldı. Semantik ve politika başlıkları tam deneyde CPU'da koştu. | Sabit adaylar güncel görüntüye koşullu üretim sağlamıyor. |
| 5 | [Pure Pursuit](https://www.ri.cmu.edu/publications/implementation-of-the-pure-pursuit-path-tracking-algorithm/) ve [IDM](https://traffic-simulation.de/info/info_IDM.html) aynı gözlem ve hedeflerle sınandı. [NAVSIM](https://arxiv.org/abs/2406.15349) ışığında aynı girdideki değişim ve kapalı çevrim etkisi ayrıldı. | Rakip için bağımsız hiperparametre taraması yapılmadı. |
| 6 | [Son tarih ölçümü](https://design.ros2.org/articles/realtime_background.html) ve [CARLA çizim seçenekleri](https://carla.readthedocs.io/en/latest/adv_rendering_options/) dikkate alındı. Gecikme, yaş ve RTF ayrı ölçüldü. | Low profilinin çizim mesafesi 50 m. Town03 ve Town05 Epic. |

Tam Town04 deneyinde üç ölçekli SSDLite320 çalışanı başına 414 MiB süreç belleği gözlendi. Bu bir anlık görüntü. Tepe VRAM ölçümü yok. M05 ve M11 CPU'da çalıştı. Ağırlıklar sırasıyla 9.783.973 ve 824.879 bayt. Ön işlem ve aktarımı da içeren algılayıcı çalışanının P50/P95/P99 değerleri 3,99 / 6,23 / 6,96 ms. M05 3,65 / 5,24 / 5,97 ms, aday üretimi ve M12 dahil M11 1,98 / 3,05 / 3,54 ms. Aynı karede bileşen süreleri iç içe geçebilir. Yüzdelikler toplanmaz. Ayrı ölçülmeyen bileşenler ve indirilmeyen modellerin zamanı boş bırakıldı.

## Tablo 2 · Kısıtlar kaldırılınca

[48 kayıt](tables/phase1.csv) · [Hedef ve olay](tables/02_breakdown.csv) · [Sabit envanter](tables/02_inventory.csv) · [Plan ve veri imzaları](records/phase1.sha256) · [İzolasyon değişiklikleri](bin/strip_phase1.py)

| Hedef km/sa | Biten | Koşu ort. km/sa | Tepe km/sa | Bekleme % | Jerk P95 m/s³ | Karar P95 ms |
|---:|---:|---:|---:|---:|---:|---:|
|30|6/16|7,01|28,25|52,46|54,61|44,43|
|40|5/16|7,03|26,13|47,55|56,56|46,26|
|50|5/16|6,90|26,00|50,82|66,89|49,16|

Faz 1'de 27.358 kare, 13.746 hareketsiz kare, 4.163 bayat görüntü, 566 ilk durum reddi ve 610 adet 50 ms aşımı görüldü. Üç şerit kesme uyaranında da koridora giriş gerçekleşmedi. Bu olaylar geçersiz. M03 ve M07–08 karar üretmedi. M04/M06 anlamlı iddia üretemedi. M05 her kare çağrıldı. M11 sıfırdan farklı bir indeks seçtiği 20.123 karede bile son komutun değiştiğini garanti etmiyordu. Radar ve adaptasyonun yetkisi yoktu.

Eski hız ve kalkış sınırları, istemci vites seçimi, ayrı görsel kapanma hesabı, sabit mesafe kilidi ve bekleme kodu izole profilden kaldırıldı. Faz 1’de eski çoklu iz dalı yerine tek Kalman izi kaldı. Çakışma düzeltmesi ve yeni çoklu iz sonraki faza ait. Faz 1'de eksik veya bayat görsel kanıtta referans hızının sıfırlanması güvenlik tepkisi olarak kaldı. Bu durumlar ve süreleri hesaba dahil. Yeni adayın hız isteği doğrudan 40 veya 50 km/sa. 3,2 m/s² viraj bütçesi, ölçülen yanal 4 m/s² ve boyuna −6,5 ila +3,5 m/s² sınırları ayrı. Vites istemciden seçilmiyor. Boş viteste ilk kavrama için 0,64 ve hareket sonrası vites geçişi için 0,22 gaz komutları köprüde açıkça tanımlı. Bunlar hâlâ kalibrasyon varsayımları.

### Dinamik teşhis

- [Eski hız deneyi](tables/02_speed25_transition.csv) 21,682 km/sa tepe ve 80,806 m/s³ ham jerk P95 verdi. 63 aşırı geçişin yalnız üçü vites yakınında. [417. adım](tables/02_extra_rgb_critical.csv) +4,298 → −9,970 m/s² ve −285,36 m/s³ jerk. Önceki ek deneyde 75 ilk durum reddinin 75'i sınır dışı. Acil komutlarda aşırı jerk 106/357, M15 geçişlerinde 23/9.226.
- [21 tersleme hücresi](tables/02_calibration.csv) 2, 4, 6, 8, 10, 12 ve 14 m/s için direksiyon, gaz ve fren ölçümlerini içerir. Direksiyon tezgâhında sabit hız uygulandı. Pedal kalibrasyonunda doğal geçişler kullanıldı. Ayrı doğrulamada 6 m/s gaz tersleme P95 hatası 0,465 normalize pedal, 14 m/s direksiyon hatası 0,115. 4 m/s fren örneklerinde yalnız sekiz doğrulama noktası ve yaklaşık −26,5 m/s² doygunluk var. Hücrelerin tamamını güvenilir saymıyorum.
- [64 yardımcı tezgâh geçişi](tables/02_clutch.csv) içinde 24 otomatik vites, 16 fizik alt adımı ve 24 nötr tork darbesi var. Darbe deneylerinin sekizinde kavrama yok. Son grupta nötr sonrası değer aynı zamanda ara hızda gaz komutu olduğundan yalnız ilk kavrama teşhisine yarar. 5 ms alt adım ilk ivme tepesini gidermedi. Ana koşularda 10 ms korundu. Bu ek tezgâh denemeleri yarış sonucu sayılmadı.
- Yeni köprü sınır dışı ivmeyi kırpmıyor. Birincil çözümü reddedip ayrı dengeleme komutu üretiyor. Gerçek tehlikede fren aynı çevrimde uygulanıyor. Bağımsız denetim bir saniyelik kinematik öngörü kullanır. Eski M13'ün tam güvence zinciri ve tam NMPC uygulaması korunmadı. Dengeleme dalı da sonraki ivmeyi sınır içinde tutamıyor.

## Tablo 3 · Eşli ana sınav

[Her hız ve senaryo için tüm sütunlar](tables/03_main.csv) · [152 ana koşu](tables/03_episodes.csv) · [Hız ayrımı](tables/03_target.csv) · [Ek duruşlar](tables/03_extra.csv)

Town04'te iki rota, iki tohum, sekiz olay ve iki hedef. Bitiş hedefe 5 metreden yakınlık. Hız ve ilerleme koşu ortalaması. Jerk ve karar P95 tüm karelerin dağılımından, jerk için her koşunun ilk örneği hariç. Bekleme kare ağırlıklı.

| Kol | Biten | Ort. km/sa | Tepe km/sa | İlerleme % | Bekleme % | Temaslı koşu | Şerit karesi | Jerk P95 | İlk ret | Karar P95 ms | >50 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pure Pursuit + IDM |28/32|26,99|51,28|92,38|14,58|0|0|51,99|488|11,32|0|
| V2 çekirdek |28/32|27,02|50,45|92,47|14,35|1|0|39,23|599|13,38|0|
| V2 tam deney |28/32|26,31|50,70|92,46|13,66|0|0|37,62|421|19,49|0|
| V1.1 uyarlanmış kopya |0/32|6,70|44,90|36,92|56,70|0|1|96,82|2.000|57,70|10.019|

Dört kalıcı fren koşusu her üç yeni kolda 620 karede sona erdi. Ön araç durmuş kaldı. Bu satırlar bitmedi. Tam aday 40 hedefinde 15/16, 50 hedefinde 10/16 koşuda en az bir kez hedefin 1 km/sa altına veya üstüne geldi. 50 hedefli açık yolda ortalama 37,68 km/sa ve tepe 50,70 km/sa. Tam sürümde birleşik ortalama hız 24,49 km/sa. Kol 3 eksi Kol 2 ilerleme −0,016 yüzde puan, ortalama koşu jerk P95 farkı −0,22 m/s³ ve bir eksik temaslı koşu. Kol 3 eksi Kol 1 ilerleme +0,075 puan ve ortalama koşu jerk P95 farkı −10,57 m/s³. Klasik rakipte de temas sayısı sıfır.

**Van × yaya.** Tam aday iki rota ve iki hızda açık, görünür yaya, yalnız minibüs ve örtülü yaya kombinasyonlarının 16/16'sını temas veya şerit bildirimi olmadan bitirdi. Örtülü yayada 50 hedefinde ilerleme %96,94, hareketsiz oran %4,17, ham jerk P95 62,83 m/s³. Eski 12,4 m kilidi tekrarlanmadı. Konfor ve fizik kabulü geçmedi. Örtülme düzlemsel görüş ışınıyla test edildi. Vanın yayayı her pikselde tamamen gizlediği doğrulanmadı.

**Yeniden kalkış.** Tam aday ana dört koşuda ön araç kalkmadan hemen önce duruş ölçütünü karşılamadı. Boş hücre sıfır saniye anlamına gelmiyor. Yeni sekiz ek koşuda ön aracın hareket başlangıcı 13. saniyeden 17. saniyeye alındı. Egoya bekleme eklenmedi. Bütçe 620 kaldı. 40 ve 50 km/sa hedeflerinde klasik 1,10 ve 0,95 s, çekirdek 1,15 ve 1,10 s, tam 1,25 ve 1,30 s, V1 kopyası iki kez kalkamadı. Tam sürüm ikinci denemede yalnız 39,12 km/sa tepeye ulaştı.

**Ek haritalar.** Town03 ve Town10HD_Opt üzerinde üç yeni kolun her biri 2/2 bitirdi. Town05'te klasik 0/2, çekirdek ve tam 1/2. Tam sürümün 40 hedefli Town05 denemesinde 513 kırmızı ışık karesi, %23,24 ilerleme ve %84,03 duruş var. 50 hedefinde 16 kırmızı ışık karesi ve bitiş var. İlgili ışık durumu sürüşe giriyor. Aynı tohum, ışıkla aynı zamanda karşılaşma garantisi sağlamıyor. Kırmızı ışık çizgisi ihlali ayrıca puanlanmadı. Ek haritalar tek 96 m açık rota. Sekiz trafik olayı yalnız Town04'te sınandı.

**V1.1 karşılaştırma sınırı.** Aynı algı kapsamı, aynı rota ve hedef kullanıldı. Geçici çözücü dizini ayrıldı, ham durum kırpması kaldırıldı, beş yardımcı için derlenmiş kopya kullanıldı. Eski karar zinciri aynı veri paketini farklı temsille alıyor. Eski sürümün sahte iddia ve varsayılan yeşil ışık dalları sürüyor. Simülasyon zamanı ve istemci son tarihleri kopyayı ağır biçimde etkiledi. Altı yaya olayı geçersiz. Bu kayıtlar birebir tarihsel V1.1 veya genel V1 başarısızlığı kanıtı oluşturmaz.

## Tablo 4 · Karar etkisi ve modül kapatma

[Modül envanteri ve yetki](tables/04_authority.csv) · [Tüm eşli farklar](tables/04_pairs.csv) · [Grup ortalamaları](tables/04_effect.csv) · [Aynı girdide komut değişimi](tables/04_influence.csv) · [Takip denetimi](tables/04_tracks.csv)

Aşağıdaki sayılarda fark açık eksi kapalıdır. Başlangıç 18 için 16 eşleşme, öğrenilmiş grupta 107 dahil 32 eşleşme. Temas farkı koşu sayısıdır. Jerk farkı koşu P95 değerlerinin eşli ortalamasıdır. Hız farkı km/sa. İlerleme farkı yüzde puan. Son sütunlar iki farklı soruyu yanıtlar. Tek kararda komut değişikliği kapalı çevrim kazancını garanti etmez.

| Modül | Komut değişimi % | Δ ilerleme | Δ hız | Δ jerk | Δ temaslı koşu |
|---|---:|---:|---:|---:|---:|
| Radar |44,74|−0,101|−0,610|−5,95|−5|
| Çoklu takip |2,07|+0,024|+0,210|+0,62|−1|
| Örtü ve yan konum |3,06|+0,028|−0,327|−0,08|−1|
| Adaptif pedal |79,92|+0,039|+0,244|−2,01|0|
| Taktik tarama (kapalıyken IDM) |80,80|+0,083|+0,571|−8,39|0|
| Yanal model (kapalıyken Pure Pursuit) |0,59|+0,012|+0,369|−2,03|0|
| Öğrenilmiş grup |64,71|−0,017|−0,410|+0,91|0|

Kontrol belleği ve kayıtlı gözlem korunarak her beş kareden biri sınandı. Komut bileşeninde 0,000001 üzeri fark sayıldı. 0,01 eşiğindeki değerler de tabloda. Referans 2.709 örnekte yeniden üretildi. Taktik ve M12 denemelerinde birer, tek izde bir, radarsızda iki çevrim çevrimdışı yazma süresini aştığı için ilgili paydalarda yer almıyor. Radar karşı olgusu kameradaki kutularla yeniden iz kuruyor. Tek iz karşı olgusu o karedeki en yakın izi seçiyor. Kapalı çevrimde ise tek iz geçmişi boyunca kullanıldı. Ham radar noktalarının geçmişi yeniden üretilemez.

M05 kapatıldığında %65,60, sabit öncüller çıkarıldığında %23,11 ve M12 kapatıldığında %65,10 komut farkı görüldü. Bu parçalar için canlı ayrı testler üçer örtülü yaya eşleşmesiyle sınırlı. M11 grup halinde sınandı. Öğrenilmiş grup kapalıyken M05, M11, M12 ve sabit adaylar çalışmıyor. Tarihsel OPEN yargılarının sekizi 2.709 karşı olguda karar protokolüne eklendi. Hiçbir komut değişmedi. Bu, protokolde bu alanın tüketilmediğini gösterir. Modelin doğru gördüğünü veya tüm risklerin ortadan kalktığını göstermez.

Tam sürümde 6.466 karede Doppler ilişkili iz, 690 karede birden fazla iz vardı. Aynı kimlik tekrarı veya 1,45 m boyuna ve 0,55 m enine yakınlık içinde yaya ve araç ikilisi görülmedi. Eşik dışındaki sınıf hataları dışlanamaz. Radar kümesi sözlükte son kayıtsa eşleşmiş kamera izinin güncellemesini atlayan dal ayrıca yakalandı. vision_fix.py bunu giderdi. [Dört tekrar](tables/04_holdout.csv) temassız, ortalama koşu jerk P95 4,05 m/s³ daha düşük, ilk durum reddi koşu başına bir fazla. İki iyileşme ve iki kötüleşme var. Düzeltme ana sonuçlara geriye dönük uygulanmadı.

## Faz 6 · Hangi sürüm çalışıyor

**19651 ve 19652 deneyde kullanılan geri alınmış yapı.** Çoklu takip, radar, örtü, uyarlama ve ayrık kontrol çalışır. Öğrenilmiş politika belleğe yüklenmez. [32 karşılaştırma](tables/06_selected.csv) ilk rotada grup kapalı olarak tam sunucuda, ikinci rotada grup yüklenmeden yapıldı. Bitiş 28/32, temas 0, karar P95 14,43 ms, 50 ms aşımı 0. Hız bandı payı %10,57. RTF 0,865 olduğundan eşzamanlı yükte sürekli gerçek zaman gösterilemedi. Bu profil kesin kazanan değildir.

**Jerk açısından sonuç toplama yöntemine duyarlı.** Öğrenilmiş grup kapalıyken rota P95 ortalaması 35,03, açıkken 35,94. Birleşik kare P95 kapalıyken 39,92, açıkken 37,62. Ret sayısı kapalıyken 577, açıkken 421. Geri alma kararı öğrenilmiş gruba koşulsuz üstünlük verilememesinden kaynaklanıyor. Kapalı profilin fiziksel açıdan daha güvenli olduğu ileri sürülemez.

[Son sekiz kontrol koşusu](tables/06_repeat.csv) ana 357 satırdan ayrıdır. 19651 ve 19652 üzerindeki dört koşuda tepe hızları açık yolda 40,0 ve 50,4, örtülü yayada 39,9 ve 49,9 km/sa. Hepsi bitti, temas ve gecikme aşımı yok. 83 ilk durum reddi sürüyor. Diğer dört tekrar bütün kolların aynı planla yeniden başlatılabildiğini test ediyor.

**19644, 19645, 19649 ve 19650 tam deney sunucuları.** M05, M11 ve M12 gerçek komutu değiştirebiliyor. Tam sürümde M15 birincil payı Town04'te %85,68. Birincil dışındaki doğrulanmış alternatifler aynı M15 yazıcısından geçiyor. Token tekrarı, sıralama hatası, aynı anda gaz ve fren, istemci acil komutu veya 50 ms aşımı görülmedi. İstemcide süre aşımı ve geçersiz yetki için ayrı tam fren yolu bulunur. V1 kopyasında bu yol Town04'te 10.716 kez kullanıldı. Bu nedenle her olası durumda M15 dışında bir eylem uygulanamayacağı iddiası yok.

## Kesintiler, kanıt sınırı ve yeniden üretim

- [357 protokol kaydı](tables/06_violations.csv) içinde 48 başlangıç, 152 ana, 112 çıkarma, 25 ek olay ve 20 ikinci rota veya düzeltme koşusu bulunuyor. Her satır en az bir olumsuz koşul taşıyor. Bu tablonun her satırı çarpışma anlamına gelmez. [23 geliştirme kaydı](tables/06_development.csv) ana sonuçlara karışmıyor.
- [Kesilen veya geçersiz beş deneme](tables/06_attempts.csv) içinde bir kamera akışı eksik Faz 1, geçersiz V1 pilotu, ana ve çıkarma deneylerindeki iki eksik akış ve Town05 çökmesi var. V1 pilotu tablolarda da geçersiz işaretli. Aynı olayı iki koşu saymayın. Ayrıca [Faz 1 dünya yenilemesi](logs/phase1a.log), [grafik hatası](logs/sim04.log), [Town05 Low](logs/sim05.log), [Town05 temizleme zaman aşımları](logs/Town05.log) ve ilk [model yolu hatası](logs/19641.log) saklandı.
- Eski testlerin ayrı kopyasında ilk çalıştırmada [içe aktarma](logs/oldtests.log), ikincide [yedi hata](logs/oldtests2.log) görüldü. Eksik veri ve ortam yolları tamamlandı. [Son eski testler](logs/oldtests3.log) 351 geçti, 59 alt test geçti, 189 uyarı. [Yeni testler](logs/newtests.log) 13 geçti. [Arşiv](logs/archive_end.log) 415, [başlangıç](logs/phase1_verify.log) 55 dosya eşleşti. İmzalar yalnız listelenen dosyaları kapsıyor.
- RGB ön kamera ve iki kırpması kullanıldı. Altı kameranın akışı denetlendi. Sürekli 360° algı, gerçek trafik ışığı algısı, HOTA, her olayın her haritada süpürülmesi, birebir V1.1, bağımsız uzman başına nedensel kazanç ve fiziksel güvence yok. CARLA ego pozu, ivme, vites, rota ve ego ışığı ayrıcalıklıdır. Başka aktörlerin konumu yalnız uyaran ve puanlamaya girer. [Resmî Leaderboard](https://leaderboard.carla.org/evaluation_v2_1/) ile karşılaştırılabilir puan üretilmedi.
- Bu yüzden altı faz için deney ve yazılım çıktısı olsa da **tüm kabul koşulları sağlanmadı**. Ana açık engeller otomatik kavrama geçişi, sert fren doygunluğu, kırmızı ışıkta yüksek duruş payı ve öğrenilmiş seçicinin tutarsız maliyetidir. Servis sağlığı sürüş güvenliğinin göstergesi değildir.

## Paket içeriği

[tauDRIVE_Kanit.zip](tauDRIVE_Kanit.zip) ölçüm tablolarını, grafik ekranını, çalışanlara ait günlükleri, deney kodunu ve manifestleri içerir. [İkinci arşiv](tauDRIVE_Ham_Kayitlar.zip) ham koşu kayıtları ve tezgâh verilerini içerir. [SHA-256](SHA256SUMS) ile ayrı ayrı doğrulanabilir. Ağırlıklar, CARLA kurulumu ve eski ortam kopyaları bu iki arşive dahil edilmedi. Yerinde çalıştırma dizini urban_v2. Son süreç görüntüleri [CPU](logs/cpu_final.log) ve [GPU](logs/gpu_final.csv) dosyalarında. Ana 357 kayıt, 23 geliştirme kaydı, son 8 kontrol koşusu ve sensör hatası nedeniyle yinelenen denemeler farklı kümelerdir. Aynı kayıt birden fazla tabloda yer alabildiğinden satır sayıları toplanmamalıdır.
